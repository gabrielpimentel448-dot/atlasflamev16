"""
Orquestrador Assíncrono em Tempo Real v3.0 (AtlasFlame Ignis-Nova):
- Filas limitadas com proteção Backpressure (drop-oldest)
- Diarização Acústica automática de locutores (Speaker 1 / Speaker 2 / ...)
- Deduplicação de sobreposições de borda do VAD
- Telemetria completa de ASR + Diarização + Tradução
"""

from __future__ import annotations

import queue
import threading
import time
from dataclasses import dataclass
from typing import Callable

from atlasflame.core.asr_whisper import ASRResult
from atlasflame.core.audio_capture import SpeechSegment
from atlasflame.core.speaker_diarizer import AcousticSpeakerDiarizer
from atlasflame.core.subtitle_io import LiveSubtitleWriter, SubtitleCue
from atlasflame.engines.orchestrator import AtlasFlameOrchestrator


@dataclass
class LiveSubtitleEvent:
    cue: SubtitleCue
    engine_name: str
    latency_ms: float
    from_cache: bool
    asr_ms: float = 0.0
    quality_score: float = 1.0
    speaker: str = ""


def strip_overlapping_prefix(prev_text: str, new_text: str, min_overlap_words: int = 3) -> str:
    if not prev_text or not new_text:
        return new_text
    prev_words = prev_text.strip().split()
    new_words = new_text.strip().split()
    max_k = min(len(prev_words), len(new_words), 8)
    for k in range(max_k, min_overlap_words - 1, -1):
        tail = [w.lower().strip(".,!?") for w in prev_words[-k:]]
        head = [w.lower().strip(".,!?") for w in new_words[:k]]
        if tail == head:
            remainder = " ".join(new_words[k:]).strip()
            return remainder if remainder else new_text
    return new_text


class RealtimeTranslationPipeline:
    def __init__(
        self,
        router: AtlasFlameOrchestrator,
        writer: LiveSubtitleWriter,
        asr_fn: Callable[[SpeechSegment], ASRResult | None],
        listeners: list[Callable[[LiveSubtitleEvent], None]] | None = None,
        max_audio_queue: int = 32,
        max_text_queue: int = 64,
        drop_oldest_on_backpressure: bool = True,
        deduplicate_overlap: bool = True,
        enable_diarization: bool = False,
        max_speakers: int = 4,
    ) -> None:
        self.router = router
        self.writer = writer
        self.asr_fn = asr_fn
        self.listeners = list(listeners or [])
        self.drop_oldest_on_backpressure = drop_oldest_on_backpressure
        self.deduplicate_overlap = deduplicate_overlap
        self.diarizer = AcousticSpeakerDiarizer(max_speakers=max_speakers) if enable_diarization else None

        self._audio_q: queue.Queue[SpeechSegment | None] = queue.Queue(maxsize=max(4, max_audio_queue))
        self._text_q: queue.Queue[tuple[ASRResult, float, str] | None] = queue.Queue(maxsize=max(4, max_text_queue))
        self._stop_event = threading.Event()
        self._asr_thread: threading.Thread | None = None
        self._trans_thread: threading.Thread | None = None
        self._last_asr_text = ""

        self.telemetry = {
            "submitted_segments": 0,
            "dropped_backpressure": 0,
            "processed_cues": 0,
            "asr_errors": 0,
            "translation_errors": 0,
            "avg_asr_ms": 0.0,
            "started_at": 0.0,
        }
        self._asr_total_ms = 0.0
        self._asr_count = 0

    def add_listener(self, cb: Callable[[LiveSubtitleEvent], None]) -> None:
        self.listeners.append(cb)

    def start(self) -> None:
        self._stop_event.clear()
        self.telemetry["started_at"] = time.time()
        self._asr_thread = threading.Thread(target=self._asr_worker, name="AtlasFlameASR", daemon=True)
        self._trans_thread = threading.Thread(target=self._translation_worker, name="AtlasFlameTrans", daemon=True)
        self._asr_thread.start()
        self._trans_thread.start()

    def submit_segment(self, segment: SpeechSegment) -> None:
        if self._stop_event.is_set():
            return
        self.telemetry["submitted_segments"] += 1
        try:
            self._audio_q.put_nowait(segment)
        except queue.Full:
            if self.drop_oldest_on_backpressure:
                try:
                    self._audio_q.get_nowait()
                    self.telemetry["dropped_backpressure"] += 1
                except queue.Empty:
                    pass
                self._audio_q.put_nowait(segment)
            else:
                self._audio_q.put(segment)

    def stop_and_drain(self, timeout: float = 15.0) -> None:
        self._audio_q.put(None)
        if self._asr_thread:
            self._asr_thread.join(timeout=timeout)
        self._text_q.put(None)
        if self._trans_thread:
            self._trans_thread.join(timeout=timeout)
        self._stop_event.set()

    def get_telemetry(self) -> dict:
        return {
            **self.telemetry,
            "audio_queue_depth": self._audio_q.qsize(),
            "text_queue_depth": self._text_q.qsize(),
        }

    def _asr_worker(self) -> None:
        while True:
            seg = self._audio_q.get()
            if seg is None:
                break
            t0 = time.perf_counter()
            try:
                speaker = ""
                if self.diarizer:
                    speaker, _ = self.diarizer.identify_speaker(seg.pcm16_bytes, seg.sample_rate)
                asr_res = self.asr_fn(seg)
                asr_ms = (time.perf_counter() - t0) * 1000.0
                self._asr_total_ms += asr_ms
                self._asr_count += 1
                self.telemetry["avg_asr_ms"] = round(self._asr_total_ms / self._asr_count, 2)

                if asr_res and asr_res.text.strip():
                    cleaned = asr_res.text.strip()
                    if self.deduplicate_overlap and self._last_asr_text:
                        cleaned = strip_overlapping_prefix(self._last_asr_text, cleaned)
                    self._last_asr_text = asr_res.text.strip()
                    asr_res.text = cleaned
                    self._text_q.put((asr_res, asr_ms, speaker))
            except Exception as exc:
                self.telemetry["asr_errors"] += 1
                print(f"[ASR ERRO] {exc}")

    def _translation_worker(self) -> None:
        while True:
            item = self._text_q.get()
            if item is None:
                break
            asr_res, asr_ms, speaker = item
            try:
                resp = self.router.translate(asr_res.text, src_lang=asr_res.language)
                cue_text = f"[{speaker}] {resp.translated_text}" if speaker else resp.translated_text
                cue = self.writer.add_cue(
                    start_ms=asr_res.start_ms,
                    end_ms=asr_res.end_ms,
                    translated_text=cue_text,
                    original_text=asr_res.text,
                    src_lang=resp.src_lang,
                    speaker=speaker,
                )
                self.telemetry["processed_cues"] += 1
                event = LiveSubtitleEvent(
                    cue=cue,
                    engine_name=resp.engine_name,
                    latency_ms=resp.latency_ms,
                    from_cache=resp.from_cache,
                    asr_ms=asr_ms,
                    quality_score=resp.quality_score,
                    speaker=speaker,
                )
                for listener in self.listeners:
                    try:
                        listener(event)
                    except Exception as cb_exc:
                        print(f"[LISTENER ERRO] {cb_exc}")
            except Exception as exc:
                self.telemetry["translation_errors"] += 1
                print(f"[TRADUÇÃO ERRO] {exc}")
