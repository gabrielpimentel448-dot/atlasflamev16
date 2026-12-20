"""
AtlasFlame Continuous Loop & Live Distillation Trainer (v11.0 Hyperion-Ascendant):
Executa treinamento em loop contínuo por N minutos (padrão: 30 minutos consecutivos na máquina do usuário)
ou por N ciclos imediatos, com destilação em tempo real via `inbox/live_distillation_feed.jsonl`.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def run_continuous_training_loop(
    base_dir: Path,
    minutes: float = 30.0,
    max_cycles: int = 0,
    generations_per_cycle: int = 2,
    epochs_per_gen: int = 25,
    sleep_between_cycles_sec: float = 1.0,
) -> dict:
    corpus_path = base_dir / "atlasflame" / "knowledge" / "corpus_seed.json"
    feed_path = base_dir / "inbox" / "live_distillation_feed.jsonl"
    history_path = base_dir / "output" / "training" / "continuous_loop_history.json"
    cli_path = base_dir / "atlasflame_cli.py"

    start_ts = time.monotonic()
    deadline = start_ts + max(0.0, minutes * 60.0)
    cycle = 0
    cycles_log = []
    best_recall = -1.0
    best_loss = 999.0

    while True:
        cycle += 1
        c_start = time.perf_counter()

        ingested = 0
        if feed_path.exists():
            corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
            seen = {(x["src_lang"], x["src"]) for x in corpus}
            lines = [ln.strip() for ln in feed_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
            for ln in lines:
                try:
                    obj = json.loads(ln)
                    if "src_lang" in obj and "src" in obj and "tgt" in obj:
                        k = (obj["src_lang"], obj["src"])
                        if k not in seen:
                            corpus.append({"src_lang": obj["src_lang"], "src": obj["src"], "tgt": obj["tgt"]})
                            seen.add(k)
                            ingested += 1
                except Exception:
                    continue
            if ingested > 0:
                corpus_path.write_text(json.dumps(corpus, ensure_ascii=False, indent=2), encoding="utf-8")

        pr = subprocess.run(
            [
                sys.executable, str(cli_path), "evolve",
                "--generations", str(generations_per_cycle),
                "--epochs", str(epochs_per_gen),
            ],
            capture_output=True, text=True,
        )
        if pr.returncode != 0:
            raise RuntimeError(f"Erro no ciclo {cycle}: {pr.stderr}")

        evo = json.loads(pr.stdout)["self_evolution"]
        champ = evo["final_champion_eval"]
        improved = (champ["recall_at_1_pct"] > best_recall) or (
            champ["recall_at_1_pct"] == best_recall and champ["loss"] < best_loss
        )
        if improved:
            best_recall = champ["recall_at_1_pct"]
            best_loss = champ["loss"]

        c_elapsed = round(time.perf_counter() - c_start, 3)
        entry = {
            "cycle": cycle,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "distilled_live_ingested": ingested,
            "base_pairs": evo["base_pairs"],
            "vocab_size": evo["vocab_size"],
            "loss": champ["loss"],
            "recall_at_1_pct": champ["recall_at_1_pct"],
            "recall_at_5_pct": champ["recall_at_5_pct"],
            "mrr": champ["mrr"],
            "pos_cosine": champ["pos_cosine"],
            "margin": champ["margin"],
            "improved": improved,
            "cycle_elapsed_sec": c_elapsed,
        }
        cycles_log.append(entry)

        summary = {
            "system": "AtlasFlame AI v11.0 (Hyperion-Ascendant)",
            "mode": "continuous_30m_live_distillation_loop",
            "target_minutes": minutes,
            "cycles_completed": cycle,
            "total_elapsed_sec": round(time.monotonic() - start_ts, 3),
            "best_recall_at_1_pct": best_recall,
            "best_loss": best_loss,
            "cycles": cycles_log,
        }
        history_path.parent.mkdir(parents=True, exist_ok=True)
        history_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

        if max_cycles > 0 and cycle >= max_cycles:
            break
        if minutes > 0 and time.monotonic() >= deadline:
            break
        if sleep_between_cycles_sec > 0:
            time.sleep(min(sleep_between_cycles_sec, max(0.0, deadline - time.monotonic())))

    return summary
