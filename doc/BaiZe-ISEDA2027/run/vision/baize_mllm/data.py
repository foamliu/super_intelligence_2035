"""WebDataset data loader for LLaVA-style training data."""

import io
import json
import torch
from torch.utils.data import Dataset, DataLoader
from PIL import Image
import webdataset as wds
import os


def make_webdataset_loader(data_dir, tokenizer, image_processor, batch_size=1, num_workers=4, shuffle=True, max_samples=None):
    """Create a webdataset loader from tar files in data_dir.

    Expected format (LLaVA webdataset):
    - tar files containing .jpg/.png images and .json metadata
    - json has 'conversations' or 'messages' field with role/content
    """
    # Find all tar files
    tar_files = sorted([os.path.join(data_dir, f) for f in os.listdir(data_dir) if f.endswith('.tar')])

    if not tar_files:
        raise FileNotFoundError(f"No .tar files found in {data_dir}")

    # Create webdataset pipeline
    dataset = wds.WebDataset(tar_files, shardshuffle=100 if shuffle else False)

    if shuffle:
        dataset = dataset.shuffle(1000)

    if max_samples:
        dataset = dataset.slice(max_samples)

    def decode_sample(sample):
        """Decode a webdataset sample into image + conversation."""
        # Find image file
        image_key = None
        for key in sample:
            if key.endswith(('.jpg', '.jpeg', '.png', '.webp')):
                image_key = key
                break

        # Find json file
        json_key = None
        for key in sample:
            if key.endswith('.json'):
                json_key = key
                break

        if image_key is None or json_key is None:
            return None

        # Parse image
        image = Image.open(io.BytesIO(sample[image_key])).convert('RGB')

        # Parse json
        meta = json.loads(sample[json_key])

        # Extract conversations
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

        # Process image
        pixel_values = image_processor(images=image, return_tensors="pt")['pixel_values']

        return {
            'pixel_values': pixel_values.squeeze(0),
            'conversations': conversations,
            'image': image,
        }

    dataset = dataset.map(decode_sample, handler=lambda e: None)

    # Filter None
    dataset = dataset.select(lambda x: x is not None)

    # Collate function
    def collate_fn(batch):
        # Filter None
        batch = [b for b in batch if b is not None]
        if not batch:
            return None

        pixel_values = torch.stack([b['pixel_values'] for b in batch])

        # Tokenize conversations
        all_input_ids = []
        all_labels = []
        all_attention_masks = []

        for b in batch:
            convs = b['conversations']
            # Build token sequence: <image> + conversation
            input_ids = []
            labels = []

            # Start with image token placeholder
            # SigLIP 384/14 = 27x27 = 729 patches, minus CLS = 728
            num_image_tokens = 728
            input_ids.append(image_token_id_placeholder)
            input_ids.extend([image_token_id_placeholder] * (num_image_tokens - 1))
            labels.extend([-100] * num_image_tokens)

            for conv in convs:
                role = conv['role']
                content = conv['content']

                # Replace <image> in content with nothing (already added)
                content = content.replace('<image>', '').strip()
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
                    labels.extend(tokens)  # Only assistant tokens are labels

            # Add BOS at the start
            bos_id = tokenizer.bos_token_id if tokenizer.bos_token_id else 1
            input_ids = [bos_id] + input_ids
            labels = [-100] + labels

            attention_mask = [1] * len(input_ids)
            all_input_ids.append(torch.tensor(input_ids))
            all_labels.append(torch.tensor(labels))
            all_attention_masks.append(torch.tensor(attention_mask))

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

    loader = DataLoader(
        dataset,
        batch_size=None,
        num_workers=num_workers,
        pin_memory=True,
    )

    return loader


# Placeholder for image token ID - set by training script
image_token_id_placeholder = -200


def set_image_token_id(token_id):
    global image_token_id_placeholder
    image_token_id_placeholder = token_id


class SimpleImageTextDataset(Dataset):
    """Simple dataset for smaller datasets (stage 1 558K)."""

    def __init__(self, data_dir, tokenizer, image_processor, max_samples=None):
        self.data_dir = data_dir
        self.tokenizer = tokenizer
        self.image_processor = image_processor

        # Find tar files
        self.tar_files = sorted([os.path.join(data_dir, f) for f in os.listdir(data_dir) if f.endswith('.tar')])
        self.samples = []
        self._loaded = False
        self.max_samples = max_samples

    def _load_index(self):
        """Pre-index tar files to get sample count."""
        if self._loaded:
            return
        # Just count files for now, actual loading is lazy via wds
        self._loaded = True
