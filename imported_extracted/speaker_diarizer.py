"""
AtlasFlame Acoustic Speaker Diarizer Lite (NumPy FFT — zero dependências pesadas):
Extrai uma impressão vocal espectral (centroid, rolloff, 8 bandas log-Mel aproximadas e F0 estimado)
de cada SpeechSegment PCM16 para agrupar automaticamente falantes distintos em tempo real:
  -> Speaker 1, Speaker 2, Speaker 3...
Permite formatar diálogos em legendas .SRT/.ASS com identificação de locutor.
"""

from __future__ import annotations

import numpy as np


class AcousticSpeakerDiarizer:
    def __init__(self, max_speakers: int = 4, similarity_threshold: float = 0.90) -> None:
        self.max_speakers = max(1, max_speakers)
        self.similarity_threshold = similarity_threshold
        self._centroids: list[tuple[str, np.ndarray, int]] = []  # (label, mean_vec, count)

    @staticmethod
    def extract_voiceprint(pcm16_bytes: bytes, sample_rate: int = 16000) -> np.ndarray:
        usable = pcm16_bytes[: len(pcm16_bytes) - (len(pcm16_bytes) % 2)]
        if len(usable) < 64:
            return np.zeros(10, dtype=np.float32)

        sig = np.frombuffer(usable, dtype=np.int16).astype(np.float32) / 32768.0
        n = min(sig.size, 8192)
        windowed = sig[:n] * np.hanning(n)
        spec = np.abs(np.fft.rfft(windowed)) + 1e-9
        freqs = np.fft.rfftfreq(n, d=1.0 / sample_rate)

        # 8 bandas espectrais cobrindo voz humana (80Hz -> 4000Hz)
        edges = np.geomspace(80.0, 4000.0, num=9)
        band_energies = []
        total = float(np.sum(spec)) + 1e-9
        for i in range(8):
            mask = (freqs >= edges[i]) & (freqs < edges[i + 1])
            band_energies.append(float(np.sum(spec[mask])) / total)

        # Spectral Centroid normalizado + Frequência dominante na banda vocal
        centroid_hz = float(np.sum(freqs * spec) / total)
        voice_mask = (freqs >= 85.0) & (freqs <= 1200.0)
        dom_hz = float(freqs[voice_mask][int(np.argmax(spec[voice_mask]))]) if np.any(voice_mask) else 200.0

        vec = np.array(band_energies + [centroid_hz / 4000.0, dom_hz / 1200.0], dtype=np.float32)
        norm = float(np.linalg.norm(vec))
        return vec / norm if norm > 0 else vec

    def identify_speaker(self, pcm16_bytes: bytes, sample_rate: int = 16000) -> tuple[str, float]:
        vp = self.extract_voiceprint(pcm16_bytes, sample_rate)
        if float(np.linalg.norm(vp)) == 0.0:
            return "Speaker 1", 0.5

        if not self._centroids:
            self._centroids.append(("Speaker 1", vp, 1))
            return "Speaker 1", 1.0

        sims = [float(np.dot(vp, c_vec)) for _, c_vec, _ in self._centroids]
        best_idx = int(np.argmax(sims))
        best_sim = sims[best_idx]

        if best_sim >= self.similarity_threshold or len(self._centroids) >= self.max_speakers:
            label, old_vec, cnt = self._centroids[best_idx]
            new_vec = (old_vec * cnt + vp) / (cnt + 1)
            new_vec /= float(np.linalg.norm(new_vec)) + 1e-9
            self._centroids[best_idx] = (label, new_vec, cnt + 1)
            return label, round(best_sim, 4)

        new_label = f"Speaker {len(self._centroids) + 1}"
        self._centroids.append((new_label, vp, 1))
        return new_label, 1.0

    def reset(self) -> None:
        self._centroids.clear()
