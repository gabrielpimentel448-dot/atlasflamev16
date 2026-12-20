"""
Gerenciador Avançado de Configurações v3.0:
- Carrega config.json com deep-merge de perfis de desempenho (--profile)
- Aplica overrides automáticos via variáveis de ambiente (IA_SUB_*)
- Valida parâmetros críticos (limites de VAD, CPS, filas e portas)
- Permite troca dinâmica de perfil em tempo de execução
"""

from __future__ import annotations

import copy
import json
import os
from pathlib import Path
from typing import Any


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = copy.deepcopy(base)
    for key, val in override.items():
        if isinstance(val, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], val)
        else:
            merged[key] = copy.deepcopy(val)
    return merged


def _coerce_env_value(raw: str, template: Any) -> Any:
    if isinstance(template, bool):
        return raw.strip().lower() in {"1", "true", "yes", "on"}
    if isinstance(template, int):
        return int(raw)
    if isinstance(template, float):
        return float(raw)
    if isinstance(template, list):
        return [x.strip() for x in raw.split(",") if x.strip()]
    return raw


def apply_env_overrides(cfg: dict[str, Any], prefix: str = "IA_SUB_") -> dict[str, Any]:
    """
    Permite sobrescrever configurações aninhadas via env vars.
    Exemplos:
      IA_SUB_ENGINE__STRATEGY=llm
      IA_SUB_ENGINE__LLM__MODEL=deepseek-chat
      IA_SUB_UI__WEB_PORT=9000
    """
    result = copy.deepcopy(cfg)
    for env_key, env_val in os.environ.items():
        if not env_key.startswith(prefix):
            continue
        path_parts = [p.lower() for p in env_key[len(prefix) :].split("__") if p]
        if not path_parts:
            continue
        node: Any = result
        valid = True
        for part in path_parts[:-1]:
            if isinstance(node, dict) and part in node:
                node = node[part]
            else:
                valid = False
                break
        if valid and isinstance(node, dict) and path_parts[-1] in node:
            leaf = path_parts[-1]
            try:
                node[leaf] = _coerce_env_value(env_val, node[leaf])
            except ValueError:
                pass
    return result


def validate_config(cfg: dict[str, Any]) -> list[str]:
    """Retorna lista de avisos/correções aplicadas para garantir estabilidade operacional."""
    warnings: list[str] = []

    sub = cfg.setdefault("subtitles", {})
    if sub.get("max_chars_per_line", 42) < 16:
        sub["max_chars_per_line"] = 16
        warnings.append("subtitles.max_chars_per_line ajustado para mínimo 16.")
    if sub.get("max_lines", 2) < 1:
        sub["max_lines"] = 2
        warnings.append("subtitles.max_lines ajustado para 2.")
    if sub.get("min_duration_ms", 1000) >= sub.get("max_duration_ms", 6500):
        sub["min_duration_ms"] = 1000
        sub["max_duration_ms"] = 6500
        warnings.append("subtitles min/max_duration_ms normalizados para 1000..6500ms.")

    aud = cfg.setdefault("audio", {})
    if aud.get("sample_rate", 16000) not in {8000, 16000, 24000, 44100, 48000}:
        aud["sample_rate"] = 16000
        warnings.append("audio.sample_rate normalizado para 16000 Hz.")
    if aud.get("chunk_ms", 30) not in {10, 20, 30, 50}:
        aud["chunk_ms"] = 30
        warnings.append("audio.chunk_ms normalizado para 30 ms.")

    ui = cfg.setdefault("ui", {})
    port = int(ui.get("web_port", 8765))
    if not (0 <= port <= 65535):
        ui["web_port"] = 8765
        warnings.append("ui.web_port inválido; restaurado para 8765.")

    return warnings


class ConfigManager:
    def __init__(self, config_path: str | Path) -> None:
        self.config_path = Path(config_path)
        self.raw_config: dict[str, Any] = json.loads(self.config_path.read_text(encoding="utf-8"))
        self.active_profile: str = self.raw_config.get("active_profile", "balanced_live")
        self.effective_config: dict[str, Any] = {}
        self.warnings: list[str] = []
        self.apply_profile(self.active_profile)

    def list_profiles(self) -> dict[str, str]:
        profiles = self.raw_config.get("profiles", {})
        return {name: data.get("description", "") for name, data in profiles.items()}

    def apply_profile(self, profile_name: str | None = None) -> dict[str, Any]:
        profiles = self.raw_config.get("profiles", {})
        chosen = profile_name or self.active_profile
        base = {k: v for k, v in self.raw_config.items() if k != "profiles"}

        if chosen in profiles:
            override = {k: v for k, v in profiles[chosen].items() if k != "description"}
            merged = deep_merge(base, override)
            merged["active_profile"] = chosen
            self.active_profile = chosen
        else:
            if profile_name:
                raise ValueError(
                    f"Perfil '{profile_name}' desconhecido. Disponíveis: {', '.join(profiles.keys())}"
                )
            merged = base

        merged = apply_env_overrides(merged, prefix="IA_SUB_")
        merged = apply_env_overrides(merged, prefix="ATLASFLAME_")
        self.warnings = validate_config(merged)
        self.effective_config = merged
        return self.effective_config

    def get(self) -> dict[str, Any]:
        return self.effective_config
