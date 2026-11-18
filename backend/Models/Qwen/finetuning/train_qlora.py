"""Low-memory QLoRA fine-tuning for Qwen3-0.6B.

Designed for a Linux NVIDIA environment such as Google Colab. The script saves
only the LoRA adapter and machine-readable training metrics by default.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

import torch
from datasets import Dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from trl import SFTConfig, SFTTrainer


SYSTEM_PROMPT = (
    "Create only authorized cybersecurity awareness simulation content. "
    "Use fictional scenarios and safe placeholder links. Never request real "
    "passwords, OTPs, financial data, or sensitive personal information."
)


def load_split(csv_path: Path, split: str, tokenizer) -> Dataset:
    records = []
    with csv_path.open("r", encoding="utf-8", newline="") as input_file:
        for row in csv.DictReader(input_file):
            if row["split"] != split:
                continue
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": row["instruction"]},
            ]
            prompt = tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=False,
            )
            records.append(
                {
                    "prompt": prompt,
                    "completion": row["response_json"] + tokenizer.eos_token,
                }
            )
    if not records:
        raise ValueError(f"No {split} rows found in {csv_path}.")
    return Dataset.from_list(records)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("qwen3-email-lora"))
    parser.add_argument("--model", default="Qwen/Qwen3-0.6B")
    parser.add_argument("--epochs", type=float, default=2.0)
    parser.add_argument("--max-length", type=int, default=768)
    parser.add_argument("--learning-rate", type=float, default=1e-4)
    args = parser.parse_args()

    if not torch.cuda.is_available():
        raise RuntimeError("QLoRA training requires a CUDA GPU. Use a Colab GPU runtime.")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    tokenizer = AutoTokenizer.from_pretrained(args.model, use_fast=True)
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"
    train_dataset = load_split(args.dataset, "train", tokenizer)
    validation_dataset = load_split(args.dataset, "validation", tokenizer)

    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.float16,
    )
    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        quantization_config=quantization_config,
        device_map="auto",
        torch_dtype=torch.float16,
    )
    model.config.use_cache = False
    model = prepare_model_for_kbit_training(
        model,
        use_gradient_checkpointing=True,
    )
    model = get_peft_model(
        model,
        LoraConfig(
            r=8,
            lora_alpha=16,
            lora_dropout=0.05,
            bias="none",
            task_type="CAUSAL_LM",
            target_modules=[
                "q_proj",
                "k_proj",
                "v_proj",
                "o_proj",
                "gate_proj",
                "up_proj",
                "down_proj",
            ],
        ),
    )
    for name, param in model.named_parameters():
        if param.requires_grad:
            param.data = param.data.to(torch.float32)
    model.print_trainable_parameters()

    training_args = SFTConfig(
        output_dir=str(args.output_dir / "checkpoints"),
        num_train_epochs=args.epochs,
        learning_rate=args.learning_rate,
        # Qwen3-0.6B QLoRA fits four 768-token examples on a 15 GB T4.
        # Four examples x two accumulation steps preserves effective batch 8
        # while using substantially more of the GPU than batch size one.
        per_device_train_batch_size=4,
        per_device_eval_batch_size=4,
        gradient_accumulation_steps=2,
        gradient_checkpointing=True,
        max_length=args.max_length,
        completion_only_loss=True,
        packing=False,
        # Keep Trainer's GradScaler disabled. Recent Colab T4 images can
        # produce BF16 adapter gradients even with FP16 4-bit compute, and
        # GradScaler cannot unscale BF16 gradients. BitsAndBytes still uses
        # FP16 for the quantized forward pass via bnb_4bit_compute_dtype.
        fp16=False,
        bf16=False,
        optim="paged_adamw_8bit",
        lr_scheduler_type="cosine",
        warmup_ratio=0.05,
        eval_strategy="epoch",
        save_strategy="epoch",
        save_total_limit=2,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        logging_steps=10,
        report_to="none",
        seed=20261118,
        data_seed=20261118,
    )
    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=validation_dataset,
        processing_class=tokenizer,
    )

    train_result = trainer.train()
    evaluation = trainer.evaluate()
    adapter_dir = args.output_dir / "adapter"
    trainer.model.save_pretrained(adapter_dir)
    tokenizer.save_pretrained(adapter_dir)

    eval_loss = float(evaluation.get("eval_loss", float("nan")))
    metrics = {
        "base_model": args.model,
        "training_rows": len(train_dataset),
        "validation_rows": len(validation_dataset),
        "epochs": args.epochs,
        "max_length": args.max_length,
        "learning_rate": args.learning_rate,
        "lora_rank": 8,
        "lora_alpha": 16,
        "train_metrics": train_result.metrics,
        "validation_metrics": evaluation,
        "validation_perplexity": (
            math.exp(eval_loss) if math.isfinite(eval_loss) and eval_loss < 20 else None
        ),
        "log_history": trainer.state.log_history,
    }
    (args.output_dir / "training_metrics.json").write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
