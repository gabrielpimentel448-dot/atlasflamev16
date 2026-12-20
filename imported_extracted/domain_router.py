"""
AtlasFlame Domain Auto-Classifier & Token-Bucket Rate Limiter:
- Classifica automaticamente o domínio do texto (xianxia_cultivation, tech_code, dialogue_tv, academic, literary_general)
- Permite ajustar dinamicamente a ordem de prioridade dos motores e o estilo de tradução por domínio
- Fornece RateLimiter thread-safe para proteger APIs externas contra erro 429
"""

from __future__ import annotations

import re
import threading
import time
from dataclasses import dataclass

DOMAIN_PATTERNS: dict[str, list[str]] = {
    "xianxia_cultivation": [
        r"剑修|元婴|金丹|筑基|宗门|灵气|天道|修士|炼丹|法宝|渡劫|仙帝|魔尊",
        r"\b(cultivat(?:or|ion)|sect|spirit(?:ual)?\s+qi|nascent\s+soul|martial\s+realm|immortal\s+emperor)\b",
    ],
    "tech_code": [
        r"人工智能|神经网络|大语言模型|开源|代码|算法|数据库|编译器|接口",
        r"\b(api|python|javascript|neural\s+network|machine\s+learning|open\s+source|docker|ffmpeg|cuda|pytorch|algorithm|compiler|json|sqlite|circuit\s+breaker)\b",
        r"(def\s+\w+\(|class\s+\w+|import\s+\w+|```|https?://)",
    ],
    "dialogue_tv": [
        r"\b(k-1\s+visa|fianc[eé]e?|tell\s+all|episode|welcome\s+back\s+to\s+the\s+show|thank\s+you\s+for\s+watching)\b",
        r"(!|\?)\s*$",
    ],
    "academic": [
        r"\b(theorem|hypothesis|methodology|empirical|et\s+al\.|abstract|conclusion|correlation|dataset|benchmark)\b",
        r"实验结果|研究表明|数据集|基准测试|论文",
    ],
}

DOMAIN_ENGINE_HINTS: dict[str, list[str]] = {
    "xianxia_cultivation": ["sakura", "hunyuan", "llm", "atlasflame_neural"],
    "tech_code": ["llm", "nllb", "cloud_api", "atlasflame_neural"],
    "dialogue_tv": ["nllb", "llm", "libretranslate", "atlasflame_neural"],
    "academic": ["marian", "nllb", "llm", "atlasflame_neural"],
    "literary_general": ["hunyuan", "llm", "nllb", "atlasflame_neural"],
}


@dataclass(frozen=True)
class DomainClassification:
    domain: str
    confidence: float
    recommended_engines: list[str]


def classify_domain(text: str) -> DomainClassification:
    if not text or not text.strip():
        return DomainClassification("literary_general", 0.5, DOMAIN_ENGINE_HINTS["literary_general"])

    scores: dict[str, int] = {}
    for dom, patterns in DOMAIN_PATTERNS.items():
        hits = 0
        for pat in patterns:
            if re.search(pat, text, flags=re.IGNORECASE):
                hits += 1
        if hits > 0:
            scores[dom] = hits

    if not scores:
        return DomainClassification("literary_general", 0.6, DOMAIN_ENGINE_HINTS["literary_general"])

    best_dom = max(scores, key=lambda k: scores[k])
    conf = min(0.99, round(0.65 + 0.15 * scores[best_dom], 2))
    return DomainClassification(best_dom, conf, DOMAIN_ENGINE_HINTS[best_dom])


class TokenBucketRateLimiter:
    """Rate limiter thread-safe (tokens por segundo) para chamadas a APIs REST."""

    def __init__(self, rate_per_sec: float = 10.0, capacity: float = 20.0) -> None:
        self.rate = max(0.1, float(rate_per_sec))
        self.capacity = max(1.0, float(capacity))
        self._tokens = self.capacity
        self._last_refill = time.monotonic()
        self._lock = threading.Lock()

    def acquire(self, tokens: float = 1.0, block: bool = True) -> bool:
        while True:
            with self._lock:
                now = time.monotonic()
                elapsed = now - self._last_refill
                self._tokens = min(self.capacity, self._tokens + elapsed * self.rate)
                self._last_refill = now
                if self._tokens >= tokens:
                    self._tokens -= tokens
                    return True
                wait_sec = (tokens - self._tokens) / self.rate
            if not block:
                return False
            time.sleep(min(wait_sec, 0.25))
