"""
Tradutores Multilíngues Avançados Open-Source:
  1) Google MADLAD-400 (Apache-2.0, 400+ idiomas, arquitetura T5)
  2) Meta M2M-100 (MIT, 100 idiomas sem pivô em inglês)
"""

import argparse
from typing import List
import torch
from transformers import (
    M2M100ForConditionalGeneration,
    M2M100Tokenizer,
    T5ForConditionalGeneration,
    T5Tokenizer,
)


class MADLAD400Translator:
    def __init__(self, model_name: str = "google/madlad400-3b-mt", use_fp16: bool = True):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.float16 if (use_fp16 and self.device == "cuda") else torch.float32
        self.tokenizer = T5Tokenizer.from_pretrained(model_name)
        self.model = T5ForConditionalGeneration.from_pretrained(model_name, torch_dtype=dtype).to(self.device)
        self.model.eval()

    @torch.inference_mode()
    def translate(self, texts: List[str], tgt_lang: str = "pt", max_new_tokens: int = 512) -> List[str]:
        prefixed = [f"<2{tgt_lang}> {t}" for t in texts]
        encoded = self.tokenizer(prefixed, return_tensors="pt", padding=True, truncation=True, max_length=1024).to(self.device)
        outputs = self.model.generate(**encoded, max_new_tokens=max_new_tokens, num_beams=4)
        return self.tokenizer.batch_decode(outputs, skip_special_tokens=True)


class M2M100Translator:
    def __init__(self, model_name: str = "facebook/m2m100_418M", use_fp16: bool = True):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.float16 if (use_fp16 and self.device == "cuda") else torch.float32
        self.tokenizer = M2M100Tokenizer.from_pretrained(model_name)
        self.model = M2M100ForConditionalGeneration.from_pretrained(model_name, torch_dtype=dtype).to(self.device)
        self.model.eval()

    @torch.inference_mode()
    def translate(self, texts: List[str], src_lang: str = "en", tgt_lang: str = "pt", max_new_tokens: int = 512) -> List[str]:
        self.tokenizer.src_lang = src_lang
        encoded = self.tokenizer(texts, return_tensors="pt", padding=True, truncation=True, max_length=1024).to(self.device)
        forced_bos = self.tokenizer.get_lang_id(tgt_lang)
        outputs = self.model.generate(**encoded, forced_bos_token_id=forced_bos, max_new_tokens=max_new_tokens, num_beams=4)
        return self.tokenizer.batch_decode(outputs, skip_special_tokens=True)


def main():
    parser = argparse.ArgumentParser(description="Tradutor Google MADLAD-400 e Meta M2M-100")
    parser.add_argument("--family", choices=["madlad", "m2m100"], default="m2m100")
    parser.add_argument("--model", default=None)
    parser.add_argument("--src", default="en")
    parser.add_argument("--tgt", default="pt")
    parser.add_argument("--text", default="Open-source multilingual AI connects over four hundred languages.")
    args = parser.parse_args()

    if args.family == "madlad":
        print(MADLAD400Translator(args.model or "google/madlad400-3b-mt").translate([args.text], tgt_lang=args.tgt)[0])
    else:
        print(M2M100Translator(args.model or "facebook/m2m100_418M").translate([args.text], args.src, args.tgt)[0])


if __name__ == "__main__":
    main()
