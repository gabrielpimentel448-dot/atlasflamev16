"""
Motor Meta SeamlessM4T v2 (Multimodal: Texto->Texto e Fala->Texto em ~100 idiomas):
Compatível com HuggingFace Transformers (`facebook/seamless-m4t-v2-large` / `hf-seamless-m4t-medium`).
"""

from __future__ import annotations

from atlasflame.core.languages import normalize_lang_code
from atlasflame.engines.base import TranslationEngine, TranslationRequest

SEAMLESS_LANG_MAP: dict[str, str] = {
    "pt": "por",
    "en": "eng",
    "zh": "cmn",
    "zh-tw": "cmn_Hant",
    "yue": "yue",
    "ja": "jpn",
    "ko": "kor",
    "es": "spa",
    "fr": "fra",
    "de": "deu",
    "it": "ita",
    "ru": "rus",
    "ar": "arb",
    "hi": "hin",
    "th": "tha",
    "vi": "vie",
    "tr": "tur",
}


class SeamlessM4TEngine(TranslationEngine):
    name = "seamless"

    def __init__(self, model_id: str = "facebook/seamless-m4t-v2-large", device: str = "auto") -> None:
        self.model_id = model_id
        self.device = device
        self._processor = None
        self._model = None

    @staticmethod
    def map_lang(code: str) -> str:
        norm = normalize_lang_code(code)
        return SEAMLESS_LANG_MAP.get(norm, "eng")

    def _ensure_loaded(self) -> None:
        if self._model is not None:
            return
        try:
            import torch
            from transformers import AutoProcessor, SeamlessM4Tv2Model
        except ImportError as exc:
            raise RuntimeError("Instale 'transformers torch sentencepiece' para Meta SeamlessM4T v2.") from exc

        self._processor = AutoProcessor.from_pretrained(self.model_id)
        self._model = SeamlessM4Tv2Model.from_pretrained(self.model_id)
        if self.device == "cuda" or (self.device == "auto" and torch.cuda.is_available()):
            self._model = self._model.to("cuda")

    def translate(self, req: TranslationRequest) -> str:
        import torch

        self._ensure_loaded()
        src = self.map_lang(req.src_lang)
        tgt = self.map_lang(req.tgt_lang)
        inputs = self._processor(text=req.text, src_lang=src, return_tensors="pt").to(self._model.device)
        with torch.no_grad():
            out_tokens = self._model.generate(**inputs, tgt_lang=tgt, generate_speech=False)
        return self._processor.decode(out_tokens[0].tolist()[0], skip_special_tokens=True).strip()
