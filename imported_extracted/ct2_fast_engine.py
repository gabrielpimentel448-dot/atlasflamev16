"""
Inferência Ultrarrápida com OpenNMT CTranslate2 (C++ / INT8 / AVX2 / CUDA).
"""

import argparse
import subprocess
from pathlib import Path
from typing import List
import ctranslate2
import transformers


def convert_hf_model_to_ct2(
    hf_model: str = "facebook/nllb-200-distilled-600M",
    output_dir: str = "./ct2_nllb_int8",
    quantization: str = "int8",
) -> Path:
    out_path = Path(output_dir)
    if (out_path / "model.bin").exists():
        return out_path
    cmd = [
        "ct2-transformers-converter",
        "--model", hf_model,
        "--output_dir", str(out_path),
        "--quantization", quantization,
        "--force",
    ]
    subprocess.run(cmd, check=True)
    return out_path


class FastCT2Translator:
    def __init__(
        self,
        ct2_model_dir: str,
        tokenizer_name: str = "facebook/nllb-200-distilled-600M",
        device: str = "auto",
        compute_type: str = "int8",
    ):
        self.translator = ctranslate2.Translator(
            ct2_model_dir, device=device, compute_type=compute_type, inter_threads=4, intra_threads=4
        )
        self.tokenizer = transformers.AutoTokenizer.from_pretrained(tokenizer_name)

    def translate(
        self,
        texts: List[str],
        src_lang: str = "eng_Latn",
        tgt_lang: str = "por_Latn",
        beam_size: int = 4,
    ) -> List[str]:
        self.tokenizer.src_lang = src_lang
        source_tokens = [self.tokenizer.convert_ids_to_tokens(self.tokenizer.encode(t)) for t in texts]
        results = self.translator.translate_batch(
            source_tokens, target_prefix=[[tgt_lang]] * len(texts), beam_size=beam_size, max_decoding_length=512
        )
        return [
            self.tokenizer.decode(self.tokenizer.convert_tokens_to_ids(res.hypotheses[0][1:]))
            for res in results
        ]


def main():
    parser = argparse.ArgumentParser(description="Motor Rápido CTranslate2 para NLLB-200")
    parser.add_argument("--convert", action="store_true")
    parser.add_argument("--hf-model", default="facebook/nllb-200-distilled-600M")
    parser.add_argument("--ct2-dir", default="./ct2_nllb_int8")
    parser.add_argument("--src", default="eng_Latn")
    parser.add_argument("--tgt", default="por_Latn")
    parser.add_argument("--text", default="CTranslate2 accelerates Transformer inference massively.")
    args = parser.parse_args()

    if args.convert:
        convert_hf_model_to_ct2(args.hf_model, args.ct2_dir)
    engine = FastCT2Translator(args.ct2_dir, args.hf_model)
    print("Tradução:", engine.translate([args.text], args.src, args.tgt)[0])


if __name__ == "__main__":
    main()
