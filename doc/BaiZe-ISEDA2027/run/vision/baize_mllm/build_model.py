"""Build Llava model from SigLIP + NemotronH (baize2b)."""

import os
import torch
from transformers import (
    AutoConfig,
    AutoModel,
    LlavaConfig,
    LlavaForConditionalGeneration,
    SiglipVisionConfig,
    SiglipVisionModel,
)

BAIZE2B_PATH = "/nas_data/app.e0031982/models/baize2b/hf_iter_480000/"
SIGLIP_PATH = "/nas_data/app.e0031982/models/baize2b_mllm/siglip/models/AI-ModelScope--siglip-so400m-patch14-384/snapshots/master"
IMAGE_TOKEN_ID = 129264  # <｜deepseek_image｜>
IMAGE_SIZE = 384
PATCH_SIZE = 14
NUM_PATCHES = (IMAGE_SIZE // PATCH_SIZE) ** 2  # 729


def build_llava_config(baize2b_path=BAIZE2B_PATH):
    text_config = AutoConfig.from_pretrained(baize2b_path, trust_remote_code=True)

    vision_config = SiglipVisionConfig(
        hidden_size=1152,
        intermediate_size=4304,
        patch_size=PATCH_SIZE,
        image_size=IMAGE_SIZE,
        num_hidden_layers=27,
        num_attention_heads=16,
    )

    config = LlavaConfig(
        vision_config=vision_config,
        text_config=text_config,
        image_token_index=IMAGE_TOKEN_ID,
        image_seq_length=NUM_PATCHES,
        projector_hidden_act="gelu",
        vision_feature_select_strategy="full",
        vision_feature_layer=-2,
        multimodal_projector_bias=True,
        tie_word_embeddings=False,
    )
    return config


def build_model(baize2b_path=BAIZE2B_PATH, siglip_path=SIGLIP_PATH, dtype=torch.bfloat16):
    config = build_llava_config(baize2b_path)

    model = LlavaForConditionalGeneration(config)

    print("Loading pretrained SigLIP vision encoder...")
    siglip_vision = SiglipVisionModel.from_pretrained(
        siglip_path, torch_dtype=dtype, trust_remote_code=True
    )
    model.model.vision_tower = siglip_vision

    print("Loading pretrained baize2b (NemotronH) language model...")
    llm = AutoModel.from_pretrained(baize2b_path, torch_dtype=dtype, trust_remote_code=True)
    model.model.language_model = llm

    # Copy embedding weights to lm_head (NemotronH may not have tied weights)
    embed_weight = None
    for name, param in model.model.language_model.named_parameters():
        if "embed" in name and param.ndim == 2:
            embed_weight = param
            break
    if embed_weight is not None and embed_weight.shape == model.lm_head.weight.shape:
        model.lm_head.weight.data = embed_weight.data.clone()
        print("Copied embedding weights to lm_head")

    print(f"Model built. Vision params: {sum(p.numel() for p in model.model.vision_tower.parameters())/1e9:.3f}B")
    print(f"LLM params: {sum(p.numel() for p in model.model.language_model.parameters())/1e9:.3f}B")
    print(f"Projector params: {sum(p.numel() for p in model.model.multi_modal_projector.parameters())/1e6:.1f}M")
    print(f"Total params: {sum(p.numel() for p in model.parameters())/1e9:.3f}B")

    return model


if __name__ == "__main__":
    model = build_model()
    print("Model built successfully!")
    save_path = "/nas_data/app.e0031982/models/baize2b_mllm/stage1/init"
    os.makedirs(save_path, exist_ok=True)
    model.save_pretrained(save_path, safe_serialization=True)
    print(f"Saved to {save_path}")
