"""
AtlasFlame Lyrics & Music Real-Time Translator (v5.0 Hyperion-Aegis):
Traduz letras de músicas em texto puro ou arquivos `.lrc` sincronizados em tempo real:
  - Preserva marcações estruturais (`[Verse 1]`, `[Chorus]`, `[Bridge]`, `[Refrão]`, `[Intro]`, `[Outro]`)
  - Preserva tags de metadados LRC (`[ar:...]`, `[ti:...]`, `[al:...]`, `[by:...]`)
  - Mantém timestamps milimétricos `[mm:ss.xx]` intactos
  - Suporta exportação em `.lrc` traduzido, `.lrc` bilíngue e `.srt` sincronizado para players de vídeo/karaokê
"""

from __future__ import annotations

import re
from pathlib import Path

from atlasflame.core.subtitle_io import SubtitleCue, save_subtitles
from atlasflame.engines.orchestrator import AtlasFlameOrchestrator

LRC_TIME_RE = re.compile(r"^((?:\[\d{2}:\d{2}(?:\.\d{1,3})?\])+)(.*)$")
LRC_META_RE = re.compile(r"^\[(ar|ti|al|by|offset|length|re|ve):.*\]$", re.I)
SECTION_TAG_RE = re.compile(r"^\[(?:verse|chorus|pre-chorus|bridge|intro|outro|hook|solo|instrumental|refrão|verso|ponte)[^\]]*\]$", re.I)
SINGLE_TS_RE = re.compile(r"\[(\d{2}):(\d{2})(?:\.(\d{1,3}))?\]")


def _ts_to_ms(mm: str, ss: str, frac: str | None) -> int:
    base = (int(mm) * 60 + int(ss)) * 1000
    if not frac:
        return base
    if len(frac) == 1:
        return base + int(frac) * 100
    if len(frac) == 2:
        return base + int(frac) * 10
    return base + int(frac[:3])


class AtlasFlameLyricsTranslator:
    def __init__(self, orchestrator: AtlasFlameOrchestrator) -> None:
        self.orchestrator = orchestrator

    def translate_lrc_text(
        self,
        lrc_text: str,
        src_lang: str = "auto",
        bilingual: bool = False,
    ) -> tuple[str, list[SubtitleCue], dict]:
        lines = lrc_text.splitlines()
        out_lines: list[str] = []
        timed_entries: list[tuple[int, str, str, str]] = []
        translated_count = 0

        for line in lines:
            raw = line.strip()
            if not raw:
                out_lines.append("")
                continue
            if LRC_META_RE.match(raw) or SECTION_TAG_RE.match(raw):
                out_lines.append(raw)
                continue

            m = LRC_TIME_RE.match(raw)
            if m:
                ts_prefix, lyric = m.group(1), m.group(2).strip()
                if not lyric:
                    out_lines.append(ts_prefix)
                    continue
                resp = self.orchestrator.translate(lyric, src_lang=src_lang)
                tr = resp.translated_text.strip()
                translated_count += 1
                if bilingual:
                    out_lines.append(f"{ts_prefix}{lyric} / {tr}")
                else:
                    out_lines.append(f"{ts_prefix}{tr}")

                for tm in SINGLE_TS_RE.finditer(ts_prefix):
                    ms = _ts_to_ms(tm.group(1), tm.group(2), tm.group(3))
                    timed_entries.append((ms, tr, lyric, resp.src_lang))
            else:
                # Linha de letra sem timestamp
                resp = self.orchestrator.translate(raw, src_lang=src_lang)
                tr = resp.translated_text.strip()
                translated_count += 1
                if bilingual:
                    out_lines.append(f"{raw}\n  -> {tr}")
                else:
                    out_lines.append(tr)

        # Converte entradas cronológicas em SubtitleCue (.SRT/.VTT/.ASS)
        timed_entries.sort(key=lambda x: x[0])
        cues: list[SubtitleCue] = []
        for idx, (start_ms, tr, orig, lang) in enumerate(timed_entries, start=1):
            next_ms = timed_entries[idx][0] if idx < len(timed_entries) else (start_ms + 3500)
            end_ms = max(start_ms + 900, min(next_ms - 40, start_ms + 6500))
            cues.append(SubtitleCue(idx, start_ms, end_ms, tr, orig, lang))

        meta = {
            "lines_translated": translated_count,
            "timed_cues_generated": len(cues),
            "bilingual": bilingual,
        }
        return "\n".join(out_lines) + "\n", cues, meta

    def translate_file(
        self,
        input_path: Path,
        output_path: Path | None = None,
        src_lang: str = "auto",
        bilingual: bool = False,
        export_srt: bool = True,
    ) -> dict:
        text = input_path.read_text(encoding="utf-8")
        translated_lrc, cues, meta = self.translate_lrc_text(text, src_lang=src_lang, bilingual=bilingual)
        out_p = output_path or input_path.with_name(f"{input_path.stem}.pt-BR{input_path.suffix}")
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(translated_lrc, encoding="utf-8")

        srt_path = None
        if export_srt and cues:
            srt_path = out_p.with_suffix(".srt")
            save_subtitles(cues, srt_path, out_p.with_suffix(".vtt"), out_p.with_suffix(".ass"))

        return {
            "input": str(input_path.resolve()),
            "output_lyrics": str(out_p.resolve()),
            "output_srt": str(srt_path.resolve()) if srt_path else None,
            **meta,
        }
