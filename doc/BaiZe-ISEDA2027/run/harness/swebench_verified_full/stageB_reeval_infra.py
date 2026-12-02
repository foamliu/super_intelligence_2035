#!/usr/bin/env python3
"""Stage B: Re-eval infra_or_quota cases across r1/r2/r3 x 8 harnesses."""
from __future__ import annotations
import json, os, subprocess, sys, time, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT_DIR = HERE / "reports"
EVAL_LOG_ROOT = HERE / "logs" / "evaluation"
ENRICHED = HERE / "enriched_500.json"
TIMEOUT_EVAL = 1800
HARNESSES = ["cline-patched","claude-code","codex","deepseek-harness","hermes","opencode","pi","zhulong"]
DISPLAY = {"cline-patched": "cline"}
MODEL_SUFFIX = "doubao-seed-2.0-pro-cloud"
RUN_MAP = {
    "run1": {"pred_subdir": "predictions_doubao_pro_run1", "prefix": "verified_full_run1"},
    "run2": {"pred_subdir": "predictions_doubao_pro_run2", "prefix": "verified_full_run2"},
    "run3": {"pred_subdir": "predictions_doubao_pro_run3", "prefix": "verified_full_run3"},
}
LOGFILE = HERE / "stageB_reeval.log"

def log(msg):
    line = f"[stageB {time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(LOGFILE, "a") as f:
        f.write(line + "\n")

def disp(h):
    return DISPLAY.get(h, h)

def parse_reports(run_id, eval_ids, harness):
    """Parse swebench v2 results.json at run_id root level.
    Falls back to per-instance report.json (legacy) if results.json missing.
    Returns: True=resolved, False=failed(ability), None=infra(stays infra)."""
    results = {}
    rf = EVAL_LOG_ROOT / run_id / "results.json"
    if rf.exists():
        data = json.loads(rf.read_text())
        resolved_set = set(data.get("resolved_ids", []))
        unresolved_set = set(data.get("unresolved_ids", []))
        for iid in eval_ids:
            if iid in resolved_set:
                results[iid] = True
            elif iid in unresolved_set:
                results[iid] = False
            else:
                # infra_failure / ambiguous / error / tests_timed_out → stays infra
                results[iid] = None
        return results
    # Legacy fallback: per-instance report.json
    model = f"{disp(harness)}-{MODEL_SUFFIX}"
    for iid in eval_ids:
        rj = EVAL_LOG_ROOT / run_id / model / iid / "report.json"
        if not rj.exists():
            cands = list((EVAL_LOG_ROOT / run_id).glob(f"*/{iid}/report.json"))
            rj = cands[0] if cands else None
        if rj is None or not rj.exists():
            results[iid] = None
            continue
        try:
            rep = json.loads(rj.read_text())
            inst_rep = rep.get(iid, rep) if isinstance(rep, dict) else {}
            results[iid] = inst_rep.get("resolved", False)
        except Exception as e:
            results[iid] = f"ERR({e})"
    return results

def reeval_one(run, harness, infra_cases):
    cfg = RUN_MAP[run]
    merged = HERE / cfg["pred_subdir"] / f"predictions_{harness}.json"
    if not merged.exists():
        log(f"  {harness} {run}: merged predictions not found, SKIP")
        return False
    preds = {p["instance_id"]: p for p in json.loads(merged.read_text())}
    eval_ids = [c for c in infra_cases if c in preds and preds[c].get("model_patch","").strip()]
    skipped = [c for c in infra_cases if c not in eval_ids]
    if not eval_ids:
        log(f"  {harness} {run}: no patch-bearing infra cases")
        return False
    sb_run_id = f"{cfg['prefix']}_{harness}_sb"
    mw = int(os.environ.get("EVAL_MAX_WORKERS", "4"))
    cmd = (f"python3 -m swebench.harness.run_evaluation "
           f"--predictions_path {merged} --dataset_name {ENRICHED} --split test "
           f"--instance_ids {' '.join(eval_ids)} --max_workers {mw} "
           f"--run_id {sb_run_id} --timeout {TIMEOUT_EVAL}")
    log(f"  {harness} {run}: re-eval {len(eval_ids)} infra (run_id={sb_run_id}, w={mw})")
    EVAL_LOG_ROOT.mkdir(parents=True, exist_ok=True)
    rf_check = EVAL_LOG_ROOT / sb_run_id / "results.json"
    if rf_check.exists():
        log(f"  {harness} {run}: SKIP eval (results.json exists, re-parsing only)")
    else:
        logf = HERE / "logs" / f"eval_{sb_run_id}.log"
        try:
            proc = subprocess.run(["sg","docker","-c",cmd], cwd=str(HERE),
                capture_output=True, text=True, timeout=TIMEOUT_EVAL*len(eval_ids)+600)
            logf.write_text(proc.stdout + "\n[stderr]\n" + proc.stderr)
            log(f"  {harness} {run}: eval rc={proc.returncode}")
        except subprocess.TimeoutExpired:
            logf.write_text("[TIMEOUT]")
            log(f"  {harness} {run}: eval TIMEOUT")
    new_results = parse_reports(sb_run_id, eval_ids, harness)
    evf = REPORT_DIR / f"eval_doubao_pro_{harness}_{run}.json"
    backup = evf.with_suffix(".json.pre_stageB")
    if not backup.exists():
        shutil.copy2(evf, backup)
        log(f"  {harness} {run}: backed up -> {backup.name}")
    ev = json.loads(evf.read_text())
    old_r, old_f, old_i = set(ev["resolved"]), set(ev["failed"]), list(ev["infra_or_quota"])
    nr, nf, si = [], [], []
    for iid in old_i:
        if iid in eval_ids:
            res = new_results.get(iid)
            if res is True: nr.append(iid)
            elif res is False: nf.append(iid)
            else: si.append(iid)
        elif iid in skipped: nf.append(iid)
        else: si.append(iid)
    ev["resolved"] = sorted(old_r | set(nr))
    ev["failed"] = sorted(old_f | set(nf))
    ev["infra_or_quota"] = sorted(si)
    ev["n"] = len(ev["resolved"]) + len(ev["failed"]) + len(ev["infra_or_quota"])
    evf.write_text(json.dumps(ev, indent=2))
    log(f"  {harness} {run}: UPDATED r={len(ev['resolved'])} f={len(ev['failed'])} "
        f"infra={len(ev['infra_or_quota'])} (was r={len(old_r)} f={len(old_f)} infra={len(old_i)})")
    return True

def regen_3run():
    gen = HERE.parent / "gen_report_doubao_pro_8way_3run.py"
    if gen.exists():
        log("Regenerating 3-run report...")
        subprocess.run(["python3", str(gen)], cwd=str(HERE))
        log("3-run report regenerated.")

def main():
    log("=== Stage B: Re-eval infra cases START ===")
    total = 0
    for run in ["run1","run2","run3"]:
        for h in HARNESSES:
            evf = REPORT_DIR / f"eval_doubao_pro_{h}_{run}.json"
            if not evf.exists(): continue
            ev = json.loads(evf.read_text())
            infra = ev.get("infra_or_quota", [])
            if not infra: continue
            log(f"--- {h} {run}: {len(infra)} infra cases ---")
            total += len(infra)
            reeval_one(run, h, infra)
            runaway = subprocess.run(["bash","-c",
                "ps -eo pid=,pcpu=,args= | grep -E 'swebench.harness.run_evaluation|containerd-shim' | grep -v grep | awk '$2 > 8000 {print $1}'"],
                capture_output=True, text=True).stdout.strip()
            if runaway:
                log(f"  KILL runaway CPU>8000%: {runaway}")
                for pid in runaway.split():
                    subprocess.run(["kill","-9",pid], capture_output=True)
    log(f"\n=== Stage B done: {total} cases re-evaled ===")
    regen_3run()
    log("=== Stage B COMPLETE ===")

if __name__ == "__main__":
    main()
