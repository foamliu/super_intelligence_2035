#!/usr/bin/env python3
"""
SWE-bench Verified Mini (50) predict + eval for DS-V4.1 1-bit via llama-server.

Dataset: official SWE-bench Verified Mini (MariusHobbhahn/swe-bench-verified-mini,
  50 instances from django+sphinx repos, k-means+LP selected; verified identical
  to HF dataset instance_id set).

Flow per instance:
  1. Clone/checkout repo at base_commit in a workdir
  2. Run cline (pointed at local llama-server :8188) to explore & fix
  3. Capture git diff as model_patch
  4. Run swebench Docker eval to check resolved
  5. Record resolved / time / failure reason

Usage:
  python3 swebench_mini_predict_eval.py --max-instances 50 --workers 2
  python3 swebench_mini_predict_eval.py --eval-only  # skip predict, just eval existing patches
"""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
MINI_JSON = HERE / "swebench_mini_50.json"
PRED_DIR = HERE / "predictions"
EVAL_DIR = HERE / "eval_results"
WORKDIR_BASE = Path("/dev/shm/swebench_dsv41_workdirs")
CLINE_DATA_DIR = "/tmp/cline_dsv41_data"
CLINE_BIN = shutil.which("cline") or os.path.expanduser("~/.bun/bin/cline")
SERVER_URL = os.environ.get("DSV41_SERVER", "http://127.0.0.1:8188/v1")
MODEL_NAME = "dsv41"
DUMMY_KEY = "dummy-key-for-local"
TIMEOUT_CLINE = int(os.environ.get("CLINE_TIMEOUT", "1800"))
PROXY = "http://172.19.92.25:13128"

_repo_cache: dict[str, Path] = {}
_repo_locks: dict[str, __import__("threading").Lock] = {}
_locks_guard = __import__("threading").Lock()


def log(msg: str):
    print(f"[swebench-mini {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def get_repo_lock(repo: str):
    import threading
    with _locks_guard:
        if repo not in _repo_locks:
            _repo_locks[repo] = threading.Lock()
        return _repo_locks[repo]


def clone_or_cache_repo(repo: str, base_commit: str) -> Path:
    """Clone repo (shallow-ish) and return path. Cached per repo."""
    if repo in _repo_cache:
        return _repo_cache[repo]
    repo_dir = WORKDIR_BASE / repo.replace("/", "_")
    if not repo_dir.exists():
        repo_dir.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://github.com/{repo}.git"
        log(f"  cloning {repo} from {url} ...")
        env = {**os.environ, "https_proxy": PROXY, "http_proxy": PROXY}
        # partial clone to save space/time
        r = subprocess.run(
            ["git", "clone", "--filter=blob:none", url, str(repo_dir)],
            capture_output=True, text=True, timeout=600, env=env)
        if r.returncode != 0:
            log(f"  CLONE FAILED: {r.stderr[-300:]}")
            raise RuntimeError(f"clone failed: {repo}")
    _repo_cache[repo] = repo_dir
    return repo_dir


def setup_workdir(repo: str, base_commit: str, instance_id: str) -> Path:
    """Create a per-instance workdir from the cached repo."""
    repo_dir = clone_or_cache_repo(repo, base_commit)
    workdir = WORKDIR_BASE / instance_id.replace("/", "_")
    if workdir.exists():
        shutil.rmtree(workdir, ignore_errors=True)
    # copy the repo (not a full clone — just worktree-style copy)
    subprocess.run(["git", "clone", "--shared", str(repo_dir), str(workdir)],
                   capture_output=True, text=True, timeout=120)
    # fetch the specific commit if needed
    env = {**os.environ, "https_proxy": PROXY, "http_proxy": PROXY}
    subprocess.run(["git", "fetch", "--depth=1", "origin", base_commit],
                   cwd=workdir, capture_output=True, text=True, timeout=300, env=env)
    subprocess.run(["git", "checkout", base_commit], cwd=workdir,
                   capture_output=True, text=True, timeout=60)
    subprocess.run(["git", "clean", "-fdq"], cwd=workdir,
                   capture_output=True, text=True, timeout=60)
    return workdir


def run_cline(instance: dict, workdir: Path, timeout: int) -> dict:
    """Run cline on the instance. Returns {patch, rc, wall, stdout_tail, stderr_tail}."""
    # Ensure cline data dir config points to our server
    gs_dir = Path(CLINE_DATA_DIR)
    gs_dir.mkdir(parents=True, exist_ok=True)
    (gs_dir / "settings").mkdir(parents=True, exist_ok=True)
    gs_path = gs_dir / "globalState.json"
    gs = json.loads(gs_path.read_text()) if gs_path.exists() else {}
    gs["openAiBaseUrl"] = SERVER_URL
    gs["openAiApiKey"] = DUMMY_KEY
    gs["actModeOpenAiModelId"] = MODEL_NAME
    gs["planModeOpenAiModelId"] = MODEL_NAME
    gs_path.write_text(json.dumps(gs, indent=2))
    pv_path = gs_dir / "settings" / "providers.json"
    pv = json.loads(pv_path.read_text()) if pv_path.exists() else {"version": 1, "providers": {}}
    prov_name = "openai-compatible"
    pv.setdefault("providers", {})[prov_name] = {
        "settings": {"provider": prov_name, "apiKey": DUMMY_KEY,
                      "model": MODEL_NAME, "baseUrl": SERVER_URL},
        "updatedAt": time.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
        "tokenSource": "manual"}
    pv["lastUsedProvider"] = prov_name
    pv_path.write_text(json.dumps(pv, indent=2))

    cmd = [CLINE_BIN, "-c", str(workdir), "--data-dir", CLINE_DATA_DIR,
           "-P", prov_name, "-m", MODEL_NAME, "-k", DUMMY_KEY,
           "--auto-approve", "true",
           "--compaction", "basic",
           "--thinking", "low",
           "--json", instance["problem_statement"]]
    env = {**os.environ,
           "OPENAI_API_KEY": DUMMY_KEY,
           "OPENAI_BASE_URL": SERVER_URL,
           "no_proxy": "127.0.0.1,localhost",
           "NO_PROXY": "127.0.0.1,localhost"}
    # remove proxy env so cline talks directly to local server
    for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY"):
        env.pop(k, None)

    t0 = time.time()
    try:
        r = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True,
                           timeout=timeout, env=env)
        wall = time.time() - t0
        patch = git_patch(workdir)
        return {"patch": patch, "rc": r.returncode, "wall": round(wall, 1),
                "timed_out": False,
                "stdout_tail": r.stdout[-400:] if r.stdout else "",
                "stderr_tail": r.stderr[-400:] if r.stderr else ""}
    except subprocess.TimeoutExpired as e:
        wall = time.time() - t0
        patch = git_patch(workdir)
        return {"patch": patch, "rc": -1, "wall": round(wall, 1),
                "timed_out": True,
                "stdout_tail": (e.stdout or b"")[-400:].decode("utf-8", "replace") if isinstance(e.stdout, bytes) else str(e.stdout or "")[-400:],
                "stderr_tail": (e.stderr or b"")[-400:].decode("utf-8", "replace") if isinstance(e.stderr, bytes) else str(e.stderr or "")[-400:]}


def git_patch(workdir: Path) -> str:
    r = subprocess.run(["git", "diff"], cwd=workdir,
                       capture_output=True, text=True, timeout=30)
    return r.stdout


def run_swebench_eval(instance: dict, pred_path: str) -> dict:
    """Run swebench Docker eval on a single instance (swebench 5.0.2 API)."""
    instance_id = instance["instance_id"]
    run_id = f"dsv41_{instance_id.replace('/', '_')}"
    report_dir = str(EVAL_DIR / "reports")
    Path(report_dir).mkdir(parents=True, exist_ok=True)
    dataset_path = str(MINI_JSON)
    model_name_safe = "DSV41-1bit-IQ1_S"
    log(f"  eval {instance_id} ...")
    cmd = ["python3", "-m", "swebench.harness.run_evaluation",
           "-d", dataset_path,
           "-s", "test",
           "-i", instance_id,
           "-p", pred_path,
           "-id", run_id,
           "--max_workers", "1",
           "-t", "900",
           "--report_dir", report_dir]
    env = {**os.environ}
    for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY"):
        env.pop(k, None)
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=1200, env=env)
        report_file = Path(report_dir) / f"{model_name_safe}.{run_id}.json"
        resolved = False
        if report_file.exists():
            report = json.loads(report_file.read_text())
            resolved = instance_id in report.get("resolved_ids", [])
        else:
            for line in r.stdout.split("\n"):
                if "resolved" in line.lower() and instance_id in line:
                    resolved = "true" in line.lower() or "1" in line
        return {"resolved": resolved, "rc": r.returncode,
                "stdout_tail": r.stdout[-500:], "stderr_tail": r.stderr[-500:]}
    except subprocess.TimeoutExpired:
        return {"resolved": False, "rc": -1, "error": "eval timeout"}
    except Exception as e:
        return {"resolved": False, "rc": -1, "error": str(e)}


def process_instance(instance: dict, idx: int, total: int) -> dict:
    """Process a single SWE-bench instance: predict + eval."""
    instance_id = instance["instance_id"]
    repo = instance["repo"]
    base_commit = instance["base_commit"]
    log(f"[{idx+1}/{total}] {instance_id} (repo={repo})")

    result = {"instance_id": instance_id, "repo": repo,
              "base_commit": base_commit,
              "start_time": time.strftime("%Y-%m-%d %H:%M:%S")}

    # Predict phase
    lock = get_repo_lock(repo)
    try:
        with lock:
            workdir = setup_workdir(repo, base_commit, instance_id)
    except Exception as e:
        result["status"] = "infra"
        result["error"] = f"setup failed: {e}"
        result["resolved"] = False
        log(f"  SETUP FAILED: {e}")
        return result

    pred = run_cline(instance, workdir, TIMEOUT_CLINE)
    result["predict_wall_s"] = pred["wall"]
    result["predict_rc"] = pred["rc"]
    result["predict_timed_out"] = pred["timed_out"]
    result["patch_bytes"] = len(pred["patch"])
    result["stdout_tail"] = pred["stdout_tail"][:200]
    result["stderr_tail"] = pred["stderr_tail"][:200]

    # Save prediction
    PRED_DIR.mkdir(parents=True, exist_ok=True)
    pred_file = PRED_DIR / f"{instance_id}_pred.json"
    pred_data = [{"instance_id": instance_id,
                  "model_name_or_path": "DSV41-1bit-IQ1_S",
                  "model_patch": pred["patch"]}]
    pred_file.write_text(json.dumps(pred_data, indent=2))

    # Cleanup workdir
    shutil.rmtree(workdir, ignore_errors=True)

    if not pred["patch"].strip():
        result["status"] = "no_patch"
        result["resolved"] = False
        result["failure_reason"] = "empty patch"
        log(f"  NO PATCH (wall={pred['wall']}s rc={pred['rc']})")
        return result

    # Eval phase
    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    eval_result = run_swebench_eval(instance, str(pred_file))
    result["resolved"] = eval_result["resolved"]
    result["eval_rc"] = eval_result.get("rc", -1)
    result["status"] = "resolved" if eval_result["resolved"] else "failed"
    if "error" in eval_result:
        result["failure_reason"] = eval_result["error"]
    elif not eval_result["resolved"]:
        result["failure_reason"] = "tests failed"

    log(f"  {'RESOLVED' if eval_result['resolved'] else 'FAILED'} (wall={pred['wall']}s patch={len(pred['patch'])}B)")
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-instances", type=int, default=50)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--eval-only", action="store_true")
    ap.add_argument("--start", type=int, default=0)
    args = ap.parse_args()

    instances = json.loads(MINI_JSON.read_text())
    if args.start > 0:
        instances = instances[args.start:]
    if args.max_instances < len(instances):
        instances = instances[:args.max_instances]

    log(f"Processing {len(instances)} instances with {args.workers} workers")
    log(f"Server: {SERVER_URL}")
    log(f"Cline: {CLINE_BIN}")
    log(f"Data dir: {CLINE_DATA_DIR}")

    results = []
    if args.workers == 1:
        for i, inst in enumerate(instances):
            r = process_instance(inst, i, len(instances))
            results.append(r)
            # save intermediate
            (HERE / "swebench_mini_results.json").write_text(
                json.dumps(results, indent=2, ensure_ascii=False))
    else:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = {pool.submit(process_instance, inst, i, len(instances)): inst
                       for i, inst in enumerate(instances)}
            for fut in as_completed(futures):
                try:
                    r = fut.result()
                    results.append(r)
                except Exception as e:
                    inst = futures[fut]
                    results.append({"instance_id": inst["instance_id"],
                                    "status": "error", "resolved": False,
                                    "error": str(e)})
                (HERE / "swebench_mini_results.json").write_text(
                    json.dumps(results, indent=2, ensure_ascii=False))

    # Summary
    resolved = sum(1 for r in results if r.get("resolved"))
    total = len(results)
    no_patch = sum(1 for r in results if r.get("status") == "no_patch")
    infra = sum(1 for r in results if r.get("status") in ("infra", "error"))
    log(f"\n{'='*60}")
    log(f"SUMMARY: {resolved}/{total} resolved ({resolved/total*100:.1f}%)")
    log(f"  no_patch={no_patch} infra={infra} failed={total-resolved-no_patch-infra}")

    summary = {"model": "DeepSeek-V4.1-Flash-1214-UD-IQ1_S",
               "dataset": "SWE-bench Verified Mini (official 50, MariusHobbhahn/swe-bench-verified-mini)",
               "resolved": resolved, "total": total,
               "resolved_pct": resolved / total * 100 if total else 0,
               "no_patch": no_patch, "infra": infra,
               "results": results}
    (HERE / "swebench_mini_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False))
    log(f"Saved → swebench_mini_summary.json")


if __name__ == "__main__":
    sys.exit(main() or 0)
