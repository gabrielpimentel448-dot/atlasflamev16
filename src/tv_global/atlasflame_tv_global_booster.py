#!/usr/bin/env python3
"""Private-network Android TV caption booster (HTTP :8768, ADB settings only)."""
from __future__ import annotations

import argparse
import hmac
import ipaddress
import json
import os
import re
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlsplit


def _is_loopback_host(host: str) -> bool:
    return host in {"127.0.0.1", "::1", "localhost"}


def validate_server_config(host: str, port: int) -> None:
    if not 1 <= port <= 65535:
        raise SystemExit("porta HTTP inválida")
    if not _is_loopback_host(host):
        token = os.getenv("ATLAS_ACCESS_TOKEN", "")
        if len(token) < 24 or not token.isascii():
            raise SystemExit("ATLAS_ACCESS_TOKEN com pelo menos 24 caracteres é obrigatório fora do loopback")
        origin = os.getenv("ATLAS_ALLOWED_ORIGIN", "")
        parsed = urlsplit(origin)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.path or parsed.query or parsed.fragment:
            raise SystemExit("ATLAS_ALLOWED_ORIGIN deve ser uma origem HTTP(S) exata")


def _client_is_private(address: str) -> bool:
    try:
        ip = ipaddress.ip_address(address.split("%", 1)[0])
    except ValueError:
        return False
    return ip.is_loopback or ip.is_private


def run_adb(adb_addr: str, *args: str) -> tuple[bool, str]:
    command = ["adb"] + (["-s", adb_addr] if adb_addr else []) + list(args)
    try:
        process = subprocess.run(command, capture_output=True, text=True, timeout=5, check=False)
        return process.returncode == 0, (process.stdout or process.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)


def enable_tv_captions(adb_addr: str, locale: str = "pt-BR") -> dict[str, Any]:
    if not re.fullmatch(r"[a-zA-Z]{2,3}(?:[-_][a-zA-Z0-9]{2,8})?", locale):
        raise ValueError("locale inválido")
    settings = {
        "accessibility_captioning_enabled": "1",
        "accessibility_captioning_locale": locale.replace("-", "_"),
        "accessibility_captioning_font_scale": "1.15",
    }
    results = {
        name: run_adb(adb_addr, "shell", "settings", "put", "secure", name, value)[0]
        for name, value in settings.items()
    }
    return {"all_ok": all(results.values()), "settings": results}


def create_handler(adb_addr: str) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def _json(self, code: int, data: dict[str, Any]) -> None:
            body = b"" if code == 204 else json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Atlas-Key")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Vary", "Origin")
            self.send_header("Content-Length", str(len(body)))
            origin = self.headers.get("Origin", "")
            allowed = os.getenv("ATLAS_ALLOWED_ORIGIN", "")
            if origin and allowed and hmac.compare_digest(origin, allowed):
                self.send_header("Access-Control-Allow-Origin", allowed)
            self.end_headers()
            if body:
                self.wfile.write(body)

        def _authorize(self) -> bool:
            bind_host = os.getenv("ATLAS_BOOSTER_HOST", "127.0.0.1")
            if not _is_loopback_host(bind_host) and not _client_is_private(self.client_address[0]):
                self._json(403, {"ok": False, "error": "acesso fora da rede local"})
                return False
            token = os.getenv("ATLAS_ACCESS_TOKEN", "")
            supplied = self.headers.get("X-Atlas-Key", "")
            if token and not hmac.compare_digest(supplied.encode(), token.encode()):
                self._json(401, {"ok": False, "error": "não autorizado"})
                return False
            if not token and not _is_loopback_host(bind_host):
                self._json(401, {"ok": False, "error": "token obrigatório"})
                return False
            origin = self.headers.get("Origin", "")
            allowed = os.getenv("ATLAS_ALLOWED_ORIGIN", "")
            if origin and allowed and not hmac.compare_digest(origin, allowed):
                self._json(403, {"ok": False, "error": "origin não permitido"})
                return False
            return True

        def _read_json(self) -> dict[str, Any] | None:
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._json(400, {"ok": False, "error": "Content-Length inválido"})
                return None
            if length < 0 or length > 1_048_576:
                self._json(413, {"ok": False, "error": "payload excede o limite"})
                return None
            try:
                data = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._json(400, {"ok": False, "error": "JSON inválido"})
                return None
            if not isinstance(data, dict):
                self._json(400, {"ok": False, "error": "corpo deve ser um objeto JSON"})
                return None
            return data

        def do_OPTIONS(self) -> None:
            bind_host = os.getenv("ATLAS_BOOSTER_HOST", "127.0.0.1")
            if not _is_loopback_host(bind_host) and not _client_is_private(self.client_address[0]):
                self._json(403, {"ok": False, "error": "acesso fora da rede local"})
                return
            origin = self.headers.get("Origin", "")
            allowed = os.getenv("ATLAS_ALLOWED_ORIGIN", "")
            if origin and (not allowed or not hmac.compare_digest(origin, allowed)):
                self._json(403, {"ok": False, "error": "origin não permitido"})
                return
            self._json(204, {})

        def do_GET(self) -> None:
            if not self._authorize():
                return
            if self.path == "/status":
                self._json(200, {
                    "ok": True,
                    "service": "atlasflame_tv_global_booster",
                    "adb_target": adb_addr or os.getenv("ATLAS_TV_ADB", "default"),
                })
            else:
                self._json(404, {"ok": False, "error": "not_found"})

        def do_POST(self) -> None:
            if not self._authorize():
                return
            data = self._read_json()
            if data is None:
                return
            if self.path == "/tv/native/enable":
                try:
                    result = enable_tv_captions(
                        adb_addr or os.getenv("ATLAS_TV_ADB", ""),
                        str(data.get("locale", "pt-BR")),
                    )
                except ValueError as exc:
                    self._json(400, {"ok": False, "error": str(exc)})
                    return
                self._json(200 if result["all_ok"] else 502, {"ok": result["all_ok"], **result})
            elif self.path == "/boost":
                text = data.get("text", "")
                if not isinstance(text, str) or not text.strip() or len(text) > 4000:
                    self._json(400, {"ok": False, "error": "text deve conter de 1 a 4000 caracteres"})
                    return
                package = data.get("package", "")
                if not isinstance(package, str) or len(package) > 255:
                    self._json(400, {"ok": False, "error": "package inválido"})
                    return
                self._json(200, {
                    "ok": True,
                    "boosted_text": text.strip(),
                    "package": package,
                })
            else:
                self._json(404, {"ok": False, "error": "not_found"})

        def log_message(self, fmt: str, *args: Any) -> None:
            return

    return Handler


def serve(host: str | None = None, port: int | None = None, adb_addr: str = "") -> None:
    bind_host = host or os.getenv("ATLAS_BOOSTER_HOST", "127.0.0.1")
    bind_port = port or int(os.getenv("ATLAS_BOOSTER_PORT", "8768"))
    validate_server_config(bind_host, bind_port)
    server = ThreadingHTTPServer((bind_host, bind_port), create_handler(adb_addr))
    print(f"Atlas TV booster ouvindo em {bind_host}:{bind_port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--host")
    parser.add_argument("--port", type=int)
    parser.add_argument("--adb", default="")
    args = parser.parse_args()
    if args.serve:
        serve(args.host, args.port, args.adb)
