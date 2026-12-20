"""
Tradutor 100% Offline usando Argos Translate (CTranslate2 + OpenNMT local).
"""

import argparse
from pathlib import Path
import argostranslate.package
import argostranslate.translate


def ensure_language_package(from_code: str, to_code: str) -> None:
    installed_languages = argostranslate.translate.get_installed_languages()
    src = next((l for l in installed_languages if l.code == from_code), None)
    tgt = next((l for l in installed_languages if l.code == to_code), None)
    if src and tgt and src.get_translation(tgt):
        return

    print(f"[Argos] Atualizando índice de pacotes para {from_code} -> {to_code}...")
    argostranslate.package.update_package_index()
    available = argostranslate.package.get_available_packages()

    pkg = next(
        (p for p in available if p.from_code == from_code and p.to_code == to_code),
        None,
    )
    if pkg is None:
        if from_code != "en" and to_code != "en":
            ensure_language_package(from_code, "en")
            ensure_language_package("en", to_code)
            return
        raise ValueError(f"Pacote Argos não encontrado para {from_code} -> {to_code}")

    download_path = pkg.download()
    argostranslate.package.install_from_path(download_path)


def translate_offline(text: str, from_code: str = "en", to_code: str = "pt") -> str:
    ensure_language_package(from_code, to_code)
    return argostranslate.translate.translate(text, from_code, to_code)


def translate_directory(input_dir: str, output_dir: str, from_code: str, to_code: str) -> None:
    ensure_language_package(from_code, to_code)
    in_path = Path(input_dir)
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    for file in in_path.glob("*.txt"):
        content = file.read_text(encoding="utf-8")
        translated = argostranslate.translate.translate(content, from_code, to_code)
        dest = out_path / f"{file.stem}_{to_code}{file.suffix}"
        dest.write_text(translated, encoding="utf-8")
        print(f"[Argos] Traduzido: {file.name} -> {dest.name}")


def main():
    parser = argparse.ArgumentParser(description="Argos Translate 100% Offline")
    parser.add_argument("--src", default="en")
    parser.add_argument("--tgt", default="pt")
    parser.add_argument("--text", type=str)
    parser.add_argument("--input-dir", type=str)
    parser.add_argument("--output-dir", type=str, default="./traduzidos_argos")
    args = parser.parse_args()

    if args.input_dir:
        translate_directory(args.input_dir, args.output_dir, args.src, args.tgt)
    else:
        sample = args.text or "Privacy-first offline AI translation running directly on your CPU."
        print("Resultado:", translate_offline(sample, args.src, args.tgt))


if __name__ == "__main__":
    main()
