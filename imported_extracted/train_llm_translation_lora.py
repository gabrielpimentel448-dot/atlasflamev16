"""
Pipeline de Fine-Tuning LoRA / QLoRA (4-bit) para LLMs Tradutores Open-Source:
  - Qwen2.5-Instruct, Gemma, Llama-3, Tencent HY-MT, Unbabel Tower, ALMA
"""

import argparse
import torch
from datasets import load_dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    DataCollatorForLanguageModeling,
    Trainer,
    TrainingArguments,
)


def format_translation_sample(source_text: str, target_text: str, src_name: str, tgt_name: str) -> str:
    return (
        f"### Instrução:\nTraduza o texto a seguir de {src_name} para {tgt_name} "
        f"com fidelidade terminológica e fluidez natural.\n\n"
        f"### Origem ({src_name}):\n{source_text}\n\n"
        f"### Tradução ({tgt_name}):\n{target_text}"
    )


def train_lora(args: argparse.Namespace) -> None:
    tokenizer = AutoTokenizer.from_pretrained(args.model, use_fast=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    quant_config = None
    if args.use_4bit:
        quant_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16,
        )

    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        quantization_config=quant_config,
        device_map="auto" if torch.cuda.is_available() else None,
        torch_dtype=torch.float16 if (torch.cuda.is_available() and not args.use_4bit) else None,
    )
    if args.use_4bit:
        model = prepare_model_for_kbit_training(model)

    lora_config = LoraConfig(
        r=args.lora_r,
        lora_alpha=args.lora_alpha,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    ext = "json" if args.train_file.endswith((".json", ".jsonl")) else "csv"
    dataset = load_dataset(ext, data_files={"train": args.train_file})["train"]

    def tokenize_fn(example):
        text = format_translation_sample(
            example[args.src_col], example[args.tgt_col], args.src_name, args.tgt_name
        ) + tokenizer.eos_token
        return tokenizer(text, truncation=True, max_length=args.max_length, padding="max_length")

    tokenized_ds = dataset.map(tokenize_fn, remove_columns=dataset.column_names)
    trainer = Trainer(
        model=model,
        args=TrainingArguments(
            output_dir=args.output_dir,
            num_train_epochs=args.epochs,
            per_device_train_batch_size=args.batch_size,
            gradient_accumulation_steps=args.grad_accum,
            learning_rate=args.lr,
            fp16=torch.cuda.is_available() and not torch.cuda.is_bf16_supported(),
            bf16=torch.cuda.is_available() and torch.cuda.is_bf16_supported(),
            logging_steps=10,
            save_strategy="epoch",
            optim="paged_adamw_8bit" if args.use_4bit else "adamw_torch",
            report_to="none",
        ),
        train_dataset=tokenized_ds,
        data_collator=DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False),
    )
    trainer.train()
    model.save_pretrained(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)
    print(f"[Train-LoRA] Adaptador LoRA salvo em: {args.output_dir}")


def main():
    parser = argparse.ArgumentParser(description="Treinamento LoRA/QLoRA de LLM para Tradução")
    parser.add_argument("--model", default="Qwen/Qwen2.5-3B-Instruct")
    parser.add_argument("--train-file", required=True)
    parser.add_argument("--src-col", default="source")
    parser.add_argument("--tgt-col", default="target")
    parser.add_argument("--src-name", default="Inglês")
    parser.add_argument("--tgt-name", default="Português do Brasil")
    parser.add_argument("--output-dir", default="./checkpoints/llm_translation_lora")
    parser.add_argument("--use-4bit", action="store_true")
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=32)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--grad-accum", type=int, default=4)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--max-length", type=int, default=512)
    train_lora(parser.parse_args())


if __name__ == "__main__":
    main()
