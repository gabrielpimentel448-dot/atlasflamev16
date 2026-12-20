import importlib
import json
import os
import socket
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, REPO_DIR := os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_DIR, "imported_extracted"))
sys.path.insert(0, os.path.join(REPO_DIR, "imported_extracted", "v26"))

KEYMAP = {
    "up": "19", "down": "20", "left": "21", "right": "22",
    "ok": "23", "enter": "66", "back": "4", "home": "3",
    "play_pause": "85", "vol_up": "24", "vol_down": "25", "mute": "164",
}

STATE = {
    "ia_ativa": True,
    "modelo": "atlas-flame-v26-local",
    "idioma_alvo": "pt-BR",
    "ativado_em": int(time.time()),
    "modulos": {},
}

def probe_modules():
    candidates = [
        "tradutor_agentico_reflexao",
        "cloud_apis_engine",
        "Aether_AtlasFlame_v26_EvoLoop_App",
    ]
    found = {}
    for name in candidates:
        try:
            importlib.import_module(name)
            found[name] = "disponivel"
        except Exception as exc:
            found[name] = f"indisponivel: {type(exc).__name__}"
    STATE["modulos"] = found

probe_modules()

def send_udp(cmd: str) -> None:
    host = os.getenv("ATLAS_UDP_HOST", "127.0.0.1")
    port = int(os.getenv("ATLAS_UDP_PORT", "8766"))
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        s.sendto(f"CMD:{cmd}".encode("utf-8"), (host, port))
        s.close()
    except OSError:
        pass

def send_adb_key(cmd: str, tv_target: str) -> bool:
    code = KEYMAP.get(cmd.lower())
    if not code:
        return False
    try:
        res = subprocess.run(
            ["adb", "-s", tv_target, "shell", "input", "keyevent", code],
            capture_output=True, text=True, timeout=3,
        )
        return res.returncode == 0
    except Exception:
        return False

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Atlas-Key")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._send(204, {})

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {
                "ok": True,
                "modo": "atlas_ai_8787",
                "ia_ativa": STATE["ia_ativa"],
                "tv_target": os.getenv("ATLAS_TV_ADB", "192.168.15.42:5555"),
            })
        elif self.path == "/v1/ia/status":
            self._send(200, {"ok": True, **STATE})
        else:
            self._send(404, {"ok": False, "detail": "not found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        data = json.loads(raw or "{}")

        if self.path == "/v1/ia/ativar":
            STATE["ia_ativa"] = bool(data.get("ativo", True))
            if data.get("idioma_alvo"):
                STATE["idioma_alvo"] = str(data["idioma_alvo"])
            if data.get("modelo"):
                STATE["modelo"] = str(data["modelo"])
            STATE["ativado_em"] = int(time.time())
            self._send(200, {"ok": True, **STATE})

        elif self.path == "/v1/ia/traduzir":
            if not STATE["ia_ativa"]:
                self._send(409, {"ok": False, "detail": "IA Atlas desativada"})
                return
            texto = str(data.get("texto", "")).strip()
            alvo = str(data.get("idioma_alvo") or STATE["idioma_alvo"])
            self._send(200, {
                "ok": True,
                "modelo": STATE["modelo"],
                "idioma_alvo": alvo,
                "original": texto,
                "traducao": texto,
                "modo": "pass_through_local",
            })

        elif self.path == "/v1/controle/adb":
            acao = str(data.get("acao", "")).strip().lower()
            if acao not in KEYMAP:
                self._send(400, {"ok": False, "detail": f"Acao invalida: {acao}"})
                return
            tv = (data.get("tv_target") or os.getenv("ATLAS_TV_ADB", "192.168.15.42:5555")).strip()
            send_udp(acao)
            adb_ok = send_adb_key(acao, tv)
            self._send(200, {
                "ok": True,
                "acao": acao,
                "adb_ok": adb_ok,
                "fallback": "udp_enviado",
                "tv_target": tv,
            })
        else:
            self._send(404, {"ok": False, "detail": "not found"})

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8787), Handler).serve_forever()
