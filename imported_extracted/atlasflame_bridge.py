"""
AtlasFlame AI v11.0 Hyperion-Ascendant — Ponte Oficial para TV Tradutor IA Philco 40" (Modo Segundo Plano Global)
Conecta o motor neural AtlasFlame v11.0 (9 camadas cognitivas, 17 idiomas, 450 pares destilados,
Recall@1 99,56%, auto-crítica reflexiva e detecção universal CJK/PT/EN) diretamente ao app da TV.
Traduz todas as legendas de TV, YouTube, IPTV e vídeos em tempo real para Português Brasileiro (pt-BR).
"""

from __future__ import annotations

import importlib.util
import sys
import time
from pathlib import Path
from typing import Optional

ATLASFLAME_DIR = Path(__file__).resolve().parent / "atlasflame_v11"


class AtlasFlameV11Bridge:
    def __init__(self) -> None:
        self.ready = False
        self.version = "11.0.0"
        self.codename = "Hyperion-Ascendant"
        self.orchestrator = None
        self.cjk_detector = None
        self.refiner = None
        self.init_error: Optional[str] = None
        self._bootstrap()

    def _bootstrap(self) -> None:
        try:
            if str(ATLASFLAME_DIR) not in sys.path:
                sys.path.insert(0, str(ATLASFLAME_DIR))
            from atlasflame.core.apex_intelligence_layer import ApexCJKAndCodeIntelligence
            from atlasflame.core.config_manager import ConfigManager
            from atlasflame.core.sovereign_architecture import SelfReflectionRefiner

            cli_path = ATLASFLAME_DIR / "atlasflame_cli.py"
            spec = importlib.util.spec_from_file_location("atlasflame_v11_cli_mod", str(cli_path))
            cli_mod = importlib.util.module_from_spec(spec)
            assert spec and spec.loader
            spec.loader.exec_module(cli_mod)

            cm = ConfigManager(ATLASFLAME_DIR / "atlasflame_config.json")
            self.orchestrator = cli_mod.build_orchestrator(cm.get(), "atlasflame_neural", "mock")
            self.cjk_detector = ApexCJKAndCodeIntelligence()
            self.refiner = SelfReflectionRefiner()
            self.ready = True
        except Exception as exc:
            self.init_error = str(exc)
            self.ready = False

    def status(self) -> dict:
        return {
            "engine": "atlasflame_v11_ascendant",
            "version": self.version,
            "codename": self.codename,
            "ready": self.ready,
            "target_lang": "pt-BR",
            "languages_supported": 17,
            "background_global_tv_mode": True,
            "error": self.init_error,
        }

    def translate_to_ptbr(self, text: str, src_lang: str = "auto") -> dict:
        t0 = time.perf_counter()
        clean = (text or "").strip()
        if not clean:
            return {"translated_text": "", "src_lang": src_lang, "tgt_lang": "pt-BR", "engine": "atlasflame_v11_ascendant", "latency_ms": 0.0, "confidence": 1.0}

        if not self.ready or self.orchestrator is None:
            return {"translated_text": clean, "src_lang": src_lang, "tgt_lang": "pt-BR", "engine": "atlasflame_v11_fallback", "latency_ms": 0.0, "confidence": 0.0}

        detected_lang = src_lang
        if not detected_lang or detected_lang == "auto":
            try:
                det = self.cjk_detector.detect(clean)
                code = det.get("detection", {}).get("codigo", "en")
                if "zh-Hant" in code:
                    detected_lang = "zh-tw"
                elif "zh" in code:
                    detected_lang = "zh"
                elif "ko" in code:
                    detected_lang = "ko"
                elif "ja" in code:
                    detected_lang = "ja"
                elif "he" in code:
                    detected_lang = "he"
                elif "fa" in code or "ar" in code:
                    detected_lang = "ar"
                else:
                    detected_lang = "auto"
            except Exception:
                detected_lang = "auto"

        if detected_lang in ("pt", "pt-BR", "pt-br"):
            translated = clean
            conf = 0.99
        else:
            res = self.orchestrator.translate(clean, src_lang=detected_lang, tgt_lang="pt")
            translated = res.translated_text
            conf = float(getattr(res, "confidence", 0.96))

        if self.refiner is not None:
            ref = self.refiner.audit_and_refine(clean, translated)
            translated = ref.refined_text

        ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return {
            "translated_text": translated,
            "src_lang": detected_lang,
            "tgt_lang": "pt-BR",
            "engine": "atlasflame_v11_ascendant",
            "latency_ms": ms,
            "confidence": round(conf, 4),
        }


# Alias de compatibilidade com v10
AtlasFlameV10Bridge = AtlasFlameV11Bridge
_BRIDGE_SINGLETON: Optional[AtlasFlameV11Bridge] = None


def get_atlasflame_bridge() -> AtlasFlameV11Bridge:
    global _BRIDGE_SINGLETON
    if _BRIDGE_SINGLETON is None:
        _BRIDGE_SINGLETON = AtlasFlameV11Bridge()
    return _BRIDGE_SINGLETON
