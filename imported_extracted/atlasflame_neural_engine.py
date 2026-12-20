"""
AtlasFlame Neural Engine ("Ignis Core"):
Motor proprietário local de tradução que integra:
  1) AtlasFlameBPETokenizer (subword + CJK-aware)
  2) SemanticVectorMemory (TF-IDF + N-gram Cosine Similarity RAG-MT com aprendizado contínuo)
  3) Base Cultural de Chengyu (成语) e domínios (cultivo/xianxia, anime, TV, tecnologia)
  4) AtlasFlameTransformerCore (Cross-Attention Alignment Scorer em NumPy nativo)
Roda 100% offline em CPU com latência de sub-milissegundo a poucos milissegundos.
"""

from __future__ import annotations

import json
import re
import numpy as np
from pathlib import Path

from atlasflame.engines.base import TranslationEngine, TranslationRequest
from atlasflame.neural.semantic_memory import SemanticVectorMemory
from atlasflame.neural.tokenizer import AtlasFlameBPETokenizer
from atlasflame.neural.transformer_core import AtlasFlameTransformerCore


class AtlasFlameNeuralEngine(TranslationEngine):
    name = "atlasflame_neural"

    LEXICON_FALLBACK = {
        # Inglês -> PT-BR
        "hello": "olá",
        "hi": "oi",
        "world": "mundo",
        "welcome": "bem-vindo",
        "everyone": "pessoal",
        "thank you": "obrigado",
        "thanks": "obrigado",
        "good morning": "bom dia",
        "good afternoon": "boa tarde",
        "good evening": "boa noite",
        "good night": "boa noite",
        "please": "por favor",
        "subtitle": "legenda",
        "subtitles": "legendas",
        "real-time": "em tempo real",
        "real time": "tempo real",
        "translation": "tradução",
        "translate": "traduzir",
        "system": "sistema",
        "engine": "motor",
        "language": "idioma",
        "languages": "idiomas",
        "chinese": "chinês",
        "english": "inglês",
        "portuguese": "português",
        "live": "ao vivo",
        "video": "vídeo",
        "audio": "áudio",
        # Chinês -> PT-BR
        "你好": "Olá",
        "谢谢": "Obrigado",
        "世界": "mundo",
        "人工智能": "Inteligência Artificial",
        "字幕": "legendas",
        "实时": "em tempo real",
        "翻译": "tradução",
        "系统": "sistema",
        "开源": "código aberto",
        "代码": "código",
        "未来": "futuro",
        "朋友": "amigos",
        # Espanhol -> PT-BR
        "hola": "olá",
        "gracias": "obrigado",
        "mundo": "mundo",
        "sistema": "sistema",
        "traducción": "tradução",
        "tiempo real": "tempo real",
    }

    def __init__(
        self,
        corpus_seed_path: Path,
        idioms_path: Path,
        user_memory_path: Path,
        vocab_path: Path | None = None,
        weights_path: Path | None = None,
        fuzzy_threshold: float = 0.72,
    ) -> None:
        self.corpus_seed_path = corpus_seed_path
        self.idioms_path = idioms_path
        self.user_memory_path = user_memory_path
        self.vocab_path = vocab_path
        self.fuzzy_threshold = fuzzy_threshold

        self.memory = SemanticVectorMemory(seed_path=corpus_seed_path, user_memory_path=user_memory_path)
        self.idioms: dict[str, str] = {}
        if idioms_path.exists():
            data = json.loads(idioms_path.read_text(encoding="utf-8"))
            self.idioms = data.get("zh_chengyu", {})

        # Carrega ou treina o BPE Tokenizer sobre o corpus do AtlasFlame
        if vocab_path and vocab_path.exists():
            self.tokenizer = AtlasFlameBPETokenizer.load(vocab_path)
        else:
            self.tokenizer = AtlasFlameBPETokenizer(vocab_size=2048)
            all_texts = [e["src"] for e in self.memory.entries] + [e["tgt"] for e in self.memory.entries]
            self.tokenizer.train(all_texts, num_merges=240)
            if vocab_path:
                self.tokenizer.save(vocab_path)

        self.weights_path = weights_path
        self.transformer = AtlasFlameTransformerCore(
            vocab_size=max(512, self.tokenizer.vocab_size + 64),
            d_model=64,
            n_heads=4,
            d_ff=128,
        )
        self.proj_matrix: np.ndarray | None = None
        self.checkpoint_loaded = False
        if weights_path and weights_path.exists():
            self.load_weights(weights_path)
        self.memory.attach_dense_encoder(self._dense_encode_text)

    def load_weights(self, weights_path: Path) -> bool:
        try:
            npz = np.load(str(weights_path))
            emb = npz["embeddings"].astype(np.float32)
            if emb.shape[1] == self.transformer.d_model:
                if emb.shape[0] != self.transformer.vocab_size:
                    self.transformer.vocab_size = int(emb.shape[0])
                self.transformer.embeddings = emb
            if "proj_matrix" in npz.files:
                pm = npz["proj_matrix"].astype(np.float32)
                if pm.shape == (self.transformer.d_model, self.transformer.d_model):
                    self.proj_matrix = pm
            self.checkpoint_loaded = True
            return True
        except Exception:
            return False

    def _dense_encode_text(self, text: str) -> np.ndarray:
        ids = self.tokenizer.encode(text, add_special=False)
        idx = [tid % self.transformer.vocab_size for tid in ids] or [0]
        vec = np.mean(self.transformer.embeddings[idx], axis=0)
        if self.proj_matrix is not None:
            vec = vec + (vec @ self.proj_matrix)
        return vec

    def neural_inspect(self, src_text: str, tgt_text: str) -> dict:
        src_ids = self.tokenizer.encode(src_text)
        tgt_ids = self.tokenizer.encode(tgt_text)
        info = self.transformer.cross_align(src_ids, tgt_ids)
        info["vocab_size"] = self.tokenizer.vocab_size
        info["bpe_merges"] = len(self.tokenizer.merges)
        return info

    def learn(self, src_text: str, tgt_text: str, src_lang: str = "auto") -> dict:
        return self.memory.learn_pair(src_text, tgt_text, src_lang=src_lang)

    def translate(self, req: TranslationRequest) -> str:
        raw = req.text.strip()
        if not raw:
            return ""

        # 1) Busca exata ou semântica aproximada (RAG-MT) na Memória Vetorial
        match = self.memory.query(raw, src_lang=req.src_lang, min_similarity=self.fuzzy_threshold)
        if match is not None:
            return match.tgt

        # 2) Adaptação cultural de Chengyu (成语) + Glossário + Léxico multilíngue
        out = raw
        for chengyu, meaning in self.idioms.items():
            if chengyu in out:
                out = out.replace(chengyu, meaning)

        if req.glossary:
            for src_t, tgt_t in sorted(req.glossary.items(), key=lambda kv: len(kv[0]), reverse=True):
                if src_t.isascii():
                    out = re.sub(rf"\b{re.escape(src_t)}\b", tgt_t, out, flags=re.IGNORECASE)
                else:
                    out = out.replace(src_t, tgt_t)

        for src_w, tgt_w in sorted(self.LEXICON_FALLBACK.items(), key=lambda kv: len(kv[0]), reverse=True):
            if src_w.isascii():
                out = re.sub(rf"\b{re.escape(src_w)}\b", tgt_w, out, flags=re.IGNORECASE)
            else:
                out = out.replace(src_w, tgt_w)

        if out != raw:
            return out
        return f"[AtlasFlame/{req.src_lang.upper()}->PT] {raw}"
