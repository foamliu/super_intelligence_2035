#!/usr/bin/env python3
"""
BaiZe 2B L2 MMLU HF Direct Evaluation
5-shot MCQ, CPU only, bfloat16, nice 19. Uses sglang env (transformers 5.18).
Loads MMLU 'all' config test split from HF cache arrow file.
Uses logit-lens approach: read logits for A/B/C/D tokens directly (avoids
Mamba2 degenerate generation on CPU where model emits special tokens).
"""
import argparse, json, os, re, time
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import sys; sys.modules["mamba_ssm"] = None; sys.modules["causal_conv1d"] = None; sys.modules["causal_conv1d_cuda"] = None
import pyarrow.ipc as ipc
import torch
torch.set_num_threads(8)
from transformers import AutoModelForCausalLM, AutoTokenizer

MMLU_ARROW = (
    "/home/app.e0031982/.cache/huggingface/datasets/cais___mmlu/all/0.0.0/"
    "c30699e8356da336a370243923dbaf21066bb9fe/mmlu-test.arrow"
)

LETTERS = ["A", "B", "C", "D"]

FEW_SHOT = [
    {"q": "What is the capital of France?", "choices": ["London", "Paris", "Berlin", "Madrid"], "ans": "B"},
    {"q": "Which planet is closest to the Sun?", "choices": ["Venus", "Mercury", "Earth", "Mars"], "ans": "B"},
    {"q": "What is 2 + 2?", "choices": ["3", "4", "5", "6"], "ans": "B"},
    {"q": "Water is composed of hydrogen and which other element?", "choices": ["Carbon", "Oxygen", "Nitrogen", "Helium"], "ans": "B"},
    {"q": "Which language is primarily used for statistical computing?", "choices": ["Java", "Python", "R", "C++"], "ans": "C"},
]


def load_mmlu(limit=None):
    with open(MMLU_ARROW, "rb") as f:
        reader = ipc.open_stream(f)
        table = reader.read_all()
    rows = table.to_pylist()
    return rows[:limit] if limit else rows


def build_prompt(question, choices):
    prompt = "The following are multiple choice questions (with answers).\n\n"
    for ex in FEW_SHOT:
        prompt += f"Question: {ex['q']}\n"
        for i, c in enumerate(ex["choices"]):
            prompt += f"{LETTERS[i]}. {c}\n"
        prompt += f"Answer: {ex['ans']}\n\n"
    prompt += f"Question: {question}\n"
    for i, c in enumerate(choices):
        prompt += f"{LETTERS[i]}. {c}\n"
    prompt += "Answer:"
    return prompt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model_path", default="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/hf_iter_410000")
    ap.add_argument("--limit", type=int, default=100)
    ap.add_argument("--max_new_tokens", type=int, default=32)
    ap.add_argument("--outdir", default="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/lm_eval_results/hf_iter_410000_l2_hf_mmlu_direct")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)

    print(f"[{time.strftime('%H:%M:%S')}] MMLU HF Direct Eval limit={args.limit} (logit-lens)")
    print(f"[{time.strftime('%H:%M:%S')}] Loading model from {args.model_path}...")
    tok = AutoTokenizer.from_pretrained(args.model_path, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(args.model_path, trust_remote_code=True, torch_dtype=torch.bfloat16)
    model.eval()
    print(f"  Model loaded (CPU, bfloat16, threads={torch.get_num_threads()})")

    letter_token_ids = {}
    for letter in LETTERS:
        ids_space = tok.encode(" " + letter, add_special_tokens=False)
        ids_nospace = tok.encode(letter, add_special_tokens=False)
        tid = ids_space[-1] if ids_space else ids_nospace[-1]
        letter_token_ids[letter] = tid
    print(f"  Letter token IDs: {letter_token_ids}")

    rows = load_mmlu(args.limit)
    print(f"  Loaded {len(rows)} MMLU problems")
    results, correct = [], 0
    total = len(rows)
    for i, row in enumerate(rows):
        q = row["question"]
        choices = row["choices"]
        gt_letter = LETTERS[row["answer"]]
        prompt = build_prompt(q, choices)
        inp = tok(prompt, return_tensors="pt", truncation=True, max_length=2048)
        t0 = time.time()
        with torch.no_grad():
            out = model(**inp)
        logits = out.logits[0, -1, :]
        scores = {letter: logits[letter_token_ids[letter]].item() for letter in LETTERS}
        pred = max(scores, key=scores.get)
        dt = time.time() - t0
        ok = (pred == gt_letter)
        if ok:
            correct += 1
        results.append({"idx": i, "subject": row.get("subject", ""), "gt": gt_letter, "pred": pred, "ok": ok, "dt": round(dt, 2), "scores": {k: round(v, 3) for k, v in scores.items()}})
        st = "OK" if ok else "FAIL"
        print(f"  [{i+1}/{total}] {st} gt={gt_letter} pred={pred} scores={ {k: round(v,2) for k,v in scores.items()} } ({dt:.1f}s) | acc={correct}/{i+1}={correct/(i+1)*100:.1f}%")

    acc = correct / total if total else 0
    print(f"\n{'='*60}")
    print(f"[{time.strftime('%H:%M:%S')}] MMLU acc={correct}/{total}={acc*100:.1f}% (logit-lens)")
    print(f"{'='*60}")
    summary = {"model": args.model_path, "task": "mmlu", "limit": args.limit, "accuracy": acc,
               "correct": correct, "total": total, "method": "logit_lens_5shot",
               "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "details": results}
    with open(os.path.join(args.outdir, "results.json"), "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"Saved to {args.outdir}/results.json")


if __name__ == "__main__":
    main()
