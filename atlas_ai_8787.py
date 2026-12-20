import hmac
import ipaddress
import json
import os
import socket
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

KEYMAP = {
    "up": "19", "down": "20", "left": "21", "right": "22",
    "ok": "23", "enter": "66", "back": "4", "home": "3",
    "play_pause": "85", "vol_up": "24", "vol_down": "25", "mute": "164",
}

STATE = {
    "ia_ativa": True,
    "modelo": os.getenv("ATLAS_AI_MODEL", "gpt-4o-mini"),
    "idioma_alvo": "pt-BR",
    "ativado_em": int(time.time()),
    "modulos": {"http": "stdlib"},
}

def send_udp(cmd: str) -> bool:
    host = os.getenv("ATLAS_UDP_HOST", "192.168.15.42")
    port = int(os.getenv("ATLAS_UDP_PORT", "8766"))
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(0.5)
            return sock.sendto(f"CMD:{cmd}".encode("utf-8"), (host, port)) > 0
    except OSError:
        return False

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

def translate_with_provider(text: str, target_language: str) -> str:
    api_key = os.getenv("ATLAS_AI_API_KEY")
    if not api_key:
        raise RuntimeError("ATLAS_AI_API_KEY não configurada")

    endpoint = os.getenv(
        "ATLAS_AI_API_URL",
        "https://api.openai.com/v1/chat/completions",
    )
    model = os.getenv("ATLAS_AI_MODEL", "gpt-4o-mini")
    body = json.dumps({
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Translate the user's text into "
                    f"{target_language}. Return only the translation."
                ),
            },
            {"role": "user", "content": text},
        ],
        "temperature": 0.2,
    }).encode("utf-8")
    request = urllib.request.Request(
        endpoint,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError("Falha ao consultar o provedor de tradução") from exc

    try:
        translated = result["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError, AttributeError) as exc:
        raise RuntimeError("Resposta inválida do provedor de tradução") from exc
    if not translated:
        raise RuntimeError("O provedor retornou uma tradução vazia")
    return translated

def bind_host() -> str:
    return os.getenv("ATLAS_BIND_HOST", "127.0.0.1")

def constant_time_equal(left: str, right: str) -> bool:
    return hmac.compare_digest(left.encode("utf-8"), right.encode("utf-8"))

def validate_server_config() -> None:
    host = bind_host()
    token = os.getenv("ATLAS_ACCESS_TOKEN", "")
    is_loopback_bind = host in {"127.0.0.1", "::1", "localhost"}
    if not is_loopback_bind:
        if len(token) < 24 or not token.isascii():
            raise SystemExit(
                "ATLAS_ACCESS_TOKEN precisa ter ao menos 24 caracteres "
                "para expor o servidor fora do loopback"
            )
        if not os.getenv("ATLAS_ALLOWED_ORIGIN"):
            raise SystemExit(
                "ATLAS_ALLOWED_ORIGIN deve ser configurada para expor o servidor à LAN"
            )
    origin = os.getenv("ATLAS_ALLOWED_ORIGIN", "")
    if origin:
        parsed_origin = urllib.parse.urlsplit(origin)
        if parsed_origin.scheme not in {"http", "https"} or not parsed_origin.hostname:
            raise SystemExit("ATLAS_ALLOWED_ORIGIN deve ser uma origem HTTP(S) válida")
        if parsed_origin.path or parsed_origin.query or parsed_origin.fragment:
            raise SystemExit("ATLAS_ALLOWED_ORIGIN não pode conter caminho ou parâmetros")

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = b"" if code == 204 else json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Atlas-Key")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Vary", "Origin")
        origin = self.headers.get("Origin")
        allowed_origin = os.getenv("ATLAS_ALLOWED_ORIGIN", "")
        if origin and allowed_origin and constant_time_equal(origin, allowed_origin):
            self.send_header("Access-Control-Allow-Origin", allowed_origin)
        if code != 204:
            self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if code != 204:
            self.wfile.write(body)

    def do_OPTIONS(self):
        if not self._is_local_network_client():
            self._send(403, {"ok": False, "detail": "acesso fora da rede local"})
            return
        origin = self.headers.get("Origin")
        allowed_origin = os.getenv("ATLAS_ALLOWED_ORIGIN", "")
        if origin and (not allowed_origin or not constant_time_equal(origin, allowed_origin)):
            self._send(403, {"ok": False, "detail": "origin não permitido"})
            return
        self._send(204, {})

    def _authorized(self):
        token = os.getenv("ATLAS_ACCESS_TOKEN", "")
        if not token:
            return bind_host() in {"127.0.0.1", "::1", "localhost"}
        supplied = self.headers.get("X-Atlas-Key", "")
        return constant_time_equal(supplied, token)

    def _is_local_network_client(self):
        if bind_host() in {"127.0.0.1", "::1", "localhost"}:
            return True
        try:
            address = ipaddress.ip_address(self.client_address[0].split("%", 1)[0])
        except ValueError:
            return False
        return address.is_loopback or address.is_private

    def _read_json(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send(400, {"ok": False, "detail": "Content-Length inválido"})
            return None
        if length < 0 or length > 1_048_576:
            self._send(413, {"ok": False, "detail": "payload excede o limite"})
            return None
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send(400, {"ok": False, "detail": "JSON inválido"})
            return None
        if not isinstance(data, dict):
            self._send(400, {"ok": False, "detail": "o corpo deve ser um objeto JSON"})
            return None
        return data

    def do_GET(self):
        if not self._is_local_network_client():
            self._send(403, {"ok": False, "detail": "acesso fora da rede local"})
            return
        if not self._authorized():
            self._send(401, {"ok": False, "detail": "não autorizado"})
            return
        if self.path == "/health":
            self._send(200, {"ok": True, "modo": "atlas_ai_8787"})
        elif self.path == "/v1/ia/status":
            self._send(200, {"ok": True, **STATE})
        else:
            self._send(404, {"ok": False, "detail": "not found"})

    def do_POST(self):
        if not self._is_local_network_client():
            self._send(403, {"ok": False, "detail": "acesso fora da rede local"})
            return
        if not self._authorized():
            self._send(401, {"ok": False, "detail": "não autorizado"})
            return
        data = self._read_json()
        if data is None:
            return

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
            if not texto:
                self._send(400, {"ok": False, "detail": "texto não pode ficar vazio"})
                return
            try:
                traducao = translate_with_provider(texto, alvo)
            except RuntimeError as exc:
                status = 503 if "não configurada" in str(exc) else 502
                self._send(status, {"ok": False, "detail": str(exc)})
                return
            self._send(200, {
                "ok": True,
                "modelo": os.getenv("ATLAS_AI_MODEL", STATE["modelo"]),
                "idioma_alvo": alvo,
                "original": texto,
                "traducao": traducao,
                "modo": "provider",
            })

        elif self.path == "/v1/controle/adb":
            acao = str(data.get("acao", "")).strip().lower()
            if acao not in KEYMAP:
                self._send(400, {"ok": False, "detail": f"Acao invalida: {acao}"})
                return
            tv = (data.get("tv_target") or os.getenv("ATLAS_TV_ADB", "192.168.15.42:5555")).strip()
            udp_sent = send_udp(acao)
            adb_ok = send_adb_key(acao, tv)
            self._send(200 if adb_ok else 502, {
                "ok": adb_ok,
                "acao": acao,
                "adb_ok": adb_ok,
                "udp_sent": udp_sent,
                "tv_target": tv,
            })
        else:
            self._send(404, {"ok": False, "detail": "not found"})

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    validate_server_config()
    ThreadingHTTPServer((bind_host(), int(os.getenv("ATLAS_API_PORT", "8787"))), Handler).serve_forever()
