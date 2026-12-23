"""Training script for Baize-MLLM (3-stage LLaVA-style training).

Stage 1: Projector alignment (558K) - freeze LLM + vision, train projector
Stage 1.5: Mid-training (3M) - freeze vision, train LLM + projector
Stage 2: Instruction tuning (780K) - freeze vision, train LLM + projector

Usage:
  python baize_mllm_train.py --stage 1 --data_dir /path/to/stage1 --llm_path /path/to/baize2b --vision_path /path/to/siglip
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

import torch
import torch.nn as nn
import webdataset as wds
from torch.utils.data import DataLoader
from transformers import AutoTokenizer, SiglipImageProcessor
from PIL import Image
import io

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent))
from baize_mllm_model import BaizeMLLM

try:
    from torch.optim import AdamW
except ImportError:
    from torch.optim import AdamW


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--stage", type=str, required=True, choices=["1", "1.5", "2"],
                    help="Training stage")
    p.add_argument("--data_dir", type=str, required=True,
                    help="Path to webdataset shards directory")
    p.add_argument("--llm_path", type=str,
                    default="/nas_data/app.e0031982/models/baize2b/hf_iter_480000")
    p.add_argument("--vision_path", type=str,
                    default="/nas_data/app.e0031982/models/siglip-so400m-patch14-384")
    p.add_argument("--ckpt_dir", type=str,
                    default="/nas_data/app.e0031982/models/baize2b_mllm")
    p.add_argument("--load_projector", type=str, default=None,
                    help="Path to projector.pt from previous stage")
    p.add_argument("--load_llm", type=str, default=None,
                    help="Path to LLM checkpoint from previous stage")
    p.add_argument("--batch_size", type=int, default=2)
    p.add_argument("--grad_accum", type=int, default=8)
    p.add_argument("--lr", type=float, default=None,
                    help="Learning rate (auto if not set)")
    p.add_argument("--epochs", type=int, default=1)
    p.add_argument("--max_samples", type=int, default=0,
                    help="Limit samples (0 = all)")
    p.add_argument("--save_steps", type=int, default=500)
    p.add_argument("--log_steps", type=int, default=10)
    p.add_argument("--warmup_ratio", type=float, default=0.03)
    p.add_argument("--max_seq_len", type=int, default=2048)
    p.add_argument("--num_workers", type=int, default=4)
    p.add_argument("--use_lora", action="store_true",
                    help="Use LoRA for LLM training (stages 1.5/2)")
    p.add_argument("--lora_r", type=int, default=64)
    p.add_argument("--lora_alpha", type=int, default=128)
    p.add_argument("--grad_checkpoint", action="store_true", default=True)
    return p.parse_args()


def get_stage_config(stage: str):
    """Return default hyperparams per stage."""
    configs = {
        "1": {"lr": 1e-3, "freeze_llm": True, "freeze_vision": True, "train_projector": True},
        "1.5": {"lr": 2e-5, "freeze_llm": False, "freeze_vision": True, "train_projector": True},
        "2": {"lr": 2e-5, "freeze_llm": False, "freeze_vision": True, "train_projector": True},
    }
    return configs[stage]


class WebDatasetCollator:
    """Collate function for LLaVA-style webdataset samples."""

    def __init__(self, tokenizer, image_processor, image_token_str="<image>",
                 max_seq_len=2048, max_image_per_sample=1):
        self.tokenizer = tokenizer
        self.image_processor = image_processor
        self.image_token_str = image_token_str
        self.max_seq_len = max_seq_len
        self.max_image_per_sample = max_image_per_sample

    def __call__(self, batch):
        processed = []
        for sample in batch:
            try:
                processed.append(self._process_one(sample))
            except Exception as e:
                continue

        if not processed:
            return None

        input_ids_list = [p["input_ids"] for p in processed]
        labels_list = [p["labels"] for p in processed]
        pixel_values_list = [p["pixel_values"] for p in processed if p["pixel_values"] is not None]

        # Pad
        max_len = max(len(ids) for ids in input_ids_list)
        pad_id = self.tokenizer.pad_token_id if self.tokenizer.pad_token_id is not None else 0

        input_ids = torch.full((len(input_ids_list), max_len), pad_id, dtype=torch.long)
        attention_mask = torch.zeros((len(input_ids_list), max_len), dtype=torch.long)
        labels = torch.full((len(input_ids_list), max_len), -100, dtype=torch.long)

        for i, (ids, lbl) in enumerate(zip(input_ids_list, labels_list)):
            input_ids[i, :len(ids)] = torch.tensor(ids)
            attention_mask[i, :len(ids)] = 1
            labels[i, :len(lbl)] = torch.tensor(lbl)

        pixel_values = None
        if pixel_values_list:
            pixel_values = torch.stack(pixel_values_list)

        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "labels": labels,
            "pixel_values": pixel_values,
        }

    def _process_one(self, sample):
        """Process a single webdataset sample.

        Expected format (LLaVA webdataset):
        - 'json' or 'txt': conversation data with image placeholder
        - 'jpg'/'png'/'webp': image bytes
        """
        # Parse conversation
        conv_data = None
        if "json" in sample:
            conv_data = json.loads(sample["json"])
        elif "txt" in sample:
            txt = sample["txt"]
            if isinstance(txt, bytes):
                txt = txt.decode("utf-8")
            conv_data = json.loads(txt)
        else:
            raise ValueError("No json/txt in sample")

        # Extract image
        image = None
        for key in ["jpg", "png", "webp", "jpeg", "image"]:
            if key in sample:
                img_bytes = sample[key]
                if isinstance(img_bytes, str):
                    img_bytes = img_bytes.encode()
                image = Image.open(io.BytesIO(img_bytes)).convert("RGB")
                break

        # Build text input + labels
        # Handle different conversation formats
        if isinstance(conv_data, dict):
            if "conversations" in conv_data:
                conversations = conv_data["conversations"]
            elif "messages" in conv_data:
                conversations = conv_data["messages"]
            else:
                # Single-turn: {from: human, value: ...} or just text
                conversations = [{"from": "human", "value": conv_data.get("text", "")},
                                 {"from": "gpt", "value": conv_data.get("caption", "")}]
        elif isinstance(conv_data, list):
            conversations = conv_data
        else:
            raise ValueError(f"Unexpected conv_data type: {type(conv_data)}")

        # Build prompt
        text_parts = []
        label_parts = []
        for i, turn in enumerate(conversations):
            if isinstance(turn, dict):
                role = turn.get("from", turn.get("role", "human"))
                content = turn.get("value", turn.get("content", ""))
            else:
                role = "human" if i % 2 == 0 else "gpt"
                content = str(turn)

            # Normalize role
            if role in ["human", "user"]:
                role = "USER"
            elif role in ["gpt", "assistant"]:
                role = "ASSISTANT"

            if i == 0:
                text_parts.append(f"{role}: {content}\n")
                label_parts.append(-100)  # don't compute loss on prompt
            else:
                text_parts.append(f"{role}: {content}\n")
                if role == "ASSISTANT":
                    label_parts.append(1)  # compute loss on assistant response
                else:
                    label_parts.append(-100)

        # Join text
        full_text = "".join(text_parts)

        # Replace <image> placeholder if image exists
        if image is not None:
            if "<image>" not in full_text:
                full_text = self.image_token_str + "\n" + full_text

        # Tokenize
        if image is not None:
            # Count how many image tokens we need
            num_patches = (384 // 14) ** 2  # SigLIP patch14-384: 729 patches
            image_token_text = self.image_token_str * num_patches
            full_text = full_text.replace(self.image_token_str, image_token_text)

        encoding = self.tokenizer(
            full_text,
            max_length=self.max_seq_len,
            truncation=True,
            return_tensors="pt",
        )
        input_ids = encoding["input_ids"][0].tolist()

        # Build labels: compute loss only on ASSISTANT responses
        labels = self._build_labels(text_parts, label_parts, input_ids)

        # Process image
        pixel_values = None
        if image is not None:
            proc = self.image_processor(images=image, return_tensors="pt")
            pixel_values = proc["pixel_values"][0]

        return {
            "input_ids": input_ids,
            "labels": labels,
            "pixel_values": pixel_values,
        }

    def _build_labels(self, text_parts, label_parts, input_ids):
        """Build labels by masking non-assistant tokens with -100."""
        # Simple approach: compute loss on entire sequence
        # For stage 1 (projector alignment), we want loss on caption
        # For stages 1.5/2, we want loss on assistant responses only

        # For simplicity in stage 1, just use full text as labels
        labels = list(input_ids)

        # Try to mask prompt (everything before first ASSISTANT)
        full_text = "".join(text_parts)
        assistant_idx = full_text.find("ASSISTANT:")
        if assistant_idx >= 0:
            assistant_text = full_text[assistant_idx:]
            prefix_text = full_text[:assistant_idx]
            prefix_tokens = self.tokenizer(prefix_text, add_special_tokens=False)["input_ids"]
            for i in range(min(len(prefix_tokens), len(labels))):
                labels[i] = -100

        return labels


def create_webdataset_loader(data_dir: str, batch_size: int, num_workers: int,
                              collator, max_samples: int = 0):
    """Create webdataset dataloader from tar shards."""
    shards = sorted(Path(data_dir).glob("*.tar"))
    if not shards:
        shards = sorted(Path(data_dir).glob("**/*.tar"))
    if not shards:
        raise ValueError(f"No .tar shards found in {data_dir}")

    shard_urls = [str(s) for s in shards]

    dataset = wds.WebDataset(shard_urls)
    if max_samples > 0:
        dataset = dataset[:max_samples]

    dataset = dataset.shuffle(1000).batched(batch_size)

    def collate_fn(batch_list):
        # wds.batched gives list of dicts, flatten
        flat = []
        for item in batch_list:
            if isinstance(item, list):
                flat.extend(item)
            else:
                flat.append(item)
        return collator(flat)

    loader = wds.WebLoader(
        dataset,
        batch_size=1,  # batching done in dataset
        num_workers=num_workers,
        collate_fn=collate_fn,
    )

    return loader, len(shard_urls)


def setup_lora(llm, lora_r=64, lora_alpha=128):
    """Apply LoRA to the LLM."""
    from peft import LoraConfig, get_peft_model

    # Target attention and MLP projections
    target_modules = []
    for name, module in llm.named_modules():
        if any(k in name for k in ["q_proj", "k_proj", "v_proj", "o_proj",
                                    "gate_proj", "up_proj", "down_proj",
                                    "in_proj", "out_proj", "x_proj"]):
            target_modules.append(name.rsplit(".", 1)[0])

    # Deduplicate
    target_modules = list(set(target_modules))
    if not target_modules:
        # Fallback: target common names
        target_modules = ["q_proj", "k_proj", "v_proj", "o_proj"]

    # Get unique module name patterns
    patterns = set()
    for name, module in llm.named_modules():
        if hasattr(module, 'weight') and module.weight.dim() >= 2:
            short_name = name.split(".")[-1]
            if short_name in ["q_proj", "k_proj", "v_proj", "o_proj",
                              "gate_proj", "up_proj", "down_proj",
                              "in_proj", "out_proj", "x_proj",
                              "lora_A", "lora_B"]:
                patterns.add(short_name)
    target_modules = list(patterns) if patterns else ["q_proj", "v_proj"]

    lora_config = LoraConfig(
        r=lora_r,
        lora_alpha=lora_alpha,
        target_modules=target_modules,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )
    llm = get_peft_model(llm, lora_config)
    return llm


def count_parameters(model):
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return total, trainable


def train(args):
    stage = args.stage
    cfg = get_stage_config(stage)
    stage_ckpt_dir = os.path.join(args.ckpt_dir, f"stage{stage}")
    os.makedirs(stage_ckpt_dir, exist_ok=True)

    lr = args.lr if args.lr is not None else cfg["lr"]

    print(f"\n{'='*60}")
    print(f"Baize-MLLM Stage {stage} Training")
    print(f"{'='*60}")
    print(f"Data dir: {args.data_dir}")
    print(f"LLM: {args.llm_path}")
    print(f"Vision: {args.vision_path}")
    print(f"LR: {lr}")
    print(f"Batch size: {args.batch_size} x {args.grad_accum} = {args.batch_size * args.grad_accum}")
    print(f"Freeze LLM: {cfg['freeze_llm']}")
    print(f"Use LoRA: {args.use_lora}")
    print(f"Checkpoint dir: {stage_ckpt_dir}")

    # Build model
    print("\nLoading model...")
    model = BaizeMLLM(
        llm_path=args.llm_path if not args.load_llm else args.load_llm,
        vision_path=args.vision_path,
    )

    # Load previous stage projector if provided
    if args.load_projector:
        print(f"Loading projector from {args.load_projector}")
        model.load_projector(args.load_projector)

    # Apply freezing strategy
    if cfg["freeze_vision"]:
        model.vision_tower.requires_grad_(False)

    if cfg["freeze_llm"]:
        model.llm.requires_grad_(False)
    elif args.use_lora:
        print("Applying LoRA to LLM...")
        model.llm = setup_lora(model.llm, args.lora_r, args.lora_alpha)

    # Projector always trainable (except maybe in pure eval)
    model.projector.requires_grad_(True)

    # Enable gradient checkpointing
    if args.grad_checkpoint:
        model.llm.gradient_checkpointing_enable()

    # Move to GPU
    device = torch.device("cuda")
    model = model.to(device)

    total_params, trainable_params = count_parameters(model)
    print(f"Total params: {total_params:,}")
    print(f"Trainable params: {trainable_params:,} ({100*trainable_params/total_params:.2f}%)")

    # Create data loader
    collator = WebDatasetCollator(
        tokenizer=model.tokenizer,
        image_processor=model.image_processor,
        image_token_str=model.image_token_str,
        max_seq_len=args.max_seq_len,
    )

    print("\nCreating data loader...")
    loader, num_shards = create_webdataset_loader(
        args.data_dir, args.batch_size, args.num_workers, collator, args.max_samples
    )
    print(f"Found {num_shards} shards")

    # Optimizer
    trainable_params_list = [p for p in model.parameters() if p.requires_grad]
    optimizer = AdamW(trainable_params_list, lr=lr, weight_decay=0.0)

    # Learning rate scheduler
    from torch.optim.lr_scheduler import LambdaLR

    def lr_lambda(step):
        # Warmup + constant
        warmup_steps = int(args.warmup_ratio * 1000)  # approximate
        if step < warmup_steps:
            return step / max(1, warmup_steps)
        return 1.0

    scheduler = LambdaLR(optimizer, lr_lambda)

    # Training loop
    print(f"\nStarting training for {args.epochs} epoch(s)...")
    global_step = 0
    accum_step = 0
    total_loss = 0.0
    start_time = time.time()

    model.train()
    if cfg["freeze_vision"]:
        model.vision_tower.eval()

    for epoch in range(args.epochs):
        print(f"\n--- Epoch {epoch+1}/{args.epochs} ---")
        for batch_idx, batch in enumerate(loader):
            if batch is None:
                continue

            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            labels = batch["labels"].to(device)
            pixel_values = batch["pixel_values"].to(device) if batch["pixel_values"] is not None else None

            # Forward
            with torch.cuda.amp.autocast(dtype=torch.bfloat16):
                outputs = model(
                    input_ids=input_ids,
                    pixel_values=pixel_values,
                    attention_mask=attention_mask,
                    labels=labels,
                )
                loss = outputs.loss / args.grad_accum

            # Backward
            loss.backward()
            total_loss += loss.item() * args.grad_accum
            accum_step += 1

            if accum_step >= args.grad_accum:
                optimizer.step()
                optimizer.zero_grad()
                scheduler.step()
                global_step += 1
                accum_step = 0

                if global_step % args.log_steps == 0:
                    avg_loss = total_loss / (global_step * args.grad_accum)
                    elapsed = time.time() - start_time
                    samples_per_sec = global_step * args.batch_size * args.grad_accum / max(1, elapsed)
                    print(
                        f"Step {global_step} | Loss: {avg_loss:.4f} | "
                        f"LR: {scheduler.get_last_lr()[0]:.2e} | "
                        f"Speed: {samples_per_sec:.2f} samples/s | "
                        f"Elapsed: {elapsed/60:.1f} min"
                    )

                if global_step % args.save_steps == 0:
                    save_path = os.path.join(stage_ckpt_dir, f"step_{global_step}")
                    print(f"Saving checkpoint to {save_path}...")
                    model.save_pretrained(save_path)

    # Final save
    save_path = os.path.join(stage_ckpt_dir, "final")
    print(f"\nSaving final checkpoint to {save_path}...")
    model.save_pretrained(save_path)

    elapsed = time.time() - start_time
    print(f"\nTraining complete! Total time: {elapsed/60:.1f} min")
    print(f"Final loss: {total_loss / max(1, global_step * args.grad_accum):.4f}")
    print(f"Total steps: {global_step}")


if __name__ == "__main__":
    args = parse_args()
    train(args)
