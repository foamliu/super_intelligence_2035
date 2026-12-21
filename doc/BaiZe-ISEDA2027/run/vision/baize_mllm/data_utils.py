"""Webdataset data loading for LLaVA training stages."""

import io
import json
import os
import re
from pathlib import Path

import torch
import webdataset as wds
from PIL import Image


IMAGE_TOKEN = "<｜deepseek_image｜>"
IMAGE_TOKEN_ID = 129264


def load_tokenizer(baize2b_path="/nas_data/app.e0031982/models/baize2b/hf_iter_480000/"):
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(baize2b_path, trust_remote_code=True)
    return tok


def extract_stage1_samples(sample):
    """Stage 1: Each sample has multiple image-caption pairs."""
    results = []

    json_data = sample.get("json")
    if json_data is None:
        return results

    if isinstance(json_data, bytes):
        json_data = json.loads(json_data)
    elif isinstance(json_data, str):
        json_data = json.loads(json_data)

    prompts = json_data.get("prompts", [])
    captions = json_data.get("captions", [])

    # Find all image keys in the sample
    image_keys = sorted([k for k in sample.keys() if k.startswith("img") and k.endswith((".jpg", ".png", ".webp"))])

    for i in range(min(len(prompts), len(captions), len(image_keys))):
        img_data = sample[image_keys[i]]
        if isinstance(img_data, str):
            img_data = img_data.encode("latin-1")

        try:
            img = Image.open(io.BytesIO(img_data)).convert("RGB")
        except Exception:
            continue

        prompt = prompts[i].replace("<image>", IMAGE_TOKEN)
        caption = captions[i]

        results.append({
            "image": img,
            "conversation": [
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": caption},
            ],
        })

    return results


def extract_stage2_samples(sample):
    """Stage 2: Instruction tuning with conversations."""
    results = []

    json_data = sample.get("json")
    if json_data is None:
        return results

    if isinstance(json_data, bytes):
        json_data = json.loads(json_data)
    elif isinstance(json_data, str):
        json_data = json.loads(json_data)

    conversations = json_data.get("conversations") or json_data.get("messages")

    image_keys = sorted([k for k in sample.keys() if k.startswith("img") and k.endswith((".jpg", ".png", ".webp"))])

    if not conversations and "caption" in json_data:
        caption = json_data["caption"]
        prompt = json_data.get("prompt", "Describe this image.")
        if "<image>" in prompt:
            prompt = prompt.replace("<image>", IMAGE_TOKEN)
        else:
            prompt = f"{IMAGE_TOKEN}\n{prompt}"

        for i, img_key in enumerate(image_keys):
            img_data = sample[img_key]
            if isinstance(img_data, str):
                img_data = img_data.encode("latin-1")
            try:
                img = Image.open(io.BytesIO(img_data)).convert("RGB")
            except Exception:
                continue
            results.append({
                "image": img,
                "conversation": [
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": caption},
                ],
            })
        return results

    if not conversations:
        return results

    # Format conversations
    formatted_convs = []
    for conv in conversations:
        if isinstance(conv, dict):
            role = conv.get("role", conv.get("from", "user"))
            content = conv.get("content", conv.get("value", conv.get("text", "")))
            if role in ("human", "user"):
                role = "user"
            elif role in ("gpt", "assistant", "model"):
                role = "assistant"
            content = content.replace("<image>", IMAGE_TOKEN)
            formatted_convs.append({"role": role, "content": str(content)})
        elif isinstance(conv, list) and len(conv) == 2:
            formatted_convs.append({"role": "user", "content": conv[0].replace("<image>", IMAGE_TOKEN)})
            formatted_convs.append({"role": "assistant", "content": str(conv[1])})

    if not formatted_convs:
        return results

    # Use first image if available
    for img_key in image_keys[:1]:
        img_data = sample[img_key]
        if isinstance(img_data, str):
            img_data = img_data.encode("latin-1")
        try:
            img = Image.open(io.BytesIO(img_data)).convert("RGB")
        except Exception:
            continue

        # Ensure first user message has image token
        if IMAGE_TOKEN not in formatted_convs[0]["content"] and formatted_convs[0]["role"] == "user":
            formatted_convs[0]["content"] = f"{IMAGE_TOKEN}\n{formatted_convs[0]['content']}"

        results.append({"image": img, "conversation": formatted_convs})

    if not results and image_keys:
        # Fallback: attach image to first user message
        img_data = sample[image_keys[0]]
        if isinstance(img_data, str):
            img_data = img_data.encode("latin-1")
        try:
            img = Image.open(io.BytesIO(img_data)).convert("RGB")
            if IMAGE_TOKEN not in formatted_convs[0]["content"] and formatted_convs[0]["role"] == "user":
                formatted_convs[0]["content"] = f"{IMAGE_TOKEN}\n{formatted_convs[0]['content']}"
            results.append({"image": img, "conversation": formatted_convs})
        except Exception:
            pass

    return results


def create_stage1_dataset(tar_pattern, shuffle_buffer=2000):
    """Create a webdataset for Stage 1 (image-caption pairs)."""
    dataset = wds.WebDataset(tar_pattern, shardshuffle=False)

    def split_samples(sample):
        samples = extract_stage1_samples(sample)
        return samples

    dataset = dataset.map(split_samples, handler=wds.warn_and_continue)
    dataset = dataset.flatten()  # Flatten list of samples into individual samples
    dataset = dataset.select(lambda x: x is not None and len(x) > 0)

    if shuffle_buffer > 0:
        dataset = dataset.shuffle(shuffle_buffer)

    return dataset


def create_stage2_dataset(tar_pattern, shuffle_buffer=2000):
    """Create a webdataset for Stage 2 (instruction tuning)."""
    dataset = wds.WebDataset(tar_pattern, shardshuffle=False)

    def split_samples(sample):
        samples = extract_stage2_samples(sample)
        return samples

    dataset = dataset.map(split_samples, handler=wds.warn_and_continue)
    dataset = dataset.flatten()
    dataset = dataset.select(lambda x: x is not None and len(x) > 0)

    if shuffle_buffer > 0:
        dataset = dataset.shuffle(shuffle_buffer)

    return dataset


def find_tar_files(data_dir):
    """Find all tar files in a directory."""
    tar_files = sorted(Path(data_dir).rglob("*.tar"))
    return [str(f) for f in tar_files]


def find_tar_pattern(data_dir):
    """Find tar files and return a brace pattern for webdataset."""
    tar_files = find_tar_files(data_dir)
    if not tar_files:
        return None
    if len(tar_files) == 1:
        return tar_files[0]
    return "{" + ",".join(tar_files) + "}"
