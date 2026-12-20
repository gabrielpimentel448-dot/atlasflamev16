"""
Explorador CLI do Catálogo Open-Source de IAs de Tradução, Navegador, Treinamento e Avaliação (v3).
Suporta busca livre, filtros por categoria/treinamento, estatísticas e exportação em Markdown/CSV.
"""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

CATALOG_PATH = Path(__file__).resolve().parent / "ai_translation_training_catalog.json"


def load_catalog(path: Path = CATALOG_PATH) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def filter_projects(
    projects: List[Dict[str, Any]],
    category: str | None = None,
    trainable_only: bool = False,
    query: str | None = None,
) -> List[Dict[str, Any]]:
    result = projects
    if category:
        result = [p for p in result if p["category"].lower() == category.lower()]
    if trainable_only:
        result = [p for p in result if p.get("supports_training", False)]
    if query:
        q = query.lower()
        result = [
            p
            for p in result
            if q in p["name"].lower()
            or q in p["summary"].lower()
            or q in p["category"].lower()
            or any(q in s.lower() for s in p.get("stack", []))
        ]
    return result


def summarize_catalog(projects: List[Dict[str, Any]]) -> Dict[str, Any]:
    by_cat = Counter(p["category"] for p in projects)
    trainable = sum(1 for p in projects if p.get("supports_training"))
    return {
        "total_projects": len(projects),
        "trainable_projects": trainable,
        "inference_only_projects": len(projects) - trainable,
        "by_category": dict(by_cat),
    }


def export_markdown(projects: List[Dict[str, Any]]) -> str:
    lines = [
        "| Projeto | Categoria | Treino? | Licença | Hardware | GitHub |",
        "| :--- | :--- | :---: | :--- | :--- | :--- |",
    ]
    for p in projects:
        train_flag = "Sim" if p.get("supports_training") else "Não"
        lines.append(
            f"| **{p['name']}** | `{p['category']}` | {train_flag} | {p['license']} | {p['hardware']} | {p['github']} |"
        )
    return "\n".join(lines)


def export_csv(projects: List[Dict[str, Any]], output_file: str) -> None:
    fieldnames = ["id", "name", "category", "supports_training", "license", "hardware", "stack", "github", "summary"]
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for p in projects:
            row = {k: p.get(k, "") for k in fieldnames}
            row["stack"] = ", ".join(p.get("stack", []))
            writer.writerow(row)


def main():
    parser = argparse.ArgumentParser(description="Explorador do Catálogo de IAs de Tradução e Treinamento v3")
    parser.add_argument("--category", help="Filtrar por categoria exata")
    parser.add_argument("--trainable", action="store_true", help="Mostrar apenas projetos com suporte a treinamento")
    parser.add_argument("--query", help="Busca por texto livre (ex: lora, webgpu, wasm, hunyuan, comet)")
    parser.add_argument("--stats", action="store_true", help="Exibir estatísticas do catálogo")
    parser.add_argument("--markdown", action="store_true", help="Imprimir tabela Markdown")
    parser.add_argument("--export-csv", help="Salvar resultado filtrado em arquivo CSV")
    args = parser.parse_args()

    data = load_catalog()
    filtered = filter_projects(data["projects"], args.category, args.trainable, args.query)

    if args.stats:
        print(json.dumps(summarize_catalog(filtered), ensure_ascii=False, indent=2))
        return
    if args.export_csv:
        export_csv(filtered, args.export_csv)
        print(f"[Catalog] {len(filtered)} projetos exportados para {args.export_csv}")
        return
    if args.markdown:
        print(export_markdown(filtered))
        return

    print(f"=== {data['catalog_name']} (v{data['version']}) — {len(filtered)} projetos ===\n")
    for p in filtered:
        train_lbl = "Treino + Inferência" if p.get("supports_training") else "Inferência"
        print(f"- {p['name']} [{p['category']}] ({train_lbl}) | {p['license']}")
        print(f"  Stack: {', '.join(p['stack'])} | Hardware: {p['hardware']}")
        print(f"  GitHub: {p['github']}")
        print(f"  Resumo: {p['summary']}\n")


if __name__ == "__main__":
    main()
