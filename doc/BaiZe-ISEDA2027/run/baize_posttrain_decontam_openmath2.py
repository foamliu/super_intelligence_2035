#!/usr/bin/env python3
"""Decontaminate OpenMathInstruct-2 50K against L2 eval sets (GSM8K test + MATH-500).
Uses 20-gram char-level overlap (same logic as baize_posttrain_build_real_sft_data.py).
Drops records with >50% question n-gram overlap with eval test sets.
"""
from __future__ import annotations

import json
import os
import re
import sys

import pyarrow.ipc as ipc

GSM8K_TEST_ARROW = "/nas_data/app.e0031982/.cache/datasets/openai___gsm8k/main/0.0.0/740312add88f781978c0658806c59bc2815b9866/gsm8k-test.arrow"
MATH500_TEST_ARROW = "/nas_data/app.e0031982/.cache/datasets/HuggingFaceH4___math-500/default/0.0.0/6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be/math-500-test.arrow"


def read_arrow(path):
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
    input_path = sys.argv[1] if len(sys.argv) > 1 else "sft_openmath2_50k.jsonl"
    output_path = sys.argv[2] if len(sys.argv) > 2 else "sft_openmath2_50k_decontam.jsonl"
    ngram_size = int(sys.argv[3]) if len(sys.argv) > 3 else 20

    print(f"[1/3] Loading {input_path} ...", flush=True)
    records = []
    with open(input_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    print(f"  Loaded {len(records)} records", flush=True)

    print(f"[2/3] Building eval n-grams ({ngram_size}-gram) from GSM8K test + MATH-500 ...", flush=True)
    eval_ngrams = build_eval_ngrams(ngram_size)
    print(f"  eval n-gram set size: {len(eval_ngrams)}", flush=True)

    print("[3/3] Decontaminating ...", flush=True)
    kept, dropped = [], 0
    for rec in records:
        q = rec.get("messages", [{}])[0].get("content", "")
        qg = build_ngrams(q, ngram_size)
        overlap = qg & eval_ngrams
        if qg and len(overlap) / len(qg) > 0.5:
            dropped += 1
            continue
        kept.append(rec)

    with open(output_path, "w", encoding="utf-8") as f:
        for rec in kept:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(f"\n{'='*60}")
    print(f"DONE: {len(kept)} records -> {output_path}")
    print(f"  dropped (contamination): {dropped}")
    total = len(kept) + dropped
    print(f"  drop rate: {dropped/(total or 1)*100:.2f}%")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
