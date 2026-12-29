#!/usr/bin/env python3
"""SWE-bench Verified full-500 orchestrator (R548, 2026-10-28).

Operator directive (2026-10-28 07:1x): "跑完整的 SWE-bench Verified 全量 500 题".
  * Gate  : 10 problems x 7 harnesses (usability gate before full run)
  * Full  : 500 problems x passing harnesses

Reuses PROVEN pilot infrastructure (run_single.py predict + swebench v5.0.2
docker eval) with improvements per operator directive:
  1. git fetch timeout fix: partial clone (--filter=blob:none) + 1800s timeout
  2. Checkpoint resume: skip instances with existing valid predictions
  3. Progress file: progress_{harness}.json updated after each instance
  4. Infra failures classified separately, not counted as model failure
  5. All 7 harnesses supported

Report naming: write "cline" (not "cline-patched") per naming convention.
"""
from __future__ import annotations
import argparse, json, os, subprocess, sys, time, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
HARNESS_DIR = HERE.parent
RUN_SINGLE = HARNESS_DIR / "run_single.py"
ENRICHED = HERE / "enriched_500.json"
IDS_FILE = HERE / os.environ.get("IDS_FILE_OVERRIDE", "verified_500_ids.txt")
# Env-var overrides for multi-model support (backward-compatible defaults).
# 2026-11-07 audit: default changed kimi-k2.6-cloud → glm-5.3-flash.
MODEL_SUFFIX = os.environ.get("MODEL_SUFFIX", "glm-5.3-flash")
RUN_ID_PREFIX = os.environ.get("RUN_ID_PREFIX", "verified_full")
EVAL_TAG = os.environ.get("EVAL_TAG", "")          # e.g. "glm53_" → eval_glm53_<h>.json
PRED_SUBDIR = os.environ.get("PRED_SUBDIR", "predictions")
WORKDIR_TAG = os.environ.get("WORKDIR_TAG", "")     # e.g. "_glm53" → separate workdirs
PRED_DIR = HERE / PRED_SUBDIR
REPORT_DIR = HERE / "reports"
LOG_DIR = HERE / "logs"
INSTANCE_DIR = HERE / "instances"
WORKDIRS = Path(f"/dev/shm/harness_verified_full{WORKDIR_TAG}/workdirs")
PROXY = "http://172.19.92.25:13128"
TIMEOUT_RUN = 1800
TIMEOUT_EVAL = 1800
EVAL_LOG_ROOT = HERE / "logs" / "evaluation"  # fixed: swebench writes here (was "run_evaluation")

ALL_HARNESSES = [
    "cline-patched", "codex", "opencode", "pi",
    "claude-code", "hermes", "deepseek-harness", "zhulong", "zhulong-policy",
]
DISPLAY = {"cline-patched": "cline"}


def disp(h: str) -> str:
    return DISPLAY.get(h, h)


def log(msg: str):
    print(f"[verified-full {time.strftime('%H:%M:%S')}] {msg}", flush=True)


# ---------------------------------------------------------------------------
# Parallel-predict helpers (2026-11-24: parallelize PREDICT, 429 adaptive backoff)
# ---------------------------------------------------------------------------
# 2026-12-11 user令: cline/zhulong session data (trace/session/中间产物) must live on
# NFS persistent disk, NOT /dev/shm (tmpfs gets reclaimed → 99/100 qiming traces lost).
# Only the git workdir (WORKDIRS) stays on /dev/shm for speed; it is re-cloneable.
DATA_DIRS = Path(os.environ.get(
    "DATA_DIRS", f"/nas_inference/app.e0031982/harness_traces/cline_data{WORKDIR_TAG}"))

_repo_locks: dict[str, threading.Lock] = {}
_repo_locks_guard = threading.Lock()


def _get_repo_lock(repo: str) -> threading.Lock:
    """Serialize same-repo instances sharing one git workdir (checkout/reset race)."""
    with _repo_locks_guard:
        lk = _repo_locks.get(repo)
        if lk is None:
            lk = threading.Lock()
            _repo_locks[repo] = lk
        return lk


# 2026-12-14 用户令「429 自适应回退」§D：慢决策（per-run_tag 持久并发）落地入口 ——
# 不再盲目用 launch 传的 --workers，而是读 adaptive_concurrency.py 的 per-run_tag 状态
# 文件的 current（已含饱和点/冷却/时段约束）作为本轮起始并发。
ADAPTIVE_STATE_DIR = HARNESS_DIR / "manifests"
RUN_TAG = (os.environ.get("HARNESS_RUN_TAG") or os.environ.get("RUN_TAG") or "").strip()


def _safe_slug(s: str) -> str:
    """与 adaptive_concurrency.py 的 _safe_slug 保持一致，确保命中同一个状态文件。"""
    s = __import__("re").sub(r"[^A-Za-z0-9_.-]+", "_", s.strip())
    return s.strip("._") or "default"


def adaptive_starting_n(fallback: int) -> int:
    """读 per-run_tag 持久并发状态；不存在则退回 launch 传的 --workers。"""
    if not RUN_TAG:
        return fallback
    p = ADAPTIVE_STATE_DIR / f"adaptive_concurrency_{_safe_slug(RUN_TAG)}.json"
    if not p.exists():
        return fallback
    try:
        st = json.loads(p.read_text(encoding="utf-8"))
        cur = int(st.get("current", fallback))
    except Exception:
        return fallback
    cur = max(1, cur)
    log(f"adaptive concurrency: run_tag={RUN_TAG} 起始并发={cur} (launch --workers={fallback})")
    return cur


class AdaptiveConcurrency:
    """429-aware slot limiter: start at cap, halve on 429 (floor), ramp +1 per clean window.

    Ladder per user directive (2026-11-24): 8 -> 4 -> 2 -> 1 on 429; recover +1 after a
    clean window (default 15 min) up to cap.
    """
    def __init__(self, cap: int, floor: int = 1, ramp_clean_s: float = 900.0):
        self.cap = max(floor, cap)
        self.floor = floor
        self.limit = self.cap
        self._cv = threading.Condition()
        self._active = 0
        self._last_429 = None
        self._last_change = time.time()
        self.ramp_clean_s = ramp_clean_s

    def acquire(self):
        with self._cv:
            while self._active >= self.limit:
                self._cv.wait(timeout=5.0)
            self._active += 1

    def release(self, rate_limited: bool = False):
        with self._cv:
            self._active -= 1
            if rate_limited:
                self._last_429 = time.time()
                self._last_change = time.time()
                new = max(self.floor, self.limit // 2)
                if new != self.limit:
                    log(f"  [adaptive] 429 -> concurrency {self.limit} -> {new}")
                    self.limit = new
            else:
                self._maybe_ramp()
            self._cv.notify_all()

    def _maybe_ramp(self):
        if self.limit >= self.cap or self._last_429 is None:
            return
        if time.time() - self._last_429 < self.ramp_clean_s:
            return
        if time.time() - self._last_change < self.ramp_clean_s:
            return
        self.limit += 1
        self._last_change = time.time()
        log(f"  [adaptive] clean ramp -> concurrency {self.limit}")


def load_ids(max_n: int | None, offset: int = 0, ids_file: Path | None = None) -> list[str]:
    src = ids_file or IDS_FILE
    ids = src.read_text().split()
    if max_n:
        ids = ids[offset:offset + max_n]
    return ids


def load_instances() -> dict[str, dict]:
    rows = json.loads(ENRICHED.read_text())
    return {r["instance_id"]: r for r in rows}


def ensure_instance_json(iid: str, insts: dict[str, dict]):
    """Write minimal per-instance JSON (for run_single.py predict phase)."""
    f = INSTANCE_DIR / f"{iid}.json"
    if f.exists() and f.stat().st_size > 30:
        return
    inst = insts[iid]
    minimal = {
        "instance_id": inst["instance_id"],
        "repo": inst["repo"],
        "base_commit": inst["base_commit"],
        "problem_statement": inst["problem_statement"],
    }
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(minimal, ensure_ascii=False))


def run(cmd, cwd=None, timeout=300, with_proxy=True, extra_env=None):
    """Run subprocess with proxy control (mirrors pilot's run())."""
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
                       timeout=timeout, env=e)
    return p.stdout, p.stderr, p.returncode


def git_clone_or_fetch(repo: str, base_commit: str, workdir: Path) -> tuple[bool, str]:
    """Shallow fetch of base_commit ONLY (PROVEN pilot logic, run_pilot_batch.py).

    R548 root-cause (2026-10-28): the previous impl fell back to a FULL
    `git fetch origin` when the shallow fetch failed — for astropy (huge repo)
    that downloads gigabytes of history through the proxy, and with 6 harnesses
    doing it concurrently the first fetch timed out, leaving a broken workdir
    that all 9 subsequent same-repo instances silently reused ("existing
    workdir updated" -> 0 agents ran).  Fix: NO full-fetch fallback; shallow
    fetch only; NFS-race resilient (try checkout even if fetch reports a
    tmp_pack error, because on NFS objects may actually be downloaded); clean
    stale lock files from previous failed fetches.
    """
    url = f"https://github.com/{repo}.git"
    if (workdir / ".git").exists():
        # Clean stale lock files from previous failed fetches
        for lock in (workdir / ".git").glob("*.lock"):
            try:
                lock.unlink()
            except OSError:
                pass
        # Check if commit already local (common: same repo reused across instances)
        _, _, rc_chk = run(["git", "cat-file", "-e", f"{base_commit}^{{commit}}"],
                           workdir, timeout=30, with_proxy=False)
        if rc_chk != 0:
            _, _, rc_f = run(["git", "fetch", "--depth=1", "origin", base_commit],
                             workdir, timeout=1800)
            if rc_f != 0:
                # NFS resilience: try checkout anyway (fetch may report tmp_pack
                # error while objects are actually downloaded)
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
        # NFS resilience: try checkout anyway
        _, _, rc_co = run(["git", "checkout", "-f", base_commit], workdir, timeout=120)
        if rc_co == 0:
            return True, "fetch errored but checkout succeeded (NFS race)"
        return False, "git fetch base_commit failed (shallow)"
    _, _, rc = run(["git", "checkout", "-f", base_commit], workdir, timeout=120)
    return rc == 0, "init+shallow fetch"


def predict_one(harness: str, inst: dict, workdir: Path, data_dir: Path | None = None) -> dict:
    iid = inst["instance_id"]
    bc = inst["base_commit"]
    extra_env = None
    if data_dir is not None:
        data_dir.mkdir(parents=True, exist_ok=True)
        extra_env = {"CLINE_DATA_DIR": str(data_dir)}
    try:
        ok, msg = git_clone_or_fetch(inst["repo"], bc, workdir)
    except subprocess.TimeoutExpired:
        return {"instance_id": iid, "harness": harness, "blocked": "git-fetch-timeout",
                "classification": "infra", "model_patch_len": 0}
    if not ok:
        return {"instance_id": iid, "harness": harness, "blocked": msg,
                "classification": "blocked", "model_patch_len": 0}
    inst_json = INSTANCE_DIR / f"{iid}.json"
    pred_out = PRED_DIR / f"{harness}__{iid}.json"
    cmd = [sys.executable, str(RUN_SINGLE), "--harness", harness,
           "--instance-json", str(inst_json), "--workdir", str(workdir),
           "--base-commit", bc, "--timeout", str(TIMEOUT_RUN),
           "--out-predictions", str(pred_out),
           "--model-name", f"{disp(harness)}-{MODEL_SUFFIX}"]
    t0 = time.time()
    timed_out = False
    try:
        out, err, rc = run(cmd, workdir, timeout=TIMEOUT_RUN + 120,
                           with_proxy=False, extra_env=extra_env)
    except subprocess.TimeoutExpired:
        out, err, rc = f"[agent TIMEOUT after {TIMEOUT_RUN + 120}s]", "", -1
        timed_out = True
    wall = time.time() - t0
    patch_len = 0
    if pred_out.exists():
        try:
            preds = json.loads(pred_out.read_text())
            if preds:
                patch_len = len(preds[0].get("model_patch", ""))
        except Exception:
            pass

    # Fix #3 (2026-11-04 per trace analysis): retry on silent exit.
    # cline CLI can exit rc=0 in ~1-2s with empty patch when it hits an
    # API error or startup crash it swallows.  Re-running once often succeeds
    # because gw_proxy re-establishes the connection.  Only retry when:
    #   rc == 0  (not a crash/timeout)
    #   patch_len == 0  (no patch produced)
    #   wall < 10  (silent exit, not a long run that simply failed)
    #   not timed_out  (don't retry actual timeouts)
    retried = False
    if rc == 0 and patch_len == 0 and wall < 10 and not timed_out:
        log(f"  -> silent exit (rc=0, patch=0, wall={wall:.1f}s), retrying once...")
        retried = True
        if pred_out.exists():
            try:
                pred_out.unlink()
            except OSError:
                pass
        t0r = time.time()
        try:
            out, err, rc = run(cmd, workdir, timeout=TIMEOUT_RUN + 120,
                               with_proxy=False, extra_env=extra_env)
        except subprocess.TimeoutExpired:
            out, err, rc = f"[agent TIMEOUT after {TIMEOUT_RUN + 120}s]", "", -1
            timed_out = True
        wall = time.time() - t0r
        patch_len = 0
        if pred_out.exists():
            try:
                preds = json.loads(pred_out.read_text())
                if preds:
                    patch_len = len(preds[0].get("model_patch", ""))
            except Exception:
                pass

    blocked = ("quota" in out.lower() or "429" in out or "forbidden" in out.lower())
    rate_limited = ("429" in out or "rate limit" in out.lower()
                    or "too many" in out.lower())
    input_tokens = output_tokens = None
    if pred_out.exists():
        try:
            preds = json.loads(pred_out.read_text())
            if preds:
                u = preds[0].get("usage", {}) or {}
                if isinstance(u.get("input_tokens"), (int, float)):
                    input_tokens = int(u["input_tokens"])
                if isinstance(u.get("output_tokens"), (int, float)):
                    output_tokens = int(u["output_tokens"])
        except Exception:
            pass
    if pred_out.exists():
        try:
            preds = json.loads(pred_out.read_text())
            if preds:
                prev_rerun_count = preds[0].get("_rerun_count", 0) or 0
                preds[0]["_returncode"] = rc
                preds[0]["_wall_s"] = round(wall, 1)
                preds[0]["_rerun_done"] = True
                preds[0]["_rate_limited"] = rate_limited
                preds[0]["_quota_blocked"] = blocked
                preds[0]["_timeout"] = timed_out
                preds[0]["_retried"] = retried
                preds[0]["_rerun_count"] = prev_rerun_count + 1
                pred_out.write_text(json.dumps(preds, ensure_ascii=False))
        except Exception:
            pass
    return {"instance_id": iid, "harness": harness, "returncode": rc,
            "wall_s": round(wall, 1), "model_patch_len": patch_len,
            "quota_blocked": blocked, "rate_limited": rate_limited,
            "input_tokens": input_tokens, "output_tokens": output_tokens,
            "timeout": timed_out,
            "retried": retried,
            "stdout_tail": out[-400:], "stderr_tail": err[-400:] if err else "",
            "predictions_file": str(pred_out)}


def is_predicted(harness: str, iid: str) -> bool:
    """Check if instance already has a valid prediction (checkpoint resume).
    Skip if patch is non-empty, OR if patch is empty but it's an ability issue
    (already rerun with a real model attempt). Only retry empty patches that
    look like 429-poison (silent exit, never called API)."""
    f = PRED_DIR / f"{harness}__{iid}.json"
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
        # Empty patch — distinguish ability issue from infra failure

        # If predict_one already augmented this file with _rerun_done,
        # use that metadata to decide.
        if rec.get("_rerun_done"):
            wall = rec.get("_wall_s", 0) or 0
            rc_val = rec.get("_returncode", 0) or 0
            rate_limited = rec.get("_rate_limited", False)
            quota_blocked = rec.get("_quota_blocked", False)
            timed_out = rec.get("_timeout", False)
            # Allow rerun for quota/rate-limit infra regardless of wall time,
            # capped at 2 reruns.
            rerun_count = rec.get("_rerun_count", 0) or 0
            if rerun_count >= 2:
                return True
            if quota_blocked or rate_limited:
                return False
            # If the run took >10s and wasn't quota/rate limited, the model
            # actually ran (ability issue).
            if wall > 10:
                return True
            # Silent exit (<10s) — might be 429-poison or a non-zero rc.
            if rc_val != 0:
                return False
            # rc=0, wall<10, not rate-limited = silent exit without infra cause
            # = likely ability issue (model started but produced nothing)
            return True

        # Legacy: no _rerun_done field (old prediction format)
        # 429-poison signature: cline exited rc=0 silently, never called API
        # → empty patch + usage absent or total_tokens==0. Treat as infra (rerun).
        usage = rec.get("usage")
        tok = 0
        if isinstance(usage, dict):
            tok = usage.get("total_tokens", 0) or 0
        if tok == 0:
            return False
        infra_keys = {"rc", "returncode", "error", "classification", "timeout"}
        has_infra_indicator = any(k in rec for k in infra_keys)
        if has_infra_indicator:
            rc_val = rec.get("rc", rec.get("returncode", 0))
            cls = rec.get("classification", "")
            if rc_val != 0 or cls in ("infra", "blocked") or rec.get("error"):
                return False
        # rc=0, has tokens, no error = genuine ability issue → skip
        return True
    except Exception:
        return False


def write_progress(harness: str, results: list[dict], total: int):
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    done = len(results)
    patches = sum(1 for r in results if r.get("model_patch_len", 0) > 0)
    infra = sum(1 for r in results if r.get("classification") in ("infra", "blocked"))
    timeouts = sum(1 for r in results if r.get("timeout"))
    quota = sum(1 for r in results if r.get("quota_blocked"))
    progress = {
        "harness": disp(harness), "harness_code": harness,
        "done": done, "total": total,
        "patch_produced": patches, "infra": infra,
        "timeout": timeouts, "quota_blocked": quota,
        "no_patch": done - patches - infra - timeouts - quota,
        "last_update": time.strftime("%Y-%m-%d %H:%M:%S"),
        "results": results,
    }
    (REPORT_DIR / f"progress_{EVAL_TAG}{harness}.json").write_text(
        json.dumps(progress, indent=2, ensure_ascii=False))


def merge_predictions(harness: str, ids: list[str] | None = None) -> Path:
    merged = PRED_DIR / f"predictions_{harness}.json"
    all_preds = []
    if ids is None:
        files = sorted(PRED_DIR.glob(f"{harness}__*.json"))
    else:
        files = [PRED_DIR / f"{harness}__{iid}.json" for iid in ids]
    seen_iids = set()
    for f in files:
        if f.exists() and f.stat().st_size > 30:
            try:
                preds = json.loads(f.read_text())
                if isinstance(preds, list):
                    for p in preds:
                        iid = p.get("instance_id", "")
                        if iid and iid not in seen_iids:
                            seen_iids.add(iid)
                            all_preds.append(p)
                elif isinstance(preds, dict):
                    iid = preds.get("instance_id", "")
                    if iid and iid not in seen_iids:
                        seen_iids.add(iid)
                        all_preds.append(preds)
            except Exception:
                pass
    total = len(ids) if ids else len(files)
    merged.write_text(json.dumps(all_preds, indent=2))
    log(f"merged {len(all_preds)}/{total} predictions -> {merged}")
    return merged


def _record_result(harness: str, results: list[dict], r: dict):
    cls = ("infra" if r.get("classification") == "infra"
           else "blocked" if r.get("classification") == "blocked"
           else "timeout" if r.get("timeout")
           else "quota-blocked" if r.get("quota_blocked")
           else "infra" if r["model_patch_len"] == 0 and r.get("returncode", 0) != 0
           else "no-patch" if r["model_patch_len"] == 0
           else "patch-produced")
    r["classification"] = cls
    log(f"  -> {cls} (patch={r['model_patch_len']}B wall={r.get('wall_s')}s)")
    idx = next((j for j, rr in enumerate(results) if rr["instance_id"] == r["instance_id"]), None)
    if idx is not None:
        results[idx] = r
    else:
        results.append(r)


def interleave_by_repo(pending: list[str], insts: dict[str, dict]) -> list[str]:
    """Round-robin pending instance ids across repos (2026-12-03).

    Why: the predict workdir is PER REPO (`WORKDIRS/harness/<owner>_<repo>`), and
    `_worker` holds `_get_repo_lock(repo)` for the whole `predict_one` call.  SWE-bench
    ids are repo-clustered (`owner__repo-NNNN`, dataset order), so N threads pulling
    adjacent ids all queue on ONE repo lock -> effective concurrency ~1.  Interleaving
    spreads threads over distinct repos so the repo locks do not collide.

    Order inside a repo is preserved; repos are visited largest-first so the tail of
    the run is not a single long repo.
    """
    if not pending:
        return pending
    buckets: dict[str, list[str]] = {}
    for iid in pending:
        repo = insts[iid]["repo"]
        buckets.setdefault(repo, []).append(iid)
    order = sorted(buckets, key=lambda r: (-len(buckets[r]), r))
    out: list[str] = []
    idx = {r: 0 for r in order}
    while len(out) < len(pending):
        for r in order:
            i = idx[r]
            if i < len(buckets[r]):
                out.append(buckets[r][i])
                idx[r] = i + 1
    sizes = ", ".join(f"{r.split('/')[-1]}={len(buckets[r])}" for r in order[:6])
    log(f"  interleave: {len(pending)} pending over {len(buckets)} repos "
        f"({sizes}{' ...' if len(buckets) > 6 else ''})")
    return out


def phase_predict(harness: str, ids: list[str], insts: dict[str, dict],
                  workers: int = 1) -> list[dict]:
    PRED_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    results = []
    prog_file = REPORT_DIR / f"progress_{EVAL_TAG}{harness}.json"
    if prog_file.exists():
        try:
            old = json.loads(prog_file.read_text())
            results = old.get("results", [])
            log(f"resume: loaded {len(results)} existing results")
        except Exception:
            pass

    pending = []
    for i, iid in enumerate(ids):
        if is_predicted(harness, iid):
            existing = next((r for r in results if r["instance_id"] == iid), None)
            if existing:
                log(f"[{i+1}/{len(ids)}] {iid} SKIP (predicted, patch={existing.get('model_patch_len',0)}B)")
            else:
                log(f"[{i+1}/{len(ids)}] {iid} SKIP (prediction file exists)")
                results.append({"instance_id": iid, "harness": harness,
                                "classification": "resumed", "model_patch_len": 1})
                write_progress(harness, results, len(ids))
        else:
            pending.append(iid)

    if not pending:
        (REPORT_DIR / f"predict_{EVAL_TAG}{harness}.json").write_text(json.dumps(results, indent=2))
        merge_predictions(harness, ids)
        return results

    parallel = workers > 1
    if parallel:
        # 2026-12-03: repo locks serialize per-repo workdirs; spread threads across repos.
        pending = interleave_by_repo(pending, insts)
    pool = AdaptiveConcurrency(cap=workers) if parallel else None
    log(f"predict {harness}: workers={workers} pending={len(pending)} "
        f"({'parallel' if parallel else 'serial'})")

    def _worker(iid):
        inst = insts[iid]
        with _get_repo_lock(inst["repo"]):
            ensure_instance_json(iid, insts)
            workdir = WORKDIRS / harness / inst["repo"].replace("/", "_")
            data_dir = DATA_DIRS / f"{harness}__{iid}" if parallel else None
            if parallel:
                pool.acquire()
            r = None
            try:
                r = predict_one(harness, inst, workdir, data_dir=data_dir)
            finally:
                if parallel:
                    pool.release(rate_limited=bool(r) and bool(r.get("rate_limited", False)))
        return r

    if parallel:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(_worker, iid): iid for iid in pending}
            for fut in as_completed(futs):
                r = fut.result()
                _record_result(harness, results, r)
                write_progress(harness, results, len(ids))
    else:
        for iid in pending:
            r = _worker(iid)
            _record_result(harness, results, r)
            write_progress(harness, results, len(ids))

    (REPORT_DIR / f"predict_{EVAL_TAG}{harness}.json").write_text(json.dumps(results, indent=2))
    merge_predictions(harness, ids)
    return results


def phase_eval(harness: str, ids: list[str]) -> dict:
    merged = PRED_DIR / f"predictions_{harness}.json"
    merge_predictions(harness, None)
    if not merged.exists():
        log(f"no merged predictions for {harness}; run predict first")
        return {"error": "no predictions"}
    preds = json.loads(merged.read_text())
    pred_ids = [p["instance_id"] for p in preds]
    eval_ids = [i for i in ids if i in pred_ids]
    if not eval_ids:
        log(f"no patches to eval for {harness}")
        return {"error": "no patches", "eval_ids": []}

    run_id = f"{RUN_ID_PREFIX}_{harness}"
    max_workers = int(os.environ.get("EVAL_MAX_WORKERS", "8"))
    cmd = (f"python3 -m swebench.harness.run_evaluation "
           f"--predictions_path {merged} --dataset_name {ENRICHED} --split test "
           f"--instance_ids {' '.join(eval_ids)} --max_workers {max_workers} "
           f"--run_id {run_id} --timeout {TIMEOUT_EVAL}")
    log(f"EVAL {disp(harness)} on {len(eval_ids)} instances (workers={max_workers})")
    EVAL_LOG_ROOT.mkdir(parents=True, exist_ok=True)
    logf = LOG_DIR / f"eval_{run_id}.log"
    proc = subprocess.run(["sg", "docker", "-c", cmd], cwd=str(HERE),
                          capture_output=True, text=True,
                          timeout=TIMEOUT_EVAL * len(eval_ids) + 600)
    logf.write_text(proc.stdout + "\n[stderr]\n" + proc.stderr)
    log(f"  eval finished rc={proc.returncode}; log -> {logf}")
    return parse_eval(run_id, ids, harness)


def parse_eval(run_id: str, all_ids: list[str], harness: str) -> dict:
    model = f"{disp(harness)}-{MODEL_SUFFIX}"
    summary = {"harness": disp(harness), "harness_code": harness, "run_id": run_id,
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
    (REPORT_DIR / f"eval_{EVAL_TAG}{harness}.json").write_text(json.dumps(summary, indent=2))
    log(f"  resolved={len(summary['resolved'])} failed={len(summary['failed'])} "
        f"infra={len(summary['infra_or_quota'])}")
    return summary


def main():
    ap = argparse.ArgumentParser(description="SWE-bench Verified full-500 orchestrator")
    ap.add_argument("phase", choices=["predict", "eval", "report", "gate", "all"])
    ap.add_argument("--harness", required=True, choices=ALL_HARNESSES)
    ap.add_argument("--max", type=int, default=None, help="cap #instances (gate=10, full=500)")
    ap.add_argument("--offset", type=int, default=0, help="skip first N instances")
    ap.add_argument("--ids-file", default=None, help="custom instance-id list (e.g. gate_10_ids.txt)")
    ap.add_argument("--workers", type=int,
                    default=int(os.environ.get("PREDICT_WORKERS", "1")),
                    help="predict concurrency (>=2 enables parallel + 429 backoff)")
    args = ap.parse_args()

    ids_file = Path(args.ids_file) if args.ids_file else None
    max_n = args.max or (10 if args.phase == "gate" else None)
    ids = load_ids(max_n, args.offset, ids_file)
    insts = load_instances()
    workers = adaptive_starting_n(args.workers)

    if args.phase in ("predict", "gate", "all"):
        phase_predict(args.harness, ids, insts, workers=workers)
    if args.phase in ("eval", "gate", "all"):
        phase_eval(args.harness, ids)
    if args.phase in ("report", "gate"):
        pred_f = REPORT_DIR / f"predict_{EVAL_TAG}{args.harness}.json"
        ev_f = REPORT_DIR / f"eval_{EVAL_TAG}{args.harness}.json"
        pred = json.loads(pred_f.read_text()) if pred_f.exists() else []
        ev = json.loads(ev_f.read_text()) if ev_f.exists() else {}
        resolved = len(ev.get("resolved", []))
        no_patch = sum(1 for r in pred if r.get("model_patch_len", 0) == 0
                       and r.get("classification") not in ("infra", "blocked", "resumed"))
        patch_produced = sum(1 for r in pred if r.get("model_patch_len", 0) > 0)
        passed = resolved >= 1 and no_patch <= 2
        print(f"\n{'='*60}")
        print(f"RESULT: {disp(args.harness)} (n={len(ids)})")
        print(f"  resolved={resolved}  failed={len(ev.get('failed',[]))}  "
              f"infra={len(ev.get('infra_or_quota',[]))}")
        print(f"  patch_produced={patch_produced}  no_patch={no_patch}")
        if args.phase == "gate":
            print(f"  GATE: {'PASS' if passed else 'FAIL'} "
                  f"(criteria: resolved>=1 AND no_patch<=2)")
        print(f"{'='*60}")


if __name__ == "__main__":
    main()
