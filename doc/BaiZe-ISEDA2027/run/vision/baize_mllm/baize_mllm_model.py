"""Baize-MLLM: LLaVA-style multimodal model with NemotronH backbone.

Architecture: SigLIP vision encoder -> MLP projector -> NemotronH LLM
The LLM accepts inputs_embeds, so we replace <image> token positions
with projected vision features, exactly like standard LLaVA.
"""

import torch
import torch.nn as nn
from transformers import (
    AutoConfig,
    AutoModel,
    AutoModelForCausalLM,
    AutoTokenizer,
    SiglipImageProcessor,
    SiglipVisionModel,
)
from transformers.activations import ACT2FN


class BaizeMLLMProjector(nn.Module):
    """2-layer MLP projector: vision_hidden -> llm_hidden -> llm_hidden"""

    def __init__(self, vision_hidden_size: int, llm_hidden_size: int, act: str = "gelu"):
        super().__init__()
        self.linear_1 = nn.Linear(vision_hidden_size, llm_hidden_size, bias=True)
        self.act = ACT2FN[act]
        self.linear_2 = nn.Linear(llm_hidden_size, llm_hidden_size, bias=True)

    def forward(self, image_features):
        return self.linear_2(self.act(self.linear_1(image_features)))


class BaizeMLLM(nn.Module):
    """LLaVA-style MLLM: SigLIP + Projector + NemotronH.

    Args:
        llm_path: path to NemotronH checkpoint (hf_iter_480000)
        vision_path: path to SigLIP checkpoint
        image_token_str: the text token used as <image> placeholder
    """

    def __init__(
        self,
        llm_path: str,
        vision_path: str,
        image_token_str: str = "<image>",
    ):
        super().__init__()

        # Load LLM
        self.llm_config = AutoConfig.from_pretrained(llm_path, trust_remote_code=True)
        self.llm = AutoModelForCausalLM.from_pretrained(
            llm_path,
            torch_dtype=torch.bfloat16,
            trust_remote_code=True,
        )
        self.llm_hidden_size = self.llm_config.hidden_size

        # Load vision encoder
        self.vision_config = AutoConfig.from_pretrained(vision_path)
        self.vision_tower = SiglipVisionModel.from_pretrained(
            vision_path,
            torch_dtype=torch.bfloat16,
        )
        self.vision_hidden_size = self.vision_config.hidden_size
        self.vision_tower.requires_grad_(False)

        # Projector
        self.projector = BaizeMLLMProjector(
            vision_hidden_size=self.vision_hidden_size,
            llm_hidden_size=self.llm_hidden_size,
            act="gelu",
        )

        # Tokenizer + image token
        self.tokenizer = AutoTokenizer.from_pretrained(llm_path, trust_remote_code=True)
        self.image_token_str = image_token_str

        if image_token_str not in self.tokenizer.get_vocab():
            self.tokenizer.add_tokens([image_token_str], special_tokens=True)
            self.llm.resize_token_embeddings(len(self.tokenizer))

        self.image_token_id = self.tokenizer.convert_tokens_to_ids(image_token_str)

        # Image processor
        self.image_processor = SiglipImageProcessor.from_pretrained(vision_path)

    @property
    def device(self):
        return next(self.parameters()).device

    def get_input_embeddings(self):
        return self.llm.get_input_embeddings()

    def encode_images(self, pixel_values: torch.Tensor) -> torch.Tensor:
        """Run SigLIP -> projector. Returns (B, num_patches, llm_hidden)."""
        with torch.no_grad():
            image_outputs = self.vision_tower(
                pixel_values, output_hidden_states=True, return_dict=True
            )
            # Use last hidden state, drop CLS token (index 0)
            image_features = image_outputs.last_hidden_state[:, 1:, :]
        # Project to LLM space
        image_features = self.projector(image_features.to(self.projector.linear_1.weight.dtype))
        return image_features

    def merge_input_ids_with_image_features(
        self,
        input_ids: torch.LongTensor,
        inputs_embeds: torch.Tensor,
        image_features: torch.Tensor,
    ) -> torch.Tensor:
        """Replace <image> token positions with image features."""
        special_image_mask = (input_ids == self.image_token_id).unsqueeze(-1)
        n_image_tokens = special_image_mask.sum()
        n_image_features = image_features.shape[0] * image_features.shape[1]

        if n_image_tokens != n_image_features:
            raise ValueError(
                f"Image tokens ({n_image_tokens}) != image features ({n_image_features}). "
                f"Check prompt template / image size."
            )

        inputs_embeds = inputs_embeds.masked_scatter(
            special_image_mask,
            image_features.reshape(-1, image_features.shape[-1]),
        )
        return inputs_embeds

    def forward(
        self,
        input_ids: torch.LongTensor,
        pixel_values: torch.Tensor | None = None,
        attention_mask: torch.Tensor | None = None,
        labels: torch.LongTensor | None = None,
        **kwargs,
    ):
        # Get text embeddings
        inputs_embeds = self.get_input_embeddings()(input_ids)

        # If images provided, encode and merge
        if pixel_values is not None:
            image_features = self.encode_images(pixel_values)
            inputs_embeds = self.merge_input_ids_with_image_features(
                input_ids, inputs_embeds, image_features
            )

        # Forward through LLM with inputs_embeds
        outputs = self.llm(
            inputs_embeds=inputs_embeds,
            attention_mask=attention_mask,
            labels=labels,
            **kwargs,
        )
        return outputs

    @torch.no_grad()
    def generate(
        self,
        input_ids: torch.LongTensor,
        pixel_values: torch.Tensor | None = None,
        attention_mask: torch.Tensor | None = None,
        **generate_kwargs,
    ):
        inputs_embeds = self.get_input_embeddings()(input_ids)

        if pixel_values is not None:
            image_features = self.encode_images(pixel_values)
            inputs_embeds = self.merge_input_ids_with_image_features(
                input_ids, inputs_embeds, image_features
            )

        # For generation, we need to pass inputs_embeds instead of input_ids
        # But NemotronH's generate expects input_ids... use a custom approach
        # We'll call the LLM's generate but with inputs_embeds
        output_ids = self.llm.generate(
            inputs_embeds=inputs_embeds,
            attention_mask=attention_mask,
            **generate_kwargs,
        )
        return output_ids

    def save_pretrained(self, path: str):
        """Save projector + LLM. Vision encoder is frozen, only save path reference."""
        import json
        import os

        os.makedirs(path, exist_ok=True)

        # Save projector
        torch.save(
            {
                "projector": self.projector.state_dict(),
                "vision_hidden_size": self.vision_hidden_size,
                "llm_hidden_size": self.llm_hidden_size,
            },
            os.path.join(path, "projector.pt"),
        )

        # Save LLM
        self.llm.save_pretrained(os.path.join(path, "llm"))

        # Save tokenizer
        self.tokenizer.save_pretrained(path)

        # Save config
        config = {
            "llm_path": self.llm.config._name_or_path,
            "vision_hidden_size": self.vision_hidden_size,
            "llm_hidden_size": self.llm_hidden_size,
            "image_token_str": self.image_token_str,
            "image_token_id": self.image_token_id,
        }
        with open(os.path.join(path, "baize_mllm_config.json"), "w") as f:
            json.dump(config, f, indent=2)

    def load_projector(self, path: str):
        """Load only the projector weights."""
        ckpt = torch.load(path, map_location="cpu")
        self.projector.load_state_dict(ckpt["projector"])
