#!/usr/bin/env python3
"""stage3_p4_aug.py -- P4 direction 2: Rendering-diverse augmented SFT.

PRE-REGISTERED (2026-12-07, before running):
  Hypothesis: P0's high variance (±11.32%, runs=65.83%/85%/65%) stems partly
  from overfitting to a single rendering style.  Training on augmented data
  with diverse rendering (7 color palettes, 4 grid colors, 4 bg colors, 5 fig
  sizes, 4 DPIs, 5 line widths) should reduce variance and/or improve mean.

  Arms:
    A = P0 (original SFT, sft_p0_adapter, 5003 CoT records, single style)
        -> 71.94% +/- 11.32% (3 run)
    B = P4-aug (augmented SFT, sft_p4_aug_adapter, 5003 augmented CoT records)
        -> THIS RUN
  Same model (Qwen3.5-2B), same LoRA r=16 alpha=32, same lr=1e-4, same epochs=2,
  same eval (3 run, bench.jsonl, check.py, sequential 1-worker 300s).
  Only difference = training data rendering diversity.
  Judge: McNemar per-question (run1) p<0.05 AND delta>0 => P4-aug wins.
  Also report variance comparison (std across 3 runs).
  cheat_rate=0 by construction (augmented seeds 999 != eval seed 42).

Usage:
  PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
  $PY stage3_p4_aug.py --stage prep      # add CoT to augmented data
  $PY stage3_p4_aug.py --stage sft        # train augmented adapter
  $PY stage3_p4_aug.py --stage eval        # eval (3 run)
"""
import argparse, json, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import stage3_p0_sft as p0

AUG_DIR = os.path.join(ROOT, "augmented_sft_data")
AUG_JSONL = os.path.join(AUG_DIR, "sft_augmented.jsonl")
AUG_COT_JSONL = os.path.join(AUG_DIR, "sft_augmented_cot.jsonl")

ADAPTER_DIR = os.path.join(ROOT, "sft_p4_aug_adapter")
p0.ADAPTER_DIR = ADAPTER_DIR
p0.SUMMARY_PATH = os.path.join(ROOT, "sft_p4_aug_3run_summary.json")
p0.PERTASK_PATH = os.path.join(ROOT, "sft_p4_aug_3run_pertask.json")
p0.COMPARISON_PATH = os.path.join(ROOT, "sft_p4_aug_vs_baseline_comparison.json")
p0.RUN_PREFIX = "sft_p4_aug"
p0.TRAIN_JSONL = AUG_COT_JSONL


def prep_cot():
    """Add CoT reasoning to each augmented item."""
    if not os.path.exists(AUG_JSONL):
        print("[prep] ERROR: %s not found. Run gen_augmented.py first." % AUG_JSONL)
        sys.exit(1)
    with open(AUG_JSONL) as f:
        items = [json.loads(line) for line in f if line.strip()]
    print("[prep] loaded %d augmented items" % len(items))
    n_cot = 0
    with open(AUG_COT_JSONL, "w") as f:
        for it in items:
            it["cot"] = p0.make_cot(it)
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
            n_cot += 1
    print("[prep] wrote %d CoT-augmented records to %s" % (n_cot, AUG_COT_JSONL))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["prep", "sft", "eval"])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--port", type=int, default=30008)
    ap.add_argument("--n-runs", type=int, default=3)
    ap.add_argument("--gpu", type=int, default=6)
    args = ap.parse_args()

    if args.stage == "prep":
        prep_cot()
    elif args.stage == "sft":
        if not os.path.exists(AUG_COT_JSONL):
            print("[sft] CoT data not found, running prep first...")
            prep_cot()
        p0.stage_sft(seed=args.seed, epochs=args.epochs, lr=args.lr,
                     rank=args.rank, alpha=args.alpha, max_steps=None)
    elif args.stage == "eval":
        p0.stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)


if __name__ == "__main__":
    main()
