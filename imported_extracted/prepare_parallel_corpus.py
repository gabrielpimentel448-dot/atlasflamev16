"""
Pipeline de Curadoria e Limpeza de Corpus Paralelo para Treinamento NMT / LLM.
Exporta formatos Hugging Face (.jsonl), OpenNMT/Marian (.src/.tgt) e ShareGPT (LLaMA-Factory).
"""

import argparse
import csv
import json
import random
import re
import unicodedata
from pathlib import Path
from typing import Dict, List, Tuple


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    return re.sub(r"\s+", " ", text).strip()


def load_parallel_pairs(input_path: Path, src_col: str = "source", tgt_col: str = "target") -> List[Tuple[str, str]]:
    suffix = input_path.suffix.lower()
    pairs: List[Tuple[str, str]] = []
    if suffix == ".jsonl":
        for line in input_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                obj = json.loads(line)
                pairs.append((str(obj.get(src_col, "")), str(obj.get(tgt_col, ""))))
    elif suffix in (".csv", ".tsv"):
        with input_path.open("r", encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t" if suffix == ".tsv" else ","):
                pairs.append((str(row.get(src_col, "")), str(row.get(tgt_col, ""))))
    else:
        raise ValueError(f"Formato não suportado: {suffix}")
    return pairs


def clean_corpus(
    pairs: List[Tuple[str, str]],
    min_chars: int = 2,
    max_chars: int = 1200,
    max_len_ratio: float = 2.8,
    drop_identical: bool = True,
) -> Tuple[List[Tuple[str, str]], Dict[str, int]]:
    stats = {
        "input_total": len(pairs),
        "dropped_empty_or_length": 0,
        "dropped_ratio": 0,
        "dropped_identical": 0,
        "dropped_duplicates": 0,
        "kept": 0,
    }
    seen = set()
    cleaned: List[Tuple[str, str]] = []
    for raw_src, raw_tgt in pairs:
        src, tgt = normalize_text(raw_src), normalize_text(raw_tgt)
        if len(src) < min_chars or len(tgt) < min_chars or len(src) > max_chars or len(tgt) > max_chars:
            stats["dropped_empty_or_length"] += 1
            continue
        if max(len(src), len(tgt)) / max(1, min(len(src), len(tgt))) > max_len_ratio:
            stats["dropped_ratio"] += 1
            continue
        if drop_identical and src.lower() == tgt.lower():
            stats["dropped_identical"] += 1
            continue
        key = (src, tgt)
        if key in seen:
            stats["dropped_duplicates"] += 1
            continue
        seen.add(key)
        cleaned.append(key)
    stats["kept"] = len(cleaned)
    return cleaned, stats


def split_and_export(
    cleaned: List[Tuple[str, str]],
    output_dir: Path,
    val_ratio: float = 0.1,
    test_ratio: float = 0.1,
    seed: int = 42,
    target_language_name: str = "Portuguese",
) -> Dict[str, int]:
    output_dir.mkdir(parents=True, exist_ok=True)
    items = list(cleaned)
    random.Random(seed).shuffle(items)

    n = len(items)
    n_test = max(1, int(n * test_ratio)) if n >= 10 else 0
    n_val = max(1, int(n * val_ratio)) if n >= 5 else 0
    n_train = n - n_val - n_test

    splits = {"train": items[:n_train], "val": items[n_train : n_train + n_val], "test": items[n_train + n_val :]}
    counts: Dict[str, int] = {}

    for split_name, rows in splits.items():
        counts[split_name] = len(rows)
        sharegpt_rows = []
        with (
            (output_dir / f"{split_name}.jsonl").open("w", encoding="utf-8") as fj,
            (output_dir / f"{split_name}.src").open("w", encoding="utf-8") as fs,
            (output_dir / f"{split_name}.tgt").open("w", encoding="utf-8") as ft,
        ):
            for s, t in rows:
                fj.write(json.dumps({"source": s, "target": t}, ensure_ascii=False) + "\n")
                fs.write(s + "\n")
                ft.write(t + "\n")
                sharegpt_rows.append(
                    {
                        "conversations": [
                            {
                                "from": "human",
                                "value": f"Translate the following segment into {target_language_name}, without additional explanation.\n\n{s}",
                            },
                            {"from": "gpt", "value": t},
                        ]
                    }
                )
        (output_dir / f"{split_name}_sharegpt.json").write_text(
            json.dumps(sharegpt_rows, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    return counts


def main():
    parser = argparse.ArgumentParser(description="Curadoria e Split de Corpus Paralelo para Treinamento NMT/LLM")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output-dir", default="./prepared_corpus")
    parser.add_argument("--src-col", default="source")
    parser.add_argument("--tgt-col", default="target")
    parser.add_argument("--val-ratio", type=float, default=0.1)
    parser.add_argument("--test-ratio", type=float, default=0.1)
    parser.add_argument("--max-ratio", type=float, default=2.8)
    args = parser.parse_args()

    pairs = load_parallel_pairs(Path(args.input), args.src_col, args.tgt_col)
    cleaned, stats = clean_corpus(pairs, max_len_ratio=args.max_ratio)
    split_counts = split_and_export(cleaned, Path(args.output_dir), args.val_ratio, args.test_ratio)
    summary = {"cleaning_stats": stats, "splits": split_counts}
    (Path(args.output_dir) / "corpus_report.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
