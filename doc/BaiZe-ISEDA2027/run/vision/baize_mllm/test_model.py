"""Quick test for Baize-MLLM model loading and forward pass."""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import torch
from PIL import Image
import numpy as np

print("Importing baize_mllm_model...")
t0 = time.time()
from baize_mllm_model import BaizeMLLM
print(f"Import took {time.time()-t0:.1f}s")

LLM_PATH = "/nas_data/app.e0031982/models/baize2b/hf_iter_480000"
VISION_PATH = "/nas_data/app.e0031982/models/siglip-so400m-patch14-384"

print("\nLoading Baize-MLLM model...")
t0 = time.time()
model = BaizeMLLM(
    llm_path=LLM_PATH,
    vision_path=VISION_PATH,
)
print(f"Model loaded in {time.time()-t0:.1f}s")

print(f"\nLLM hidden size: {model.llm_hidden_size}")
print(f"Vision hidden size: {model.vision_hidden_size}")
print(f"Image token: {model.image_token_str} (id={model.image_token_id})")
print(f"Vocab size: {len(model.tokenizer)}")

# Count params
total = sum(p.numel() for p in model.parameters())
trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"\nTotal params: {total:,}")
print(f"Trainable params: {trainable:,}")

# Test forward pass
print("\nMoving to GPU...")
device = torch.device("cuda:6")  # Use GPU6 (vision line)
model = model.to(device)
model.eval()

# Create dummy image
dummy_image = Image.fromarray(np.random.randint(0, 255, (384, 384, 3), dtype=np.uint8))

# Process image
proc = model.image_processor(images=dummy_image, return_tensors="pt")
pixel_values = proc["pixel_values"].to(device)
print(f"Pixel values shape: {pixel_values.shape}")

# Test image encoding
print("\nTesting image encoding...")
with torch.no_grad():
    image_features = model.encode_images(pixel_values)
print(f"Image features shape: {image_features.shape}")
print(f"Expected: (1, 729, {model.llm_hidden_size})")  # 729 = 27^2 patches

# Test full forward
print("\nTesting full forward pass...")
num_patches = (384 // 14) ** 2  # 729
prompt = f"USER: {model.image_token_str * num_patches}\nDescribe this image.\nASSISTANT:"
inputs = model.tokenizer(prompt, return_tensors="pt")
input_ids = inputs["input_ids"].to(device)
attention_mask = inputs["attention_mask"].to(device)

print(f"Input IDs shape: {input_ids.shape}")
print(f"Num image tokens: {(input_ids == model.image_token_id).sum().item()}")

with torch.no_grad():
    outputs = model(
        input_ids=input_ids,
        pixel_values=pixel_values,
        attention_mask=attention_mask,
        labels=input_ids.clone(),
    )

print(f"Loss: {outputs.loss.item():.4f}")
print(f"Logits shape: {outputs.logits.shape}")

# Test generation
print("\nTesting generation...")
with torch.no_grad():
    output_ids = model.generate(
        input_ids=input_ids,
        pixel_values=pixel_values,
        attention_mask=attention_mask,
        max_new_tokens=32,
        do_sample=False,
    )
new_tokens = output_ids[0, input_ids.shape[1]:]
response = model.tokenizer.decode(new_tokens, skip_special_tokens=True)
print(f"Generated: {response[:200]}")

print("\n✅ All tests passed!")
