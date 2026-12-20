#!/usr/bin/env python3
"""Qiming eval wrapper — runs swebench evaluation on Qiming predictions.

Mirrors run_verified_full.py phase_eval but for the Qiming arm (arm9).
Uses the same swebench harness, same docker eval, same report.json parsing.
"""
from __future__ import annotations
import argparse, json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SWB_DIR = HERE / "swebench_verified_full"
ENRICHED = SWB_DIR / "enriched_500.json"
EVAL_LOG_ROOT = SWB_DIR / "logs" / "evaluation"
REPORT_DIR = SWB_DIR / "reports"
TIMEOUT_EVAL = 1800
RUN_ID_PREFIX = "verified_full"
MODEL_NAME = "deepseek-v4-flash"


def log(msg: str):
    print(f"[qiming-eval {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def merge_predictions(pred_dir: Path) -> list[dict]:
    merged = []
    for f in sorted(pred_dir.glob("qiming__*.json")):
        try:
            preds = json.loads(f.read_text())
            if preds and isinstance(preds, list):
                merged.append(preds[0])
        except Exception:
            pass
    merged_file = pred_dir / "predictions_qiming.json"
    merged_file.write_text(json.dumps(merged, indent=2))
    log(f"merged {len(merged)} predictions -> {merged_file}")
    return merged


def parse_eval(run_id: str, all_ids: list[str]) -> dict:
    model = f"qiming-{MODEL_NAME}"
    summary = {"harness": "qiming", "harness_code": "qiming", "run_id": run_id,
               "n": len(all_ids), "resolved": [], "failed": [], "infra_or_quota": []}
    for iid in all_ids:
        rj = EVAL_LOG_ROOT / run_id / model / iid / "report.json"
        if not rj.exists():
            cands = list((EVAL_LOG_ROOT / run_id).glob(f"*/{iid}/report.json"))
            rj = cands[0] if cands else None
        if rj is None or not rj.exists():
            summary["failed"].append(iid)
            continue
        try:
            rep = json.loads(rj.read_text())
            inst_rep = rep.get(iid, rep) if isinstance(rep, dict) else {}
            resolved = inst_rep.get("resolved", False)
            (summary["resolved"] if resolved else summary["failed"]).append(iid)
        except Exception as e:
            summary["infra_or_quota"].append(f"{iid}({e})")
    out_file = REPORT_DIR / "eval_ablate_arm9_qiming.json"
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(summary, indent=2))
    log(f"resolved={len(summary['resolved'])} failed={len(summary['failed'])} "
        f"infra={len(summary['infra_or_quota'])}")
    return summary


def main():
    ap = argparse.ArgumentParser(description="Qiming eval wrapper")
    ap.add_argument("--ids-file", default=str(SWB_DIR / "ablation_set_200.txt"))
    ap.add_argument("--pred-dir", default=str(SWB_DIR / "predictions_ablate_arm9_qiming"))
    ap.add_argument("--max-workers", type=int, default=8)
    ap.add_argument("--timeout", type=int, default=TIMEOUT_EVAL)
    args = ap.parse_args()

    pred_dir = Path(args.pred_dir)
    if not pred_dir.exists():
        log(f"ERROR: pred dir not found: {pred_dir}")
        return 2

    merged = merge_predictions(pred_dir)
    if not merged:
        log("ERROR: no predictions found")
        return 2

    pred_ids = [p["instance_id"] for p in merged]
    ids = Path(args.ids_file).read_text().split()
    eval_ids = [i for i in ids if i in pred_ids]

    if not eval_ids:
        log("ERROR: no eval ids (intersection of predictions and ids-file is empty)")
        return 2

    run_id = f"{RUN_ID_PREFIX}_qiming"
    merged_file = pred_dir / "predictions_qiming.json"
    cmd = (f"python3 -m swebench.harness.run_evaluation "
           f"--predictions_path {merged_file} --dataset_name {ENRICHED} --split test "
           f"--instance_ids {' '.join(eval_ids)} --max_workers {args.max_workers} "
           f"--run_id {run_id} --timeout {args.timeout}")

    log(f"EVAL qiming on {len(eval_ids)} instances (workers={args.max_workers})")
    EVAL_LOG_ROOT.mkdir(parents=True, exist_ok=True)
    log_file = SWB_DIR / "logs" / f"eval_{run_id}.log"
    log_file.parent.mkdir(parents=True, exist_ok=True)

    try:
        proc = subprocess.run(["sg", "docker", "-c", cmd], cwd=str(SWB_DIR),
                              capture_output=True, text=True,
                              timeout=args.timeout * len(eval_ids) + 600)
        log_file.write_text(proc.stdout + "\n[stderr]\n" + proc.stderr)
        log(f"eval finished rc={proc.returncode}; log -> {log_file}")
    except subprocess.TimeoutExpired:
        log_file.write_text("[EVAL TIMEOUT]")
        log(f"eval TIMEOUT; log -> {log_file}")

    summary = parse_eval(run_id, ids)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
