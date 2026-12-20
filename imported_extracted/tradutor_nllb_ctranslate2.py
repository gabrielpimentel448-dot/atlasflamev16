#!/usr/bin/env python3
"""
Tradução offline ultrarrápida em lote (Chinês -> Português) usando
Meta NLLB-200 acelerado pelo motor CTranslate2 (CPU ou GPU).

Passos de preparação:
    1) pip install ctranslate2 transformers sentencepiece
    2) Converta o modelo uma única vez no terminal:
       ct2-transformers-converter \
           --model facebook/nllb-200-distilled-600M \
           --quantization int8 \
           --output_dir nllb_ct2

Exemplo de uso:
    python scripts/tradutor_nllb_ctranslate2.py --modelo nllb_ct2 --texto "人工智能正在改变世界。"
    python scripts/tradutor_nllb_ctranslate2.py --modelo nllb_ct2 --arquivo entrada_zh.txt --saida saida_pt.txt
"""

from __future__ import annotations

import argparse
from pathlib import Path

import ctranslate2
import transformers

TOKENIZER_BASE = "facebook/nllb-200-distilled-600M"


class TradutorNLLB:
    def __init__(
        self,
        modelo_ct2_dir: str = "nllb_ct2",
        src_lang: str = "zho_Hans",  # Use "zho_Hant" para Chinês Tradicional
        tgt_lang: str = "por_Latn",
        device: str = "auto",
    ) -> None:
        self.src_lang = src_lang
        self.tgt_lang = tgt_lang
        self.translator = ctranslate2.Translator(modelo_ct2_dir, device=device)
        self.tokenizer = transformers.AutoTokenizer.from_pretrained(
            TOKENIZER_BASE,
            src_lang=src_lang,
        )

    def traduzir_lote(self, frases: list[str], beam_size: int = 4) -> list[str]:
        if not frases:
            return []

        tokens_entrada = [
            self.tokenizer.convert_ids_to_tokens(self.tokenizer.encode(f))
            for f in frases
        ]
        alvo = [[self.tgt_lang]] * len(frases)

        resultados = self.translator.translate_batch(
            tokens_entrada,
            target_prefix=alvo,
            beam_size=beam_size,
        )

        traducoes: list[str] = []
        for res in resultados:
            tokens = res.hypotheses[0][1:]  # remove prefixo de idioma alvo
            traducoes.append(
                self.tokenizer.decode(self.tokenizer.convert_tokens_to_ids(tokens))
            )
        return traducoes


def main() -> None:
    parser = argparse.ArgumentParser(description="Tradutor Offline em Lote (NLLB-200 + CTranslate2)")
    parser.add_argument("--modelo", default="nllb_ct2", help="Pasta do modelo convertido pelo CTranslate2")
    parser.add_argument("--src", default="zho_Hans", help="Código FLORES origem (zho_Hans ou zho_Hant)")
    parser.add_argument("--tgt", default="por_Latn", help="Código FLORES destino (padrão: por_Latn)")
    parser.add_argument("--texto", default=None, help="Frase única em chinês")
    parser.add_argument("--arquivo", type=Path, default=None, help="Arquivo .txt (uma frase por linha)")
    parser.add_argument("--saida", type=Path, default=None, help="Salvar resultado em arquivo .txt")
    parser.add_argument("--beam", type=int, default=4, help="Beam size (padrão: 4)")
    args = parser.parse_args()

    tradutor = TradutorNLLB(modelo_ct2_dir=args.modelo, src_lang=args.src, tgt_lang=args.tgt)

    if args.arquivo:
        linhas = [l.strip() for l in args.arquivo.read_text(encoding="utf-8").splitlines() if l.strip()]
    elif args.texto:
        linhas = [args.texto]
    else:
        linhas = [
            "人工智能正在改变世界。",
            "这个项目的代码完全开源。",
        ]

    traducoes = tradutor.traduzir_lote(linhas, beam_size=args.beam)

    if args.saida:
        args.saida.write_text("\n".join(traducoes) + "\n", encoding="utf-8")
        print(f"Salvo {len(traducoes)} linhas em: {args.saida.resolve()}")
    else:
        for orig, trad in zip(linhas, traducoes):
            print(f"[ZH] {orig}")
            print(f"[PT] {trad}\n")


if __name__ == "__main__":
    main()
