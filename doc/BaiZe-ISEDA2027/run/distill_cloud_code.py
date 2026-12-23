#!/usr/bin/env python3
"""
Cloud API distillation for CODE problems using strong models (GLM-5.2).
Generates Python solutions for MBPP train (374) + validation (90) = 464 problems.
Decontaminates against MBPP test (first 100 = L2 eval set) and HumanEval test.
Saves as SFT jsonl in chat format.
"""
import argparse, json, os, re, time, sys, concurrent.futures, threading

import requests
import pyarrow.ipc as ipc

MBPP_BASE = "/home/app.e0031982/.cache/huggingface/datasets/google-research-datasets___mbpp/full/0.0.0/4bb6404fdc6cacfda99d4ac4205087b89d32030c"
HUMANEVAL_ARROW = "/home/app.e0031982/.cache/huggingface/datasets/openai___openai_humaneval/openai_humaneval/0.0.0/7dce6050a7d6d172f3cc5c32aa97f52fa1a2e544/openai_humaneval-test.arrow"

API_URL = "http://agi-gateway.cxmt.com/cloud/v1/chat/completions"
API_KEY_FILE = "/home/app.e0031982/.local/share/opencode/auth.json"

CODE_PROMPT = (
    "You are an expert Python programmer. Solve the following programming problem.\n"
    "Write a complete, correct Python solution. Include the function definition.\n"
    "Your code should pass the given test cases.\n\n"
    "Problem: {text}\n\n"
    "Test cases:\n{tests}\n\n"
    "Write your solution inside a ```python code block."
)


def load_api_key():
    with open(API_KEY_FILE) as f:
        return json.load(f)["cxmt"]["key"]


def load_arrow(path):
    with open(path, "rb") as f:
        reader = ipc.open_stream(f)
        return reader.read_all()


def load_mbpp_splits():
    problems = []
    for split in ["mbpp-train.arrow", "mbpp-validation.arrow"]:
        path = os.path.join(MBPP_BASE, split)
        if os.path.exists(path):
            table = load_arrow(path)
            for r in table.to_pylist():
                problems.append(r)
    return problems


def load_decontam_set():
    seen = set()
    # MBPP test (L2 eval uses first 100)
    path = os.path.join(MBPP_BASE, "mbpp-test.arrow")
    table = load_arrow(path)
    for r in table.to_pylist()[:100]:
        t = r["text"].strip().lower()[:200]
        seen.add(t)
    # HumanEval test (L2 eval uses first 100)
    table = load_arrow(HUMANEVAL_ARROW)
    for r in table.to_pylist()[:100]:
        p = r["prompt"].strip().lower()[:200]
        seen.add(p)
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


def verify_code(code, test_list, timeout=10):
    """Run tests to verify the generated code."""
    import subprocess
    if not test_list:
        return False
    full_code = code + "\n\n" + "\n".join(test_list)
    try:
        result = subprocess.run(
            [sys.executable, "-c", full_code],
            capture_output=True, timeout=timeout, text=True,
        )
        return result.returncode == 0
    except Exception:
        return False


def extract_python_code(text):
    """Extract Python code from markdown code blocks or raw text."""
    # Try ```python ... ``` first
    m = re.search(r"```python\s*\n(.*?)```", text, re.DOTALL)
    if m:
        return m.group(1).strip()
    # Try ``` ... ```
    m = re.search(r"```\s*\n(.*?)```", text, re.DOTALL)
    if m:
        return m.group(1).strip()
    # Try raw text (if it looks like code)
    if "def " in text:
        return text.strip()
    return text.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="glm-5.2")
    ap.add_argument("--output", default="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/sft_distill_glm52_code.jsonl")
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--verify", action="store_true", help="Verify generated code passes tests")
    args = ap.parse_args()

    api_key = load_api_key()

    print(f"[{time.strftime('%H:%M:%S')}] Loading MBPP train+val...", flush=True)
    problems = load_mbpp_splits()
    decontam = load_decontam_set()
    print(f"  MBPP train+val: {len(problems)}, decontam set: {len(decontam)}", flush=True)

    existing = 0
    done_keys = set()
    if args.resume and os.path.exists(args.output):
        with open(args.output, "r") as f:
            for line in f:
                obj = json.loads(line)
                done_keys.add(obj["_key"])
                existing += 1
        print(f"  Resuming: {existing} existing samples", flush=True)

    to_run = []
    skipped_decontam = 0
    skipped_done = 0
    for i, item in enumerate(problems):
        key = f"mbpp_{item.get('task_id', i)}"
        text = item["text"]
        t_check = text.strip().lower()[:200]
        if t_check in decontam:
            skipped_decontam += 1
            continue
        if key in done_keys:
            skipped_done += 1
            continue
        test_list = item.get("test_list", [])
        tests = "\n".join(test_list) if test_list else "N/A"
        prompt = CODE_PROMPT.format(text=text, tests=tests)
        to_run.append((key, prompt, text, test_list))

    print(f"  To generate: {len(to_run)} (skipped {skipped_decontam} decontam, {skipped_done} done)", flush=True)
    print(f"[{time.strftime('%H:%M:%S')}] Model: {args.model}, workers: {args.workers}", flush=True)

    fout_lock = threading.Lock()
    fout = open(args.output, "a" if args.resume else "w")
    written = existing
    verified = 0
    t0 = time.time()

    def process_one(item):
        key, prompt, text, test_list = item
        try:
            response = call_api(api_key, args.model, prompt, args.max_tokens, args.temperature)
            code = extract_python_code(response)
            if len(code) < 20:
                return None
            is_verified = False
            if args.verify and test_list:
                is_verified = verify_code(code, test_list)
            sample = {
                "messages": [
                    {"role": "user", "content": text},
                    {"role": "assistant", "content": response},
                ],
                "_key": key,
                "_source": f"distill_code_{args.model}",
                "_verified": is_verified,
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
            else:
                with fout_lock:
                    fout.write(json.dumps(result, ensure_ascii=False) + "\n")
                    fout.flush()
                    written += 1
                    if result.get("_verified"):
                        verified += 1

            if completed % 50 == 0:
                elapsed = time.time() - t0
                rate = completed / elapsed if elapsed > 0 else 0
                remaining = len(to_run) - completed
                eta = remaining / rate if rate > 0 else 0
                print(f"[{time.strftime('%H:%M:%S')}] {written} total, {completed}/{len(to_run)} done ({errors} errors, {verified} verified), rate={rate:.1f}/s, ETA={eta:.0f}s", flush=True)

    fout.close()
    print(f"[{time.strftime('%H:%M:%S')}] DONE: {written} total, {verified} verified, {completed} processed, {errors} errors", flush=True)


if __name__ == "__main__":
    main()
