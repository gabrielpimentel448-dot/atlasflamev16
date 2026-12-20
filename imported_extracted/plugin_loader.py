"""
AtlasFlame Plugin Loader v4.0 (com Blindagem AST Sandbox + Verificação Ed25519):
Carrega automaticamente plugins Python colocados em `atlasflame/plugins/custom_*.py`,
bloqueando qualquer plugin com código perigoso detectado pelo PluginSecurityGuard.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Callable

from atlasflame.engines.base import TranslationEngine
from atlasflame.security.anti_hacker_shield import PluginSecurityGuard


class PluginRegistry:
    def __init__(self, strict_sandbox: bool = True) -> None:
        self.strict_sandbox = strict_sandbox
        self.engines: dict[str, TranslationEngine] = {}
        self.post_hooks: list[Callable[[str, str, str], str]] = []
        self.loaded_files: list[str] = []
        self.blocked_files: list[dict] = []

    def register_engine(self, engine: TranslationEngine) -> None:
        self.engines[engine.name] = engine

    def register_post_hook(self, fn: Callable[[str, str, str], str]) -> None:
        self.post_hooks.append(fn)

    def discover_and_load(self, plugins_dir: Path) -> list[str]:
        if not plugins_dir.exists():
            return []
        for py_file in sorted(plugins_dir.glob("custom_*.py")):
            if self.strict_sandbox:
                safe, violations = PluginSecurityGuard.inspect_plugin_source(py_file)
                if not safe:
                    self.blocked_files.append({"file": py_file.name, "violations": violations})
                    continue

            spec = importlib.util.spec_from_file_location(f"atlasflame_plugin_{py_file.stem}", py_file)
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                if hasattr(mod, "register") and callable(mod.register):
                    mod.register(self)
                    self.loaded_files.append(py_file.name)
        return list(self.loaded_files)
