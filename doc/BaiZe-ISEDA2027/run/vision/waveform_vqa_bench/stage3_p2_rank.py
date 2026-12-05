#!/usr/bin/env python3
"""P2 rank-sweep SFT launcher.

Pre-registered A/B (written to MEMORY before run):
  Arm A = P0  : r=16, alpha=32  -> sft_p0_adapter   (71.94% +/- 11.32%)
  Arm B = P2  : r=64, alpha=128 -> sft_p2_r64_adapter  (this run)

Both arms reuse the SAME training data (sft_train_data/sft_cot.jsonl, 5003
CoT records, seeds 999-1003 != eval seed 42 => cheat_rate=0 by construction),
SAME model (Qwen3.5-2B), SAME target_modules, SAME lr=1e-4, SAME epochs=2,
SAME eval protocol (3 run, bench.jsonl, check.py, sequential 1-worker 300s).
Only difference = LoRA rank/alpha.  Decision rule: McNemar paired test on
per-question pass/fail (run1), significant p<0.05 AND positive delta => P2
wins; otherwise negative result written as-is.

Usage:
  python stage3_p2_rank.py --stage sft            # train r=64 adapter
  python stage3_p2_rank.py --stage eval            # eval r=64 adapter (3 run)
"""
import argparse, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import stage3_p0_sft as p0

ADAPTER_DIR = os.path.join(ROOT, "sft_p2_r64_adapter")
p0.ADAPTER_DIR = ADAPTER_DIR
p0.SUMMARY_PATH = os.path.join(ROOT, "sft_p2_r64_3run_summary.json")
p0.PERTASK_PATH = os.path.join(ROOT, "sft_p2_r64_3run_pertask.json")
p0.COMPARISON_PATH = os.path.join(ROOT, "sft_p2_r64_vs_baseline_comparison.json")
p0.RUN_PREFIX = "sft_p2_r64"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["sft", "eval"])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--rank", type=int, default=64)
    ap.add_argument("--alpha", type=int, default=128)
    ap.add_argument("--port", type=int, default=30006)
    ap.add_argument("--n-runs", type=int, default=3)
    ap.add_argument("--gpu", type=int, default=6)
    args = ap.parse_args()

    if args.stage == "sft":
        p0.stage_sft(seed=args.seed, epochs=args.epochs, lr=args.lr,
                     rank=args.rank, alpha=args.alpha, max_steps=None)
    elif args.stage == "eval":
        p0.stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)


if __name__ == "__main__":
    main()
