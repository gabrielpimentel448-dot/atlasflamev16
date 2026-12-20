"""
Pipeline de Tokenização e Exportação para Produção:
  1) Treina um tokenizador subword Google SentencePiece (Unigram ou BPE) compartilhado (.model/.vocab)
  2) Exporta checkpoints Seq2Seq treinados (NLLB/Marian/M2M100) para CTranslate2 INT8 (CPU rápida)
  3) Exporta checkpoints Hugging Face para ONNX (compatível com Transformers.js no navegador)
"""

import argparse
import subprocess
from pathlib import Path
from typing import List


def train_sentencepiece(
    input_files: List[str],
    model_prefix: str = "./run_spm/spm_shared",
    vocab_size: int = 32000,
    model_type: str = "unigram",
    character_coverage: float = 0.9995,
) -> Path:
    import sentencepiece as spm

    out_prefix = Path(model_prefix)
    out_prefix.parent.mkdir(parents=True, exist_ok=True)
    spm.SentencePieceTrainer.train(
        input=",".join(input_files),
        model_prefix=str(out_prefix),
        vocab_size=vocab_size,
        model_type=model_type,
        character_coverage=character_coverage,
        pad_id=0,
        unk_id=1,
        bos_id=2,
        eos_id=3,
    )
    model_path = Path(f"{out_prefix}.model")
    print(f"[SentencePiece] Tokenizador treinado e salvo em: {model_path}")
    return model_path


def export_to_ctranslate2(model_path: str, output_dir: str, quantization: str = "int8") -> None:
    cmd = [
        "ct2-transformers-converter",
        "--model", model_path,
        "--output_dir", output_dir,
        "--quantization", quantization,
        "--force",
    ]
    print("[Export-CT2] Executando:", " ".join(cmd))
    subprocess.run(cmd, check=True)


def export_to_onnx_browser(model_path: str, output_dir: str) -> None:
    cmd = [
        "optimum-cli",
        "export",
        "onnx",
        "--model", model_path,
        "--task", "text2text-generation-with-past",
        output_dir,
    ]
    print("[Export-ONNX] Executando:", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main():
    parser = argparse.ArgumentParser(description="SentencePiece Trainer + Exportador CT2/ONNX")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_spm = sub.add_parser("train-spm", help="Treina tokenizador SentencePiece")
    p_spm.add_argument("--inputs", nargs="+", required=True)
    p_spm.add_argument("--prefix", default="./run_spm/spm_shared")
    p_spm.add_argument("--vocab-size", type=int, default=32000)
    p_spm.add_argument("--model-type", choices=["unigram", "bpe"], default="unigram")

    p_ct2 = sub.add_parser("export-ct2", help="Exporta modelo HF para CTranslate2 INT8")
    p_ct2.add_argument("--model", required=True)
    p_ct2.add_argument("--output-dir", required=True)
    p_ct2.add_argument("--quantization", default="int8")

    p_onnx = sub.add_parser("export-onnx", help="Exporta modelo HF para ONNX (Navegador/Transformers.js)")
    p_onnx.add_argument("--model", required=True)
    p_onnx.add_argument("--output-dir", required=True)

    args = parser.parse_args()
    if args.cmd == "train-spm":
        train_sentencepiece(args.inputs, args.prefix, args.vocab_size, args.model_type)
    elif args.cmd == "export-ct2":
        export_to_ctranslate2(args.model, args.output_dir, args.quantization)
    elif args.cmd == "export-onnx":
        export_to_onnx_browser(args.model, args.output_dir)


if __name__ == "__main__":
    main()
