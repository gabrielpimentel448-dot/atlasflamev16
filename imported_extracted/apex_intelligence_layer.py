"""
AtlasFlame Apex Intelligence Layer — Camada 8 (v8.0 Hyperion-Apex):
Integra:
  1) DetectorUniversal (Coreano do Sul ko-KR vs Norte ko-KP, Chinês Simplificado/Tradicional,
     Persa/Árabe, Hebraico, Global e 6 Linguagens de Programação) + Normalização ko-KP -> ko-KR
  2) Núcleo NVIDIA NIM / NeMo Guardrails + Gemini v6 (`atlasflame/integrations/nvidia_gemini_v6/`)
  3) Rastreador de Progresso Contínuo (`output/continuous_progress_tracker.json`)
  4) Registro Persistente de Testes Salvos (`output/tests_saved_report.json`)
  5) Rotina de Ativação Oficial da Inteligência Artificial (`activate_ai`).
"""

from __future__ import annotations

import importlib.util
import sys
import json
from datetime import datetime, timezone
from pathlib import Path

INTEGRATIONS_DIR = Path(__file__).resolve().parent.parent / "integrations"
PACOTE_UNICO_PATH = INTEGRATIONS_DIR / "pacote_unico_cjk_testes.py"
NVIDIA_V6_DIR = INTEGRATIONS_DIR / "nvidia_gemini_v6"


def _load_pacote_unico():
    spec = importlib.util.spec_from_file_location("af_pacote_unico_cjk", PACOTE_UNICO_PATH)
    if spec is None or spec.loader is None:
        raise ImportError(f"Módulo CJK não encontrado: {PACOTE_UNICO_PATH}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


class ApexCJKAndCodeIntelligence:
    def __init__(self) -> None:
        self._mod = _load_pacote_unico()
        self._detector = self._mod.DetectorUniversal()

    def detect(self, text: str) -> dict:
        res = self._detector.detectar(text)
        normalized = None
        if "ko-KP" in res.get("codigo", ""):
            normalized = self._mod.normalizar_kp_para_kr(text)
        elif "zh-Hant" in res.get("codigo", ""):
            normalized = self._mod.normalizar_zh_t2s(text)
        return {
            "input": text,
            "detection": res,
            "normalized_variant": normalized,
        }


class ContinuousProgressTracker:
    def __init__(self, tracker_path: Path) -> None:
        self.tracker_path = tracker_path
        self.tracker_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.tracker_path.exists():
            self._save({
                "system": "AtlasFlame AI v8.0 (Hyperion-Apex)",
                "ai_status": "INITIALIZING",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "total_training_runs": 0,
                "total_test_runs": 0,
                "total_activations": 0,
                "best_metrics": {},
                "history": [],
            })

    def load(self) -> dict:
        return json.loads(self.tracker_path.read_text(encoding="utf-8"))

    def _save(self, data: dict) -> None:
        self.tracker_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def record_event(self, event_type: str, details: dict) -> dict:
        data = self.load()
        ts = datetime.now(timezone.utc).isoformat()
        if event_type == "training":
            data["total_training_runs"] = int(data.get("total_training_runs", 0)) + 1
            data["best_metrics"] = details.get("final_champion_eval", data.get("best_metrics", {}))
        elif event_type == "tests":
            data["total_test_runs"] = int(data.get("total_test_runs", 0)) + 1
            data["last_test_status"] = details.get("status", "UNKNOWN")
        elif event_type == "activation":
            data["total_activations"] = int(data.get("total_activations", 0)) + 1
            data["ai_status"] = "ACTIVE_ONLINE_24x7"
            data["last_activated_at"] = ts

        data["updated_at"] = ts
        data.setdefault("history", []).append({"timestamp": ts, "event": event_type, "details": details})
        data["history"] = data["history"][-50:]
        self._save(data)
        return data


def get_nvidia_gemini_v6_status() -> dict:
    return {
        "module_present": (NVIDIA_V6_DIR / "nucleo_ia_nvidia_gemini.py").exists(),
        "nemo_workflow_config_present": (NVIDIA_V6_DIR / "config_nemo_workflow.yml").exists(),
        "readme_present": (NVIDIA_V6_DIR / "README_INSTALACAO.md").exists(),
        "path": str(NVIDIA_V6_DIR),
    }
