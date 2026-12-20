from atlasflame_bridge import get_atlasflame_bridge
"""
AI Router v8.0 — Roteador Universal de Inteligencia Artificial para Legendas em Tempo Real
Compativel com:
  1. Google Gemini 2.5 Flash / 2.0 Flash (audio direto -> traducao direta)
  2. Groq (Whisper Large v3 Turbo + Llama 3.3 70B)
  3. OpenAI / DeepSeek / OpenRouter (Chat + Whisper)
  4. Ollama Local (Qwen2.5 / Llama3 no PC sem internet)
  5. Faster-Whisper Offline (100% local e gratuito)
  6. Fallback SQLite Polyglot (15.000+ registros em PT/EN/ZH/JA/KO)
"""

import asyncio
import io
import json
import time
import urllib.request
import uuid
import wave

try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None
    types = None

LANG_NAMES = {
    "pt-BR": "portugues do Brasil",
    "en": "ingles",
    "en-US": "ingles",
    "zh": "chines mandarim simplificado",
    "ja": "japones",
    "ko": "coreano",
}


def pcm_to_wav(pcm_bytes: bytes, sample_rate: int = 16000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_bytes)
    return buf.getvalue()


def _whisper_multipart(url: str, key: str, model: str, wav_bytes: bytes, source_lang: str) -> str:
    boundary = f"----TVPolyglotV8{uuid.uuid4().hex}"
    crlf = "\r\n"
    parts = [
        f'--{boundary}{crlf}Content-Disposition: form-data; name="model"{crlf}{crlf}{model}{crlf}'.encode(),
        f'--{boundary}{crlf}Content-Disposition: form-data; name="response_format"{crlf}{crlf}json{crlf}'.encode(),
    ]
    if source_lang != "auto":
        parts.append(
            f'--{boundary}{crlf}Content-Disposition: form-data; name="language"{crlf}{crlf}{source_lang}{crlf}'.encode()
        )
    parts.append(
        f'--{boundary}{crlf}Content-Disposition: form-data; name="file"; filename="audio.wav"{crlf}Content-Type: audio/wav{crlf}{crlf}'.encode()
        + wav_bytes
        + f'{crlf}--{boundary}--{crlf}'.encode()
    )
    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(url, data=b"".join(parts), headers=headers)
    with urllib.request.urlopen(req, timeout=18) as resp:
        return json.loads(resp.read().decode("utf-8")).get("text", "").strip()


def _chat_translate(url: str, key: str, model: str, transcript: str, lang_label: str, glossary: str, db_hints: str, recent_ctx: list[str]) -> str:
    gloss = f" Termos fixos: {glossary}." if glossary else ""
    hints = f" Referencias do banco de idiomas: {db_hints}." if db_hints else ""
    ctx = f" Contexto anterior (nao repita): {' | '.join(recent_ctx)}." if recent_ctx else ""
    payload = json.dumps({
        "model": model,
        "temperature": 0.15,
        "messages": [
            {
                "role": "system",
                "content": f"Legendador profissional de TV em tempo real. Traduza para {lang_label} (maximo 2 linhas curtas e naturais). Retorne APENAS a traducao.{ctx}{gloss}{hints}",
            },
            {"role": "user", "content": transcript},
        ],
    }).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(url, data=payload, headers=headers)
    with urllib.request.urlopen(req, timeout=18) as resp:
        return json.loads(resp.read().decode("utf-8"))["choices"][0]["message"]["content"].strip()


class AIRouter:
    def __init__(self, lang_db):
        self.lang_db = lang_db
        self.gemini_client = None
        self.offline_whisper = None

    def configure_gemini(self, api_key: str):
        key = (api_key or "").strip()
        self.gemini_client = genai.Client(api_key=key) if (genai and key) else None

    def _run_offline_whisper(self, wav_bytes: bytes, task: str = "translate") -> tuple[str, str]:
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            return "", ""
        if self.offline_whisper is None:
            self.offline_whisper = WhisperModel("base", device="cpu", compute_type="int8")
        segments, _ = self.offline_whisper.transcribe(io.BytesIO(wav_bytes), beam_size=1, vad_filter=True, task=task)
        text = " ".join(s.text.strip() for s in segments).strip()
        return ("", text) if task == "translate" else (text, text)

    async def translate_text_diagnostic(self, text: str, state: dict, secrets: dict) -> tuple[str, str, int]:
        """Valida a configuracao de IA com 1 clique e devolve traducao real."""
        t0 = time.perf_counter()
        tgt = state["target_lang"]
        lang_label = LANG_NAMES.get(tgt, tgt)
        engine = state["engine"]
        used = engine
        translated = ""

        # 1. Tenta cache/dicionario se engine == demo
        if engine == "gemini" and self.gemini_client is not None:
            resp = await asyncio.to_thread(
                self.gemini_client.models.generate_content,
                model=state.get("gemini_model", "gemini-2.5-flash"),
                contents=f"Traduza para {lang_label} como legenda curta de TV (apenas a traducao): {text}",
            )
            translated = (resp.text or "").strip()
        elif engine == "groq" and secrets.get("groq_api_key"):
            translated = await asyncio.to_thread(
                _chat_translate,
                "https://api.groq.com/openai/v1/chat/completions",
                secrets["groq_api_key"],
                "llama-3.3-70b-versatile",
                text,
                lang_label,
                state.get("glossary", ""),
                "",
                [],
            )
        elif engine in ("openai_compat", "deepseek_openai", "ollama_local"):
            base = state.get("openai_base_url", "https://api.openai.com/v1").rstrip("/")
            key = secrets.get("openai_api_key", "")
            translated = await asyncio.to_thread(
                _chat_translate,
                f"{base}/chat/completions",
                key,
                state.get("openai_model", "gpt-4o-mini"),
                text,
                lang_label,
                state.get("glossary", ""),
                "",
                [],
            )
        else:
            translated = self.lang_db.offline_dictionary_fallback(text, tgt) or "Olá pessoal! Legendas IA v8.0 ativadas na Philco 40!"
            used = "sqlite_polyglot_db"

        lat = int((time.perf_counter() - t0) * 1000)
        return translated, used, lat

    async def translate_audio(self, pcm_bytes: bytes, state: dict, secrets: dict, recent_ctx: list[str]) -> tuple[str, str, int, str]:
        t0 = time.perf_counter()
        primary = state["engine"]
        src_lang = state["source_lang"]
        tgt_lang = state["target_lang"]
        lang_label = LANG_NAMES.get(tgt_lang, tgt_lang)
        wav_data = pcm_to_wav(pcm_bytes)
        db_hints = self.lang_db.get_ai_glossary_hints(state.get("ai_domain", "anime"), src_lang, tgt_lang, limit=12)

        chain = [primary]
        if state.get("auto_fallback", True) and primary != "demo":
            for fb in ("gemini", "groq", "openai_compat", "offline"):
                if fb not in chain:
                    chain.append(fb)

        original, translated, used_engine = "", "", primary

        for eng in chain:
            try:
                if eng == "gemini" and self.gemini_client is not None:
                    ctx_txt = " | ".join(recent_ctx) if recent_ctx else "(inicio)"
                    gloss_hint = f" Termos fixos: {state.get('glossary', '')}." if state.get("glossary") else ""
                    src_hint = f" Idioma provavel do audio: {src_lang}." if src_lang != "auto" else ""
                    db_ctx = f" Vocabulario de referencia ({state.get('ai_domain', 'anime')}): {db_hints}." if db_hints else ""
                    if state.get("bilingual"):
                        prompt = (
                            f"Legendador de TV em tempo real.{src_hint}{gloss_hint}{db_ctx} "
                            f"Contexto anterior (NAO repita): {ctx_txt}. "
                            f"Retorne JSON valido com chaves 'original' e 'translated' em {lang_label} (max 2 linhas). Se silencio/musica, retorne vazio."
                        )
                    else:
                        prompt = (
                            f"Legendador de TV em tempo real.{src_hint}{gloss_hint}{db_ctx} "
                            f"Contexto anterior (NAO repita): {ctx_txt}. "
                            f"Retorne APENAS a traducao natural em {lang_label} (max 2 linhas curtas). Se silencio/musica, retorne vazio."
                        )
                    resp = await asyncio.to_thread(
                        self.gemini_client.models.generate_content,
                        model=state.get("gemini_model", "gemini-2.5-flash"),
                        contents=[prompt, types.Part.from_bytes(data=wav_data, mime_type="audio/wav")],
                    )
                    raw = (resp.text or "").strip()
                    if state.get("bilingual") and raw:
                        try:
                            clean = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                            parsed = json.loads(clean)
                            original = parsed.get("original", "").strip()
                            translated = parsed.get("translated", "").strip()
                        except Exception:
                            translated = raw
                    else:
                        translated = raw
                    if translated:
                        used_engine = "gemini"
                        break

                elif eng == "groq" and secrets.get("groq_api_key"):
                    key = secrets["groq_api_key"]
                    original = await asyncio.to_thread(_whisper_multipart, "https://api.groq.com/openai/v1/audio/transcriptions", key, "whisper-large-v3-turbo", wav_data, src_lang)
                    if original:
                        if state.get("use_db_cache", True):
                            cached = self.lang_db.lookup_tm(original, tgt_lang)
                            if cached:
                                translated, used_engine = cached, "tm-cache"
                                break
                        translated = await asyncio.to_thread(_chat_translate, "https://api.groq.com/openai/v1/chat/completions", key, "llama-3.3-70b-versatile", original, lang_label, state.get("glossary", ""), db_hints, recent_ctx)
                        if translated:
                            used_engine = "groq"
                            break

                elif eng in ("openai_compat", "deepseek_openai", "ollama_local"):
                    key = secrets.get("openai_api_key", "")
                    base = state.get("openai_base_url", "https://api.openai.com/v1").rstrip("/")
                    if not key and "127.0.0.1" not in base and "localhost" not in base:
                        continue
                    try:
                        original = await asyncio.to_thread(_whisper_multipart, f"{base}/audio/transcriptions", key, "whisper-1", wav_data, src_lang)
                    except Exception:
                        _, original = await asyncio.to_thread(self._run_offline_whisper, wav_data, "transcribe")
                    if original:
                        if state.get("use_db_cache", True):
                            cached = self.lang_db.lookup_tm(original, tgt_lang)
                            if cached:
                                translated, used_engine = cached, "tm-cache"
                                break
                        translated = await asyncio.to_thread(_chat_translate, f"{base}/chat/completions", key, state.get("openai_model", "gpt-4o-mini"), original, lang_label, state.get("glossary", ""), db_hints, recent_ctx)
                        if translated:
                            used_engine = eng
                            break

                elif eng == "offline":
                    original, translated = await asyncio.to_thread(self._run_offline_whisper, wav_data, "translate")
                    if translated:
                        used_engine = "offline-whisper"
                        break

                elif eng == "demo":
                    await asyncio.sleep(0.15)
                    sample = self.lang_db.search_dictionary("", limit=1)
                    if sample:
                        original, translated, used_engine = sample[0]["en"], sample[0]["pt_br"], "sqlite-demo"
                        break
            except Exception:
                continue

        if not translated and original:
            fb_db = self.lang_db.offline_dictionary_fallback(original, tgt_lang)
            if fb_db:
                translated, used_engine = fb_db, "sqlite-polyglot"

        latency_ms = int((time.perf_counter() - t0) * 1000)
        if translated and original and state.get("use_db_cache", True) and not translated.startswith("["):
            self.lang_db.save_tm(original, translated, src_lang, tgt_lang, used_engine)
        return original, translated, latency_ms, used_engine
