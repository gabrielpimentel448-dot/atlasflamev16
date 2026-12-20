#!/usr/bin/env python3
"""Connect ASR, the authenticated Atlas translation API and subtitle formatting."""
from __future__ import annotations

import json
import os
import sqlite3
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .atlasflame_speech_recognizer import AtlasFlameSpeechRecognizer, SpeechConfig
from ..subtitles_auto.subtitle_automation_engine import (
    AutomatedSubtitleEngine,
    SubtitleCue,
    SubtitleLayerProfile,
)


@dataclass
class UnifiedHubConfig:
    target_lang: str = "pt-BR"
    src_lang: str = "auto"
    tv_adb_addr: str = ""
    api_base_url: str = "http://127.0.0.1:8787"
    booster_base_url: str = "http://127.0.0.1:8768"
    cache_db: str = str(Path.home() / ".atlasflame_unified_tm.sqlite3")
    timeout_sec: float = 15.0


class UnifiedTM:
    def __init__(self, db_path: str) -> None:
        resolved_path = Path(db_path).expanduser()
        resolved_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(resolved_path, check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS unified_tm_v2 "
            "(src TEXT NOT NULL, target_lang TEXT NOT NULL, tgt TEXT NOT NULL, "
            "engine TEXT NOT NULL, ts REAL NOT NULL, PRIMARY KEY (src, target_lang))"
        )
        self._conn.commit()

    def get(self, text: str, target_lang: str) -> str | None:
        row = self._conn.execute(
            "SELECT tgt FROM unified_tm_v2 WHERE src = ? AND target_lang = ?",
            (text, target_lang),
        ).fetchone()
        return row[0] if row else None

    def put(self, text: str, target_lang: str, translated: str, engine: str) -> None:
        self._conn.execute(
            "INSERT OR REPLACE INTO unified_tm_v2 "
            "(src, target_lang, tgt, engine, ts) VALUES (?, ?, ?, ?, ?)",
            (text, target_lang, translated, engine, time.time()),
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()


class AtlasFlameUnifiedHub:
    def __init__(self, cfg: UnifiedHubConfig | None = None) -> None:
        self.cfg = cfg or UnifiedHubConfig()
        self.tm = UnifiedTM(self.cfg.cache_db)
        self.recognizer = AtlasFlameSpeechRecognizer(SpeechConfig(language=self.cfg.src_lang))
        self.sub_engine = AutomatedSubtitleEngine(SubtitleLayerProfile())

    def _http_json(
        self,
        base_url: str,
        path: str,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        token = os.getenv("ATLAS_ACCESS_TOKEN", "")
        headers = {"X-Atlas-Key": token}
        body = None
        method = "GET"
        if payload is not None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json"
            method = "POST"
        request = urllib.request.Request(
            f"{base_url.rstrip('/')}{path}",
            data=body,
            headers=headers,
            method=method,
        )
        with urllib.request.urlopen(request, timeout=self.cfg.timeout_sec) as response:
            result = json.loads(response.read().decode("utf-8"))
        if not isinstance(result, dict):
            raise ValueError("resposta do serviço Atlas inválida")
        return result

    def translate_with_ai(self, text: str, src_lang: str = "auto") -> dict[str, Any]:
        clean = " ".join((text or "").split()).strip()
        if not clean:
            return {"translated_text": "", "engine": "empty"}
        cached = self.tm.get(clean, self.cfg.target_lang)
        if cached:
            return {"translated_text": cached, "engine": "sqlite_wal_tm"}
        response = self._http_json(
            self.cfg.api_base_url,
            "/v1/ia/traduzir",
            {"texto": clean, "idioma_alvo": self.cfg.target_lang, "idioma_origem": src_lang},
        )
        translated = str(response.get("traducao", "")).strip()
        if not response.get("ok") or not translated:
            raise RuntimeError("API Atlas não retornou uma tradução válida")
        engine = str(response.get("modo", response.get("modelo", "atlas_api")))
        self.tm.put(clean, self.cfg.target_lang, translated, engine)
        return {"translated_text": translated, "engine": engine}

    def process_pcm_to_tv(
        self,
        pcm: bytes,
        package: str = "",
        dispatch_tv: bool = True,
    ) -> dict[str, Any]:
        asr = self.recognizer.recognize_pcm(pcm)
        if not asr.is_speech or not asr.text:
            return {
                "ok": not asr.metrics.get("provider_errors"),
                "stage": "vad_or_asr_empty",
                "is_speech": asr.is_speech,
                "asr_provider": asr.provider,
                "asr_metrics": asr.metrics,
            }
        translated = self.translate_with_ai(asr.text, asr.language or self.cfg.src_lang)
        formatted = self.sub_engine.wrap_balanced(translated["translated_text"])
        tv_result: dict[str, Any] = {"dispatched": False}
        if dispatch_tv:
            response = self._http_json(
                self.cfg.booster_base_url,
                "/boost",
                {"text": formatted, "src_lang": asr.language, "package": package},
            )
            tv_result = {"dispatched": bool(response.get("ok")), "response": response}
        return {
            "ok": True,
            "stage": "complete",
            "source_text": asr.text,
            "translated_text": formatted,
            "asr_provider": asr.provider,
            "ai_engine": translated["engine"],
            "tv": tv_result,
        }

    def export_cue(self, index: int, start_ms: int, end_ms: int, translated: str, original: str = "") -> str:
        cues, _ = self.sub_engine.calibrate_and_qc(
            [SubtitleCue(index, start_ms, end_ms, translated, original)]
        )
        return self.sub_engine.export_srt(cues)
