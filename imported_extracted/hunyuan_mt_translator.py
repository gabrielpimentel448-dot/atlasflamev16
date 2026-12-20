"""
Tradutor Open-Source Especializado: Tencent HY-MT1.5 (1.8B e 7B) / Hunyuan-MT.
Suporta recursos nativos do modelo:
  1) Tradução direta XX <=> XX (33+ idiomas)
  2) Intervenção terminológica (glossário forçado)
  3) Tradução contextual (parágrafo anterior de referência)
  4) Tradução com preservação de tags de formatação
Repositório oficial: https://github.com/Tencent-Hunyuan/HY-MT
"""

import argparse
import json
from typing import Dict, Optional


class HunyuanMTTranslator:
    def __init__(self, model_name: str = "tencent/HY-MT1.5-1.8B", use_fp16: bool = True):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self._torch = torch
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.bfloat16 if (self.device == "cuda" and torch.cuda.is_bf16_supported()) else (
            torch.float16 if (use_fp16 and self.device == "cuda") else torch.float32
        )
        print(f"[HY-MT] Carregando {model_name} em {self.device} ({dtype})...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=dtype).to(self.device)
        self.model.eval()

    @staticmethod
    def build_prompt(
        text: str,
        target_language: str = "Portuguese",
        glossary: Optional[Dict[str, str]] = None,
        context: Optional[str] = None,
        preserve_format_tags: bool = False,
    ) -> str:
        parts = []
        if context:
            parts.append(f"{context}\nUse the context above only for reference; do not translate the context.")
        if glossary:
            terms = "\n".join(f"- {src} => {tgt}" for src, tgt in glossary.items())
            parts.append(f"Follow this mandatory terminology mapping:\n{terms}")
        if preserve_format_tags:
            parts.append("Preserve all inline markup tags exactly in their corresponding translated positions.")

        parts.append(
            f"Translate the following segment into {target_language}, without additional explanation.\n\n{text}"
        )
        return "\n\n".join(parts)

    def translate(
        self,
        text: str,
        target_language: str = "Portuguese",
        glossary: Optional[Dict[str, str]] = None,
        context: Optional[str] = None,
        preserve_format_tags: bool = False,
        max_new_tokens: int = 1024,
    ) -> str:
        prompt = self.build_prompt(text, target_language, glossary, context, preserve_format_tags)
        messages = [{"role": "user", "content": prompt}]
        with self._torch.inference_mode():
            if hasattr(self.tokenizer, "apply_chat_template"):
                inputs = self.tokenizer.apply_chat_template(
                    messages, tokenize=True, add_generation_prompt=True, return_tensors="pt"
                ).to(self.device)
                input_len = inputs.shape[-1]
                outputs = self.model.generate(
                    inputs,
                    max_new_tokens=max_new_tokens,
                    top_k=20,
                    top_p=0.6,
                    repetition_penalty=1.05,
                    temperature=0.7,
                    do_sample=True,
                )
                return self.tokenizer.decode(outputs[0][input_len:], skip_special_tokens=True).strip()

            encoded = self.tokenizer(prompt, return_tensors="pt").to(self.device)
            outputs = self.model.generate(**encoded, max_new_tokens=max_new_tokens)
            return self.tokenizer.decode(outputs[0][encoded["input_ids"].shape[-1]:], skip_special_tokens=True).strip()


def main():
    parser = argparse.ArgumentParser(description="Tradutor Tencent HY-MT1.5 Open Source")
    parser.add_argument("--model", default="tencent/HY-MT1.5-1.8B")
    parser.add_argument("--tgt", default="Portuguese")
    parser.add_argument("--context", default=None)
    parser.add_argument("--glossary-json", default=None)
    parser.add_argument("--preserve-tags", action="store_true")
    parser.add_argument("--text", required=True)
    args = parser.parse_args()

    glossary = json.loads(args.glossary_json) if args.glossary_json else None
    engine = HunyuanMTTranslator(args.model)
    print(
        engine.translate(
            args.text,
            target_language=args.tgt,
            glossary=glossary,
            context=args.context,
            preserve_format_tags=args.preserve_tags,
        )
    )


if __name__ == "__main__":
    main()
