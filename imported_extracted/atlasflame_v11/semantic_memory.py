"""
AtlasFlame Hybrid Semantic Vector Memory v3.0 (Sparse TF-IDF N-grams + Dense Neural Bi-Encoder + RRF):
- Busca Exata O(1)
- Busca Híbrida (Reciprocal Rank Fusion — RRF) unindo vetores esparsos TF-IDF (N-gramas CJK/latinos)
  com vetores densos treinados via InfoNCE no AtlasFlameTransformerCore
- Suporta aprendizado contínuo ao vivo (learn_pair) e importação em massa (TMX / JSON).
"""

from __future__ import annotations

import collections
import json
import math
import re
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np

from atlasflame.core.languages import normalize_lang_code

NORM_WS = re.compile(r"\s+")


@dataclass
class MemoryMatch:
    src: str
    tgt: str
    src_lang: str
    similarity: float
    exact: bool
    retrieval_mode: str = "exact"


class SemanticVectorMemory:
    def __init__(
        self,
        seed_path: Path | None = None,
        user_memory_path: Path | None = None,
        dense_encoder_fn: Callable[[str], np.ndarray] | None = None,
    ) -> None:
        self.seed_path = seed_path
        self.user_memory_path = user_memory_path
        self.dense_encoder_fn = dense_encoder_fn
        self._lock = threading.Lock()
        self.entries: list[dict[str, str]] = []
        self._exact_index: dict[tuple[str, str], str] = {}
        self._exact_any_lang: dict[str, str] = {}
        self._vocab: dict[str, int] = {}
        self._idf: np.ndarray | None = None
        self._sparse_matrix: np.ndarray | None = None
        self._dense_matrix: np.ndarray | None = None

        if seed_path and seed_path.exists():
            self.entries.extend(json.loads(seed_path.read_text(encoding="utf-8")))
        if user_memory_path and user_memory_path.exists():
            self.entries.extend(json.loads(user_memory_path.read_text(encoding="utf-8")))
        self.rebuild_index()

    def attach_dense_encoder(self, fn: Callable[[str], np.ndarray]) -> None:
        self.dense_encoder_fn = fn
        self.rebuild_index()

    @staticmethod
    def _normalize(text: str) -> str:
        return NORM_WS.sub(" ", text.strip().lower())

    @classmethod
    def _extract_ngrams(cls, text: str) -> list[str]:
        norm = cls._normalize(text)
        if not norm:
            return []
        feats: list[str] = []
        padded = f"^{norm}$"
        for n in (2, 3):
            for i in range(max(0, len(padded) - n + 1)):
                feats.append(f"c{n}:{padded[i:i+n]}")
        for w in re.findall(r"[\w\u4e00-\u9fff]+", norm):
            feats.append(f"w:{w}")
        return feats

    def rebuild_index(self) -> None:
        with self._lock:
            self._exact_index.clear()
            self._exact_any_lang.clear()
            docs_feats: list[collections.Counter[str]] = []
            df: collections.Counter[str] = collections.Counter()

            for item in self.entries:
                lang = normalize_lang_code(item.get("src_lang", "auto"))
                src = item.get("src", "").strip()
                tgt = item.get("tgt", "").strip()
                norm = self._normalize(src)
                self._exact_index[(lang, norm)] = tgt
                self._exact_any_lang[norm] = tgt
                c = collections.Counter(self._extract_ngrams(src))
                docs_feats.append(c)
                for feat in c:
                    df[feat] += 1

            self._vocab = {feat: idx for idx, feat in enumerate(sorted(df.keys()))}
            n_docs = max(1, len(self.entries))
            n_feats = len(self._vocab)
            if n_feats == 0 or not self.entries:
                self._idf = None
                self._sparse_matrix = None
                self._dense_matrix = None
                return

            self._idf = np.array(
                [math.log((1.0 + n_docs) / (1.0 + df[f])) + 1.0 for f in sorted(df.keys())],
                dtype=np.float32,
            )
            mat = np.zeros((len(self.entries), n_feats), dtype=np.float32)
            for row_i, counts in enumerate(docs_feats):
                for feat, cnt in counts.items():
                    col = self._vocab[feat]
                    mat[row_i, col] = (1.0 + math.log(cnt)) * self._idf[col]
                norm = float(np.linalg.norm(mat[row_i]))
                if norm > 0:
                    mat[row_i] /= norm
            self._sparse_matrix = mat

            # Constrói matriz densa se o encoder neural Ignis estiver acoplado
            if self.dense_encoder_fn is not None:
                d_vecs = [self.dense_encoder_fn(e["src"]) for e in self.entries]
                dmat = np.vstack(d_vecs).astype(np.float32)
                norms = np.linalg.norm(dmat, axis=-1, keepdims=True) + 1e-9
                self._dense_matrix = dmat / norms
            else:
                self._dense_matrix = None

    def query(self, text: str, src_lang: str = "auto", min_similarity: float = 0.72) -> MemoryMatch | None:
        norm = self._normalize(text)
        lang = normalize_lang_code(src_lang)

        with self._lock:
            if (lang, norm) in self._exact_index:
                return MemoryMatch(text, self._exact_index[(lang, norm)], lang, 1.0, True, "exact")
            if norm in self._exact_any_lang:
                return MemoryMatch(text, self._exact_any_lang[norm], lang, 1.0, True, "exact")

            if self._sparse_matrix is None or self._idf is None or not self._vocab:
                return None

            counts = collections.Counter(self._extract_ngrams(text))
            qvec = np.zeros(len(self._vocab), dtype=np.float32)
            for feat, cnt in counts.items():
                col = self._vocab.get(feat)
                if col is not None:
                    qvec[col] = (1.0 + math.log(cnt)) * self._idf[col]
            qnorm = float(np.linalg.norm(qvec))
            sparse_sims = (self._sparse_matrix @ (qvec / qnorm)) if qnorm > 0 else np.zeros(len(self.entries), dtype=np.float32)

            if self._dense_matrix is not None and self.dense_encoder_fn is not None:
                dq = self.dense_encoder_fn(text).astype(np.float32)
                dq /= float(np.linalg.norm(dq)) + 1e-9
                dense_sims = self._dense_matrix @ dq

                # Fusão Híbrida (Reciprocal Rank Fusion + média ponderada de similaridade)
                s_order = np.argsort(-sparse_sims)
                d_order = np.argsort(-dense_sims)
                rrf = np.zeros(len(self.entries), dtype=np.float32)
                k = 12.0
                for rank, idx in enumerate(s_order):
                    rrf[int(idx)] += 0.65 / (k + rank + 1)
                for rank, idx in enumerate(d_order):
                    rrf[int(idx)] += 0.35 / (k + rank + 1)

                best_idx = int(np.argmax(rrf))
                hybrid_sim = float(0.68 * sparse_sims[best_idx] + 0.32 * max(0.0, dense_sims[best_idx]))
                if hybrid_sim >= min_similarity:
                    item = self.entries[best_idx]
                    return MemoryMatch(item["src"], item["tgt"], item.get("src_lang", lang), round(hybrid_sim, 4), False, "hybrid_rrf")
                return None

            best_idx = int(np.argmax(sparse_sims))
            best_sim = float(sparse_sims[best_idx])
            if best_sim >= min_similarity:
                item = self.entries[best_idx]
                return MemoryMatch(item["src"], item["tgt"], item.get("src_lang", lang), round(best_sim, 4), False, "sparse_tfidf")
        return None

    def learn_pair(self, src: str, tgt: str, src_lang: str = "auto") -> dict:
        lang = normalize_lang_code(src_lang)
        entry = {"src_lang": lang, "src": src.strip(), "tgt": tgt.strip()}
        with self._lock:
            norm = self._normalize(src)
            updated = False
            for item in self.entries:
                if self._normalize(item["src"]) == norm and normalize_lang_code(item["src_lang"]) == lang:
                    item["tgt"] = entry["tgt"]
                    updated = True
                    break
            if not updated:
                self.entries.append(entry)

            if self.user_memory_path:
                self.user_memory_path.parent.mkdir(parents=True, exist_ok=True)
                existing_user: list[dict] = []
                if self.user_memory_path.exists():
                    existing_user = json.loads(self.user_memory_path.read_text(encoding="utf-8"))
                existing_user = [
                    x for x in existing_user
                    if not (self._normalize(x["src"]) == norm and normalize_lang_code(x["src_lang"]) == lang)
                ]
                existing_user.append(entry)
                self.user_memory_path.write_text(
                    json.dumps(existing_user, ensure_ascii=False, indent=2), encoding="utf-8"
                )
        self.rebuild_index()
        return {"learned": True, "total_memory_pairs": len(self.entries), "entry": entry}
