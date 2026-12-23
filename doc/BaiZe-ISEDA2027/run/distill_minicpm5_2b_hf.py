#!/usr/bin/env python3
"""
HF transformers direct distillation of MiniCPM5-2B.
Replaces vLLM-based distill_minicpm5_2b.py (vLLM venv on NFS hangs).
Generates CoT for GSM8K train (7473) + MATH train, decontaminates, saves SFT jsonl.
"""
import argparse, json, os, re, time, sys
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import pyarrow.ipc as ipc

GSM8K_TRAIN_ARROW = "/nas_data/app.e0031982/.cache/datasets/openai___gsm8k/main/0.0.0/740312add88f781978c0658806c59bc2815b9866/gsm8k-train.arrow"
GSM8K_TEST_ARROW = "/nas_data/app.e0031982/.cache/datasets/openai___gsm8k/main/0.0.0/740312add88f781978c0658806c59bc2815b9866/gsm8k-test.arrow"
MATH_TEST_ARROW = "/nas_data/app.e0031982/.cache/datasets/HuggingFaceH4___math-500/default/0.0.0/6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be/math-500-test.arrow"
MATH_TRAIN_BASE = "/nas_data/app.e0031982/.cache/datasets/EleutherAI___hendrycks_math"

GSM8K_PROMPT = "Solve the following math problem step by step. Be concise. Put your final answer after \\boxed{{}}.\n\nProblem: {question}"
MATH_PROMPT = "Solve the following math problem step by step. Be concise. Put your final answer after \\boxed{{}}.\n\nProblem: {problem}"


def load_arrow(path):
    with open(path, "rb") as f:
        reader = ipc.open_stream(f)
        return reader.read_all()


def load_gsm8k_train():
    table = load_arrow(GSM8K_TRAIN_ARROW)
    return [{"question": r["question"], "answer": r["answer"]} for r in table.to_pylist()]


def load_math_train():
    problems = []
    for subj in sorted(os.listdir(MATH_TRAIN_BASE)):
        d = os.path.join(MATH_TRAIN_BASE, subj, "0.0.0")
        if not os.path.isdir(d):
            continue
        for sub in os.listdir(d):
            train_path = os.path.join(d, sub, "hendrycks_math-train.arrow")
            if os.path.exists(train_path):
                table = load_arrow(train_path)
                for r in table.to_pylist():
                    problems.append({"problem": r["problem"], "solution": r["solution"]})
    return problems


def load_decontam_set():
    seen = set()
    table = load_arrow(GSM8K_TEST_ARROW)
    for r in table.to_pylist():
        q = r["question"].strip().lower()[:200]
        seen.add(q)
    table = load_arrow(MATH_TEST_ARROW)
    for r in table.to_pylist():
        q = r["problem"].strip().lower()[:200]
        seen.add(q)
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="/nas_data/app.e0031982/models/MiniCPM5-2B")
    ap.add_argument("--output", default="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/sft_distill_minicpm5_2b.jsonl")
    ap.add_argument("--limit-gsm8k", type=int, default=None)
    ap.add_argument("--limit-math", type=int, default=None)
    ap.add_argument("--max-tokens", type=int, default=768)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    print(f"[{time.strftime('%H:%M:%S')}] Loading training data...", flush=True)
    gsm8k = load_gsm8k_train()
    math = load_math_train()
    decontam = load_decontam_set()
    print(f"  GSM8K train: {len(gsm8k)}, MATH train: {len(math)}, decontam set: {len(decontam)}", flush=True)

    if args.limit_gsm8k:
        gsm8k = gsm8k[:args.limit_gsm8k]
    if args.limit_math:
        math = math[:args.limit_math]

    existing = 0
    done_keys = set()
    if args.resume and os.path.exists(args.output):
        with open(args.output, "r") as f:
            for line in f:
                obj = json.loads(line)
                done_keys.add(obj["_key"])
                existing += 1
        print(f"  Resuming: {existing} existing samples", flush=True)

    all_problems = []
    for i, item in enumerate(gsm8k):
        key = f"gsm8k_{i}"
        prompt = GSM8K_PROMPT.format(question=item["question"])
        all_problems.append((key, prompt, item["question"]))
    for i, item in enumerate(math):
        key = f"math_{i}"
        prompt = MATH_PROMPT.format(problem=item["problem"])
        all_problems.append((key, prompt, item["problem"]))

    to_run = []
    skipped_decontam = 0
    skipped_done = 0
    for key, prompt, question in all_problems:
        q_check = question.strip().lower()[:200]
        if q_check in decontam:
            skipped_decontam += 1
            continue
        if key in done_keys:
            skipped_done += 1
            continue
        to_run.append((key, prompt, question))

    print(f"  To generate: {len(to_run)} (skipped {skipped_decontam} decontam, {skipped_done} done)", flush=True)

    print(f"[{time.strftime('%H:%M:%S')}] Loading model {args.model}...", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "left"
    model = AutoModelForCausalLM.from_pretrained(
        args.model, torch_dtype=torch.bfloat16, device_map="cuda:0",
        trust_remote_code=True, attn_implementation="sdpa"
    )
    model.eval()
    print(f"  Model loaded on {model.device}", flush=True)

    written = existing
    t0 = time.time()
    fout = open(args.output, "a" if args.resume else "w")

    for batch_start in range(0, len(to_run), args.batch_size):
        batch = to_run[batch_start:batch_start + args.batch_size]
        messages_list = [[{"role": "user", "content": p}] for _, p, _ in batch]
        try:
            texts = [tokenizer.apply_chat_template(m, tokenize=False, add_generation_prompt=True) for m in messages_list]
            inputs = tokenizer(texts, return_tensors="pt", padding=True, truncation=True, max_length=2048).to(model.device)
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=args.max_tokens,
                    temperature=args.temperature,
                    do_sample=args.temperature > 0,
                    top_p=0.95,
                    pad_token_id=tokenizer.pad_token_id,
                )
            for i, (key, prompt, question) in enumerate(batch):
                input_len = inputs["input_ids"][i].shape[0]
                response = tokenizer.decode(outputs[i][input_len:], skip_special_tokens=True).strip()
                if len(response) < 10 or "\\boxed{" not in response:
                    continue
                sample = {
                    "messages": [
                        {"role": "user", "content": question},
                        {"role": "assistant", "content": response},
                    ],
                    "_key": key,
                    "_source": "distill_minicpm5_2b_hf",
                }
                fout.write(json.dumps(sample, ensure_ascii=False) + "\n")
                written += 1
        except Exception as e:
            print(f"  BATCH ERROR at {batch_start}: {e}", flush=True)
            continue

        fout.flush()
        done_now = written - existing
        elapsed = time.time() - t0
        rate = done_now / elapsed if elapsed > 0 else 0
        remaining = len(to_run) - (batch_start + args.batch_size)
        eta = remaining / rate if rate > 0 else 0
        if (batch_start // args.batch_size) % 10 == 0:
            print(f"[{time.strftime('%H:%M:%S')}] {written} total, {done_now}/{len(to_run)} new, rate={rate:.1f}batch/s, ETA={eta/3600:.1f}h", flush=True)

    fout.close()
    print(f"[{time.strftime('%H:%M:%S')}] DONE: {written} total, {skipped_decontam} decontaminated, {skipped_done} already done", flush=True)


if __name__ == "__main__":
    main()
