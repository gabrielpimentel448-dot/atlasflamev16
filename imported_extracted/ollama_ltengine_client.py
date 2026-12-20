"""
Cliente Tradutor para LLMs Open-Source locais:
  - Ollama (/api/generate)
  - OpenAI-compatible local servers (vLLM, llama.cpp server, LM Studio, SGLang -> /v1/chat/completions)
  - LibreTranslate / LTEngine (/translate)
"""

import argparse
import json
from typing import Dict, List, Optional
import httpx


class LocalLLMTranslator:
    def __init__(
        self,
        backend: str = "ollama",
        base_url: str = "http://localhost:11434",
        model: str = "gemma3:4b",
        api_key: str = "local-token",
        timeout: float = 120.0,
    ):
        self.backend = backend.lower()
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.timeout = timeout

    def build_prompt(
        self,
        text: str,
        src_lang: str,
        tgt_lang: str,
        glossary: Optional[Dict[str, str]] = None,
        tone: str = "natural e fluente",
    ) -> str:
        glossary_block = ""
        if glossary:
            lines = [f"- {k} => {v}" for k, v in glossary.items()]
            glossary_block = "Glossário obrigatório (respeite exatamente):\n" + "\n".join(lines) + "\n\n"

        return (
            f"Você é um tradutor profissional especializado de {src_lang} para {tgt_lang}.\n"
            f"Estilo: {tone}.\n"
            "Regras:\n"
            "1. Retorne APENAS o texto traduzido, sem explicações nem aspas extras.\n"
            "2. Preserve intactas tags HTML, blocos de código, placeholders como {var} e marcações Markdown.\n"
            f"{glossary_block}"
            f"Texto original:\n{text}"
        )

    def translate(
        self,
        text: str,
        src_lang: str = "Inglês",
        tgt_lang: str = "Português do Brasil",
        glossary: Optional[Dict[str, str]] = None,
        tone: str = "natural e fluente",
    ) -> str:
        if self.backend == "ollama":
            prompt = self.build_prompt(text, src_lang, tgt_lang, glossary, tone)
            payload = {"model": self.model, "prompt": prompt, "stream": False, "options": {"temperature": 0.1}}
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post(f"{self.base_url}/api/generate", json=payload)
                resp.raise_for_status()
                return resp.json()["response"].strip()

        if self.backend == "openai_compat":
            prompt = self.build_prompt(text, src_lang, tgt_lang, glossary, tone)
            payload = {
                "model": self.model,
                "temperature": 0.1,
                "messages": [{"role": "user", "content": prompt}],
            }
            headers = {"Authorization": f"Bearer {self.api_key}"}
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post(f"{self.base_url}/v1/chat/completions", json=payload, headers=headers)
                resp.raise_for_status()
                return resp.json()["choices"][0]["message"]["content"].strip()

        if self.backend in ("libretranslate", "ltengine"):
            payload = {"q": text, "source": src_lang, "target": tgt_lang, "format": "text"}
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post(f"{self.base_url}/translate", json=payload)
                resp.raise_for_status()
                return resp.json()["translatedText"]

        raise ValueError(f"Backend desconhecido: {self.backend}")

    def translate_batch(
        self,
        texts: List[str],
        src_lang: str = "Inglês",
        tgt_lang: str = "Português do Brasil",
        glossary: Optional[Dict[str, str]] = None,
    ) -> List[str]:
        return [self.translate(t, src_lang, tgt_lang, glossary=glossary) for t in texts]


def main():
    parser = argparse.ArgumentParser(description="Cliente Tradutor Ollama / vLLM / llama.cpp / LTEngine")
    parser.add_argument("--backend", choices=["ollama", "openai_compat", "ltengine", "libretranslate"], default="ollama")
    parser.add_argument("--url", default="http://localhost:11434")
    parser.add_argument("--model", default="gemma3:4b")
    parser.add_argument("--src", default="en")
    parser.add_argument("--tgt", default="pt")
    parser.add_argument("--tone", default="natural e fluente")
    parser.add_argument("--glossary-json", default=None)
    parser.add_argument("--text", required=True)
    args = parser.parse_args()

    glossary = json.loads(args.glossary_json) if args.glossary_json else None
    client = LocalLLMTranslator(backend=args.backend, base_url=args.url, model=args.model)
    print(client.translate(args.text, args.src, args.tgt, glossary=glossary, tone=args.tone))


if __name__ == "__main__":
    main()
