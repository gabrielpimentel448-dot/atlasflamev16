"""
Assistente Rapido de Configuracao IA v8.0
Valida dependencias, verifica o Super Banco SQLite (PT/EN/ZH/JA/KO),
salva a chave da IA no cofre cifrado vault.enc e deixa tudo pronto para ativar legendas.
"""

from pathlib import Path
import socket
from language_db import PolyglotLanguageDB
from security_core import EncryptedVault, HAS_CRYPTOGRAPHY

BASE_DIR = Path(__file__).resolve().parent


def main():
    print("=" * 68)
    print(" TV TRADUTOR IA v8.0 — ASSISTENTE DE CONFIGURACAO E ATIVACAO")
    print("=" * 68)

    db = PolyglotLanguageDB()
    st = db.get_stats()
    print(f"[OK] Banco SQLite Multilingue: {st['dictionary_entries']:,} registros ({st['indexed_phrases_5langs']:,} frases em 5 idiomas)")
    print(f"[OK] Criptografia AES-256-GCM: {'ATIVA' if HAS_CRYPTOGRAPHY else 'INSTALE cryptography (pip install cryptography)'}")

    vault = EncryptedVault(BASE_DIR / "vault.enc", f"PHILCO40_HOST_{socket.gethostname()}")
    data = vault.load()

    print("\nEscolha o motor principal de IA:")
    print("  1) Gemini 2.5 Flash (Recomendado - Google AI Studio)")
    print("  2) Groq (Whisper Turbo + Llama 3.3)")
    print("  3) Faster-Whisper Offline (100% gratuito no PC)")
    print("  4) Apenas manter configuracao atual")
    choice = input("Opcao [1]: ").strip() or "1"

    if choice == "1":
        data["engine"] = "gemini"
        key = input("Cole sua GEMINI_API_KEY (Enter para manter): ").strip()
        if key:
            data["gemini_api_key"] = key
    elif choice == "2":
        data["engine"] = "groq"
        key = input("Cole sua GROQ_API_KEY (Enter para manter): ").strip()
        if key:
            data["groq_api_key"] = key
    elif choice == "3":
        data["engine"] = "offline"

    data["subtitles_active"] = True
    data["auto_fallback"] = True
    data["use_db_cache"] = True
    vault.save(data)
    print("\n[PRONTO] Configuracao salva e cifrada em vault.enc! Legendas configuradas para ATIVAR automaticamente.")
    print("Agora execute: python3 server.py")


if __name__ == "__main__":
    main()
