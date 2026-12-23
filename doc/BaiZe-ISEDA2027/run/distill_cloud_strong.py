#!/usr/bin/env python3
"""
Cloud API distillation using strong models (GLM-5.2 / DeepSeek-V4-Pro).
Replaces MiniCPM5-2B local distillation per user instruction RUN_ID 368.
Generates CoT for GSM8K train (7473) + MATH train (~7500), decontaminates, saves SFT jsonl.
Uses concurrent API calls for speed.
"""
import argparse, json, os, re, time, sys, concurrent.futures, threading

import requests

GSM8K_TRAIN_ARROW = "/nas_data/app.e0031982/.cache/datasets/openai___gsm8k/main/0.0.0/740312add88f781978c0658806c59bc2815b9866/gsm8k-train.arrow"
GSM8K_TEST_ARROW = "/nas_data/app.e0031982/.cache/datasets/openai___gsm8k/main/0.0.0/740312add88f781978c0658806c59bc2815b9866/gsm8k-test.arrow"
MATH_TEST_ARROW = "/nas_data/app.e0031982/.cache/datasets/HuggingFaceH4___math-500/default/0.0.0/6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be/math-500-test.arrow"
MATH_TRAIN_BASE = "/nas_data/app.e0031982/.cache/datasets/EleutherAI___hendrycks_math"

API_URL = "http://agi-gateway.cxmt.com/cloud/v1/chat/completions"
API_KEY_FILE = "/home/app.e0031982/.local/share/opencode/auth.json"

GSM8K_PROMPT = "Solve the following math problem step by step. Show your reasoning clearly. Put your final answer after \\boxed{{}}.\n\nProblem: {question}"
MATH_PROMPT = "Solve the following math problem step by step. Show your reasoning clearly. Put your final answer after \\boxed{{}}.\n\nProblem: {problem}"


def load_api_key():
    with open(API_KEY_FILE) as f:
        return json.load(f)["cxmt"]["key"]


def load_arrow(path):
    import pyarrow.ipc as ipc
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


def call_api(api_key, model, prompt, max_tokens=2048, temperature=0.0, timeout=120, retries=3):
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": temperature,
    }
    for attempt in range(retries):
        try:
            resp = requests.post(API_URL, headers=headers, json=payload, timeout=timeout)
            if resp.status_code == 429:
                time.sleep(5 * (attempt + 1))
                continue
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()
        except Exception:
            if attempt < retries - 1:
                time.sleep(3 * (attempt + 1))
            else:
                raise


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="glm-5.2", help="Cloud model name")
    ap.add_argument("--output", default="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/sft_distill_glm52.jsonl")
    ap.add_argument("--limit-gsm8k", type=int, default=None)
    ap.add_argument("--limit-math", type=int, default=None)
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--workers", type=int, default=16, help="Concurrent API workers")
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    api_key = load_api_key()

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
    print(f"[{time.strftime('%H:%M:%S')}] Model: {args.model}, workers: {args.workers}, max_tokens: {args.max_tokens}", flush=True)

    fout_lock = threading.Lock()
    fout = open(args.output, "a" if args.resume else "w")
    written = existing
    t0 = time.time()

    def process_one(item):
        key, prompt, question = item
        try:
            response = call_api(api_key, args.model, prompt, args.max_tokens, args.temperature)
            if len(response) < 10 or "\\boxed{" not in response:
                return None
            sample = {
                "messages": [
                    {"role": "user", "content": question},
                    {"role": "assistant", "content": response},
                ],
                "_key": key,
                "_source": f"distill_cloud_{args.model}",
            }
            return sample
        except Exception as e:
            return f"ERROR: {key}: {e}"

    completed = 0
    errors = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(process_one, item): item for item in to_run}
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            completed += 1
            if result is None:
                pass
            elif isinstance(result, str) and result.startswith("ERROR"):
                errors += 1
                if errors % 50 == 0:
                    print(f"  {result}", flush=True)
            else:
                with fout_lock:
                    fout.write(json.dumps(result, ensure_ascii=False) + "\n")
                    fout.flush()
                    written += 1

            if completed % 100 == 0:
                elapsed = time.time() - t0
                rate = completed / elapsed if elapsed > 0 else 0
                remaining = len(to_run) - completed
                eta = remaining / rate if rate > 0 else 0
                print(f"[{time.strftime('%H:%M:%S')}] {written} total, {completed}/{len(to_run)} done ({errors} errors), rate={rate:.1f}/s, ETA={eta/3600:.1f}h", flush=True)

    fout.close()
    print(f"[{time.strftime('%H:%M:%S')}] DONE: {written} total, {completed} processed, {errors} errors, {skipped_decontam} decontaminated, {skipped_done} already done", flush=True)


if __name__ == "__main__":
    main()
