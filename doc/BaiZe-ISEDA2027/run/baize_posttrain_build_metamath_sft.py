#!/usr/bin/env python3
"""baize_posttrain_build_metamath_sft.py — Build MetaMathQA SFT dataset for BaiZe-2B.

MetaMathQA (395K) augments GSM8K+MATH train with rephrasing/answer-augmentation.
This script converts it to the L2 eval-native prompt format:
  - GSM types: "Question: {q}\nAnswer:"  ->  reasoning + "#### N"
  - MATH types: "Problem: {q}\nSolution:" ->  reasoning + "\\boxed{...}"

Contamination control: 20-gram overlap check vs L2 eval sets (gsm8k-test + math-500).
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re

GSM8K_TEST_ARROW = "/nas_data/app.e0031982/.cache/datasets/openai___gsm8k/main/0.0.0/740312add88f781978c0658806c59bc2815b9866/gsm8k-test.arrow"
MATH500_TEST_ARROW = "/nas_data/app.e0031982/.cache/datasets/HuggingFaceH4___math-500/default/0.0.0/6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be/math-500-test.arrow"

GSM_TYPES = {"GSM_AnsAug", "GSM_Rephrased", "GSM_SV", "GSM_FOBAR"}
MATH_TYPES = {"MATH_AnsAug", "MATH_Rephrased", "MATH_SV", "MATH_FOBAR"}


def read_arrow(path):
    import pyarrow.ipc as ipc
    with open(path, "rb") as f:
        reader = ipc.open_stream(f)
        return reader.read_all().to_pylist()


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip())


def build_ngrams(text: str, n: int = 20) -> set:
    t = norm(text)
    if len(t) < n:
        return {t}
    return {t[i:i + n] for i in range(len(t) - n + 1)}


def build_eval_ngrams(n: int = 20):
    grams = set()
    for r in read_arrow(GSM8K_TEST_ARROW):
        grams |= build_ngrams(r["question"], n)
    for r in read_arrow(MATH500_TEST_ARROW):
        grams |= build_ngrams(r["problem"], n)
        grams |= build_ngrams(r["solution"], n)
    return grams


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default="sft_metamath_data.jsonl")
    ap.add_argument("--limit", type=int, default=0, help="0=all, else subset")
    ap.add_argument("--ngram-size", type=int, default=20)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    from datasets import load_dataset
    ds = load_dataset("meta-math/MetaMathQA", split="train")
    print(f"MetaMathQA loaded: {len(ds)} examples", flush=True)

    records = []
    for r in ds:
        t = r["type"]
        q = r["query"].strip()
        resp = r["response"].strip()

        if t in GSM_TYPES:
            prompt = f"Question: {q}\nAnswer:"
        elif t in MATH_TYPES:
            prompt = f"Problem: {q}\nSolution:"
        else:
            continue

        records.append({
            "messages": [
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": resp},
            ],
            "type": "math",
            "src": f"metamath-{t}",
        })

    print(f"Converted: {len(records)} records", flush=True)

    if args.limit > 0 and args.limit < len(records):
        random.Random(args.seed).shuffle(records)
        records = records[:args.limit]
        print(f"Subset to {len(records)} records", flush=True)

    print(f"Contamination check ({args.ngram_size}-gram) vs L2 eval ...", flush=True)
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

    random.Random(args.seed).shuffle(kept)

    with open(args.output, "w", encoding="utf-8") as f:
        for rec in kept:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    from collections import Counter
    src_counts = Counter(rec["src"] for rec in kept)
    print(f"\n{'='*60}")
    print(f"DONE: {len(kept)} SFT records -> {args.output}")
    print(f"  dropped (contamination): {dropped}")
    print(f"  by source: {dict(src_counts)}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
