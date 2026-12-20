"""
Tradutores Especializados de Nova Geração Open-Source (2025/2026):
  1) Google TranslateGemma (4B / 12B / 27B) via Ollama ou Hugging Face
     - Aplica Smart Chunking seguro (<=100 palavras/bloco) para evitar truncamento em textos longos.
  2) ByteDance Seed-X-7B (Instruct / PPO) via Hugging Face ou vLLM
     - Usa prompt bruto direto SEM apply_chat_template, conforme especificação oficial do repositório.
Repositórios oficiais:
  - https://github.com/neosun100/translategemma
  - https://github.com/ByteDance-Seed/Seed-X-7B
"""

import argparse
import re
from typing import List, Optional


def smart_word_chunks(text: str, max_words: int = 100) -> List[str]:
    """Divide textos longos em blocos seguros (<=100 palavras) respeitando limites de frases e parágrafos."""
    paragraphs = text.split("\n")
    chunks: List[str] = []
    for para in paragraphs:
        stripped = para.strip()
        if not stripped:
            chunks.append("")
            continue
        words = stripped.split()
        if len(words) <= max_words:
            chunks.append(stripped)
            continue

        sentences = re.split(r"(?<=[.!?。！？])\s+", stripped)
        buf: List[str] = []
        buf_words = 0
        for sent in sentences:
            w_count = len(sent.split())
            if buf and buf_words + w_count > max_words:
                chunks.append(" ".join(buf))
                buf = [sent]
                buf_words = w_count
            elif w_count > max_words:
                if buf:
                    chunks.append(" ".join(buf))
                    buf, buf_words = [], 0
                sent_words = sent.split()
                for i in range(0, len(sent_words), max_words):
                    chunks.append(" ".join(sent_words[i : i + max_words]))
            else:
                buf.append(sent)
                buf_words += w_count
        if buf:
            chunks.append(" ".join(buf))
    return chunks


class TranslateGemmaClient:
    """Cliente local para TranslateGemma (via Ollama: translategemma:4b / 12b / 27b)."""

    def __init__(
        self,
        model: str = "translategemma:4b",
        base_url: str = "http://localhost:11434",
        chunk_words: int = 100,
        timeout: float = 120.0,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.chunk_words = chunk_words
        self.timeout = timeout

    @staticmethod
    def build_prompt(chunk: str, src_lang: str, tgt_lang: str, prev_context: Optional[str] = None) -> str:
        ctx = f"Previous context (for consistency only, do not translate):\n{prev_context}\n\n" if prev_context else ""
        return (
            f"{ctx}"
            f"Translate the following text from {src_lang} to {tgt_lang}. "
            f"Output ONLY the translation.\n\n{chunk}"
        )

    def translate_text(self, text: str, src_lang: str = "English", tgt_lang: str = "Portuguese") -> str:
        chunks = smart_word_chunks(text, max_words=self.chunk_words)
        translated_parts: List[str] = []
        prev_ctx: Optional[str] = None

        import httpx
        with httpx.Client(timeout=self.timeout) as client:
            for chunk in chunks:
                if not chunk.strip():
                    translated_parts.append("")
                    continue
                prompt = self.build_prompt(chunk, src_lang, tgt_lang, prev_ctx)
                resp = client.post(
                    f"{self.base_url}/api/generate",
                    json={"model": self.model, "prompt": prompt, "stream": False, "options": {"temperature": 0.1}},
                )
                resp.raise_for_status()
                out = resp.json()["response"].strip()
                translated_parts.append(out)
                prev_ctx = chunk[-200:]
        return "\n".join(translated_parts)


class SeedX7BTranslator:
    """
    Cliente para ByteDance Seed-X-7B-PPO / Instruct.
    IMPORTANTE: Seed-X não utiliza chat template; envia prompt direto especializado.
    """

    LANG_TAG_MAP = {
        "pt": "pt",
        "en": "en",
        "es": "es",
        "fr": "fr",
        "de": "de",
        "ja": "ja",
        "ko": "ko",
        "zh": "zh",
        "ru": "ru",
        "ar": "ar",
        "it": "it",
    }

    def __init__(self, model_name: str = "ByteDance-Seed/Seed-X-PPO-7B", load_in_4bit: bool = False):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self._torch = torch
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        kwargs = {"device_map": "auto"} if self.device == "cuda" else {}
        if load_in_4bit and self.device == "cuda":
            from transformers import BitsAndBytesConfig
            kwargs["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True)
        else:
            kwargs["torch_dtype"] = torch.float16 if self.device == "cuda" else torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(model_name, **kwargs)
        self.model.eval()

    @classmethod
    def build_raw_prompt(cls, text: str, tgt_lang: str = "pt") -> str:
        tag = cls.LANG_TAG_MAP.get(tgt_lang.lower(), tgt_lang.lower())
        return f"Translate the following sentence into {tag}:\n{text} <{tag}>"

    def translate(self, text: str, tgt_lang: str = "pt", max_new_tokens: int = 512) -> str:
        prompt = self.build_raw_prompt(text, tgt_lang)
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
        with self._torch.inference_mode():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                num_beams=4,
                do_sample=False,
            )
        decoded = self.tokenizer.decode(outputs[0][inputs["input_ids"].shape[-1]:], skip_special_tokens=True)
        return decoded.strip()


def main():
    parser = argparse.ArgumentParser(description="TranslateGemma & ByteDance Seed-X-7B")
    parser.add_argument("--family", choices=["translategemma", "seedx"], default="translategemma")
    parser.add_argument("--model", default=None)
    parser.add_argument("--src", default="English")
    parser.add_argument("--tgt", default="Portuguese")
    parser.add_argument("--text", required=True)
    args = parser.parse_args()

    if args.family == "translategemma":
        client = TranslateGemmaClient(model=args.model or "translategemma:4b")
        print(client.translate_text(args.text, args.src, args.tgt))
    else:
        engine = SeedX7BTranslator(model_name=args.model or "ByteDance-Seed/Seed-X-PPO-7B")
        print(engine.translate(args.text, tgt_lang=args.tgt))


if __name__ == "__main__":
    main()
