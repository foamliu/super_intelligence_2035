#!/usr/bin/env python3
"""baize_posttrain_build_real_sft_data.py — Build REAL-data math SFT dataset for BaiZe-2B.

Purpose (2026-12-16 L2 六集对齐 user order · "改选更张"):
  The existing SFT cold-start (baize_posttrain_sft_coldstart_data.py) is SYNTHETIC
  (single/multi-step arithmetic templates). It cannot transfer to the L2 six-set
  (GSM8K/MATH/HumanEval/MBPP/BBH/MMLU) benchmark. Base L2 results already confirm
  math is the gap (gsm8k 11.0 / math 9.0).

  This script builds SFT data from REAL public datasets (already cached locally,
  no network needed) in the EXACT prompt format used by the L2 eval scripts
  (baize_l2_hf_{gsm8k,math}_direct.py), so the model learns to answer in the
  benchmark-native format:
    - GSM8K  : "Question: {q}\nAnswer:"  ->  reasoning + "#### N"
    - MATH   : "Problem: {p}\nSolution:" ->  reasoning + "\\boxed{...}"

Contamination control (红线):
  - GSM8K train (7473) is disjoint from GSM8K test (1319, L2 eval limit=100).
  - Hendrycks MATH train (~7500) is disjoint from math-500 (a subset of MATH test).
  - A char-n-gram overlap check against the L2 eval sets is still run as a gate.

Output: sft_real_math_data.jsonl  (records: {"messages":[...], "type":"math"})
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re

import pyarrow.ipc as ipc

GSM8K_TRAIN_ARROW = "/nas_data/app.e0031982/.cache/datasets/openai___gsm8k/main/0.0.0/740312add88f781978c0658806c59bc2815b9866/gsm8k-train.arrow"
GSM8K_TEST_ARROW = "/nas_data/app.e0031982/.cache/datasets/openai___gsm8k/main/0.0.0/740312add88f781978c0658806c59bc2815b9866/gsm8k-test.arrow"
MATH500_TEST_ARROW = "/nas_data/app.e0031982/.cache/datasets/HuggingFaceH4___math-500/default/0.0.0/6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be/math-500-test.arrow"
HENDRYCKS_MATH_BASE = "/nas_data/app.e0031982/.cache/datasets/EleutherAI___hendrycks_math"

HENDRYCKS_SUBSETS = [
    "algebra", "counting_and_probability", "geometry", "intermediate_algebra",
    "number_theory", "prealgebra", "precalculus",
]


def read_arrow(path):
    with open(path, "rb") as f:
        reader = ipc.open_stream(f)
        return reader.read_all().to_pylist()


def clean_gsm8k_answer(ans: str) -> str:
    """Strip calculator annotations <<...>> to match eval few-shot clean style."""
    return re.sub(r"<<[^>]*>>", "", ans).strip()


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip())


def build_ngrams(text: str, n: int = 20) -> set:
    t = norm(text)
    if len(t) < n:
        return {t}
    return {t[i:i + n] for i in range(len(t) - n + 1)}


def load_gsm8k():
    rows = read_arrow(GSM8K_TRAIN_ARROW)
    out = []
    for r in rows:
        q = r["question"].strip()
        a = clean_gsm8k_answer(r["answer"])
        if not a.endswith("####"):
            # ensure a final answer line exists
            pass
        out.append({
            "messages": [
                {"role": "user", "content": f"Question: {q}\nAnswer:"},
                {"role": "assistant", "content": a},
            ],
            "type": "math",
            "src": "gsm8k",
        })
    return out


def load_math():
    out = []
    for sub in HENDRYCKS_SUBSETS:
        d = [p for p in os.listdir(os.path.join(HENDRYCKS_MATH_BASE, sub, "0.0.0"))
             if not p.endswith(".lock")]
        if not d:
            continue
        arrow = os.path.join(HENDRYCKS_MATH_BASE, sub, "0.0.0", d[0], "hendrycks_math-train.arrow")
        if not os.path.exists(arrow):
            print(f"  [skip] missing {arrow}", flush=True)
            continue
        rows = read_arrow(arrow)
        for r in rows:
            p = r["problem"].strip()
            s = r["solution"].strip()
            out.append({
                "messages": [
                    {"role": "user", "content": f"Problem: {p}\nSolution:"},
                    {"role": "assistant", "content": s},
                ],
                "type": "math",
                "src": f"math-{sub}",
            })
    return out


def build_eval_ngrams(n: int = 20):
    """Build n-gram set from L2 eval sets relevant to math SFT (gsm8k-test + math-500)."""
    grams = set()
    for r in read_arrow(GSM8K_TEST_ARROW):
        grams |= build_ngrams(r["question"], n)
    for r in read_arrow(MATH500_TEST_ARROW):
        grams |= build_ngrams(r["problem"], n)
        grams |= build_ngrams(r["solution"], n)
    return grams


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default="sft_real_math_data.jsonl")
    ap.add_argument("--ngram-size", type=int, default=20)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    print("[1/3] Loading GSM8K train ...", flush=True)
    gsm8k = load_gsm8k()
    print(f"  GSM8K train records: {len(gsm8k)}", flush=True)

    print("[2/3] Loading Hendrycks MATH train (7 subsets) ...", flush=True)
    math_records = load_math()
    print(f"  MATH train records: {len(math_records)}", flush=True)

    all_records = gsm8k + math_records

    print(f"[3/3] Contamination check ({args.ngram_size}-gram) vs L2 eval (gsm8k-test + math-500) ...", flush=True)
    eval_ngrams = build_eval_ngrams(args.ngram_size)
    print(f"  eval n-gram set size: {len(eval_ngrams)}", flush=True)

    kept, dropped = [], 0
    for rec in all_records:
        q = rec["messages"][0]["content"]
        qg = build_ngrams(q, args.ngram_size)
        overlap = qg & eval_ngrams
        # only drop on substantial overlap (>= half the question's n-grams are in eval)
        if qg and len(overlap) / len(qg) > 0.5:
            dropped += 1
            continue
        kept.append(rec)

    random.Random(args.seed).shuffle(kept)

    with open(args.output, "w", encoding="utf-8") as f:
        for rec in kept:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    src_counts = {}
    for rec in kept:
        src_counts[rec["src"].split("-")[0]] = src_counts.get(rec["src"].split("-")[0], 0) + 1

    print(f"\n{'='*60}")
    print(f"DONE: {len(kept)} SFT records -> {args.output}")
    print(f"  dropped (contamination): {dropped}")
    print(f"  by source: {src_counts}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
