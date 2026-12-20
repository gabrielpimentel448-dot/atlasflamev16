"""
Motor Tencent HY-MT1.5 / Hunyuan-MT especializado em Chinês (+ 33 idiomas)
com intervenção terminológica nativa via glossário.
"""

from __future__ import annotations

from atlasflame.core.languages import get_language_spec
from atlasflame.engines.base import TranslationEngine, TranslationRequest


class HunyuanMTEngine(TranslationEngine):
    name = "hunyuan"

    def __init__(
        self,
        model_id: str = "tencent/HY-MT1.5-1.8B",
        max_new_tokens: int = 256,
    ) -> None:
        self.model_id = model_id
        self.max_new_tokens = max_new_tokens
        self._tokenizer = None
        self._model = None

    def _ensure_loaded(self) -> None:
        if self._model is not None:
            return
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer
        except ImportError as exc:
            raise RuntimeError("Instale 'transformers torch accelerate' para usar Hunyuan-MT.") from exc

        self._tokenizer = AutoTokenizer.from_pretrained(self.model_id)
        dtype = torch.bfloat16 if torch.cuda.is_available() else torch.float32
        self._model = AutoModelForCausalLM.from_pretrained(
            self.model_id,
            torch_dtype=dtype,
            device_map="auto",
        )

    def translate(self, req: TranslationRequest) -> str:
        import torch

        self._ensure_loaded()
        tgt_spec = get_language_spec(req.tgt_lang)

        if req.glossary:
            regras = "\n".join(f"{k} 翻译成 {v}" for k, v in req.glossary.items())
            prompt = (
                f"参考下面的翻译：\n{regras}\n"
                f"将以下文本翻译为{tgt_spec.name_en}，注意只需要输出翻译后的结果，不要额外解释：\n"
                f"{req.text}"
            )
        else:
            prompt = (
                f"将以下文本翻译为{tgt_spec.name_en}，注意只需要输出翻译后的结果，不要额外解释：\n"
                f"{req.text}"
            )

        messages = [{"role": "user", "content": prompt}]
        inputs = self._tokenizer.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            return_tensors="pt",
        ).to(self._model.device)

        with torch.no_grad():
            outputs = self._model.generate(
                inputs,
                max_new_tokens=self.max_new_tokens,
                temperature=0.6,
                top_p=0.6,
                top_k=20,
                repetition_penalty=1.05,
                do_sample=True,
            )

        new_tokens = outputs[0][inputs.shape[-1] :]
        return self._tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
