"""
Motor NLLB-200 acelerado por CTranslate2 (200 idiomas direto para Português PT-BR).
Ideal para tradução em tempo real offline em CPU/GPU com latência ~80-200ms.
"""

from __future__ import annotations

from pathlib import Path

from atlasflame.core.languages import get_language_spec
from atlasflame.engines.base import TranslationEngine, TranslationRequest


class NLLBCTranslate2Engine(TranslationEngine):
    name = "nllb"

    def __init__(
        self,
        model_dir: str | Path = "models/nllb_ct2",
        tokenizer_id: str = "facebook/nllb-200-distilled-600M",
        device: str = "auto",
        compute_type: str = "int8",
        beam_size: int = 2,
    ) -> None:
        self.model_dir = Path(model_dir)
        self.tokenizer_id = tokenizer_id
        self.device = device
        self.compute_type = compute_type
        self.beam_size = beam_size
        self._translator = None
        self._tokenizers: dict[str, object] = {}

    def _ensure_loaded(self) -> None:
        if self._translator is not None:
            return
        if not self.model_dir.exists():
            raise FileNotFoundError(
                f"Modelo NLLB CTranslate2 não encontrado em '{self.model_dir}'. Converta uma vez com:\n"
                f"ct2-transformers-converter --model {self.tokenizer_id} --quantization int8 --output_dir {self.model_dir}"
            )
        try:
            import ctranslate2
        except ImportError as exc:
            raise RuntimeError("Instale 'ctranslate2': pip install ctranslate2 transformers sentencepiece") from exc

        self._translator = ctranslate2.Translator(
            str(self.model_dir),
            device=self.device,
            compute_type=self.compute_type,
        )

    def _get_tokenizer(self, flores_src: str):
        if flores_src not in self._tokenizers:
            import transformers

            self._tokenizers[flores_src] = transformers.AutoTokenizer.from_pretrained(
                self.tokenizer_id, src_lang=flores_src
            )
        return self._tokenizers[flores_src]

    def translate(self, req: TranslationRequest) -> str:
        return self.translate_batch([req])[0]

    def translate_batch(self, requests: list[TranslationRequest]) -> list[str]:
        if not requests:
            return []
        self._ensure_loaded()

        outputs = [""] * len(requests)
        grouped: dict[str, list[tuple[int, TranslationRequest]]] = {}
        for i, req in enumerate(requests):
            src_flores = get_language_spec(req.src_lang).flores
            grouped.setdefault(src_flores, []).append((i, req))

        for src_flores, items in grouped.items():
            tok = self._get_tokenizer(src_flores)
            tokens_batch = [
                tok.convert_ids_to_tokens(tok.encode(req.text))
                for _, req in items
            ]
            target_prefixes = [[get_language_spec(req.tgt_lang).flores] for _, req in items]
            results = self._translator.translate_batch(
                tokens_batch,
                target_prefix=target_prefixes,
                beam_size=self.beam_size,
            )
            for (orig_idx, _), res in zip(items, results):
                hyp_tokens = res.hypotheses[0][1:]
                outputs[orig_idx] = tok.decode(tok.convert_tokens_to_ids(hyp_tokens)).strip()

        return outputs
