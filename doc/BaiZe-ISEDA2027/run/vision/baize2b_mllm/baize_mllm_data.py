import webdataset as wds
import torch
import json
import io
from PIL import Image
from torch.utils.data import Dataset


def make_webdataset_loader(
    tar_paths,
    image_processor,
    tokenizer,
    max_length=2048,
    image_token_index=-200,
    is_stage1=False,
    shuffle_buffer=1000,
    batch_size=4,
    num_workers=4,
):
    def preprocess(sample):
        try:
            image_data = sample.get("jpg") or sample.get("png") or sample.get("jpeg") or sample.get("webp")
            if image_data is None:
                for k in sample:
                    if k.lower() in ("jpg", "png", "jpeg", "webp", "image"):
                        image_data = sample[k]
                        break
            if image_data is None:
                return None

            image = Image.open(io.BytesIO(image_data)).convert("RGB")

            json_data = None
            for k in ("json", "txt"):
                if k in sample:
                    try:
                        raw = sample[k]
                        if isinstance(raw, bytes):
                            raw = raw.decode("utf-8")
                        json_data = json.loads(raw) if isinstance(raw, str) else raw
                    except Exception:
                        json_data = None
                    if json_data:
                        break

            if json_data is None:
                return None

            conversations = json_data.get("conversations", [])
            if not conversations:
                if "caption" in json_data:
                    conversations = [
                        {"from": "human", "value": "Describe this image."},
                        {"from": "gpt", "value": json_data["caption"]},
                    ]
                else:
                    return None

            text_parts = []
            assistant_parts = []
            for i, conv in enumerate(conversations):
                role = conv.get("from", conv.get("role", ""))
                content = conv.get("value", conv.get("content", ""))
                if role in ("human", "user"):
                    if i == 0 and "<image>" not in content:
                        text_parts.append(f"<image>\n{content}")
                    else:
                        text_parts.append(content)
                elif role in ("gpt", "assistant"):
                    text_parts.append(content)
                    assistant_parts.append(content)

            if is_stage1:
                if len(conversations) >= 2:
                    human_text = conversations[0].get("value", "").replace("<image>", "")
                    gpt_text = conversations[1].get("value", "")
                    human_ids = tokenizer(human_text, add_special_tokens=False).input_ids
                    gpt_ids = tokenizer(gpt, add_special_tokens=False).input_ids + [tokenizer.eos_token_id]
                    input_ids = [tokenizer.bos_token_id] + [image_token_index] + human_ids + gpt_ids
                    labels = [-100] * (1 + 1 + len(human_ids)) + gpt_ids
                else:
                    return None
            else:
                full_text = ""
                labels_text = ""
                for i, conv in enumerate(conversations):
                    role = conv.get("from", conv.get("role", ""))
                    content = conv.get("value", conv.get("content", ""))
                    if role in ("human", "user"):
                        full_text += f"<|im_start|>user\n{content}<|im_end|>\n"
                        labels_text += "<|im_start|>user\n" + "#"*len(content) + "<|im_end|>\n"
                    elif role in ("gpt", "assistant"):
                        full_text += f"<|im_start|>assistant\n{content}<|im_end|>\n"
                        labels_text += f"<|im_start|>assistant\n{content}<|im_end|>\n"

                input_ids = tokenizer(full_text, add_special_tokens=False, truncation=True, max_length=max_length).input_ids
                labels = tokenizer(labels_text, add_special_tokens=False, truncation=True, max_length=max_length).input_ids
                labels = [l if l != ord('#') else -100 for l in labels]

            input_ids = input_ids[:max_length]
            labels = labels[:max_length]

            input_ids = [image_token_index if t == tokenizer.convert_tokens_to_ids("<image>") else t for t in input_ids]

            try:
                processed = image_processor(image, return_tensors="pt")
                pixel_values = processed["pixel_values"].squeeze(0)
            except Exception:
                return None

            attention_mask = [1] * len(input_ids)

            return {
                "input_ids": torch.tensor(input_ids, dtype=torch.long),
                "labels": torch.tensor(labels, dtype=torch.long),
                "pixel_values": pixel_values,
                "attention_mask": torch.tensor(attention_mask, dtype=torch.long),
            }
        except Exception as e:
            return None

    dataset = wds.WebDataset(tar_paths, shardshuffle=False)
    if shuffle_buffer > 0:
        dataset = dataset.shuffle(shuffle_buffer)
    dataset = dataset.map(preprocess, handler=wds.warn_and_continue)
    dataset = dataset.select(lambda x: x is not None)
    dataset = dataset.batched(batch_size, partial=True)

    loader = torch.utils.data.DataLoader(
        dataset,
        batch_size=None,
        num_workers=num_workers,
        pin_memory=True,
    )
    return loader


def collate_fn(batch, pad_token_id=0, image_token_index=-200):
    max_len = max(b["input_ids"].shape[0] for b in batch)
    input_ids = []
    labels = []
    attention_mask = []
    pixel_values = []
    for b in batch:
        pad_len = max_len - b["input_ids"].shape[0]
        input_ids.append(torch.cat([b["input_ids"], torch.full((pad_len,), pad_token_id, dtype=torch.long)]))
        labels.append(torch.cat([b["labels"], torch.full((pad_len,), -100, dtype=torch.long)]))
        attention_mask.append(torch.cat([b["attention_mask"], torch.zeros(pad_len, dtype=torch.long)]))
        pixel_values.append(b["pixel_values"])

    return {
        "input_ids": torch.stack(input_ids),
        "labels": torch.stack(labels),
        "attention_mask": torch.stack(attention_mask),
        "pixel_values": torch.stack(pixel_values),
    }
