"""
BaizeMLLM: LLaVA-style multimodal model using baize2b (NemotronH) as LLM backbone.
Architecture: SigLIP vision encoder → MLP Projector → NemotronH LLM
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from PIL import Image
import io
import os
import json
import webdataset as wds
import math
import random
import time
from pathlib import Path


SIGLIP_HIDDEN_SIZE = 1152
IMAGE_TOKEN_ID = 129264  # <｜deepseek_image｜> in baize2b tokenizer
SIGLIP_IMAGE_SIZE = 384
SIGLIP_PATCH_SIZE = 14
SIGLIP_NUM_PATCHES = (SIGLIP_IMAGE_SIZE // SIGLIP_PATCH_SIZE) ** 2  # 729


class MLPProjector(nn.Module):
    """2-layer MLP projector: vision_dim → llm_hidden_dim"""

    def __init__(self, vision_dim=SIGLIP_HIDDEN_SIZE, llm_hidden_dim=2048):
        super().__init__()
        self.fc1 = nn.Linear(vision_dim, llm_hidden_dim)
        self.fc2 = nn.Linear(llm_hidden_dim, llm_hidden_dim)
        self.act = nn.GELU()

    def forward(self, x):
        x = self.fc1(x)
        x = self.act(x)
        x = self.fc2(x)
        return x


class BaizeMLLM(nn.Module):
    """
    Multimodal model: SigLIP + MLP Projector + NemotronH LLM
    """

    def __init__(
        self,
        llm_model_path,
        vision_encoder_path,
        llm_hidden_size=2048,
        torch_dtype=torch.bfloat16,
    ):
        super().__init__()
        self.torch_dtype = torch_dtype
        self.llm_hidden_size = llm_hidden_size

        from transformers import (
            AutoModelForCausalLM,
            AutoTokenizer,
            AutoModel,
            AutoProcessor,
        )

        # Load LLM
        print(f"[BaizeMLLM] Loading LLM from {llm_model_path} ...")
        self.llm = AutoModelForCausalLM.from_pretrained(
            llm_model_path,
            torch_dtype=torch_dtype,
            trust_remote_code=True,
        )
        self.tokenizer = AutoTokenizer.from_pretrained(
            llm_model_path,
            trust_remote_code=True,
        )

        # Load vision encoder (SigLIP)
        print(f"[BaizeMLLM] Loading vision encoder from {vision_encoder_path} ...")
        self.vision_processor = AutoProcessor.from_pretrained(vision_encoder_path)
        self.vision_encoder = AutoModel.from_pretrained(
            vision_encoder_path,
            torch_dtype=torch_dtype,
        ).vision_model

        # Projector
        self.projector = MLPProjector(
            vision_dim=SIGLIP_HIDDEN_SIZE,
            llm_hidden_dim=llm_hidden_size,
        ).to(torch_dtype)

        # Ensure image token exists
        if IMAGE_TOKEN_ID >= self.tokenizer.vocab_size:
            raise ValueError(
                f"Image token ID {IMAGE_TOKEN_ID} >= vocab_size {self.tokenizer.vocab_size}"
            )

        print(
            f"[BaizeMLLM] LLM vocab={self.llm.config.vocab_size}, "
            f"hidden={llm_hidden_size}, image_token_id={IMAGE_TOKEN_ID}, "
            f"num_patches={SIGLIP_NUM_PATCHES}"
        )

    def get_input_embeddings(self):
        return self.llm.get_input_embeddings()

    def encode_images(self, pixel_values):
        """Encode images with SigLIP → (B, num_patches, 1152)"""
        with torch.no_grad():
            outputs = self.vision_encoder(pixel_values)
        # last_hidden_state: (B, num_patches+1, hidden) — +1 for CLS token
        # We take all patch tokens (exclude CLS at position 0)
        patch_features = outputs.last_hidden_state[:, 1:, :]  # (B, 729, 1152)
        return patch_features

    def forward(self, input_ids, pixel_values, attention_mask=None, labels=None):
        """
        Forward pass:
        1. Encode images → project to LLM dim
        2. Get text embeddings
        3. Replace image token positions with projected vision features
        4. Forward through LLM

        Args:
            input_ids: (B, seq_len) — contains IMAGE_TOKEN_ID at image positions
            pixel_values: (B, 3, H, W) — preprocessed images
            attention_mask: (B, seq_len)
            labels: (B, seq_len) — -100 for non-target positions
        """
        B = input_ids.shape[0]

        # 1. Encode and project images
        if pixel_values is not None:
            vision_features = self.encode_images(pixel_values)  # (B, 729, 1152)
            projected = self.projector(vision_features)  # (B, 729, llm_hidden)
        else:
            projected = None

        # 2. Get input embeddings
        embed_tokens = self.get_input_embeddings()
        inputs_embeds = embed_tokens(input_ids)  # (B, seq_len, hidden)

        # 3. Replace image token positions with projected vision features
        if projected is not None:
            num_img_tokens = SIGLIP_NUM_PATCHES  # 729
            for b in range(B):
                # Find image token positions
                img_positions = (input_ids[b] == IMAGE_TOKEN_ID).nonzero(as_tuple=True)[0]
                if len(img_positions) > 0:
                    # Replace each image token with corresponding vision feature
                    for i, pos in enumerate(img_positions):
                        if i < num_img_tokens:
                            inputs_embeds[b, pos] = projected[b, i]
                        else:
                            # More image tokens than patches — shouldn't happen
                            pass

        # 4. Forward through LLM
        outputs = self.llm(
            inputs_embeds=inputs_embeds,
            attention_mask=attention_mask,
            labels=labels,
        )
        return outputs

    def freeze_vision(self):
        """Freeze vision encoder"""
        for p in self.vision_encoder.parameters():
            p.requires_grad = False

    def freeze_llm(self):
        """Freeze LLM"""
        for p in self.llm.parameters():
            p.requires_grad = False

    def freeze_all_except_projector(self):
        """Stage 1: only train projector"""
        self.freeze_vision()
        self.freeze_llm()
        for p in self.projector.parameters():
            p.requires_grad = True

    def get_trainable_params(self):
        """Return list of trainable parameter names"""
        return [n for n, p in self.named_parameters() if p.requires_grad]

    def save_checkpoint(self, path):
        """Save projector (and optionally LLM) state"""
        os.makedirs(path, exist_ok=True)
        # Save projector
        torch.save(self.projector.state_dict(), os.path.join(path, "projector.pt"))
        # Save tokenizer
        self.tokenizer.save_pretrained(path)
        print(f"[BaizeMLLM] Saved projector to {path}/projector.pt")

    def save_full(self, path):
        """Save full model (projector + LLM)"""
        os.makedirs(path, exist_ok=True)
        torch.save(self.projector.state_dict(), os.path.join(path, "projector.pt"))
        self.llm.save_pretrained(path)
        self.tokenizer.save_pretrained(path)
        print(f"[BaizeMLLM] Saved full model to {path}")
