#!/usr/bin/env python3
"""
Tradução local do chinês usando modelos dedicados da Tencent
(HY-MT1.5-1.8B ou Hunyuan-MT-7B) com suporte a glossário fixo.

Dependências:
    pip install -U transformers torch accelerate

Exemplo de uso:
    python scripts/tradutor_hunyuan_glossario.py \
        --texto "这位剑修突破了元婴期，震惊了整个宗门。" \
        --glossario glossario_exemplo_zh_pt.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

DEFAULT_MODEL = "tencent/HY-MT1.5-1.8B"  # Alternativa maior: "tencent/Hunyuan-MT-7B"


class TradutorHunyuan:
    def __init__(self, model_id: str = DEFAULT_MODEL) -> None:
        self.model_id = model_id
        self.tokenizer = AutoTokenizer.from_pretrained(model_id)
        dtype = torch.bfloat16 if torch.cuda.is_available() else torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(
            model_id,
            torch_dtype=dtype,
            device_map="auto",
        )

    def traduzir(
        self,
        texto_zh: str,
        idioma_destino: str = "Portuguese",
        glossario: dict[str, str] | None = None,
        max_new_tokens: int = 512,
    ) -> str:
        if glossario:
            regras = "\n".join(f"{k} 翻译成 {v}" for k, v in glossario.items())
            prompt = (
                f"参考下面的翻译：\n{regras}\n"
                f"将以下文本翻译为{idioma_destino}，注意只需要输出翻译后的结果，不要额外解释：\n"
                f"{texto_zh}"
            )
        else:
            prompt = (
                f"将以下文本翻译为{idioma_destino}，注意只需要输出翻译后的结果，不要额外解释：\n"
                f"{texto_zh}"
            )

        messages = [{"role": "user", "content": prompt}]
        entrada = self.tokenizer.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            return_tensors="pt",
        ).to(self.model.device)

        with torch.no_grad():
            saida = self.model.generate(
                entrada,
                max_new_tokens=max_new_tokens,
                temperature=0.7,
                top_p=0.6,
                top_k=20,
                repetition_penalty=1.05,
                do_sample=True,
            )

        novos_tokens = saida[0][entrada.shape[-1] :]
        return self.tokenizer.decode(novos_tokens, skip_special_tokens=True).strip()


def main() -> None:
    parser = argparse.ArgumentParser(description="Tradutor Chinês via Tencent HY-MT / Hunyuan-MT")
    parser.add_argument("--modelo", default=DEFAULT_MODEL, help=f"ID do modelo (padrão: {DEFAULT_MODEL})")
    parser.add_argument("--texto", default="这位剑修突破了元婴期，震惊了整个宗门。", help="Texto em chinês")
    parser.add_argument("--arquivo", type=Path, default=None, help="Arquivo .txt em chinês para traduzir")
    parser.add_argument("--destino", default="Portuguese", help="Idioma de destino (padrão: Portuguese)")
    parser.add_argument("--glossario", type=Path, default=None, help="Arquivo JSON de glossário {termo_zh: termo_pt}")
    args = parser.parse_args()

    glossario = None
    if args.glossario and args.glossario.exists():
        glossario = json.loads(args.glossario.read_text(encoding="utf-8"))

    texto_entrada = args.arquivo.read_text(encoding="utf-8") if args.arquivo else args.texto

    tradutor = TradutorHunyuan(model_id=args.modelo)
    resultado = tradutor.traduzir(
        texto_zh=texto_entrada,
        idioma_destino=args.destino,
        glossario=glossario,
    )
    print(resultado)


if __name__ == "__main__":
    main()
