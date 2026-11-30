#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generate_synthetic_retrieval.py — D2 长上下文合成检索数据生成器。

生成 3 类模板化合成检索数据（无需大模型），用于 D2 阶段的 needle-in-haystack
训练：passkey / vartrack / aggregate。另外 2 类（multihop / nolima）需要大模型
生成，本脚本留 stub 接口。

输出格式：parquet（content 列），与 convert_d1_sft_to_parquet.py 一致。
"""

from __future__ import annotations
import argparse, json, os, random, string, sys, time
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple
import numpy as np

try:
    import pyarrow as pa
    import pyarrow.parquet as pq
except ImportError:
    print("ERROR: pyarrow not installed.", file=sys.stderr); sys.exit(1)

_FILLER = [
    "The system processes incoming data streams through validation checkpoints.",
    "Configuration parameters are loaded from the environment during initialization.",
    "Each module maintains its own state cache to reduce redundant computation.",
    "The distributed scheduler assigns tasks based on available resource capacity.",
    "Network traffic is monitored continuously for anomalies and degradation.",
    "Storage allocation follows a tiered hierarchy with automatic migration.",
    "The logging framework captures structured events with configurable severity.",
    "Authentication tokens are refreshed periodically to maintain session integrity.",
    "Background processes handle cleanup during low-activity maintenance windows.",
    "The indexing service rebuilds partitions incrementally to minimize disruption.",
    "Resource quotas are enforced at namespace level with hierarchical inheritance.",
    "Telemetry data is aggregated across multiple collection points before storage.",
    "The replication manager ensures consistency across distributed nodes.",
    "Circuit breakers protect downstream services from cascading failures.",
    "Load balancers distribute requests using weighted round-robin with health checks.",
    "The notification subsystem delivers alerts through multiple channels with retry.",
    "Schema evolution is managed through backward-compatible migration scripts.",
    "The compression engine applies adaptive algorithms based on data profiling.",
    "Access control policies are evaluated dynamically based on context attributes.",
    "The garbage collector runs concurrently to minimize application pause times.",
]
_PK_CHARS = string.ascii_uppercase + string.digits
_VAR_NAMES = ["alpha","beta","gamma","delta","epsilon","zeta","eta","theta",
              "iota","kappa","lambda","mu","nu","xi","omicron","pi",
              "rho","sigma","tau","upsilon","phi","chi","psi","omega"]
_AGG_ITEMS = ["server","container","request","transaction","connection",
               "session","message","record","entry","packet"]

def _filler_text(n, rng):
    return " ".join(rng.choices(_FILLER, k=n))

def _est_tokens(text, tok=None):
    if tok is not None:
        return len(tok.encode(text, add_special_tokens=False))
    return len(text) // 4

def _pad_to(text, target, tok=None, rng=None):
    if rng is None: rng = random.Random(42)
    while _est_tokens(text, tok) < target:
        text = text + " " + _filler_text(5, rng)
    return text

def _insert_at(hay, needle, pos, rng):
    words = hay.split()
    idx = max(0, min(len(words), int(len(words) * pos) + rng.randint(-50, 50)))
    words.insert(idx, needle)
    return " ".join(words)

# ── Passkey ──
def gen_passkey(target_tokens, rng, tok=None):
    pk = "".join(rng.choices(_PK_CHARS, k=8))
    prefix = "You are given a long text that contains a passkey. Find and remember the passkey hidden in the text below.\n\n"
    needle = f"The passkey is {pk}. Remember this."
    suffix = f"\n\nQuestion: What is the passkey?\nAnswer: {pk}"
    hay_target = target_tokens - _est_tokens(prefix, tok) - _est_tokens(suffix, tok) - _est_tokens(needle, tok) - 10
    if hay_target < 100: hay_target = 100
    hay = _pad_to(_filler_text(max(hay_target // 20, 20), rng), hay_target, tok, rng)
    pos = rng.uniform(0.1, 0.9)
    return prefix + _insert_at(hay, needle, pos, rng) + suffix

# ── Variable Tracking ──
def gen_vartrack(target_tokens, rng, tok=None, num_vars=5):
    val = rng.choice([str(i) for i in range(100, 9999)])
    chain = [(_VAR_NAMES[0], val)]
    for i in range(1, num_vars):
        off = rng.randint(1, 100)
        val = str(int(val) + off)
        chain.append((_VAR_NAMES[i], f"{_VAR_NAMES[i-1]} + {off}"))
    final_var, final_val = _VAR_NAMES[num_vars - 1], val
    prefix = "You are given a long text containing a chain of variable assignments. Track the values through the chain and answer the final question.\n\n"
    suffix = f"\n\nQuestion: What is the final value of {final_var}?\nAnswer: {final_val}"
    hay_target = target_tokens - _est_tokens(prefix, tok) - _est_tokens(suffix, tok) - 200
    if hay_target < 200: hay_target = 200
    seg = hay_target // (num_vars + 1)
    parts = []
    for i in range(num_vars):
        parts.append(_pad_to(_filler_text(max(seg // 20, 5), rng), seg, tok, rng))
        name, expr = chain[i]
        parts.append(f"var {name} = {expr}" if i > 0 else f"var {name} = {expr}")
    parts.append(_pad_to(_filler_text(max(seg // 20, 5), rng), seg, tok, rng))
    return prefix + "\n\n".join(parts) + suffix

# ── Aggregation ──
def gen_aggregate(target_tokens, rng, tok=None):
    item = rng.choice(_AGG_ITEMS)
    count = rng.randint(3, 15)
    prefix = "You are given a long text. Read it carefully and answer the question.\n\n"
    item_sents = []
    for _ in range(count):
        t = rng.choice([
            f"The {item} was processed at checkpoint {rng.randint(100, 999)}.",
            f"Each {item} requires {rng.randint(1, 50)} milliseconds to complete.",
            f"A new {item} was registered with priority level {rng.randint(1, 10)}.",
            f"The {item} buffer reached {rng.randint(50, 100)} percent capacity.",
            f"Processing {item} number {rng.randint(1, 1000)} completed successfully.",
        ])
        item_sents.append(t)
    suffix = f'\n\nQuestion: How many times does the word "{item}" appear in the text above?\nAnswer: {count}'
    hay_target = target_tokens - _est_tokens(prefix, tok) - _est_tokens(suffix, tok) - sum(_est_tokens(s, tok) for s in item_sents) - 100
    if hay_target < 200: hay_target = 200
    seg = hay_target // (count + 1)
    parts = []
    for i in range(count):
        parts.append(_pad_to(_filler_text(max(seg // 20, 5), rng), seg, tok, rng))
        parts.append(item_sents[i])
    parts.append(_pad_to(_filler_text(max(seg // 20, 5), rng), seg, tok, rng))
    return prefix + "\n\n".join(parts) + suffix

# ── Stubs for LLM-based tasks ──
def gen_multihop_stub(target_tokens, rng, tok=None):
    prefix = "Multi-hop QA requires LLM generation. This is a placeholder.\n\n"
    return prefix + _filler_text(target_tokens // 10, rng)

def gen_nolima_stub(target_tokens, rng, tok=None):
    prefix = "NoLiMa-style retrieval requires LLM-generated semantic distractors. This is a placeholder.\n\n"
    return prefix + _filler_text(target_tokens // 10, rng)

TASK_GEN = {"passkey": gen_passkey, "vartrack": gen_vartrack, "aggregate": gen_aggregate,
            "multihop": gen_multihop_stub, "nolima": gen_nolima_stub}

def generate_batch(task, num_samples, target_tokens, seed, tok=None, batch_size=256):
    rng = random.Random(seed)
    gen = TASK_GEN[task]
    batch = []
    for i in range(num_samples):
        batch.append(gen(target_tokens, rng, tok))
        if len(batch) >= batch_size:
            yield batch; batch = []
    if batch: yield batch

def write_parquet(samples, output_path, task):
    schema = pa.schema([pa.field("content", pa.string()), pa.field("task", pa.string()), pa.field("source", pa.string())])
    total_rows = 0; total_chars = 0; writer = None
    for batch in samples:
        arr_c = pa.array(batch, type=pa.string())
        arr_t = pa.array([task] * len(batch), type=pa.string())
        arr_s = pa.array([f"synthetic_{task}"] * len(batch), type=pa.string())
        table = pa.Table.from_arrays([arr_c, arr_t, arr_s], schema=schema)
        if writer is None: writer = pq.ParquetWriter(output_path, schema, compression="snappy")
        writer.write_table(table)
        total_rows += len(batch); total_chars += sum(len(s) for s in batch)
    if writer is not None: writer.close()
    return total_rows, total_chars

def main():
    p = argparse.ArgumentParser(description="D2 synthetic retrieval data generator")
    p.add_argument("--task", required=True, choices=["passkey","vartrack","aggregate","multihop","nolima","all"])
    p.add_argument("--num-samples-per-task", type=int, default=500)
    p.add_argument("--target-tokens", type=int, default=32768)
    p.add_argument("--tokenizer", default=None)
    p.add_argument("--output", default=None)
    p.add_argument("--output-dir", default=None)
    p.add_argument("--seed", type=int, default=1234)
    p.add_argument("--batch-size", type=int, default=256)
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    tok = None
    if args.tokenizer:
        try:
            from transformers import AutoTokenizer
            tok = AutoTokenizer.from_pretrained(args.tokenizer)
            print(f"Tokenizer loaded: {args.tokenizer} (vocab={tok.vocab_size})")
        except Exception as e:
            print(f"Tokenizer load failed: {e}, using char/4 estimate")

    tasks = ["passkey","vartrack","aggregate"] if args.task == "all" else [args.task]
    print(f"Tasks: {tasks} | samples/task: {args.num_samples_per_task} | target_tokens: {args.target_tokens}")

    if args.dry_run:
        rng = random.Random(args.seed)
        for t in tasks:
            s = TASK_GEN[t](args.target_tokens, rng, tok)
            print(f"--- {t} sample (first 200 chars, est {_est_tokens(s, tok)} tokens) ---")
            print(s[:200])
        return

    total_rows = 0
    for task in tasks:
        task_seed = args.seed + hash(task) % 1000
        if args.task == "all":
            if not args.output_dir: print("ERROR: --output-dir needed for --task all"); sys.exit(1)
            out_dir = Path(args.output_dir) / task; out_dir.mkdir(parents=True, exist_ok=True)
            out_path = str(out_dir / f"{task}_text_document.parquet")
        else:
            if not args.output: print("ERROR: --output needed"); sys.exit(1)
            out_path = args.output

        done = Path(out_path).with_suffix(".done")
        if done.exists(): print(f"Skip {task}: .done exists"); continue

        t0 = time.time()
        samples = generate_batch(task, args.num_samples_per_task, args.target_tokens, task_seed, tok, args.batch_size)
        nr, nc = write_parquet(samples, out_path, task)
        elapsed = time.time() - t0
        with open(done, "w") as f:
            f.write(f"task={task}\nnum_samples={nr}\ntarget_tokens={args.target_tokens}\ntotal_chars={nc}\nseed={task_seed}\nelapsed={elapsed:.1f}s\ntimestamp={time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        est_tok = nc // 4 if tok is None else "see .done"
        print(f"  {task}: {nr} samples, ~{est_tok} tokens, {elapsed:.1f}s -> {out_path}")
        total_rows += nr
    print(f"Total: {total_rows} samples")

if __name__ == "__main__":
    main()
