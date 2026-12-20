"""
Motor Profissional de Legendas v3.0 (.SRT, .VTT e .ASS):
- Alinhamento preciso em milissegundos + calibração de offset e drift linear (Castify / VLC / IPTV)
- Controle de Qualidade Broadcast (SubtitleQualityController): CPS máximo, duração mín/máx, gap mínimo entre cues, remoção de sobreposições
- Exportação monolíngue (PT-BR) e bilíngue (PT-BR + Original) em .SRT, .VTT e .ASS estilizado
- LiveSubtitleWriter thread-safe para transmissões ao vivo
"""

from __future__ import annotations

import re
import threading
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class SubtitleCue:
    index: int
    start_ms: int
    end_ms: int
    text: str
    original_text: str = ""
    src_lang: str = ""
    speaker: str = ""

    @property
    def duration_sec(self) -> float:
        return max(0.001, (self.end_ms - self.start_ms) / 1000.0)

    @property
    def clean_length(self) -> int:
        clean = re.sub(r"<[^>]+>|\{\\[^}]+\}|\s+", " ", self.text).strip()
        return len(clean)

    @property
    def cps(self) -> float:
        return self.clean_length / self.duration_sec


@dataclass
class QCReport:
    total_cues: int = 0
    overlaps_fixed: int = 0
    durations_extended: int = 0
    durations_clamped: int = 0
    high_cps_warnings: int = 0
    avg_cps: float = 0.0
    max_cps_seen: float = 0.0
    warnings: list[str] = field(default_factory=list)


def ms_to_srt_time(ms: int) -> str:
    ms = max(0, int(round(ms)))
    hours, rem = divmod(ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    seconds, millis = divmod(rem, 1_000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def ms_to_vtt_time(ms: int) -> str:
    return ms_to_srt_time(ms).replace(",", ".")


def ms_to_ass_time(ms: int) -> str:
    ms = max(0, int(round(ms)))
    hours, rem = divmod(ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    seconds, millis = divmod(rem, 1_000)
    centis = millis // 10
    return f"{hours}:{minutes:02d}:{seconds:02d}.{centis:02d}"


TIME_RE = re.compile(
    r"(?:(?P<h>\d{1,2}):)?(?P<m>\d{2}):(?P<s>\d{2})[.,](?P<ms>\d{1,3})"
)


def time_to_ms(ts: str) -> int:
    match = TIME_RE.search(ts.strip())
    if not match:
        raise ValueError(f"Timestamp inválido: {ts!r}")
    h = int(match.group("h") or 0)
    m = int(match.group("m"))
    s = int(match.group("s"))
    ms_raw = match.group("ms").ljust(3, "0")[:3]
    ms = int(ms_raw)
    return ((h * 3600) + (m * 60) + s) * 1000 + ms


def wrap_subtitle_text(text: str, max_chars_per_line: int = 42, max_lines: int = 2) -> str:
    """
    Quebra balanceada de linhas de legenda evitando linhas órfãs e respeitando pontuação natural.
    """
    normalized = " ".join(text.strip().split())
    if not normalized:
        return ""
    if len(normalized) <= max_chars_per_line:
        return normalized

    words = normalized.split(" ")
    if len(words) == 1:
        return normalized

    if max_lines == 2 and len(normalized) <= max_chars_per_line * 2 + 6:
        best_split = None
        best_score = float("inf")
        for i in range(1, len(words)):
            l1 = " ".join(words[:i])
            l2 = " ".join(words[i:])
            overflow = max(0, len(l1) - max_chars_per_line) + max(0, len(l2) - max_chars_per_line)
            balance = abs(len(l1) - len(l2))
            # Bônus se a quebra ocorrer após vírgula, ponto, exclamação ou interrogação
            punct_bonus = -6 if l1.endswith((",", ".", "!", "?", ";", ":")) else 0
            # Penalidade para palavra órfã curta no final da linha 1 (preposições/artigos)
            orphan_penalty = 8 if words[i - 1].lower() in {"a", "o", "e", "de", "do", "da", "em", "um", "que"} else 0
            score = overflow * 120 + balance + punct_bonus + orphan_penalty
            if score < best_score:
                best_score = score
                best_split = f"{l1}\n{l2}"
        if best_split:
            return best_split

    lines: list[str] = []
    current = ""
    for w in words:
        candidate = f"{current} {w}".strip()
        if len(candidate) <= max_chars_per_line or not current:
            current = candidate
        else:
            lines.append(current)
            current = w
    if current:
        lines.append(current)

    if len(lines) > max_lines:
        kept = lines[: max_lines - 1]
        kept.append(" ".join(lines[max_lines - 1 :]))
        return "\n".join(kept)
    return "\n".join(lines)


def shift_and_scale_cues(
    cues: list[SubtitleCue],
    offset_ms: int = 0,
    speed_factor: float = 1.0,
) -> list[SubtitleCue]:
    """
    Aplica deslocamento exato em milissegundos e/ou correção de velocidade/drift (ex.: 23.976 -> 25 fps).
    """
    adjusted: list[SubtitleCue] = []
    for i, c in enumerate(cues, start=1):
        new_start = max(0, int(round(c.start_ms * speed_factor + offset_ms)))
        new_end = max(new_start + 300, int(round(c.end_ms * speed_factor + offset_ms)))
        adjusted.append(
            SubtitleCue(
                index=i,
                start_ms=new_start,
                end_ms=new_end,
                text=c.text,
                original_text=c.original_text,
                src_lang=c.src_lang,
                speaker=c.speaker,
            )
        )
    return adjusted


class SubtitleQualityController:
    """
    Normaliza e audita uma lista de legendas segundo padrões de streaming (Netflix/Broadcast):
    - Sem sobreposição de timestamps
    - Gap mínimo entre legendas consecutivas (min_gap_ms)
    - Duração mínima/máxima e extensão automática quando CPS excede o limite e há folga até o próximo cue
    """

    def __init__(
        self,
        max_chars_per_line: int = 42,
        max_lines: int = 2,
        max_cps: float = 20.0,
        min_duration_ms: int = 1000,
        max_duration_ms: int = 6500,
        min_gap_ms: int = 40,
    ) -> None:
        self.max_chars_per_line = max_chars_per_line
        self.max_lines = max_lines
        self.max_cps = max_cps
        self.min_duration_ms = min_duration_ms
        self.max_duration_ms = max_duration_ms
        self.min_gap_ms = min_gap_ms

    def process(self, cues: list[SubtitleCue]) -> tuple[list[SubtitleCue], QCReport]:
        report = QCReport(total_cues=len(cues))
        if not cues:
            return [], report

        ordered = sorted(cues, key=lambda c: (c.start_ms, c.end_ms))
        fixed: list[SubtitleCue] = []

        for idx, cue in enumerate(ordered):
            start = max(0, cue.start_ms)
            end = max(start + 200, cue.end_ms)
            wrapped = wrap_subtitle_text(cue.text, self.max_chars_per_line, self.max_lines)

            # Evita sobreposição com o cue anterior mantendo gap mínimo
            if fixed and start < fixed[-1].end_ms + self.min_gap_ms:
                prev = fixed[-1]
                midpoint = (prev.end_ms + start) // 2
                if midpoint - prev.start_ms >= 500:
                    prev.end_ms = max(prev.start_ms + 500, start - self.min_gap_ms)
                else:
                    start = prev.end_ms + self.min_gap_ms
                    end = max(end, start + self.min_duration_ms)
                report.overlaps_fixed += 1

            # Calcula limite superior disponível antes do próximo cue
            next_start = ordered[idx + 1].start_ms - self.min_gap_ms if idx + 1 < len(ordered) else None

            # Garante duração mínima e tenta reduzir CPS excessivo usando folga disponível
            temp_cue = SubtitleCue(idx + 1, start, end, wrapped, cue.original_text, cue.src_lang, cue.speaker)
            ideal_ms = max(self.min_duration_ms, int((temp_cue.clean_length / max(1.0, self.max_cps)) * 1000))
            if end - start < ideal_ms:
                target_end = start + min(ideal_ms, self.max_duration_ms)
                if next_start is not None:
                    target_end = min(target_end, next_start)
                if target_end > end:
                    end = target_end
                    report.durations_extended += 1

            if end - start > self.max_duration_ms:
                end = start + self.max_duration_ms
                report.durations_clamped += 1

            final_cue = SubtitleCue(
                index=idx + 1,
                start_ms=start,
                end_ms=max(start + 250, end),
                text=wrapped,
                original_text=cue.original_text,
                src_lang=cue.src_lang,
                speaker=cue.speaker,
            )
            fixed.append(final_cue)

        cps_vals = [c.cps for c in fixed]
        report.avg_cps = round(sum(cps_vals) / len(cps_vals), 2)
        report.max_cps_seen = round(max(cps_vals), 2)
        for c in fixed:
            if c.cps > self.max_cps + 2.0:
                report.high_cps_warnings += 1
                report.warnings.append(f"Cue #{c.index} com CPS alto ({c.cps:.1f} > {self.max_cps})")

        return fixed, report


def parse_srt_or_vtt(content: str) -> list[SubtitleCue]:
    text = content.replace("\r\n", "\n").replace("\r", "\n").lstrip("\ufeff")
    blocks = re.split(r"\n\s*\n", text.strip())
    cues: list[SubtitleCue] = []
    idx = 1

    for block in blocks:
        lines = [line.rstrip() for line in block.split("\n") if line.strip() != ""]
        if not lines:
            continue
        if lines[0].upper().startswith(("WEBVTT", "NOTE", "STYLE")):
            continue

        time_line_idx = None
        for i, line in enumerate(lines):
            if "-->" in line:
                time_line_idx = i
                break
        if time_line_idx is None:
            continue

        parts = lines[time_line_idx].split("-->")
        if len(parts) != 2:
            continue

        start_ms = time_to_ms(parts[0])
        end_ms = time_to_ms(parts[1].split()[0])
        cue_text = "\n".join(lines[time_line_idx + 1 :]).strip()
        if cue_text:
            cues.append(SubtitleCue(index=idx, start_ms=start_ms, end_ms=end_ms, text=cue_text))
            idx += 1

    return cues


def format_srt(cues: list[SubtitleCue], bilingual: bool = False) -> str:
    out: list[str] = []
    for i, cue in enumerate(cues, start=1):
        body = cue.text
        if bilingual and cue.original_text:
            body = f"{cue.text}\n<i>{cue.original_text}</i>"
        out.append(f"{i}\n{ms_to_srt_time(cue.start_ms)} --> {ms_to_srt_time(cue.end_ms)}\n{body}")
    return "\n\n".join(out) + ("\n" if out else "")


def format_vtt(cues: list[SubtitleCue], bilingual: bool = False) -> str:
    out: list[str] = ["WEBVTT"]
    for i, cue in enumerate(cues, start=1):
        body = cue.text
        if bilingual and cue.original_text:
            body = f"{cue.text}\n<i>{cue.original_text}</i>"
        out.append(f"{i}\n{ms_to_vtt_time(cue.start_ms)} --> {ms_to_vtt_time(cue.end_ms)}\n{body}")
    return "\n\n".join(out) + "\n"


def format_ass(cues: list[SubtitleCue], style_cfg: dict | None = None, bilingual: bool = True) -> str:
    st = style_cfg or {}
    font = st.get("font_name", "DejaVu Sans")
    size = st.get("font_size", 22)
    prim = st.get("primary_color", "&H00FFFFFF")
    sec = st.get("secondary_color", "&H00B8C4D9")
    outl = st.get("outline_color", "&H00000000")
    back = st.get("back_color", "&H80000000")
    outline_w = st.get("outline", 2)
    shadow_w = st.get("shadow", 1)
    margin_v = st.get("margin_v", 28)

    header = [
        "[Script Info]",
        "Title: Legendas IA PT-BR (Sistema Integrado v3.0)",
        "ScriptType: v4.00+",
        "PlayResX: 1280",
        "PlayResY: 720",
        "WrapStyle: 0",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Default,{font},{size},{prim},{sec},{outl},{back},-1,0,0,0,100,100,0,0,1,{outline_w},{shadow_w},2,30,30,{margin_v},1",
        f"Style: Original,{font},{max(12, int(size) - 6)},{sec},{prim},{outl},{back},0,-1,0,0,100,100,0,0,1,1,1,2,30,30,{max(6, int(margin_v) - 18)},1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for cue in cues:
        s = ms_to_ass_time(cue.start_ms)
        e = ms_to_ass_time(cue.end_ms)
        pt_text = cue.text.replace("\n", r"\N")
        header.append(f"Dialogue: 1,{s},{e},Default,{cue.speaker},0,0,0,,{pt_text}")
        if bilingual and cue.original_text:
            orig_text = cue.original_text.replace("\n", r"\N")
            header.append(f"Dialogue: 0,{s},{e},Original,{cue.speaker},0,0,0,,{orig_text}")
    return "\n".join(header) + "\n"


def save_subtitles(
    cues: list[SubtitleCue],
    srt_path: Path | None = None,
    vtt_path: Path | None = None,
    ass_path: Path | None = None,
    bilingual_srt_path: Path | None = None,
    ass_style: dict | None = None,
) -> None:
    if srt_path:
        srt_path.parent.mkdir(parents=True, exist_ok=True)
        srt_path.write_text(format_srt(cues, bilingual=False), encoding="utf-8")
    if vtt_path:
        vtt_path.parent.mkdir(parents=True, exist_ok=True)
        vtt_path.write_text(format_vtt(cues, bilingual=False), encoding="utf-8")
    if ass_path:
        ass_path.parent.mkdir(parents=True, exist_ok=True)
        ass_path.write_text(format_ass(cues, style_cfg=ass_style, bilingual=True), encoding="utf-8")
    if bilingual_srt_path:
        bilingual_srt_path.parent.mkdir(parents=True, exist_ok=True)
        bilingual_srt_path.write_text(format_srt(cues, bilingual=True), encoding="utf-8")


class LiveSubtitleWriter:
    """
    Grava continuamente .SRT, .VTT, .ASS e opcionalmente .bilingual.srt em tempo real,
    com suporte a ajuste dinâmico de offset (sync_offset_ms).
    """

    def __init__(
        self,
        srt_path: Path,
        vtt_path: Path,
        ass_path: Path | None = None,
        bilingual_srt_path: Path | None = None,
        ass_style: dict | None = None,
        max_chars_per_line: int = 42,
        max_lines: int = 2,
        min_gap_ms: int = 40,
        sync_offset_ms: int = 0,
    ) -> None:
        self.srt_path = srt_path
        self.vtt_path = vtt_path
        self.ass_path = ass_path or srt_path.with_suffix(".ass")
        self.bilingual_srt_path = bilingual_srt_path
        self.ass_style = ass_style or {}
        self.max_chars_per_line = max_chars_per_line
        self.max_lines = max_lines
        self.min_gap_ms = min_gap_ms
        self.sync_offset_ms = sync_offset_ms
        self._cues: list[SubtitleCue] = []
        self._lock = threading.Lock()
        self.srt_path.parent.mkdir(parents=True, exist_ok=True)
        self.vtt_path.parent.mkdir(parents=True, exist_ok=True)

    def set_sync_offset(self, offset_ms: int) -> None:
        with self._lock:
            delta = int(offset_ms) - self.sync_offset_ms
            self.sync_offset_ms = int(offset_ms)
            if delta != 0 and self._cues:
                self._cues = shift_and_scale_cues(self._cues, offset_ms=delta)
                self._flush_files()

    def _flush_files(self) -> None:
        save_subtitles(
            self._cues,
            srt_path=self.srt_path,
            vtt_path=self.vtt_path,
            ass_path=self.ass_path,
            bilingual_srt_path=self.bilingual_srt_path,
            ass_style=self.ass_style,
        )

    def add_cue(
        self,
        start_ms: int,
        end_ms: int,
        translated_text: str,
        original_text: str = "",
        src_lang: str = "",
        speaker: str = "",
    ) -> SubtitleCue:
        wrapped = wrap_subtitle_text(translated_text, self.max_chars_per_line, self.max_lines)
        with self._lock:
            start_adj = max(0, start_ms + self.sync_offset_ms)
            end_adj = max(start_adj + 300, end_ms + self.sync_offset_ms)
            if self._cues and start_adj < self._cues[-1].end_ms + self.min_gap_ms:
                start_adj = self._cues[-1].end_ms + self.min_gap_ms
            if end_adj <= start_adj + 350:
                end_adj = start_adj + 1300

            cue = SubtitleCue(
                index=len(self._cues) + 1,
                start_ms=start_adj,
                end_ms=end_adj,
                text=wrapped,
                original_text=original_text,
                src_lang=src_lang,
                speaker=speaker,
            )
            self._cues.append(cue)
            self._flush_files()
            return cue

    def get_all(self) -> list[SubtitleCue]:
        with self._lock:
            return list(self._cues)

    def get_srt_string(self, bilingual: bool = False) -> str:
        with self._lock:
            return format_srt(self._cues, bilingual=bilingual)

    def get_vtt_string(self, bilingual: bool = False) -> str:
        with self._lock:
            return format_vtt(self._cues, bilingual=bilingual)

    def get_ass_string(self, bilingual: bool = True) -> str:
        with self._lock:
            return format_ass(self._cues, style_cfg=self.ass_style, bilingual=bilingual)
