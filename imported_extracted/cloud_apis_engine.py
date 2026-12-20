"""
Adaptador Unificado de APIs de Nuvem (Google Gemini, DeepSeek, DeepL, OpenRouter, OpenAI)
conectado diretamente ao Cofre Criptografado AEAD (`SecretResolver`), com:
  - Token-Bucket Rate Limiter + Retry com Backoff Exponencial
  - Fallback automático entre provedores cujas chaves estejam seladas no Cofre (ex.: Gemini -> DeepSeek -> DeepL)
  - Zero dependências além de `requests`.
"""

from __future__ import annotations

import time
import requests

from atlasflame.core.domain_router import TokenBucketRateLimiter
from atlasflame.core.languages import get_language_spec, normalize_lang_code
from atlasflame.engines.base import TranslationEngine, TranslationRequest
from atlasflame.security.secret_resolver import SecretResolver

PROVIDER_DEFAULTS: dict[str, dict[str, str]] = {
    "gemini": {
        "key_name": "GEMINI_API_KEY",
        "model": "gemini-2.5-flash",
        "endpoint": "",
    },
    "deepseek": {
        "key_name": "DEEPSEEK_API_KEY",
        "model": "deepseek-chat",
        "endpoint": "https://api.deepseek.com/v1/chat/completions",
    },
    "deepl": {
        "key_name": "DEEPL_API_KEY",
        "model": "deepl",
        "endpoint": "https://api-free.deepl.com/v2/translate",
    },
    "openrouter": {
        "key_name": "OPENROUTER_API_KEY",
        "model": "qwen/qwen-2.5-72b-instruct",
        "endpoint": "https://openrouter.ai/api/v1/chat/completions",
    },
    "openai": {
        "key_name": "OPENAI_API_KEY",
        "model": "gpt-4o-mini",
        "endpoint": "https://api.openai.com/v1/chat/completions",
    },
}


class CloudAPIEngine(TranslationEngine):
    name = "cloud_api"

    def __init__(
        self,
        provider: str = "gemini",
        api_key_env: str = "GEMINI_API_KEY",
        model: str = "gemini-2.5-flash",
        endpoint: str = "",
        fallback_providers: list[str] | None = None,
        max_retries: int = 3,
        rate_per_sec: float = 8.0,
        timeout_sec: float = 20.0,
        secret_resolver: SecretResolver | None = None,
    ) -> None:
        self.provider = provider.lower()
        self.api_key_env = api_key_env
        self.model = model
        self.endpoint = endpoint
        self.fallback_providers = list(fallback_providers or ["deepseek", "deepl", "openrouter"])
        self.max_retries = max(1, max_retries)
        self.timeout_sec = timeout_sec
        self.secret_resolver = secret_resolver or SecretResolver()
        self.limiter = TokenBucketRateLimiter(rate_per_sec=rate_per_sec, capacity=max(2.0, rate_per_sec * 2))
        self.last_provider_used = self.provider

    def _resolve_provider_key(self, prov: str) -> str | None:
        key_name = self.api_key_env if prov == self.provider else PROVIDER_DEFAULTS.get(prov, {}).get("key_name", "")
        if not key_name:
            return None
        return self.secret_resolver.get(key_name)

    def _get_key(self) -> str:
        key = self._resolve_provider_key(self.provider)
        if not key:
            raise RuntimeError(
                f"Chave '{self.api_key_env}' não encontrada no Cofre Criptografado nem nas variáveis de ambiente."
            )
        return key

    def build_request_spec(
        self,
        req: TranslationRequest,
        api_key: str,
        provider_override: str | None = None,
    ) -> tuple[str, dict, dict]:
        prov = (provider_override or self.provider).lower()
        defaults = PROVIDER_DEFAULTS.get(prov, PROVIDER_DEFAULTS["openrouter"])
        model = self.model if prov == self.provider else defaults["model"]
        endpoint = self.endpoint if prov == self.provider else defaults["endpoint"]

        src_spec = get_language_spec(req.src_lang)
        tgt_spec = get_language_spec(req.tgt_lang)
        gloss = ""
        if req.glossary:
            gloss = "\nGlossário obrigatório: " + ", ".join(f"{k}={v}" for k, v in req.glossary.items())
        prompt = (
            f"Traduza de {src_spec.name_pt} para {tgt_spec.name_pt} de forma natural e precisa."
            f"{gloss}\nRetorne APENAS a tradução:\n{req.text}"
        )

        if prov == "deepl":
            url = endpoint or "https://api-free.deepl.com/v2/translate"
            tgt_code = "PT-BR" if normalize_lang_code(req.tgt_lang) == "pt" else req.tgt_lang.upper()
            return (
                url,
                {"Authorization": f"DeepL-Auth-Key {api_key}", "Content-Type": "application/json"},
                {"text": [req.text], "target_lang": tgt_code},
            )

        if prov == "gemini":
            url = (
                endpoint
                or f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            )
            return (
                url,
                {"Content-Type": "application/json"},
                {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.2}},
            )

        url = endpoint or defaults["endpoint"]
        return (
            url,
            {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
            },
        )

    @staticmethod
    def _extract_text(prov: str, data: dict) -> str:
        if prov == "deepl":
            return str(data["translations"][0]["text"]).strip()
        if prov == "gemini":
            return str(data["candidates"][0]["content"]["parts"][0]["text"]).strip()
        return str(data["choices"][0]["message"]["content"]).strip()

    def _call_single_provider(self, prov: str, api_key: str, req: TranslationRequest) -> str:
        url, headers, payload = self.build_request_spec(req, api_key, provider_override=prov)
        last_exc: Exception | None = None
        for attempt in range(self.max_retries):
            self.limiter.acquire(1.0)
            try:
                resp = requests.post(url, headers=headers, json=payload, timeout=self.timeout_sec)
                resp.raise_for_status()
                self.last_provider_used = prov
                return self._extract_text(prov, resp.json())
            except Exception as exc:
                last_exc = exc
                if attempt + 1 < self.max_retries:
                    time.sleep(0.35 * (2 ** attempt))
        raise RuntimeError(f"Provedor '{prov}' falhou após {self.max_retries} tentativas: {last_exc}")

    def translate(self, req: TranslationRequest) -> str:
        order = [self.provider] + [p.lower() for p in self.fallback_providers if p.lower() != self.provider]
        errors: list[str] = []

        for prov in order:
            key = self._resolve_provider_key(prov)
            if not key:
                errors.append(f"{prov}: chave não configurada no cofre/env")
                continue
            try:
                return self._call_single_provider(prov, key, req)
            except Exception as exc:
                errors.append(str(exc))

        raise RuntimeError("CloudAPIEngine sem provedor disponível:\n  - " + "\n  - ".join(errors))
