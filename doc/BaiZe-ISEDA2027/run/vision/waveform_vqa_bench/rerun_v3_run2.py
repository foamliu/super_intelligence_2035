#!/usr/bin/env python3
"""Re-run only run 2 of V3 eval (run 2 files were overwritten by a previous loop iteration)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from run_eval_v2 import run_once, load_bench, ROOT

items = load_bench(os.path.join(ROOT, "bench_v3.jsonl"))
print(f"Loaded {len(items)} items from bench_v3.jsonl")
summary, scored = run_once(
    run_id=2, items=items,
    server="http://127.0.0.1:30017",
    bench_path=os.path.join(ROOT, "bench_v3.jsonl"),
    out_prefix="p13_v3_full",
    seed=42, n_workers=8,
)
print(f"Run 2 (rerun): acc={summary['accuracy']} ({summary['n_correct']}/{summary['n']})")
