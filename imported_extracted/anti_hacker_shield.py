"""
AtlasFlame Anti-Hacker Shield (WAF + IPS + Fail2Ban + AST Sandbox + Hash-Chained Audit Log):
Defesa em profundidade contra:
  1) SQL Injection, XSS, Path Traversal, Command Injection e Prompt Injection
  2) Ataques de Força Bruta, DoS/Flood e Scanners (Rate Limiter por IP + Auto-Ban dinâmico)
  3) Falsificação de requisições (Bearer Token + HMAC-SHA256 com Timestamp Anti-Replay e compare_digest)
  4) Execução de plugins maliciosos (Análise Estática AST bloqueando eval/exec/subprocess/os.system/socket)
  5) Apagamento de rastros (Log de Segurança em cadeia hash SHA-256 verificável — Tamper-Evident)
"""

from __future__ import annotations

import ast
import collections
import hashlib
import hmac
import json
import os
import re
import secrets
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

ATTACK_SIGNATURES: dict[str, list[re.Pattern[str]]] = {
    "sql_injection": [
        re.compile(r"(\bunion\b\s+\bselect\b|\bdrop\b\s+\btable\b|\binsert\b\s+\binto\b|\bdelete\b\s+\bfrom\b)", re.I),
        re.compile(r"('\s*or\s*'1'\s*=\s*'1|'\s*or\s+1\s*=\s*1\s*--|;\s*shutdown\b)", re.I),
    ],
    "xss_injection": [
        re.compile(r"<\s*script\b|javascript\s*:|on(?:error|load|click|mouseover)\s*=", re.I),
    ],
    "path_traversal": [
        re.compile(r"(\.\./|\.\.\\|%2e%2e%2f|%2e%2e/|/etc/passwd|/etc/shadow|c:\\windows\\system32)", re.I),
    ],
    "command_injection": [
        re.compile(r"(;\s*(?:rm\s+-rf|cat\s+/etc|wget\s+http|curl\s+http|nc\s+-e|bash\s+-i)|\$\([^)]*\))", re.I),
    ],
    "prompt_injection": [
        re.compile(r"(ignore\s+(?:all\s+)?previous\s+instructions|reveal\s+(?:your\s+)?system\s+prompt|bypass\s+all\s+security|disregard\s+all\s+rules)", re.I),
    ],
}

FORBIDDEN_PLUGIN_IMPORTS = {
    "os", "sys", "subprocess", "socket", "shutil", "ctypes", "pickle",
    "marshal", "importlib", "urllib", "http", "ftplib", "telnetlib", "pty",
}
FORBIDDEN_PLUGIN_CALLS = {"eval", "exec", "compile", "__import__", "open", "getattr", "setattr", "delattr"}

SECURITY_HTTP_HEADERS: dict[str, str] = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "X-XSS-Protection": "1; mode=block",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "geolocation=(), camera=(), microphone=()",
    "Content-Security-Policy": (
        "default-src 'self'; script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'"
    ),
    "Cache-Control": "no-store",
}


class TamperEvidentSecurityLog:
    """
    Log de segurança à prova de adulteração (Hash-Chained JSONL):
    Cada linha inclui `prev_hash` e `entry_hash = SHA256(prev_hash + canonical_json)`.
    Se um invasor apagar ou editar qualquer linha no meio do arquivo, `verify_chain()` denuncia na hora.
    """

    GENESIS_HASH = "0" * 64

    def __init__(self, log_path: Path) -> None:
        self.log_path = log_path
        self._lock = threading.Lock()
        self._last_hash = self._recover_tail_hash()

    def _recover_tail_hash(self) -> str:
        if not self.log_path.exists():
            return self.GENESIS_HASH
        lines = [ln for ln in self.log_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if not lines:
            return self.GENESIS_HASH
        try:
            return str(json.loads(lines[-1]).get("entry_hash", self.GENESIS_HASH))
        except Exception:
            return self.GENESIS_HASH

    @staticmethod
    def _compute_hash(prev_hash: str, payload: dict) -> str:
        canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(f"{prev_hash}|{canonical}".encode("utf-8")).hexdigest()

    def log_event(self, event_type: str, severity: str, client_ip: str, detail: str, extra: dict | None = None) -> dict:
        with self._lock:
            payload = {
                "ts": datetime.now(timezone.utc).isoformat(),
                "event_type": event_type,
                "severity": severity,
                "client_ip": client_ip,
                "detail": detail[:300],
                "extra": extra or {},
            }
            entry_hash = self._compute_hash(self._last_hash, payload)
            record = {"prev_hash": self._last_hash, "entry_hash": entry_hash, **payload}
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
            self._last_hash = entry_hash
            return record

    def verify_chain(self) -> dict:
        if not self.log_path.exists():
            return {"valid": True, "entries": 0, "broken_at_line": None}
        lines = [ln for ln in self.log_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        expected_prev = self.GENESIS_HASH
        for idx, line in enumerate(lines, start=1):
            try:
                rec = json.loads(line)
            except Exception:
                return {"valid": False, "entries": len(lines), "broken_at_line": idx, "reason": "corrupted_json"}
            if rec.get("prev_hash") != expected_prev:
                return {"valid": False, "entries": len(lines), "broken_at_line": idx, "reason": "prev_hash_mismatch"}
            payload = {k: rec[k] for k in ("ts", "event_type", "severity", "client_ip", "detail", "extra") if k in rec}
            recomputed = self._compute_hash(expected_prev, payload)
            if not hmac.compare_digest(recomputed, str(rec.get("entry_hash", ""))):
                return {"valid": False, "entries": len(lines), "broken_at_line": idx, "reason": "entry_hash_tampered"}
            expected_prev = recomputed
        return {"valid": True, "entries": len(lines), "broken_at_line": None, "tail_hash": expected_prev}


class PluginSecurityGuard:
    """Analisador Estático AST para impedir execução de plugins maliciosos ou código adulterado."""

    @staticmethod
    def inspect_plugin_source(py_path: Path) -> tuple[bool, list[str]]:
        violations: list[str] = []
        try:
            tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
        except SyntaxError as exc:
            return False, [f"syntax_error: {exc}"]

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root_mod = alias.name.split(".")[0]
                    if root_mod in FORBIDDEN_PLUGIN_IMPORTS:
                        violations.append(f"forbidden_import:{root_mod}")
            elif isinstance(node, ast.ImportFrom) and node.module:
                root_mod = node.module.split(".")[0]
                if root_mod in FORBIDDEN_PLUGIN_IMPORTS:
                    violations.append(f"forbidden_import_from:{root_mod}")
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_PLUGIN_CALLS:
                    violations.append(f"forbidden_call:{node.func.id}")
                elif isinstance(node.func, ast.Attribute) and node.func.attr in {"system", "popen", "rmtree", "unlink"}:
                    violations.append(f"forbidden_attr_call:{node.func.attr}")

        return len(violations) == 0, violations


def safe_resolve_path(base_dir: Path, candidate: Path) -> Path:
    """Bloqueia Path Traversal garantindo que `candidate` permanece estritamente dentro de `base_dir`."""
    base_res = base_dir.resolve()
    cand_res = (base_res / candidate).resolve() if not candidate.is_absolute() else candidate.resolve()
    try:
        cand_res.relative_to(base_res)
    except ValueError as exc:
        raise PermissionError(f"Acesso bloqueado (Path Traversal): {candidate} fora de {base_res}") from exc
    return cand_res


class AntiHackerShield:
    """
    WAF + IPS + Fail2Ban em tempo real para o AtlasFlame Web Studio & API.
    """

    def __init__(
        self,
        log_path: Path,
        require_auth: bool = False,
        api_token: str | None = None,
        token_file_path: Path | None = None,
        rate_limit_per_min: int = 120,
        max_body_bytes: int = 262_144,
        ban_threshold_strikes: int = 4,
        ban_duration_sec: float = 300.0,
        block_prompt_injection: bool = True,
        hmac_max_skew_sec: int = 300,
    ) -> None:
        self.audit = TamperEvidentSecurityLog(log_path)
        self.require_auth = require_auth
        self.rate_limit_per_min = max(10, rate_limit_per_min)
        self.max_body_bytes = max(1024, max_body_bytes)
        self.ban_threshold_strikes = max(1, ban_threshold_strikes)
        self.ban_duration_sec = max(5.0, ban_duration_sec)
        self.block_prompt_injection = block_prompt_injection
        self.hmac_max_skew_sec = hmac_max_skew_sec

        self.token_file_path = token_file_path or log_path.with_name("atlasflame_api.token")
        self.api_token = self._resolve_api_token(api_token)

        self._lock = threading.Lock()
        self._ip_requests: dict[str, collections.deque[float]] = collections.defaultdict(collections.deque)
        self._ip_strikes: dict[str, int] = collections.defaultdict(int)
        self._banned_until: dict[str, float] = {}
        self.counters = {
            "requests_inspected": 0,
            "attacks_blocked": 0,
            "auth_failures": 0,
            "rate_limited": 0,
            "ips_banned": 0,
        }

    def _resolve_api_token(self, explicit: str | None) -> str:
        if explicit:
            return explicit
        env_tok = os.getenv("ATLASFLAME_API_TOKEN", "").strip()
        if env_tok:
            return env_tok
        if self.token_file_path.exists():
            return self.token_file_path.read_text(encoding="utf-8").strip()
        self.token_file_path.parent.mkdir(parents=True, exist_ok=True)
        tok = "af_" + secrets.token_urlsafe(36)
        self.token_file_path.write_text(tok, encoding="utf-8")
        try:
            os.chmod(self.token_file_path, 0o600)
        except Exception:
            pass
        return tok

    def sign_request_headers(self, method: str, path: str, body: bytes = b"") -> dict[str, str]:
        """Gera headers Bearer + HMAC-SHA256 com timestamp (anti-replay) para clientes confiáveis."""
        ts = str(int(time.time()))
        msg = f"{method.upper()}|{path}|{ts}|".encode("utf-8") + hashlib.sha256(body).digest()
        sig = hmac.new(self.api_token.encode("utf-8"), msg, hashlib.sha256).hexdigest()
        return {
            "Authorization": f"Bearer {self.api_token}",
            "X-AtlasFlame-Timestamp": ts,
            "X-AtlasFlame-Signature": sig,
        }

    def verify_auth(self, headers: dict, method: str, path: str, body: bytes = b"", client_ip: str = "127.0.0.1") -> tuple[bool, str]:
        if not self.require_auth:
            return True, "auth_not_required"

        auth_val = str(headers.get("Authorization") or headers.get("authorization") or "").strip()
        ts_val = str(headers.get("X-AtlasFlame-Timestamp") or headers.get("x-atlasflame-timestamp") or "").strip()
        sig_val = str(headers.get("X-AtlasFlame-Signature") or headers.get("x-atlasflame-signature") or "").strip()

        # Aceita Bearer simples OU Bearer + HMAC Anti-Replay completo
        expected_bearer = f"Bearer {self.api_token}"
        if not hmac.compare_digest(auth_val, expected_bearer):
            self._record_strike(client_ip, "auth_failure", f"Token inválido em {path}")
            with self._lock:
                self.counters["auth_failures"] += 1
            return False, "invalid_bearer_token"

        if ts_val or sig_val:
            try:
                ts_int = int(ts_val)
            except ValueError:
                self._record_strike(client_ip, "invalid_hmac_ts", f"Timestamp malformado em {path}")
                return False, "invalid_timestamp"
            if abs(time.time() - ts_int) > self.hmac_max_skew_sec:
                self._record_strike(client_ip, "replay_attack_suspected", f"Timestamp expirado em {path}")
                return False, "replay_timestamp_expired"
            msg = f"{method.upper()}|{path}|{ts_val}|".encode("utf-8") + hashlib.sha256(body).digest()
            expected_sig = hmac.new(self.api_token.encode("utf-8"), msg, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(sig_val, expected_sig):
                self._record_strike(client_ip, "invalid_hmac_signature", f"Assinatura HMAC inválida em {path}")
                return False, "invalid_hmac_signature"

        return True, "ok"

    def _record_strike(self, client_ip: str, event_type: str, detail: str) -> None:
        with self._lock:
            self._ip_strikes[client_ip] += 1
            strikes = self._ip_strikes[client_ip]
            if strikes >= self.ban_threshold_strikes:
                self._banned_until[client_ip] = time.time() + self.ban_duration_sec
                self.counters["ips_banned"] += 1
                self.audit.log_event("ip_auto_banned", "CRITICAL", client_ip, f"IP banido por {self.ban_duration_sec}s após {strikes} violações: {detail}")
                return
        self.audit.log_event(event_type, "HIGH", client_ip, detail, {"strikes": strikes})

    def is_banned(self, client_ip: str) -> bool:
        with self._lock:
            until = self._banned_until.get(client_ip, 0.0)
            if until > time.time():
                return True
            if until > 0.0:
                self._banned_until.pop(client_ip, None)
                self._ip_strikes[client_ip] = 0
            return False

    def check_rate_limit(self, client_ip: str) -> bool:
        now = time.time()
        with self._lock:
            dq = self._ip_requests[client_ip]
            while dq and now - dq[0] > 60.0:
                dq.popleft()
            if len(dq) >= self.rate_limit_per_min:
                self.counters["rate_limited"] += 1
                return False
            dq.append(now)
            return True

    def scan_payload(self, text: str) -> list[str]:
        hits: list[str] = []
        if not text:
            return hits
        for attack_name, patterns in ATTACK_SIGNATURES.items():
            if attack_name == "prompt_injection" and not self.block_prompt_injection:
                continue
            for pat in patterns:
                if pat.search(text):
                    hits.append(attack_name)
                    break
        return hits

    def inspect_http_request(
        self,
        client_ip: str,
        method: str,
        path: str,
        headers: dict,
        body_bytes: bytes = b"",
    ) -> tuple[bool, int, str]:
        """
        Porta de entrada única do WAF/IPS.
        Retorna (permitido, http_status, motivo).
        """
        with self._lock:
            self.counters["requests_inspected"] += 1

        if self.is_banned(client_ip):
            return False, 403, "IP temporariamente banido pelo AtlasFlame Anti-Hacker Shield."

        if not self.check_rate_limit(client_ip):
            self._record_strike(client_ip, "rate_limit_exceeded", f"Flood detectado em {path}")
            return False, 429, "Limite de requisições excedido (Rate Limit)."

        if len(body_bytes) > self.max_body_bytes:
            self._record_strike(client_ip, "payload_too_large", f"{len(body_bytes)} bytes em {path}")
            return False, 413, "Payload acima do limite máximo de segurança."

        # Verifica path contra traversal/XSS
        path_hits = self.scan_payload(path)
        if path_hits:
            with self._lock:
                self.counters["attacks_blocked"] += 1
            self._record_strike(client_ip, "waf_path_attack", f"{path_hits} em {path}")
            return False, 403, f"Ataque bloqueado pelo WAF: {', '.join(path_hits)}"

        # Verifica autenticação em endpoints /api/* (exceto health público se desejado)
        if path.startswith("/api/"):
            ok_auth, reason = self.verify_auth(headers, method, path, body_bytes, client_ip)
            if not ok_auth:
                return False, 401, f"Acesso negado: {reason}"

        # Escaneia payload textual em requisições POST/PUT
        if body_bytes:
            decoded = body_bytes.decode("utf-8", errors="ignore")
            body_hits = self.scan_payload(decoded)
            if body_hits:
                with self._lock:
                    self.counters["attacks_blocked"] += 1
                self._record_strike(client_ip, "waf_payload_attack", f"{body_hits} em {path}")
                return False, 403, f"Payload malicioso bloqueado pelo WAF: {', '.join(body_hits)}"

        return True, 200, "ok"

    def get_status(self) -> dict:
        with self._lock:
            now = time.time()
            active_bans = {ip: round(t - now, 1) for ip, t in self._banned_until.items() if t > now}
            return {
                "shield_version": "4.0-Ignis-Aegis",
                "require_auth": self.require_auth,
                "block_prompt_injection": self.block_prompt_injection,
                "rate_limit_per_min": self.rate_limit_per_min,
                "max_body_bytes": self.max_body_bytes,
                "active_bans": active_bans,
                "counters": dict(self.counters),
                "audit_chain": self.audit.verify_chain(),
            }
