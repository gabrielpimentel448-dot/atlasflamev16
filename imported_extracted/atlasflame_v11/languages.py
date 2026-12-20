"""
Mapeamento unificado de idiomas para Whisper (ISO-639-1), Meta NLLB-200 (FLORES-200),
Tencent HY-MT e LLMs, além de detecção rápida de script para roteamento.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LanguageSpec:
    iso: str          # Código Whisper / padrão curto (ex.: "en", "zh", "pt")
    flores: str       # Código FLORES-200 para NLLB-200 (ex.: "eng_Latn", "zho_Hans")
    name_pt: str      # Nome legível em português
    name_en: str      # Nome em inglês para prompts de LLM / Hunyuan


SUPPORTED_LANGUAGES: dict[str, LanguageSpec] = {
    "pt": LanguageSpec("pt", "por_Latn", "Português (Brasil)", "Brazilian Portuguese"),
    "pt-br": LanguageSpec("pt", "por_Latn", "Português (Brasil)", "Brazilian Portuguese"),
    "en": LanguageSpec("en", "eng_Latn", "Inglês", "English"),
    "zh": LanguageSpec("zh", "zho_Hans", "Chinês (Simplificado)", "Simplified Chinese"),
    "zh-cn": LanguageSpec("zh", "zho_Hans", "Chinês (Simplificado)", "Simplified Chinese"),
    "zh-hans": LanguageSpec("zh", "zho_Hans", "Chinês (Simplificado)", "Simplified Chinese"),
    "zh-tw": LanguageSpec("zh-tw", "zho_Hant", "Chinês (Tradicional)", "Traditional Chinese"),
    "zh-hant": LanguageSpec("zh-tw", "zho_Hant", "Chinês (Tradicional)", "Traditional Chinese"),
    "yue": LanguageSpec("yue", "yue_Hant", "Cantonês", "Cantonese"),
    "ja": LanguageSpec("ja", "jpn_Jpan", "Japonês", "Japanese"),
    "ko": LanguageSpec("ko", "kor_Hang", "Coreano", "Korean"),
    "es": LanguageSpec("es", "spa_Latn", "Espanhol", "Spanish"),
    "fr": LanguageSpec("fr", "fra_Latn", "Francês", "French"),
    "de": LanguageSpec("de", "deu_Latn", "Alemão", "German"),
    "it": LanguageSpec("it", "ita_Latn", "Italiano", "Italian"),
    "ru": LanguageSpec("ru", "rus_Cyrl", "Russo", "Russian"),
    "ar": LanguageSpec("ar", "arb_Arab", "Árabe", "Arabic"),
    "hi": LanguageSpec("hi", "hin_Deva", "Hindi", "Hindi"),
    "th": LanguageSpec("th", "tha_Thai", "Tailandês", "Thai"),
    "vi": LanguageSpec("vi", "vie_Latn", "Vietnamita", "Vietnamese"),
    "tr": LanguageSpec("tr", "tur_Latn", "Turco", "Turkish"),
    "nl": LanguageSpec("nl", "nld_Latn", "Holandês", "Dutch"),
    "pl": LanguageSpec("pl", "pol_Latn", "Polonês", "Polish"),
    "uk": LanguageSpec("uk", "ukr_Cyrl", "Ucraniano", "Ukrainian"),
    "id": LanguageSpec("id", "ind_Latn", "Indonésio", "Indonesian"),
    "sv": LanguageSpec("sv", "swe_Latn", "Sueco", "Swedish"),
    "el": LanguageSpec("el", "ell_Grek", "Grego", "Greek"),
    "he": LanguageSpec("he", "heb_Hebr", "Hebraico", "Hebrew"),
}

ALIASES: dict[str, str] = {
    "english": "en",
    "ingles": "en",
    "inglês": "en",
    "chinese": "zh",
    "chines": "zh",
    "chinês": "zh",
    "mandarin": "zh",
    "mandarim": "zh",
    "japanese": "ja",
    "japones": "ja",
    "japonês": "ja",
    "korean": "ko",
    "coreano": "ko",
    "spanish": "es",
    "espanhol": "es",
    "french": "fr",
    "frances": "fr",
    "francês": "fr",
    "german": "de",
    "alemao": "de",
    "alemão": "de",
    "italian": "it",
    "italiano": "it",
    "russian": "ru",
    "russo": "ru",
    "arabic": "ar",
    "arabe": "ar",
    "árabe": "ar",
    "portuguese": "pt",
    "portugues": "pt",
    "português": "pt",
}


def normalize_lang_code(code: str | None) -> str:
    if not code:
        return "auto"
    cleaned = code.strip().lower().replace("_", "-")
    if cleaned == "auto":
        return "auto"
    if cleaned in ALIASES:
        return ALIASES[cleaned]
    if cleaned in SUPPORTED_LANGUAGES:
        return SUPPORTED_LANGUAGES[cleaned].iso
    for spec in SUPPORTED_LANGUAGES.values():
        if spec.flores.lower() == code.strip().lower():
            return spec.iso
    return cleaned


def get_language_spec(code: str) -> LanguageSpec:
    norm = normalize_lang_code(code)
    if norm in SUPPORTED_LANGUAGES:
        return SUPPORTED_LANGUAGES[norm]
    return LanguageSpec(norm, "eng_Latn", norm.upper(), norm)


def is_chinese(code: str) -> bool:
    norm = normalize_lang_code(code)
    return norm in {"zh", "zh-cn", "zh-hans", "zh-tw", "zh-hant", "yue"}


def detect_script_hint(text: str) -> str:
    from atlasflame.core.lang_detector_v3 import detect_language_v3
    return detect_language_v3(text).lang

def _legacy_detect_script_hint(text: str) -> str:
    """
    Heurística ultrarrápida (sem dependências) para identificar o idioma provável
    quando o texto chega sem metadado de idioma (ex.: tradução de arquivos .SRT).
    """
    if not text:
        return "en"

    counts = {
        "cjk": 0,
        "hiragana_katakana": 0,
        "hangul": 0,
        "cyrillic": 0,
        "arabic": 0,
        "thai": 0,
        "latin": 0,
    }
    for ch in text:
        cp = ord(ch)
        if 0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF:
            counts["cjk"] += 1
        elif 0x3040 <= cp <= 0x30FF:
            counts["hiragana_katakana"] += 1
        elif 0xAC00 <= cp <= 0xD7AF:
            counts["hangul"] += 1
        elif 0x0400 <= cp <= 0x04FF:
            counts["cyrillic"] += 1
        elif 0x0600 <= cp <= 0x06FF:
            counts["arabic"] += 1
        elif 0x0E00 <= cp <= 0x0E7F:
            counts["thai"] += 1
        elif ("a" <= ch.lower() <= "z") or ch in "áàâãéêíóôõúçñü":
            counts["latin"] += 1

    if counts["hiragana_katakana"] > 0:
        return "ja"
    if counts["hangul"] > 2:
        return "ko"
    if counts["cjk"] >= 2 and counts["cjk"] >= counts["latin"] * 0.25:
        return "zh"
    if counts["cyrillic"] > counts["latin"]:
        return "ru"
    if counts["arabic"] > counts["latin"]:
        return "ar"
    if counts["thai"] > counts["latin"]:
        return "th"

    lower = f" {text.lower()} "
    if any(tok in lower for tok in ("¿", "¡", " pero ", " nosotros ", " quiero ", " hola ", " amigos ")):
        return "es"
    if any(tok in lower for tok in (" não ", " você ", " também ", " então ", "ção ")):
        return "pt"
    return "en"
