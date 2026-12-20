"""
Motor ASR (Reconhecimento de Fala) em tempo real e em lote baseado em faster-whisper (CTranslate2).
Suporta detecção automática entre 99+ idiomas (Inglês, Chinês, Japonês, Coreano, Espanhol, etc.).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from atlasflame.core.languages import normalize_lang_code


@dataclass
class ASRResult:
    text: str
    language: str
    language_probability: float
    start_ms: int
    end_ms: int


class WhisperRealtimeASR:
    def __init__(
        self,
        model_size: str = "small",
        device: str = "auto",
        compute_type: str = "int8",
        beam_size: int = 2,
        vad_filter: bool = True,
    ) -> None:
        try:
            from faster_whisper import WhisperModel
        except ImportError as exc:
            raise RuntimeError(
                "Instale 'faster-whisper' para transcrição de áudio: pip install faster-whisper"
            ) from exc

        self.beam_size = beam_size
        self.vad_filter = vad_filter
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)
        self._last_prompt = ""

    def transcribe_pcm16(
        self,
        pcm16_bytes: bytes,
        start_ms: int,
        end_ms: int,
        language: str = "auto",
    ) -> ASRResult | None:
        try:
            import numpy as np
        except ImportError as exc:
            raise RuntimeError("Instale 'numpy': pip install numpy") from exc

        audio_np = np.frombuffer(pcm16_bytes, dtype=np.int16).astype(np.float32) / 32768.0
        lang_param = None if normalize_lang_code(language) == "auto" else normalize_lang_code(language)

        segments, info = self.model.transcribe(
            audio_np,
            language=lang_param,
            beam_size=self.beam_size,
            vad_filter=self.vad_filter,
            condition_on_previous_text=False,
            initial_prompt=self._last_prompt[-120:] if self._last_prompt else None,
        )

        text_parts = [seg.text.strip() for seg in segments if seg.text.strip()]
        full_text = " ".join(text_parts).strip()
        if not full_text:
            return None

        self._last_prompt = full_text
        detected = normalize_lang_code(info.language)
        return ASRResult(
            text=full_text,
            language=detected,
            language_probability=float(getattr(info, "language_probability", 1.0)),
            start_ms=start_ms,
            end_ms=end_ms,
        )

    def transcribe_file(
        self,
        media_path: str | Path,
        language: str = "auto",
    ) -> list[ASRResult]:
        lang_param = None if normalize_lang_code(language) == "auto" else normalize_lang_code(language)
        segments, info = self.model.transcribe(
            str(media_path),
            language=lang_param,
            beam_size=max(3, self.beam_size),
            vad_filter=self.vad_filter,
            word_timestamps=True,
        )
        detected = normalize_lang_code(info.language)
        results: list[ASRResult] = []
        for seg in segments:
            txt = seg.text.strip()
            if not txt:
                continue
            results.append(
                ASRResult(
                    text=txt,
                    language=detected,
                    language_probability=float(getattr(info, "language_probability", 1.0)),
                    start_ms=int(round(seg.start * 1000)),
                    end_ms=int(round(seg.end * 1000)),
                )
            )
        return results
