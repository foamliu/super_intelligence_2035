#!/usr/bin/env python3
"""Qiming (启明) harness glue — drives Qiming CLI per SWE-bench Verified case.

Mirrors run_single.py / run_verified_full.py predict interface so the output
prediction JSON is schema-identical to the other 9 arms:
    [{"instance_id": ..., "model_name_or_path": ..., "model_patch": ..., "usage": ...}]

Key design:
  - Reuses existing git workdir setup (clone/fetch/checkout) from run_verified_full
  - Points Qiming at the gw_proxy (port 9100) with dummy key — dual-key failover + usage sidecar
  - QIMING_HOME is per-case temp dir (outside workdir → no diff pollution)
  - Patch capture: git add -N . && git diff HEAD (same as git_patch in run_harness.py)
  - Usage: from Qiming session meta.json (inputTokens/outputTokens)
  - Resume: skip cases with existing valid prediction (non-empty patch or ability-fail)

Usage:
  python3 run_qiming_predict.py --ids-file swebench_verified_full/ablation_set_200.txt \
      --out-dir swebench_verified_full/predictions_ablate_arm9_qiming \
      --timeout 1800
"""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys, time, glob
from pathlib import Path

HERE = Path(__file__).resolve().parent
SWB_DIR = HERE / "swebench_verified_full"
INSTANCE_DIR = SWB_DIR / "instances"
ENRICHED = SWB_DIR / "enriched_500.json"
WORKDIRS = Path(os.environ.get("QIMING_WORKDIRS", "/dev/shm/harness_verified_full_ablate_arm9_qiming/workdirs"))
# 2026-12-11 user令: qiming transcript/meta/log live under QIMING_HOME_ROOT and MUST be
# on NFS persistent disk (NOT /dev/shm) — the 10×100 run lost 99/100 qiming traces to
# /dev/shm reclamation + the old rmtree below. git workdir (WORKDIRS) stays on /dev/shm.
# 2026-12-11 user令 (trace 按 run_tag 隔离): default root carries a run-tag suffix so each
# experiment (doubao10x100 / doubao10x500 / ...) lands in its own directory. Pass
# --run-tag <tag> (or set QIMING_HOME_ROOT) to override; no run-tag → legacy untagged root.
QIMING_HOME_ROOT_DEFAULT = "/nas_inference/app.e0031982/harness_traces/qiming_arm9_sessions"
QIMING_HOME_ROOT = Path(os.environ.get("QIMING_HOME_ROOT", QIMING_HOME_ROOT_DEFAULT))
_qiming_candidates = [
    Path("/nas_train/app.e0031982/code/Qiming"),
    Path("/nas_train/app.e0031982/harness/Qiming"),
]
QIMING_REPO = next((p for p in _qiming_candidates if (p / "packages" / "cli" / "src" / "index.ts").exists()), _qiming_candidates[0])
BUN_BIN = os.path.expanduser("~/.bun/bin/bun")
PROXY = "http://172.19.92.25:13128"
GW_PROXY_PORT = os.environ.get("GW_PROXY_PORT", "9100")
DUMMY_KEY = "dummy-key-for-proxy"
MODEL_NAME = os.environ.get("HARNESS_MODEL", "deepseek-v4-flash")

PREDICTION_SCHEMA_VERSION = 1


def log(msg: str):
    print(f"[qiming {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def run(cmd, cwd=None, timeout=300, with_proxy=True, extra_env=None):
    e = os.environ.copy()
    if with_proxy:
        e.setdefault("https_proxy", PROXY)
        e.setdefault("http_proxy", PROXY)
        e.setdefault("no_proxy", "127.0.0.1,localhost")
    else:
        for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY",
                  "all_proxy", "ALL_PROXY"):
            e.pop(k, None)
        e["no_proxy"] = "*"
        e["NO_PROXY"] = "*"
    if extra_env:
        e.update(extra_env)
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                       errors="replace", timeout=timeout, env=e)
    return p.stdout, p.stderr, p.returncode


def git_clone_or_fetch(repo: str, base_commit: str, workdir: Path) -> tuple[bool, str]:
    url = f"https://github.com/{repo}.git"
    if (workdir / ".git").exists():
        for lock in (workdir / ".git").glob("*.lock"):
            try:
                lock.unlink()
            except OSError:
                pass
        _, _, rc_chk = run(["git", "cat-file", "-e", f"{base_commit}^{{commit}}"],
                           workdir, timeout=30, with_proxy=False)
        if rc_chk != 0:
            _, _, rc_f = run(["git", "fetch", "--depth=1", "origin", base_commit],
                             workdir, timeout=1800)
            if rc_f != 0:
                _, _, rc_co = run(["git", "checkout", "-f", base_commit],
                                  workdir, timeout=120)
                if rc_co == 0:
                    return True, "fetch errored but checkout succeeded (NFS race)"
                return False, "git fetch base_commit failed (shallow)"
        _, _, rc2 = run(["git", "checkout", "-f", base_commit], workdir, timeout=120)
        return rc2 == 0, "existing workdir updated"
    workdir.mkdir(parents=True, exist_ok=True)
    run(["git", "init", "-q"], workdir, timeout=30, with_proxy=False)
    run(["git", "remote", "add", "origin", url], workdir, timeout=30, with_proxy=False)
    _, _, rc = run(["git", "fetch", "--depth=1", "origin", base_commit],
                   workdir, timeout=1800)
    if rc != 0:
        _, _, rc_co = run(["git", "checkout", "-f", base_commit], workdir, timeout=120)
        if rc_co == 0:
            return True, "fetch errored but checkout succeeded (NFS race)"
        return False, "git fetch base_commit failed (shallow)"
    _, _, rc = run(["git", "checkout", "-f", base_commit], workdir, timeout=120)
    return rc == 0, "init+shallow fetch"


def reset_workdir(workdir: Path, base_commit: str):
    run(["git", "reset", "--hard", base_commit], workdir, timeout=120, with_proxy=False)
    run(["git", "clean", "-fdq"], workdir, timeout=120, with_proxy=False)


def git_patch(workdir: Path) -> str:
    qiming_cfg = workdir / "qiming.json"
    qiming_bak = workdir / ".qiming.json.bak"
    saved = None
    if qiming_cfg.exists():
        _tmp_dir = QIMING_HOME_ROOT.parent / "tmp"
        _tmp_dir.mkdir(parents=True, exist_ok=True)
        saved = _tmp_dir / f"qiming_cfg_{os.getpid()}.json"
        try:
            shutil.copy2(qiming_cfg, saved)
            qiming_cfg.unlink()
        except OSError:
            pass
    if qiming_bak.exists():
        try:
            qiming_bak.unlink()
        except OSError:
            pass
    run(["git", "add", "-N", "."], workdir, timeout=60, with_proxy=False)
    r = run(["git", "--no-pager", "diff", "HEAD", "--",
             ":(exclude)qiming.json", ":(exclude).qiming.json.bak"],
            workdir, timeout=120, with_proxy=False)
    if saved:
        try:
            shutil.copy2(saved, qiming_cfg)
            saved.unlink()
        except OSError:
            pass
    return r[0]


def write_qiming_config(workdir: Path):
    cfg = {
        "provider": "openai",
        "model": MODEL_NAME,
        "apiBase": f"http://127.0.0.1:{GW_PROXY_PORT}/v1",
        "apiKey": DUMMY_KEY,
        "maxOutputTokens": 32000,
        "maxTurns": 400,
        "bashTimeoutMs": 600000,
        "toolOutputMaxChars": 60000,
        "statusLine": True,
        "contextWindow": 1000000,
    }
    (workdir / "qiming.json").write_text(json.dumps(cfg, indent=2))


def find_latest_meta(qiming_home: Path) -> dict | None:
    if not qiming_home.exists():
        return None
    sessions = sorted(qiming_home.glob("sessions/*/meta.json"),
                      key=lambda f: f.stat().st_mtime, reverse=True)
    for meta_path in sessions:
        try:
            meta = json.loads(meta_path.read_text())
            return meta
        except Exception:
            continue
    return None


def extract_usage(meta: dict | None, t_start: float, t_end: float) -> dict | None:
    usage_from_meta = None
    if meta:
        u = meta.get("usage", {})
        inp = u.get("inputTokens", 0)
        out = u.get("outputTokens", 0)
        if inp > 0 or out > 0:
            usage_from_meta = {
                "input_tokens": inp,
                "output_tokens": out,
                "total_tokens": inp + out,
                "n_api_calls": meta.get("turn", 0),
            }

    usage_log = os.environ.get("GW_USAGE_LOG", "/tmp/gw_proxy_usage.jsonl")
    if os.path.exists(usage_log):
        prompt_total = 0
        completion_total = 0
        n_calls = 0
        try:
            with open(usage_log) as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rec = json.loads(line)
                    except Exception:
                        continue
                    ts = rec.get("ts_epoch", 0)
                    if t_start <= ts <= t_end:
                        prompt_total += rec.get("prompt_tokens", 0)
                        completion_total += rec.get("completion_tokens", 0)
                        n_calls += 1
        except Exception:
            pass
        if n_calls > 0:
            return {
                "input_tokens": prompt_total,
                "output_tokens": completion_total,
                "total_tokens": prompt_total + completion_total,
                "n_api_calls": n_calls,
            }
    return usage_from_meta


def is_predicted(out_dir: Path, iid: str) -> bool:
    f = out_dir / f"qiming__{iid}.json"
    if not f.exists() or f.stat().st_size < 30:
        return False
    try:
        preds = json.loads(f.read_text())
        if not preds:
            return False
        rec = preds[0]
        patch = rec.get("model_patch", "").strip()
        if patch:
            return True
        usage = rec.get("usage")
        if isinstance(usage, dict):
            tok = usage.get("total_tokens", 0) or 0
            if tok > 0:
                return True
        return False
    except Exception:
        return False


def predict_one(inst: dict, out_dir: Path, timeout: int, lang: str = "zh") -> dict:
    iid = inst["instance_id"]
    bc = inst["base_commit"]
    repo = inst["repo"]
    ps = inst["problem_statement"]

    workdir = WORKDIRS / repo.replace("/", "_")

    try:
        ok, msg = git_clone_or_fetch(repo, bc, workdir)
    except subprocess.TimeoutExpired:
        return {"instance_id": iid, "blocked": "git-fetch-timeout",
                "classification": "infra", "model_patch_len": 0, "returncode": -1,
                "wall_s": 0, "timeout": False, "rate_limited": False,
                "quota_blocked": False, "input_tokens": None}
    if not ok:
        return {"instance_id": iid, "blocked": msg,
                "classification": "blocked", "model_patch_len": 0, "returncode": -1,
                "wall_s": 0, "timeout": False, "rate_limited": False,
                "quota_blocked": False, "input_tokens": None}

    reset_workdir(workdir, bc)
    write_qiming_config(workdir)

    qiming_home = QIMING_HOME_ROOT / iid
    qiming_home.mkdir(parents=True, exist_ok=True)

    qiming_cmd = [
        BUN_BIN, "run",
        str(QIMING_REPO / "packages" / "cli" / "src" / "index.ts"),
        "-p", ps,
        "--cwd", str(workdir),
        "--lang", lang,
        "--json",
    ]

    env_extra = {
        "QIMING_HOME": str(qiming_home),
        "OPENAI_API_KEY": DUMMY_KEY,
        "OPENAI_BASE_URL": f"http://127.0.0.1:{GW_PROXY_PORT}/v1",
    }

    t_start = time.time()
    timed_out = False
    try:
        env_extra["no_proxy"] = "127.0.0.1,localhost"
        env_extra["NO_PROXY"] = "127.0.0.1,localhost"
        env_extra["http_proxy"] = PROXY
        env_extra["https_proxy"] = PROXY
        stdout, stderr, rc = run(qiming_cmd, workdir,
                                 timeout=timeout + 120,
                                 with_proxy=True, extra_env=env_extra)
    except subprocess.TimeoutExpired:
        stdout, stderr, rc = f"[qiming TIMEOUT after {timeout + 120}s]", "", -1
        timed_out = True
    t_end = time.time()
    wall = t_end - t_start

    patch = git_patch(workdir)
    patch_len = len(patch)

    meta = find_latest_meta(qiming_home)
    usage = extract_usage(meta, t_start, t_end)

    blocked = ("quota" in stdout.lower() or "429" in stdout or "forbidden" in stdout.lower())
    rate_limited = ("429" in stdout or "rate limit" in stdout.lower())

    pred = {
        "instance_id": iid,
        "model_name_or_path": f"qiming-{MODEL_NAME}",
        "model_patch": patch,
    }
    if usage:
        pred["usage"] = usage

    pred_file = out_dir / f"qiming__{iid}.json"
    if patch.strip() or not is_predicted(out_dir, iid):
        pred_file.write_text(json.dumps([pred], indent=2))
    else:
        log(f"  SKIP WRITE: existing valid prediction for {iid}, not overwriting with empty patch")

    reset_workdir(workdir, bc)

    # 2026-12-11 user令: DO NOT delete the qiming session trace. It now lives on NFS
    # (QIMING_HOME_ROOT) and is the per-case evidence (transcript.json / meta.json /
    # session.log). Previously rmtree'd here → 99/100 traces irrecoverably lost.

    return {
        "instance_id": iid,
        "returncode": rc,
        "wall_s": round(wall, 1),
        "model_patch_len": patch_len,
        "quota_blocked": blocked,
        "rate_limited": rate_limited,
        "timeout": timed_out,
        "input_tokens": usage.get("input_tokens") if usage else None,
        "output_tokens": usage.get("output_tokens") if usage else None,
        "stdout_tail": stdout[-400:],
        "stderr_tail": stderr[-400:] if stderr else "",
        "predictions_file": str(pred_file),
    }


def main():
    ap = argparse.ArgumentParser(description="Qiming harness — SWE-bench Verified predict")
    ap.add_argument("--ids-file", default=str(SWB_DIR / "ablation_set_200.txt"))
    ap.add_argument("--out-dir", default=str(SWB_DIR / "predictions_ablate_arm9_qiming"))
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--canary", default=None, help="run single instance_id for canary test")
    ap.add_argument("--shard-id", type=int, default=0, help="shard index (0-based)")
    ap.add_argument("--num-shards", type=int, default=1, help="total number of shards")
    ap.add_argument("--run-tag", default="", help="run tag for trace isolation (appends to QIMING_HOME_ROOT)")
    ap.add_argument("--lang", default="zh", choices=["zh", "en"],
                    help="qiming system prompt language (zh default, en opt-in; verbatim-equivalent translation)")
    args = ap.parse_args()

    global QIMING_HOME_ROOT
    if args.run_tag and not os.environ.get("QIMING_HOME_ROOT"):
        QIMING_HOME_ROOT = Path(f"{QIMING_HOME_ROOT_DEFAULT}_{args.run_tag}")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    WORKDIRS.mkdir(parents=True, exist_ok=True)
    QIMING_HOME_ROOT.mkdir(parents=True, exist_ok=True)

    if not Path(BUN_BIN).exists():
        log(f"ERROR: bun not found at {BUN_BIN}")
        return 2

    if not QIMING_REPO.exists():
        log(f"ERROR: Qiming repo not found at {QIMING_REPO}")
        return 2

    gw_url = f"http://127.0.0.1:{GW_PROXY_PORT}/v1/models"
    gw_check = subprocess.run(
        ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", gw_url],
        capture_output=True, text=True, timeout=10)
    if gw_check.stdout.strip() != "200":
        log(f"WARNING: gw_proxy at :{GW_PROXY_PORT} returned '{gw_check.stdout.strip()}' (expected 200)")
        log("  Qiming will try direct gateway fallback or fail — check gw_proxy")
    else:
        log(f"gw_proxy :{GW_PROXY_PORT} HTTP 200 OK")

    insts = {}
    if ENRICHED.exists():
        rows = json.loads(ENRICHED.read_text())
        insts = {r["instance_id"]: r for r in rows}

    if args.canary:
        ids = [args.canary]
    else:
        ids = Path(args.ids_file).read_text().split()

    if args.num_shards > 1:
        ids = [iid for idx, iid in enumerate(ids) if idx % args.num_shards == args.shard_id]

    log(f"total ids: {len(ids)}, out_dir: {out_dir}, shard {args.shard_id}/{args.num_shards}")

    results = []
    pending = []
    for i, iid in enumerate(ids):
        if is_predicted(out_dir, iid):
            log(f"[{i+1}/{len(ids)}] {iid} SKIP (already predicted)")
        else:
            pending.append(iid)

    log(f"pending: {len(pending)} / {len(ids)}")

    for idx, iid in enumerate(pending):
        if is_predicted(out_dir, iid):
            log(f"[{idx+1}/{len(pending)}] {iid} SKIP (completed by another worker)")
            continue
        inst = insts.get(iid)
        if not inst:
            instance_json = INSTANCE_DIR / f"{iid}.json"
            if instance_json.exists():
                inst = json.loads(instance_json.read_text())
            else:
                log(f"[{idx+1}/{len(pending)}] {iid} ERROR: instance not found")
                continue

        log(f"[{idx+1}/{len(pending)}] {iid} predicting...")
        r = predict_one(inst, out_dir, args.timeout, lang=args.lang)
        results.append(r)

        patch_status = "PATCH" if r["model_patch_len"] > 0 else "EMPTY"
        tok = r.get("input_tokens") or 0
        log(f"  -> {patch_status} patch={r['model_patch_len']}B wall={r.get('wall_s', 0)}s "
            f"rc={r.get('returncode', -1)} tok_in={tok} "
            f"{'TIMEOUT' if r.get('timeout') else ''} "
            f"{'429' if r.get('rate_limited') else ''}")
        if r.get('returncode', -1) != 0 or r['model_patch_len'] == 0 or not tok:
            log(f"  STDERR: {r.get('stderr_tail', '')[:500]}")
            log(f"  STDOUT: {r.get('stdout_tail', '')[:500]}")

    total = len(ids)
    done = sum(1 for iid in ids if is_predicted(out_dir, out_dir and Path(out_dir) / f"qiming__{iid}.json"))
    has_patch = sum(1 for r in results if r["model_patch_len"] > 0)
    log(f"DONE: {done}/{total} predicted, {has_patch} with patch (this session)")

    merged = []
    for iid in ids:
        f = out_dir / f"qiming__{iid}.json"
        if f.exists():
            try:
                preds = json.loads(f.read_text())
                if preds:
                    merged.append(preds[0])
            except Exception:
                pass
    merged_file = out_dir / "predictions_qiming.json"
    merged_file.write_text(json.dumps(merged, indent=2))
    log(f"merged {len(merged)} predictions -> {merged_file}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
