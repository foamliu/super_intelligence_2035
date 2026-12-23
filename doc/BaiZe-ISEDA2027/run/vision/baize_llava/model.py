import torch
import torch.nn as nn
from transformers import AutoModelForCausalLM, AutoTokenizer, SiglipVisionModel, SiglipImageProcessor
from PIL import Image


class LlavaMultiModalProjector(nn.Module):
    def __init__(self, vision_hidden_size, llm_hidden_size):
        super().__init__()
        self.linear_1 = nn.Linear(vision_hidden_size, llm_hidden_size, bias=True)
        self.act = nn.GELU()
        self.linear_2 = nn.Linear(llm_hidden_size, llm_hidden_size, bias=True)

    def forward(self, image_features):
        return self.linear_2(self.act(self.linear_1(image_features)))


class BaizeLLaVA(nn.Module):
    def __init__(
        self,
        llm_path,
        vision_encoder_path,
        projector_init_path=None,
        torch_dtype=torch.bfloat16,
    ):
        super().__init__()
        self.torch_dtype = torch_dtype

        self.llm = AutoModelForCausalLM.from_pretrained(
            llm_path, torch_dtype=torch_dtype, trust_remote_code=True
        )
        self.tokenizer = AutoTokenizer.from_pretrained(
            llm_path, trust_remote_code=True
        )
        if self.tokenizer.pad_token_id is None:
            self.tokenizer.pad_token_id = self.tokenizer.eos_token_id

        self.vision_encoder = SiglipVisionModel.from_pretrained(
            vision_encoder_path, torch_dtype=torch_dtype
        )
        self.image_processor = SiglipImageProcessor.from_pretrained(
            vision_encoder_path
        )

        vision_hidden_size = self.vision_encoder.config.hidden_size
        llm_hidden_size = self.llm.config.hidden_size

        self.projector = LlavaMultiModalProjector(
            vision_hidden_size, llm_hidden_size
        ).to(torch_dtype)

        if projector_init_path:
            state = torch.load(projector_init_path, map_location="cpu")
            self.projector.load_state_dict(state)

        self.image_token_id = self._get_or_add_image_token()

    def _get_or_add_image_token(self):
        image_token = "<image>"
        if image_token not in self.tokenizer.get_vocab():
            self.tokenizer.add_tokens([image_token])
            self.llm.resize_token_embeddings(len(self.tokenizer))
        return self.tokenizer.convert_tokens_to_ids(image_token)

    def encode_images(self, images):
        with torch.no_grad():
            image_outputs = self.vision_encoder(pixel_values=images)
            image_features = image_outputs.last_hidden_state
        projected = self.projector(image_features)
        return projected

    def prepare_inputs_embeds_and_labels(
        self, input_ids, attention_mask, labels, images
    ):
        batch_size = input_ids.shape[0]
        inputs_embeds_list = []
        all_attention_mask = []
        all_labels = []

        for i in range(batch_size):
            ids = input_ids[i]
            mask = attention_mask[i]
            lbls = labels[i]

            embeds = self.llm.get_input_embeddings()(ids.unsqueeze(0))

            image_positions = (ids == self.image_token_id).nonzero(as_tuple=True)[0]

            if len(image_positions) > 0 and images is not None:
                if images.dim() == 4:
                    img = images[i:i+1]
                else:
                    img = images
                with torch.no_grad():
                    vis_out = self.vision_encoder(pixel_values=img)
                    vis_feat = vis_out.last_hidden_state
                projected = self.projector(vis_feat).squeeze(0)

                num_image_tokens = projected.shape[0]
                num_placeholders = len(image_positions)

                if num_image_tokens != num_placeholders:
                    projected = projected[:num_placeholders] if num_image_tokens > num_placeholders else \
                        torch.cat([projected, torch.zeros(num_placeholders - num_image_tokens, projected.shape[1],
                                                          device=projected.device, dtype=projected.dtype)], dim=0)

                first_pos = image_positions[0].item()
                last_pos = image_positions[-1].item()

                before_embeds = embeds[0, :first_pos]
                after_embeds = embeds[0, last_pos + 1:]

                combined = torch.cat([before_embeds, projected, after_embeds], dim=0)
                new_embeds = combined.unsqueeze(0)

                before_mask = mask[:first_pos]
                after_mask = mask[last_pos + 1:]
                img_mask = torch.ones(num_placeholders, device=mask.device, dtype=mask.dtype)
                new_mask = torch.cat([before_mask, img_mask, after_mask])

                before_labels = lbls[:first_pos]
                after_labels = lbls[last_pos + 1:]
                img_labels = torch.full((num_placeholders,), -100, device=lbls.device, dtype=lbls.dtype)
                new_labels = torch.cat([before_labels, img_labels, after_labels])
            else:
                new_embeds = embeds
                new_mask = mask
                new_labels = lbls

            inputs_embeds_list.append(new_embeds)
            all_attention_mask.append(new_mask)
            all_labels.append(new_labels)

        max_len = max(e.shape[1] for e in inputs_embeds_list)
        padded_embeds = []
        padded_masks = []
        padded_labels = []
        for e, m, l in zip(inputs_embeds_list, all_attention_mask, all_labels):
            pad_len = max_len - e.shape[1]
            if pad_len > 0:
                e = torch.cat([e, torch.zeros(1, pad_len, e.shape[2], device=e.device, dtype=e.dtype)], dim=1)
                m = torch.cat([m, torch.zeros(pad_len, device=m.device, dtype=m.dtype)])
                l = torch.cat([l, torch.full((pad_len,), -100, device=l.device, dtype=l.dtype)])
            padded_embeds.append(e)
            padded_masks.append(m)
            padded_labels.append(l)

        inputs_embeds = torch.cat(padded_embeds, dim=0)
        attention_mask = torch.stack(padded_masks)
        labels = torch.stack(padded_labels)

        return inputs_embeds, attention_mask, labels

    def forward(self, input_ids=None, attention_mask=None, labels=None, images=None, **kwargs):
        inputs_embeds, attention_mask, labels = self.prepare_inputs_embeds_and_labels(
            input_ids, attention_mask, labels, images
        )

        outputs = self.llm(
            inputs_embeds=inputs_embeds,
            attention_mask=attention_mask,
            labels=labels,
            return_dict=True,
        )
        return outputs

    @torch.no_grad()
    def generate(
        self,
        input_ids=None,
        attention_mask=None,
        images=None,
        max_new_tokens=512,
        temperature=0.0,
        do_sample=False,
        **kwargs,
    ):
        if images is not None:
            inputs_embeds, attention_mask, _ = self.prepare_inputs_embeds_and_labels(
                input_ids, attention_mask, torch.full_like(input_ids, -100), images
            )
            output_ids = self.llm.generate(
                inputs_embeds=inputs_embeds,
                attention_mask=attention_mask,
                max_new_tokens=max_new_tokens,
                do_sample=do_sample,
                temperature=temperature if do_sample else 1.0,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
                **kwargs,
            )
        else:
            output_ids = self.llm.generate(
                input_ids=input_ids,
                attention_mask=attention_mask,
                max_new_tokens=max_new_tokens,
                do_sample=do_sample,
                temperature=temperature if do_sample else 1.0,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
                **kwargs,
            )
        return output_ids

    def save(self, path):
        import os
        os.makedirs(path, exist_ok=True)
        self.llm.save_pretrained(os.path.join(path, "llm"))
        self.tokenizer.save_pretrained(os.path.join(path, "llm"))
        self.vision_encoder.save_pretrained(os.path.join(path, "vision_encoder"))
        self.image_processor.save_pretrained(os.path.join(path, "vision_encoder"))
        torch.save(self.projector.state_dict(), os.path.join(path, "projector.pt"))
        config = {
            "llm_path": os.path.join(path, "llm"),
            "vision_encoder_path": os.path.join(path, "vision_encoder"),
            "projector_init_path": os.path.join(path, "projector.pt"),
        }
        import json
        with open(os.path.join(path, "baize_llava_config.json"), "w") as f:
            json.dump(config, f, indent=2)
