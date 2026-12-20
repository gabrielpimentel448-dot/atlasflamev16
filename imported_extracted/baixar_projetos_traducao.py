#!/usr/bin/env python3
"""
Clona ou atualiza automaticamente todos os repositórios open-source
do catálogo de IA para tradução (com foco em chinês).

Uso:
    python baixar_projetos_traducao.py
    python baixar_projetos_traducao.py --categoria 01_modelos_chineses
    python baixar_projetos_traducao.py --destino ./minha_pasta --completo
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPOSITORIOS_PADRAO: dict[str, list[str]] = {
    "01_modelos_chineses": [
        "https://github.com/Tencent-Hunyuan/Hy-MT.git",
        "https://github.com/SakuraLLM/SakuraLLM.git",
        "https://github.com/TheRouter-ai/awesome-chinese-ai-models.git",
    ],
    "02_motores_nmt": [
        "https://github.com/OpenNMT/CTranslate2.git",
        "https://github.com/facebookresearch/seamless_communication.git",
        "https://github.com/facebookresearch/fairseq.git",
        "https://github.com/Helsinki-NLP/Opus-MT.git",
        "https://github.com/LibreTranslate/LibreTranslate.git",
        "https://github.com/LibreTranslate/LTEngine.git",
    ],
    "03_midia_e_agentes": [
        "https://github.com/zyddnys/manga-image-translator.git",
        "https://github.com/neavo/LinguaGacha.git",
        "https://github.com/PDFMathTranslate/PDFMathTranslate.git",
        "https://github.com/jianchang512/pyvideotrans.git",
        "https://github.com/Huanshere/VideoLingo.git",
        "https://github.com/andrewyng/translation-agent.git",
        "https://github.com/jasonlau233/enhanced_chinese_translator.git",
        "https://github.com/JasonFengGit/Neural-Model-Translation.git",
    ],
}


def carregar_repositorios(caminho_catalogo: Path | None) -> dict[str, list[str]]:
    if caminho_catalogo and caminho_catalogo.exists():
        dados = json.loads(caminho_catalogo.read_text(encoding="utf-8"))
        return {
            cat: [item["url"] for item in lista]
            for cat, lista in dados.get("categorias", {}).items()
        }
    return REPOSITORIOS_PADRAO


def clonar_todos(
    base_dir: Path,
    repositorios: dict[str, list[str]],
    categoria_filtro: str | None = None,
    clone_completo: bool = False,
) -> None:
    if shutil.which("git") is None:
        print("[ERRO] O comando 'git' não foi encontrado no PATH. Instale o Git primeiro.")
        sys.exit(1)

    sucesso = 0
    falhas: list[str] = []

    for categoria, urls in repositorios.items():
        if categoria_filtro and categoria != categoria_filtro:
            continue

        pasta_cat = base_dir / categoria
        pasta_cat.mkdir(parents=True, exist_ok=True)

        for url in urls:
            nome_repo = url.rstrip("/").split("/")[-1].replace(".git", "")
            destino = pasta_cat / nome_repo

            if destino.exists():
                print(f"[ATUALIZANDO] {categoria}/{nome_repo}...")
                cmd = ["git", "-C", str(destino), "pull", "--ff-only"]
            else:
                print(f"[CLONANDO]    {categoria}/{nome_repo} -> {destino}")
                cmd = ["git", "clone"]
                if not clone_completo:
                    cmd += ["--depth", "1"]
                cmd += [url, str(destino)]

            res = subprocess.run(cmd, check=False)
            if res.returncode == 0:
                sucesso += 1
            else:
                falhas.append(url)
                print(f"[AVISO] Falha ao processar {url} (código {res.returncode})")

    print("\n" + "=" * 60)
    print(f"Concluído! Processados com sucesso: {sucesso}")
    if falhas:
        print(f"Falhas ({len(falhas)}):")
        for f in falhas:
            print(f"  - {f}")
    print(f"Diretório final: {base_dir.resolve()}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Clona/atualiza todos os repositórios de IA de tradução."
    )
    parser.add_argument(
        "--destino",
        type=Path,
        default=Path("./biblioteca_ia_traducao"),
        help="Diretório de saída (padrão: ./biblioteca_ia_traducao)",
    )
    parser.add_argument(
        "--categoria",
        type=str,
        default=None,
        help="Filtrar por categoria (ex.: 01_modelos_chineses, 02_motores_nmt, 03_midia_e_agentes)",
    )
    parser.add_argument(
        "--catalogo",
        type=Path,
        default=Path("catalog_repositorios.json"),
        help="Caminho opcional para catalog_repositorios.json",
    )
    parser.add_argument(
        "--completo",
        action="store_true",
        help="Faz git clone completo com todo o histórico (sem --depth 1)",
    )
    args = parser.parse_args()

    repos = carregar_repositorios(args.catalogo)
    if args.categoria and args.categoria not in repos:
        print(f"[ERRO] Categoria '{args.categoria}' inválida. Opções: {', '.join(repos.keys())}")
        sys.exit(1)

    clonar_todos(
        base_dir=args.destino,
        repositorios=repos,
        categoria_filtro=args.categoria,
        clone_completo=args.completo,
    )


if __name__ == "__main__":
    main()
