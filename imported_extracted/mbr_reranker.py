"""
AtlasFlame Minimum Bayes Risk (MBR) Consensus Decoder:
Técnica de estado da arte usada em sistemas campeões da conferência WMT.
Dado um conjunto de traduções candidatas vindas de diferentes motores (Hunyuan, NLLB, LLM, Marian, Ignis),
calcula a utilidade esperada par-a-par via chrF++ + Quality Guardrail + Cross-Attention Alignment
para selecionar matematicamente o candidato mais fiel e consistente.
"""

from __future__ import annotations

from dataclasses import dataclass

from atlasflame.neural.evaluator import compute_chrfpp


@dataclass
class MBRCandidate:
    engine_name: str
    text: str
    quality_score: float
    alignment_score: float
    flags: list[str]
    mbr_utility: float = 0.0
    final_score: float = 0.0


class MBRConsensusReranker:
    def __init__(
        self,
        weight_quality: float = 0.45,
        weight_mbr: float = 0.35,
        weight_alignment: float = 0.20,
    ) -> None:
        self.w_q = weight_quality
        self.w_mbr = weight_mbr
        self.w_align = weight_alignment

    def select_best(self, candidates: list[MBRCandidate]) -> tuple[MBRCandidate, list[MBRCandidate]]:
        if not candidates:
            raise ValueError("Lista de candidatos MBR vazia.")
        if len(candidates) == 1:
            c = candidates[0]
            c.mbr_utility = 1.0
            c.final_score = round(self.w_q * c.quality_score + self.w_mbr * 1.0 + self.w_align * c.alignment_score, 4)
            return c, candidates

        n = len(candidates)
        for i, ci in enumerate(candidates):
            # Utilidade esperada ponderada pela qualidade dos demais candidatos (pseudo-referências)
            num = 0.0
            den = 0.0
            for j, cj in enumerate(candidates):
                if i == j:
                    continue
                sim = compute_chrfpp(ci.text, cj.text) / 100.0
                weight = max(0.05, cj.quality_score)
                num += sim * weight
                den += weight
            ci.mbr_utility = round(num / max(1e-6, den), 4)
            ci.final_score = round(
                self.w_q * ci.quality_score + self.w_mbr * ci.mbr_utility + self.w_align * ci.alignment_score,
                4,
            )

        ranked = sorted(candidates, key=lambda c: c.final_score, reverse=True)
        return ranked[0], ranked
