"""
Motor SakuraLLM / llama.cpp (GGUF local ou servidor llama-server OpenAI-compatible):
Especializado em tradução literária de Webnovels, Light Novels, Donghuas e Galgames (ZH/JA -> PT-BR)
com suporte ao formato nativo `gpt_dict` para nomes de personagens, seitas e habilidades.
"""

from __future__ import annotations

import requests

from atlasflame.core.languages import get_language_spec
from atlasflame.engines.base import TranslationEngine, TranslationRequest


class SakuraLlamaCppEngine(TranslationEngine):
    name = "sakura"

    def __init__(
        self,
        server_url: str = "http://127.0.0.1:8080/v1/chat/completions",
        model: str = "sakura-14b-qwen2.5",
        temperature: float = 0.15,
        timeout_sec: float = 25.0,
    ) -> None:
        self.server_url = server_url
        self.model = model
        self.temperature = temperature
        self.timeout_sec = timeout_sec

    def build_messages(self, req: TranslationRequest) -> list[dict[str, str]]:
        src_spec = get_language_spec(req.src_lang)
        tgt_spec = get_language_spec(req.tgt_lang)
        dict_lines = ""
        if req.glossary:
            entries = "\n".join(f"{k}->{v}" for k, v in req.glossary.items())
            dict_lines = f"根据以下术语表（可以补充参考，不要照抄未出现的词）：\n{entries}\n\n"

        system_msg = (
            f"你是一个轻小说、网络小说与动漫字幕翻译模型，擅长将{src_spec.name_en}准确流畅地翻译成{tgt_spec.name_en}，"
            "保持人物语气、专有名词一致性与行文流畅，只输出译文，不要附加解释。"
        )
        user_msg = f"{dict_lines}将下面的文本翻译成{tgt_spec.name_en}：\n{req.text}"
        return [{"role": "system", "content": system_msg}, {"role": "user", "content": user_msg}]

    def translate(self, req: TranslationRequest) -> str:
        payload = {
            "model": self.model,
            "messages": self.build_messages(req),
            "temperature": self.temperature,
            "top_p": 0.3,
            "frequency_penalty": 0.05,
        }
        resp = requests.post(self.server_url, json=payload, timeout=self.timeout_sec)
        resp.raise_for_status()
        data = resp.json()
        return str(data["choices"][0]["message"]["content"]).strip()
