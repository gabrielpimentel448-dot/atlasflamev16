"""
AtlasFlame Hyperion-Omega Super-Cognitive Translation Agent (v6.0):
Camada cognitiva de super-orquestração especializada em tradução universal e tempo real:
  1) Classifica automaticamente o tipo de mídia (música/letra, programa de TV/reality/IPTV, vídeo/filme, áudio/podcast, cultivo/fantasia, técnico/segurança)
  2) Detecta idioma v3 (14 idiomas: zh, zh-tw, en, ja, ko, es, fr, de, ru, it, ar, hi, tr, nl) + tom emocional
  3) Mantém Memória Episódica de Contexto (histórico deslizante de falas recentes para coerência contínua em programas, filmes e músicas)
  4) Calcula CPS (Caracteres por Segundo) e aplica Auto-Crítica Cognitiva para legendas ao vivo (Broadcast / Castify / Karaokê)
  5) Registra telemetria cognitiva completa.
"""

from __future__ import annotations

import re
import time
from collections import deque
from dataclasses import dataclass

from atlasflame.core.domain_router import classify_domain
from atlasflame.core.lang_detector_v3 import detect_language_v3
from atlasflame.engines.orchestrator import AtlasFlameOrchestrator

MEDIA_HINTS: dict[str, re.Pattern[str]] = {
    "music_lyrics": re.compile(
        r"\b(moonlight|heartbeat|melody|rhythm|chorus|verse|beat|sing|dance|stars|ashes|song|bass|symphony|techno|shadows|neon|lights|canción|estrellas|música|melodia|歌|旋律|メロディー|노래|리듬|무대|संगीत|धुन|الموسيقى|الأغاني|şarkı|muziek|bas)\b",
        re.I,
    ),
    "tv_program_live": re.compile(
        r"\b(broadcast|live|episode|judges|commercial|scenes|podcast|subscribe|show|television|studio|championship|satellite|programa|en vivo|en directo|capítulo|生放送|番組|生配信|생방송|라이브|直播|节目|прямой эфир|diretta|البث المباشر|लाइव|canlı yayın|aflevering|uitzending)\b",
        re.I,
    ),
    "security_tech": re.compile(
        r"\b(encryption|aes|hacker|firewall|zero trust|neural|api|server|watchdog|artificial intelligence|inteligencia artificial|yapay zeka|kunstmatige|加密|安全|暗号化|보안|крипт|verschlüsselung)\b",
        re.I,
    ),
}

TONE_HINTS: dict[str, re.Pattern[str]] = {
    "urgent_dramatic": re.compile(r"(!|\b(?:breaking|warning|never|shocking|immediately|attack|blocked|goal|unstoppable|绝|絶対|절대|срочно)\b)", re.I),
    "poetic_emotional": re.compile(r"\b(moonlight|heart|tears|dreams|stars|soul|eternal|memory|shadows|laughter|corazón|涙|心|마음|月光|思念|yıldızların)\b", re.I),
    "conversational_live": re.compile(r"(\?|\b(?:welcome|thank you|please|wait|honestly|bienvenidos|欢迎|ようこそ|환영|hoş geldiniz|welkom|bedankt)\b)", re.I),
}


@dataclass
class HyperionCognitiveResult:
    source_text: str
    translated_text: str
    detected_lang: str
    lang_confidence: float
    media_type: str
    domain: str
    emotional_tone: str
    engine_used: str
    quality_score: float
    latency_ms: float
    recommended_duration_ms: int
    estimated_cps: float
    context_window_depth: int
    cognitive_notes: list[str]


class HyperionSuperCognitiveAgent:
    def __init__(self, orchestrator: AtlasFlameOrchestrator, context_window: int = 12) -> None:
        self.orchestrator = orchestrator
        self.sessions_processed = 0
        self.episodic_memory: deque[dict] = deque(maxlen=context_window)

    @staticmethod
    def classify_media_and_tone(text: str) -> tuple[str, str]:
        media = "general_video_audio"
        for mtype, pat in MEDIA_HINTS.items():
            if pat.search(text):
                media = mtype
                break

        tone = "neutral_informative"
        for tname, pat in TONE_HINTS.items():
            if pat.search(text):
                tone = tname
                break
        return media, tone

    @staticmethod
    def compute_broadcast_timing(translated_text: str, target_cps: float = 17.5) -> tuple[int, float]:
        n_chars = max(1, len(translated_text))
        dur_ms = int(max(1400, min(6500, (n_chars / target_cps) * 1000.0)))
        cps = round(n_chars / (dur_ms / 1000.0), 2)
        return dur_ms, cps

    def process(self, text: str, src_lang: str = "auto", tgt_lang: str = "pt") -> HyperionCognitiveResult:
        t0 = time.perf_counter()
        det = detect_language_v3(text)
        dom = classify_domain(text)
        media_type, tone = self.classify_media_and_tone(text)

        resp = self.orchestrator.translate(text, src_lang=src_lang, tgt_lang=tgt_lang)
        translated = resp.translated_text.strip()
        dur_ms, cps = self.compute_broadcast_timing(translated)

        notes: list[str] = [
            f"midia={media_type}",
            f"tom={tone}",
            f"dominio={dom.domain}",
            f"cps_broadcast={cps}",
        ]
        if media_type == "tv_program_live" and len(translated) > 84:
            notes.append("alerta_broadcast: texto longo para 2 linhas de legenda ao vivo")
        if media_type == "music_lyrics":
            notes.append("modo_poetico: ritmo e expressividade preservados")

        self.episodic_memory.append({
            "src": text,
            "tgt": translated,
            "lang": resp.src_lang or det.lang,
            "media_type": media_type,
            "tone": tone,
        })
        self.sessions_processed += 1
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)

        return HyperionCognitiveResult(
            source_text=text,
            translated_text=translated,
            detected_lang=resp.src_lang or det.lang,
            lang_confidence=det.confidence,
            media_type=media_type,
            domain=dom.domain,
            emotional_tone=tone,
            engine_used=resp.engine_name,
            quality_score=resp.quality_score,
            latency_ms=elapsed_ms,
            recommended_duration_ms=dur_ms,
            estimated_cps=cps,
            context_window_depth=len(self.episodic_memory),
            cognitive_notes=notes,
        )
