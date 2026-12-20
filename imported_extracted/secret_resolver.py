"""
AtlasFlame Secret Resolver (Cofre AES-256-GCM / ChaCha20-Poly1305 <-> Motores de IA):
Resolução unificada e segura de credenciais sem nunca expor chaves em arquivos JSON abertos:
  Prioridade:
    1) Cofre Criptografado AEAD (`atlasflame_secrets.afvault`)
    2) Variável de ambiente do sistema (`os.getenv`)
    3) Valor padrão (quando permitido, ex.: 'ollama' para servidor local)
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from atlasflame.security.crypto_vault import AtlasFlameCryptoVault


def mask_secret(value: str | None) -> str:
    if not value:
        return ""
    s = value.strip()
    if len(s) <= 8:
        return "*" * len(s)
    return f"{s[:4]}...{s[-4:]}"


class SecretResolver:
    def __init__(self, vault: AtlasFlameCryptoVault | None = None) -> None:
        self.vault = vault

    def get(self, key_name: str, default: str | None = None) -> str | None:
        name = key_name.strip()
        if not name:
            return default

        # 1) Cofre Criptografado AEAD tem prioridade máxima
        if self.vault is not None:
            try:
                val = self.vault.get_secret(name)
                if val and val.strip():
                    return val.strip()
            except Exception:
                pass

        # 2) Variável de ambiente
        env_val = os.getenv(name, "").strip()
        if env_val:
            return env_val

        return default

    def source_of(self, key_name: str) -> str:
        name = key_name.strip()
        if self.vault is not None:
            try:
                val = self.vault.get_secret(name)
                if val and val.strip():
                    return "encrypted_vault"
            except Exception:
                pass
        if os.getenv(name, "").strip():
            return "env_var"
        return "not_configured"
