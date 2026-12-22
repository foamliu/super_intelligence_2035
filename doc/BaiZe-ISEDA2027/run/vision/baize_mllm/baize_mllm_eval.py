"""Evaluation script for Baize-MLLM on VLM benchmarks.

Supports: MMBench, MMStar, TextVQA, GQA (via local JSON datasets or download).
Uses simple generate-and-score protocol.

Usage:
  python baize_mllm_eval.py --model_path /path/to/checkpoint --benchmark mmstar
"""

import argparse
import json
import os
import sys
from pathlib import Path

import torch
from PIL import Image
import io

sys.path.insert(0, str(Path(__file__).parent))
from baize_mllm_model import BaizeMLLM


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--model_path", type=str, required=True,
                    help="Path to saved checkpoint (with projector.pt + llm/)")
    p.add_argument("--llm_path", type=str,
                    default="/nas_data/app.e0031982/models/baize2b/hf_iter_480000")
    p.add_argument("--vision_path", type=str,
                    default="/nas_data/app.e0031982/models/siglip-so400m-patch14-384")
    p.add_argument("--benchmark", type=str, required=True,
                    choices=["mmstar", "mmbench", "textvqa", "gqa", "waveview"])
    p.add_argument("--data_path", type=str, default=None,
                    help="Path to benchmark data (JSON/JSONL)")
    p.add_argument("--output_dir", type=str, default="./eval_results")
    p.add_argument("--max_new_tokens", type=int, default=256)
    p.add_argument("--max_samples", type=int, default=0,
                    help="Limit samples (0 = all)")
    return p.parse_args()


def load_model(model_path, llm_path, vision_path):
    """Load Baize-MLLM from checkpoint."""
    model = BaizeMLLM(llm_path=llm_path, vision_path=vision_path)

    # Load projector
    projector_path = os.path.join(model_path, "projector.pt")
    if os.path.exists(projector_path):
        print(f"Loading projector from {projector_path}")
        model.load_projector(projector_path)

    # Load LLM
    llm_path_saved = os.path.join(model_path, "llm")
    if os.path.exists(llm_path_saved):
        print(f"Loading LLM from {llm_path_saved}")
        from transformers import AutoModelForCausalLM
        model.llm = AutoModelForCausalLM.from_pretrained(
            llm_path_saved, torch_dtype=torch.bfloat16, trust_remote_code=True
        )

    model = model.to("cuda")
    model.eval()
    return model


def build_prompt(question, choices=None):
    """Build a prompt for the model."""
    if choices:
        choice_text = "\n".join([f"{chr(65+i)}. {c}" for i, c in enumerate(choices)])
        prompt = f"USER: <image>\n{question}\n{choice_text}\nAnswer with the letter of the correct choice.\nASSISTANT:"
    else:
        prompt = f"USER: <image>\n{question}\nASSISTANT:"
    return prompt


def evaluate_single(model, image, question, choices=None, max_new_tokens=256):
    """Evaluate a single sample."""
    prompt = build_prompt(question, choices)

    # Process image
    proc = model.image_processor(images=image, return_tensors="pt")
    pixel_values = proc["pixel_values"].to("cuda")

    # Tokenize
    num_patches = (384 // 14) ** 2
    image_token_text = model.image_token_str * num_patches
    prompt_with_tokens = prompt.replace(model.image_token_str, image_token_text)

    inputs = model.tokenizer(prompt_with_tokens, return_tensors="pt")
    input_ids = inputs["input_ids"].to("cuda")
    attention_mask = inputs["attention_mask"].to("cuda")

    with torch.no_grad():
        output_ids = model.generate(
            input_ids=input_ids,
            pixel_values=pixel_values,
            attention_mask=attention_mask,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            temperature=1.0,
            top_p=1.0,
        )

    # Decode only new tokens
    new_tokens = output_ids[0, input_ids.shape[1]:]
    response = model.tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
    return response


def parse_answer(response, choices=None):
    """Parse model response to extract answer."""
    response = response.strip()

    if choices:
        # Multiple choice: extract letter
        for letter in "ABCDEFG":
            if response.startswith(letter) or f"Answer: {letter}" in response or f"answer is {letter}" in response:
                return letter
        # Try first character
        if response and response[0] in "ABCDEFG":
            return response[0]
        return response[:50]
    else:
        return response


def load_benchmark(benchmark, data_path):
    """Load benchmark dataset."""
    if data_path and os.path.exists(data_path):
        with open(data_path) as f:
            if data_path.endswith(".jsonl"):
                return [json.loads(line) for line in f]
            else:
                return json.load(f)

    # Try default paths
    default_paths = {
        "mmstar": ["./eval_data/mmstar.jsonl", "./eval_data/MMStar.jsonl"],
        "mmbench": ["./eval_data/mmbench.jsonl", "./eval_data/mmbench_dev.jsonl"],
        "textvqa": ["./eval_data/textvqa.jsonl"],
        "gqa": ["./eval_data/gqa.jsonl"],
        "waveview": ["./vision/waveform_vqa_bench/bench.jsonl"],
    }

    for p in default_paths.get(benchmark, []):
        if os.path.exists(p):
            with open(p) as f:
                if p.endswith(".jsonl"):
                    return [json.loads(line) for line in f]
                else:
                    return json.load(f)

    print(f"Warning: No data found for {benchmark}. Please provide --data_path")
    return []


def run_eval(args):
    os.makedirs(args.output_dir, exist_ok=True)

    print("Loading model...")
    model = load_model(args.model_path, args.llm_path, args.vision_path)

    print(f"Loading benchmark: {args.benchmark}")
    samples = load_benchmark(args.benchmark, args.data_path)

    if args.max_samples > 0:
        samples = samples[:args.max_samples]

    print(f"Evaluating {len(samples)} samples...")

    results = []
    correct = 0
    total = 0

    for i, sample in enumerate(samples):
        try:
            # Extract fields (handle different formats)
            question = sample.get("question", sample.get("text", ""))
            choices = sample.get("choices", None)
            answer = sample.get("answer", sample.get("label", ""))

            # Get image
            image = None
            if "image" in sample:
                img_data = sample["image"]
                if isinstance(img_data, str):
                    if os.path.exists(img_data):
                        image = Image.open(img_data).convert("RGB")
                    else:
                        continue
                elif isinstance(img_data, bytes):
                    image = Image.open(io.BytesIO(img_data)).convert("RGB")
                elif isinstance(img_data, dict) and "bytes" in img_data:
                    image = Image.open(io.BytesIO(img_data["bytes"])).convert("RGB")
            elif "image_path" in sample:
                if os.path.exists(sample["image_path"]):
                    image = Image.open(sample["image_path"]).convert("RGB")
                else:
                    continue

            if image is None:
                continue

            response = evaluate_single(
                model, image, question, choices, args.max_new_tokens
            )
            predicted = parse_answer(response, choices)

            is_correct = (str(predicted).strip().upper() == str(answer).strip().upper())

            results.append({
                "idx": i,
                "question": question[:200],
                "answer": str(answer),
                "predicted": str(predicted),
                "response": response[:500],
                "correct": is_correct,
            })

            if is_correct:
                correct += 1
            total += 1

            if (i + 1) % 10 == 0:
                acc = correct / total * 100
                print(f"  [{i+1}/{len(samples)}] Accuracy: {acc:.2f}% ({correct}/{total})")

        except Exception as e:
            print(f"  Error on sample {i}: {e}")
            continue

    accuracy = correct / max(1, total) * 100

    # Save results
    output_path = os.path.join(args.output_dir, f"{args.benchmark}_results.json")
    with open(output_path, "w") as f:
        json.dump({
            "benchmark": args.benchmark,
            "model_path": args.model_path,
            "total": total,
            "correct": correct,
            "accuracy": accuracy,
            "results": results,
        }, f, indent=2, ensure_ascii=False)

    print(f"\n{'='*40}")
    print(f"Benchmark: {args.benchmark}")
    print(f"Total: {total}")
    print(f"Correct: {correct}")
    print(f"Accuracy: {accuracy:.2f}%")
    print(f"Results saved to: {output_path}")
    print(f"{'='*40}")

    return accuracy


if __name__ == "__main__":
    args = parse_args()
    run_eval(args)
