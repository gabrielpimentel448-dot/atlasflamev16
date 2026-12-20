"""
AtlasFlame Training & Fine-Tuning Studio:
1) Exporta datasets paralelos (JSONL chat-format p/ LoRA Qwen/Hunyuan + TSV p/ NLLB/Marian)
   a partir do corpus semente, memória aprendida pelo usuário e cache SQLite TM.
2) Executa Calibração Contrastiva de Embeddings do AtlasFlameTransformerCore em NumPy puro (roda em CPU agora).
3) Gera e executa pipeline de Fine-Tuning LoRA (PyTorch + HuggingFace PEFT/Transformers) quando torch/peft estão instalados.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import numpy as np

from atlasflame.neural.tokenizer import AtlasFlameBPETokenizer
from atlasflame.neural.transformer_core import AtlasFlameTransformerCore


def collect_parallel_pairs(
    corpus_seed_path: Path | None = None,
    user_memory_path: Path | None = None,
    sqlite_cache_path: Path | None = None,
) -> list[dict[str, str]]:
    pairs: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()

    def _add(src_lang: str, src: str, tgt: str) -> None:
        s, t = src.strip(), tgt.strip()
        if not s or not t or (s, t) in seen:
            return
        seen.add((s, t))
        pairs.append({"src_lang": src_lang, "src": s, "tgt": t})

    for p in (corpus_seed_path, user_memory_path):
        if p and p.exists():
            for item in json.loads(p.read_text(encoding="utf-8")):
                _add(item.get("src_lang", "auto"), item.get("src", ""), item.get("tgt", ""))

    if sqlite_cache_path and sqlite_cache_path.exists():
        conn = sqlite3.connect(str(sqlite_cache_path))
        try:
            for row in conn.execute("SELECT src_lang, src_text, tgt_text FROM translations"):
                _add(str(row[0]), str(row[1]), str(row[2]))
        except Exception:
            pass
        finally:
            conn.close()

    return pairs


def export_training_datasets(pairs: list[dict[str, str]], output_dir: Path) -> dict[str, str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = output_dir / "atlasflame_lora_dataset.jsonl"
    tsv_path = output_dir / "atlasflame_seq2seq_dataset.tsv"

    with jsonl_path.open("w", encoding="utf-8") as fj, tsv_path.open("w", encoding="utf-8") as ft:
        ft.write("src_lang\tsrc_text\ttgt_text\n")
        for item in pairs:
            chat_row = {
                "messages": [
                    {"role": "system", "content": "Você é o AtlasFlame AI, tradutor especialista para Português do Brasil."},
                    {"role": "user", "content": f"Traduza ({item['src_lang']} -> pt-BR): {item['src']}"},
                    {"role": "assistant", "content": item["tgt"]},
                ]
            }
            fj.write(json.dumps(chat_row, ensure_ascii=False) + "\n")
            ft.write(f"{item['src_lang']}\t{item['src'].replace(chr(9), ' ')}\t{item['tgt'].replace(chr(9), ' ')}\n")

    return {"jsonl_lora": str(jsonl_path), "tsv_seq2seq": str(tsv_path), "total_pairs": len(pairs)}


def calibrate_ignis_embeddings(
    pairs: list[dict[str, str]],
    tokenizer: AtlasFlameBPETokenizer,
    core: AtlasFlameTransformerCore,
    epochs: int = 8,
    lr: float = 0.08,
    save_weights_path: Path | None = None,
) -> dict:
    """
    Calibração Contrastiva Real em NumPy sobre o espaço de embeddings do AtlasFlameTransformerCore:
    aproxima os vetores médios de pares paralelos (src, tgt) aumentando a similaridade cross-lingual.
    """
    if not pairs:
        return {"epochs": 0, "before_sim": 0.0, "after_sim": 0.0}

    encoded = [(tokenizer.encode(p["src"], add_special=False), tokenizer.encode(p["tgt"], add_special=False)) for p in pairs]
    encoded = [(s, t) for s, t in encoded if s and t]

    def _avg_cos() -> float:
        vals = []
        for s_ids, t_ids in encoded:
            sv = np.mean(core.embeddings[[i % core.vocab_size for i in s_ids]], axis=0)
            tv = np.mean(core.embeddings[[i % core.vocab_size for i in t_ids]], axis=0)
            vals.append(float(np.dot(sv, tv) / ((np.linalg.norm(sv) * np.linalg.norm(tv)) + 1e-9)))
        return round(float(np.mean(vals)), 4)

    before = _avg_cos()
    for _ in range(epochs):
        for s_ids, t_ids in encoded:
            s_idx = [i % core.vocab_size for i in s_ids]
            t_idx = [i % core.vocab_size for i in t_ids]
            sv = np.mean(core.embeddings[s_idx], axis=0)
            tv = np.mean(core.embeddings[t_idx], axis=0)
            diff = tv - sv
            core.embeddings[s_idx] += (lr / len(s_idx)) * diff
            core.embeddings[t_idx] -= (lr / len(t_idx)) * diff
    after = _avg_cos()

    if save_weights_path:
        save_weights_path.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(str(save_weights_path), embeddings=core.embeddings)

    return {
        "pairs_used": len(encoded),
        "epochs": epochs,
        "before_cross_lingual_cosine": before,
        "after_cross_lingual_cosine": after,
        "gain": round(after - before, 4),
        "weights_saved": str(save_weights_path) if save_weights_path else None,
    }


def run_pytorch_lora_finetune(
    dataset_jsonl: Path,
    base_model: str = "tencent/HY-MT1.5-1.8B",
    output_dir: Path = Path("models/atlasflame_lora"),
    epochs: int = 2,
    lr: float = 2e-4,
) -> dict:
    """
    Pipeline real de Fine-Tuning LoRA (PyTorch + PEFT + Transformers).
    Executa automaticamente quando torch, transformers e peft estão instalados na máquina do usuário.
    """
    try:
        import torch
        from peft import LoraConfig, get_peft_model
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as exc:
        raise RuntimeError(
            "Para Fine-Tuning LoRA em GPU/PyTorch instale: pip install torch transformers peft accelerate"
        ) from exc

    rows = [json.loads(line) for line in dataset_jsonl.read_text(encoding="utf-8").splitlines() if line.strip()]
    tokenizer = AutoTokenizer.from_pretrained(base_model)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    dtype = torch.bfloat16 if torch.cuda.is_available() else torch.float32
    model = AutoModelForCausalLM.from_pretrained(base_model, torch_dtype=dtype, device_map="auto")
    lora_cfg = LoraConfig(r=16, lora_alpha=32, target_modules=["q_proj", "v_proj"], lora_dropout=0.05, task_type="CAUSAL_LM")
    model = get_peft_model(model, lora_cfg)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr)

    model.train()
    last_loss = 0.0
    for _ in range(epochs):
        for row in rows:
            text = tokenizer.apply_chat_template(row["messages"], tokenize=False)
            enc = tokenizer(text, return_tensors="pt", truncation=True, max_length=512).to(model.device)
            out = model(**enc, labels=enc["input_ids"])
            out.loss.backward()
            optimizer.step()
            optimizer.zero_grad()
            last_loss = float(out.loss.item())

    output_dir.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(output_dir))
    tokenizer.save_pretrained(str(output_dir))
    return {"trained": True, "base_model": base_model, "output_dir": str(output_dir), "final_loss": round(last_loss, 4)}
