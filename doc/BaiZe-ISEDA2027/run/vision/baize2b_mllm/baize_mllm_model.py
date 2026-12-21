import torch
import torch.nn as nn
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    AutoModel,
    SiglipImageProcessor,
    SiglipVisionModel,
)
from PIL import Image
import io


class LlavaMultiModalProjector(nn.Module):
    def __init__(self, vision_hidden_size, llm_hidden_size, projector_dim=None):
        super().__init__()
        if projector_dim is None:
            projector_dim = llm_hidden_size
        self.linear_1 = nn.Linear(vision_hidden_size, projector_dim, bias=True)
        self.act = nn.GELU()
        self.linear_2 = nn.Linear(projector_dim, llm_hidden_size, bias=True)

    def forward(self, image_features):
        return self.linear_2(self.act(self.linear_1(image_features)))


class BaizeMLLM(nn.Module):
    def __init__(
        self,
        llm_model_path,
        vision_encoder_path,
        projector_dim=None,
        torch_dtype=torch.bfloat16,
    ):
        super().__init__()
        self.torch_dtype = torch_dtype

        self.llm = AutoModelForCausalLM.from_pretrained(
            llm_model_path,
            torch_dtype=torch_dtype,
            trust_remote_code=True,
            attn_implementation="sdpa",
        )
        self.llm_hidden_size = self.llm.config.hidden_size

        self.vision_encoder = SiglipVisionModel.from_pretrained(
            vision_encoder_path,
            torch_dtype=torch_dtype,
        )
        self.vision_hidden_size = self.vision_encoder.config.hidden_size

        self.image_processor = SiglipImageProcessor.from_pretrained(
            vision_encoder_path
        )

        if projector_dim is None:
            projector_dim = self.llm_hidden_size
        self.projector = LlavaMultiModalProjector(
            self.vision_hidden_size,
            self.llm_hidden_size,
            projector_dim,
        ).to(torch_dtype)

        self.vision_encoder.eval()
        for p in self.vision_encoder.parameters():
            p.requires_grad = False

    @property
    def tokenizer(self):
        return self._tokenizer

    @tokenizer.setter
    def tokenizer(self, val):
        self._tokenizer = val

    def encode_images(self, images):
        with torch.no_grad():
            image_features = self.vision_encoder(pixel_values=images).last_hidden_state
        projected = self.projector(image_features)
        return projected

    def forward(
        self,
        input_ids=None,
        attention_mask=None,
        pixel_values=None,
        labels=None,
        image_token_index=None,
    ):
        if pixel_values is not None and image_token_index is not None:
            batch_size = input_ids.shape[0]
            image_features = self.encode_images(pixel_values)

            new_input_embeds = []
            new_labels = [] if labels is not None else None
            new_attention_mask = [] if attention_mask is not None else None

            for b in range(batch_size):
                idx = (input_ids[b] == image_token_index).nonzero(as_tuple=True)[0]
                if len(idx) == 0:
                    new_input_embeds.append(
                        self.llm.get_input_embeddings()(input_ids[b])
                    )
                    if labels is not None:
                        new_labels.append(labels[b])
                    if attention_mask is not None:
                        new_attention_mask.append(attention_mask[b])
                    continue

                image_token_start = idx[0].item()
                image_token_end = image_token_start + 1

                token_embeds = self.llm.get_input_embeddings()(input_ids[b])

                before = token_embeds[:image_token_start]
                after = token_embeds[image_token_end:]
                img_feat = image_features[b]

                merged = torch.cat([before, img_feat, after], dim=0)
                new_input_embeds.append(merged)

                if labels is not None:
                    lab = labels[b]
                    num_img_tokens = img_feat.shape[0]
                    new_lab = torch.cat(
                        [
                            lab[:image_token_start],
                            torch.full(
                                (num_img_tokens,),
                                -100,
                                dtype=lab.dtype,
                                device=lab.device,
                            ),
                            lab[image_token_end:],
                        ]
                    )
                    new_labels.append(new_lab)

                if attention_mask is not None:
                    am = attention_mask[b]
                    new_am = torch.cat(
                        [
                            am[:image_token_start],
                            torch.ones(
                                img_feat.shape[0],
                                dtype=am.dtype,
                                device=am.device,
                            ),
                            am[image_token_end:],
                        ]
                    )
                    new_attention_mask.append(new_am)

            input_embeds = torch.stack(new_input_embeds, dim=0)
            if labels is not None:
                labels = torch.stack(new_labels, dim=0)
            if attention_mask is not None:
                attention_mask = torch.stack(new_attention_mask, dim=0)

            outputs = self.llm(
                inputs_embeds=input_embeds,
                attention_mask=attention_mask,
                labels=labels,
            )
            return outputs
        else:
            return self.llm(
                input_ids=input_ids,
                attention_mask=attention_mask,
                labels=labels,
            )

    @torch.no_grad()
    def generate(
        self,
        input_ids=None,
        attention_mask=None,
        pixel_values=None,
        image_token_index=None,
        max_new_tokens=512,
        **kwargs,
    ):
        if pixel_values is not None and image_token_index is not None:
            batch_size = input_ids.shape[0]
            image_features = self.encode_images(pixel_values)

            new_input_embeds = []
            new_attention_mask = []

            for b in range(batch_size):
                idx = (input_ids[b] == image_token_index).nonzero(as_tuple=True)[0]
                if len(idx) == 0:
                    new_input_embeds.append(
                        self.llm.get_input_embeddings()(input_ids[b])
                    )
                    new_attention_mask.append(attention_mask[b])
                    continue

                image_token_start = idx[0].item()
                token_embeds = self.llm.get_input_embeddings()(input_ids[b])
                before = token_embeds[:image_token_start]
                after = token_embeds[image_token_start + 1:]
                img_feat = image_features[b]
                merged = torch.cat([before, img_feat, after], dim=0)
                new_input_embeds.append(merged)
                new_attention_mask.append(
                    torch.cat(
                        [
                            attention_mask[b][:image_token_start],
                            torch.ones(
                                img_feat.shape[0],
                                dtype=attention_mask[b].dtype,
                                device=attention_mask[b].device,
                            ),
                            attention_mask[b][image_token_start + 1:],
                        ]
                    )
                )

            input_embeds = torch.stack(new_input_embeds, dim=0)
            attention_mask = torch.stack(new_attention_mask, dim=0)

            return self.llm.generate(
                inputs_embeds=input_embeds,
                attention_mask=attention_mask,
                max_new_tokens=max_new_tokens,
                **kwargs,
            )
        else:
            return self.llm.generate(
                input_ids=input_ids,
                attention_mask=attention_mask,
                max_new_tokens=max_new_tokens,
                **kwargs,
            )
