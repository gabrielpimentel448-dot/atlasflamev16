"""
Captura de Áudio em Tempo Real v3.0:
- AdaptiveSpectralVADSegmenter: combina energia RMS + Zero-Crossing Rate (ZCR) +
  razão espectral na banda de voz humana (300Hz–3400Hz via FFT) para rejeitar música/estática
- Suporte a Microfone, Loopback de Sistema e Streams IPTV/HLS (.m3u8) com reconexão automática via FFmpeg
"""

from __future__ import annotations

import array
import collections
import math
import queue
import shutil
import subprocess
import threading
from dataclasses import dataclass
from typing import Callable


@dataclass
class SpeechSegment:
    pcm16_bytes: bytes
    sample_rate: int
    start_ms: int
    end_ms: int
    voice_confidence: float = 1.0


def analyze_pcm16_frame(pcm_bytes: bytes, sample_rate: int = 16000, spectral: bool = True) -> tuple[float, float, float]:
    """
    Analisa um chunk PCM16 mono retornando:
      (rms_norm, zero_crossing_rate, voice_band_energy_ratio)
    Usa FFT via NumPy quando disponível para separar voz humana (300Hz-3400Hz) de ruído grave/agudo.
    """
    if not pcm_bytes:
        return 0.0, 0.0, 0.0
    usable = pcm_bytes[: len(pcm_bytes) - (len(pcm_bytes) % 2)]
    if not usable:
        return 0.0, 0.0, 0.0

    if spectral:
        try:
            import numpy as np

            sig = np.frombuffer(usable, dtype=np.int16).astype(np.float32) / 32768.0
            if sig.size < 8:
                return 0.0, 0.0, 0.0
            rms = float(np.sqrt(np.mean(sig * sig)))
            zcr = float(np.mean(np.abs(np.diff(np.signbit(sig)))))
            spectrum = np.abs(np.fft.rfft(sig * np.hanning(sig.size))) ** 2
            total_energy = float(np.sum(spectrum)) + 1e-12
            freqs = np.fft.rfftfreq(sig.size, d=1.0 / sample_rate)
            voice_mask = (freqs >= 250.0) & (freqs <= 3600.0)
            voice_ratio = float(np.sum(spectrum[voice_mask])) / total_energy
            return rms, zcr, voice_ratio
        except Exception:
            pass

    samples = array.array("h")
    samples.frombytes(usable)
    n = len(samples)
    if n < 2:
        return 0.0, 0.0, 0.0
    mean_sq = sum(s * s for s in samples) / n
    rms = math.sqrt(mean_sq) / 32768.0
    crossings = sum(1 for i in range(1, n) if (samples[i - 1] >= 0) != (samples[i] >= 0))
    zcr = crossings / (n - 1)
    return rms, zcr, 0.75


def compute_rms_pcm16(pcm_bytes: bytes) -> float:
    rms, _, _ = analyze_pcm16_frame(pcm_bytes, spectral=False)
    return rms


class RealtimeVADSegmenter:
    """
    Segmentador VAD Espectral Adaptativo v3.0:
    - Rejeita silêncio, ruído branco de alta frequência (ZCR alto) e batidas graves fora da banda de voz
    - Mantém pré-buffer (pre_roll) para não cortar consoantes iniciais
    - Calcula confiança média de voz por segmento emitido
    """

    def __init__(
        self,
        sample_rate: int = 16000,
        chunk_ms: int = 30,
        energy_threshold: float = 0.015,
        vad_mode: str = "spectral",
        voice_band_min_ratio: float = 0.32,
        zcr_max_threshold: float = 0.38,
        min_speech_sec: float = 0.55,
        silence_duration_sec: float = 0.50,
        max_segment_sec: float = 5.5,
        pre_roll_sec: float = 0.35,
    ) -> None:
        self.sample_rate = sample_rate
        self.chunk_ms = chunk_ms
        self.energy_threshold = energy_threshold
        self.use_spectral = vad_mode.lower() == "spectral"
        self.voice_band_min_ratio = voice_band_min_ratio
        self.zcr_max_threshold = zcr_max_threshold
        self.min_speech_chunks = max(1, int((min_speech_sec * 1000) / chunk_ms))
        self.silence_chunks_limit = max(1, int((silence_duration_sec * 1000) / chunk_ms))
        self.max_segment_chunks = max(2, int((max_segment_sec * 1000) / chunk_ms))
        pre_roll_chunks = max(1, int((pre_roll_sec * 1000) / chunk_ms))

        self._pre_roll: collections.deque[tuple[int, bytes]] = collections.deque(maxlen=pre_roll_chunks)
        self._active_chunks: list[bytes] = []
        self._active_confidences: list[float] = []
        self._in_speech = False
        self._speech_start_ms = 0
        self._silence_count = 0
        self._noise_floor = energy_threshold * 0.5
        self._elapsed_ms = 0

    def feed_chunk(self, pcm_chunk: bytes) -> SpeechSegment | None:
        chunk_start_ms = self._elapsed_ms
        self._elapsed_ms += self.chunk_ms
        rms, zcr, voice_ratio = analyze_pcm16_frame(pcm_chunk, self.sample_rate, spectral=self.use_spectral)

        adaptive_thresh = max(self.energy_threshold, self._noise_floor * 2.2)
        energy_ok = rms >= adaptive_thresh
        spectral_ok = (not self.use_spectral) or (
            voice_ratio >= self.voice_band_min_ratio and zcr <= self.zcr_max_threshold
        )
        is_speech = energy_ok and spectral_ok

        if not self._in_speech:
            self._pre_roll.append((chunk_start_ms, pcm_chunk))
            if is_speech:
                self._in_speech = True
                self._silence_count = 0
                self._speech_start_ms = self._pre_roll[0][0]
                self._active_chunks = [c for _, c in self._pre_roll]
                self._active_confidences = [voice_ratio]
                self._pre_roll.clear()
            else:
                self._noise_floor = 0.96 * self._noise_floor + 0.04 * rms
            return None

        self._active_chunks.append(pcm_chunk)
        if is_speech:
            self._silence_count = 0
            self._active_confidences.append(voice_ratio)
        else:
            self._silence_count += 1

        reached_silence = self._silence_count >= self.silence_chunks_limit
        reached_max_len = len(self._active_chunks) >= self.max_segment_chunks

        if reached_silence or reached_max_len:
            return self.flush()
        return None

    def flush(self) -> SpeechSegment | None:
        if not self._active_chunks:
            self._in_speech = False
            self._silence_count = 0
            return None

        chunks = self._active_chunks
        confs = self._active_confidences
        start_ms = self._speech_start_ms
        end_ms = self._elapsed_ms
        self._active_chunks = []
        self._active_confidences = []
        self._in_speech = False
        self._silence_count = 0

        if len(chunks) < self.min_speech_chunks:
            return None

        avg_conf = round(sum(confs) / max(1, len(confs)), 3)
        return SpeechSegment(
            pcm16_bytes=b"".join(chunks),
            sample_rate=self.sample_rate,
            start_ms=start_ms,
            end_ms=end_ms,
            voice_confidence=avg_conf,
        )


def list_audio_devices() -> list[dict]:
    try:
        import sounddevice as sd
    except ImportError as exc:
        raise RuntimeError(
            "Biblioteca 'sounddevice' não instalada. Instale com: pip install sounddevice"
        ) from exc

    devices = []
    for idx, dev in enumerate(sd.query_devices()):
        if dev["max_input_channels"] > 0:
            devices.append(
                {
                    "index": idx,
                    "name": dev["name"],
                    "channels": dev["max_input_channels"],
                    "default_samplerate": dev["default_samplerate"],
                }
            )
    return devices


class MicrophoneAudioSource:
    def __init__(
        self,
        segmenter: RealtimeVADSegmenter,
        on_segment: Callable[[SpeechSegment], None],
        device: int | str | None = None,
    ) -> None:
        self.segmenter = segmenter
        self.on_segment = on_segment
        self.device = device
        self._stop_event = threading.Event()
        self._raw_queue: queue.Queue[bytes] = queue.Queue(maxsize=250)

    def start(self) -> None:
        try:
            import sounddevice as sd
        except ImportError as exc:
            raise RuntimeError("Instale 'sounddevice': pip install sounddevice") from exc

        blocksize = int(self.segmenter.sample_rate * (self.segmenter.chunk_ms / 1000.0))

        def _callback(indata, frames, time_info, status):
            if self._stop_event.is_set():
                return
            try:
                self._raw_queue.put_nowait(bytes(indata))
            except queue.Full:
                pass

        dev_arg = int(self.device) if isinstance(self.device, str) and self.device.isdigit() else self.device
        with sd.RawInputStream(
            samplerate=self.segmenter.sample_rate,
            blocksize=blocksize,
            device=dev_arg,
            dtype="int16",
            channels=1,
            callback=_callback,
        ):
            while not self._stop_event.is_set():
                try:
                    chunk = self._raw_queue.get(timeout=0.2)
                except queue.Empty:
                    continue
                seg = self.segmenter.feed_chunk(chunk)
                if seg:
                    self.on_segment(seg)

        rem = self.segmenter.flush()
        if rem:
            self.on_segment(rem)

    def stop(self) -> None:
        self._stop_event.set()


class FFmpegStreamAudioSource:
    """
    Captura áudio de streams de rede (IPTV/HLS .m3u8/RTMP/RTSP/HTTP) ou arquivos locais via FFmpeg,
    com reconexão automática em quedas temporárias de rede.
    """

    def __init__(
        self,
        source_url_or_path: str,
        segmenter: RealtimeVADSegmenter,
        on_segment: Callable[[SpeechSegment], None],
        realtime_pace: bool = False,
        auto_reconnect: bool = True,
        reconnect_delay_sec: int = 5,
        extra_input_args: list[str] | None = None,
    ) -> None:
        self.source = source_url_or_path
        self.segmenter = segmenter
        self.on_segment = on_segment
        self.realtime_pace = realtime_pace
        self.auto_reconnect = auto_reconnect
        self.reconnect_delay_sec = reconnect_delay_sec
        self.extra_input_args = extra_input_args or []
        self._stop_event = threading.Event()
        self._proc: subprocess.Popen | None = None

    def build_ffmpeg_command(self) -> list[str]:
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error"]
        is_network = self.source.lower().startswith(("http://", "https://"))
        if is_network and self.auto_reconnect:
            cmd += [
                "-reconnect", "1",
                "-reconnect_streamed", "1",
                "-reconnect_delay_max", str(self.reconnect_delay_sec),
            ]
        if self.realtime_pace:
            cmd.append("-re")
        cmd += self.extra_input_args
        cmd += [
            "-i", self.source,
            "-vn",
            "-ac", "1",
            "-ar", str(self.segmenter.sample_rate),
            "-f", "s16le",
            "pipe:1",
        ]
        return cmd

    def start(self) -> None:
        if shutil.which("ffmpeg") is None:
            raise RuntimeError("FFmpeg não encontrado no PATH. Instale com: sudo apt install ffmpeg")

        chunk_bytes = int(self.segmenter.sample_rate * (self.segmenter.chunk_ms / 1000.0)) * 2
        cmd = self.build_ffmpeg_command()
        self._proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        assert self._proc.stdout is not None

        try:
            while not self._stop_event.is_set():
                data = self._proc.stdout.read(chunk_bytes)
                if not data:
                    break
                if len(data) < chunk_bytes:
                    data = data.ljust(chunk_bytes, b"\x00")
                seg = self.segmenter.feed_chunk(data)
                if seg:
                    self.on_segment(seg)
        finally:
            rem = self.segmenter.flush()
            if rem:
                self.on_segment(rem)
            self.stop()

    def stop(self) -> None:
        self._stop_event.set()
        if self._proc and self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self._proc.kill()
