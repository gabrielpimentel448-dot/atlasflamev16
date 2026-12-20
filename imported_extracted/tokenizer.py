"""
AtlasFlame BPE Tokenizer (Subword + CJK-Aware):
- Treina merges Byte-Pair Encoding (BPE) reais sobre qualquer corpus multilíngue
- Segmenta automaticamente caracteres CJK (Chinês/Japonês) e subpalavras latinas/cirílicas/hangul
- Exporta e recarrega vocabulário JSON persistente
"""

from __future__ import annotations

import collections
import json
import re
from pathlib import Path

PRE_TOKEN_RE = re.compile(
    r"[\u3400-\u4dbf\u4e00-\u9fff\u3040-\u30ff]|[\uac00-\ud7af]+|[A-Za-zÀ-ÖØ-öø-ÿ0-9]+|[^\s]"
)


class AtlasFlameBPETokenizer:
    SPECIAL_TOKENS = ["<PAD>", "<BOS>", "<EOS>", "<UNK>"]

    def __init__(self, vocab_size: int = 2048) -> None:
        self.target_vocab_size = vocab_size
        self.token_to_id: dict[str, int] = {t: i for i, t in enumerate(self.SPECIAL_TOKENS)}
        self.id_to_token: dict[int, str] = {i: t for i, t in enumerate(self.SPECIAL_TOKENS)}
        self.merges: list[tuple[str, str]] = []

    @property
    def vocab_size(self) -> int:
        return len(self.token_to_id)

    @staticmethod
    def pre_tokenize(text: str) -> list[str]:
        return PRE_TOKEN_RE.findall(text.strip())

    def train(self, texts: list[str], num_merges: int = 240) -> None:
        word_freq: collections.Counter[tuple[str, ...]] = collections.Counter()
        chars: set[str] = set()

        for text in texts:
            for tok in self.pre_tokenize(text):
                if len(tok) == 1:
                    chars.add(tok)
                    word_freq[(tok,)] += 1
                else:
                    syms = tuple(list(tok) + ["</w>"])
                    chars.update(syms)
                    word_freq[syms] += 1

        self.token_to_id = {t: i for i, t in enumerate(self.SPECIAL_TOKENS)}
        for ch in sorted(chars):
            if ch not in self.token_to_id:
                self.token_to_id[ch] = len(self.token_to_id)

        self.merges = []
        for _ in range(num_merges):
            if len(self.token_to_id) >= self.target_vocab_size:
                break
            pairs: collections.Counter[tuple[str, str]] = collections.Counter()
            for word, freq in word_freq.items():
                if len(word) < 2:
                    continue
                for i in range(len(word) - 1):
                    pairs[(word[i], word[i + 1])] += freq
            if not pairs:
                break
            best_pair, best_freq = pairs.most_common(1)[0]
            if best_freq < 2:
                break

            merged_tok = best_pair[0] + best_pair[1]
            self.merges.append(best_pair)
            if merged_tok not in self.token_to_id:
                self.token_to_id[merged_tok] = len(self.token_to_id)

            new_freq: collections.Counter[tuple[str, ...]] = collections.Counter()
            a, b = best_pair
            for word, freq in word_freq.items():
                out: list[str] = []
                i = 0
                while i < len(word):
                    if i < len(word) - 1 and word[i] == a and word[i + 1] == b:
                        out.append(merged_tok)
                        i += 2
                    else:
                        out.append(word[i])
                        i += 1
                new_freq[tuple(out)] += freq
            word_freq = new_freq

        self.id_to_token = {i: t for t, i in self.token_to_id.items()}

    def _apply_merges(self, word: str) -> list[str]:
        if len(word) == 1:
            return [word]
        syms = list(word) + ["</w>"]
        for a, b in self.merges:
            merged = a + b
            i = 0
            out: list[str] = []
            while i < len(syms):
                if i < len(syms) - 1 and syms[i] == a and syms[i + 1] == b:
                    out.append(merged)
                    i += 2
                else:
                    out.append(syms[i])
                    i += 1
            syms = out
            if len(syms) == 1:
                break
        return syms

    def encode(self, text: str, add_special: bool = True) -> list[int]:
        unk_id = self.token_to_id["<UNK>"]
        ids: list[int] = [self.token_to_id["<BOS>"]] if add_special else []
        for tok in self.pre_tokenize(text):
            for sub in self._apply_merges(tok):
                ids.append(self.token_to_id.get(sub, unk_id))
        if add_special:
            ids.append(self.token_to_id["<EOS>"])
        return ids

    def decode(self, ids: list[int]) -> str:
        tokens = [
            self.id_to_token.get(i, "")
            for i in ids
            if self.id_to_token.get(i, "") not in self.SPECIAL_TOKENS
        ]
        joined = "".join(tokens).replace("</w>", " ")
        return " ".join(joined.split())

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "target_vocab_size": self.target_vocab_size,
            "token_to_id": self.token_to_id,
            "merges": self.merges,
        }
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "AtlasFlameBPETokenizer":
        data = json.loads(path.read_text(encoding="utf-8"))
        tok = cls(vocab_size=data.get("target_vocab_size", 2048))
        tok.token_to_id = {k: int(v) for k, v in data["token_to_id"].items()}
        tok.id_to_token = {int(v): k for k, v in tok.token_to_id.items()}
        tok.merges = [tuple(p) for p in data.get("merges", [])]
        return tok
