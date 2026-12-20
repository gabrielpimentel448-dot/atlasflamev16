"""
Benchmark Científico de Qualidade de Tradução Open-Source (SacreBLEU + Unbabel COMET).
"""

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Optional


def _fallback_token_f1(hyps: List[str], refs: List[str]) -> float:
    scores = []
    for h, r in zip(hyps, refs):
        ht, rt = set(h.lower().split()), set(r.lower().split())
        if not ht or not rt:
            scores.append(0.0)
            continue
        inter = len(ht & rt)
        p, rec = inter / len(ht), inter / len(rt)
        scores.append(2 * p * rec / (p + rec) if (p + rec) else 0.0)
    return round(100.0 * sum(scores) / max(1, len(scores)), 4)


def compute_lexical_metrics(hypotheses: List[str], references: List[str]) -> Dict[str, Any]:
    if len(hypotheses) != len(references):
        raise ValueError("O número de hipóteses e referências deve ser idêntico.")
    try:
        import sacrebleu
        bleu = sacrebleu.corpus_bleu(hypotheses, [references])
        chrf = sacrebleu.corpus_chrf(hypotheses, [references])
        chrfpp = sacrebleu.corpus_chrf(hypotheses, [references], word_order=2)
        ter = sacrebleu.corpus_ter(hypotheses, [references])
        return {
            "num_segments": len(hypotheses),
            "bleu": round(bleu.score, 4),
            "bleu_signature": str(bleu.get_signature()),
            "chrf": round(chrf.score, 4),
            "chrf++": round(chrfpp.score, 4),
            "ter": round(ter.score, 4),
        }
    except ImportError:
        return {
            "num_segments": len(hypotheses),
            "warning": "sacrebleu não instalado; exibindo Token-F1 aproximado.",
            "approx_token_f1": _fallback_token_f1(hypotheses, references),
        }


def compute_comet_score(
    sources: List[str],
    hypotheses: List[str],
    references: Optional[List[str]] = None,
    comet_model: str = "Unbabel/wmt22-comet-da",
) -> Dict[str, Any]:
    from comet import download_model, load_from_checkpoint
    model = load_from_checkpoint(download_model(comet_model))
    data = [{"src": s, "mt": h, **({"ref": references[i]} if references else {})} for i, (s, h) in enumerate(zip(sources, hypotheses))]
    output = model.predict(data, batch_size=16, gpus=0)
    return {
        "comet_model": comet_model,
        "system_score": round(float(output.system_score), 5),
        "segment_scores_sample": [round(float(x), 4) for x in output.scores[:10]],
    }


def main():
    parser = argparse.ArgumentParser(description="Avaliação Científica de Tradução (BLEU/chrF++/TER/COMET)")
    parser.add_argument("--hyp", required=True)
    parser.add_argument("--ref", required=True)
    parser.add_argument("--src", default=None)
    parser.add_argument("--use-comet", action="store_true")
    parser.add_argument("--comet-model", default="Unbabel/wmt22-comet-da")
    parser.add_argument("--output-json", default=None)
    args = parser.parse_args()

    hyps = [l.strip() for l in Path(args.hyp).read_text(encoding="utf-8").splitlines()]
    refs = [l.strip() for l in Path(args.ref).read_text(encoding="utf-8").splitlines()]
    report: Dict[str, Any] = {"lexical": compute_lexical_metrics(hyps, refs)}
    if args.use_comet:
        if not args.src:
            raise ValueError("Informe --src para usar --use-comet.")
        srcs = [l.strip() for l in Path(args.src).read_text(encoding="utf-8").splitlines()]
        report["neural_comet"] = compute_comet_score(srcs, hyps, refs, args.comet_model)

    formatted = json.dumps(report, ensure_ascii=False, indent=2)
    print(formatted)
    if args.output_json:
        Path(args.output_json).write_text(formatted + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
