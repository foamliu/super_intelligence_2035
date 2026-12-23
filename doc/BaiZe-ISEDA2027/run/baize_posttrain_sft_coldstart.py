#!/usr/bin/env python3
"""baize_posttrain_sft_coldstart.py — SFT cold-start for BaiZe-2B (NemotronH).

Teaches base model instruction following + output format:
  - Math: reasoning + \\boxed{answer}
  - Code: ```python ... ``` blocks

Uses HF transformers with trust_remote_code for NemotronH hybrid architecture.
sdpa attention + grad_checkpointing for memory efficiency.

Usage:
  python baize_posttrain_sft_coldstart.py --smoke
  python baize_posttrain_sft_coldstart.py --epochs 3
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
from pathlib import Path

sys.modules["mamba_ssm"] = None
sys.modules["causal_conv1d"] = None
sys.modules["causal_conv1d_cuda"] = None

import torch
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader

logger = logging.getLogger("baize2b_sft")

MODEL_PATH = "/nas_data/app.e0031982/models/baize2b/hf_iter_480000/"
DEFAULT_DATA = "sft_coldstart_data.jsonl"
DEFAULT_OUTPUT = "rl_baize2b_runs/baize2b_sft_coldstart"


class SFTDataset(Dataset):
    def __init__(self, data_path: str, tokenizer, max_len: int = 2048):
        self.records = []
        with open(data_path) as f:
            for line in f:
                self.records.append(json.loads(line))
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self):
        return len(self.records)

    def __getitem__(self, idx):
        record = self.records[idx]

        if "text" in record and "prompt_text" in record:
            full_text = record["text"]
            prompt_text = record["prompt_text"]
        else:
            messages = record["messages"]

            # Use the tokenizer's chat template (DeepSeek-V4.1-Flash format)
            # Build full conversation
            full_text = self.tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=False,
            )

            # Build prompt-only text (for masking)
            prompt_messages = messages[:-1]  # all but assistant
            prompt_text = self.tokenizer.apply_chat_template(
                prompt_messages,
                tokenize=False,
                add_generation_prompt=True,
            )

        # Tokenize
        full_ids = self.tokenizer(
            full_text,
            truncation=True,
            max_length=self.max_len,
            return_tensors="pt",
        )["input_ids"][0]

        prompt_ids = self.tokenizer(
            prompt_text,
            truncation=True,
            max_length=self.max_len,
            return_tensors="pt",
        )["input_ids"][0]

        # Labels: mask prompt tokens with -100, keep assistant tokens
        labels = full_ids.clone()
        prompt_len = min(len(prompt_ids), len(full_ids))
        labels[:prompt_len] = -100

        return {
            "input_ids": full_ids,
            "labels": labels,
            "attention_mask": torch.ones_like(full_ids),
        }


def collate_fn(batch, pad_token_id):
    max_len = max(len(b["input_ids"]) for b in batch)
    input_ids = []
    labels = []
    attention_mask = []
    for b in batch:
        pad_len = max_len - len(b["input_ids"])
        input_ids.append(torch.cat([b["input_ids"], torch.full((pad_len,), pad_token_id, dtype=b["input_ids"].dtype)]))
        labels.append(torch.cat([b["labels"], torch.full((pad_len,), -100, dtype=b["labels"].dtype)]))
        attention_mask.append(torch.cat([b["attention_mask"], torch.zeros(pad_len, dtype=b["attention_mask"].dtype)]))
    return {
        "input_ids": torch.stack(input_ids),
        "labels": torch.stack(labels),
        "attention_mask": torch.stack(attention_mask),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-path", default=MODEL_PATH)
    parser.add_argument("--data", default=DEFAULT_DATA)
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--grad-accum", type=int, default=8)
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--warmup-ratio", type=float, default=0.05)
    parser.add_argument("--max-len", type=int, default=2048)
    parser.add_argument("--save-freq", type=int, default=0, help="save every N steps (0=only at end)")
    parser.add_argument("--log-freq", type=int, default=10)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if args.smoke:
        args.epochs = 1
        args.batch_size = 2
        args.grad_accum = 1
        args.log_freq = 1

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )

    torch.manual_seed(args.seed)
    os.makedirs(args.output_dir, exist_ok=True)

    logger.info(f"Loading tokenizer from {args.model_path}")
    from transformers import AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(args.model_path, trust_remote_code=True)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token_id = tokenizer.eos_token_id

    logger.info(f"Chat template: {'present' if tokenizer.chat_template else 'NONE'}")
    logger.info(f"Chat template length: {len(tokenizer.chat_template) if tokenizer.chat_template else 0}")

    logger.info(f"Loading dataset from {args.data}")
    dataset = SFTDataset(args.data, tokenizer, max_len=args.max_len)
    logger.info(f"Dataset size: {len(dataset)}")

    # Verify a sample
    sample = dataset[0]
    sample_text = tokenizer.decode(sample["input_ids"])
    n_labels = (sample["labels"] != -100).sum().item()
    logger.info(f"Sample input_ids len={len(sample['input_ids'])}, label tokens={n_labels}")
    logger.info(f"Sample text (first 300 chars): {sample_text[:300]}")

    dataloader = DataLoader(
        dataset,
        batch_size=args.batch_size,
        shuffle=True,
        collate_fn=lambda b: collate_fn(b, tokenizer.pad_token_id),
        num_workers=0,
    )

    logger.info(f"Loading model from {args.model_path}")
    from transformers import AutoModelForCausalLM
    model = AutoModelForCausalLM.from_pretrained(
        args.model_path,
        torch_dtype=torch.bfloat16,
        trust_remote_code=True,
        attn_implementation="sdpa",
    )
    model.gradient_checkpointing_enable()
    model.config.use_cache = False
    model.to(args.device)
    model.train()
    logger.info(f"Model loaded: {model.__class__.__name__}, params={sum(p.numel() for p in model.parameters())/1e9:.2f}B")

    # Optimizer + scheduler
    from transformers import get_cosine_schedule_with_warmup
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    total_steps = len(dataloader) * args.epochs // args.grad_accum
    warmup_steps = max(1, int(total_steps * args.warmup_ratio))
    scheduler = get_cosine_schedule_with_warmup(optimizer, warmup_steps, total_steps)
    logger.info(f"Total optimizer steps: {total_steps}, warmup: {warmup_steps}")

    # Training loop
    global_step = 0
    micro_step = 0
    metrics_log = []
    t0 = time.time()

    for epoch in range(args.epochs):
        for batch in dataloader:
            input_ids = batch["input_ids"].to(args.device)
            labels = batch["labels"].to(args.device)
            attention_mask = batch["attention_mask"].to(args.device)

            outputs = model(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
            loss = outputs.loss / args.grad_accum
            loss.backward()

            micro_step += 1
            if micro_step % args.grad_accum == 0:
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                scheduler.step()
                optimizer.zero_grad()
                global_step += 1

                if global_step % args.log_freq == 0 or global_step == 1:
                    elapsed = time.time() - t0
                    lr = scheduler.get_last_lr()[0]
                    gn = sum(p.grad.norm().item() ** 2 for p in model.parameters() if p.grad is not None) ** 0.5
                    loss_val = loss.item() * args.grad_accum
                    logger.info(
                        f"epoch {epoch+1}/{args.epochs} step {global_step}/{total_steps} "
                        f"loss={loss_val:.4f} lr={lr:.2e} gn={gn:.3f} "
                        f"{elapsed/(global_step):.1f}s/step"
                    )
                    metrics_log.append({
                        "step": global_step,
                        "epoch": epoch + 1,
                        "loss": loss_val,
                        "lr": lr,
                        "grad_norm": gn,
                        "elapsed_sec": elapsed,
                    })

                if args.save_freq > 0 and global_step % args.save_freq == 0:
                    save_path = os.path.join(args.output_dir, f"global_step_{global_step}")
                    model.save_pretrained(save_path)
                    tokenizer.save_pretrained(save_path)
                    logger.info(f"Checkpoint saved -> {save_path}")

    # Save final model
    save_path = os.path.join(args.output_dir, "final")
    model.save_pretrained(save_path)
    tokenizer.save_pretrained(save_path)
    logger.info(f"Final model saved -> {save_path}")

    # Save metrics
    metrics_path = os.path.join(args.output_dir, "sft_metrics.jsonl")
    with open(metrics_path, "w") as f:
        for m in metrics_log:
            f.write(json.dumps(m) + "\n")
    logger.info(f"Metrics saved -> {metrics_path}")

    # Save summary
    summary = {
        "model_path": args.model_path,
        "data_path": args.data,
        "output_dir": args.output_dir,
        "epochs": args.epochs,
        "batch_size": args.batch_size,
        "grad_accum": args.grad_accum,
        "lr": args.lr,
        "max_len": args.max_len,
        "total_optimizer_steps": global_step,
        "total_examples": len(dataset),
        "final_loss": metrics_log[-1]["loss"] if metrics_log else None,
        "wall_time_sec": time.time() - t0,
    }
    summary_path = os.path.join(args.output_dir, "sft_coldstart_summary.json")
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)
    logger.info(f"Summary saved -> {summary_path}")
    logger.info("DONE. SFT cold-start training complete.")


if __name__ == "__main__":
    main()
