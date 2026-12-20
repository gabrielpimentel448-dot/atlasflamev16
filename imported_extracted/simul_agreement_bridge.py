"""AtlasFlame SimulStreaming LocalAgreement Bridge (v7.0 Hyperion-Nexus)."""
from __future__ import annotations
import importlib.util
from pathlib import Path
from atlasflame.engines.orchestrator import AtlasFlameOrchestrator

SUITE_MOD_24 = Path(__file__).resolve().parent.parent / "integrations" / "open_source_suite" / "24_realtime_audio_whisper_simul" / "realtime_speech_translator.py"

class AtlasFlameSimulAgreementStream:
    def __init__(self, orchestrator: AtlasFlameOrchestrator, src_lang: str = "auto", tgt_lang: str = "pt") -> None:
        self.orchestrator, self.src_lang, self.tgt_lang = orchestrator, src_lang, tgt_lang
        spec = importlib.util.spec_from_file_location("af_simul_mod", SUITE_MOD_24)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self._buffer, self._format_ts = mod.LocalAgreementBuffer(), mod.format_timestamp
        self.committed_history: list[dict] = []

    def feed_hypothesis(self, hypothesis_text: str, timestamp_sec: float = 0.0) -> dict:
        committed_src = self._buffer.update(hypothesis_text)
        if not committed_src:
            return {"committed": False, "timestamp": self._format_ts(timestamp_sec, vtt=True), "source_delta": "", "translated_delta": ""}
        resp = self.orchestrator.translate(committed_src, src_lang=self.src_lang, tgt_lang=self.tgt_lang)
        event = {"committed": True, "timestamp": self._format_ts(timestamp_sec, vtt=True), "source_delta": committed_src, "translated_delta": resp.translated_text, "detected_lang": resp.src_lang, "engine": resp.engine_name}
        self.committed_history.append(event)
        return event

    def flush(self, timestamp_sec: float = 0.0) -> dict:
        rem = self._buffer.flush()
        if not rem:
            return {"committed": False, "source_delta": "", "translated_delta": ""}
        resp = self.orchestrator.translate(rem, src_lang=self.src_lang, tgt_lang=self.tgt_lang)
        event = {"committed": True, "timestamp": self._format_ts(timestamp_sec, vtt=True), "source_delta": rem, "translated_delta": resp.translated_text, "detected_lang": resp.src_lang, "engine": resp.engine_name}
        self.committed_history.append(event)
        return event
