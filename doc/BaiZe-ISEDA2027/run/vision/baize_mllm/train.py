"""Training script for Baize-MLLM (3-stage LLaVA-OneVision-2.5 method).

Stage 1: Projector alignment (freeze LLM + vision encoder, train projector only)
Stage 1.5: Mid-training (freeze vision encoder, LoRA fine-tune LLM + projector)
Stage 2: Instruction tuning (same as 1.5 with instruction data)
"""

import os
import sys
import json
import time
import argparse
import torch
import torch.nn as nn
from torch.optim import AdamW
from torch.utils.data import DataLoader
from transformers import AutoTokenizer, get_linear_schedule_with_warmup, SiglipImageProcessorFast
import webdataset as wds
import io
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import BaizeMLLM, LlavaMultiModalProjector

LLM_PATH = "/nas_data/app.e0031982/models/baize2b/hf_iter_480000"
VISION_ENCODER_PATH = "/nas_data/app.e0031982/models/baize2b_mllm/siglip"
OUTPUT_BASE = "/nas_data/app.e0031982/models/baize2b_mllm"

NUM_IMAGE_TOKENS = 729  # SigLIP 384/14=27 -> 27x27
IMAGE_TOKEN = "<image>"


def add_image_token_to_tokenizer(tokenizer):
    num_added = tokenizer.add_tokens([IMAGE_TOKEN])
    image_token_id = tokenizer.convert_tokens_to_ids(IMAGE_TOKEN)
    print(f"Added {num_added} image token(s), <image> = {image_token_id}")
    return image_token_id


def build_conversations_stage1_5(sample):
    """Parse Stage 1 & 1.5 webdataset samples.

    Format: json with 'captions' (list), 'prompts' (list)
    Images stored as img0.jpg, img1.jpg, etc. in the sample dict (already decoded by wds).
    Each sample has multiple (image, prompt, caption) pairs - pick one randomly.
    """
    import random
    meta = sample['json']
    captions = meta.get('captions', [])
    prompts = meta.get('prompts', [])

    # Count available images
    n_images = 0
    while f'img{n_images}.jpg' in sample:
        n_images += 1

    if n_images == 0 or not captions:
        return None

    # Pick one random pair
    idx = random.randint(0, min(n_images, len(captions)) - 1)
    img_key = f'img{idx}.jpg'
    img = sample[img_key]
    if isinstance(img, (bytes, bytearray)):
        img = Image.open(io.BytesIO(img)).convert('RGB')
    elif isinstance(img, Image.Image):
        img = img.convert('RGB')
    else:
        img = Image.open(io.BytesIO(img)).convert('RGB')

    prompt = prompts[idx] if idx < len(prompts) else "Describe this image."
    caption = captions[idx]
    prompt = prompt.replace('<image>', '').strip()
    if not prompt:
        prompt = "Describe this image."

    conversations = [
        {'role': 'user', 'content': prompt},
        {'role': 'assistant', 'content': caption},
    ]

    return {'images': [img], 'conversations': conversations}


def build_conversations_stage2(sample):
    """Parse Stage 2 (LLaVA-NeXT-780k) webdataset samples.

    Format: json with 'texts' (list of {role, content}), 'media', 'name'
    Images are decoded by wds, so sample[name] is already a PIL Image.
    """
    meta = sample['json']

    conversations = []
    system = None
    for msg in meta.get('texts', []):
        role = msg.get('role', 'user')
        content = msg.get('content', '')
        if role == 'system':
            system = content
            continue
        conversations.append({'role': role, 'content': content})

    images = []
    for name in meta.get('name', []):
        if name in sample:
            try:
                img = sample[name]
                if isinstance(img, (bytes, bytearray)):
                    img = Image.open(io.BytesIO(img)).convert('RGB')
                elif isinstance(img, Image.Image):
                    img = img.convert('RGB')
                else:
                    img = Image.open(io.BytesIO(img)).convert('RGB')
                images.append(img)
            except Exception:
                pass

    if not images or not conversations:
        return None

    return {'images': images, 'conversations': conversations, 'system': system}


def make_webdataset_pipeline(data_dir, image_processor, tokenizer, image_token_id,
                              stage, batch_size=1, num_workers=4, shuffle=True,
                              max_samples=None, max_len=2048):
    tar_files = sorted([os.path.join(data_dir, f) for f in os.listdir(data_dir) if f.endswith('.tar')])
    if not tar_files:
        raise FileNotFoundError(f"No .tar files in {data_dir}")

    dataset = wds.WebDataset(tar_files, shardshuffle=200 if shuffle else False)
    if shuffle:
        dataset = dataset.shuffle(1000)

    builder = build_conversations_stage1_5 if stage in ("1", "1.5") else build_conversations_stage2

    def decode_sample(sample):
        try:
            result = builder(sample)
            if result is None:
                return None
            images = result['images']
            convs = result['conversations']

            # Use first image only for simplicity (LLaVA-OneVision supports multi-image but let's start simple)
            pixel_values = image_processor(images=images[0], return_tensors="pt")['pixel_values'].squeeze(0)

            return {
                'pixel_values': pixel_values,
                'conversations': convs,
            }
        except Exception:
            return None

    dataset = dataset.decode().map(decode_sample, handler=lambda e: None)
    dataset = dataset.select(lambda x: x is not None)
    if max_samples:
        dataset = dataset.slice(max_samples)

    def collate_fn(batch):
        batch = [b for b in batch if b is not None]
        if not batch:
            return None

        pixel_values = torch.stack([b['pixel_values'] for b in batch])

        all_input_ids = []
        all_labels = []
        all_attention_masks = []

        for b in batch:
            convs = b['conversations']
            input_ids = []
            labels = []

            # BOS
            bos_id = tokenizer.bos_token_id if tokenizer.bos_token_id else 1
            input_ids.append(bos_id)
            labels.append(-100)

            # Image tokens
            input_ids.extend([image_token_id] * NUM_IMAGE_TOKENS)
            labels.extend([-100] * NUM_IMAGE_TOKENS)

            for conv in convs:
                role = conv['role']
                content = conv['content'].replace(IMAGE_TOKEN, '').strip()
                if not content:
                    continue

                if role == 'user':
                    text = f"USER: {content}\n"
                    tokens = tokenizer(text, add_special_tokens=False)['input_ids']
                    input_ids.extend(tokens)
                    labels.extend([-100] * len(tokens))
                else:
                    text = f"ASSISTANT: {content}</s>"
                    tokens = tokenizer(text, add_special_tokens=False)['input_ids']
                    input_ids.extend(tokens)
                    labels.extend(tokens)

            # Truncate
            if len(input_ids) > max_len:
                input_ids = input_ids[:max_len]
                labels = labels[:max_len]

            attention_mask = [1] * len(input_ids)
            all_input_ids.append(torch.tensor(input_ids, dtype=torch.long))
            all_labels.append(torch.tensor(labels, dtype=torch.long))
            all_attention_masks.append(torch.tensor(attention_mask, dtype=torch.long))

        # Pad
        max_len_b = max(x.shape[0] for x in all_input_ids)
        pad_id = tokenizer.pad_token_id if tokenizer.pad_token_id else 0
        for i in range(len(all_input_ids)):
            pad_len = max_len_b - all_input_ids[i].shape[0]
            all_input_ids[i] = torch.cat([all_input_ids[i], torch.full((pad_len,), pad_id, dtype=torch.long)])
            all_labels[i] = torch.cat([all_labels[i], torch.full((pad_len,), -100, dtype=torch.long)])
            all_attention_masks[i] = torch.cat([all_attention_masks[i], torch.zeros(pad_len, dtype=torch.long)])

        return {
            'input_ids': torch.stack(all_input_ids),
            'pixel_values': pixel_values,
            'attention_mask': torch.stack(all_attention_masks),
            'labels': torch.stack(all_labels),
        }

    dataset = dataset.batched(batch_size, collation_fn=collate_fn)

    loader = DataLoader(dataset, batch_size=None, num_workers=num_workers, pin_memory=True)
    return loader


def train_stage(model, tokenizer, image_processor, image_token_id, data_dir, output_dir,
                stage, lr, num_epochs, batch_size, max_samples=None,
                freeze_llm=False, freeze_vision=True, gradient_accumulation_steps=1,
                max_grad_norm=1.0, warmup_ratio=0.03, num_workers=4,
                log_interval=10, save_interval=500, max_len=2048, use_lora=False,
                lora_rank=64, lora_alpha=128):
    print(f"\n{'='*60}")
    print(f"Stage: {stage}")
    print(f"Data: {data_dir}")
    print(f"Output: {output_dir}")
    print(f"LR: {lr}, Epochs: {num_epochs}, Batch: {batch_size}, Grad accum: {gradient_accumulation_steps}")
    print(f"Freeze LLM: {freeze_llm}, Freeze Vision: {freeze_vision}, LoRA: {use_lora}")
    print(f"{'='*60}\n")

    os.makedirs(output_dir, exist_ok=True)

    # Freeze/unfreeze
    if freeze_vision:
        for p in model.vision_tower.parameters():
            p.requires_grad = False
        print("Vision encoder: FROZEN")

    if freeze_llm:
        for p in model.llm.parameters():
            p.requires_grad = False
        print("LLM: FROZEN")
    elif use_lora:
        from peft import LoraConfig, get_peft_model
        lora_config = LoraConfig(
            r=lora_rank,
            lora_alpha=lora_alpha,
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
            lora_dropout=0.05,
            bias="none",
            task_type="CAUSAL_LM",
        )
        model.llm = get_peft_model(model.llm, lora_config)
        model.llm.print_trainable_parameters()
        print("LLM: LoRA TRAINABLE")
    else:
        print("LLM: FULL TRAINABLE")

    for p in model.multi_modal_projector.parameters():
        p.requires_grad = True
    print("Projector: TRAINABLE")

    trainable_params = [p for p in model.parameters() if p.requires_grad]
    n_trainable = sum(p.numel() for p in trainable_params)
    n_total = sum(p.numel() for p in model.parameters())
    print(f"Trainable: {n_trainable:,} / {n_total:,} ({100*n_trainable/n_total:.2f}%)")

    # Data loader
    loader = make_webdataset_pipeline(
        data_dir, image_processor, tokenizer, image_token_id,
        stage=stage, batch_size=batch_size, num_workers=num_workers,
        shuffle=True, max_samples=max_samples, max_len=max_len
    )

    # Optimizer + scheduler
    optimizer = AdamW(trainable_params, lr=lr, weight_decay=0.0)

    # Estimate steps for scheduler
    try:
        # Count samples by iterating the shard index
        tar_files = [f for f in os.listdir(data_dir) if f.endswith('.tar')]
        estimated_samples = 558000 if stage == "1" else (3000000 if stage == "1.5" else 780000)
        if max_samples:
            estimated_samples = min(estimated_samples, max_samples)
        estimated_steps = (estimated_samples // (batch_size * gradient_accumulation_steps)) * num_epochs
    except Exception:
        estimated_steps = 10000

    scheduler = get_linear_schedule_with_warmup(
        optimizer, num_warmup_steps=int(estimated_steps * warmup_ratio),
        num_training_steps=estimated_steps
    )

    # Move to GPU
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)
    model.train()

    # Enable gradient checkpointing if available
    if hasattr(model.llm, 'gradient_checkpointing_enable'):
        try:
            model.llm.gradient_checkpointing_enable()
            print("Gradient checkpointing: ENABLED")
        except Exception:
            pass

    global_step = 0
    losses = []
    t_start = time.time()

    for epoch in range(num_epochs):
        print(f"\n--- Epoch {epoch+1}/{num_epochs} ---")
        epoch_start = time.time()

        for i, batch in enumerate(loader):
            if batch is None:
                continue

            input_ids = batch['input_ids'].to(device, non_blocking=True)
            pixel_values = batch['pixel_values'].to(device, non_blocking=True)
            attention_mask = batch['attention_mask'].to(device, non_blocking=True)
            labels = batch['labels'].to(device, non_blocking=True)

            try:
                with torch.amp.autocast('cuda', dtype=torch.bfloat16):
                    outputs = model(
                        input_ids=input_ids,
                        pixel_values=pixel_values,
                        attention_mask=attention_mask,
                        labels=labels,
                        image_token_id=image_token_id,
                    )
                    loss = outputs.loss / gradient_accumulation_steps
                loss.backward()
            except Exception as e:
                print(f"Step {i}: error {e}, skipping")
                continue

            if (i + 1) % gradient_accumulation_steps == 0:
                torch.nn.utils.clip_grad_norm_(trainable_params, max_grad_norm)
                optimizer.step()
                scheduler.step()
                optimizer.zero_grad()
                global_step += 1
                losses.append(loss.item() * gradient_accumulation_steps)

                if global_step % log_interval == 0:
                    avg_loss = sum(losses[-log_interval:]) / len(losses[-log_interval:])
                    elapsed = time.time() - epoch_start
                    lr_now = scheduler.get_last_lr()[0]
                    print(f"  Step {global_step} | Loss: {avg_loss:.4f} | LR: {lr_now:.2e} | Time: {elapsed:.1f}s", flush=True)

                if global_step % save_interval == 0:
                    ckpt_path = os.path.join(output_dir, f"checkpoint_{global_step}")
                    model.save(ckpt_path)
                    print(f"  Saved checkpoint: {ckpt_path}")

        epoch_time = time.time() - epoch_start
        print(f"Epoch {epoch+1} done in {epoch_time:.1f}s")

    # Save final
    final_path = os.path.join(output_dir, "final")
    model.save(final_path)
    print(f"\nSaved final model: {final_path}")

    with open(os.path.join(output_dir, "losses.json"), "w") as f:
        json.dump(losses, f)

    return losses


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", type=str, required=True, choices=["1", "1.5", "2", "all"])
    parser.add_argument("--data-dir", type=str, default=None)
    parser.add_argument("--output-dir", type=str, default=None)
    parser.add_argument("--lr", type=float, default=None)
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--batch-size", type=int, default=None)
    parser.add_argument("--grad-accum", type=int, default=None)
    parser.add_argument("--max-samples", type=int, default=None)
    parser.add_argument("--num-workers", type=int, default=4)
    parser.add_argument("--max-len", type=int, default=2048)
    parser.add_argument("--load-projector", type=str, default=None)
    parser.add_argument("--use-lora", action="store_true", help="Use LoRA for LLM fine-tuning")
    parser.add_argument("--lora-rank", type=int, default=64)
    parser.add_argument("--lora-alpha", type=int, default=128)
    parser.add_argument("--save-interval", type=int, default=500)
    parser.add_argument("--log-interval", type=int, default=10)
    args = parser.parse_args()

    stage_configs = {
        "1": {
            "data_dir": f"{OUTPUT_BASE}/data/stage1",
            "output_dir": f"{OUTPUT_BASE}/stage1",
            "lr": 1e-3,
            "freeze_llm": True,
            "freeze_vision": True,
            "batch_size": 2,
            "grad_accum": 8,
            "use_lora": False,
        },
        "1.5": {
            "data_dir": f"{OUTPUT_BASE}/data/stage1.5",
            "output_dir": f"{OUTPUT_BASE}/stage1.5",
            "lr": 2e-5,
            "freeze_llm": False,
            "freeze_vision": True,
            "batch_size": 1,
            "grad_accum": 16,
            "use_lora": True,
        },
        "2": {
            "data_dir": f"{OUTPUT_BASE}/data/stage2",
            "output_dir": f"{OUTPUT_BASE}/stage2",
            "lr": 2e-5,
            "freeze_llm": False,
            "freeze_vision": True,
            "batch_size": 1,
            "grad_accum": 16,
            "use_lora": True,
        },
    }

    # Load tokenizer
    tokenizer = AutoTokenizer.from_pretrained(LLM_PATH, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    image_token_id = add_image_token_to_tokenizer(tokenizer)

    # Image processor
    image_processor = SiglipImageProcessorFast.from_pretrained(VISION_ENCODER_PATH)

    # Build model
    print("Building Baize-MLLM model...")
    model = BaizeMLLM(LLM_PATH, VISION_ENCODER_PATH)
    model.image_token = IMAGE_TOKEN
    model.image_token_id = image_token_id

    # Resize LLM embeddings
    model.llm.resize_token_embeddings(len(tokenizer))
    print(f"LLM embeddings resized to {len(tokenizer)} tokens")

    if args.load_projector:
        model.multi_modal_projector.load_state_dict(
            torch.load(args.load_projector, map_location="cpu")
        )
        print(f"Loaded projector from {args.load_projector}")

    stages = ["1", "1.5", "2"] if args.stage == "all" else [args.stage]

    for stage in stages:
        cfg = stage_configs[stage]

        if args.data_dir:
            cfg["data_dir"] = args.data_dir
        if args.output_dir:
            cfg["output_dir"] = args.output_dir
        if args.lr:
            cfg["lr"] = args.lr
        if args.batch_size is not None:
            cfg["batch_size"] = args.batch_size
        if args.grad_accum is not None:
            cfg["grad_accum"] = args.grad_accum
        if args.use_lora:
            cfg["use_lora"] = True

        if not os.path.exists(cfg["data_dir"]):
            print(f"WARNING: Data dir {cfg['data_dir']} not found, skipping stage {stage}")
            continue

        tar_files = [f for f in os.listdir(cfg["data_dir"]) if f.endswith('.tar')]
        if not tar_files:
            print(f"WARNING: No .tar files in {cfg['data_dir']}, skipping stage {stage}")
            continue

        losses = train_stage(
            model=model,
            tokenizer=tokenizer,
            image_processor=image_processor,
            image_token_id=image_token_id,
            data_dir=cfg["data_dir"],
            output_dir=cfg["output_dir"],
            stage=stage,
            lr=cfg["lr"],
            num_epochs=args.epochs,
            batch_size=cfg["batch_size"],
            max_samples=args.max_samples,
            freeze_llm=cfg["freeze_llm"],
            freeze_vision=cfg["freeze_vision"],
            gradient_accumulation_steps=cfg["grad_accum"],
            num_workers=args.num_workers,
            max_len=args.max_len,
            use_lora=cfg["use_lora"],
            lora_rank=args.lora_rank,
            lora_alpha=args.lora_alpha,
            save_interval=args.save_interval,
            log_interval=args.log_interval,
        )

        # Load projector for next stage
        if stage != "2":
            projector_path = os.path.join(cfg["output_dir"], "final", "projector.pt")
            if os.path.exists(projector_path):
                model.multi_modal_projector.load_state_dict(
                    torch.load(projector_path, map_location="cpu")
                )
                print(f"Loaded projector for next stage from {projector_path}")

    print("\nAll stages complete!")


if __name__ == "__main__":
    main()
