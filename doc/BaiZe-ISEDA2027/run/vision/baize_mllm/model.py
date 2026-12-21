"""Baize-MLLM: LLaVA-style multimodal model with NemotronH backbone.

Architecture: SigLIP vision encoder -> MLP projector -> NemotronH LLM
"""

import torch
import torch.nn as nn
from transformers import AutoModel, AutoModelForCausalLM, AutoTokenizer, AutoProcessor
from transformers import SiglipVisionModel, SiglipImageProcessor


class LlavaMultiModalProjector(nn.Module):
    def __init__(self, vision_hidden_size, llm_hidden_size):
        super().__init__()
        self.linear_1 = nn.Linear(vision_hidden_size, llm_hidden_size, bias=True)
        self.act = nn.GELU()
        self.linear_2 = nn.Linear(llm_hidden_size, llm_hidden_size, bias=True)

    def forward(self, image_features):
        return self.linear_2(self.act(self.linear_1(image_features)))


class BaizeMLLM(nn.Module):
    """LLaVA-style MLLM: SigLIP + Projector + NemotronH LLM."""

    def __init__(self, llm_path, vision_encoder_path, llm_hidden_size=2048):
        super().__init__()
        self.vision_tower = SiglipVisionModel.from_pretrained(vision_encoder_path, torch_dtype=torch.bfloat16)
        vision_hidden_size = self.vision_tower.config.hidden_size
        self.multi_modal_projector = LlavaMultiModalProjector(vision_hidden_size, llm_hidden_size)
        self.llm = AutoModelForCausalLM.from_pretrained(llm_path, torch_dtype=torch.bfloat16, trust_remote_code=True)
        self.llm_hidden_size = llm_hidden_size

        self.image_token = "<image>"
        self.image_token_id = None  # set after tokenizer is loaded

    def get_vision_features(self, pixel_values):
        with torch.no_grad():
            outputs = self.vision_tower(pixel_values=pixel_values)
            image_features = outputs.last_hidden_state
        # SigLIP: remove CLS token (first token), keep patch tokens
        # Actually for LLaVA-OneVision style, we keep all tokens or use CLS
        # Let's use all patch tokens (drop CLS for SigLIP)
        image_features = image_features[:, 1:, :]  # drop CLS token
        return image_features

    def encode_images(self, pixel_values):
        image_features = self.get_vision_features(pixel_values)
        image_features = self.multi_modal_projector(image_features)
        return image_features

    def forward(self, input_ids, pixel_values=None, attention_mask=None, labels=None, images_positions=None):
        """
        Args:
            input_ids: [B, seq_len] token ids with image_token_id placeholders
            pixel_values: [B, C, H, W] or None (for text-only)
            attention_mask: [B, seq_len]
            labels: [B, seq_len]
            images_positions: list of (batch_idx, start_pos, end_pos) for image token replacement
        """
        if pixel_values is not None and self.image_token_id is not None and self.image_token_id in input_ids:
            # Encode images
            image_features = self.encode_images(pixel_values)  # [num_images, num_patches, llm_hidden]

            # Get embeddings from LLM
            inputs_embeds = self.llm.get_input_embeddings()(input_ids)

            # Replace image token positions with image features
            img_idx = 0
            for b in range(input_ids.shape[0]):
                mask = input_ids[b] == self.image_token_id
                positions = mask.nonzero(as_tuple=True)[0]
                if len(positions) > 0 and img_idx < image_features.shape[0]:
                    n_tokens = len(positions)
                    n_features = image_features[img_idx].shape[0]
                    # Match sizes: if more features than tokens, truncate; if fewer, pad with last
                    if n_features >= n_tokens:
                        inputs_embeds[b, positions] = image_features[img_idx, :n_tokens]
                    else:
                        inputs_embeds[b, positions[:n_features]] = image_features[img_idx]
                        # Pad remaining with last feature
                        if n_tokens > n_features:
                            inputs_embeds[b, positions[n_features:]] = image_features[img_idx, -1:]
                    img_idx += 1

            outputs = self.llm(inputs_embeds=inputs_embeds, attention_mask=attention_mask, labels=labels)
            return outputs
        else:
            outputs = self.llm(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
            return outputs

    @torch.no_grad()
    def generate(self, input_ids, pixel_values=None, attention_mask=None, **kwargs):
        if pixel_values is not None and self.image_token_id is not None and self.image_token_id in input_ids:
            image_features = self.encode_images(pixel_values)
            inputs_embeds = self.llm.get_input_embeddings()(input_ids)

            img_idx = 0
            for b in range(input_ids.shape[0]):
                mask = input_ids[b] == self.image_token_id
                positions = mask.nonzero(as_tuple=True)[0]
                if len(positions) > 0 and img_idx < image_features.shape[0]:
                    n_tokens = len(positions)
                    n_features = image_features[img_idx].shape[0]
                    if n_features >= n_tokens:
                        inputs_embeds[b, positions] = image_features[img_idx, :n_tokens]
                    else:
                        inputs_embeds[b, positions[:n_features]] = image_features[img_idx]
                        if n_tokens > n_features:
                            inputs_embeds[b, positions[n_features:]] = image_features[img_idx, -1:]
                    img_idx += 1

            return self.llm.generate(inputs_embeds=inputs_embeds, attention_mask=attention_mask, **kwargs)
        else:
            return self.llm.generate(input_ids=input_ids, attention_mask=attention_mask, **kwargs)

    def save(self, path):
        import os
        os.makedirs(path, exist_ok=True)
        # Save projector
        torch.save(self.multi_modal_projector.state_dict(), os.path.join(path, "projector.pt"))
        # Save LLM
        self.llm.save_pretrained(os.path.join(path, "llm"))
        # Save vision tower config (don't save weights, they're frozen)
        with open(os.path.join(path, "config.txt"), "w") as f:
            f.write(f"vision_encoder: {self.vision_tower.config._name_or_path}\n")
            f.write(f"llm_hidden_size: {self.llm_hidden_size}\n")
            f.write(f"image_token: {self.image_token}\n")

    def load_projector(self, path):
        self.multi_modal_projector.load_state_dict(torch.load(path, map_location="cpu"))
