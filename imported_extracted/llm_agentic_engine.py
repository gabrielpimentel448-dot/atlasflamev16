"""
Motor LLM v4.5 compatível com Ollama local, DeepSeek, Qwen, vLLM e OpenAI:
- Conectado diretamente ao Cofre Criptografado AEAD via `SecretResolver`
- Funciona via `requests` nativo (sem depender obrigatoriamente da lib `openai`)
- Auto-detecção de modelos instalados no Ollama local (`/api/tags`)
- Dois perfis: 'rapido' (1 passo) e 'reflexao' (3 etapas: Rascunho -> Crítica -> Refino)
"""

from __future__ import annotations

import requests

from atlasflame.core.languages import get_language_spec
from atlasflame.engines.base import TranslationEngine, TranslationRequest
from atlasflame.security.secret_resolver import SecretResolver


class LLMAgenticEngine(TranslationEngine):
    name = "llm"

    def __init__(
        self,
        base_url: str = "http://localhost:11434/v1",
        api_key: str | None = None,
        api_key_env: str = "OPENAI_API_KEY",
        model: str = "qwen2.5:7b",
        mode: str = "rapido",
        temperature: float = 0.2,
        timeout_sec: float = 20.0,
        secret_resolver: SecretResolver | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key_env = api_key_env
        self._explicit_key = api_key
        self.secret_resolver = secret_resolver or SecretResolver()
        self.model = model
        self.mode = mode
        self.temperature = temperature
        self.timeout_sec = timeout_sec

    def _resolve_api_key(self) -> str:
        if self._explicit_key:
            return self._explicit_key
        return self.secret_resolver.get(self.api_key_env, default="ollama") or "ollama"

    def probe_ollama_models(self, timeout: float = 2.0) -> list[str]:
        """Consulta `/api/tags` do Ollama local retornando os modelos instalados."""
        root_url = self.base_url[:-3] if self.base_url.endswith("/v1") else self.base_url
        try:
            r = requests.get(f"{root_url}/api/tags", timeout=timeout)
            r.raise_for_status()
            models = r.json().get("models", [])
            return [str(m.get("name", "")) for m in models if m.get("name")]
        except Exception:
            return []

    def _call(self, system: str, user: str) -> str:
        api_key = self._resolve_api_key()
        url = f"{self.base_url}/chat/completions"
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": self.temperature,
        }
        resp = requests.post(url, headers=headers, json=payload, timeout=self.timeout_sec)
        resp.raise_for_status()
        data = resp.json()
        return str(data["choices"][0]["message"]["content"] or "").strip()

    def translate(self, req: TranslationRequest) -> str:
        src_spec = get_language_spec(req.src_lang)
        tgt_spec = get_language_spec(req.tgt_lang)

        glossary_block = ""
        if req.glossary:
            pairs = "\n".join(f"- {k} => {v}" for k, v in req.glossary.items())
            glossary_block = f"\nUse obrigatoriamente este glossário:\n{pairs}\n"

        context_block = ""
        if req.context:
            hist = "\n".join(f"[{o}] -> [{t}]" for o, t in req.context[-4:])
            context_block = f"\nContexto das falas anteriores (apenas referência, não retraduza):\n{hist}\n"

        system_prompt = (
            f"Você é um legendador profissional especialista em traduzir {src_spec.name_pt} "
            f"para {tgt_spec.name_pt} natural, coloquial e conciso para legendas de vídeo. "
            "Preserve placeholders como __TAG0__ exatamente intactos. "
            "Retorne APENAS a legenda traduzida, sem notas ou aspas extras."
        )

        draft = self._call(
            system_prompt,
            f"{context_block}{glossary_block}Traduza esta legenda:\n{req.text}",
        )

        if self.mode != "reflexao":
            return draft

        critique = self._call(
            "Você é revisor sênior de legendas em Português do Brasil.",
            f"Original ({src_spec.name_pt}): {req.text}\n"
            f"Tradução inicial: {draft}\n"
            f"{glossary_block}"
            "Aponte brevemente literalismos, erros de sentido, expressões idiomáticas mal adaptadas ou excesso de tamanho.",
        )

        refined = self._call(
            system_prompt,
            f"Aprimore a tradução aplicando a crítica abaixo. Retorne APENAS a legenda final.\n"
            f"Original: {req.text}\nRascunho: {draft}\nCrítica: {critique}",
        )
        return refined or draft
