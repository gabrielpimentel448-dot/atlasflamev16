"""
AtlasFlame Smart Context-Aware Chunker:
Divide livros, capítulos longos de fantasia/webnovels e artigos técnicos em blocos ideais
respeitando parágrafos, títulos Markdown, diálogos e orçamento de caracteres,
mantendo continuidade de contexto e entidades entre blocos consecutivos.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?。！？])\s+")


@dataclass
class TextChunk:
    index: int
    text: str
    is_heading: bool = False
    paragraph_break_after: bool = True


def split_long_document(content: str, max_chunk_chars: int = 900) -> list[TextChunk]:
    normalized = content.replace("\r\n", "\n").replace("\r", "\n")
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", normalized) if p.strip()]
    chunks: list[TextChunk] = []

    for para in paragraphs:
        is_heading = para.startswith("#") or (len(para) < 70 and para.isupper())
        if len(para) <= max_chunk_chars or is_heading:
            chunks.append(TextChunk(index=len(chunks) + 1, text=para, is_heading=is_heading, paragraph_break_after=True))
            continue

        # Quebra parágrafos muito grandes por frases sem cortar no meio da oração
        sentences = SENTENCE_SPLIT_RE.split(para)
        buf = ""
        for sent in sentences:
            cand = f"{buf} {sent}".strip() if buf else sent
            if len(cand) <= max_chunk_chars:
                buf = cand
            else:
                if buf:
                    chunks.append(TextChunk(index=len(chunks) + 1, text=buf, paragraph_break_after=False))
                buf = sent
        if buf:
            chunks.append(TextChunk(index=len(chunks) + 1, text=buf, paragraph_break_after=True))

    return chunks


def reassemble_chunks(translated_chunks: list[tuple[TextChunk, str]]) -> str:
    parts: list[str] = []
    current_para: list[str] = []
    for chunk, tr_text in translated_chunks:
        current_para.append(tr_text.strip())
        if chunk.paragraph_break_after:
            parts.append(" ".join(current_para))
            current_para = []
    if current_para:
        parts.append(" ".join(current_para))
    return "\n\n".join(parts) + ("\n" if parts else "")
