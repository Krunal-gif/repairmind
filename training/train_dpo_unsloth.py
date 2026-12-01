#!/usr/bin/env python3
"""Phase 2: Direct Preference Optimization (DPO) for REPAIRMIND safety & question discipline.

Runs after SFT (`train_qlora_unsloth.py`) on a free Colab T4 / Kaggle GPU using
`data/repairmind_dpo.jsonl` to penalize unsafe DIY advice and premature guessing.
"""

from __future__ import annotations

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="DPO alignment for REPAIRMIND")
    parser.add_argument("--sft-adapter", default="outputs/repairmind-sft/lora_adapter")
    parser.add_argument("--dpo-file", default="data/repairmind_dpo.jsonl")
    parser.add_argument("--output-dir", default="outputs/repairmind-dpo")
    parser.add_argument("--gguf-dir", default="exports")
    parser.add_argument("--max-seq-length", type=int, default=2048)
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--beta", type=float, default=0.1)
    parser.add_argument("--quantization", default="q4_k_m")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    from datasets import load_dataset
    from trl import DPOConfig, DPOTrainer
    from unsloth import FastLanguageModel, PatchDPOTrainer, is_bfloat16_supported

    PatchDPOTrainer()

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.sft_adapter,
        max_seq_length=args.max_seq_length,
        dtype=None,
        load_in_4bit=True,
    )

    raw_ds = load_dataset("json", data_files={"train": args.dpo_file})["train"]

    def to_dpo_text(row: dict) -> dict:
        prompt_text = tokenizer.apply_chat_template(
            row["prompt"], tokenize=False, add_generation_prompt=True
        )
        return {
            "prompt": prompt_text,
            "chosen": row["chosen"] + tokenizer.eos_token,
            "rejected": row["rejected"] + tokenizer.eos_token,
        }

    dpo_ds = raw_ds.map(to_dpo_text, remove_columns=raw_ds.column_names)

    trainer = DPOTrainer(
        model=model,
        ref_model=None,
        tokenizer=tokenizer,
        train_dataset=dpo_ds,
        args=DPOConfig(
            per_device_train_batch_size=1,
            gradient_accumulation_steps=4,
            warmup_ratio=0.1,
            num_train_epochs=args.epochs,
            learning_rate=5e-6,
            beta=args.beta,
            fp16=not is_bfloat16_supported(),
            bf16=is_bfloat16_supported(),
            logging_steps=5,
            optim="adamw_8bit",
            output_dir=args.output_dir,
            report_to="none",
        ),
        max_length=args.max_seq_length,
        max_prompt_length=1024,
    )

    trainer.train()

    gguf_out = Path(args.gguf_dir)
    gguf_out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained_gguf(
        str(gguf_out),
        tokenizer,
        quantization_method=args.quantization,
    )
    print(f"Exported DPO-aligned GGUF ({args.quantization}) to {gguf_out}")


if __name__ == "__main__":
    main()
