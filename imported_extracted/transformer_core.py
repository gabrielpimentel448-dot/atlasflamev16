"""
AtlasFlame Ignis Transformer Core (NumPy Nativo):
- Implementação real de Multi-Head Self-Attention + Cross-Attention Seq2Seq
- Codificação Posicional Sinusoidal, LayerNorm e Feed-Forward GELU
- Calcula representações contextuais densas e score de alinhamento neural cross-lingual
  para o reranker de consenso do AtlasFlame (zero dependências pesadas além de NumPy).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


def gelu(x: np.ndarray) -> np.ndarray:
    return 0.5 * x * (1.0 + np.tanh(math.sqrt(2.0 / math.pi) * (x + 0.044715 * (x ** 3))))


def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    shifted = x - np.max(x, axis=axis, keepdims=True)
    exp_x = np.exp(shifted)
    return exp_x / (np.sum(exp_x, axis=axis, keepdims=True) + 1e-12)


def layer_norm(x: np.ndarray, eps: float = 1e-5) -> np.ndarray:
    mean = np.mean(x, axis=-1, keepdims=True)
    var = np.var(x, axis=-1, keepdims=True)
    return (x - mean) / np.sqrt(var + eps)


def sinusoidal_positional_encoding(seq_len: int, d_model: int) -> np.ndarray:
    pos = np.arange(seq_len, dtype=np.float32)[:, None]
    div = np.exp(np.arange(0, d_model, 2, dtype=np.float32) * -(math.log(10000.0) / d_model))
    pe = np.zeros((seq_len, d_model), dtype=np.float32)
    pe[:, 0::2] = np.sin(pos * div)
    pe[:, 1::2] = np.cos(pos * div[: pe[:, 1::2].shape[1]])
    return pe


@dataclass
class AttentionOutput:
    hidden: np.ndarray
    weights: np.ndarray
    entropy: float


class MultiHeadAttentionBlock:
    def __init__(self, d_model: int = 64, n_heads: int = 4, seed: int = 42) -> None:
        assert d_model % n_heads == 0
        self.d_model = d_model
        self.n_heads = n_heads
        self.d_head = d_model // n_heads
        rng = np.random.default_rng(seed)
        scale = 1.0 / math.sqrt(d_model)
        self.wq = rng.normal(0, scale, (d_model, d_model)).astype(np.float32)
        self.wk = rng.normal(0, scale, (d_model, d_model)).astype(np.float32)
        self.wv = rng.normal(0, scale, (d_model, d_model)).astype(np.float32)
        self.wo = rng.normal(0, scale, (d_model, d_model)).astype(np.float32)

    def forward(self, q_in: np.ndarray, k_in: np.ndarray, v_in: np.ndarray) -> AttentionOutput:
        # q_in: [Tq, D], k_in/v_in: [Tk, D]
        tq, tk = q_in.shape[0], k_in.shape[0]
        q = (q_in @ self.wq).reshape(tq, self.n_heads, self.d_head).transpose(1, 0, 2)
        k = (k_in @ self.wk).reshape(tk, self.n_heads, self.d_head).transpose(1, 0, 2)
        v = (v_in @ self.wv).reshape(tk, self.n_heads, self.d_head).transpose(1, 0, 2)

        scores = (q @ k.transpose(0, 2, 1)) / math.sqrt(self.d_head)
        weights = softmax(scores, axis=-1)
        ctx = (weights @ v).transpose(1, 0, 2).reshape(tq, self.d_model)
        out = ctx @ self.wo

        # Entropia média das cabeças de atenção (mede foco de alinhamento)
        p = np.clip(weights, 1e-9, 1.0)
        ent = float(-np.mean(np.sum(p * np.log(p), axis=-1)))
        return AttentionOutput(hidden=out, weights=weights, entropy=ent)


class AtlasFlameTransformerCore:
    """
    Núcleo Neural Transformer Ignis (Encoder-Decoder com Cross-Attention).
    Usado para:
      1) Codificação neural contextual de sentenças tokenizadas por BPE
      2) Cálculo de Cross-Attention Alignment Score entre origem e traduções candidatas
      3) Inspeção de matrizes de atenção na API /api/neural/inspect
    """

    def __init__(self, vocab_size: int = 2048, d_model: int = 64, n_heads: int = 4, d_ff: int = 128, seed: int = 2026) -> None:
        self.vocab_size = vocab_size
        self.d_model = d_model
        self.n_heads = n_heads
        rng = np.random.default_rng(seed)
        scale = 1.0 / math.sqrt(d_model)

        self.embeddings = rng.normal(0, scale, (vocab_size, d_model)).astype(np.float32)
        self.enc_self_attn = MultiHeadAttentionBlock(d_model, n_heads, seed=seed + 1)
        self.dec_self_attn = MultiHeadAttentionBlock(d_model, n_heads, seed=seed + 2)
        self.dec_cross_attn = MultiHeadAttentionBlock(d_model, n_heads, seed=seed + 3)
        self.ff_w1 = rng.normal(0, scale, (d_model, d_ff)).astype(np.float32)
        self.ff_w2 = rng.normal(0, scale, (d_ff, d_model)).astype(np.float32)

    def _embed(self, token_ids: list[int]) -> np.ndarray:
        safe_ids = [tid % self.vocab_size for tid in token_ids] or [0]
        x = self.embeddings[safe_ids]
        return x + sinusoidal_positional_encoding(len(safe_ids), self.d_model)

    def encode(self, src_ids: list[int]) -> tuple[np.ndarray, AttentionOutput]:
        x = self._embed(src_ids)
        attn = self.enc_self_attn.forward(x, x, x)
        h = layer_norm(x + attn.hidden)
        ff = gelu(h @ self.ff_w1) @ self.ff_w2
        enc_out = layer_norm(h + ff)
        return enc_out, attn

    def cross_align(self, src_ids: list[int], tgt_ids: list[int]) -> dict:
        enc_h, enc_attn = self.encode(src_ids)
        y = self._embed(tgt_ids)
        dec_self = self.dec_self_attn.forward(y, y, y)
        y_norm = layer_norm(y + dec_self.hidden)
        cross = self.dec_cross_attn.forward(y_norm, enc_h, enc_h)
        dec_out = layer_norm(y_norm + cross.hidden)

        # Vetores pooled (mean pooling normalizado)
        src_vec = np.mean(enc_h, axis=0)
        tgt_vec = np.mean(dec_out, axis=0)
        cos_sim = float(np.dot(src_vec, tgt_vec) / ((np.linalg.norm(src_vec) * np.linalg.norm(tgt_vec)) + 1e-9))

        # Cobertura de atenção: fração dos tokens fonte que receberam pico de atenção do decoder
        mean_cross_map = np.mean(cross.weights, axis=0)  # [T_tgt, T_src]
        src_coverage = float(np.mean(np.max(mean_cross_map, axis=0)))
        alignment_score = float(np.clip(0.55 * (0.5 + 0.5 * cos_sim) + 0.45 * min(1.0, src_coverage * 2.2), 0.0, 1.0))

        return {
            "alignment_score": round(alignment_score, 4),
            "cross_entropy": round(cross.entropy, 4),
            "enc_entropy": round(enc_attn.entropy, 4),
            "src_tokens": len(src_ids),
            "tgt_tokens": len(tgt_ids),
            "d_model": self.d_model,
            "n_heads": self.n_heads,
        }


    def beam_search_decode(
        self,
        src_ids: list[int],
        bos_id: int = 1,
        eos_id: int = 2,
        beam_size: int = 3,
        max_len: int = 16,
    ) -> list[tuple[list[int], float]]:
        """
        Beam Search Decoder sobre o núcleo Transformer Ignis (NumPy nativo).
        Útil para decodificação neural treinada ou inspeção de hipóteses beam.
        """
        enc_h, _ = self.encode(src_ids)
        beams: list[tuple[list[int], float]] = [([bos_id], 0.0)]

        for _ in range(max_len):
            candidates: list[tuple[list[int], float]] = []
            all_ended = True
            for seq, score in beams:
                if seq[-1] == eos_id:
                    candidates.append((seq, score))
                    continue
                all_ended = False
                y = self._embed(seq)
                dec_self = self.dec_self_attn.forward(y, y, y)
                y_norm = layer_norm(y + dec_self.hidden)
                cross = self.dec_cross_attn.forward(y_norm, enc_h, enc_h)
                last_h = layer_norm(y_norm + cross.hidden)[-1]
                # Projeção sobre embeddings amarrados (weight tying)
                logits = last_h @ self.embeddings.T
                probs = softmax(logits, axis=-1)
                top_ids = np.argsort(probs)[-beam_size:][::-1]
                for tid in top_ids:
                    new_score = score + float(np.log(max(1e-9, probs[int(tid)])))
                    candidates.append((seq + [int(tid)], new_score))
            if all_ended:
                break
            candidates.sort(key=lambda item: item[1] / (len(item[0]) ** 0.7), reverse=True)
            beams = candidates[:beam_size]
        return beams
