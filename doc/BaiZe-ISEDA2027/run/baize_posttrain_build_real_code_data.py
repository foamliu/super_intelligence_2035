#!/usr/bin/env python3
"""baize_posttrain_build_real_code_data.py — Build REAL-data code SFT dataset for BaiZe-2B.

Purpose (2026-12-16 L2 六集对齐 user order · "改选更张"):
  Base L2 six-set results confirmed code is a gap: HumanEval 28.0% (target ~70%),
  MBPP 2.0% (target ~24%). Math SFT is already running; this script builds code SFT
  data from REAL public data (cached locally, no network) in the EXACT prompt format
  used by the L2 eval script baize_l2_hf_mbpp_direct.py, so the model learns to answer
  in the benchmark-native format.

Contamination control (红线):
  - MBPP "full" train (374) is disjoint from MBPP test (500) that the L2 eval loads.
  - HumanEval has NO train split (it is itself the eval set) => NOT used for training.
  - A char 20-gram overlap gate is run against mbpp-test + humaneval-test.

Output: sft_real_code_data.jsonl  (records: {"messages":[...], "type":"code"})
"""
from __future__ import annotations

import argparse
import json
import re

import pyarrow.ipc as ipc

MBPP_TRAIN_ARROW = (
    "/home/app.e0031982/.cache/huggingface/datasets/google-research-datasets___mbpp/"
    "full/0.0.0/4bb6404fdc6cacfda99d4ac4205087b89d32030c/mbpp-train.arrow"
)
MBPP_TEST_ARROW = (
    "/home/app.e0031982/.cache/huggingface/datasets/google-research-datasets___mbpp/"
    "full/0.0.0/4bb6404fdc6cacfda99d4ac4205087b89d32030c/mbpp-test.arrow"
)
HUMANEVAL_TEST_ARROW = (
    "/home/app.e0031982/.cache/huggingface/datasets/openai___openai_humaneval/"
    "openai_humaneval/0.0.0/7dce6050a7d6d172f3cc5c32aa97f52fa1a2e544/openai_humaneval-test.arrow"
)


def read_arrow(path):
    with open(path, "rb") as f:
        reader = ipc.open_stream(f)
        return reader.read_all().to_pylist()


def build_prompt(problem):
    text = problem["text"]
    test_list = problem.get("test_list", [])
    tests = "\n".join(test_list) if test_list else ""
    return (
        f"You are an expert Python programmer, and here is your task: {text}\n"
        f"Your code should pass these tests:\n{tests}\n\n[BEGIN]\n"
    )


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip())


def build_ngrams(text: str, n: int = 20) -> set:
    t = norm(text)
    if len(t) < n:
        return {t}
    return {t[i:i + n] for i in range(len(t) - n + 1)}


def build_eval_ngrams(n: int = 20):
    grams = set()
    for r in read_arrow(MBPP_TEST_ARROW):
        grams |= build_ngrams(r.get("text", ""), n)
        for t in r.get("test_list", []) or []:
            grams |= build_ngrams(t, n)
    for r in read_arrow(HUMANEVAL_TEST_ARROW):
        grams |= build_ngrams(r.get("prompt", ""), n)
        grams |= build_ngrams(r.get("test", ""), n)
    return grams


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default="sft_real_code_data.jsonl")
    ap.add_argument("--ngram-size", type=int, default=20)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    print("[1/3] Loading MBPP train ...", flush=True)
    train = read_arrow(MBPP_TRAIN_ARROW)
    print(f"  MBPP train records: {len(train)}", flush=True)

    print(f"[2/3] Building records ...", flush=True)
    records = []
    for r in train:
        code = r.get("code", "").strip()
        if not code:
            continue
        prompt = build_prompt(r)
        assistant = f"```python\n{code}\n```"
        records.append({
            "messages": [
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": assistant},
            ],
            "type": "code",
            "src": "mbpp",
            "task_id": r.get("task_id"),
        })

    print(f"[3/3] Contamination check ({args.ngram_size}-gram) vs mbpp-test + humaneval-test ...", flush=True)
    eval_ngrams = build_eval_ngrams(args.ngram_size)
    print(f"  eval n-gram set size: {len(eval_ngrams)}", flush=True)

    kept, dropped = [], 0
    for rec in records:
        q = rec["messages"][0]["content"]
        qg = build_ngrams(q, args.ngram_size)
        overlap = qg & eval_ngrams
        if qg and len(overlap) / len(qg) > 0.5:
            dropped += 1
            continue
        kept.append(rec)

    import random
    random.Random(args.seed).shuffle(kept)

    with open(args.output, "w", encoding="utf-8") as f:
        for rec in kept:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(f"\n{'='*60}")
    print(f"DONE: {len(kept)} code SFT records -> {args.output}")
    print(f"  dropped (contamination): {dropped}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
