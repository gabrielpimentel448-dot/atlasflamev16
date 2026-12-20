#!/usr/bin/env python3
"""Layered live subtitle formatting, timing quality control and export."""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from typing import Any

ORPHAN_WORDS = {"a", "o", "e", "de", "do", "da", "em", "um", "uma", "que", "por", "para"}


@dataclass
class SubtitleCue:
    index: int
    start_ms: int
    end_ms: int
    text: str
    original_text: str = ""


@dataclass
class SubtitleLayerProfile:
    name: str = "universal_live"
    max_chars_per_line: int = 42
    max_lines: int = 2
    target_cps: float = 17.5
    min_duration_ms: int = 1200
    max_duration_ms: int = 6500
    min_gap_ms: int = 80
    bilingual: bool = False


def ms_to_srt(ms: int) -> str:
    ms = max(0, int(round(ms)))
    hours, remainder = divmod(ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    seconds, milliseconds = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"


def ms_to_vtt(ms: int) -> str:
    return ms_to_srt(ms).replace(",", ".")


def ms_to_ass(ms: int) -> str:
    ms = max(0, int(round(ms)))
    hours, remainder = divmod(ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    seconds, milliseconds = divmod(remainder, 1000)
    return f"{hours}:{minutes:02d}:{seconds:02d}.{milliseconds // 10:02d}"


class AutomatedSubtitleEngine:
    def __init__(self, profile: SubtitleLayerProfile | None = None) -> None:
        self.profile = profile or SubtitleLayerProfile()
        if self.profile.max_chars_per_line < 1 or self.profile.max_lines < 1:
            raise ValueError("limites de caracteres e linhas devem ser positivos")
        if self.profile.target_cps <= 0:
            raise ValueError("target_cps deve ser positivo")

    def wrap_balanced(self, text: str) -> str:
        normalized = re.sub(r"\s+", " ", (text or "").strip())
        if not normalized:
            return ""
        max_chars = self.profile.max_chars_per_line
        if len(normalized) <= max_chars:
            return normalized
        words = normalized.split(" ")
        if len(words) == 1:
            return normalized

        if self.profile.max_lines == 2 and len(normalized) <= max_chars * 2 + 6:
            best_split = None
            best_score = float("inf")
            for index in range(1, len(words)):
                first = " ".join(words[:index])
                second = " ".join(words[index:])
                overflow = max(0, len(first) - max_chars) + max(0, len(second) - max_chars)
                balance = abs(len(first) - len(second))
                punctuation_bonus = -6 if first.endswith((",", ".", "!", "?", ";", ":")) else 0
                orphan_penalty = 8 if words[index - 1].lower() in ORPHAN_WORDS else 0
                score = overflow * 120 + balance + punctuation_bonus + orphan_penalty
                if score < best_score:
                    best_score = score
                    best_split = f"{first}\n{second}"
            if best_split:
                return best_split

        lines: list[str] = []
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if len(candidate) <= max_chars or not current:
                current = candidate
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        if len(lines) > self.profile.max_lines:
            lines = lines[: self.profile.max_lines - 1] + [
                " ".join(lines[self.profile.max_lines - 1 :])
            ]
        return "\n".join(lines)

    def calibrate_and_qc(
        self,
        cues: list[SubtitleCue],
        offset_ms: int = 0,
        speed_factor: float = 1.0,
    ) -> tuple[list[SubtitleCue], dict[str, int]]:
        if speed_factor <= 0:
            raise ValueError("speed_factor deve ser positivo")
        fixed: list[SubtitleCue] = []
        stats = {"total": len(cues), "overlaps_fixed": 0, "durations_adjusted": 0}
        for index, cue in enumerate(cues, 1):
            start = max(0, int(round(cue.start_ms * speed_factor + offset_ms)))
            end = max(start + 300, int(round(cue.end_ms * speed_factor + offset_ms)))
            wrapped = self.wrap_balanced(cue.text)
            ideal_ms = int(len(wrapped.replace("\n", " ")) / self.profile.target_cps * 1000)
            duration = end - start
            if duration < self.profile.min_duration_ms:
                end = start + max(self.profile.min_duration_ms, ideal_ms)
                stats["durations_adjusted"] += 1
            elif duration > self.profile.max_duration_ms:
                end = start + self.profile.max_duration_ms
                stats["durations_adjusted"] += 1
            if fixed and start < fixed[-1].end_ms + self.profile.min_gap_ms:
                previous = fixed[-1]
                shortened_end = start - self.profile.min_gap_ms
                if shortened_end >= previous.start_ms + self.profile.min_duration_ms:
                    previous.end_ms = shortened_end
                else:
                    start = previous.end_ms + self.profile.min_gap_ms
                    end = max(end, start + self.profile.min_duration_ms)
                stats["overlaps_fixed"] += 1
            fixed.append(SubtitleCue(index, start, end, wrapped, cue.original_text))
        return fixed, stats

    def _text(self, cue: SubtitleCue) -> str:
        if self.profile.bilingual and cue.original_text:
            return f"{cue.text}\n{cue.original_text}"
        return cue.text

    def export_srt(self, cues: list[SubtitleCue]) -> str:
        blocks = [
            f"{cue.index}\n{ms_to_srt(cue.start_ms)} --> {ms_to_srt(cue.end_ms)}\n{self._text(cue)}"
            for cue in cues
        ]
        return "\n\n".join(blocks) + ("\n" if blocks else "")

    def export_vtt(self, cues: list[SubtitleCue]) -> str:
        blocks = ["WEBVTT"]
        blocks.extend(
            f"{ms_to_vtt(cue.start_ms)} --> {ms_to_vtt(cue.end_ms)}\n{self._text(cue)}"
            for cue in cues
        )
        return "\n\n".join(blocks) + "\n"

    def export_ass(self, cues: list[SubtitleCue]) -> str:
        header = (
            "[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n\n"
            "[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
            "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding\n"
            "Style: AtlasFlameTV,Roboto,56,&H00FFFFFF,&H0038BDF8,&H00000000,&H00000000,"
            "-1,0,0,0,100,100,0,0,1,3,1,2,80,80,54,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
        )
        lines = [header]
        for cue in cues:
            text = self._text(cue).replace("\\", r"\\").replace("\n", r"\N")
            lines.append(
                f"Dialogue: 0,{ms_to_ass(cue.start_ms)},{ms_to_ass(cue.end_ms)},"
                f"AtlasFlameTV,,0,0,0,,{text}\n"
            )
        return "".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Atlas Flame Automated Subtitle Engine")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        engine = AutomatedSubtitleEngine()
        sample = [
            SubtitleCue(1, 0, 900, "Bem-vindo ao sistema Atlas Flame de legendas automáticas em tempo real na TV."),
            SubtitleCue(2, 850, 3200, "A conexão entre reconhecimento de fala e tradução está ativa."),
        ]
        clean, stats = engine.calibrate_and_qc(sample)
        print(json.dumps({"ok": True, "stats": stats, "srt_preview": engine.export_srt(clean)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
