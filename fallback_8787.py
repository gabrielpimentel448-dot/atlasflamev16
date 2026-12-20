import json, os, socket, subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

KEYMAP = {
    "up": "19", "down": "20", "left": "21", "right": "22",
    "ok": "23", "enter": "66", "back": "4", "home": "3",
    "play_pause": "85", "vol_up": "24", "vol_down": "25", "mute": "164",
}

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
    res = subprocess.run(
        ["adb", "-s", tv_target, "shell", "input", "keyevent", code],
        capture_output=True, text=True, timeout=3,
    )
    return res.returncode == 0

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Atlas-Key")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._send(204, {})

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"ok": True, "modo": "fallback_stdlib_8787"})
        else:
            self._send(404, {"ok": False, "detail": "not found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        data = json.loads(raw or "{}")
        if self.path == "/v1/controle/adb":
            acao = str(data.get("acao", "")).strip().lower()
            if acao not in KEYMAP:
                self._send(400, {"ok": False, "detail": f"Acao invalida: {acao}"})
                return
            alvo = (data.get("tv_target") or os.getenv("ATLAS_TV_ADB", "192.168.0.50:5555")).strip()
            send_udp(acao)
            adb_ok = send_adb_key(acao, alvo)
            self._send(200, {"ok": True, "acao": acao, "adb_ok": adb_ok, "fallback": "udp_enviado", "tv_target": alvo})
        else:
            self._send(404, {"ok": False, "detail": "not found"})

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8787), Handler).serve_forever()
