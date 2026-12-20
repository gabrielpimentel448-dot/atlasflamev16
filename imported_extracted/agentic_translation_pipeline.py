"""
Pipeline Multiagente de Tradução de Alta Precisão (3 Passes):
  Agente 1 (Tradutor): gera tradução inicial fiel.
  Agente 2 (Crítico MQM): audita omissões, falsos cognatos e cumprimento de glossário.
  Agente 3 (Editor Final): aplica as correções da crítica e entrega versão final polida.
"""

import argparse
import json
from typing import Dict, Optional
import httpx


class AgenticTranslationWorkflow:
    def __init__(
        self,
        backend: str = "ollama",
        base_url: str = "http://localhost:11434",
        model: str = "gemma3:4b",
        timeout: float = 120.0,
    ):
        self.backend = backend
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def _call_llm(self, prompt: str, temperature: float = 0.15) -> str:
        with httpx.Client(timeout=self.timeout) as client:
            if self.backend == "ollama":
                r = client.post(
                    f"{self.base_url}/api/generate",
                    json={"model": self.model, "prompt": prompt, "stream": False, "options": {"temperature": temperature}},
                )
                r.raise_for_status()
                return r.json()["response"].strip()
            r = client.post(
                f"{self.base_url}/v1/chat/completions",
                json={"model": self.model, "temperature": temperature, "messages": [{"role": "user", "content": prompt}]},
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"].strip()

    def run(
        self,
        text: str,
        src_lang: str = "Inglês",
        tgt_lang: str = "Português do Brasil",
        domain: str = "geral",
        glossary: Optional[Dict[str, str]] = None,
    ) -> Dict[str, str]:
        glossary_str = (
            "\n".join(f"- {k} => {v}" for k, v in glossary.items()) if glossary else "(nenhum glossário obrigatório)"
        )

        draft_prompt = (
            f"Atue como Tradutor Sênior especialista em domínio '{domain}' ({src_lang} -> {tgt_lang}).\n"
            f"Glossário obrigatório:\n{glossary_str}\n\n"
            f"Retorne APENAS a tradução inicial do texto abaixo:\n{text}"
        )
        draft = self._call_llm(draft_prompt, temperature=0.1)

        critic_prompt = (
            f"Atue como Revisor MQM de tradução ({src_lang} -> {tgt_lang}).\n"
            f"Glossário obrigatório:\n{glossary_str}\n\n"
            f"Original:\n{text}\n\n"
            f"Rascunho traduzido:\n{draft}\n\n"
            "Liste objetivamente em tópicos curtos: (1) erros de sentido/omissões, "
            "(2) violações de glossário, (3) trechos pouco naturais. Se estiver excelente, diga 'SEM_ERROS'."
        )
        critique = self._call_llm(critic_prompt, temperature=0.1)

        if "SEM_ERROS" in critique.upper():
            final_text = draft
        else:
            editor_prompt = (
                f"Atue como Editor Final em {tgt_lang}. Melhore o rascunho aplicando a crítica abaixo.\n"
                f"Original:\n{text}\n\n"
                f"Rascunho:\n{draft}\n\n"
                f"Crítica:\n{critique}\n\n"
                "Retorne APENAS a versão final revisada, sem comentários extras."
            )
            final_text = self._call_llm(editor_prompt, temperature=0.2)

        return {
            "draft_translation": draft,
            "quality_critique": critique,
            "final_translation": final_text,
        }


def main():
    parser = argparse.ArgumentParser(description="Pipeline Multiagente de Tradução (3 Passes)")
    parser.add_argument("--backend", choices=["ollama", "openai_compat"], default="ollama")
    parser.add_argument("--url", default="http://localhost:11434")
    parser.add_argument("--model", default="gemma3:4b")
    parser.add_argument("--src", default="Inglês")
    parser.add_argument("--tgt", default="Português do Brasil")
    parser.add_argument("--domain", default="técnico/literário")
    parser.add_argument("--glossary-json", default=None)
    parser.add_argument("--text", required=True)
    args = parser.parse_args()

    glossary = json.loads(args.glossary_json) if args.glossary_json else None
    wf = AgenticTranslationWorkflow(args.backend, args.url, args.model)
    print(json.dumps(wf.run(args.text, args.src, args.tgt, args.domain, glossary), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
