"""
Infraestrutura Base de Motores v3.0:
- TranslationCache v3 (SQLite WAL mode + LRU + TTL + contagem de hits + Export/Import de Memória de Tradução JSON)
- EngineCircuitBreaker (evita penalizar latência em motores offline/com erro e testa recuperação automaticamente)
- RollingContextWindow thread-safe
"""

from __future__ import annotations

import collections
import hashlib
import sqlite3
import threading
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path


@dataclass
class TranslationRequest:
    text: str
    src_lang: str
    tgt_lang: str = "pt"
    glossary: dict[str, str] | None = None
    context: list[tuple[str, str]] | None = None


@dataclass
class TranslationResponse:
    translated_text: str
    engine_name: str
    src_lang: str
    tgt_lang: str
    latency_ms: float
    from_cache: bool = False
    quality_score: float = 1.0
    quality_flags: list[str] | None = None


class TranslationEngine(ABC):
    name: str = "base"

    @abstractmethod
    def translate(self, req: TranslationRequest) -> str:
        """Traduz uma única frase/legenda."""

    def translate_batch(self, requests: list[TranslationRequest]) -> list[str]:
        return [self.translate(r) for r in requests]


class EngineCircuitBreaker:
    """
    Circuit Breaker por motor:
      CLOSED    -> operando normalmente
      OPEN      -> falhou N vezes seguidas; pula imediatamente até passar recovery_timeout_sec
      HALF_OPEN -> permite 1 tentativa de sonda para reabrir se o serviço voltou
    """

    def __init__(self, failure_threshold: int = 3, recovery_timeout_sec: float = 45.0) -> None:
        self.failure_threshold = max(1, failure_threshold)
        self.recovery_timeout_sec = max(1.0, recovery_timeout_sec)
        self._failures = 0
        self._state = "CLOSED"
        self._opened_at = 0.0
        self._last_error = ""
        self._lock = threading.Lock()

    def allow_request(self) -> bool:
        with self._lock:
            if self._state == "CLOSED":
                return True
            if self._state == "OPEN":
                if (time.monotonic() - self._opened_at) >= self.recovery_timeout_sec:
                    self._state = "HALF_OPEN"
                    return True
                return False
            return True  # HALF_OPEN

    def record_success(self) -> None:
        with self._lock:
            self._failures = 0
            self._state = "CLOSED"
            self._last_error = ""

    def record_failure(self, err: str) -> None:
        with self._lock:
            self._failures += 1
            self._last_error = err[:240]
            if self._failures >= self.failure_threshold or self._state == "HALF_OPEN":
                self._state = "OPEN"
                self._opened_at = time.monotonic()

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "state": self._state,
                "consecutive_failures": self._failures,
                "last_error": self._last_error,
            }


class TranslationCache:
    """Cache híbrido (LRU em memória + SQLite WAL persistente) com TTL e Export/Import de Memória de Tradução."""

    def __init__(
        self,
        db_path: str | Path | None = None,
        memory_limit: int = 4096,
        ttl_hours: float = 720.0,
    ) -> None:
        self._mem: collections.OrderedDict[str, tuple[str, float]] = collections.OrderedDict()
        self._limit = memory_limit
        self._ttl_sec = max(60.0, ttl_hours * 3600.0)
        self._lock = threading.Lock()
        self._conn: sqlite3.Connection | None = None

        if db_path:
            path = Path(db_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            self._conn = sqlite3.connect(str(path), check_same_thread=False)
            self._conn.execute("PRAGMA journal_mode=WAL;")
            self._conn.execute("PRAGMA synchronous=NORMAL;")
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS translations (
                    cache_key TEXT PRIMARY KEY,
                    engine TEXT NOT NULL,
                    src_lang TEXT NOT NULL,
                    tgt_lang TEXT NOT NULL,
                    src_text TEXT NOT NULL,
                    tgt_text TEXT NOT NULL,
                    created_at REAL NOT NULL DEFAULT 0,
                    hits INTEGER NOT NULL DEFAULT 1
                )
                """
            )
            self._conn.commit()

    @staticmethod
    def make_key(engine: str, src_lang: str, tgt_lang: str, text: str, glossary: dict[str, str] | None) -> str:
        gloss_str = "|".join(f"{k}={v}" for k, v in sorted((glossary or {}).items()))
        raw = f"{engine}::{src_lang}->{tgt_lang}::{gloss_str}::{text.strip()}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def get(self, key: str) -> str | None:
        now = time.time()
        with self._lock:
            if key in self._mem:
                val, created_at = self._mem[key]
                if (now - created_at) <= self._ttl_sec:
                    self._mem.move_to_end(key)
                    return val
                del self._mem[key]
            if self._conn:
                row = self._conn.execute(
                    "SELECT tgt_text, created_at FROM translations WHERE cache_key = ?", (key,)
                ).fetchone()
                if row:
                    tgt_text, created_at = row
                    if created_at == 0 or (now - created_at) <= self._ttl_sec:
                        self._conn.execute(
                            "UPDATE translations SET hits = hits + 1 WHERE cache_key = ?", (key,)
                        )
                        self._conn.commit()
                        self._mem[key] = (tgt_text, created_at or now)
                        if len(self._mem) > self._limit:
                            self._mem.popitem(last=False)
                        return tgt_text
        return None

    def put(self, key: str, engine: str, src_lang: str, tgt_lang: str, src_text: str, tgt_text: str) -> None:
        now = time.time()
        with self._lock:
            self._mem[key] = (tgt_text, now)
            self._mem.move_to_end(key)
            if len(self._mem) > self._limit:
                self._mem.popitem(last=False)
            if self._conn:
                self._conn.execute(
                    """
                    INSERT OR REPLACE INTO translations
                    (cache_key, engine, src_lang, tgt_lang, src_text, tgt_text, created_at, hits)
                    VALUES (?, ?, ?, ?, ?, ?, ?, COALESCE((SELECT hits FROM translations WHERE cache_key = ?), 0) + 1)
                    """,
                    (key, engine, src_lang, tgt_lang, src_text, tgt_text, now, key),
                )
                self._conn.commit()

    def export_tm(self, limit: int = 5000) -> list[dict]:
        """Exporta a Memória de Tradução (TM) acumulada em formato JSON estruturado."""
        with self._lock:
            if not self._conn:
                return []
            rows = self._conn.execute(
                """
                SELECT engine, src_lang, tgt_lang, src_text, tgt_text, hits, created_at
                FROM translations
                ORDER BY hits DESC, created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [
                {
                    "engine": r[0],
                    "src_lang": r[1],
                    "tgt_lang": r[2],
                    "src_text": r[3],
                    "tgt_text": r[4],
                    "hits": r[5],
                    "created_at": r[6],
                }
                for r in rows
            ]

    def import_tm(self, entries: list[dict]) -> int:
        count = 0
        for item in entries:
            eng = str(item.get("engine", "imported"))
            src_l = str(item.get("src_lang", "auto"))
            tgt_l = str(item.get("tgt_lang", "pt"))
            src_t = str(item.get("src_text", "")).strip()
            tgt_t = str(item.get("tgt_text", "")).strip()
            if src_t and tgt_t:
                k = self.make_key(eng, src_l, tgt_l, src_t, None)
                self.put(k, eng, src_l, tgt_l, src_t, tgt_t)
                count += 1
        return count

    def close(self) -> None:
        with self._lock:
            if self._conn:
                self._conn.close()
                self._conn = None


class RollingContextWindow:
    def __init__(self, max_items: int = 6) -> None:
        self._buf: collections.deque[tuple[str, str]] = collections.deque(maxlen=max_items)
        self._lock = threading.Lock()

    def add(self, src_text: str, tgt_text: str) -> None:
        with self._lock:
            self._buf.append((src_text.strip(), tgt_text.strip()))

    def snapshot(self) -> list[tuple[str, str]]:
        with self._lock:
            return list(self._buf)
