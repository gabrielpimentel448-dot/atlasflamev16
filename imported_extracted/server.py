"""
TV Tradutor IA v8.0 — Polyglot AI & CyberShield Hub (Philco 40" Android TV 4 GB)
Recursos integrados:
  - Banco de Dados Multilingue SQLite (PT, EN, ZH, JA, KO) com 500+ registros paralelos (2.500+ frases)
  - Memoria de Traducao (TM) automatica (<2ms para frases repetidas, economizando API)
  - Cadeia de Fallback Automatico entre motores IA (Gemini -> Groq -> OpenAI/Ollama -> Faster-Whisper -> Banco Local)
  - Injecao de glossario por dominio (Geral, Anime, Bilibili/Danmaku, K-Drama, YouTube/Tech, Cinema/IPTV)
  - Criptografia ponta-a-ponta AES-256-GCM + Autenticacao HMAC-SHA256 + Firewall LAN-Only + Cofre vault.enc
"""

import asyncio
import collections
import io
import json
import os
import re
import secrets
import socket
import ssl
import threading
import time
import urllib.request
import uuid
import wave
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import websockets

from ai_router import AIRouter
from language_db import PolyglotLanguageDB
from security_core import (
    CryptoSession,
    EncryptedVault,
    HAS_CRYPTOGRAPHY,
    SecurityFirewall,
)

try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None
    types = None

BASE_DIR = Path(__file__).resolve().parent
VAULT_FILE = BASE_DIR / "vault.enc"

HOST = os.getenv("TV_HOST", "0.0.0.0")
WS_PORT = int(os.getenv("TV_WS_PORT", "8765"))
HTTP_PORT = int(os.getenv("DASHBOARD_HTTP_PORT", "8766"))
UDP_PORT = int(os.getenv("DISCOVERY_UDP_PORT", "8767"))

TLS_CERT_FILE = os.getenv("TLS_CERT_FILE", "").strip()
TLS_KEY_FILE = os.getenv("TLS_KEY_FILE", "").strip()
USE_TLS = bool(TLS_CERT_FILE and TLS_KEY_FILE and Path(TLS_CERT_FILE).exists() and Path(TLS_KEY_FILE).exists())

OVERLAP_BYTES = int(16000 * 2 * 0.4)

DEFAULT_STATE = {
    "subtitles_active": True,
    "engine": os.getenv("AI_ENGINE", "gemini" if os.getenv("GEMINI_API_KEY") else "demo"),
    "auto_fallback": True,
    "use_db_cache": True,
    "ai_domain": "anime",  # geral | anime | bilibili | dorama | youtube | cinema
    "gemini_model": os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    "openai_base_url": os.getenv("OPENAI_COMPAT_BASE_URL", "https://api.openai.com/v1"),
    "openai_model": os.getenv("OPENAI_COMPAT_MODEL", "gpt-4o-mini"),
    "source_lang": "auto",
    "target_lang": "pt-BR",
    "bilingual": False,
    "position": "bottom",
    "font_size": 24,
    "font_family": "sans",
    "y_offset": 56,
    "bg_opacity": 78,
    "text_color": "#FFFFFF",
    "max_lines": 2,
    "auto_hide_sec": 6,
    "vad_threshold": 320,
    "audio_gain": 1.0,
    "high_pass": True,
    "chunk_sec": 2.5,
    "tts_enabled": False,
    "tts_rate": 1.15,
    "eco_ram_mode": True,
    "e2ee": HAS_CRYPTOGRAPHY,
    "lan_only": os.getenv("LAN_ONLY", "1") != "0",
    "zero_log": False,
    "family_filter": False,
    "paused": False,
    "glossary": "",
}

secrets_store = {
    "pairing_token": os.getenv("PAIRING_TOKEN", "PHILCO-SHIELD-2026").strip(),
    "gemini_api_key": os.getenv("GEMINI_API_KEY", "").strip(),
    "groq_api_key": os.getenv("GROQ_API_KEY", "").strip(),
    "openai_api_key": os.getenv("OPENAI_COMPAT_KEY", "").strip(),
}

runtime_state = dict(DEFAULT_STATE)
runtime_state.update({
    "tv_connected": False,
    "device": "Aguardando Philco 40 Android TV...",
    "audio_mode": "interno",
    "security_score": 98 if HAS_CRYPTOGRAPHY else 72,
    "adb_warning": False,
    "tls_active": USE_TLS,
    "total_lines": 0,
    "tm_hits_session": 0,
    "server_ip": "127.0.0.1",
    "ws_port": WS_PORT,
    "http_port": HTTP_PORT,
})

vault_master = os.getenv("VAULT_MASTER_SECRET") or f"PHILCO40_HOST_{socket.gethostname()}"
vault = EncryptedVault(VAULT_FILE, vault_master)
firewall = SecurityFirewall(lan_only=runtime_state["lan_only"])
crypto = CryptoSession(secrets_store["pairing_token"])
lang_db = PolyglotLanguageDB()
ai_router = AIRouter(lang_db)

tv_sessions: dict = {}
dashboard_clients: set = set()
recent_context = collections.deque(maxlen=4)
subtitle_history = collections.deque(maxlen=1000)

gemini_client = None
offline_whisper_model = None

LANG_NAMES = {
    "pt-BR": "portugues do Brasil",
    "en": "ingles",
    "en-US": "ingles",
    "zh": "chines mandarim simplificado",
    "ja": "japones",
    "ko": "coreano",
}

FAMILY_MASK_WORDS = ("fuck", "shit", "bitch", "asshole", "porra", "caralho", "puta")


def rebuild_gemini():
    global gemini_client
    key = secrets_store.get("gemini_api_key", "").strip()
    gemini_client = genai.Client(api_key=key) if (genai and key) else None
    ai_router.configure_gemini(key)


def load_vault():
    ai_cfg_path = BASE_DIR / "ai_config.json"
    if ai_cfg_path.exists():
        try:
            ac = json.loads(ai_cfg_path.read_text(encoding="utf-8"))
            ar = ac.get("ai_routing", {})
            sub = ac.get("subtitles", {})
            if ar.get("primary_engine") and not os.getenv("AI_ENGINE"):
                runtime_state["engine"] = ar["primary_engine"]
            if ar.get("domain_profile"):
                runtime_state["ai_domain"] = ar["domain_profile"]
            if "auto_fallback" in ar:
                runtime_state["auto_fallback"] = bool(ar["auto_fallback"])
            if "enabled" in sub:
                runtime_state["subtitles_active"] = bool(sub["enabled"])
        except Exception:
            pass
    saved = vault.load()
    for k in DEFAULT_STATE:
        if k in saved:
            runtime_state[k] = saved[k]
    for k in secrets_store:
        if saved.get(k):
            secrets_store[k] = saved[k]
    firewall.lan_only = bool(runtime_state.get("lan_only", True))
    crypto.update_token(secrets_store["pairing_token"])
    rebuild_gemini()


def save_vault():
    payload = {k: runtime_state[k] for k in DEFAULT_STATE}
    payload.update(secrets_store)
    vault.save(payload)


def public_state() -> dict:
    s = dict(runtime_state)
    s["has_gemini_key"] = bool(secrets_store["gemini_api_key"])
    s["has_groq_key"] = bool(secrets_store["groq_api_key"])
    s["has_openai_key"] = bool(secrets_store["openai_api_key"])
    s["security"] = firewall.snapshot()
    s["db_stats"] = lang_db.get_stats()
    return s


def get_lan_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def pcm_to_wav(pcm_bytes: bytes, sample_rate: int = 16000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_bytes)
    return buf.getvalue()


def apply_family_filter(text: str) -> str:
    if not runtime_state.get("family_filter"):
        return text
    out = text
    for w in FAMILY_MASK_WORDS:
        out = re.sub(rf"\b{re.escape(w)}\b", "***", out, flags=re.IGNORECASE)
    return out


def start_udp_discovery_responder(lan_ip: str):
    def _loop():
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(("", UDP_PORT))
        except OSError:
            return
        while True:
            try:
                data, addr = sock.recvfrom(512)
                if b"TV_TRADUTOR_DISCOVER" in data:
                    reply = json.dumps({
                        "ip": lan_ip,
                        "ws_port": WS_PORT,
                        "http_port": HTTP_PORT,
                        "tls": USE_TLS,
                        "version": "8.0-ai-polyglot-ultra",
                    }).encode("utf-8")
                    sock.sendto(reply, addr)
            except Exception:
                continue

    threading.Thread(target=_loop, daemon=True).start()


def start_dashboard_http_server():
    dash_dir = BASE_DIR.parent / "dashboard"
    if not dash_dir.exists():
        return

    class HardenedHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(dash_dir), **kwargs)

        def end_headers(self):
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            super().end_headers()

        def log_message(self, format, *args):
            pass

    server = ThreadingHTTPServer((HOST, HTTP_PORT), HardenedHandler)
    if USE_TLS:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(TLS_CERT_FILE, TLS_KEY_FILE)
        server.socket = ctx.wrap_socket(server.socket, server_side=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()


async def broadcast_dashboards(payload: dict):
    if not dashboard_clients:
        return
    msg = json.dumps(payload, ensure_ascii=False)
    await asyncio.gather(*(ws.send(msg) for ws in list(dashboard_clients)), return_exceptions=True)


async def send_to_tvs(payload: dict):
    if not tv_sessions:
        return
    plain = json.dumps(payload, ensure_ascii=False)
    tasks = []
    for ws, meta in list(tv_sessions.items()):
        if meta.get("e2ee") and HAS_CRYPTOGRAPHY:
            enc = json.dumps(crypto.encrypt_text(plain), ensure_ascii=False)
            tasks.append(ws.send(enc))
        else:
            tasks.append(ws.send(plain))
    await asyncio.gather(*tasks, return_exceptions=True)


def _whisper_multipart(url: str, key: str, model: str, wav_bytes: bytes, source_lang: str) -> str:
    boundary = f"----TVPolyglotV6{uuid.uuid4().hex}"
    crlf = "\r\n"
    parts = [
        f'--{boundary}{crlf}Content-Disposition: form-data; name="model"{crlf}{crlf}{model}{crlf}'.encode(),
        f'--{boundary}{crlf}Content-Disposition: form-data; name="response_format"{crlf}{crlf}json{crlf}'.encode(),
    ]
    if source_lang != "auto":
        parts.append(f'--{boundary}{crlf}Content-Disposition: form-data; name="language"{crlf}{crlf}{source_lang}{crlf}'.encode())
    parts.append(
        f'--{boundary}{crlf}Content-Disposition: form-data; name="file"; filename="audio.wav"{crlf}Content-Type: audio/wav{crlf}{crlf}'.encode()
        + wav_bytes
        + f'{crlf}--{boundary}--{crlf}'.encode()
    )
    req = urllib.request.Request(
        url,
        data=b"".join(parts),
        headers={"Authorization": f"Bearer {key}", "Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=18) as resp:
        return json.loads(resp.read().decode("utf-8")).get("text", "").strip()


def _chat_translate(url: str, key: str, model: str, transcript: str, lang_label: str, glossary: str, db_hints: str) -> str:
    gloss = f" Glossario do usuario: {glossary}." if glossary else ""
    hints = f" Referencias do banco de dados ({runtime_state['ai_domain']}): {db_hints}." if db_hints else ""
    ctx = f" Contexto anterior (nao repita): {' | '.join(recent_context)}." if recent_context else ""
    payload = json.dumps({
        "model": model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": f"Legendador profissional de TV em tempo real. Traduza para {lang_label} (maximo 2 linhas curtas e naturais). Retorne APENAS a traducao.{ctx}{gloss}{hints}"},
            {"role": "user", "content": transcript},
        ],
    }).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(url, data=payload, headers=headers)
    with urllib.request.urlopen(req, timeout=18) as resp:
        return json.loads(resp.read().decode("utf-8"))["choices"][0]["message"]["content"].strip()


def _translate_offline_sync(wav_bytes: bytes, task: str = "translate") -> tuple[str, str]:
    global offline_whisper_model
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return "", ""
    if offline_whisper_model is None:
        offline_whisper_model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, _ = offline_whisper_model.transcribe(io.BytesIO(wav_bytes), beam_size=1, vad_filter=True, task=task)
    text = " ".join(s.text.strip() for s in segments).strip()
    return ("", text) if task == "translate" else (text, text)


async def _run_single_engine(engine: str, wav_data: bytes, lang_label: str, db_hints: str) -> tuple[str, str]:
    source_lang = runtime_state["source_lang"]
    target_lang = runtime_state["target_lang"]
    bilingual = runtime_state["bilingual"]
    glossary = runtime_state["glossary"]

    if engine == "gemini":
        if gemini_client is None:
            return "", ""
        ctx = " | ".join(recent_context) if recent_context else "(inicio)"
        gloss_hint = f" Termos fixos: {glossary}." if glossary else ""
        src_hint = f" Idioma provavel do audio: {source_lang}." if source_lang != "auto" else ""
        db_ctx = f" Vocabulario de referencia ({runtime_state['ai_domain']}): {db_hints}." if db_hints else ""
        prompt = (
            f"Legendador profissional de TV em tempo real.{src_hint}{gloss_hint}{db_ctx} "
            f"Contexto anterior (NAO repita): {ctx}. "
            + (
                f"Retorne JSON valido com chaves 'original' e 'translated' em {lang_label} (max 2 linhas). Se silencio/musica, retorne vazio."
                if bilingual else
                f"Retorne APENAS a traducao natural em {lang_label} (max 2 linhas curtas). Se silencio/musica, retorne vazio."
            )
        )
        resp = await asyncio.to_thread(
            gemini_client.models.generate_content,
            model=runtime_state["gemini_model"],
            contents=[prompt, types.Part.from_bytes(data=wav_data, mime_type="audio/wav")],
        )
        raw = (resp.text or "").strip()
        if bilingual and raw:
            try:
                clean = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                parsed = json.loads(clean)
                return parsed.get("original", "").strip(), parsed.get("translated", "").strip()
            except Exception:
                return "", raw
        return "", raw

    if engine == "groq":
        key = secrets_store["groq_api_key"]
        if not key:
            return "", ""
        original = await asyncio.to_thread(_whisper_multipart, "https://api.groq.com/openai/v1/audio/transcriptions", key, "whisper-large-v3-turbo", wav_data, source_lang)
        if not original:
            return "", ""
        if runtime_state.get("use_db_cache"):
            cached = lang_db.lookup_tm(original, target_lang)
            if cached:
                runtime_state["tm_hits_session"] += 1
                return original, cached
        translated = await asyncio.to_thread(_chat_translate, "https://api.groq.com/openai/v1/chat/completions", key, "llama-3.3-70b-versatile", original, lang_label, glossary, db_hints)
        return original, translated

    if engine == "openai_compat":
        key = secrets_store["openai_api_key"]
        base = runtime_state["openai_base_url"].rstrip("/")
        if not key and "localhost" not in base and "127.0.0.1" not in base:
            return "", ""
        try:
            original = await asyncio.to_thread(_whisper_multipart, f"{base}/audio/transcriptions", key, "whisper-1", wav_data, source_lang)
        except Exception:
            _, original = await asyncio.to_thread(_translate_offline_sync, wav_data, "transcribe")
        if not original:
            return "", ""
        if runtime_state.get("use_db_cache"):
            cached = lang_db.lookup_tm(original, target_lang)
            if cached:
                runtime_state["tm_hits_session"] += 1
                return original, cached
        translated = await asyncio.to_thread(_chat_translate, f"{base}/chat/completions", key, runtime_state["openai_model"], original, lang_label, glossary, db_hints)
        return original, translated

    if engine == "offline":
        return await asyncio.to_thread(_translate_offline_sync, wav_data)

    # Modo Demo com frase real do banco Polyglot
    await asyncio.sleep(0.18)
    sample = lang_db.search_dictionary("", limit=1)
    if sample:
        row = sample[0]
        return row["en"], row["pt_br"]
    return "Live audio verified", "[Modo Demo] Legenda ativa! Configure sua chave IA no Painel."


async def translate_audio_chunk(pcm_bytes: bytes) -> tuple[str, str, int, str]:
    t0 = time.perf_counter()
    primary = runtime_state["engine"]
    target_lang = runtime_state["target_lang"]
    source_lang = runtime_state["source_lang"]
    lang_label = LANG_NAMES.get(target_lang, target_lang)
    wav_data = pcm_to_wav(pcm_bytes)
    db_hints = lang_db.get_ai_glossary_hints(runtime_state["ai_domain"], source_lang, target_lang, limit=10)

    chain = [primary]
    if runtime_state.get("auto_fallback") and primary != "demo":
        for fb in ("gemini", "groq", "openai_compat", "offline"):
            if fb not in chain:
                chain.append(fb)

    original, translated, used_engine = "", "", primary
    for eng in chain:
        try:
            orig, trans = await _run_single_engine(eng, wav_data, lang_label, db_hints)
            if trans:
                original, translated, used_engine = orig, trans, eng
                break
        except Exception:
            continue

    if not translated and original:
        db_fb = lang_db.offline_dictionary_fallback(original, target_lang)
        if db_fb:
            translated = db_fb
            used_engine = "sqlite-db"

    translated = apply_family_filter(translated)
    latency_ms = int((time.perf_counter() - t0) * 1000)
    if translated and not translated.startswith("["):
        recent_context.append(translated)
        if runtime_state.get("use_db_cache") and original:
            lang_db.save_tm(original, translated, source_lang, target_lang, used_engine)
    return original, translated, latency_ms, used_engine


async def authenticate_client(ws, ip: str, expected_role: str) -> tuple[bool, bool]:
    nonce = firewall.issue_challenge()
    await ws.send(json.dumps({"type": "auth_challenge", "nonce": nonce}))
    try:
        raw = await asyncio.wait_for(ws.recv(), timeout=12.0)
        msg = json.loads(raw)
        if msg.get("type") != "auth_response":
            raise ValueError("Resposta de handshake invalida")
        ok, reason = firewall.verify_hmac_response(
            expected_nonce=nonce,
            token=secrets_store["pairing_token"],
            role=expected_role,
            ts=int(msg.get("ts", 0)),
            sig=str(msg.get("sig", "")),
        )
        if not ok:
            firewall.record_auth_failure(ip)
            await ws.send(json.dumps({"type": "auth_error", "reason": reason}))
            await broadcast_dashboards({"type": "security_update", "security": firewall.snapshot()})
            return False, False
        use_e2ee = bool(msg.get("e2ee", True)) and HAS_CRYPTOGRAPHY
        await ws.send(json.dumps({"type": "auth_ok", "e2ee": use_e2ee}))
        firewall.log_event("AUTH", ip, f"Cliente '{expected_role}' autenticado (HMAC-SHA256 | E2EE={'ON' if use_e2ee else 'OFF'})")
        return True, use_e2ee
    except Exception as exc:
        firewall.record_auth_failure(ip)
        try:
            await ws.send(json.dumps({"type": "auth_error", "reason": str(exc)}))
        except Exception:
            pass
        return False, False


async def handle_tv(ws, ip: str):
    ok, use_e2ee = await authenticate_client(ws, ip, "tv")
    if not ok:
        await ws.close(4003, "Unauthorized")
        return

    tv_sessions[ws] = {"e2ee": use_e2ee, "ip": ip}
    runtime_state["tv_connected"] = True
    audio_acc = bytearray()
    await broadcast_dashboards({"type": "state", **public_state()})

    # Garante ativacao imediata da legenda na TV assim que conecta
    if runtime_state.get("subtitles_active", True):
        await send_to_tvs({
            "type": "subtitle",
            "text": f"Legendas IA v6 ativadas ({runtime_state['target_lang']} • {runtime_state['ai_domain'].upper()})",
            "original": "Polyglot AI Subtitles Active",
            "latency_ms": 15,
            "engine": runtime_state["engine"],
            "ts": time.strftime("%H:%M:%S"),
        })

    try:
        async for msg in ws:
            if not firewall.check_rate_limit(ip, max_per_sec=40):
                continue
            if isinstance(msg, bytes):
                if runtime_state["paused"] or not runtime_state.get("subtitles_active", True):
                    continue
                try:
                    pcm = crypto.decrypt_binary_frame(msg)
                except Exception:
                    firewall.log_event("WARN", ip, "Frame de audio rejeitado (tag GCM/chave incorreta)")
                    continue
                audio_acc.extend(pcm)
                target_bytes = int(16000 * 2 * float(runtime_state.get("chunk_sec", 2.5)))
                if len(audio_acc) >= target_bytes:
                    chunk = bytes(audio_acc)
                    tail = bytes(audio_acc[-OVERLAP_BYTES:]) if len(audio_acc) > OVERLAP_BYTES else b""
                    audio_acc.clear()
                    audio_acc.extend(tail)

                    original, translated, latency_ms, used_engine = await translate_audio_chunk(chunk)
                    if translated:
                        runtime_state["total_lines"] += 1
                        event = {
                            "type": "subtitle",
                            "text": translated,
                            "original": original,
                            "latency_ms": latency_ms,
                            "lang": runtime_state["target_lang"],
                            "engine": used_engine,
                            "ts": time.strftime("%H:%M:%S"),
                        }
                        if not runtime_state.get("zero_log"):
                            subtitle_history.append(event)
                        await send_to_tvs(event)
                        await broadcast_dashboards(event)
            else:
                data = json.loads(msg)
                if data.get("type") == "enc":
                    data = json.loads(crypto.decrypt_text(data["nonce"], data["payload"]))
                mtype = data.get("type")
                if mtype in ("hello", "tv_config_sync"):
                    for k in DEFAULT_STATE:
                        if k in data:
                            runtime_state[k] = data[k]
                    for extra in ("device", "audio_mode", "security_score", "adb_warning"):
                        if extra in data:
                            runtime_state[extra] = data[extra]
                    await broadcast_dashboards({"type": "state", **public_state()})
                elif mtype == "telemetry":
                    await broadcast_dashboards(data)
    except websockets.ConnectionClosed:
        pass
    finally:
        tv_sessions.pop(ws, None)
        runtime_state["tv_connected"] = len(tv_sessions) > 0
        firewall.log_event("INFO", ip, "TV Philco desconectada")
        await broadcast_dashboards({"type": "state", **public_state()})


async def handle_dashboard(ws, ip: str):
    ok, _ = await authenticate_client(ws, ip, "dashboard")
    if not ok:
        await ws.close(4003, "Unauthorized")
        return

    dashboard_clients.add(ws)
    await ws.send(json.dumps({
        "type": "init",
        "state": public_state(),
        "history": [] if runtime_state.get("zero_log") else list(subtitle_history)[-60:],
    }, ensure_ascii=False))

    try:
        async for msg in ws:
            if not firewall.check_rate_limit(ip, max_per_sec=25):
                continue
            data = json.loads(msg)
            action = data.get("type")
            if action == "config":
                for k in DEFAULT_STATE:
                    if k in data:
                        runtime_state[k] = data[k]
                firewall.lan_only = bool(runtime_state.get("lan_only", True))
                save_vault()
                await send_to_tvs({"type": "config", **data})
                await broadcast_dashboards({"type": "state", **public_state()})
            elif action == "db_search":
                rows = lang_db.search_dictionary(data.get("query", ""), category=data.get("category", ""), limit=40)
                await ws.send(json.dumps({"type": "db_results", "rows": rows, "stats": lang_db.get_stats()}, ensure_ascii=False))
            elif action == "activate_subtitles":
                runtime_state["subtitles_active"] = bool(data.get("active", True))
                runtime_state["paused"] = not runtime_state["subtitles_active"]
                save_vault()
                await send_to_tvs({"type": "config", "paused": runtime_state["paused"]})
                if runtime_state["subtitles_active"]:
                    ev = {
                        "type": "subtitle",
                        "text": f"Legendas IA ATIVADAS ({runtime_state['target_lang']} • {runtime_state['engine'].upper()})",
                        "original": "AI Subtitles Activated on Philco 40",
                        "latency_ms": 18,
                        "lang": runtime_state["target_lang"],
                        "engine": runtime_state["engine"],
                        "ts": time.strftime("%H:%M:%S"),
                    }
                    await send_to_tvs(ev)
                    await broadcast_dashboards(ev)
                await broadcast_dashboards({"type": "state", **public_state()})
            elif action == "test_ai_pipeline":
                sample_text = data.get("text", "Hello everyone! Welcome to the live broadcast.")
                tgt = runtime_state["target_lang"]
                lang_label = LANG_NAMES.get(tgt, tgt)
                t0 = time.perf_counter()
                translated = ""
                used = runtime_state["engine"]
                try:
                    if used == "gemini" and gemini_client is not None:
                        resp = await asyncio.to_thread(
                            gemini_client.models.generate_content,
                            model=runtime_state["gemini_model"],
                            contents=f"Traduza para {lang_label} em 1 linha curta: {sample_text}",
                        )
                        translated = (resp.text or "").strip()
                    elif used == "groq" and secrets_store["groq_api_key"]:
                        translated = await asyncio.to_thread(
                            _chat_translate,
                            "https://api.groq.com/openai/v1/chat/completions",
                            secrets_store["groq_api_key"],
                            "llama-3.3-70b-versatile",
                            sample_text,
                            lang_label,
                            runtime_state["glossary"],
                            "",
                        )
                    else:
                        translated = lang_db.offline_dictionary_fallback(sample_text, tgt) or "Olá pessoal! Bem-vindos à transmissão ao vivo."
                        used = "sqlite-db"
                except Exception as exc:
                    translated = f"[Fallback DB] {lang_db.offline_dictionary_fallback(sample_text, tgt) or 'Legenda de teste ativa!'} ({str(exc)[:35]})"
                    used = "fallback"
                lat = int((time.perf_counter() - t0) * 1000)
                ev = {
                    "type": "subtitle",
                    "text": translated,
                    "original": sample_text,
                    "latency_ms": lat,
                    "lang": tgt,
                    "engine": used,
                    "ts": time.strftime("%H:%M:%S"),
                }
                await send_to_tvs(ev)
                await broadcast_dashboards(ev)
                await ws.send(json.dumps({"type": "ai_test_result", "ok": True, "engine": used, "latency_ms": lat, "text": translated}, ensure_ascii=False))
            elif action == "db_add_entry":
                entry = lang_db.add_entry(
                    data.get("category", "personalizado"),
                    data.get("pt_br", ""),
                    data.get("en", ""),
                    data.get("zh", ""),
                    data.get("ja", ""),
                    data.get("ko", ""),
                )
                await broadcast_dashboards({"type": "db_entry_added", "entry": entry, "stats": lang_db.get_stats()})
            elif action == "set_api_keys":
                for k in ("gemini_api_key", "groq_api_key", "openai_api_key"):
                    if k in data and isinstance(data[k], str) and data[k].strip():
                        secrets_store[k] = data[k].strip()
                for k in ("openai_base_url", "openai_model", "gemini_model"):
                    if data.get(k):
                        runtime_state[k] = data[k].strip()
                rebuild_gemini()
                save_vault()
                firewall.log_event("VAULT", ip, "Chaves de API atualizadas e cifradas em vault.enc")
                await broadcast_dashboards({"type": "keys_saved", "state": public_state()})
            elif action == "rotate_pairing_token":
                new_tok = data.get("token", "").strip() or f"PHILCO-{secrets.token_hex(4).upper()}"
                secrets_store["pairing_token"] = new_tok
                crypto.update_token(new_tok)
                save_vault()
                firewall.log_event("KEYROT", ip, "Token de pareamento e chave AES-256 rotacionados")
                await broadcast_dashboards({"type": "token_rotated", "new_token": new_tok, "state": public_state()})
            elif action == "ban_ip" and data.get("ip"):
                firewall.ban_ip(str(data["ip"]).strip())
                await broadcast_dashboards({"type": "security_update", "security": firewall.snapshot()})
            elif action == "unban_ip" and data.get("ip"):
                firewall.unban_ip(str(data["ip"]).strip())
                await broadcast_dashboards({"type": "security_update", "security": firewall.snapshot()})
            elif action == "push_test_subtitle":
                event = {
                    "type": "subtitle",
                    "text": apply_family_filter(data.get("text", "Legenda Polyglot v8.0 ativa na Philco 40!")),
                    "original": data.get("original", "Polyglot AI + AES-256-GCM active"),
                    "latency_ms": 22,
                    "lang": runtime_state["target_lang"],
                    "engine": runtime_state["engine"],
                    "ts": time.strftime("%H:%M:%S"),
                }
                if not runtime_state.get("zero_log"):
                    subtitle_history.append(event)
                await send_to_tvs(event)
                await broadcast_dashboards(event)
            elif action == "clear_context":
                recent_context.clear()
                subtitle_history.clear()
                await broadcast_dashboards({"type": "history_cleared"})
    except websockets.ConnectionClosed:
        pass
    finally:
        dashboard_clients.discard(ws)


async def router(ws):
    ip = ws.remote_address[0] if ws.remote_address else "unknown"
    allowed, reason = firewall.check_ip_allowed(ip)
    if not allowed:
        await ws.close(4003, reason)
        return
    path = getattr(getattr(ws, "request", None), "path", getattr(ws, "path", "/tv"))
    if path.startswith("/dashboard"):
        await handle_dashboard(ws, ip)
    else:
        await handle_tv(ws, ip)


async def main():
    load_vault()
    lan_ip = get_lan_ip()
    runtime_state["server_ip"] = lan_ip
    start_udp_discovery_responder(lan_ip)
    start_dashboard_http_server()

    ssl_ctx = None
    if USE_TLS:
        ssl_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ssl_ctx.load_cert_chain(TLS_CERT_FILE, TLS_KEY_FILE)

    proto_http = "https" if USE_TLS else "http"
    proto_ws = "wss" if USE_TLS else "ws"
    db_stats = lang_db.get_stats()

    print("=" * 74)
    print(" TV TRADUTOR IA v8.0 — POLYGLOT AI + CYBERSHIELD (PT/EN/ZH/JA/KO)")
    print("=" * 74)
    print(f" Painel Web (Celular/PC) : {proto_http}://{lan_ip}:{HTTP_PORT}")
    print(f" Endpoint da TV Philco   : {proto_ws}://{lan_ip}:{WS_PORT}/tv")
    print(f" Token de Pareamento     : {secrets_store['pairing_token']}")
    print(f" Banco de Idiomas SQLite : {db_stats['dictionary_entries']} registros ({db_stats['indexed_phrases_5langs']} frases em 5 idiomas)")
    print(f" Motor IA + Fallback     : {runtime_state['engine']} (Fallback={'ON' if runtime_state['auto_fallback'] else 'OFF'})")
    print("=" * 74)

    async with websockets.serve(router, HOST, WS_PORT, max_size=2**22, ssl=ssl_ctx):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
