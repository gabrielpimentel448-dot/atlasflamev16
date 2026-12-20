"""
AtlasFlame InfoNCE Cross-Lingual Contrastive Bi-Encoder Trainer (NumPy Nativo):
Treina uma camada de projeção semântica + embeddings BPE usando perda InfoNCE simétrica
com negativos em lote (in-batch negatives) e temperatura escalável (tau):
  L = 0.5 * (CE(S / tau, I) + CE(S^T / tau, I))
onde S_ij = cos(enc(src_i), enc(tgt_j)).
Mede Recall@1 cross-lingual antes e depois do treinamento e salva checkpoint `.npz`.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from atlasflame.neural.tokenizer import AtlasFlameBPETokenizer
from atlasflame.neural.transformer_core import AtlasFlameTransformerCore


def _l2_normalize(x: np.ndarray, axis: int = -1) -> np.ndarray:
    norm = np.linalg.norm(x, axis=axis, keepdims=True) + 1e-9
    return x / norm


def _softmax_rows(x: np.ndarray) -> np.ndarray:
    shifted = x - np.max(x, axis=-1, keepdims=True)
    e = np.exp(shifted)
    return e / (np.sum(e, axis=-1, keepdims=True) + 1e-12)


class InfoNCEBiEncoderTrainer:
    def __init__(
        self,
        tokenizer: AtlasFlameBPETokenizer,
        core: AtlasFlameTransformerCore,
        temperature: float = 0.12,
        lr: float = 0.18,
    ) -> None:
        self.tokenizer = tokenizer
        self.core = core
        self.temperature = max(0.02, float(temperature))
        self.lr = float(lr)

    def _encode_batch_mean(self, token_lists: list[list[int]]) -> np.ndarray:
        vecs = np.zeros((len(token_lists), self.core.d_model), dtype=np.float32)
        for i, ids in enumerate(token_lists):
            idx = [tid % self.core.vocab_size for tid in ids] or [0]
            vecs[i] = np.mean(self.core.embeddings[idx], axis=0)
        return _l2_normalize(vecs, axis=-1)

    def _eval_metrics(self, src_lists: list[list[int]], tgt_lists: list[list[int]]) -> tuple[float, float, float]:
        s_vec = self._encode_batch_mean(src_lists)
        t_vec = self._encode_batch_mean(tgt_lists)
        sim = s_vec @ t_vec.T  # [N, N]
        logits = sim / self.temperature
        probs = _softmax_rows(logits)
        n = sim.shape[0]
        loss = float(-np.mean(np.log(np.clip(np.diag(probs), 1e-9, 1.0))))
        preds = np.argmax(sim, axis=1)
        recall_at_1 = float(np.mean(preds == np.arange(n)))
        avg_pos_cos = float(np.mean(np.diag(sim)))
        return round(loss, 4), round(recall_at_1 * 100.0, 2), round(avg_pos_cos, 4)

    def train(
        self,
        pairs: list[dict[str, str]],
        epochs: int = 25,
        save_checkpoint: Path | None = None,
    ) -> dict:
        if len(pairs) < 2:
            return {"trained": False, "reason": "Necessário ao menos 2 pares para InfoNCE."}

        src_lists = [self.tokenizer.encode(p["src"], add_special=False) for p in pairs]
        tgt_lists = [self.tokenizer.encode(p["tgt"], add_special=False) for p in pairs]
        n = len(pairs)

        loss_before, r1_before, cos_before = self._eval_metrics(src_lists, tgt_lists)
        eye = np.eye(n, dtype=np.float32)

        for _ in range(epochs):
            # Forward
            s_raw = np.zeros((n, self.core.d_model), dtype=np.float32)
            t_raw = np.zeros((n, self.core.d_model), dtype=np.float32)
            for i in range(n):
                s_idx = [tid % self.core.vocab_size for tid in src_lists[i]] or [0]
                t_idx = [tid % self.core.vocab_size for tid in tgt_lists[i]] or [0]
                s_raw[i] = np.mean(self.core.embeddings[s_idx], axis=0)
                t_raw[i] = np.mean(self.core.embeddings[t_idx], axis=0)

            s_norm = np.linalg.norm(s_raw, axis=-1, keepdims=True) + 1e-9
            t_norm = np.linalg.norm(t_raw, axis=-1, keepdims=True) + 1e-9
            s_u = s_raw / s_norm
            t_u = t_raw / t_norm

            logits = (s_u @ t_u.T) / self.temperature
            p_s2t = _softmax_rows(logits)
            p_t2s = _softmax_rows(logits.T)

            # Gradiente simétrico da perda InfoNCE em relação a s_u e t_u
            d_logits = 0.5 * ((p_s2t - eye) + (p_t2s - eye).T) / (n * self.temperature)
            grad_su = d_logits @ t_u
            grad_tu = d_logits.T @ s_u

            # Projeção tangente pela normalização L2
            grad_s = (grad_su - np.sum(grad_su * s_u, axis=-1, keepdims=True) * s_u) / s_norm
            grad_t = (grad_tu - np.sum(grad_tu * t_u, axis=-1, keepdims=True) * t_u) / t_norm

            # Atualização SGD nos embeddings BPE
            for i in range(n):
                s_idx = [tid % self.core.vocab_size for tid in src_lists[i]] or [0]
                t_idx = [tid % self.core.vocab_size for tid in tgt_lists[i]] or [0]
                self.core.embeddings[s_idx] -= (self.lr / len(s_idx)) * grad_s[i]
                self.core.embeddings[t_idx] -= (self.lr / len(t_idx)) * grad_t[i]

        loss_after, r1_after, cos_after = self._eval_metrics(src_lists, tgt_lists)

        if save_checkpoint:
            save_checkpoint.parent.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(
                str(save_checkpoint),
                embeddings=self.core.embeddings,
                d_model=np.array([self.core.d_model]),
                vocab_size=np.array([self.core.vocab_size]),
            )

        return {
            "trained": True,
            "algorithm": "Symmetric InfoNCE Contrastive Bi-Encoder",
            "pairs_used": n,
            "epochs": epochs,
            "temperature": self.temperature,
            "loss_before": loss_before,
            "loss_after": loss_after,
            "recall_at_1_before_pct": r1_before,
            "recall_at_1_after_pct": r1_after,
            "cosine_before": cos_before,
            "cosine_after": cos_after,
            "checkpoint_saved": str(save_checkpoint) if save_checkpoint else None,
        }
