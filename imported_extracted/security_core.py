"""
CyberShield Security Core v5.0
- Criptografia ponta-a-ponta AES-256-GCM (compativel bit-a-bit com CryptoEngine.kt na TV Philco)
- Autenticacao mutua HMAC-SHA256 com controle Anti-Replay (nonces + janela de 45s)
- Firewall LAN (RFC1918) + Rate Limiter + Auto-Ban Anti-Brute-Force
- Cofre Cifrado (vault.enc) usando PBKDF2-HMAC-SHA256 (310.000 iteracoes) + AES-256-GCM
- Log de Auditoria Encadeado por SHA-256 (detecta adulteracao de logs)
"""

import base64
import collections
import hashlib
import hmac
import ipaddress
import json
import os
import secrets
import time
from pathlib import Path

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    HAS_CRYPTOGRAPHY = True
except ImportError:
    AESGCM = None
    HAS_CRYPTOGRAPHY = False

BINARY_MAGIC = b"E5GM"


def derive_session_aes_key(pairing_token: str) -> bytes:
    return hashlib.sha256(f"TV_TRADUTOR_V5_AES256::{pairing_token}".encode("utf-8")).digest()


def hmac_sha256_hex(secret_token: str, message: str) -> str:
    return hmac.new(secret_token.encode("utf-8"), message.encode("utf-8"), hashlib.sha256).hexdigest()


def is_private_lan_ip(ip_str: str) -> bool:
    try:
        clean = ip_str.replace("::ffff:", "")
        ip = ipaddress.ip_address(clean)
        return ip.is_private or ip.is_loopback or ip.is_link_local
    except ValueError:
        return False


class CryptoSession:
    def __init__(self, pairing_token: str):
        self.update_token(pairing_token)

    def update_token(self, pairing_token: str):
        self.token = pairing_token
        self.key = derive_session_aes_key(pairing_token)
        self.aesgcm = AESGCM(self.key) if HAS_CRYPTOGRAPHY else None

    def encrypt_text(self, plaintext: str) -> dict:
        if not self.aesgcm:
            raise RuntimeError("Biblioteca 'cryptography' nao instalada no Python (pip install cryptography)")
        nonce = os.urandom(12)
        ct = self.aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
        return {
            "type": "enc",
            "nonce": base64.b64encode(nonce).decode("ascii"),
            "payload": base64.b64encode(ct).decode("ascii"),
        }

    def decrypt_text(self, nonce_b64: str, payload_b64: str) -> str:
        if not self.aesgcm:
            raise RuntimeError("Biblioteca 'cryptography' necessaria para decifrar E2EE")
        nonce = base64.b64decode(nonce_b64)
        ct = base64.b64decode(payload_b64)
        return self.aesgcm.decrypt(nonce, ct, None).decode("utf-8")

    def decrypt_binary_frame(self, frame: bytes) -> bytes:
        if frame.startswith(BINARY_MAGIC):
            if not self.aesgcm:
                raise RuntimeError("Frame E2EE recebido, mas 'cryptography' nao esta instalada")
            nonce = frame[4:16]
            ct = frame[16:]
            return self.aesgcm.decrypt(nonce, ct, None)
        return frame


class EncryptedVault:
    """Salva chaves de API e configuracoes cifradas em disco (PBKDF2 + AES-256-GCM)."""

    def __init__(self, vault_path: Path, master_passphrase: str):
        self.path = vault_path
        self.master = master_passphrase

    def _derive(self, salt: bytes) -> bytes:
        return hashlib.pbkdf2_hmac("sha256", self.master.encode("utf-8"), salt, 310000, dklen=32)

    def save(self, data: dict) -> bool:
        raw = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        if HAS_CRYPTOGRAPHY:
            salt = os.urandom(16)
            nonce = os.urandom(12)
            key = self._derive(salt)
            ct = AESGCM(key).encrypt(nonce, raw, b"TV_TRADUTOR_VAULT_V5")
            envelope = {
                "format": "cybershield-vault-v5",
                "kdf": "PBKDF2-HMAC-SHA256-310k",
                "cipher": "AES-256-GCM",
                "salt": base64.b64encode(salt).decode("ascii"),
                "nonce": base64.b64encode(nonce).decode("ascii"),
                "ciphertext": base64.b64encode(ct).decode("ascii"),
            }
            self.path.write_text(json.dumps(envelope, indent=2), encoding="utf-8")
            try:
                os.chmod(self.path, 0o600)
            except OSError:
                pass
            return True
        # Fallback quando cryptography ainda nao foi instalada
        self.path.write_text(raw.decode("utf-8"), encoding="utf-8")
        return False

    def load(self) -> dict:
        if not self.path.exists():
            return {}
        try:
            obj = json.loads(self.path.read_text(encoding="utf-8"))
            if obj.get("format") == "cybershield-vault-v5" and HAS_CRYPTOGRAPHY:
                salt = base64.b64decode(obj["salt"])
                nonce = base64.b64decode(obj["nonce"])
                ct = base64.b64decode(obj["ciphertext"])
                key = self._derive(salt)
                plain = AESGCM(key).decrypt(nonce, ct, b"TV_TRADUTOR_VAULT_V5")
                return json.loads(plain.decode("utf-8"))
            return obj if isinstance(obj, dict) else {}
        except Exception:
            return {}


class SecurityFirewall:
    """Firewall defensivo: Allowlist LAN, Anti-Brute-Force, Rate Limiter, Anti-Replay e Audit Log."""

    def __init__(self, lan_only: bool = True, max_failures: int = 5, ban_seconds: int = 900):
        self.lan_only = lan_only
        self.max_failures = max_failures
        self.ban_seconds = ban_seconds
        self.failures: dict[str, list[float]] = {}
        self.banned: dict[str, float] = {}
        self.seen_nonces: collections.deque = collections.deque(maxlen=400)
        self.rate_buckets: dict[str, list[float]] = {}
        self.audit_log: collections.deque = collections.deque(maxlen=200)
        self._last_hash = "0" * 64
        self.blocked_total = 0

    def log_event(self, level: str, ip: str, event: str) -> dict:
        ts = time.strftime("%H:%M:%S")
        body = f"{self._last_hash}|{ts}|{level}|{ip}|{event}"
        chain_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()[:16]
        self._last_hash = chain_hash
        entry = {"ts": ts, "level": level, "ip": ip, "event": event, "hash": chain_hash}
        self.audit_log.append(entry)
        return entry

    def check_ip_allowed(self, ip: str) -> tuple[bool, str]:
        now = time.time()
        exp = self.banned.get(ip)
        if exp and exp > now:
            self.blocked_total += 1
            return False, f"IP banido temporariamente ({int(exp - now)}s restantes)"
        if exp and exp <= now:
            self.banned.pop(ip, None)

        if self.lan_only and not is_private_lan_ip(ip):
            self.blocked_total += 1
            self.log_event("BLOCK", ip, "Conexao externa bloqueada pelo Firewall LAN-Only")
            return False, "Acesso permitido apenas na rede local (LAN)"
        return True, "OK"

    def record_auth_failure(self, ip: str):
        now = time.time()
        hist = [t for t in self.failures.get(ip, []) if now - t < 300]
        hist.append(now)
        self.failures[ip] = hist
        self.blocked_total += 1
        if len(hist) >= self.max_failures:
            self.banned[ip] = now + self.ban_seconds
            self.log_event("BAN", ip, f"IP banido por {self.ban_seconds}s apos {len(hist)} falhas de HMAC")
        else:
            self.log_event("WARN", ip, f"Falha de autenticacao HMAC ({len(hist)}/{self.max_failures})")

    def unban_ip(self, ip: str):
        self.banned.pop(ip, None)
        self.failures.pop(ip, None)
        self.log_event("INFO", ip, "IP desbloqueado manualmente pelo Painel")

    def ban_ip(self, ip: str, seconds: int = 3600):
        self.banned[ip] = time.time() + seconds
        self.log_event("BAN", ip, f"IP bloqueado manualmente ({seconds}s)")

    def check_rate_limit(self, ip: str, max_per_sec: int = 35) -> bool:
        now = time.time()
        bucket = [t for t in self.rate_buckets.get(ip, []) if now - t < 1.0]
        if len(bucket) >= max_per_sec:
            self.blocked_total += 1
            return False
        bucket.append(now)
        self.rate_buckets[ip] = bucket
        return True

    def issue_challenge(self) -> str:
        return secrets.token_hex(16)

    def verify_hmac_response(self, expected_nonce: str, token: str, role: str, ts: int, sig: str) -> tuple[bool, str]:
        if expected_nonce in self.seen_nonces:
            return False, "Replay attack detectado (nonce reutilizado)"
        if abs(int(time.time()) - int(ts)) > 45:
            return False, "Timestamp expirado (verifique relogio da TV)"
        expected_sig = hmac_sha256_hex(token, f"{expected_nonce}:{ts}:{role}")
        if not hmac.compare_digest(expected_sig, sig or ""):
            return False, "Assinatura HMAC-SHA256 invalida (token incorreto)"
        self.seen_nonces.append(expected_nonce)
        return True, "OK"

    def snapshot(self) -> dict:
        now = time.time()
        active_bans = [
            {"ip": ip, "remaining_sec": max(0, int(exp - now))}
            for ip, exp in self.banned.items() if exp > now
        ]
        return {
            "lan_only": self.lan_only,
            "has_aes256_gcm": HAS_CRYPTOGRAPHY,
            "blocked_total": self.blocked_total,
            "banned_ips": active_bans,
            "audit_log": list(self.audit_log)[-35:],
        }
