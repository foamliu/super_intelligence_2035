#!/usr/bin/env python3
"""
Distill MiniCPM5-2B reasoning into SFT data for BaiZe-2B.
Generates CoT solutions for GSM8K train (7473) + MATH train (7500) = 14973 problems.
Decontaminates against GSM8K test (1319) + MATH-500 test (500).
Output: sft_distill_minicpm5_2b.jsonl (messages format, compatible with baize_posttrain_sft_coldstart.py)
"""
import argparse, json, os, re, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import pyarrow.ipc as ipc
from openai import OpenAI

GSM8K_TRAIN_ARROW = "/nas_data/app.e0031982/.cache/datasets/openai___gsm8k/main/0.0.0/740312add88f781978c0658806c59bc2815b9866/gsm8k-train.arrow"
GSM8K_TEST_ARROW = "/nas_data/app.e0031982/.cache/datasets/openai___gsm8k/main/0.0.0/740312add88f781978c0658806c59bc2815b9866/gsm8k-test.arrow"
MATH_TEST_ARROW = "/nas_data/app.e0031982/.cache/datasets/HuggingFaceH4___math-500/default/0.0.0/6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be/math-500-test.arrow"
MATH_TRAIN_BASE = "/nas_data/app.e0031982/.cache/datasets/EleutherAI___hendrycks_math"

GSM8K_PROMPT = "Solve the following math problem step by step. Put your final answer after \\boxed{}.\n\nProblem: {question}"
MATH_PROMPT = "Solve the following math problem step by step. Put your final answer after \\boxed{}.\n\nProblem: {problem}"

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

def generate(client, model, prompt, max_tokens=2048, temperature=0.7):
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=temperature,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        print(f"  ERROR: {e}")
        return None

def generate_one(args_tuple):
    key, prompt, question, api_base, model, max_tokens, temperature = args_tuple
    client = OpenAI(base_url=api_base, api_key="none")
    cot = generate(client, model, prompt, max_tokens, temperature)
    if cot is None or len(cot) < 10 or "\\boxed{" not in cot:
        return None
    sample = {
        "messages": [
            {"role": "user", "content": question},
            {"role": "assistant", "content": cot},
        ],
        "_key": key,
        "_source": "distill_minicpm5_2b",
    }
    return sample

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--api-base", default="http://127.0.0.1:30000/v1")
    ap.add_argument("--model", default="/nas_data/app.e0031982/models/MiniCPM5-2B")
    ap.add_argument("--output", default="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/sft_distill_minicpm5_2b.jsonl")
    ap.add_argument("--limit-gsm8k", type=int, default=None)
    ap.add_argument("--limit-math", type=int, default=None)
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--workers", type=int, default=32, help="concurrent API requests")
    args = ap.parse_args()

    print(f"[{time.strftime('%H:%M:%S')}] Loading training data...")
    gsm8k = load_gsm8k_train()
    math = load_math_train()
    decontam = load_decontam_set()
    print(f"  GSM8K train: {len(gsm8k)}, MATH train: {len(math)}, decontam set: {len(decontam)}")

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
        print(f"  Resuming: {existing} existing samples")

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
        to_run.append((key, prompt, question, args.api_base, args.model, args.max_tokens, args.temperature))

    print(f"  To generate: {len(to_run)} (skipped {skipped_decontam} decontam, {skipped_done} done)")

    written = existing
    t0 = time.time()
    lock = threading.Lock()

    with open(args.output, "a" if args.resume else "w") as fout:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = {pool.submit(generate_one, task): task[0] for task in to_run}
            for future in as_completed(futures):
                sample = future.result()
                if sample is not None:
                    with lock:
                        fout.write(json.dumps(sample, ensure_ascii=False) + "\n")
                        fout.flush()
                        written += 1
                        if written % 100 == 0:
                            elapsed = time.time() - t0
                            done_now = written - existing
                            rate = done_now / elapsed if elapsed > 0 else 0
                            remaining = len(to_run) - done_now
                            eta = remaining / rate if rate > 0 else 0
                            print(f"[{time.strftime('%H:%M:%S')}] {written}/{written + remaining} total, {done_now}/{len(to_run)} new, rate={rate:.1f}/s, ETA={eta/3600:.1f}h")

    print(f"[{time.strftime('%H:%M:%S')}] DONE: {written} total, {skipped_decontam} decontaminated, {skipped_done} already done")

if __name__ == "__main__":
    main()
