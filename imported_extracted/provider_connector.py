"""
AtlasFlame Provider Connector (Ollama Local, Google Gemini, DeepSeek, DeepL, OpenRouter):
- Conecta credenciais reais selando todas as chaves no Cofre Criptografado AES-256-GCM (nunca em JSON aberto!)
- Atualiza apenas metadados públicos (nome do provedor, modelo, endpoint) no `atlasflame_config.json`
- Detecta automaticamente modelos instalados no Ollama local (`/api/tags`)
- Expõe status seguro com chaves mascaradas e auditoria na cadeia hash anti-tampering.
"""

from __future__ import annotations

import json
from pathlib import Path

import requests

from atlasflame.engines.cloud_apis_engine import PROVIDER_DEFAULTS
from atlasflame.security.crypto_vault import AtlasFlameCryptoVault
from atlasflame.security.secret_resolver import SecretResolver, mask_secret


class ProviderConnector:
    def __init__(
        self,
        config_path: Path,
        vault: AtlasFlameCryptoVault,
        shield=None,
    ) -> None:
        self.config_path = config_path
        self.vault = vault
        self.resolver = SecretResolver(vault)
        self.shield = shield

    def connect(
        self,
        provider: str,
        api_key: str = "",
        model: str = "",
        base_url: str = "",
        set_primary: bool = True,
    ) -> dict:
        prov = provider.strip().lower()
        cfg = json.loads(self.config_path.read_text(encoding="utf-8"))

        if prov == "ollama":
            url = (base_url or cfg["engine"]["llm"].get("base_url") or "http://127.0.0.1:11434/v1").rstrip("/")
            if not url.endswith("/v1"):
                url = url + "/v1"
            chosen_model = model or cfg["engine"]["llm"].get("model", "qwen2.5:7b")
            cfg["engine"]["llm"]["base_url"] = url
            cfg["engine"]["llm"]["model"] = chosen_model
            if set_primary:
                order = [e for e in cfg["engine"]["fallback_order"] if e != "llm"]
                cfg["engine"]["fallback_order"] = ["llm"] + order
            self.config_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
            if self.shield:
                self.shield.audit.log_event("provider_connected", "INFO", "local", f"Ollama conectado ({url} | modelo={chosen_model})")
            return {
                "connected": True,
                "provider": "ollama",
                "base_url": url,
                "model": chosen_model,
                "key_storage": "local_no_key_needed",
                "installed_models": self.probe_ollama(url),
            }

        if prov not in PROVIDER_DEFAULTS:
            raise ValueError(f"Provedor '{prov}' não suportado. Use: ollama, gemini, deepseek, deepl, openrouter, openai.")

        defaults = PROVIDER_DEFAULTS[prov]
        key_name = defaults["key_name"]
        if api_key.strip():
            self.vault.set_secret(key_name, api_key.strip())

        chosen_model = model or defaults["model"]
        chosen_endpoint = base_url or defaults["endpoint"]

        # Salva apenas metadados públicos (NUNCA a chave de API) no atlasflame_config.json
        if set_primary:
            cfg["engine"]["cloud_api"]["provider"] = prov
            cfg["engine"]["cloud_api"]["api_key_env"] = key_name
            cfg["engine"]["cloud_api"]["model"] = chosen_model
            cfg["engine"]["cloud_api"]["endpoint"] = chosen_endpoint
            fb = [p for p in cfg["engine"]["cloud_api"].get("fallback_providers", ["deepseek", "deepl", "openrouter"]) if p != prov]
            cfg["engine"]["cloud_api"]["fallback_providers"] = fb
            order = [e for e in cfg["engine"]["fallback_order"] if e != "cloud_api"]
            cfg["engine"]["fallback_order"] = ["cloud_api"] + order
        else:
            fb = list(cfg["engine"]["cloud_api"].get("fallback_providers", []))
            if prov != cfg["engine"]["cloud_api"].get("provider") and prov not in fb:
                fb.append(prov)
                cfg["engine"]["cloud_api"]["fallback_providers"] = fb

        self.config_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

        if self.shield:
            self.shield.audit.log_event(
                "provider_connected",
                "INFO",
                "local",
                f"Provedor '{prov}' conectado com chave selada no Cofre AEAD ({self.vault.cipher_name})",
            )

        stored_val = self.resolver.get(key_name)
        return {
            "connected": bool(stored_val),
            "provider": prov,
            "model": chosen_model,
            "key_name": key_name,
            "key_source": self.resolver.source_of(key_name),
            "key_masked": mask_secret(stored_val),
            "vault_cipher": self.vault.cipher_name,
            "primary_cloud_provider": cfg["engine"]["cloud_api"]["provider"],
        }

    @staticmethod
    def probe_ollama(base_url: str = "http://127.0.0.1:11434/v1", timeout: float = 1.5) -> list[str]:
        root = base_url.rstrip("/")
        if root.endswith("/v1"):
            root = root[:-3]
        try:
            r = requests.get(f"{root}/api/tags", timeout=timeout)
            r.raise_for_status()
            return [str(m.get("name")) for m in r.json().get("models", []) if m.get("name")]
        except Exception:
            return []

    def get_providers_status(self, check_ollama: bool = True) -> dict:
        cfg = json.loads(self.config_path.read_text(encoding="utf-8"))
        llm_url = cfg["engine"]["llm"].get("base_url", "http://localhost:11434/v1")
        ollama_models = self.probe_ollama(llm_url) if check_ollama else []

        providers: dict[str, dict] = {
            "atlasflame_neural": {
                "ready": True,
                "mode": "100%_offline_cpu_ignis_v4",
                "source": "built_in",
            },
            "ollama": {
                "ready": len(ollama_models) > 0,
                "base_url": llm_url,
                "configured_model": cfg["engine"]["llm"].get("model", "qwen2.5:7b"),
                "installed_models": ollama_models,
            },
        }

        for prov, meta in PROVIDER_DEFAULTS.items():
            kname = meta["key_name"]
            val = self.resolver.get(kname)
            providers[prov] = {
                "ready": bool(val),
                "key_name": kname,
                "source": self.resolver.source_of(kname),
                "key_masked": mask_secret(val),
                "default_model": meta["model"],
                "is_primary_cloud": cfg["engine"]["cloud_api"].get("provider") == prov,
            }

        return {
            "vault_cipher": self.vault.cipher_name,
            "primary_cloud_provider": cfg["engine"]["cloud_api"].get("provider"),
            "fallback_order": cfg["engine"]["fallback_order"],
            "providers": providers,
        }
