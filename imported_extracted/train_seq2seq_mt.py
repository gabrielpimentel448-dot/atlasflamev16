"""
Pipeline Completo de Treinamento / Fine-Tuning Seq2Seq (NLLB-200, MarianMT, M2M-100)
com avaliação automática SacreBLEU e chrF++ por época.
"""

import argparse
import numpy as np
import torch
import sacrebleu
from datasets import load_dataset
from transformers import (
    AutoModelForSeq2SeqLM,
    AutoTokenizer,
    DataCollatorForSeq2Seq,
    Seq2SeqTrainer,
    Seq2SeqTrainingArguments,
)


def train_seq2seq(args: argparse.Namespace) -> None:
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForSeq2SeqLM.from_pretrained(args.model)

    if hasattr(tokenizer, "src_lang") and args.src_lang:
        tokenizer.src_lang = args.src_lang
    if hasattr(tokenizer, "tgt_lang") and args.tgt_lang:
        tokenizer.tgt_lang = args.tgt_lang

    data_files = {"train": args.train_file}
    if args.val_file:
        data_files["validation"] = args.val_file

    ext = "json" if args.train_file.endswith((".json", ".jsonl")) else "csv"
    raw_datasets = load_dataset(ext, data_files=data_files)

    def preprocess(examples):
        model_inputs = tokenizer(examples[args.src_col], max_length=args.max_length, truncation=True)
        labels = tokenizer(text_target=examples[args.tgt_col], max_length=args.max_length, truncation=True)
        model_inputs["labels"] = labels["input_ids"]
        return model_inputs

    tokenized = raw_datasets.map(preprocess, batched=True, remove_columns=raw_datasets["train"].column_names)
    data_collator = DataCollatorForSeq2Seq(tokenizer=tokenizer, model=model)

    def compute_metrics(eval_preds):
        preds, labels = eval_preds
        if isinstance(preds, tuple):
            preds = preds[0]
        decoded_preds = [p.strip() for p in tokenizer.batch_decode(preds, skip_special_tokens=True)]
        labels = np.where(labels != -100, labels, tokenizer.pad_token_id)
        flat_refs = [l.strip() for l in tokenizer.batch_decode(labels, skip_special_tokens=True)]
        bleu = sacrebleu.corpus_bleu(decoded_preds, [flat_refs]).score
        chrf = sacrebleu.corpus_chrf(decoded_preds, [flat_refs], word_order=2).score
        return {"bleu": round(bleu, 4), "chrf++": round(chrf, 4)}

    training_args = Seq2SeqTrainingArguments(
        output_dir=args.output_dir,
        eval_strategy="epoch" if "validation" in tokenized else "no",
        save_strategy="epoch",
        learning_rate=args.lr,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        weight_decay=0.01,
        num_train_epochs=args.epochs,
        predict_with_generate=True,
        generation_max_length=args.max_length,
        fp16=torch.cuda.is_available() and not args.no_fp16,
        logging_steps=20,
        save_total_limit=2,
        load_best_model_at_end=("validation" in tokenized),
        metric_for_best_model="chrf++",
        report_to="none",
    )

    trainer = Seq2SeqTrainer(
        model=model,
        args=training_args,
        train_dataset=tokenized["train"],
        eval_dataset=tokenized.get("validation"),
        processing_class=tokenizer,
        data_collator=data_collator,
        compute_metrics=compute_metrics if "validation" in tokenized else None,
    )
    trainer.train()
    trainer.save_model(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)
    print(f"[Train-Seq2Seq] Checkpoint salvo em: {args.output_dir}")


def main():
    parser = argparse.ArgumentParser(description="Fine-Tuning de NLLB-200 / MarianMT / M2M-100")
    parser.add_argument("--model", default="facebook/nllb-200-distilled-600M")
    parser.add_argument("--train-file", required=True)
    parser.add_argument("--val-file", default=None)
    parser.add_argument("--src-col", default="source")
    parser.add_argument("--tgt-col", default="target")
    parser.add_argument("--src-lang", default="eng_Latn")
    parser.add_argument("--tgt-lang", default="por_Latn")
    parser.add_argument("--output-dir", default="./checkpoints/seq2seq_mt")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--grad-accum", type=int, default=2)
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--max-length", type=int, default=256)
    parser.add_argument("--no-fp16", action="store_true")
    train_seq2seq(parser.parse_args())


if __name__ == "__main__":
    main()
