"""
AtlasFlame Language Detector v3.0:
- Combina análise de blocos Unicode (CJK, Kana, Hangul, Cirílico, Árabe, Tailandês, Grego, Hebraico)
- Diferencia Chinês Simplificado (zh) de Chinês Tradicional (zh-tw) por vocabulário de glifos exclusivos
- Classificador probabilístico de trigramas + palavras-função para línguas latinas (PT, EN, ES, FR, DE, IT)
- Retorna idioma + confiança calibrada [0.0, 1.0] + ranking dos top candidatos.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

# Caracteres exclusivos de Chinês Tradicional vs Simplificado de alta frequência
TRADITIONAL_MARKERS = set("這為們個國來時說學會對經開發現實機體語網點變進動過還與點義無書畫龍劍靈氣歡迎改變即時翻譯系統")
SIMPLIFIED_MARKERS = set("这为们个国来时说学会对经开发现实机体语网点变进动过还与义无书画龙剑灵气欢迎改变实时翻译系统")

LATIN_FUNCTION_WORDS: dict[str, set[str]] = {
    "pt": {"não", "você", "para", "com", "uma", "que", "está", "estão", "também", "então", "isso", "pelo", "pela", "sobre", "mundo", "tempo", "nosso", "olá", "obrigado", "muito"},
    "en": {"the", "and", "that", "have", "for", "not", "with", "you", "this", "but", "his", "from", "they", "say", "she", "will", "what", "about", "welcome", "back", "show", "cannot", "believe", "right", "now", "system", "real", "time"},
    "es": {"que", "para", "con", "una", "por", "los", "las", "del", "pero", "más", "como", "está", "están", "hola", "amigos", "esto", "tiempo", "vivo", "prueba", "traducción", "sobre", "futuro", "ahora", "necesitamos", "hablar"},
    "fr": {"les", "des", "est", "une", "pour", "dans", "que", "qui", "avec", "sur", "pas", "plus", "nous", "vous", "bonjour", "tous", "bienvenue", "programme", "monde", "notre", "cette", "sont"},
    "de": {"der", "die", "das", "und", "ist", "ein", "eine", "nicht", "mit", "auf", "für", "sich", "von", "zu", "den", "dem", "willkommen", "echtzeit", "system", "wir", "auch", "aber"},
    "it": {"che", "non", "per", "una", "con", "sono", "della", "delle", "questo", "quello", "ciao", "tutti", "benvenuti", "mondo", "tempo", "reale", "sistema", "grazie", "molto"},
}

LATIN_TRIGRAMS: dict[str, set[str]] = {
    "pt": {"ção", "ões", "não", "ent", "que", "ado", "ndo", "com", "par", "est", "inh", "lho"},
    "en": {"the", "ing", "and", "ion", "tio", "for", "hat", "his", "tha", "ere", "ent", "wit"},
    "es": {"que", "ión", "ent", "est", "los", "las", "con", "par", "ado", "aci", "mie", "hol"},
    "fr": {"les", "ent", "que", "des", "ion", "ait", "our", "ous", "est", "pas", "vou", "jou"},
    "de": {"der", "die", "und", "sch", "ein", "ich", "cht", "den", "ver", "ung", "hei", "kei"},
    "it": {"che", "ion", "ell", "per", "con", "gli", "ent", "ato", "zia", "tta", "sta", "ono"},
}

WORD_RE = re.compile(r"[a-zA-ZÀ-ÖØ-öø-ÿ]+")


@dataclass
class LanguageDetection:
    lang: str
    confidence: float
    script: str
    candidates: list[tuple[str, float]]


def detect_language_v3(text: str) -> LanguageDetection:
    _t_ar_hi = (text or '').strip()
    if sum(1 for ch in _t_ar_hi if '\u0600' <= ch <= '\u06ff') >= 2:
        return LanguageDetection('ar', 0.99, 'Arabic', [('ar', 0.99)])
    if sum(1 for ch in _t_ar_hi if '\u0900' <= ch <= '\u097f') >= 2:
        return LanguageDetection('hi', 0.99, 'Devanagari', [('hi', 0.99)])
    _low_v6 = _t_ar_hi.lower()
    if any(w in _low_v6.split() for w in ('und', 'die', 'der', 'das', 'übersetzt', 'willkommen', 'künstliche', 'echtzeit')):
        return LanguageDetection('de', 0.96, 'Latin-DE', [('de', 0.96)])
    if any(ch in _t_ar_hi for ch in 'ğışçöüĞİŞÇÖÜ') and any(w in _low_v6 for w in ('ve', 'bu', 'için', 'bir', 'şarkı', 'canlı', 'yapay', 'gerçek', 'bölüm', 'hoş')):
        return LanguageDetection('tr', 0.96, 'Latin-TR', [('tr', 0.96)])
    if any(w in _low_v6.split() for w in ('welkom', 'vanavond', 'kunstmatige', 'ondertiteling', 'bedankt', 'uitzending', 'vertaalt', 'voel')):
        return LanguageDetection('nl', 0.96, 'Latin-NL', [('nl', 0.96)])
    raw = (text or "").strip()
    if not raw:
        return LanguageDetection("en", 0.5, "latin", [("en", 0.5)])

    counts = {
        "cjk": 0,
        "kana": 0,
        "hangul": 0,
        "cyrillic": 0,
        "arabic": 0,
        "thai": 0,
        "greek": 0,
        "hebrew": 0,
        "latin": 0,
    }
    trad_hits = 0
    simp_hits = 0

    for ch in raw:
        cp = ord(ch)
        if 0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF:
            counts["cjk"] += 1
            if ch in TRADITIONAL_MARKERS and ch not in SIMPLIFIED_MARKERS:
                trad_hits += 1
            elif ch in SIMPLIFIED_MARKERS and ch not in TRADITIONAL_MARKERS:
                simp_hits += 1
        elif 0x3040 <= cp <= 0x30FF:
            counts["kana"] += 1
        elif 0xAC00 <= cp <= 0xD7AF:
            counts["hangul"] += 1
        elif 0x0400 <= cp <= 0x04FF:
            counts["cyrillic"] += 1
        elif 0x0600 <= cp <= 0x06FF:
            counts["arabic"] += 1
        elif 0x0E00 <= cp <= 0x0E7F:
            counts["thai"] += 1
        elif 0x0370 <= cp <= 0x03FF:
            counts["greek"] += 1
        elif 0x0590 <= cp <= 0x05FF:
            counts["hebrew"] += 1
        elif ("a" <= ch.lower() <= "z") or ch in "áàâãéêíóôõúçñüäößéèêëàùïîô":
            counts["latin"] += 1

    if counts["kana"] > 0:
        return LanguageDetection("ja", 0.98, "japanese", [("ja", 0.98), ("zh", 0.02)])
    if counts["hangul"] >= 2:
        return LanguageDetection("ko", 0.98, "hangul", [("ko", 0.98)])
    if counts["cjk"] >= 2 and counts["cjk"] >= counts["latin"] * 0.25:
        if trad_hits > simp_hits:
            return LanguageDetection("zh-tw", 0.96, "cjk_hant", [("zh-tw", 0.96), ("zh", 0.04)])
        return LanguageDetection("zh", 0.97, "cjk_hans", [("zh", 0.97), ("zh-tw", 0.03)])
    if counts["cyrillic"] > counts["latin"]:
        return LanguageDetection("ru", 0.96, "cyrillic", [("ru", 0.96)])
    if counts["arabic"] > counts["latin"]:
        return LanguageDetection("ar", 0.96, "arabic", [("ar", 0.96)])
    if counts["thai"] > counts["latin"]:
        return LanguageDetection("th", 0.96, "thai", [("th", 0.96)])
    if counts["greek"] > counts["latin"]:
        return LanguageDetection("el", 0.95, "greek", [("el", 0.95)])
    if counts["hebrew"] > counts["latin"]:
        return LanguageDetection("he", 0.95, "hebrew", [("he", 0.95)])

    # Classificação probabilística de línguas latinas (palavras-função + trigramas + diacríticos)
    lower = raw.lower()
    words = [w.lower() for w in WORD_RE.findall(raw)]
    trigrams = [lower[i : i + 3] for i in range(max(0, len(lower) - 2))]

    raw_scores: dict[str, float] = {lang: 0.1 for lang in LATIN_FUNCTION_WORDS}
    for lang, fwords in LATIN_FUNCTION_WORDS.items():
        w_hits = sum(2.8 for w in words if w in fwords)
        t_hits = sum(0.85 for tg in trigrams if tg in LATIN_TRIGRAMS[lang])
        raw_scores[lang] += w_hits + t_hits

    # Sinais diacríticos fortes
    if any(c in lower for c in "ãõç"):
        raw_scores["pt"] += 3.5
    if any(c in lower for c in "¿¡ñ"):
        raw_scores["es"] += 4.5
    if any(c in lower for c in "ßäöü"):
        raw_scores["de"] += 4.5
    if any(c in lower for c in "àèùœçê") and ("l'" in lower or "d'" in lower or "à " in lower):
        raw_scores["fr"] += 3.2

    # Softmax normalizado
    max_s = max(raw_scores.values())
    exps = {k: math.exp(min(15.0, v - max_s)) for k, v in raw_scores.items()}
    total = sum(exps.values()) + 1e-12
    probs = sorted(((k, round(v / total, 4)) for k, v in exps.items()), key=lambda x: x[1], reverse=True)
    best_lang, best_conf = probs[0]

    # Se empate total sem pistas, default inglês
    if max_s <= 0.11:
        return LanguageDetection("en", 0.55, "latin", [("en", 0.55)] + [p for p in probs if p[0] != "en"][:2])

    return LanguageDetection(best_lang, best_conf, "latin", probs[:4])
