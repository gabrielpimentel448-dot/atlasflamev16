"""
Motor LibreTranslate (API Self-Hosted / Local) + Argos Translate (Offline Python)
conectado ao Cofre Criptografado AEAD via `SecretResolver`.
"""

from __future__ import annotations

import requests

from atlasflame.core.languages import normalize_lang_code
from atlasflame.engines.base import TranslationEngine, TranslationRequest
from atlasflame.security.secret_resolver import SecretResolver


class LibreTranslateArgosEngine(TranslationEngine):
    name = "libretranslate"

    def __init__(
        self,
        mode: str = "http",
        endpoint: str = "http://127.0.0.1:5000/translate",
        api_key_env: str = "LIBRETRANSLATE_API_KEY",
        timeout_sec: float = 12.0,
        secret_resolver: SecretResolver | None = None,
    ) -> None:
        self.mode = mode
        self.endpoint = endpoint
        self.api_key_env = api_key_env
        self.secret_resolver = secret_resolver or SecretResolver()
        self.timeout_sec = timeout_sec

    @staticmethod
    def map_code(code: str) -> str:
        norm = normalize_lang_code(code)
        if norm in {"zh-tw", "zh-hant"}:
            return "zt"
        return norm

    def translate(self, req: TranslationRequest) -> str:
        src = self.map_code(req.src_lang)
        tgt = self.map_code(req.tgt_lang)

        if self.mode == "argos":
            try:
                import argostranslate.translate as argos_tr
            except ImportError as exc:
                raise RuntimeError("Instale 'argostranslate' para tradução offline Argos.") from exc
            return str(argos_tr.translate(req.text, src, tgt)).strip()

        payload = {"q": req.text, "source": src, "target": tgt, "format": "text"}
        api_key = self.secret_resolver.get(self.api_key_env, default="")
        if api_key:
            payload["api_key"] = api_key
        resp = requests.post(self.endpoint, json=payload, timeout=self.timeout_sec)
        resp.raise_for_status()
        data = resp.json()
        return str(data.get("translatedText", "")).strip()
