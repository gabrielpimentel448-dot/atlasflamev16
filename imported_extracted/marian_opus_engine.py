"""
Motor Helsinki-NLP OPUS-MT / MarianMT (Transformers):
- Usa modelos compactos por par de idiomas (ex.: Helsinki-NLP/opus-mt-tc-big-en-pt, opus-mt-es-pt, opus-mt-zh-en)
- Suporta tradução direta OU pivot automático (ex.: ZH -> EN -> PT) quando o par direto não existe no HuggingFace
"""

from __future__ import annotations

from atlasflame.core.languages import normalize_lang_code
from atlasflame.engines.base import TranslationEngine, TranslationRequest


class MarianOPUSEngine(TranslationEngine):
    name = "marian"

    DIRECT_MODELS: dict[tuple[str, str], str] = {
        ("en", "pt"): "Helsinki-NLP/opus-mt-tc-big-en-pt",
        ("es", "pt"): "Helsinki-NLP/opus-mt-es-pt",
        ("fr", "pt"): "Helsinki-NLP/opus-mt-fr-ROMANCE",
        ("de", "pt"): "Helsinki-NLP/opus-mt-de-ROMANCE",
        ("ru", "pt"): "Helsinki-NLP/opus-mt-ru-en",
        ("zh", "en"): "Helsinki-NLP/opus-mt-zh-en",
        ("ja", "en"): "Helsinki-NLP/opus-mt-ja-en",
        ("ko", "en"): "Helsinki-NLP/opus-mt-ko-en",
    }

    def __init__(self, device: str = "auto", max_length: int = 512, num_beams: int = 4) -> None:
        self.device = device
        self.max_length = max_length
        self.num_beams = num_beams
        self._loaded: dict[str, tuple[object, object]] = {}

    def resolve_pipeline(self, src_lang: str, tgt_lang: str) -> list[tuple[str, str]]:
        """Retorna lista de (model_id, prefix_token) — 1 etapa se direto, 2 se pivot via inglês."""
        s = normalize_lang_code(src_lang)
        t = normalize_lang_code(tgt_lang)
        if s in {"zh-tw", "yue"}:
            s = "zh"
        if (s, t) in self.DIRECT_MODELS:
            mid = self.DIRECT_MODELS[(s, t)]
            prefix = ">>por<< " if "ROMANCE" in mid and t == "pt" else ""
            if mid.endswith("-en") and t == "pt":
                return [(mid, ""), (self.DIRECT_MODELS[("en", "pt")], "")]
            return [(mid, prefix)]
        if (s, "en") in self.DIRECT_MODELS and ("en", t) in self.DIRECT_MODELS:
            return [(self.DIRECT_MODELS[(s, "en")], ""), (self.DIRECT_MODELS[("en", t)], "")]
        return [(f"Helsinki-NLP/opus-mt-{s}-{t}", "")]

    def _load_model(self, model_id: str):
        if model_id not in self._loaded:
            try:
                import torch
                from transformers import MarianMTModel, MarianTokenizer
            except ImportError as exc:
                raise RuntimeError("Instale 'transformers sentencepiece torch' para usar Marian OPUS-MT.") from exc

            tok = MarianTokenizer.from_pretrained(model_id)
            model = MarianMTModel.from_pretrained(model_id)
            if self.device == "cuda" or (self.device == "auto" and torch.cuda.is_available()):
                model = model.to("cuda")
            self._loaded[model_id] = (tok, model)
        return self._loaded[model_id]

    def translate(self, req: TranslationRequest) -> str:
        import torch

        steps = self.resolve_pipeline(req.src_lang, req.tgt_lang)
        current_text = req.text.strip()
        for model_id, prefix in steps:
            tok, model = self._load_model(model_id)
            batch = tok([prefix + current_text], return_tensors="pt", padding=True, truncation=True, max_length=self.max_length)
            batch = {k: v.to(model.device) for k, v in batch.items()}
            with torch.no_grad():
                gen = model.generate(**batch, num_beams=self.num_beams, max_new_tokens=self.max_length)
            current_text = tok.decode(gen[0], skip_special_tokens=True).strip()
        return current_text
