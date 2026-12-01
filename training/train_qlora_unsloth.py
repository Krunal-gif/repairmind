#!/usr/bin/env python3
"""Phase 1: Supervised Fine-Tuning (QLoRA) for REPAIRMIND using Unsloth.

Designed to run on free cloud GPUs (Google Colab T4 15GB VRAM or Kaggle P100/T4)
since local Windows 10 (8GB RAM, Intel iGPU) cannot fine-tune 1.7B-4B models.
Exports LoRA adapters and quantized GGUF (Q4_K_M / Q8_0) for Ollama.
"""

from __future__ import annotations

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fine-tune REPAIRMIND with Unsloth QLoRA")
    parser.add_argument(
        "--base-model",
        default="unsloth/Qwen3-1.7B",
        help="Hugging Face model ID (e.g., unsloth/Qwen3-1.7B or unsloth/Qwen3-4B)",
    )
    parser.add_argument("--train-file", default="data/repairmind_train.jsonl")
    parser.add_argument("--val-file", default="data/repairmind_val.jsonl")
    parser.add_argument("--output-dir", default="outputs/repairmind-sft")
    parser.add_argument("--gguf-dir", default="exports")
    parser.add_argument("--max-seq-length", type=int, default=2048)
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=16)
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--grad-accum", type=int, default=4)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument(
        "--quantization",
        default="q4_k_m",
        choices=["q4_k_m", "q5_k_m", "q8_0", "f16"],
        help="GGUF export quantization method for Ollama",
    )
    parser.add_argument("--skip-gguf", action="store_true", help="Only save LoRA adapters")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # Imported inside main so --help works locally on CPU-only machines without GPU libs
    import torch
    from datasets import load_dataset
    from transformers import TrainingArguments
    from trl import SFTTrainer
    from unsloth import FastLanguageModel, is_bfloat16_supported

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.base_model,
        max_seq_length=args.max_seq_length,
        dtype=None,
        load_in_4bit=True,
    )

    model = FastLanguageModel.get_peft_model(
        model,
        r=args.lora_r,
        target_modules=[
            "q_proj",
            "k_proj",
            "v_proj",
            "o_proj",
            "gate_proj",
            "up_proj",
            "down_proj",
        ],
        lora_alpha=args.lora_alpha,
        lora_dropout=0,
        bias="none",
        use_gradient_checkpointing="unsloth",
        random_state=3407,
    )

    dataset = load_dataset(
        "json",
        data_files={"train": args.train_file, "validation": args.val_file},
    )

    def format_messages(batch: dict) -> dict:
        texts = [
            tokenizer.apply_chat_template(
                msgs, tokenize=False, add_generation_prompt=False
            )
            for msgs in batch["messages"]
        ]
        return {"text": texts}

    dataset = dataset.map(format_messages, batched=True, remove_columns=dataset["train"].column_names)

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=dataset["train"],
        eval_dataset=dataset["validation"],
        dataset_text_field="text",
        max_seq_length=args.max_seq_length,
        dataset_num_proc=2,
        packing=False,
        args=TrainingArguments(
            per_device_train_batch_size=args.batch_size,
            per_device_eval_batch_size=args.batch_size,
            gradient_accumulation_steps=args.grad_accum,
            warmup_ratio=0.05,
            num_train_epochs=args.epochs,
            learning_rate=args.lr,
            fp16=not is_bfloat16_supported(),
            bf16=is_bfloat16_supported(),
            logging_steps=10,
            eval_strategy="steps",
            eval_steps=50,
            save_strategy="steps",
            save_steps=100,
            optim="adamw_8bit",
            weight_decay=0.01,
            lr_scheduler_type="cosine",
            seed=3407,
            output_dir=args.output_dir,
            report_to="none",
        ),
    )

    trainer.train()

    lora_path = Path(args.output_dir) / "lora_adapter"
    model.save_pretrained(str(lora_path))
    tokenizer.save_pretrained(str(lora_path))
    print(f"Saved LoRA adapter to {lora_path}")

    if not args.skip_gguf:
        gguf_out = Path(args.gguf_dir)
        gguf_out.mkdir(parents=True, exist_ok=True)
        model.save_pretrained_gguf(
            str(gguf_out),
            tokenizer,
            quantization_method=args.quantization,
        )
        print(f"Exported GGUF ({args.quantization}) to {gguf_out}")


if __name__ == "__main__":
    main()
