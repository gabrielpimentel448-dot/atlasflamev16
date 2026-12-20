#!/usr/bin/env python3
"""
Motor Agêntico de Tradução com Reflexão em 3 Etapas (inspirado em andrewyng/translation-agent).
Compatível com qualquer endpoint padrão OpenAI: Ollama local, DeepSeek, Qwen (DashScope), vLLM, LM Studio, etc.

Dependências:
    pip install openai

Exemplos de uso:
    # Usando Ollama local com Qwen2.5:
    python scripts/tradutor_agentico_reflexao.py \
        --texto "画蛇添足这个成语用来形容做了多余的事。" \
        --base-url http://localhost:11434/v1 \
        --modelo qwen2.5:14b

    # Usando variável de ambiente OPENAI_API_KEY (ex.: DeepSeek):
    export OPENAI_API_KEY="sua_chave"
    python scripts/tradutor_agentico_reflexao.py \
        --base-url https://api.deepseek.com/v1 \
        --modelo deepseek-chat \
        --texto "人工智能正在深刻改变软件工程。"
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from openai import OpenAI


class TradutorAgenticoReflexao:
    def __init__(
        self,
        base_url: str = "http://localhost:11434/v1",
        api_key: str | None = None,
        modelo: str = "qwen2.5:14b",
        temperature: float = 0.3,
    ) -> None:
        self.client = OpenAI(
            base_url=base_url,
            api_key=api_key or os.getenv("OPENAI_API_KEY", "ollama"),
        )
        self.modelo = modelo
        self.temperature = temperature

    def _chamar_llm(self, prompt: str, system: str = "Você é um tradutor profissional bilíngue de chinês e português.") -> str:
        resp = self.client.chat.completions.create(
            model=self.modelo,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            temperature=self.temperature,
        )
        return (resp.choices[0].message.content or "").strip()

    def traduzir(
        self,
        texto_zh: str,
        estilo: str = "natural, literário e fluente em Português do Brasil",
        glossario: dict[str, str] | None = None,
        verbose: bool = False,
    ) -> dict[str, str]:
        bloco_glossario = ""
        if glossario:
            pares = "\n".join(f"- {k} -> {v}" for k, v in glossario.items())
            bloco_glossario = f"\nRespeite rigorosamente este glossário:\n{pares}\n"

        # Etapa 1: Tradução inicial
        rascunho = self._chamar_llm(
            f"Traduza o texto chinês abaixo para Português do Brasil ({estilo})."
            f"{bloco_glossario}"
            f"Retorne APENAS a tradução:\n\n{texto_zh}"
        )

        # Etapa 2: Reflexão e autocrítica
        critica = self._chamar_llm(
            f"Revise a tradução abaixo como um especialista sênior em chinês e português brasileiro.\n"
            f"Texto original (ZH):\n{texto_zh}\n\n"
            f"Tradução inicial (PT-BR):\n{rascunho}\n"
            f"{bloco_glossario}\n"
            f"Liste de forma objetiva erros de sentido, literalismos, expressões idiomáticas (chengyu) "
            f"mal adaptadas, problemas de registro/tom e sugestões concretas de melhoria."
        )

        # Etapa 3: Reescrita final refinada
        final = self._chamar_llm(
            f"Produza a versão final refinada em Português do Brasil ({estilo}) aplicando as sugestões abaixo.\n"
            f"{bloco_glossario}"
            f"Original (ZH):\n{texto_zh}\n\n"
            f"Rascunho:\n{rascunho}\n\n"
            f"Crítica e sugestões:\n{critica}\n\n"
            f"Retorne APENAS a tradução final aprimorada, sem explicações."
        )

        if verbose:
            print("=== ETAPA 1: RASCUNHO ===\n" + rascunho)
            print("\n=== ETAPA 2: CRÍTICA ===\n" + critica)
            print("\n=== ETAPA 3: VERSÃO FINAL ===\n" + final)

        return {"rascunho": rascunho, "critica": critica, "final": final}


def main() -> None:
    parser = argparse.ArgumentParser(description="Motor Agêntico de Tradução com Reflexão (ZH -> PT-BR)")
    parser.add_argument("--base-url", default="http://localhost:11434/v1", help="URL base OpenAI/Ollama/DeepSeek")
    parser.add_argument("--api-key", default=None, help="Chave de API (ou use env OPENAI_API_KEY)")
    parser.add_argument("--modelo", default="qwen2.5:14b", help="Nome do modelo no provedor")
    parser.add_argument("--estilo", default="natural e fluente em Português do Brasil", help="Diretriz de estilo")
    parser.add_argument("--texto", default="画蛇添足这个成语用来形容做了多余的事。", help="Texto em chinês")
    parser.add_argument("--arquivo", type=Path, default=None, help="Arquivo .txt em chinês")
    parser.add_argument("--glossario", type=Path, default=None, help="Arquivo JSON de glossário")
    parser.add_argument("--verbose", action="store_true", help="Exibe rascunho e crítica além da versão final")
    args = parser.parse_args()

    glossario = None
    if args.glossario and args.glossario.exists():
        glossario = json.loads(args.glossario.read_text(encoding="utf-8"))

    texto_entrada = args.arquivo.read_text(encoding="utf-8") if args.arquivo else args.texto

    motor = TradutorAgenticoReflexao(
        base_url=args.base_url,
        api_key=args.api_key,
        modelo=args.modelo,
    )
    resultado = motor.traduzir(
        texto_zh=texto_entrada,
        estilo=args.estilo,
        glossario=glossario,
        verbose=args.verbose,
    )
    if not args.verbose:
        print(resultado["final"])


if __name__ == "__main__":
    main()
