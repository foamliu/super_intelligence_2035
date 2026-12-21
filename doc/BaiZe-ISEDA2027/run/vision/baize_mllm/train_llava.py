"""Training script for baize2b MLLM (LLaVA method, 3 stages)."""

import argparse
import json
import os
import sys
import time

import torch
from torch.utils.data import DataLoader
from transformers import AutoTokenizer, SiglipImageProcessor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_model import build_model, BAIZE2B_PATH, SIGLIP_PATH, IMAGE_TOKEN_ID, NUM_PATCHES
from data_utils import (
    create_stage1_dataset,
    create_stage2_dataset,
    find_tar_pattern,
    IMAGE_TOKEN,
    load_tokenizer,
)

from PIL import Image


def make_image_processor():
    try:
        return SiglipImageProcessor.from_pretrained(SIGLIP_PATH, trust_remote_code=True)
    except Exception:
        return SiglipImageProcessor(
            size={"height": 384, "width": 384},
            image_mean=[0.5, 0.5, 0.5],
            image_std=[0.5, 0.5, 0.5],
        )


class LlavaCollator:
    """Collate samples into batch tensors for Llava training.

    Expands the single <image> placeholder to NUM_PATCHES image tokens
    so that n_image_tokens == n_image_features (checked by get_placeholder_mask).
    """

    def __init__(self, tokenizer, image_processor, max_length=2048, image_token_id=IMAGE_TOKEN_ID, num_patches=NUM_PATCHES):
        self.tokenizer = tokenizer
        self.image_processor = image_processor
        self.max_length = max_length
        self.image_token_id = image_token_id
        self.num_patches = num_patches

    def __call__(self, samples):
        if not samples or len(samples) == 0:
            return None

        flat_samples = []
        for s in samples:
            if isinstance(s, list):
                flat_samples.extend(s)
            else:
                flat_samples.append(s)

        if not flat_samples:
            return None

        batch_input_ids = []
        batch_labels = []
        batch_pixel_values = []
        batch_attention_masks = []

        for sample in flat_samples:
            image = sample["image"]
            conversation = sample["conversation"]

            try:
                text = self.tokenizer.apply_chat_template(
                    conversation,
                    tokenize=False,
                    add_generation_prompt=False,
                )
            except Exception:
                continue

            enc = self.tokenizer(
                text,
                truncation=True,
                max_length=self.max_length,
                return_tensors="pt",
                padding=False,
            )
            input_ids = enc["input_ids"][0]
            attention_mask = enc["attention_mask"][0]

            try:
                pixel_values = self.image_processor(image, return_tensors="pt")["pixel_values"][0]
            except Exception:
                continue

            # Expand single image token to num_patches tokens
            image_positions = (input_ids == self.image_token_id).nonzero(as_tuple=True)[0]
            if len(image_positions) == 0:
                continue
            if len(image_positions) > 1:
                input_ids = input_ids[input_ids != self.image_token_id]
                attention_mask = attention_mask[attention_mask != 0] if attention_mask.sum() < len(attention_mask) else attention_mask
                image_positions = torch.tensor([], dtype=torch.long)

            # Find the single image token position and expand
            img_pos = (input_ids == self.image_token_id).nonzero(as_tuple=True)[0]
            if len(img_pos) == 0:
                continue

            img_pos = img_pos[0].item()
            prefix_ids = input_ids[:img_pos]
            suffix_ids = input_ids[img_pos + 1:]
            prefix_mask = attention_mask[:img_pos]
            suffix_mask = attention_mask[img_pos + 1:]

            expanded_image_ids = torch.full((self.num_patches,), self.image_token_id, dtype=input_ids.dtype)
            expanded_image_mask = torch.ones(self.num_patches, dtype=attention_mask.dtype)

            input_ids = torch.cat([prefix_ids, expanded_image_ids, suffix_ids])
            attention_mask = torch.cat([prefix_mask, expanded_image_mask, suffix_mask])

            # Truncate if too long (keep image tokens intact)
            if input_ids.size(0) > self.max_length:
                input_ids = input_ids[:self.max_length]
                attention_mask = attention_mask[:self.max_length]

            # Labels: train on all tokens except image tokens and padding
            labels = input_ids.clone()
            labels[input_ids == self.image_token_id] = -100
            labels[attention_mask == 0] = -100

            batch_input_ids.append(input_ids)
            batch_labels.append(labels)
            batch_pixel_values.append(pixel_values)
            batch_attention_masks.append(attention_mask)

        if not batch_input_ids:
            return None

        max_len = max(x.size(0) for x in batch_input_ids)
        pad_id = self.tokenizer.pad_token_id if self.tokenizer.pad_token_id is not None else 0

        padded_input_ids = torch.full((len(batch_input_ids), max_len), pad_id, dtype=torch.long)
        padded_labels = torch.full((len(batch_input_ids), max_len), -100, dtype=torch.long)
        padded_attention_mask = torch.zeros((len(batch_input_ids), max_len), dtype=torch.long)

        for i in range(len(batch_input_ids)):
            L = batch_input_ids[i].size(0)
            padded_input_ids[i, :L] = batch_input_ids[i]
            padded_labels[i, :L] = batch_labels[i]
            padded_attention_mask[i, :L] = batch_attention_masks[i]

        pixel_values = torch.stack(batch_pixel_values)

        return {
            "input_ids": padded_input_ids,
            "attention_mask": padded_attention_mask,
            "pixel_values": pixel_values,
            "labels": padded_labels,
        }


def setup_stage1(model):
    """Stage 1: Freeze everything except projector."""
    for param in model.parameters():
        param.requires_grad = False

    for param in model.model.multi_modal_projector.parameters():
        param.requires_grad = True

    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in model.parameters())
    print(f"Stage 1: Trainable params: {trainable/1e6:.1f}M / {total/1e9:.3f}B ({100*trainable/total:.3f}%)")


def setup_stage_finetune(model, use_lora=True, lora_rank=64, lora_alpha=128):
    """Stage 1.5/2: Freeze vision, train LLM (LoRA or full) + projector."""
    for param in model.parameters():
        param.requires_grad = False

    for param in model.model.multi_modal_projector.parameters():
        param.requires_grad = True

    if use_lora:
        from peft import LoraConfig, get_peft_model

        llm = model.model.language_model
        lora_config = LoraConfig(
            r=lora_rank,
            lora_alpha=lora_alpha,
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
            lora_dropout=0.05,
            bias="none",
            task_type="CAUSAL_LM",
        )

        llm = get_peft_model(llm, lora_config)
        model.model.language_model = llm

        for name, param in llm.named_parameters():
            if "lora" in name.lower():
                param.requires_grad = True
    else:
        for param in model.model.language_model.parameters():
            param.requires_grad = True

    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in model.parameters())
    print(f"Stage (LoRA={use_lora}): Trainable params: {trainable/1e6:.1f}M / {total/1e9:.3f}B ({100*trainable/total:.3f}%)")


def train_one_epoch(model, dataloader, optimizer, device, stage, max_steps=None, log_interval=10, grad_accum=1, save_fn=None, save_interval=1000):
    model.train()
    total_loss = 0.0
    num_batches = 0
    optimizer.zero_grad()

    step = 0
    for batch in dataloader:
        if batch is None:
            continue
        if max_steps is not None and step >= max_steps:
            break

        try:
            batch = {k: v.to(device) for k, v in batch.items()}

            outputs = model(**batch)
            loss = outputs.loss / grad_accum
            loss.backward()

            if (step + 1) % grad_accum == 0:
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                optimizer.zero_grad()

            total_loss += loss.item() * grad_accum
            num_batches += 1
            step += 1

            if step % log_interval == 0:
                avg_loss = total_loss / num_batches
                gpu_mem = torch.cuda.max_memory_allocated() / 1e9
                print(f"[Stage {stage}] Step {step} | Loss: {avg_loss:.4f} | LR: {optimizer.param_groups[0]['lr']:.2e} | GPU: {gpu_mem:.1f}GB | {time.strftime('%H:%M:%S')}", flush=True)

            if save_fn is not None and step > 0 and step % save_interval == 0:
                save_fn(step)

        except torch.cuda.OutOfMemoryError:
            print(f"OOM at step {step}, skipping. GPU: {torch.cuda.max_memory_allocated()/1e9:.1f}GB", flush=True)
            torch.cuda.empty_cache()
            optimizer.zero_grad()
            continue
        except Exception as e:
            print(f"Error at step {step}: {e}", flush=True)
            optimizer.zero_grad()
            continue

    return total_loss / max(num_batches, 1)


def main():
    parser = argparse.ArgumentParser(description="Train baize2b MLLM")
    parser.add_argument("--stage", type=str, choices=["1", "1.5", "2"], required=True)
    parser.add_argument("--data-dir", type=str, required=True)
    parser.add_argument("--output-dir", type=str, required=True)
    parser.add_argument("--init-from", type=str, default=None)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--grad-accum", type=int, default=8)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--max-length", type=int, default=2048)
    parser.add_argument("--max-steps", type=int, default=None)
    parser.add_argument("--use-lora", action="store_true", default=True)
    parser.add_argument("--no-lora", dest="use_lora", action="store_false")
    parser.add_argument("--lora-rank", type=int, default=64)
    parser.add_argument("--device", type=str, default="cuda:0")
    parser.add_argument("--num-workers", type=int, default=4)
    parser.add_argument("--save-interval", type=int, default=2000)

    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    device = torch.device(args.device)
    torch.cuda.set_device(device)

    print("Loading tokenizer...", flush=True)
    tokenizer = load_tokenizer()

    print("Loading image processor...", flush=True)
    image_processor = make_image_processor()

    if args.init_from:
        print(f"Loading model from {args.init_from}...", flush=True)
        from transformers import LlavaForConditionalGeneration
        model = LlavaForConditionalGeneration.from_pretrained(
            args.init_from, torch_dtype=torch.bfloat16, trust_remote_code=True
        )
    else:
        print("Building model from scratch...", flush=True)
        model = build_model(dtype=torch.bfloat16)

    model = model.to(device)
    model.config.use_cache = False

    if hasattr(model, "gradient_checkpointing_enable"):
        model.gradient_checkpointing_enable()

    stage_num = float(args.stage)
    if stage_num == 1.0:
        setup_stage1(model)
    else:
        setup_stage_finetune(model, use_lora=args.use_lora, lora_rank=args.lora_rank, lora_alpha=args.lora_rank * 2)

    tar_pattern = find_tar_pattern(args.data_dir)
    if not tar_pattern:
        if "{" in args.data_dir or "*.tar" in args.data_dir:
            tar_pattern = args.data_dir
        else:
            print(f"No tar files found in {args.data_dir}")
            return

    print(f"Loading data from: {tar_pattern}", flush=True)

    stage_int = int(stage_num)
    if stage_int <= 1:
        dataset = create_stage1_dataset(tar_pattern, shuffle_buffer=2000)
    else:
        dataset = create_stage2_dataset(tar_pattern, shuffle_buffer=2000)

    collator = LlavaCollator(tokenizer, image_processor, max_length=args.max_length)

    def collate_fn(batch):
        return collator(batch)

    dataloader = DataLoader(
        dataset,
        batch_size=args.batch_size,
        num_workers=args.num_workers,
        collate_fn=collate_fn,
        pin_memory=False,
        persistent_workers=args.num_workers > 0,
    )

    trainable_params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(trainable_params, lr=args.lr, weight_decay=0.0)

    def save_fn(step):
        ckpt_path = os.path.join(args.output_dir, f"step{step}")
        os.makedirs(ckpt_path, exist_ok=True)
        model.save_pretrained(ckpt_path, safe_serialization=True)
        tokenizer.save_pretrained(ckpt_path)
        print(f"Saved checkpoint to {ckpt_path}", flush=True)

    print(f"\n{'='*60}", flush=True)
    print(f"Starting Stage {args.stage} training", flush=True)
    print(f"Data: {args.data_dir}", flush=True)
    print(f"Output: {args.output_dir}", flush=True)
    print(f"Batch: {args.batch_size} x {args.grad_accum} = {args.batch_size * args.grad_accum}", flush=True)
    print(f"LR: {args.lr}", flush=True)
    print(f"LoRA: {args.use_lora if stage_num > 1 else 'N/A'}", flush=True)
    print(f"Device: {args.device}", flush=True)
    print(f"{'='*60}\n", flush=True)

    all_losses = []
    for epoch in range(args.epochs):
        print(f"\n--- Epoch {epoch+1}/{args.epochs} ---", flush=True)
        avg_loss = train_one_epoch(
            model,
            dataloader,
            optimizer,
            device,
            stage=args.stage,
            max_steps=args.max_steps,
            grad_accum=args.grad_accum,
            save_fn=save_fn,
            save_interval=args.save_interval,
        )
        all_losses.append(avg_loss)
        print(f"Epoch {epoch+1} avg loss: {avg_loss:.4f}", flush=True)

        ckpt_path = os.path.join(args.output_dir, f"epoch{epoch+1}")
        os.makedirs(ckpt_path, exist_ok=True)
        model.save_pretrained(ckpt_path, safe_serialization=True)
        tokenizer.save_pretrained(ckpt_path)
        print(f"Saved checkpoint to {ckpt_path}", flush=True)

    final_path = os.path.join(args.output_dir, "final")
    os.makedirs(final_path, exist_ok=True)
    model.save_pretrained(final_path, safe_serialization=True)
    tokenizer.save_pretrained(final_path)
    print(f"\nFinal model saved to {final_path}", flush=True)

    log = {
        "stage": args.stage,
        "data_dir": args.data_dir,
        "output_dir": args.output_dir,
        "batch_size": args.batch_size,
        "grad_accum": args.grad_accum,
        "lr": args.lr,
        "epochs": args.epochs,
        "losses": all_losses,
        "use_lora": args.use_lora if stage_num > 1 else None,
    }
    with open(os.path.join(args.output_dir, "training_log.json"), "w") as f:
        json.dump(log, f, indent=2)

    print("Training complete!", flush=True)


if __name__ == "__main__":
    main()
