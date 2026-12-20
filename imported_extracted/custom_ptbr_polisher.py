"""
Plugin nativo de exemplo do AtlasFlame (custom_ptbr_polisher.py):
Normaliza espaços antes de pontuação e aspas tipográficas nas legendas PT-BR.
"""

from __future__ import annotations

import re


def polish_ptbr_punctuation(_original: str, translated: str, _src_lang: str) -> str:
    txt = re.sub(r"\s+([,.;:!?])", r"\1", translated)
    txt = re.sub(r"\s{2,}", " ", txt)
    return txt.strip()


def register(registry) -> None:
    registry.register_post_hook(polish_ptbr_punctuation)
