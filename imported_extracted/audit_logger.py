"""
AtlasFlame Telemetry Audit Logger & Cost Savings Estimator:
- Registra eventos estruturados em JSONL (output/atlasflame_audit.jsonl)
- Calcula tokens aproximados e compara custo estimado em APIs pagas (USD/BRL) vs R$ 0,00 local.
"""

from __future__ import annotations

import json
import threading
from datetime import datetime, timezone
from pathlib import Path

# Preços médios de referência por 1 milhão de tokens (input + output combinado) em USD
PROVIDER_COST_PER_1M_TOKENS_USD: dict[str, float] = {
    "atlasflame_neural": 0.0,
    "nllb": 0.0,
    "hunyuan": 0.0,
    "marian": 0.0,
    "seamless": 0.0,
    "sakura": 0.0,
    "libretranslate": 0.0,
    "passthrough": 0.0,
    "llm": 0.0,            # Ollama local = $0.00
    "cloud_api": 0.60,     # Referência média nuvem (Gemini Flash / DeepSeek)
    "deepl_reference": 20.0,
}


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    # CJK ~1.2 tokens/char; línguas latinas ~0.28 tokens/char
    cjk = sum(1 for ch in text if 0x3400 <= ord(ch) <= 0x9FFF)
    other = len(text) - cjk
    return max(1, int(round(cjk * 1.2 + other * 0.28)))


class AuditTelemetryLogger:
    def __init__(self, log_path: Path | None = None, usd_to_brl: float = 5.60) -> None:
        self.log_path = log_path
        self.usd_to_brl = usd_to_brl
        self._lock = threading.Lock()
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.actual_cost_usd = 0.0
        self.avoided_deepl_cost_usd = 0.0

    def record(
        self,
        src_lang: str,
        tgt_lang: str,
        engine: str,
        domain: str,
        src_text: str,
        tgt_text: str,
        latency_ms: float,
        from_cache: bool,
        quality_score: float,
    ) -> None:
        in_tok = estimate_tokens(src_text)
        out_tok = estimate_tokens(tgt_text)
        base_eng = engine.split(":")[-1]
        rate = 0.0 if from_cache else PROVIDER_COST_PER_1M_TOKENS_USD.get(base_eng, 0.0)
        cost = ((in_tok + out_tok) / 1_000_000.0) * rate
        # Referência de economia versus tradução paga por caracteres (~$20/1M chars DeepL Pro)
        ref_cost = (len(src_text) / 1_000_000.0) * 20.0

        with self._lock:
            self.total_input_tokens += in_tok
            self.total_output_tokens += out_tok
            self.actual_cost_usd += cost
            self.avoided_deepl_cost_usd += max(0.0, ref_cost - cost)

            if self.log_path:
                self.log_path.parent.mkdir(parents=True, exist_ok=True)
                entry = {
                    "ts": datetime.now(timezone.utc).isoformat(),
                    "src_lang": src_lang,
                    "tgt_lang": tgt_lang,
                    "engine": engine,
                    "domain": domain,
                    "in_tokens": in_tok,
                    "out_tokens": out_tok,
                    "latency_ms": round(latency_ms, 3),
                    "from_cache": from_cache,
                    "quality_score": quality_score,
                }
                with self.log_path.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def summary(self) -> dict:
        with self._lock:
            return {
                "total_input_tokens": self.total_input_tokens,
                "total_output_tokens": self.total_output_tokens,
                "actual_cost_usd": round(self.actual_cost_usd, 6),
                "actual_cost_brl": round(self.actual_cost_usd * self.usd_to_brl, 4),
                "estimated_savings_vs_paid_usd": round(self.avoided_deepl_cost_usd, 6),
                "estimated_savings_vs_paid_brl": round(self.avoided_deepl_cost_usd * self.usd_to_brl, 4),
            }
