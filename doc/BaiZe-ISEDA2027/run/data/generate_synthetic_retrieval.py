#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generate_synthetic_retrieval.py — D2 长上下文合成检索数据生成器。

生成 5 类模板化合成检索数据（无需大模型），用于 D2 阶段的 needle-in-haystack
训练：passkey / vartrack / aggregate / multihop / nolima。
- passkey: 在长文本中隐藏 passkey 并要求检索。
- vartrack: 变量赋值链，需追踪多步计算。
- aggregate: 统计长文本中某词出现次数。
- multihop: 2-3 跳事实链，需连接散落的多条记录推理。
- nolima: 语义检索（needle 与 question 词汇不同，测试非词面匹配）。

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

# ── Multi-hop QA (template-based, no LLM needed) ──
_MH_PROJECTS = ["Project Atlas","Project Phoenix","Project Helios","Project Orion",
                "Project Quantum","Project Nebula","Project Vortex","Project Prism"]
_MH_TEAMS = ["Team Alpha","Team Beta","Team Gamma","Team Delta","Team Epsilon",
             "Team Zeta","Team Eta","Team Theta"]
_MH_PEOPLE = ["Dr. Chen","Dr. Park","Dr. Singh","Dr. Rivera","Dr. Volkov",
              "Dr. Tanaka","Dr. Muller","Dr. Costa"]
_MH_LOCATIONS = ["Building 7","Building 12","Building 3","Tower A","Tower B",
                 "Annex C","Wing D","Floor 9"]

def gen_multihop(target_tokens, rng, tok=None):
    """2-3 hop chain: project->team->person->location, scattered in haystack."""
    num_hops = rng.choice([2, 3])
    project = rng.choice(_MH_PROJECTS)
    team = rng.choice(_MH_TEAMS)
    person = rng.choice(_MH_PEOPLE)
    location = rng.choice(_MH_LOCATIONS)
    facts = [f"{project} was assigned to {team}."]
    if num_hops >= 2:
        facts.append(f"{team} is led by {person}.")
    if num_hops >= 3:
        facts.append(f"{person}'s office is in {location}.")
    prefix = ("You are given a long text containing several factual records. "
              "Read carefully and answer the question that requires connecting multiple facts.\n\n")
    if num_hops == 2:
        suffix = f"\n\nQuestion: Who leads the team assigned to {project}?\nAnswer: {person}"
    else:
        suffix = f"\n\nQuestion: In which location is the office of the leader of the team assigned to {project}?\nAnswer: {location}"
    hay_target = target_tokens - _est_tokens(prefix, tok) - _est_tokens(suffix, tok)
    hay_target -= sum(_est_tokens(f, tok) for f in facts) + 200
    if hay_target < 300: hay_target = 300
    seg = hay_target // (len(facts) + 1)
    parts = []
    for f in facts:
        parts.append(_pad_to(_filler_text(max(seg // 20, 5), rng), seg, tok, rng))
        parts.append(f)
    parts.append(_pad_to(_filler_text(max(seg // 20, 5), rng), seg, tok, rng))
    return prefix + "\n\n".join(parts) + suffix

# ── NoLiMa-style retrieval (semantic mismatch, no LLM needed) ──
_NL_NEEDLES = [
    ("The thermal regulation system operates at 47.3 degrees Celsius.",
     "At what temperature does the heat management mechanism function?", "47.3 degrees Celsius"),
    ("The data persistence layer was migrated to a distributed storage architecture on March 15th.",
     "When was the information retention subsystem transitioned to a decentralized file framework?", "March 15th"),
    ("The authentication gateway rejects approximately 12 percent of incoming requests due to expired credentials.",
     "What proportion of access attempts are denied by the identity verification portal because of outdated login information?", "approximately 12 percent"),
    ("The cargo vessel Auriga departed from Port Meridian at 06:42 local time.",
     "At what local time did the freight ship Auriga leave the harbor known as Meridian?", "06:42"),
    ("The quarterly revenue exceeded 8.4 million dollars, driven by enterprise subscription growth.",
     "How much did the three-month income surpass, spurred by corporate recurring-plan expansion?", "8.4 million dollars"),
    ("The atmospheric carbon concentration reached 421 parts per million in the latest measurement cycle.",
     "What level did the airborne carbon dioxide density attain in the most recent assessment period?", "421 parts per million"),
    ("The neural network achieved 94.2 percent accuracy on the held-out evaluation set after 50 epochs.",
     "What precision did the deep learning model attain on the reserved test partition following 50 training rounds?", "94.2 percent"),
    ("The irrigation pipeline sustained a flow rate of 320 liters per minute during peak demand.",
     "How much liquid per minute did the watering conduit deliver at maximum utilization?", "320 liters per minute"),
]

def gen_nolima(target_tokens, rng, tok=None):
    """Needle and question use different vocabulary — tests semantic retrieval."""
    needle_text, question_text, answer = rng.choice(_NL_NEEDLES)
    prefix = ("You are given a long document. Read it carefully and answer the question. "
              "The answer may use different wording than what appears in the text.\n\n")
    suffix = f"\n\nQuestion: {question_text}\nAnswer: {answer}"
    hay_target = target_tokens - _est_tokens(prefix, tok) - _est_tokens(suffix, tok) - _est_tokens(needle_text, tok) - 20
    if hay_target < 200: hay_target = 200
    hay = _pad_to(_filler_text(max(hay_target // 20, 20), rng), hay_target, tok, rng)
    pos = rng.uniform(0.1, 0.9)
    return prefix + _insert_at(hay, needle_text, pos, rng) + suffix

TASK_GEN = {"passkey": gen_passkey, "vartrack": gen_vartrack, "aggregate": gen_aggregate,
            "multihop": gen_multihop, "nolima": gen_nolima}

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

    tasks = ["passkey","vartrack","aggregate","multihop","nolima"] if args.task == "all" else [args.task]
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
