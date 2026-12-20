#!/usr/bin/env python3
"""PCM16 speech detection and cascading Atlas Flame speech recognition."""
from __future__ import annotations

import io
import json
import os
import re
import shutil
import struct
import subprocess
import tempfile
import time
import urllib.request
import uuid
import wave
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

HALLUCINATIONS = {
    "legendas pela comunidade amara.org",
    "obrigado por assistir",
    "subtitles by",
    "thanks for watching",
}


@dataclass
class SpeechConfig:
    sample_rate: int = 16000
    rms_min: float = 320.0
    zcr_min: float = 0.015
    zcr_max: float = 0.45
    language: str = "auto"
    model_size: str = "small"
    whisper_bin: str = ""
    model_path: str = ""
    provider_order: list[str] = field(
        default_factory=lambda: ["faster_whisper", "whisper_cpp", "groq", "openai"]
    )
    timeout_sec: int = 30


@dataclass
class SpeechResult:
    text: str
    language: str
    provider: str
    confidence: float
    is_speech: bool
    latency_ms: float
    metrics: dict[str, Any] = field(default_factory=dict)


def analyze_pcm16(pcm: bytes, sample_rate: int = 16000) -> dict[str, float]:
    n = len(pcm) // 2
    if n < 2 or sample_rate <= 0:
        return {"rms": 0.0, "zcr": 0.0, "duration_sec": 0.0}
    samples = struct.unpack(f"<{n}h", pcm[: n * 2])
    sum_sq = sum(float(sample) ** 2 for sample in samples)
    crossings = sum(
        (samples[index - 1] >= 0) != (samples[index] >= 0)
        for index in range(1, n)
    )
    return {
        "rms": round((sum_sq / n) ** 0.5, 2),
        "zcr": round(crossings / float(n - 1), 4),
        "duration_sec": round(n / float(sample_rate), 3),
    }


def pcm16_to_wav(pcm: bytes, sample_rate: int = 16000) -> bytes:
    if len(pcm) % 2:
        raise ValueError("PCM16 precisa conter um número par de bytes")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(pcm)
    return buf.getvalue()


class AtlasFlameSpeechRecognizer:
    def __init__(self, cfg: SpeechConfig | None = None) -> None:
        self.cfg = cfg or SpeechConfig()
        self._last_text = ""
        self._faster_model: Any = None

    def is_speech(self, pcm: bytes) -> tuple[bool, dict[str, float]]:
        metrics = analyze_pcm16(pcm, self.cfg.sample_rate)
        detected = (
            metrics["duration_sec"] >= 0.35
            and metrics["rms"] >= self.cfg.rms_min
            and self.cfg.zcr_min <= metrics["zcr"] <= self.cfg.zcr_max
        )
        return detected, metrics

    def _clean(self, text: str) -> str:
        clean = re.sub(r"\s+", " ", (text or "").strip())
        if not clean or clean.lower().strip(" .!?") in HALLUCINATIONS:
            return ""
        self._last_text = clean
        return clean

    def _transcribe_faster_whisper(self, wav_path: str) -> tuple[str, str]:
        from faster_whisper import WhisperModel

        if self._faster_model is None:
            self._faster_model = WhisperModel(
                self.cfg.model_size,
                device=os.getenv("ATLAS_ASR_DEVICE", "cpu"),
                compute_type=os.getenv("ATLAS_ASR_COMPUTE_TYPE", "int8"),
            )
        language = None if self.cfg.language == "auto" else self.cfg.language.split("-")[0]
        segments, info = self._faster_model.transcribe(wav_path, language=language)
        return " ".join(segment.text.strip() for segment in segments), info.language or self.cfg.language

    def _transcribe_whisper_cpp(self, wav_path: str) -> tuple[str, str]:
        binary = self.cfg.whisper_bin or os.getenv("ATLAS_WHISPER_CPP_BIN", "whisper-cli")
        model = self.cfg.model_path or os.getenv("ATLAS_WHISPER_CPP_MODEL", "")
        if not model or not Path(model).is_file() or not shutil.which(binary):
            raise RuntimeError("whisper.cpp requer ATLAS_WHISPER_CPP_BIN e ATLAS_WHISPER_CPP_MODEL válidos")
        with tempfile.TemporaryDirectory(prefix="atlas-whisper-") as temp_dir:
            output_prefix = str(Path(temp_dir) / "transcript")
            command = [binary, "-m", model, "-f", wav_path, "-otxt", "-of", output_prefix, "--no-prints"]
            if self.cfg.language != "auto":
                command.extend(["-l", self.cfg.language.split("-")[0]])
            subprocess.run(
                command,
                check=True,
                capture_output=True,
                text=True,
                timeout=self.cfg.timeout_sec,
            )
            transcript = Path(f"{output_prefix}.txt")
            if not transcript.is_file():
                raise RuntimeError("whisper.cpp não gerou o arquivo de transcrição")
            return transcript.read_text(encoding="utf-8").strip(), self.cfg.language

    def _transcribe_remote(self, wav_data: bytes, provider: str) -> tuple[str, str]:
        if provider == "groq":
            api_key = os.getenv("GROQ_API_KEY", "")
            url = os.getenv("ATLAS_GROQ_TRANSCRIPT_URL", "https://api.groq.com/openai/v1/audio/transcriptions")
            model = os.getenv("ATLAS_GROQ_ASR_MODEL", "whisper-large-v3-turbo")
        else:
            api_key = os.getenv("OPENAI_API_KEY", "")
            url = os.getenv("ATLAS_OPENAI_TRANSCRIPT_URL", "https://api.openai.com/v1/audio/transcriptions")
            model = os.getenv("ATLAS_OPENAI_ASR_MODEL", "whisper-1")
        if not api_key:
            raise RuntimeError(f"credencial de ASR não configurada para {provider}")

        boundary = f"----AtlasFlame{uuid.uuid4().hex}"
        fields = [("model", model)]
        if self.cfg.language != "auto":
            fields.append(("language", self.cfg.language.split("-")[0]))
        chunks: list[bytes] = []
        for name, value in fields:
            chunks.extend(
                [
                    f"--{boundary}\r\n".encode(),
                    f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode(),
                    value.encode(),
                    b"\r\n",
                ]
            )
        chunks.extend(
            [
                f"--{boundary}\r\n".encode(),
                b'Content-Disposition: form-data; name="file"; filename="audio.wav"\r\n',
                b"Content-Type: audio/wav\r\n\r\n",
                wav_data,
                b"\r\n",
                f"--{boundary}--\r\n".encode(),
            ]
        )
        request = urllib.request.Request(
            url,
            data=b"".join(chunks),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": f"multipart/form-data; boundary={boundary}",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=self.cfg.timeout_sec) as response:
            payload = json.loads(response.read().decode("utf-8"))
        return str(payload.get("text", "")), str(payload.get("language") or self.cfg.language)

    def recognize_pcm(self, pcm: bytes) -> SpeechResult:
        started = time.perf_counter()
        detected, metrics = self.is_speech(pcm)
        if not detected:
            return SpeechResult("", self.cfg.language, "vad_skip", 0.0, False,
                                round((time.perf_counter() - started) * 1000, 2), metrics)
        wav_data = pcm16_to_wav(pcm, self.cfg.sample_rate)
        errors: list[str] = []
        for provider in self.cfg.provider_order:
            try:
                if provider in {"faster_whisper", "whisper_cpp"}:
                    with tempfile.NamedTemporaryFile(suffix=".wav") as wav_file:
                        wav_file.write(wav_data)
                        wav_file.flush()
                        if provider == "faster_whisper":
                            text, language = self._transcribe_faster_whisper(wav_file.name)
                        else:
                            text, language = self._transcribe_whisper_cpp(wav_file.name)
                elif provider in {"groq", "openai"}:
                    text, language = self._transcribe_remote(wav_data, provider)
                else:
                    errors.append(f"{provider}: provedor desconhecido")
                    continue
                clean = self._clean(text)
                if clean:
                    metrics["provider_errors"] = errors
                    return SpeechResult(
                        clean,
                        language,
                        provider,
                        0.0,
                        True,
                        round((time.perf_counter() - started) * 1000, 2),
                        metrics,
                    )
            except Exception as exc:
                errors.append(f"{provider}: {type(exc).__name__}: {exc}")
        metrics["provider_errors"] = errors
        return SpeechResult(
            "",
            self.cfg.language,
            "providers_unavailable",
            0.0,
            True,
            round((time.perf_counter() - started) * 1000, 2),
            metrics,
        )
