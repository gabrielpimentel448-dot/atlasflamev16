"""
Tradutor rápido baseado em Helsinki-NLP OPUS-MT / MarianNMT (~300MB por modelo).
"""

import argparse
from typing import List
import torch
from transformers import MarianMTModel, MarianTokenizer


class OpusMTTranslator:
    MODEL_MAP = {
        ("en", "pt"): "Helsinki-NLP/opus-mt-tc-big-en-pt",
        ("pt", "en"): "Helsinki-NLP/opus-mt-ROMANCE-en",
        ("en", "es"): "Helsinki-NLP/opus-mt-en-es",
        ("es", "en"): "Helsinki-NLP/opus-mt-es-en",
        ("en", "fr"): "Helsinki-NLP/opus-mt-en-fr",
        ("fr", "en"): "Helsinki-NLP/opus-mt-fr-en",
        ("ja", "en"): "Helsinki-NLP/opus-mt-ja-en",
        ("de", "en"): "Helsinki-NLP/opus-mt-de-en",
    }

    def __init__(self, src_lang: str = "en", tgt_lang: str = "pt", custom_model: str | None = None):
        self.src_lang = src_lang
        self.tgt_lang = tgt_lang
        self.model_name = custom_model or self.MODEL_MAP.get(
            (src_lang, tgt_lang), f"Helsinki-NLP/opus-mt-{src_lang}-{tgt_lang}"
        )
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tokenizer = MarianTokenizer.from_pretrained(self.model_name)
        self.model = MarianMTModel.from_pretrained(self.model_name).to(self.device)
        self.model.eval()

    @torch.inference_mode()
    def translate(self, texts: List[str], num_beams: int = 4) -> List[str]:
        prepared = [f">>por<< {t}" for t in texts] if ("tc-big-en-pt" in self.model_name and self.tgt_lang == "pt") else texts
        batch = self.tokenizer(prepared, return_tensors="pt", padding=True, truncation=True, max_length=512).to(self.device)
        outputs = self.model.generate(**batch, num_beams=num_beams, max_new_tokens=512, early_stopping=True)
        return self.tokenizer.batch_decode(outputs, skip_special_tokens=True)


def main():
    parser = argparse.ArgumentParser(description="Tradutor Helsinki-NLP OPUS-MT (MarianNMT)")
    parser.add_argument("--src", default="en")
    parser.add_argument("--tgt", default="pt")
    parser.add_argument("--model", default=None)
    parser.add_argument("--text", nargs="+", default=["Machine translation with MarianNMT is extremely fast on CPU and GPU."])
    args = parser.parse_args()

    engine = OpusMTTranslator(args.src, args.tgt, args.model)
    for orig, trans in zip(args.text, engine.translate(args.text)):
        print(f"IN : {orig}\nOUT: {trans}\n")


if __name__ == "__main__":
    main()
