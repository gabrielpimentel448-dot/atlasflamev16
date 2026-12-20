"""
AtlasFlame Live Event Bus (Pub/Sub Thread-Safe em Tempo Real):
Mantém todos os clientes (Web Studio SSE, Watchdog, Overlay, Segurança e Auto-Evolução)
sincronizados em tempo real com histórico recente e proteção de backpressure.
"""

from __future__ import annotations

import collections
import queue
import threading
from datetime import datetime, timezone


class LiveEventBus:
    def __init__(self, history_size: int = 100) -> None:
        self._lock = threading.Lock()
        self._subscribers: list[queue.Queue[dict]] = []
        self._history: collections.deque[dict] = collections.deque(maxlen=history_size)

    def publish(self, topic: str, payload: dict) -> dict:
        event = {
            "topic": topic,
            "ts": datetime.now(timezone.utc).isoformat(),
            "payload": payload,
        }
        with self._lock:
            self._history.append(event)
            for q in list(self._subscribers):
                try:
                    q.put_nowait(event)
                except queue.Full:
                    try:
                        q.get_nowait()
                        q.put_nowait(event)
                    except Exception:
                        pass
        return event

    def subscribe(self, maxsize: int = 64) -> queue.Queue[dict]:
        q: queue.Queue[dict] = queue.Queue(maxsize=maxsize)
        with self._lock:
            self._subscribers.append(q)
        return q

    def unsubscribe(self, q: queue.Queue[dict]) -> None:
        with self._lock:
            if q in self._subscribers:
                self._subscribers.remove(q)

    def recent(self, limit: int = 20) -> list[dict]:
        with self._lock:
            return list(self._history)[-limit:]
