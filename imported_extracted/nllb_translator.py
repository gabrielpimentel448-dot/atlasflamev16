"""
Tradutor Open-Source completo usando Meta NLLB-200 (No Language Left Behind).
Suporta 200 idiomas (por_Latn, eng_Latn, spa_Latn, jpn_Jpan, zho_Hans, etc.).
"""

import argparse
import re
from pathlib import Path
from typing import List
import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

LANG_CODES = {
    "pt": "por_Latn",
    "en": "eng_Latn",
    "es": "spa_Latn",
    "fr": "fra_Latn",
    "de": "deu_Latn",
    "it": "ita_Latn",
    "ja": "jpn_Jpan",
    "ko": "kor_Hang",
    "zh": "zho_Hans",
    "zh-tw": "zho_Hant",
    "ru": "rus_Cyrl",
    "ar": "arb_Arab",
    "hi": "hin_Deva",
    "tr": "tur_Latn",
    "nl": "nld_Latn",
    "pl": "pol_Latn",
}


class NLLB200Translator:
    def __init__(
        self,
        model_name: str = "facebook/nllb-200-distilled-600M",
        device: str | None = None,
        use_fp16: bool = True,
    ):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.dtype = torch.float16 if (use_fp16 and self.device == "cuda") else torch.float32
        print(f"[NLLB-200] Carregando {model_name} em {self.device} ({self.dtype})...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(
            model_name, torch_dtype=self.dtype
        ).to(self.device)
        self.model.eval()

    @staticmethod
    def resolve_lang(code: str) -> str:
        return LANG_CODES.get(code.lower(), code)

    @staticmethod
    def split_chunks(text: str, max_chars: int = 900) -> List[str]:
        paragraphs = text.split("\n")
        chunks: List[str] = []
        for para in paragraphs:
            if not para.strip():
                chunks.append("")
                continue
            if len(para) <= max_chars:
                chunks.append(para)
                continue
            sentences = re.split(r"(?<=[.!?])\s+", para)
            buf = ""
            for sent in sentences:
                if len(buf) + len(sent) + 1 <= max_chars:
                    buf = f"{buf} {sent}".strip()
                else:
                    if buf:
                        chunks.append(buf)
                    buf = sent
            if buf:
                chunks.append(buf)
        return chunks

    @torch.inference_mode()
    def translate_batch(
        self,
        texts: List[str],
        src_lang: str = "en",
        tgt_lang: str = "pt",
        max_new_tokens: int = 512,
        num_beams: int = 4,
    ) -> List[str]:
        src_code = self.resolve_lang(src_lang)
        tgt_code = self.resolve_lang(tgt_lang)
        self.tokenizer.src_lang = src_code
        forced_bos_id = self.tokenizer.convert_tokens_to_ids(tgt_code)

        non_empty_indices = [i for i, t in enumerate(texts) if t.strip()]
        non_empty_texts = [texts[i] for i in non_empty_indices]
        if not non_empty_texts:
            return ["" for _ in texts]

        encoded = self.tokenizer(
            non_empty_texts,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=1024,
        ).to(self.device)

        generated = self.model.generate(
            **encoded,
            forced_bos_token_id=forced_bos_id,
            max_new_tokens=max_new_tokens,
            num_beams=num_beams,
            early_stopping=True,
        )
        decoded = self.tokenizer.batch_decode(generated, skip_special_tokens=True)

        out = ["" for _ in texts]
        for idx, translation in zip(non_empty_indices, decoded):
            out[idx] = translation
        return out

    def translate_text(
        self, text: str, src_lang: str = "en", tgt_lang: str = "pt", batch_size: int = 8
    ) -> str:
        chunks = self.split_chunks(text)
        translated_chunks: List[str] = []
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i : i + batch_size]
            translated_chunks.extend(self.translate_batch(batch, src_lang, tgt_lang))
        return "\n".join(translated_chunks)

    def translate_file(self, input_path: str, output_path: str, src_lang: str, tgt_lang: str) -> None:
        raw = Path(input_path).read_text(encoding="utf-8")
        translated = self.translate_text(raw, src_lang=src_lang, tgt_lang=tgt_lang)
        Path(output_path).write_text(translated, encoding="utf-8")
        print(f"[NLLB-200] Arquivo salvo em: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Tradutor Meta NLLB-200 Open Source")
    parser.add_argument("--text", type=str)
    parser.add_argument("--input-file", type=str)
    parser.add_argument("--output-file", type=str)
    parser.add_argument("--src", type=str, default="en")
    parser.add_argument("--tgt", type=str, default="pt")
    parser.add_argument("--model", type=str, default="facebook/nllb-200-distilled-600M")
    args = parser.parse_args()

    translator = NLLB200Translator(model_name=args.model)
    if args.input_file and args.output_file:
        translator.translate_file(args.input_file, args.output_file, args.src, args.tgt)
    elif args.text:
        print(translator.translate_text(args.text, args.src, args.tgt))
    else:
        sample = "Open-source neural machine translation empowers developers worldwide."
        print("Original:", sample)
        print("Tradução:", translator.translate_text(sample, "en", "pt"))


if __name__ == "__main__":
    main()
