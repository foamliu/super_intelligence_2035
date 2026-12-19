#!/usr/bin/env python3
"""SWE-bench Verified Mini (50 cases) for DSV41 1-bit via llama-server.

Self-contained: creates per-instance cline data dirs, clones repos,
runs cline, captures patches, then runs swebench eval.
"""
from __future__ import annotations
import json, os, shutil, subprocess, sys, time, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
HARNESS = HERE.parent.parent / "harness"
ENRICHED = HARNESS / "swebench_verified_full" / "enriched_500.json"
IDS_FILE = HARNESS / "swebench_verified_full" / "verified_500_ids.txt"
RUN_SINGLE = HARNESS / "run_single.py"
INSTANCE_DIR = HERE / "instances"
PRED_DIR = HERE / "predictions"
WORKDIRS = Path("/dev/shm/harness_dsv41_mini/workdirs")
DATA_DIRS = Path("/tmp/cline_dsv41_data")
TEMPLATE_DATA = Path("/tmp/cline_dsv41_test")
PROXY = "http://172.19.92.25:13128"
SERVER_PORT = "8188"
MODEL = "dsv41"
N_INSTANCES = 50
N_WORKERS = 4
TIMEOUT_RUN = 900

_repo_locks: dict[str, threading.Lock] = {}
_repo_locks_guard = threading.Lock()

def _get_repo_lock(repo: str) -> threading.Lock:
    with _repo_locks_guard:
        if repo not in _repo_locks:
            _repo_locks[repo] = threading.Lock()
        return _repo_locks[repo]

def log(msg: str):
    print(f"[sweb-mini {time.strftime('%H:%M:%S')}] {msg}", flush=True)

def load_instances() -> tuple[list[str], dict[str, dict]]:
    ids = IDS_FILE.read_text().split()[:N_INSTANCES]
    rows = json.loads(ENRICHED.read_text())
    insts = {r["instance_id"]: r for r in rows}
    return ids, insts

def ensure_instance_json(iid: str, inst: dict):
    f = INSTANCE_DIR / f"{iid}.json"
    if f.exists() and f.stat().st_size > 30:
        return
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    minimal = {
        "instance_id": inst["instance_id"],
        "repo": inst["repo"],
        "base_commit": inst["base_commit"],
        "problem_statement": inst["problem_statement"],
    }
    f.write_text(json.dumps(minimal, ensure_ascii=False))

def run(cmd, cwd=None, timeout=300, with_proxy=True, extra_env=None):
    e = os.environ.copy()
    if with_proxy:
        e.setdefault("https_proxy", PROXY)
        e.setdefault("http_proxy", PROXY)
        e["no_proxy"] = "127.0.0.1,localhost"
    else:
        for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY"):
            e.pop(k, None)
        e["no_proxy"] = "*"
    if extra_env:
        e.update(extra_env)
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                       timeout=timeout, env=e)
    return p.stdout, p.stderr, p.returncode

def git_clone_or_fetch(repo: str, base_commit: str, workdir: Path) -> tuple[bool, str]:
    url = f"https://github.com/{repo}.git"
    if (workdir / ".git").exists():
        for lock in (workdir / ".git").glob("*.lock"):
            try: lock.unlink()
            except OSError: pass
        _, _, rc_chk = run(["git", "cat-file", "-e", f"{base_commit}^{{commit}}"],
                           workdir, timeout=30, with_proxy=False)
        if rc_chk != 0:
            run(["git", "fetch", "--depth=1", "origin", base_commit],
                workdir, timeout=1800)
        _, _, rc2 = run(["git", "checkout", "-f", base_commit], workdir, timeout=120)
        return rc2 == 0, "existing workdir updated"
    workdir.mkdir(parents=True, exist_ok=True)
    run(["git", "init", "-q"], workdir, timeout=30, with_proxy=False)
    run(["git", "remote", "add", "origin", url], workdir, timeout=30, with_proxy=False)
    _, _, rc = run(["git", "fetch", "--depth=1", "origin", base_commit],
                   workdir, timeout=1800)
    _, _, rc = run(["git", "checkout", "-f", base_commit], workdir, timeout=120)
    return rc == 0, "init+shallow fetch"

def seed_data_dir(data_dir: Path):
    """Copy template cline data dir for per-instance isolation."""
    if (data_dir / "globalState.json").exists():
        return
    data_dir.mkdir(parents=True, exist_ok=True)
    for name in ("globalState.json",):
        src = TEMPLATE_DATA / name
        if src.exists():
            shutil.copy2(src, data_dir / name)
    src_settings = TEMPLATE_DATA / "settings"
    if src_settings.exists():
        dst_settings = data_dir / "settings"
        if not dst_settings.exists():
            shutil.copytree(src_settings, dst_settings)

def predict_one(iid: str, inst: dict) -> dict:
    repo = inst["repo"]
    bc = inst["base_commit"]
    workdir = WORKDIRS / repo.replace("/", "_")
    data_dir = DATA_DIRS / f"cline__{iid}"
    seed_data_dir(data_dir)
    ensure_instance_json(iid, inst)

    try:
        with _get_repo_lock(repo):
            ok, msg = git_clone_or_fetch(repo, bc, workdir)
    except subprocess.TimeoutExpired:
        return {"instance_id": iid, "blocked": "git-fetch-timeout",
                "classification": "infra", "model_patch_len": 0}
    if not ok:
        return {"instance_id": iid, "blocked": msg,
                "classification": "blocked", "model_patch_len": 0}

    inst_json = INSTANCE_DIR / f"{iid}.json"
    pred_out = PRED_DIR / f"cline__{iid}.json"
    PRED_DIR.mkdir(parents=True, exist_ok=True)

    cmd = [sys.executable, str(RUN_SINGLE), "--harness", "cline-patched",
           "--instance-json", str(inst_json), "--workdir", str(workdir),
           "--base-commit", bc, "--timeout", str(TIMEOUT_RUN),
           "--out-predictions", str(pred_out),
           "--model-name", f"cline-dsv41-1bit"]
    extra_env = {
        "CLINE_DATA_DIR": str(data_dir),
        "GW_PROXY_PORT": SERVER_PORT,
        "HARNESS_MODEL": MODEL,
    }
    t0 = time.time()
    try:
        out, err, rc = run(cmd, workdir, timeout=TIMEOUT_RUN + 120,
                           with_proxy=False, extra_env=extra_env)
    except subprocess.TimeoutExpired:
        out, err, rc = f"[TIMEOUT after {TIMEOUT_RUN+120}s]", "", -1
    wall = time.time() - t0

    patch_len = 0
    if pred_out.exists():
        try:
            preds = json.loads(pred_out.read_text())
            if preds:
                patch_len = len(preds[0].get("model_patch", ""))
        except Exception:
            pass

    log(f"  {iid}: rc={rc} patch={patch_len}B wall={wall:.0f}s")
    if rc != 0 and patch_len == 0:
        tail = (out + err)[-200:] if (out or err) else ""
        log(f"    tail: {tail}")

    return {"instance_id": iid, "rc": rc, "wall_s": round(wall, 1),
            "model_patch_len": patch_len, "classification": "done" if patch_len > 0 else "no-patch"}

def merge_predictions(ids: list[str]) -> Path:
    merged = PRED_DIR / "predictions_cline-patched.json"
    all_preds = []
    for iid in ids:
        f = PRED_DIR / f"cline__{iid}.json"
        if f.exists():
            try:
                preds = json.loads(f.read_text())
                all_preds.extend(preds)
            except Exception:
                pass
    merged.write_text(json.dumps(all_preds, indent=2))
    log(f"merged {len(all_preds)} predictions -> {merged}")
    return merged

def run_eval(merged: Path, ids: list[str]):
    eval_ids = []
    preds = json.loads(merged.read_text())
    pred_map = {p["instance_id"]: p for p in preds}
    eval_ids = [i for i in ids if i in pred_map and pred_map[i].get("model_patch", "")]
    if not eval_ids:
        log("no patches to eval")
        return {"error": "no patches"}

    run_id = "dsv41_mini_cline-patched"
    cmd = (f"python3 -m swebench.harness.run_evaluation "
           f"--predictions_path {merged} --dataset_name {ENRICHED} --split test "
           f"--instance_ids {' '.join(eval_ids)} --max_workers 4 "
           f"--run_id {run_id} --timeout 1800")
    log(f"EVAL: {len(eval_ids)} instances")
    proc = subprocess.run(["sg", "docker", "-c", cmd],
                          capture_output=True, text=True, timeout=1800 * len(eval_ids) + 600)
    log_path = HERE / f"eval_{run_id}.log"
    log_path.write_text(proc.stdout + "\n[stderr]\n" + proc.stderr)
    log(f"eval finished rc={proc.returncode}; log -> {log_path}")

    resolved = []
    failed = []
    eval_log_root = HARNESS / "swebench_verified_full" / "logs" / "evaluation"
    for iid in eval_ids:
        rj = eval_log_root / run_id / "cline-dsv41-1bit" / iid / "report.json"
        if not rj.exists():
            cands = list((eval_log_root / run_id).glob(f"*/{iid}/report.json"))
            rj = cands[0] if cands else None
        if rj and rj.exists():
            try:
                rep = json.loads(rj.read_text())
                inst_rep = rep.get(iid, rep) if isinstance(rep, dict) else {}
                if inst_rep.get("resolved", False):
                    resolved.append(iid)
                else:
                    failed.append(iid)
            except Exception:
                failed.append(iid)
        else:
            failed.append(iid)

    return {"resolved": resolved, "failed": failed, "n_eval": len(eval_ids)}

def main():
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    PRED_DIR.mkdir(parents=True, exist_ok=True)
    WORKDIRS.mkdir(parents=True, exist_ok=True)

    ids, insts = load_instances()
    log(f"SWE-bench Mini: {len(ids)} instances, {N_WORKERS} workers")

    results = []
    with ThreadPoolExecutor(max_workers=N_WORKERS) as ex:
        futs = {ex.submit(predict_one, iid, insts[iid]): iid for iid in ids}
        for fut in as_completed(futs):
            r = fut.result()
            results.append(r)
            done = len(results)
            patches = sum(1 for x in results if x["model_patch_len"] > 0)
            log(f"progress: {done}/{len(ids)} done, {patches} with patches")

    merged = merge_predictions(ids)
    eval_result = run_eval(merged, ids)

    summary = {
        "model": "DeepSeek-V4.1-Flash-1214-UD-IQ1_S",
        "n_instances": len(ids),
        "n_workers": N_WORKERS,
        "predict_results": results,
        "eval": eval_result,
        "resolved_count": len(eval_result.get("resolved", [])),
        "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
    }
    summary_path = HERE / "swebench_mini_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    log(f"summary -> {summary_path}")
    log(f"RESULT: resolved={len(eval_result.get('resolved',[]))} / {len(ids)}")

if __name__ == "__main__":
    main()
