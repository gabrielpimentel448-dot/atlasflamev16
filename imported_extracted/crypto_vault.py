"""
AtlasFlame Cryptographic Vault & Ed25519 Integrity Engine (v4.0 Ignis-Aegis):
Implementa criptografia militar/industrial real com `cryptography`:
  - Cifra autenticada AEAD: AES-256-GCM (padrão) e ChaCha20-Poly1305
  - Derivação de chave resistente a força bruta/GPU: Scrypt (N=2^14, r=8, p=1) + salt 256 bits
  - Cofre de segredos (.afvault) para API Keys, Memórias de Tradução e backups criptografados
  - Assinatura Digital Assimétrica Ed25519 para modelos (.npz), plugins (custom_*.py) e configs
  - Geração de Certificado X.509 local para HTTPS/TLS no Web Studio
"""

from __future__ import annotations

import base64
import datetime
import hashlib
import json
import os
import secrets
import stat
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ed25519, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography import x509
from cryptography.x509.oid import NameOID


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _chmod_600(path: Path) -> None:
    try:
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
    except Exception:
        pass


def derive_key_scrypt(passphrase: str, salt: bytes, length: int = 32) -> bytes:
    kdf = Scrypt(salt=salt, length=length, n=2**14, r=8, p=1)
    return kdf.derive(passphrase.encode("utf-8"))


def encrypt_aead(
    plaintext: bytes,
    passphrase: str,
    cipher_name: str = "aes-256-gcm",
    aad: bytes = b"AtlasFlame-Ignis-Aegis-v4",
) -> dict:
    """
    Criptografa bytes com AEAD (AES-256-GCM ou ChaCha20-Poly1305) + Scrypt KDF.
    Retorna envelope JSON serializável com proteção de autenticidade (detecta 1 bit adulterado).
    """
    salt = secrets.token_bytes(32)
    nonce = secrets.token_bytes(12)
    key = derive_key_scrypt(passphrase, salt, length=32)

    cname = cipher_name.lower()
    if cname == "chacha20-poly1305":
        ct = ChaCha20Poly1305(key).encrypt(nonce, plaintext, aad)
    else:
        cname = "aes-256-gcm"
        ct = AESGCM(key).encrypt(nonce, plaintext, aad)

    return {
        "format": "AFVAULT-v4",
        "kdf": "scrypt-n16384-r8-p1",
        "cipher": cname,
        "salt_b64": base64.b64encode(salt).decode("ascii"),
        "nonce_b64": base64.b64encode(nonce).decode("ascii"),
        "aad_b64": base64.b64encode(aad).decode("ascii"),
        "ciphertext_b64": base64.b64encode(ct).decode("ascii"),
    }


def decrypt_aead(envelope: dict, passphrase: str) -> bytes:
    """Descriptografa e valida autenticidade AEAD. Lança exceção se chave errada ou adulterado."""
    if envelope.get("format") != "AFVAULT-v4":
        raise ValueError("Formato de cofre inválido ou desconhecido.")
    salt = base64.b64decode(envelope["salt_b64"])
    nonce = base64.b64decode(envelope["nonce_b64"])
    aad = base64.b64decode(envelope["aad_b64"])
    ct = base64.b64decode(envelope["ciphertext_b64"])
    key = derive_key_scrypt(passphrase, salt, length=32)

    cname = envelope.get("cipher", "aes-256-gcm").lower()
    if cname == "chacha20-poly1305":
        return ChaCha20Poly1305(key).decrypt(nonce, ct, aad)
    return AESGCM(key).decrypt(nonce, ct, aad)


class AtlasFlameCryptoVault:
    """Cofre criptografado AES-256-GCM / ChaCha20-Poly1305 para API Keys e backups seguros."""

    def __init__(
        self,
        vault_path: Path,
        master_key: str | None = None,
        cipher_name: str = "aes-256-gcm",
        key_file_path: Path | None = None,
    ) -> None:
        self.vault_path = vault_path
        self.cipher_name = cipher_name
        self.key_file_path = key_file_path or vault_path.with_suffix(".master.key")
        self._master_key = self._resolve_master_key(master_key)

    def _resolve_master_key(self, explicit_key: str | None) -> str:
        if explicit_key:
            return explicit_key
        env_key = os.getenv("ATLASFLAME_MASTER_KEY", "").strip()
        if env_key:
            return env_key
        if self.key_file_path.exists():
            return self.key_file_path.read_text(encoding="utf-8").strip()
        # Gera chave mestra criptograficamente forte de 256 bits e restringe permissões 0600
        self.key_file_path.parent.mkdir(parents=True, exist_ok=True)
        generated = secrets.token_urlsafe(48)
        self.key_file_path.write_text(generated, encoding="utf-8")
        _chmod_600(self.key_file_path)
        return generated

    def _read_store(self) -> dict[str, str]:
        if not self.vault_path.exists():
            return {}
        env = json.loads(self.vault_path.read_text(encoding="utf-8"))
        raw = decrypt_aead(env, self._master_key)
        return json.loads(raw.decode("utf-8"))

    def _write_store(self, data: dict[str, str]) -> None:
        self.vault_path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        env = encrypt_aead(payload, self._master_key, cipher_name=self.cipher_name)
        self.vault_path.write_text(json.dumps(env, indent=2), encoding="utf-8")
        _chmod_600(self.vault_path)

    def set_secret(self, name: str, value: str) -> dict:
        store = self._read_store()
        store[name.strip()] = value
        self._write_store(store)
        return {"stored": True, "secret_name": name.strip(), "cipher": self.cipher_name, "vault": str(self.vault_path)}

    def get_secret(self, name: str, default: str | None = None) -> str | None:
        store = self._read_store()
        return store.get(name.strip(), default)

    def delete_secret(self, name: str) -> bool:
        store = self._read_store()
        if name.strip() in store:
            del store[name.strip()]
            self._write_store(store)
            return True
        return False

    def list_secret_names(self) -> list[str]:
        return sorted(self._read_store().keys())

    def encrypt_file(self, src_path: Path, dst_path: Path | None = None) -> Path:
        out = dst_path or src_path.with_name(f"{src_path.name}.afvault")
        env = encrypt_aead(
            src_path.read_bytes(),
            self._master_key,
            cipher_name=self.cipher_name,
            aad=f"AtlasFlame-File:{src_path.name}".encode("utf-8"),
        )
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(env, indent=2), encoding="utf-8")
        _chmod_600(out)
        return out

    def decrypt_file(self, vault_file: Path, dst_path: Path) -> Path:
        env = json.loads(vault_file.read_text(encoding="utf-8"))
        raw = decrypt_aead(env, self._master_key)
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        dst_path.write_bytes(raw)
        return dst_path


class Ed25519ArtifactSigner:
    """
    Assinador Digital Assimétrico Ed25519 para blindagem anti-tampering de:
      - Checkpoints neurais (.npz)
      - Plugins dinâmicos (custom_*.py)
      - Arquivos de configuração (atlasflame_config.json)
    """

    def __init__(self, key_dir: Path) -> None:
        self.key_dir = key_dir
        self.key_dir.mkdir(parents=True, exist_ok=True)
        self.priv_path = self.key_dir / "atlasflame_ed25519_private.pem"
        self.pub_path = self.key_dir / "atlasflame_ed25519_public.pem"
        self.manifest_path = self.key_dir / "signed_artifacts_manifest.json"
        self._ensure_keypair()

    def _ensure_keypair(self) -> None:
        if self.priv_path.exists() and self.pub_path.exists():
            return
        priv = ed25519.Ed25519PrivateKey.generate()
        pub = priv.public_key()
        self.priv_path.write_bytes(
            priv.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption(),
            )
        )
        _chmod_600(self.priv_path)
        self.pub_path.write_bytes(
            pub.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo,
            )
        )

    def _load_private(self) -> ed25519.Ed25519PrivateKey:
        return serialization.load_pem_private_key(self.priv_path.read_bytes(), password=None)

    def _load_public(self) -> ed25519.Ed25519PublicKey:
        return serialization.load_pem_public_key(self.pub_path.read_bytes())

    def sign_files(self, base_dir: Path, file_paths: list[Path]) -> dict:
        priv = self._load_private()
        manifest: dict = {
            "version": "4.0",
            "algorithm": "Ed25519+SHA256",
            "signed_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "artifacts": {},
        }
        for fp in file_paths:
            if not fp.exists() or not fp.is_file():
                continue
            rel = fp.resolve().relative_to(base_dir.resolve()).as_posix()
            digest = sha256_file(fp)
            sig = priv.sign(f"{rel}:{digest}".encode("utf-8"))
            manifest["artifacts"][rel] = {
                "sha256": digest,
                "size_bytes": fp.stat().st_size,
                "signature_b64": base64.b64encode(sig).decode("ascii"),
            }

        self.manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        return {"signed_count": len(manifest["artifacts"]), "manifest": str(self.manifest_path)}

    def verify_manifest(self, base_dir: Path) -> dict:
        if not self.manifest_path.exists():
            return {"valid": False, "reason": "Manifesto de assinaturas não encontrado.", "checked": 0, "tampered": []}
        pub = self._load_public()
        manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        tampered: list[dict] = []
        verified = 0

        for rel, meta in manifest.get("artifacts", {}).items():
            fp = base_dir / rel
            if not fp.exists():
                tampered.append({"file": rel, "issue": "missing_file"})
                continue
            current_sha = sha256_file(fp)
            if current_sha != meta["sha256"]:
                tampered.append({"file": rel, "issue": "sha256_mismatch_tampered"})
                continue
            try:
                sig = base64.b64decode(meta["signature_b64"])
                pub.verify(sig, f"{rel}:{current_sha}".encode("utf-8"))
                verified += 1
            except Exception:
                tampered.append({"file": rel, "issue": "invalid_ed25519_signature"})

        return {
            "valid": len(tampered) == 0 and verified > 0,
            "algorithm": manifest.get("algorithm", "Ed25519+SHA256"),
            "checked": len(manifest.get("artifacts", {})),
            "verified": verified,
            "tampered": tampered,
        }

    def verify_single_file(self, base_dir: Path, file_path: Path) -> tuple[bool, str]:
        if not self.manifest_path.exists():
            return False, "manifest_missing"
        pub = self._load_public()
        manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        rel = file_path.resolve().relative_to(base_dir.resolve()).as_posix()
        meta = manifest.get("artifacts", {}).get(rel)
        if not meta:
            return False, "unsigned_artifact"
        current_sha = sha256_file(file_path)
        if current_sha != meta["sha256"]:
            return False, "sha256_mismatch"
        try:
            pub.verify(base64.b64decode(meta["signature_b64"]), f"{rel}:{current_sha}".encode("utf-8"))
            return True, "ok"
        except Exception:
            return False, "invalid_signature"


def generate_self_signed_tls(cert_dir: Path, common_name: str = "localhost", valid_days: int = 365) -> dict:
    """Gera certificado X.509 RSA-2048/SHA-256 local para ativar HTTPS/TLS no AtlasFlame Web Studio."""
    cert_dir.mkdir(parents=True, exist_ok=True)
    key_path = cert_dir / "atlasflame_tls_key.pem"
    cert_path = cert_dir / "atlasflame_tls_cert.pem"

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "AtlasFlame AI Ignis-Aegis"),
        x509.NameAttribute(NameOID.COMMON_NAME, common_name),
    ])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(minutes=5))
        .not_valid_after(now + datetime.timedelta(days=valid_days))
        .add_extension(x509.SubjectAlternativeName([x509.DNSName(common_name), x509.DNSName("127.0.0.1")]), critical=False)
        .sign(key, hashes.SHA256())
    )

    key_path.write_bytes(
        key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        )
    )
    _chmod_600(key_path)
    cert_path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    return {"cert_path": str(cert_path), "key_path": str(key_path), "common_name": common_name, "valid_days": valid_days}
