"""Evaluation script for Baize-MLLM on VLM benchmarks.

Supports: MMBench, MMStar, TextVQA, GQA, VQAv2, and WaveView (EDA waveform).
"""

import os
import sys
import json
import argparse
import torch
from PIL import Image
from transformers import AutoTokenizer, SiglipImageProcessorFast

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import BaizeMLLM

LLM_PATH = "/nas_data/app.e0031982/models/baize2b/hf_iter_480000"
VISION_ENCODER_PATH = "/nas_data/app.e0031982/models/baize2b_mllm/siglip_encoder"
OUTPUT_BASE = "/nas_data/app.e0031982/models/baize2b_mllm"
IMAGE_TOKEN = "<image>"
NUM_IMAGE_TOKENS = 729


def load_model(checkpoint_dir, device="cuda"):
    """Load trained Baize-MLLM from checkpoint."""
    tokenizer = AutoTokenizer.from_pretrained(LLM_PATH, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.add_tokens([IMAGE_TOKEN])
    image_token_id = tokenizer.convert_tokens_to_ids(IMAGE_TOKEN)

    image_processor = SiglipImageProcessorFast.from_pretrained(VISION_ENCODER_PATH)

    model = BaizeMLLM(LLM_PATH, VISION_ENCODER_PATH)
    model.image_token = IMAGE_TOKEN
    model.image_token_id = image_token_id
    model.llm.resize_token_embeddings(len(tokenizer))

    # Load projector
    projector_path = os.path.join(checkpoint_dir, "projector.pt")
    if os.path.exists(projector_path):
        model.multi_modal_projector.load_state_dict(
            torch.load(projector_path, map_location="cpu")
        )
        print(f"Loaded projector from {projector_path}")
    else:
        print(f"WARNING: No projector at {projector_path}, using random init")

    # Load LoRA adapter if exists
    llm_dir = os.path.join(checkpoint_dir, "llm")
    if os.path.exists(os.path.join(llm_dir, "adapter_config.json")):
        from peft import PeftModel
        model.llm = PeftModel.from_pretrained(model.llm, llm_dir)
        print(f"Loaded LoRA adapter from {llm_dir}")
    elif os.path.exists(os.path.join(llm_dir, "config.json")):
        # Full LLM checkpoint
        from transformers import AutoModelForCausalLM
        model.llm = AutoModelForCausalLM.from_pretrained(llm_dir, torch_dtype=torch.bfloat16)
        print(f"Loaded full LLM from {llm_dir}")

    model = model.to(device)
    model.eval()
    return model, tokenizer, image_processor, image_token_id


def generate_response(model, tokenizer, image_processor, image_token_id,
                      image, question, device="cuda", max_new_tokens=512):
    """Generate a response for a single image-question pair."""
    pixel_values = image_processor(images=image, return_tensors="pt")['pixel_values'].to(device)

    # Build prompt
    bos_id = tokenizer.bos_token_id if tokenizer.bos_token_id else 1
    input_ids = [bos_id] + [image_token_id] * NUM_IMAGE_TOKENS
    prompt_text = f"USER: {IMAGE_TOKEN}\n{question}\nASSISTANT:"
    prompt_tokens = tokenizer(prompt_text, add_special_tokens=False)['input_ids']
    input_ids.extend(prompt_tokens)

    input_ids = torch.tensor([input_ids], dtype=torch.long).to(device)
    attention_mask = torch.ones_like(input_ids)

    with torch.no_grad():
        output_ids = model.generate(
            input_ids=input_ids,
            pixel_values=pixel_values,
            attention_mask=attention_mask,
            image_token_id=image_token_id,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            temperature=1.0,
            top_p=1.0,
            pad_token_id=tokenizer.pad_token_id,
        )

    # Decode only new tokens
    new_tokens = output_ids[0, input_ids.shape[1]:]
    response = tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
    return response


def eval_waveview(model, tokenizer, image_processor, image_token_id, data_path, device="cuda"):
    """Evaluate on WaveView EDA waveform VQA dataset."""
    with open(data_path) as f:
        samples = [json.loads(line) for line in f]

    results = []
    correct = 0
    total = 0

    for i, sample in enumerate(samples):
        image_path = sample.get('image_path', sample.get('image', ''))
        question = sample.get('question', sample.get('prompt', ''))
        answer = sample.get('answer', sample.get('gt', ''))

        if not image_path or not question:
            continue

        try:
            full_image_path = os.path.join(os.path.dirname(data_path), image_path) if not os.path.isabs(image_path) else image_path
            image = Image.open(full_image_path).convert('RGB')
            response = generate_response(
                model, tokenizer, image_processor, image_token_id,
                image, question, device
            )
        except Exception as e:
            response = f"ERROR: {e}"

        # Simple matching (can be improved with check.py)
        is_correct = answer.lower().strip() in response.lower() if answer else False
        correct += int(is_correct)
        total += 1

        results.append({
            'idx': i,
            'question': question,
            'gt': answer,
            'response': response,
            'correct': is_correct,
        })

        if (i + 1) % 10 == 0:
            print(f"  [{i+1}/{len(samples)}] acc={correct}/{total}={100*correct/max(total,1):.1f}%", flush=True)

    acc = correct / max(total, 1)
    return {'accuracy': acc, 'correct': correct, 'total': total, 'results': results}


def eval_mmbench(model, tokenizer, image_processor, image_token_id, data_path, device="cuda"):
    """Evaluate on MMBench (or similar multiple-choice VQA)."""
    import csv

    results = []
    correct = 0
    total = 0

    with open(data_path) as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            image_path = row.get('image', '')
            question = row.get('question', '')
            options = {k: row[k] for k in ['A', 'B', 'C', 'D'] if k in row}
            answer = row.get('answer', '')

            if not image_path or not question:
                continue

            full_question = question + "\n"
            for opt_key, opt_val in options.items():
                full_question += f"{opt_key}. {opt_val}\n"
            full_question += "Answer with the letter (A, B, C, or D)."

            try:
                base_dir = os.path.dirname(data_path)
                full_image_path = os.path.join(base_dir, image_path) if not os.path.isabs(image_path) else image_path
                image = Image.open(full_image_path).convert('RGB')
                response = generate_response(
                    model, tokenizer, image_processor, image_token_id,
                    image, full_question, device, max_new_tokens=10
                )
            except Exception as e:
                response = f"ERROR: {e}"

            # Extract answer letter
            pred = ""
            for c in response.upper():
                if c in 'ABCD':
                    pred = c
                    break

            is_correct = pred == answer.upper() if answer else False
            correct += int(is_correct)
            total += 1

            results.append({
                'idx': i,
                'question': question[:100],
                'gt': answer,
                'response': response,
                'pred': pred,
                'correct': is_correct,
            })

            if (i + 1) % 50 == 0:
                print(f"  [{i+1}] acc={correct}/{total}={100*correct/max(total,1):.1f}%", flush=True)

    acc = correct / max(total, 1)
    return {'accuracy': acc, 'correct': correct, 'total': total, 'results': results}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=str, required=True, help="Path to checkpoint dir (e.g. stage2/final)")
    parser.add_argument("--benchmark", type=str, required=True, choices=["waveview", "mmbench", "mmstar", "textvqa", "gqa", "vqav2"])
    parser.add_argument("--data-path", type=str, required=True)
    parser.add_argument("--output", type=str, default=None)
    parser.add_argument("--device", type=str, default="cuda")
    args = parser.parse_args()

    print(f"Loading model from {args.checkpoint}...")
    model, tokenizer, image_processor, image_token_id = load_model(args.checkpoint, args.device)

    print(f"\nEvaluating on {args.benchmark}...")
    if args.benchmark == "waveview":
        results = eval_waveview(model, tokenizer, image_processor, image_token_id, args.data_path, args.device)
    elif args.benchmark in ("mmbench", "mmstar"):
        results = eval_mmbench(model, tokenizer, image_processor, image_token_id, args.data_path, args.device)
    else:
        # Generic VQA evaluation
        results = eval_waveview(model, tokenizer, image_processor, image_token_id, args.data_path, args.device)

    print(f"\n{'='*40}")
    print(f"Benchmark: {args.benchmark}")
    print(f"Accuracy: {results['accuracy']:.4f} ({results['correct']}/{results['total']})")
    print(f"{'='*40}")

    if args.output is None:
        args.output = f"/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/reports/baize2b_mllm_{args.benchmark}_results.json"

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"Results saved to {args.output}")


if __name__ == "__main__":
    main()
