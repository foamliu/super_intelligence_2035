import types
import inspect
import torch
import torch.nn as nn
from transformers import AutoModelForCausalLM, AutoTokenizer, AutoModel


def _patch_prepare_inputs_for_generation(llm):
    from transformers.generation.utils import GenerationMixin
    cls = type(llm)
    if not hasattr(cls, 'prepare_inputs_for_generation'):
        return
    sig = inspect.signature(cls.prepare_inputs_for_generation)
    if 'inputs_embeds' in sig.parameters:
        return

    def patched_prepare_inputs_for_generation(self, input_ids=None, inputs_embeds=None, **kwargs):
        if hasattr(self.config, 'num_logits_to_keep'):
            kwargs["logits_to_keep"] = self.config.num_logits_to_keep
        if inputs_embeds is not None:
            kwargs["inputs_embeds"] = inputs_embeds
        return GenerationMixin.prepare_inputs_for_generation(self, input_ids, **kwargs)

    cls.prepare_inputs_for_generation = patched_prepare_inputs_for_generation


class LlavaProjector(nn.Module):
    def __init__(self, vision_hidden_size, llm_hidden_size):
        super().__init__()
        self.linear_1 = nn.Linear(vision_hidden_size, llm_hidden_size, bias=True)
        self.act = nn.GELU()
        self.linear_2 = nn.Linear(llm_hidden_size, llm_hidden_size, bias=True)

    def forward(self, x):
        return self.linear_2(self.act(self.linear_1(x)))


def _load_vision_encoder(vision_encoder_path, vision_encoder_type, torch_dtype):
    if vision_encoder_type == 'siglip':
        from transformers import SiglipVisionModel
        encoder = SiglipVisionModel.from_pretrained(vision_encoder_path, torch_dtype=torch_dtype)
    elif vision_encoder_type in ('rice', 'ricevit', 'mlcd'):
        encoder = AutoModel.from_pretrained(
            vision_encoder_path, torch_dtype=torch_dtype, trust_remote_code=True
        )
    else:
        raise ValueError(f"Unknown vision_encoder_type: {vision_encoder_type}")
    return encoder


class LlavaBaiZe(nn.Module):
    def __init__(self, llm_path, vision_encoder_path, torch_dtype=torch.bfloat16,
                 vision_encoder_type='siglip'):
        super().__init__()
        self.torch_dtype = torch_dtype
        self.vision_encoder_type = vision_encoder_type

        self.vision_encoder = _load_vision_encoder(
            vision_encoder_path, vision_encoder_type, torch_dtype
        )
        self.vision_encoder.eval()
        for p in self.vision_encoder.parameters():
            p.requires_grad = False

        vision_hidden_size = self.vision_encoder.config.hidden_size

        self.llm = AutoModelForCausalLM.from_pretrained(
            llm_path, torch_dtype=torch_dtype, trust_remote_code=True
        )
        _patch_prepare_inputs_for_generation(self.llm)
        llm_hidden_size = self.llm.config.hidden_size

        if hasattr(self.llm.config, 'use_mamba_kernels'):
            self.llm.config.use_mamba_kernels = False

        self.projector = LlavaProjector(vision_hidden_size, llm_hidden_size)
        self.projector.to(torch_dtype)

        self.llm_hidden_size = llm_hidden_size
        self.vision_hidden_size = vision_hidden_size

        self.image_token_id = None

    def encode_images(self, images):
        with torch.no_grad():
            vision_feats = self.vision_encoder(pixel_values=images).last_hidden_state
        projected = self.projector(vision_feats)
        return projected

    def merge_input_embeddings_with_image_features(self, input_embeddings, image_features, image_token_mask):
        B, num_patches, hidden = image_features.shape
        for b in range(B):
            num_image_tokens = image_token_mask[b].sum().item()
            if num_image_tokens == 0:
                continue
            if num_image_tokens == num_patches:
                input_embeddings[b][image_token_mask[b]] = image_features[b]
            elif num_image_tokens == 1:
                pos = image_token_mask[b].nonzero(as_tuple=True)[0].item()
                before = input_embeddings[b][:pos]
                after = input_embeddings[b][pos+1:]
                input_embeddings[b] = torch.cat([before, image_features[b], after], dim=0)
            else:
                raise ValueError(f"Expected 1 or {num_patches} image tokens, got {num_image_tokens}")
        return input_embeddings

    def forward(self, images, input_ids, attention_mask, labels=None, image_token_mask=None):
        B = input_ids.shape[0]

        embed_tokens = self.llm.get_input_embeddings()
        text_embeds = embed_tokens(input_ids)

        if images is not None and image_token_mask is not None:
            image_features = self.encode_images(images)
            num_patches = image_features.shape[1]
            H = text_embeds.shape[-1]
            S = text_embeds.shape[1]

            new_embeds = []
            for b in range(B):
                mask_b = image_token_mask[b]
                num_img = mask_b.sum().item()
                if num_img == 0:
                    new_embeds.append(text_embeds[b])
                    continue

                pos = mask_b.nonzero(as_tuple=True)[0]
                n = min(len(pos), num_patches)

                if len(pos) == num_patches and pos[-1].item() - pos[0].item() + 1 == num_patches:
                    first = pos[0].item()
                    last = pos[-1].item()
                    before = text_embeds[b][:first]
                    after = text_embeds[b][last + 1:]
                    new_emb = torch.cat([before, image_features[b], after], dim=0)
                else:
                    img_full = torch.zeros(S, H, device=text_embeds.device, dtype=text_embeds.dtype)
                    idx = pos[:n].unsqueeze(-1).expand(-1, H)
                    img_full = img_full.scatter_(0, idx, image_features[b, :n])
                    new_emb = torch.where(mask_b.unsqueeze(-1), img_full, text_embeds[b])
                new_embeds.append(new_emb)

            input_embeddings = torch.nn.utils.rnn.pad_sequence(new_embeds, batch_first=True)
            if input_embeddings.shape[1] != S:
                new_attn = torch.ones(input_embeddings.shape[:2], device=attention_mask.device, dtype=attention_mask.dtype)
                if labels is not None:
                    new_labels = []
                    for b in range(B):
                        mask_b = image_token_mask[b]
                        num_img = mask_b.sum().item()
                        if num_img == 0:
                            new_labels.append(labels[b])
                            continue
                        pos = mask_b.nonzero(as_tuple=True)[0]
                        if len(pos) == num_patches and pos[-1].item() - pos[0].item() + 1 == num_patches:
                            first = pos[0].item()
                            last = pos[-1].item()
                            img_lb = torch.full((num_patches,), -100, device=labels.device, dtype=labels.dtype)
                            new_lb = torch.cat([labels[b][:first], img_lb, labels[b][last + 1:]], dim=0)
                            new_labels.append(new_lb)
                        else:
                            new_labels.append(labels[b])
                    labels = torch.nn.utils.rnn.pad_sequence(new_labels, batch_first=True, padding_value=-100)
                attention_mask = new_attn
        else:
            input_embeddings = text_embeds

        outputs = self.llm(
            inputs_embeds=input_embeddings,
            attention_mask=attention_mask,
            labels=labels,
            use_cache=False,
        )
        return outputs

    @torch.no_grad()
    def generate(self, tokenizer, images, prompt_text, max_new_tokens=512, device="cuda"):
        self.eval()
        if images is not None:
            prompt = f"<｜User｜><image>\n{prompt_text}<｜Assistant｜>"
        else:
            prompt = f"<｜User｜>{prompt_text}<｜Assistant｜>"

        inputs = tokenizer(prompt, return_tensors="pt", padding=True).to(device)
        input_ids = inputs.input_ids

        embed_tokens = self.llm.get_input_embeddings()
        text_embeds = embed_tokens(input_ids)

        if images is not None:
            image_features = self.encode_images(images)
            num_patches = image_features.shape[1]
            B, S = input_ids.shape
            H = text_embeds.shape[-1]

            new_embeds = []
            new_attn = []
            for b in range(B):
                image_mask = (input_ids[b] == self.image_token_id)
                pos = image_mask.nonzero(as_tuple=True)[0]
                if len(pos) > 0:
                    if len(pos) == 1:
                        p = pos[0].item()
                        before = text_embeds[b][:p]
                        after = text_embeds[b][p+1:]
                        new_emb = torch.cat([before, image_features[b], after], dim=0)
                    elif len(pos) == num_patches and pos[-1].item() - pos[0].item() + 1 == num_patches:
                        first = pos[0].item()
                        last = pos[-1].item()
                        before = text_embeds[b][:first]
                        after = text_embeds[b][last + 1:]
                        new_emb = torch.cat([before, image_features[b], after], dim=0)
                    else:
                        n = min(len(pos), num_patches)
                        img_full = torch.zeros(S, H, device=text_embeds.device, dtype=text_embeds.dtype)
                        idx = pos[:n].unsqueeze(-1).expand(-1, H)
                        img_full = img_full.scatter_(0, idx, image_features[b, :n])
                        new_emb = torch.where(image_mask.unsqueeze(-1), img_full, text_embeds[b])
                    new_embeds.append(new_emb)
                    new_attn.append(torch.ones(new_emb.shape[0], device=device))
                else:
                    new_embeds.append(text_embeds[b])
                    new_attn.append(torch.ones(text_embeds[b].shape[0], device=device))

            input_embeddings = torch.nn.utils.rnn.pad_sequence(new_embeds, batch_first=True)
            attention_mask = torch.nn.utils.rnn.pad_sequence(new_attn, batch_first=True, padding_value=0)
        else:
            input_embeddings = text_embeds
            attention_mask = inputs.attention_mask

        return self._manual_generate(
            input_embeddings, attention_mask, tokenizer, max_new_tokens, device
        )

    def _manual_generate(self, input_embeddings, attention_mask, tokenizer, max_new_tokens, device,
                         repetition_penalty=1.2):
        B = input_embeddings.shape[0]
        eos_token_id = getattr(self.llm.config, 'eos_token_id', 2)
        assistant_token_id = 128804
        stop_token_ids = [eos_token_id, assistant_token_id]

        outputs = self.llm(
            inputs_embeds=input_embeddings,
            attention_mask=attention_mask,
            use_cache=True,
        )
        logits = outputs.logits[:, -1, :].float()
        generated_ids = []
        next_token = logits.argmax(dim=-1, keepdim=True)
        generated_ids.append(next_token)
        past_kv = outputs.past_key_values

        cur_attn = torch.cat([attention_mask, torch.ones(B, 1, device=device, dtype=attention_mask.dtype)], dim=1)

        for step in range(max_new_tokens - 1):
            if (next_token == eos_token_id).all() or (next_token == assistant_token_id).all():
                break
            outputs = self.llm(
                input_ids=next_token,
                attention_mask=cur_attn,
                past_key_values=past_kv,
                use_cache=True,
            )
            logits = outputs.logits[:, -1, :].float()
            if repetition_penalty != 1.0:
                for b in range(B):
                    for tid in generated_ids[-32:]:
                        logits[b, tid.item()] /= repetition_penalty
            next_token = logits.argmax(dim=-1, keepdim=True)
            generated_ids.append(next_token)
            past_kv = outputs.past_key_values
            cur_attn = torch.cat([cur_attn, torch.ones(B, 1, device=device, dtype=cur_attn.dtype)], dim=1)

        output_ids = torch.cat(generated_ids, dim=1)
        return tokenizer.batch_decode(output_ids, skip_special_tokens=True)


def build_tokenizer(llm_path, image_token="<image>"):
    tokenizer = AutoTokenizer.from_pretrained(llm_path, trust_remote_code=True)
    num_added = tokenizer.add_special_tokens({"additional_special_tokens": [image_token]})
    image_token_id = tokenizer.convert_tokens_to_ids(image_token)
    return tokenizer, image_token_id
