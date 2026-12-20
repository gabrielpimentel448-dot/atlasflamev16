"""
Tradutor Completo de Legendas (.SRT e .VTT) com preservação exata de timestamps em milissegundos.
Suporta Argos Translate, NLLB-200, Ollama e modo bilíngue opcional.
"""

import argparse
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List


@dataclass
class SubtitleCue:
    index: str
    timestamp: str
    lines: List[str]


SRT_TIME_RE = re.compile(r"\d{2}:\d{2}:\d{2}[,.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,.]\d{3}.*")


def parse_subtitles(raw_text: str) -> tuple[bool, List[SubtitleCue]]:
    is_vtt = raw_text.lstrip().startswith("WEBVTT")
    normalized = raw_text.replace("\r\n", "\n").strip()
    if is_vtt:
        normalized = re.sub(r"^WEBVTT[^\n]*\n+", "", normalized)

    blocks = re.split(r"\n{2,}", normalized)
    cues: List[SubtitleCue] = []
    auto_idx = 1
    for block in blocks:
        lines = [ln for ln in block.split("\n") if ln.strip() != ""]
        if not lines:
            continue
        if len(lines) >= 2 and SRT_TIME_RE.match(lines[1]):
            cues.append(SubtitleCue(index=lines[0], timestamp=lines[1], lines=lines[2:]))
        elif SRT_TIME_RE.match(lines[0]):
            cues.append(SubtitleCue(index=str(auto_idx), timestamp=lines[0], lines=lines[1:]))
        auto_idx += 1
    return is_vtt, cues


def render_subtitles(cues: List[SubtitleCue], as_vtt: bool = False) -> str:
    out_blocks: List[str] = ["WEBVTT"] if as_vtt else []
    for i, cue in enumerate(cues, start=1):
        ts = cue.timestamp.replace(",", ".") if as_vtt else cue.timestamp.replace(".", ",")
        body = "\n".join(cue.lines)
        out_blocks.append(f"{ts}\n{body}" if as_vtt else f"{i}\n{ts}\n{body}")
    return "\n\n".join(out_blocks) + "\n"


def wrap_subtitle_line(text: str, max_chars_per_line: int = 42) -> List[str]:
    clean = " ".join(text.split())
    if len(clean) <= max_chars_per_line:
        return [clean]
    mid = len(clean) // 2
    split_pos = clean.rfind(" ", 0, mid + 8)
    if split_pos == -1:
        split_pos = clean.find(" ", mid)
    if split_pos != -1:
        return [clean[:split_pos].strip(), clean[split_pos:].strip()]
    return [clean]


def translate_subtitle_file(
    input_path: str,
    output_path: str,
    translate_fn: Callable[[List[str]], List[str]],
    batch_size: int = 16,
    force_vtt: bool | None = None,
    bilingual: bool = False,
) -> None:
    raw = Path(input_path).read_text(encoding="utf-8-sig")
    is_vtt, cues = parse_subtitles(raw)
    as_vtt = is_vtt if force_vtt is None else force_vtt

    joined_texts = [" ".join(c.lines) for c in cues]
    translated_all: List[str] = []
    for i in range(0, len(joined_texts), batch_size):
        translated_all.extend(translate_fn(joined_texts[i : i + batch_size]))

    for cue, orig, translated_line in zip(cues, joined_texts, translated_all):
        wrapped = wrap_subtitle_line(translated_line)
        cue.lines = wrapped + [orig] if bilingual else wrapped

    Path(output_path).write_text(render_subtitles(cues, as_vtt=as_vtt), encoding="utf-8")
    print(f"[Subtitles] {len(cues)} legendas salvas em {output_path}")


def build_engine(engine_name: str, src: str, tgt: str, model: str | None = None) -> Callable[[List[str]], List[str]]:
    import sys
    root = Path(__file__).resolve().parents[1]
    if engine_name == "argos":
        import argostranslate.translate
        return lambda batch: [argostranslate.translate.translate(t, src, tgt) for t in batch]
    if engine_name == "nllb":
        sys.path.append(str(root / "01_nllb_200_meta"))
        from nllb_translator import NLLB200Translator
        tr = NLLB200Translator(model_name=model or "facebook/nllb-200-distilled-600M")
        return lambda batch: tr.translate_batch(batch, src_lang=src, tgt_lang=tgt)
    if engine_name == "ollama":
        sys.path.append(str(root / "06_local_llm_translator"))
        from ollama_ltengine_client import LocalLLMTranslator
        client = LocalLLMTranslator(backend="ollama", model=model or "gemma3:4b")
        return lambda batch: client.translate_batch(batch, src_lang=src, tgt_lang=tgt)
    raise ValueError("Engine suportada: argos, nllb ou ollama")


def main():
    parser = argparse.ArgumentParser(description="Tradutor Open-Source de Legendas .SRT / .VTT")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--engine", choices=["argos", "nllb", "ollama"], default="argos")
    parser.add_argument("--model", default=None)
    parser.add_argument("--src", default="en")
    parser.add_argument("--tgt", default="pt")
    parser.add_argument("--bilingual", action="store_true")
    args = parser.parse_args()

    fn = build_engine(args.engine, args.src, args.tgt, args.model)
    translate_subtitle_file(
        args.input, args.output, fn, force_vtt=args.output.lower().endswith(".vtt"), bilingual=args.bilingual
    )


if __name__ == "__main__":
    main()
