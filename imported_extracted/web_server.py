"""
AtlasFlame Web Studio & API REST/SSE v1.0 (Python stdlib puro — zero dependências externas).
Endpoints:
  GET  /                    -> AtlasFlame Studio UI (Obsidian/Flame, Chroma-Key, Microfone, Ensino Ao Vivo, Métricas)
  GET  /events              -> Stream SSE em tempo real
  GET  /live.srt            -> Legenda .SRT PT-BR
  GET  /live.bilingual.srt  -> Legenda .SRT Bilíngue
  GET  /live.vtt            -> Legenda .VTT (Castify / HTML5)
  GET  /live.ass            -> Legenda .ASS estilizada
  GET  /history.json        -> Histórico da sessão
  GET  /api/status          -> Status do sistema
  GET  /api/metrics         -> Telemetria completa (Neural Core Ignis, P50/P95, Circuit Breakers)
  GET  /api/config          -> Perfis e configuração efetiva
  POST /api/config/profile  -> Troca perfil em tempo real
  POST /api/sync            -> Ajuste de offset em milissegundos
  POST /api/translate       -> Tradução inteligente via AtlasFlameOrchestrator
  POST /api/learn           -> Aprendizado contínuo ao vivo (atualiza Memória Vetorial + SQLite)
  POST /api/neural/inspect  -> Inspeção neural BPE + Cross-Attention Alignment Score
  POST /api/srt             -> Tradução em lote .SRT/.VTT + QC Broadcast
  GET/POST /api/glossary    -> Glossário dinâmico
  GET  /api/tm/export       -> Exportação de Memória de Tradução (JSON)
  GET  /api/catalog         -> Catálogo dos 20 repositórios open-source
"""

from __future__ import annotations

import json
import queue
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from atlasflame.core.config_manager import ConfigManager
from atlasflame.core.pipeline import LiveSubtitleEvent
from atlasflame.core.subtitle_io import (
    LiveSubtitleWriter,
    SubtitleCue,
    SubtitleQualityController,
    format_ass,
    format_srt,
    format_vtt,
    ms_to_srt_time,
    parse_srt_or_vtt,
)
from atlasflame.engines.orchestrator import AtlasFlameOrchestrator
from atlasflame.core.domain_router import classify_domain
from atlasflame.neural.evaluator import compute_bleu, compute_chrfpp, compute_ter_lite
from atlasflame.core.lang_detector_v3 import detect_language_v3
import ssl
from atlasflame.core.tmx_exchange import export_tmx
from atlasflame.security.anti_hacker_shield import AntiHackerShield, SECURITY_HTTP_HEADERS

ATLASFLAME_HTML = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>AtlasFlame AI — Tradução Neural & Legendas em Tempo Real</title>
<style>
  :root { --bg:#080a0f; --panel:#111520; --panel2:#0c1018; --border:#252c3f; --text:#f8fafc; --muted:#94a3b8; --flame:#ff5a1f; --amber:#f59e0b; --ok:#22c55e; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--text); min-height:100vh; display:flex; flex-direction:column; }
  body.chroma { background:#00ff00; }
  body.chroma header, body.chroma .grid, body.chroma #history-card { display:none; }
  body.chroma #stage { background:rgba(8,10,15,0.88); margin-top:auto; margin-bottom:24px; border-color:transparent; }
  header { padding:12px 20px; background:linear-gradient(90deg,#111520,#1a1215); border-bottom:1px solid #3a221c; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; }
  .brand { font-weight:800; font-size:17px; letter-spacing:0.5px; display:flex; align-items:center; gap:10px; }
  .flame-dot { width:11px; height:11px; border-radius:50%; background:linear-gradient(135deg,var(--flame),var(--amber)); box-shadow:0 0 12px var(--flame); }
  .pill { font-size:11px; padding:3px 9px; border-radius:999px; background:#1c1917; color:var(--amber); border:1px solid #78350f; }
  .pill.live { color:#86efac; border-color:#166534; background:#052e16; }
  .bar { display:flex; gap:6px; flex-wrap:wrap; }
  button, a.btn, select, input { background:#181e2c; color:var(--text); border:1px solid var(--border); border-radius:8px; padding:6px 11px; font-size:12.5px; text-decoration:none; }
  button, a.btn { cursor:pointer; }
  button:hover, a.btn:hover { border-color:var(--flame); }
  button.primary { background:linear-gradient(135deg,var(--flame),#ea580c); border-color:#fb923c; font-weight:700; }
  main { flex:1; max-width:1240px; width:100%; margin:0 auto; padding:16px; display:flex; flex-direction:column; gap:14px; }
  #stage { background:radial-gradient(circle at top,#1c1618,#10141f 65%); border:1px solid #432419; border-radius:16px; padding:26px 22px; text-align:center; box-shadow:0 12px 34px rgba(0,0,0,0.45); }
  #meta { font-size:12px; color:var(--amber); margin-bottom:10px; }
  #pt-text { font-size:clamp(24px,3.5vw,42px); font-weight:800; line-height:1.28; white-space:pre-line; text-shadow:0 2px 12px rgba(0,0,0,0.85); }
  #orig-text { font-size:16px; color:var(--muted); margin-top:10px; font-style:italic; }
  .grid { display:grid; grid-template-columns:repeat(3,1fr); gap:14px; }
  @media(max-width:980px){ .grid { grid-template-columns:1fr; } }
  .card { background:var(--panel); border:1px solid var(--border); border-radius:14px; padding:14px; display:flex; flex-direction:column; gap:9px; }
  .card h3 { margin:0; font-size:13.5px; color:var(--amber); }
  textarea { width:100%; min-height:66px; background:var(--panel2); color:var(--text); border:1px solid var(--border); border-radius:8px; padding:8px; font-size:13px; resize:vertical; }
  .row { display:flex; gap:8px; flex-wrap:wrap; align-items:center; }
  .kv { font-size:12px; color:var(--muted); display:flex; justify-content:space-between; }
  #history { max-height:250px; overflow-y:auto; display:flex; flex-direction:column; gap:8px; }
  .item { padding:9px 12px; border-radius:8px; background:var(--panel2); border-left:3px solid var(--flame); }
  .item .t { font-size:11px; color:var(--muted); }
  .item .pt { font-size:15px; font-weight:600; margin-top:3px; white-space:pre-line; }
  .item .orig { font-size:12px; color:var(--muted); margin-top:2px; }
</style>
</head>
<body>
<header>
  <div class="brand">
    <span class="flame-dot"></span>
    <span>ATLASFLAME AI <small style="color:var(--muted);font-weight:500;">v4.5 Ignis-Aegis Deploy</small></span>
    <span id="status" class="pill">Conectando...</span>
    <span id="prof-pill" class="pill">Perfil: ...</span>
  </div>
  <div class="bar">
    <button onclick="document.body.classList.toggle('chroma')">Chroma / OBS</button>
    <button onclick="toggleOrig()">Original On/Off</button>
    <a class="btn" href="/live.srt" download="atlasflame.srt">.SRT</a>
    <a class="btn" href="/live.bilingual.srt" download="atlasflame_bilingue.srt">.SRT Bilíngue</a>
    <a class="btn" href="/live.vtt" download="atlasflame.vtt">.VTT</a>
    <a class="btn" href="/live.ass" download="atlasflame.ass">.ASS</a>
    <a class="btn" href="/api/tm/export" download="atlasflame_tm.json">TM JSON</a>
    <a class="btn" href="/api/tm/tmx" download="atlasflame_tm.tmx">TMX 1.4b</a>
  </div>
</header>
<main>
  <section id="stage">
    <div id="meta">AtlasFlame Neural + Híbrido — Aguardando entrada...</div>
    <div id="pt-text">As legendas do AtlasFlame em PT-BR aparecerão aqui em tempo real.</div>
    <div id="orig-text"></div>
  </section>

  <section class="grid">
    <div class="card">
      <h3>Traduzir & Projetar Ao Vivo</h3>
      <textarea id="in-text" placeholder="Inglês, Chinês (中文), Japonês, Coreano, Espanhol, Francês..."></textarea>
      <div class="row">
        <select id="src-lang">
          <option value="auto">Auto-Detectar</option>
          <option value="en">Inglês (EN)</option>
          <option value="zh">Chinês (ZH)</option>
          <option value="zh-tw">Chinês Trad. (ZH-TW)</option>
          <option value="ja">Japonês (JA)</option>
          <option value="ko">Coreano (KO)</option>
          <option value="es">Espanhol (ES)</option>
          <option value="fr">Francês (FR)</option>
        </select>
        <button class="primary" onclick="sendTranslate()">Traduzir</button>
      </div>
    </div>

    <div class="card">
      <h3>Ensinar o AtlasFlame (Aprendizado Ao Vivo)</h3>
      <input id="learn-src" placeholder="Frase original (ex.: 剑意惊天)" />
      <input id="learn-tgt" placeholder="Tradução PT-BR preferida (ex.: A Intenção da Espada abala os céus)" />
      <div class="row">
        <button class="primary" onclick="teachAI()">Ensinar IA Agora</button>
        <span id="learn-msg" style="font-size:11.5px;color:var(--ok);"></span>
      </div>
    </div>

    <div class="card">
      <h3>Perfis, Sync & Núcleo Neural Ignis</h3>
      <div class="row">
        <select id="prof-sel" onchange="switchProfile(this.value)">
          <option value="ignis_omni_consensus">ignis_omni_consensus</option>
          <option value="manga_manhua_studio">manga_manhua_studio</option>
          <option value="document_office_batch">document_office_batch</option>
          <option value="ultra_low_latency">ultra_low_latency</option>
          <option value="balanced_live" selected>balanced_live</option>
          <option value="cinema_quality">cinema_quality</option>
          <option value="chinese_donghua_novel">chinese_donghua_novel</option>
          <option value="low_resource_cpu">low_resource_cpu</option>
        </select>
        <button onclick="refreshMetrics()">Métricas</button>
      </div>
      <div class="row">
        <span style="font-size:12px;color:var(--muted);">Sync: <strong id="sync-lbl">0 ms</strong></span>
        <input type="range" min="-2000" max="2000" step="50" value="0" style="flex:1;" oninput="document.getElementById('sync-lbl').textContent=this.value+' ms'" onchange="applySync(this.value)" />
      </div>
      <div class="kv"><span>Vocab BPE / Pares Memória:</span><strong id="m-neural">-</strong></div>
      <div class="kv"><span>Latência P50 / P95:</span><strong id="m-lat">-</strong></div>
    </div>
  </section>

  <section id="history-card" class="card">
    <h3>Histórico Sincronizado (.SRT / .VTT / .ASS)</h3>
    <div id="history"></div>
  </section>
</main>
<script>
let showOrig = true;
function toggleOrig() { showOrig = !showOrig; document.getElementById('orig-text').style.display = showOrig ? 'block' : 'none'; }
function renderCue(d) {
  document.getElementById('meta').textContent =
    `AtlasFlame #${d.index} | ${d.start} -> ${d.end} | ${d.src_lang.toUpperCase()} -> PT-BR | ${d.engine} (${d.latency_ms}ms) | Q=${d.quality_score ?? 1.0}`;
  document.getElementById('pt-text').textContent = d.text;
  document.getElementById('orig-text').textContent = d.original_text || '';
  const hist = document.getElementById('history');
  const el = document.createElement('div');
  el.className = 'item';
  el.innerHTML = `<div class="t">#${d.index} • ${d.start} -> ${d.end} • ${d.src_lang.toUpperCase()} • ${d.engine}</div><div class="pt"></div><div class="orig"></div>`;
  el.querySelector('.pt').textContent = d.text;
  el.querySelector('.orig').textContent = d.original_text || '';
  hist.prepend(el);
}
async function sendTranslate() {
  const text = document.getElementById('in-text').value.trim();
  if (!text) return;
  await fetch('/api/translate', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body:JSON.stringify({text, src_lang:document.getElementById('src-lang').value, emit_live:true})
  });
  document.getElementById('in-text').value = '';
  refreshMetrics();
}
async function teachAI() {
  const source = document.getElementById('learn-src').value.trim();
  const target = document.getElementById('learn-tgt').value.trim();
  if (!source || !target) return;
  const r = await fetch('/api/learn', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body:JSON.stringify({source, target, src_lang:'auto'})
  });
  if (r.ok) {
    const d = await r.json();
    document.getElementById('learn-msg').textContent = `Aprendido! (${d.total_memory_pairs} pares)`;
    document.getElementById('learn-src').value = '';
    document.getElementById('learn-tgt').value = '';
    refreshMetrics();
  }
}
async function switchProfile(profile) {
  const r = await fetch('/api/config/profile', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body:JSON.stringify({profile})
  });
  if (r.ok) document.getElementById('prof-pill').textContent = 'Perfil: ' + profile;
}
async function applySync(ms) {
  await fetch('/api/sync', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({offset_ms:parseInt(ms,10)}) });
}
async function refreshMetrics() {
  try {
    const m = await (await fetch('/api/metrics')).json();
    const nc = m.router?.neural_core || {};
    const st = m.router?.stats || {};
    document.getElementById('m-neural').textContent = `${nc.vocab_size ?? 0} BPE / ${nc.memory_pairs ?? 0} pares`;
    document.getElementById('m-lat').textContent = `${st.p50_latency_ms ?? 0}ms / ${st.p95_latency_ms ?? 0}ms`;
  } catch (e) {}
}
fetch('/api/config').then(r => r.json()).then(c => {
  document.getElementById('prof-pill').textContent = 'Perfil: ' + c.active_profile;
  document.getElementById('prof-sel').value = c.active_profile;
}).catch(() => {});
fetch('/history.json').then(r => r.json()).then(list => list.forEach(renderCue)).catch(() => {});
refreshMetrics();
const es = new EventSource('/events');
es.onopen = () => { const s = document.getElementById('status'); s.textContent = 'AO VIVO'; s.classList.add('live'); };
es.onerror = () => { document.getElementById('status').textContent = 'Reconectando...'; };
es.onmessage = (ev) => { try { renderCue(JSON.parse(ev.data)); refreshMetrics(); } catch (e) {} };
</script>
</body>
</html>
"""


class AtlasFlameWebStudio:
    def __init__(
        self,
        writer: LiveSubtitleWriter,
        orchestrator: AtlasFlameOrchestrator | None = None,
        config_manager: ConfigManager | None = None,
        catalog_path: Path | None = None,
        host: str = "0.0.0.0",
        port: int = 8765,
        shield: AntiHackerShield | None = None,
        daemon=None,
        evolution_history_path: Path | None = None,
        tls_cert_path: Path | None = None,
        tls_key_path: Path | None = None,
        provider_connector=None,
    ) -> None:
        self.writer = writer
        self.orchestrator = orchestrator
        self.config_manager = config_manager
        self.catalog_path = catalog_path
        self.host = host
        self.port = port
        self.shield = shield
        self.daemon = daemon
        self.evolution_history_path = evolution_history_path
        self.tls_cert_path = tls_cert_path
        self.tls_key_path = tls_key_path
        self.provider_connector = provider_connector
        self._start_time = time.monotonic()
        self._clients: set[queue.Queue[str]] = set()
        self._clients_lock = threading.Lock()
        self._server: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    def push_event(self, event: LiveSubtitleEvent) -> None:
        payload = json.dumps(
            {
                "index": event.cue.index,
                "start": ms_to_srt_time(event.cue.start_ms),
                "end": ms_to_srt_time(event.cue.end_ms),
                "text": event.cue.text,
                "original_text": event.cue.original_text,
                "src_lang": event.cue.src_lang,
                "engine": event.engine_name,
                "latency_ms": round(event.latency_ms, 2),
                "from_cache": event.from_cache,
                "quality_score": event.quality_score,
            },
            ensure_ascii=False,
        )
        with self._clients_lock:
            dead: list[queue.Queue[str]] = []
            for q in self._clients:
                try:
                    q.put_nowait(payload)
                except queue.Full:
                    dead.append(q)
            for q in dead:
                self._clients.discard(q)

    def start(self) -> int:
        parent = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                return

            def _send(self, code: int, body: bytes, content_type: str) -> None:
                self.send_response(code)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-AtlasFlame-Timestamp, X-AtlasFlame-Signature")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                for hk, hv in SECURITY_HTTP_HEADERS.items():
                    self.send_header(hk, hv)
                self.end_headers()
                self.wfile.write(body)

            def _send_json(self, code: int, obj: object) -> None:
                self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

            def do_OPTIONS(self):
                self._send(204, b"", "text/plain")

            def do_GET(self):
                if parent.shield:
                    client_ip = self.client_address[0] if self.client_address else "127.0.0.1"
                    ok, st, reason = parent.shield.inspect_http_request(client_ip, "GET", self.path, dict(self.headers), b"")
                    if not ok:
                        self._send_json(st, {"blocked_by": "AtlasFlame-AntiHacker-Shield", "error": reason})
                        return

                if self.path in ("/", "/index.html"):
                    self._send(200, ATLASFLAME_HTML.encode("utf-8"), "text/html; charset=utf-8")
                elif self.path == "/live.srt":
                    self._send(200, parent.writer.get_srt_string(False).encode("utf-8"), "text/plain; charset=utf-8")
                elif self.path == "/live.bilingual.srt":
                    self._send(200, parent.writer.get_srt_string(True).encode("utf-8"), "text/plain; charset=utf-8")
                elif self.path == "/live.vtt":
                    self._send(200, parent.writer.get_vtt_string(False).encode("utf-8"), "text/vtt; charset=utf-8")
                elif self.path == "/live.ass":
                    self._send(200, parent.writer.get_ass_string(True).encode("utf-8"), "text/plain; charset=utf-8")
                elif self.path == "/history.json":
                    items = [
                        {
                            "index": c.index,
                            "start": ms_to_srt_time(c.start_ms),
                            "end": ms_to_srt_time(c.end_ms),
                            "text": c.text,
                            "original_text": c.original_text,
                            "src_lang": c.src_lang,
                            "engine": "history",
                            "latency_ms": 0,
                        }
                        for c in parent.writer.get_all()
                    ]
                    self._send_json(200, items)
                elif self.path == "/api/status":
                    self._send_json(200, {
                        "ai_name": "AtlasFlame",
                        "codename": "Ignis-Aegis-Deploy",
                        "version": "4.5.0",
                        "status": "online",
                        "uptime_sec": round(time.monotonic() - parent._start_time, 2),
                        "total_cues": len(parent.writer.get_all()),
                        "sync_offset_ms": parent.writer.sync_offset_ms,
                        "active_profile": parent.config_manager.active_profile if parent.config_manager else "custom",
                        "engines": list(parent.orchestrator.engines.keys()) if parent.orchestrator else [],
                    })
                elif self.path == "/api/metrics":
                    self._send_json(200, {
                        "ai_name": "AtlasFlame",
                        "uptime_sec": round(time.monotonic() - parent._start_time, 2),
                        "total_cues": len(parent.writer.get_all()),
                        "sync_offset_ms": parent.writer.sync_offset_ms,
                        "router": parent.orchestrator.get_metrics() if parent.orchestrator else {},
                    })
                elif self.path == "/api/config":
                    if parent.config_manager:
                        self._send_json(200, {
                            "active_profile": parent.config_manager.active_profile,
                            "profiles": parent.config_manager.list_profiles(),
                            "warnings": parent.config_manager.warnings,
                        })
                    else:
                        self._send_json(200, {"active_profile": "custom", "profiles": {}})
                elif self.path == "/api/providers/status":
                    if parent.provider_connector:
                        self._send_json(200, parent.provider_connector.get_providers_status(check_ollama=False))
                    else:
                        self._send_json(200, {"providers": {}, "note": "ProviderConnector não conectado"})
                elif self.path == "/api/security/status":
                    if parent.shield:
                        self._send_json(200, parent.shield.get_status())
                    else:
                        self._send_json(200, {"shield_version": "4.0-Ignis-Aegis", "enabled": False})
                elif self.path == "/api/security/verify-log":
                    if parent.shield:
                        self._send_json(200, parent.shield.audit.verify_chain())
                    else:
                        self._send_json(200, {"valid": True, "entries": 0})
                elif self.path == "/api/evolution/status":
                    hist = []
                    if parent.evolution_history_path and parent.evolution_history_path.exists():
                        try:
                            hist = json.loads(parent.evolution_history_path.read_text(encoding="utf-8"))
                        except Exception:
                            hist = []
                    self._send_json(200, {"runs": len(hist), "latest": hist[-1] if hist else None})
                elif self.path == "/api/daemon/health":
                    if parent.daemon:
                        self._send_json(200, parent.daemon.get_health())
                    else:
                        self._send_json(200, {"status": "STANDALONE_WEB", "uptime_sec": round(time.monotonic() - parent._start_time, 2)})
                elif self.path == "/api/entities":
                    data_e = parent.orchestrator.entity_tracker.summary() if parent.orchestrator else {"total_entities": 0, "entities": []}
                    self._send_json(200, data_e)
                elif self.path == "/api/cost":
                    data_c = parent.orchestrator.audit_logger.summary() if parent.orchestrator else {}
                    self._send_json(200, data_c)
                elif self.path == "/api/tm/tmx":
                    import tempfile
                    entries = parent.orchestrator.cache.export_tm() if (parent.orchestrator and parent.orchestrator.cache) else []
                    if not entries and parent.orchestrator and parent.orchestrator.neural_engine:
                        entries = parent.orchestrator.neural_engine.memory.entries
                    with tempfile.TemporaryDirectory() as td:
                        p_tmx = Path(td) / "export.tmx"
                        export_tmx(entries, p_tmx)
                        self._send(200, p_tmx.read_bytes(), "application/xml; charset=utf-8")
                elif self.path == "/api/tm/export":
                    entries = parent.orchestrator.cache.export_tm() if (parent.orchestrator and parent.orchestrator.cache) else []
                    self._send_json(200, {"count": len(entries), "entries": entries})
                elif self.path == "/api/catalog":
                    if parent.catalog_path and parent.catalog_path.exists():
                        self._send(200, parent.catalog_path.read_bytes(), "application/json; charset=utf-8")
                    else:
                        self._send_json(200, {"meta": {}, "categorias": {}})
                elif self.path == "/api/glossary":
                    terms = parent.orchestrator.glossary.terms_by_lang if parent.orchestrator else {}
                    self._send_json(200, terms)
                elif self.path == "/events":
                    self.send_response(200)
                    self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                    self.send_header("Cache-Control", "no-cache")
                    self.send_header("Connection", "keep-alive")
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    q: queue.Queue[str] = queue.Queue(maxsize=100)
                    with parent._clients_lock:
                        parent._clients.add(q)
                    try:
                        while True:
                            try:
                                msg = q.get(timeout=10.0)
                                self.wfile.write(f"data: {msg}\n\n".encode("utf-8"))
                                self.wfile.flush()
                            except queue.Empty:
                                self.wfile.write(b": keepalive\n\n")
                                self.wfile.flush()
                    except (BrokenPipeError, ConnectionResetError, OSError):
                        pass
                    finally:
                        with parent._clients_lock:
                            parent._clients.discard(q)
                else:
                    self._send(404, b"Not Found", "text/plain; charset=utf-8")

            def do_POST(self):
                try:
                    length = max(0, int(self.headers.get("Content-Length", "0")))
                except ValueError:
                    self._send_json(400, {"error": "Content-Length inválido"})
                    return
                max_len = parent.shield.max_body_bytes if parent.shield else 262_144
                if length > max_len:
                    self._send_json(413, {"blocked_by": "AtlasFlame-AntiHacker-Shield", "error": "Payload excede limite de segurança."})
                    return
                raw = self.rfile.read(length) if length > 0 else b"{}"

                if parent.shield:
                    client_ip = self.client_address[0] if self.client_address else "127.0.0.1"
                    ok, st, reason = parent.shield.inspect_http_request(client_ip, "POST", self.path, dict(self.headers), raw)
                    if not ok:
                        self._send_json(st, {"blocked_by": "AtlasFlame-AntiHacker-Shield", "error": reason})
                        return

                try:
                    data = json.loads(raw.decode("utf-8"))
                except Exception:
                    self._send_json(400, {"error": "JSON inválido"})
                    return

                if self.path == "/api/translate":
                    if not parent.orchestrator:
                        self._send_json(503, {"error": "Orquestrador AtlasFlame não conectado"})
                        return
                    text = str(data.get("text", "")).strip()
                    if not text:
                        self._send_json(400, {"error": "Campo 'text' vazio"})
                        return
                    src_lang = str(data.get("src_lang", "auto"))
                    tgt_lang = str(data.get("tgt_lang", "pt"))
                    emit_live = bool(data.get("emit_live", True))
                    resp = parent.orchestrator.translate(text, src_lang=src_lang, tgt_lang=tgt_lang)
                    cue_info = None
                    if emit_live:
                        now_ms = int((time.monotonic() - parent._start_time) * 1000)
                        dur_ms = max(1800, min(6000, len(resp.translated_text) * 65))
                        cue = parent.writer.add_cue(now_ms, now_ms + dur_ms, resp.translated_text, text, resp.src_lang)
                        parent.push_event(LiveSubtitleEvent(cue, resp.engine_name, resp.latency_ms, resp.from_cache, quality_score=resp.quality_score))
                        cue_info = {"index": cue.index, "start": ms_to_srt_time(cue.start_ms), "end": ms_to_srt_time(cue.end_ms)}
                    self._send_json(200, {
                        "ai_name": "AtlasFlame",
                        "translated_text": resp.translated_text,
                        "src_lang": resp.src_lang,
                        "tgt_lang": resp.tgt_lang,
                        "engine": resp.engine_name,
                        "latency_ms": round(resp.latency_ms, 2),
                        "from_cache": resp.from_cache,
                        "quality_score": resp.quality_score,
                        "cue": cue_info,
                    })
                elif self.path == "/api/learn":
                    if not parent.orchestrator:
                        self._send_json(503, {"error": "Orquestrador não conectado"})
                        return
                    src = str(data.get("source", "")).strip()
                    tgt = str(data.get("target", "")).strip()
                    if not src or not tgt:
                        self._send_json(400, {"error": "Informe 'source' e 'target'"})
                        return
                    res = parent.orchestrator.learn(src, tgt, src_lang=str(data.get("src_lang", "auto")))
                    self._send_json(200, res)
                elif self.path == "/api/neural/inspect":
                    if not parent.orchestrator or not parent.orchestrator.neural_engine:
                        self._send_json(503, {"error": "AtlasFlameNeuralEngine indisponível"})
                        return
                    src = str(data.get("source", "")).strip()
                    tgt = str(data.get("target", "")).strip()
                    if not src:
                        self._send_json(400, {"error": "Informe 'source'"})
                        return
                    if not tgt:
                        tgt = parent.orchestrator.translate(src).translated_text
                    info = parent.orchestrator.neural_engine.neural_inspect(src, tgt)
                    info["source"] = src
                    info["target"] = tgt
                    self._send_json(200, info)
                elif self.path == "/api/srt":
                    if not parent.orchestrator:
                        self._send_json(503, {"error": "Orquestrador não conectado"})
                        return
                    cues = parse_srt_or_vtt(str(data.get("content", "")))
                    src_lang = str(data.get("src_lang", "auto"))
                    resps = parent.orchestrator.translate_batch_concurrent([(c.text, src_lang) for c in cues])
                    raw_out = [SubtitleCue(i, c.start_ms, c.end_ms, r.translated_text, c.text, r.src_lang) for i, (c, r) in enumerate(zip(cues, resps), 1)]
                    clean, rep = SubtitleQualityController().process(raw_out)
                    self._send_json(200, {
                        "total_cues": len(clean),
                        "qc": {"avg_cps": rep.avg_cps, "overlaps_fixed": rep.overlaps_fixed},
                        "srt": format_srt(clean),
                        "bilingual_srt": format_srt(clean, True),
                        "vtt": format_vtt(clean),
                        "ass": format_ass(clean),
                    })
                elif self.path == "/api/config/profile":
                    if not parent.config_manager:
                        self._send_json(503, {"error": "ConfigManager indisponível"})
                        return
                    try:
                        eff = parent.config_manager.apply_profile(str(data.get("profile", "")).strip())
                        if parent.orchestrator:
                            parent.orchestrator.strategy = eff["engine"].get("strategy", "auto")
                        self._send_json(200, {"ok": True, "active_profile": parent.config_manager.active_profile})
                    except ValueError as exc:
                        self._send_json(400, {"error": str(exc)})
                elif self.path == "/api/vault/connect":
                    if not parent.provider_connector:
                        self._send_json(503, {"error": "ProviderConnector não conectado"})
                        return
                    prov = str(data.get("provider", "")).strip()
                    if not prov:
                        self._send_json(400, {"error": "Informe 'provider' (ollama, gemini, deepseek, deepl, openrouter, openai)"})
                        return
                    try:
                        res_c = parent.provider_connector.connect(
                            provider=prov,
                            api_key=str(data.get("api_key", "")),
                            model=str(data.get("model", "")),
                            base_url=str(data.get("base_url", "")),
                            set_primary=bool(data.get("set_primary", True)),
                        )
                        self._send_json(200, res_c)
                    except Exception as exc:
                        self._send_json(400, {"error": str(exc)})
                elif self.path == "/api/evolution/run":
                    if not parent.daemon:
                        self._send_json(400, {"error": "Inicie em modo daemon ou execute 'atlasflame_cli.py evolve'."})
                        return
                    gens = min(5, max(1, int(data.get("generations", 2))))
                    ep = min(80, max(5, int(data.get("epochs", 20))))
                    res = parent.daemon.trigger_evolution_cycle(generations=gens, epochs_per_gen=ep)
                    self._send_json(200, res)
                elif self.path == "/api/detect":
                    txt = str(data.get("text", "")).strip()
                    det = detect_language_v3(txt)
                    self._send_json(200, {"lang": det.lang, "confidence": det.confidence, "script": det.script, "candidates": det.candidates})
                elif self.path == "/api/entities":
                    if not parent.orchestrator:
                        self._send_json(503, {"error": "Orquestrador não conectado"})
                        return
                    src = str(data.get("source", "")).strip()
                    tgt = str(data.get("target", "")).strip()
                    if not src or not tgt:
                        self._send_json(400, {"error": "Informe 'source' e 'target'"})
                        return
                    rec = parent.orchestrator.entity_tracker.register(
                        source=src,
                        target=tgt,
                        category=str(data.get("category", "character")),
                        src_lang=str(data.get("src_lang", "auto")),
                        aliases=list(data.get("aliases", [])),
                    )
                    self._send_json(200, {"ok": True, "entity": {"source": rec.source, "target": rec.target, "category": rec.category}})
                elif self.path == "/api/book":
                    if not parent.orchestrator:
                        self._send_json(503, {"error": "Orquestrador não conectado"})
                        return
                    content = str(data.get("content", "")).strip()
                    if not content:
                        self._send_json(400, {"error": "Campo 'content' vazio"})
                        return
                    tr_doc, meta = parent.orchestrator.translate_long_document(
                        content,
                        src_lang=str(data.get("src_lang", "auto")),
                        max_chunk_chars=int(data.get("max_chunk_chars", 900)),
                    )
                    self._send_json(200, {"translated_content": tr_doc, **meta})
                elif self.path == "/api/evaluate":
                    hyp = str(data.get("hypothesis", "")).strip()
                    ref = str(data.get("reference", "")).strip()
                    if not hyp or not ref:
                        self._send_json(400, {"error": "Informe 'hypothesis' e 'reference'"})
                        return
                    self._send_json(200, {
                        "bleu": compute_bleu(hyp, ref),
                        "chrfpp": compute_chrfpp(hyp, ref),
                        "ter": compute_ter_lite(hyp, ref),
                    })
                elif self.path == "/api/domain":
                    txt = str(data.get("text", "")).strip()
                    d = classify_domain(txt)
                    self._send_json(200, {"domain": d.domain, "confidence": d.confidence, "recommended_engines": d.recommended_engines})
                elif self.path == "/api/sync":
                    parent.writer.set_sync_offset(int(data.get("offset_ms", 0)))
                    self._send_json(200, {"ok": True, "sync_offset_ms": parent.writer.sync_offset_ms})
                elif self.path == "/api/glossary":
                    if not parent.orchestrator:
                        self._send_json(503, {"error": "Orquestrador não conectado"})
                        return
                    parent.orchestrator.glossary.add_term(
                        str(data.get("lang", "global")),
                        str(data.get("source", "")).strip(),
                        str(data.get("target", "")).strip(),
                        persist=bool(data.get("persist", False)),
                    )
                    self._send_json(200, {"ok": True})
                else:
                    self._send_json(404, {"error": "Endpoint não encontrado"})

        self._server = ThreadingHTTPServer((self.host, self.port), Handler)
        if self.tls_cert_path and self.tls_key_path and self.tls_cert_path.exists() and self.tls_key_path.exists():
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ctx.minimum_version = ssl.TLSVersion.TLSv1_2
            ctx.load_cert_chain(certfile=str(self.tls_cert_path), keyfile=str(self.tls_key_path))
            self._server.socket = ctx.wrap_socket(self._server.socket, server_side=True)
        actual_port = self._server.server_address[1]
        self._thread = threading.Thread(target=self._server.serve_forever, name="AtlasFlameWeb", daemon=True)
        self._thread.start()
        return actual_port

    def stop(self) -> None:
        if self._server:
            self._server.shutdown()
            self._server.server_close()
            self._server = None
