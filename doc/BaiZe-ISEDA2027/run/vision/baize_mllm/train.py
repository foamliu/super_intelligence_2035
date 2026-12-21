"""Training script for Baize-MLLM (3-stage LLaVA-OneVision-2.5 method).

Stage 1: Projector alignment (freeze LLM + vision encoder, train projector only)
Stage 1.5: Mid-training (freeze vision encoder, fine-tune LLM + projector)  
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
from transformers import AutoTokenizer, get_linear_schedule_with_warmup
from transformers.models.siglip import SiglipImageProcessorFast
import webdataset as wds
import io
from PIL import Image

# Add parent dir to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import BaizeMLLM, LlavaMultiModalProjector

# Constants
LLM_PATH = "/nas_data/app.e0031982/models/baize2b/hf_iter_480000"
VISION_ENCODER_PATH = "/nas_data/app.e0031982/models/baize2b_mllm/vision_encoder"
OUTPUT_BASE = "/nas_data/app.e0031982/models/baize2b_mllm"

# SigLIP so400m-patch14-384: 384/14 = 27.43 -> 27x27 = 729 patches, drop CLS = 728
NUM_IMAGE_TOKENS = 728

# Add image token to tokenizer
IMAGE_TOKEN = "<image>"


def add_image_token_to_tokenizer(tokenizer):
    """Add <image> token to tokenizer."""
    num_added = tokenizer.add_tokens([IMAGE_TOKEN])
    image_token_id = tokenizer.convert_tokens_to_ids(IMAGE_TOKEN)
    print(f"Added {num_added} image token(s), <image> = {image_token_id}")
    return image_token_id


def resize_llm_embeddings(model, tokenizer):
    """Resize LLM embeddings to match new vocab size."""
    model.llm.resize_token_embeddings(len(tokenizer))


def make_webdataset_pipeline(data_dir, image_processor, tokenizer, image_token_id,
                              batch_size=1, num_workers=4, shuffle=True, max_samples=None):
    """Create a webdataset pipeline for LLaVA training data."""

    tar_files = sorted([os.path.join(data_dir, f) for f in os.listdir(data_dir) if f.endswith('.tar')])
    if not tar_files:
        raise FileNotFoundError(f"No .tar files in {data_dir}")

    dataset = wds.WebDataset(tar_files, shardshuffle=200 if shuffle else False)
    if shuffle:
        dataset = dataset.shuffle(1000)
    if max_samples:
        dataset = dataset.decode().slice(max_samples)

    def decode_sample(sample):
        image_key = None
        for key in sample:
            if key.endswith(('.jpg', '.jpeg', '.png', '.webp')):
                image_key = key
                break

        json_key = None
        for key in sample:
            if key.endswith('.json'):
                json_key = key
                break

        if image_key is None or json_key is None:
            return None

        try:
            image = Image.open(io.BytesIO(sample[image_key])).convert('RGB')
            meta = json.loads(sample[json_key])
        except Exception:
            return None

        conversations = []
        if 'conversations' in meta:
            for conv in meta['conversations']:
                role = 'user' if conv.get('from', conv.get('role', '')) in ('human', 'user') else 'assistant'
                content = conv.get('value', conv.get('content', ''))
                conversations.append({'role': role, 'content': content})
        elif 'messages' in meta:
            for msg in meta['messages']:
                role = msg.get('role', 'user')
                content = msg.get('content', '')
                conversations.append({'role': role, 'content': content})
        elif 'caption' in meta:
            conversations = [
                {'role': 'user', 'content': 'Describe this image.'},
                {'role': 'assistant', 'content': meta['caption']}
            ]
        elif 'text' in meta:
            conversations = [
                {'role': 'user', 'content': 'Describe this image.'},
                {'role': 'assistant', 'content': meta['text']}
            ]
        else:
            return None

        pixel_values = image_processor(images=image, return_tensors="pt")['pixel_values'].squeeze(0)

        return {
            'pixel_values': pixel_values,
            'conversations': conversations,
        }

    dataset = dataset.map(decode_sample, handler=lambda e: None)
    dataset = dataset.select(lambda x: x is not None)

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

            # Image tokens
            input_ids.extend([image_token_id] * NUM_IMAGE_TOKENS)
            labels.extend([-100] * NUM_IMAGE_TOKENS)

            for conv in convs:
                role = conv['role']
                content = conv['content'].replace('<image>', '').strip()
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

            bos_id = tokenizer.bos_token_id if tokenizer.bos_token_id else 1
            input_ids = [bos_id] + input_ids
            labels = [-100] + labels

            # Truncate to max length
            max_len = 2048
            if len(input_ids) > max_len:
                input_ids = input_ids[:max_len]
                labels = labels[:max_len]

            attention_mask = [1] * len(input_ids)
            all_input_ids.append(torch.tensor(input_ids, dtype=torch.long))
            all_labels.append(torch.tensor(labels, dtype=torch.long))
            all_attention_masks.append(torch.tensor(attention_mask, dtype=torch.long))

        # Pad to same length
        max_len = max(x.shape[0] for x in all_input_ids)
        for i in range(len(all_input_ids)):
            pad_len = max_len - all_input_ids[i].shape[0]
            all_input_ids[i] = torch.cat([all_input_ids[i], torch.zeros(pad_len, dtype=torch.long)])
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
                stage_name, lr, num_epochs, batch_size, max_samples=None, freeze_llm=False,
                freeze_vision=True, gradient_accumulation_steps=1, max_grad_norm=1.0,
                warmup_ratio=0.03, num_workers=4, log_interval=10, save_interval=500):
    """Train one stage."""

    print(f"\n{'='*60}")
    print(f"Stage: {stage_name}")
    print(f"Data: {data_dir}")
    print(f"Output: {output_dir}")
    print(f"LR: {lr}, Epochs: {num_epochs}, Batch: {batch_size}")
    print(f"Freeze LLM: {freeze_llm}, Freeze Vision: {freeze_vision}")
    print(f"{'='*60}\n")

    os.makedirs(output_dir, exist_ok=True)

    # Freeze/unfreeze parameters
    if freeze_vision:
        for param in model.vision_tower.parameters():
            param.requires_grad = False
        print("Vision encoder: FROZEN")

    if freeze_llm:
        for param in model.llm.parameters():
            param.requires_grad = False
        print("LLM: FROZEN")
    else:
        for param in model.llm.parameters():
            param.requires_grad = True
        print("LLM: TRAINABLE")

    # Projector is always trainable
    for param in model.multi_modal_projector.parameters():
        param.requires_grad = True
    print("Projector: TRAINABLE")

    # Count trainable parameters
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in model.parameters())
    print(f"Trainable: {trainable:,} / {total:,} ({100*trainable/total:.2f}%)")

    # Create data loader
    loader = make_webdataset_pipeline(
        data_dir, image_processor, tokenizer, image_token_id,
        batch_size=batch_size, num_workers=num_workers, shuffle=True, max_samples=max_samples
    )

    # Optimizer
    trainable_params = [p for p in model.parameters() if p.requires_grad]
    optimizer = AdamW(trainable_params, lr=lr, weight_decay=0.0)

    # Move to GPU
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)
    model.train()

    # Training loop
    global_step = 0
    losses = []

    for epoch in range(num_epochs):
        print(f"\n--- Epoch {epoch+1}/{num_epochs} ---")
        epoch_start = time.time()

        for i, batch in enumerate(loader):
            if batch is None:
                continue

            input_ids = batch['input_ids'].to(device)
            pixel_values = batch['pixel_values'].to(device)
            attention_mask = batch['attention_mask'].to(device)
            labels = batch['labels'].to(device)

            try:
                outputs = model(
                    input_ids=input_ids,
                    pixel_values=pixel_values,
                    attention_mask=attention_mask,
                    labels=labels,
                )
                loss = outputs.loss / gradient_accumulation_steps
                loss.backward()
            except Exception as e:
                print(f"Step {i}: error {e}, skipping")
                continue

            if (i + 1) % gradient_accumulation_steps == 0:
                torch.nn.utils.clip_grad_norm_(trainable_params, max_grad_norm)
                optimizer.step()
                optimizer.zero_grad()
                global_step += 1
                losses.append(loss.item() * gradient_accumulation_steps)

                if global_step % log_interval == 0:
                    avg_loss = sum(losses[-log_interval:]) / len(losses[-log_interval:])
                    elapsed = time.time() - epoch_start
                    print(f"  Step {global_step} | Loss: {avg_loss:.4f} | Time: {elapsed:.1f}s")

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

    # Save loss curve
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
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--grad-accum", type=int, default=16)
    parser.add_argument("--max-samples", type=int, default=None)
    parser.add_argument("--num-workers", type=int, default=4)
    parser.add_argument("--load-projector", type=str, default=None, help="Load pre-trained projector from path")
    args = parser.parse_args()

    # Stage configs
    stage_configs = {
        "1": {
            "data_dir": f"{OUTPUT_BASE}/data/stage1",
            "output_dir": f"{OUTPUT_BASE}/stage1",
            "lr": 1e-3,
            "freeze_llm": True,
            "freeze_vision": True,
            "batch_size": 2,
            "grad_accum": 8,  # effective batch 16
        },
        "1.5": {
            "data_dir": f"{OUTPUT_BASE}/data/stage1.5",
            "output_dir": f"{OUTPUT_BASE}/stage1.5",
            "lr": 2e-5,
            "freeze_llm": False,
            "freeze_vision": True,
            "batch_size": 1,
            "grad_accum": 16,
        },
        "2": {
            "data_dir": f"{OUTPUT_BASE}/data/stage2",
            "output_dir": f"{OUTPUT_BASE}/stage2",
            "lr": 2e-5,
            "freeze_llm": False,
            "freeze_vision": True,
            "batch_size": 1,
            "grad_accum": 16,
        },
    }

    # Load tokenizer
    tokenizer = AutoTokenizer.from_pretrained(LLM_PATH, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # Add image token
    image_token_id = add_image_token_to_tokenizer(tokenizer)

    # Load image processor
    image_processor = SiglipImageProcessorFast.from_pretrained(VISION_ENCODER_PATH)

    # Build model
    print("Building Baize-MLLM model...")
    model = BaizeMLLM(LLM_PATH, VISION_ENCODER_PATH)
    model.image_token = IMAGE_TOKEN
    model.image_token_id = image_token_id

    # Resize LLM embeddings
    resize_llm_embeddings(model, tokenizer)
    print(f"LLM embeddings resized to {len(tokenizer)} tokens")

    # Load pre-trained projector if specified
    if args.load_projector:
        model.multi_modal_projector.load_state_dict(
            torch.load(args.load_projector, map_location="cpu")
        )
        print(f"Loaded projector from {args.load_projector}")

    # Run stage(s)
    stages = ["1", "1.5", "2"] if args.stage == "all" else [args.stage]

    for stage in stages:
        cfg = stage_configs[stage]

        # Override with command line args
        if args.data_dir:
            cfg["data_dir"] = args.data_dir
        if args.output_dir:
            cfg["output_dir"] = args.output_dir
        if args.lr:
            cfg["lr"] = args.lr
        if args.batch_size:
            cfg["batch_size"] = args.batch_size
        if args.grad_accum:
            cfg["grad_accum"] = args.grad_accum

        # Check data exists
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
            stage_name=f"Stage {stage}",
            lr=cfg["lr"],
            num_epochs=args.epochs,
            batch_size=cfg["batch_size"],
            max_samples=args.max_samples,
            freeze_llm=cfg["freeze_llm"],
            freeze_vision=cfg["freeze_vision"],
            gradient_accumulation_steps=cfg["grad_accum"],
            num_workers=args.num_workers,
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
