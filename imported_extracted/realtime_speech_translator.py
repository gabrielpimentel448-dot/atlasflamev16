"""
Pipeline Open-Source de Transcrição + Tradução Simultânea / Áudio para Legendas (.SRT/.VTT):
  - Motor ASR: SYSTRAN faster-whisper (CTranslate2 INT8/FP16 com filtro VAD)
  - Cascata de tradução: Argos Offline, NLLB-200 ou Ollama/TranslateGemma
  - Modo SimulStreaming: política incremental de confirmação por prefixo estável (LocalAgreement)
Repositórios de referência:
  - https://github.com/SYSTRAN/faster-whisper
  - https://github.com/ufal/SimulStreaming
"""

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List


@dataclass
class TimedSegment:
    start_sec: float
    end_sec: float
    source_text: str
    translated_text: str = ""


def format_timestamp(seconds: float, vtt: bool = False) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(ms_total, 3600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    sep = "." if vtt else ","
    return f"{hours:02d}:{minutes:02d}:{secs:02d}{sep}{ms:03d}"


class LocalAgreementBuffer:
    """
    Política inspirada no WhisperStreaming / SimulStreaming:
    Confirma apenas o maior prefixo de palavras idêntico entre duas hipóteses consecutivas,
    reduzindo cintilação em legendas ao vivo.
    """

    def __init__(self) -> None:
        self.confirmed_words: List[str] = []
        self.prev_hypothesis: List[str] = []

    def update(self, new_hypothesis_text: str) -> str:
        new_words = new_hypothesis_text.strip().split()
        common: List[str] = []
        for a, b in zip(self.prev_hypothesis, new_words):
            if a == b:
                common.append(a)
            else:
                break
        self.prev_hypothesis = new_words

        if len(common) > len(self.confirmed_words):
            newly_committed = common[len(self.confirmed_words) :]
            self.confirmed_words = common
            return " ".join(newly_committed)
        return ""

    def flush(self) -> str:
        if len(self.prev_hypothesis) > len(self.confirmed_words):
            rem = self.prev_hypothesis[len(self.confirmed_words) :]
            self.confirmed_words = list(self.prev_hypothesis)
            return " ".join(rem)
        return ""


def export_segments_to_subtitles(
    segments: List[TimedSegment], output_path: Path, as_vtt: bool = False, bilingual: bool = False
) -> None:
    blocks: List[str] = ["WEBVTT"] if as_vtt else []
    for idx, seg in enumerate(segments, start=1):
        t0 = format_timestamp(seg.start_sec, vtt=as_vtt)
        t1 = format_timestamp(seg.end_sec, vtt=as_vtt)
        text = f"{seg.translated_text}\n{seg.source_text}" if (bilingual and seg.translated_text) else (
            seg.translated_text or seg.source_text
        )
        blocks.append(f"{t0} --> {t1}\n{text}" if as_vtt else f"{idx}\n{t0} --> {t1}\n{text}")
    output_path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")


def transcribe_and_translate_media(
    media_path: str,
    output_subtitle: str,
    whisper_model: str = "medium",
    device: str = "auto",
    compute_type: str = "int8",
    translate_fn: Callable[[str], str] | None = None,
    bilingual: bool = False,
) -> List[TimedSegment]:
    from faster_whisper import WhisperModel

    model = WhisperModel(whisper_model, device=device, compute_type=compute_type)
    raw_segments, info = model.transcribe(media_path, vad_filter=True, beam_size=5)
    print(f"[Faster-Whisper] Idioma detectado: {info.language} (prob={info.language_probability:.2f})")

    results: List[TimedSegment] = []
    for s in raw_segments:
        src = s.text.strip()
        tr = translate_fn(src) if (translate_fn and src) else src
        results.append(TimedSegment(start_sec=s.start, end_sec=s.end, source_text=src, translated_text=tr))

    out_path = Path(output_subtitle)
    export_segments_to_subtitles(results, out_path, as_vtt=out_path.suffix.lower() == ".vtt", bilingual=bilingual)
    print(f"[SpeechTranslator] {len(results)} segmentos salvos em {out_path}")
    return results


def main():
    parser = argparse.ArgumentParser(description="Faster-Whisper + Tradutor de Legendas ao Vivo / Arquivo")
    parser.add_argument("--input-media", required=True, help="Arquivo .mp4, .mkv, .mp3 ou .wav")
    parser.add_argument("--output-sub", required=True, help="Saída .srt ou .vtt")
    parser.add_argument("--whisper-model", default="small")
    parser.add_argument("--src", default="en")
    parser.add_argument("--tgt", default="pt")
    parser.add_argument("--bilingual", action="store_true")
    args = parser.parse_args()

    import sys
    sys.path.append(str(Path(__file__).resolve().parents[1] / "02_argos_offline"))
    from argos_offline_translator import translate_offline

    transcribe_and_translate_media(
        args.input_media,
        args.output_sub,
        whisper_model=args.whisper_model,
        translate_fn=lambda t: translate_offline(t, args.src, args.tgt),
        bilingual=args.bilingual,
    )


if __name__ == "__main__":
    main()
