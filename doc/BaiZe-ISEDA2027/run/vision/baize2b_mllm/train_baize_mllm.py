import os
import sys
import json
import time
import glob
import argparse
import torch
import torch.nn as nn
from transformers import AutoTokenizer
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from baize_mllm_model import BaizeMLLM
from baize_mllm_data import make_webdataset_loader, collate_fn

IMAGE_TOKEN_INDEX = -200


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", type=str, required=True, choices=["1", "1.5", "2"])
    parser.add_argument("--llm-path", type=str, default="/nas_data/app.e0031982/models/baize2b/hf_iter_480000")
    parser.add_argument("--vision-path", type=str, default="/nas_data/app.e0031982/models/vision_encoders/siglip-so400m-patch14-384")
    parser.add_argument("--data-dir", type=str, required=True)
    parser.add_argument("--output-dir", type=str, required=True)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--grad-accum", type=int, default=4)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--max-length", type=int, default=2048)
    parser.add_argument("--save-steps", type=int, default=500)
    parser.add_argument("--log-steps", type=int, default=10)
    parser.add_argument("--warmup-ratio", type=float, default=0.03)
    parser.add_argument("--use-lora", action="store_true")
    parser.add_argument("--lora-r", type=int, default=64)
    parser.add_argument("--lora-alpha", type=int, default=128)
    parser.add_argument("--device", type=str, default="cuda:0")
    parser.add_argument("--max-steps", type=int, default=-1, help="Max steps for testing")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    print(f"[{datetime.now()}] Stage {args.stage} training")
    print(f"  LLM: {args.llm_path}")
    print(f"  Vision: {args.vision_path}")
    print(f"  Data: {args.data_dir}")
    print(f"  Output: {args.output_dir}")
    print(f"  Batch: {args.batch_size} x {args.grad_accum}")
    print(f"  LR: {args.lr}")
    print(f"  LoRA: {args.use_lora}")

    tokenizer = AutoTokenizer.from_pretrained(args.llm_path, trust_remote_code=True)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token_id = tokenizer.eos_token_id

    if "<image>" not in tokenizer.get_vocab():
        tokenizer.add_tokens(["<image>"], special_tokens=True)
    image_token_id = tokenizer.convert_tokens_to_ids("<image>")
    print(f"  <image> token id: {image_token_id}")

    model = BaizeMLLM(
        llm_model_path=args.llm_path,
        vision_encoder_path=args.vision_path,
        torch_dtype=torch.bfloat16,
    )
    model.tokenizer = tokenizer
    model = model.to(args.device)

    if args.stage == "1":
        for p in model.llm.parameters():
            p.requires_grad = False
        for p in model.vision_encoder.parameters():
            p.requires_grad = False
        train_params = list(model.projector.parameters())
        print(f"  Trainable: projector only ({sum(p.numel() for p in train_params):,} params)")
    else:
        if args.use_lora:
            from peft import LoraConfig, get_peft_model
            lora_config = LoraConfig(
                r=args.lora_r,
                lora_alpha=args.lora_alpha,
                target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
                lora_dropout=0.05,
                bias="none",
                task_type="CAUSAL_LM",
            )
            model.llm = get_peft_model(model.llm, lora_config)
            for p in model.vision_encoder.parameters():
                p.requires_grad = False
            train_params = list(model.projector.parameters()) + [p for p in model.llm.parameters() if p.requires_grad]
            print(f"  Trainable: projector + LoRA ({sum(p.numel() for p in train_params):,} params)")
        else:
            for p in model.vision_encoder.parameters():
                p.requires_grad = False
            train_params = list(model.projector.parameters()) + list(model.llm.parameters())
            print(f"  Trainable: projector + LLM full ({sum(p.numel() for p in train_params):,} params)")

    if args.stage == "1":
        is_stage1 = True
    else:
        is_stage1 = False

    tar_files = sorted(glob.glob(os.path.join(args.data_dir, "*.tar")))
    if not tar_files:
        print(f"ERROR: No .tar files found in {args.data_dir}")
        sys.exit(1)
    print(f"  Found {len(tar_files)} tar files")

    loader = make_webdataset_loader(
        tar_files,
        model.image_processor,
        tokenizer,
        max_length=args.max_length,
        image_token_index=IMAGE_TOKEN_INDEX,
        is_stage1=is_stage1,
        batch_size=args.batch_size,
        num_workers=4,
    )

    optimizer = torch.optim.AdamW(train_params, lr=args.lr, weight_decay=0.0)
    num_steps_per_epoch = 50000
    total_steps = num_steps_per_epoch * args.epochs // args.grad_accum
    warmup_steps = int(total_steps * args.warmup_ratio)
    scheduler = torch.optim.lr_scheduler.LambdaLR(
        optimizer,
        lambda step: min(1.0, step / max(1, warmup_steps)) if step < warmup_steps else (total_steps - step) / max(1, total_steps - warmup_steps),
    )

    scaler = torch.amp.GradScaler("cuda")

    model.train()
    if args.stage == "1":
        model.projector.train()
    else:
        model.projector.train()
        if hasattr(model.llm, "train"):
            model.llm.train()

    step = 0
    global_step = 0
    total_loss = 0.0
    start_time = time.time()
    log_entries = []

    print(f"[{datetime.now()}] Starting training loop")
    for epoch in range(args.epochs):
        for batch in loader:
            if args.max_steps > 0 and global_step >= args.max_steps:
                break

            input_ids = batch["input_ids"].to(args.device)
            labels = batch["labels"].to(args.device)
            attention_mask = batch["attention_mask"].to(args.device)
            pixel_values = batch["pixel_values"].to(args.device, dtype=torch.bfloat16)

            input_ids = torch.where(input_ids == image_token_id, IMAGE_TOKEN_INDEX, input_ids)

            with torch.amp.autocast("cuda", dtype=torch.bfloat16):
                outputs = model(
                    input_ids=input_ids,
                    attention_mask=attention_mask,
                    pixel_values=pixel_values,
                    labels=labels,
                    image_token_index=IMAGE_TOKEN_INDEX,
                )
                loss = outputs.loss / args.grad_accum

            scaler.scale(loss).backward()
            total_loss += loss.item() * args.grad_accum

            step += 1
            if step % args.grad_accum == 0:
                scaler.unscale_(optimizer)
                torch.nn.utils.clip_grad_norm_(train_params, 1.0)
                scaler.step(optimizer)
                scaler.update()
                optimizer.zero_grad()
                scheduler.step()
                global_step += 1

                if global_step % args.log_steps == 0:
                    avg_loss = total_loss / (global_step * args.grad_accum)
                    elapsed = time.time() - start_time
                    lr = scheduler.get_last_lr()[0]
                    msg = f"[{datetime.now()}] epoch={epoch} step={global_step} loss={avg_loss:.4f} lr={lr:.2e} elapsed={elapsed:.0f}s"
                    print(msg)
                    log_entries.append({"step": global_step, "loss": avg_loss, "lr": lr, "elapsed": elapsed})

                if global_step % args.save_steps == 0:
                    save_path = os.path.join(args.output_dir, f"checkpoint-{global_step}")
                    os.makedirs(save_path, exist_ok=True)
                    torch.save({
                        "projector": model.projector.state_dict(),
                        "step": global_step,
                    }, os.path.join(save_path, "projector.pt"))
                    if args.use_lora:
                        model.llm.save_pretrained(save_path)
                    elif args.stage != "1":
                        model.llm.save_pretrained(save_path)
                    tokenizer.save_pretrained(save_path)
                    print(f"[{datetime.now()}] Saved checkpoint to {save_path}")

                    with open(os.path.join(args.output_dir, "training_log.json"), "w") as f:
                        json.dump(log_entries, f, indent=2)

        if args.max_steps > 0 and global_step >= args.max_steps:
            break

    save_path = os.path.join(args.output_dir, "final")
    os.makedirs(save_path, exist_ok=True)
    torch.save({
        "projector": model.projector.state_dict(),
        "step": global_step,
    }, os.path.join(save_path, "projector.pt"))
    if args.use_lora:
        model.llm.save_pretrained(save_path)
    elif args.stage != "1":
        model.llm.save_pretrained(save_path)
    tokenizer.save_pretrained(save_path)
    print(f"[{datetime.now()}] Saved final model to {save_path}")

    with open(os.path.join(args.output_dir, "training_log.json"), "w") as f:
        json.dump(log_entries, f, indent=2)

    print(f"[{datetime.now()}] Training complete. Total steps: {global_step}")


if __name__ == "__main__":
    main()
