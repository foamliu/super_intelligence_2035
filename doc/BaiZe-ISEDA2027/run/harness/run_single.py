#!/usr/bin/env python3
"""Direct single-instance harness runner (replaces lost run_harness_direct.py).

Loads an SWE-bench instance from a *local JSON file* (no `datasets` network
call needed).  Runs a specified harness driver, captures the git diff as
`model_patch`, and writes a predictions.json for `r1_eval.py`.
"""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from run_harness import DRIVERS, DriverResult, _run, git_patch, DUMMY_KEY  # noqa: E402

# Token usage sidecar path (must match gw_proxy.py / gw_proxy_dsh.py)
USAGE_LOG = os.environ.get("GW_USAGE_LOG", "/tmp/gw_proxy_usage.jsonl")


def _aggregate_usage(t_start: float, t_end: float) -> dict | None:
    """Read the proxy usage sidecar JSONL and sum tokens for [t_start, t_end].

    Returns {"input_tokens": N, "output_tokens": M, "total_tokens": N+M,
             "n_api_calls": K} or None if no data.
    """
    if not os.path.exists(USAGE_LOG):
        return None
    prompt_total = 0
    completion_total = 0
    n_calls = 0
    try:
        with open(USAGE_LOG) as f:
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
        return None
    if n_calls == 0:
        return None
    return {
        "input_tokens": prompt_total,
        "output_tokens": completion_total,
        "total_tokens": prompt_total + completion_total,
        "n_api_calls": n_calls,
    }


def reset_workdir(workdir: Path, base_commit: str):
    """Hard-reset the workdir to base_commit and remove untracked files."""
    _run(["git", "reset", "--hard", base_commit], workdir, timeout=120)
    _run(["git", "clean", "-fdq"], workdir, timeout=120)


_SHARED_CLINE_DATA = "/nas_train/app.e0031982/harness_work/cline_harness_data"


def _seed_cline_data_dir(data_dir: str):
    """Seed a fresh per-instance cline --data-dir from the shared (proven) dir.

    A brand-new data-dir lacks globalState.json/settings, so cline falls back to
    platform.openai.com and fails on the dummy key (empty patch).  Copy the routing
    config so isolated per-instance dirs behave identically to the historic shared
    dir.  (2026-11-24, parallel-predict fix.)
    """
    if data_dir == _SHARED_CLINE_DATA or (Path(data_dir) / "globalState.json").exists():
        return
    src = Path(_SHARED_CLINE_DATA)
    dst = Path(data_dir)
    dst.mkdir(parents=True, exist_ok=True)
    for name in ("globalState.json", "secrets.json"):
        if (src / name).exists():
            shutil.copy2(src / name, dst / name)
    if (src / "settings").exists() and not (dst / "settings").exists():
        shutil.copytree(src / "settings", dst / "settings")


def run_cline_patched(instance, workdir, timeout):
    """Run cline with --data-dir + -P openai (independent cline_harness_data).

    Fix #1 (2026-11-04 per trace analysis): use the original TypeScript cline
    binary (.bun/bin/cline) instead of the compiled cline-checkpoint-off ELF
    binary (.local/bin/cline).  The compiled binary has a bug where it silently
    exits (rc=0, ~2s, 0 bytes stdout) on certain prompts — root cause of 36/500
    silent-exit failures.  Also explicitly route through gw_proxy (127.0.0.1:9090).

    Fix #3 (2026-12-05 per trace analysis): agent-policy-engine plugin is
    installed in the shared cline data dir, enforcing fail-closed when no
    agent-policy.json is found → all tool calls denied → silent exit rc=0
    with 0 patch on every instance.  Fix: generate a permissive policy file
    (same template as zhulong-policy) and set CLINE_AGENT_POLICY_PATH.

    Fix #3-revert (2026-12-10 user令): arm8 is the no-policy CONTROL arm.
    Setting CLINE_AGENT_POLICY_PATH causes the cline binary (which has the
    policy engine integrated) to actually enforce policy — contaminating
    the control.  Revert: remove CLINE_AGENT_POLICY_PATH from env entirely.
    The policy template file is still generated (harmless, never loaded).
    """
    import types
    from run_harness import CLINE_BIN, UNIFIED_MODEL, ClineDriver
    driver = ClineDriver()
    # 2026-11-24: per-instance data-dir (env CLINE_DATA_DIR) so parallel predict
    # workers don't collide on a single cline --data-dir.  Serial flow keeps the
    # historic shared dir.
    data_dir = os.environ.get(
        "CLINE_DATA_DIR", "/nas_train/app.e0031982/harness_work/cline_harness_data")
    _seed_cline_data_dir(data_dir)

    # 2026-12-06 fix: cline reads openAiBaseUrl from globalState.json, NOT from
    # OPENAI_BASE_URL env var.  Without patching, cline-patched uses whatever URL
    # a previous arm left in the shared globalState.json — causing API calls to
    # go to the wrong gw_proxy port and token usage to be logged to the wrong arm.
    _gw_port = os.environ.get("GW_PROXY_PORT", "9090")
    _arm_url = f"http://127.0.0.1:{_gw_port}/v1"
    _arm_key = os.environ.get("OPENAI_API_KEY", DUMMY_KEY)
    _gs = Path(data_dir) / "globalState.json"
    if _gs.exists():
        _gsd = json.loads(_gs.read_text())
        _gsd["openAiBaseUrl"] = _arm_url
        _gsd["openAiApiKey"] = _arm_key
        _gsd["actModeOpenAiModelId"] = UNIFIED_MODEL
        _gsd["planModeOpenAiModelId"] = UNIFIED_MODEL
        _gs.write_text(json.dumps(_gsd, indent=2))
    _pv = Path(data_dir) / "settings" / "providers.json"
    if _pv.exists():
        _pvd = json.loads(_pv.read_text())
        for _prov_name, _prov in _pvd.get("providers", {}).items():
            _s = _prov.get("settings", {})
            if "baseUrl" in _s:
                _s["baseUrl"] = _arm_url
            if "apiKey" in _s:
                _s["apiKey"] = _arm_key
            if "model" in _s:
                _s["model"] = UNIFIED_MODEL
        _pvd["lastUsedProvider"] = "openai"
        _pv.write_text(json.dumps(_pvd, indent=2))
    _md = Path(data_dir) / "settings" / "models.json"
    if _md.exists():
        _mdd = json.loads(_md.read_text())
        for _prov in _mdd.get("providers", {}).values():
            _p = _prov.get("provider", {})
            if "baseUrl" in _p:
                _p["baseUrl"] = _arm_url
        _md.write_text(json.dumps(_mdd, indent=2))

    _POLICY_TEMPLATE = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/policy/agent-policy-template.json"
    _policy_dir = f"/tmp/cline_policy_{os.getpid()}"
    os.makedirs(_policy_dir, exist_ok=True)
    _policy_path = os.path.join(_policy_dir, "agent-policy.json")
    _audit_path = os.path.join(_policy_dir, "policy_audit.ndjson")
    if Path(_POLICY_TEMPLATE).exists():
        _tmpl = json.loads(Path(_POLICY_TEMPLATE).read_text())
        _tmpl_json = json.dumps(_tmpl).replace("{WORKDIR}", str(workdir)).replace("{AUDIT_PATH}", _audit_path)
        Path(_policy_path).write_text(_tmpl_json)

    def run_patched(self, instance, workdir, timeout=3600):
        compaction_mode = os.environ.get("CLINE_COMPACTION", "basic")
        thinking_level = os.environ.get("CLINE_THINKING", "low")
        if Path(_POLICY_TEMPLATE).exists():
            _tmpl = json.loads(Path(_POLICY_TEMPLATE).read_text())
            _tmpl_json = json.dumps(_tmpl).replace("{WORKDIR}", str(workdir)).replace("{AUDIT_PATH}", _audit_path)
            Path(_policy_path).write_text(_tmpl_json)

        cmd = [CLINE_BIN, "-c", str(workdir), "--data-dir", data_dir,
               "-P", "openai", "-m", UNIFIED_MODEL, "-k", DUMMY_KEY,
               "--auto-approve", "true",
               "--compaction", compaction_mode,
               "--thinking", thinking_level,
               "--json", instance["problem_statement"]]
        r = _run(cmd, workdir, timeout, env={
            "OPENAI_API_KEY": DUMMY_KEY,
            "OPENAI_BASE_URL": f"http://127.0.0.1:{os.environ.get('GW_PROXY_PORT', '9090')}/v1",
            "CLINE_AGENT_POLICY_PATH": None,
            "CLINE_REQUIRED_PLUGINS": None,
        })
        r.harness = self.name
        r.model_patch = git_patch(workdir)  # R1744 fix: always extract patch; rc!=0 may still have real edits
        return r
    driver.run = types.MethodType(run_patched, driver)
    return driver.run(instance, workdir, timeout)


def run_zhulong(instance, workdir, timeout):
    """Zhulong CLI (Cline fork, no policy) runner.
    完全复用cline参数配置，仅替换启动命令路径。
    """
    import types
    from run_harness import UNIFIED_MODEL, ClineDriver
    driver = ClineDriver()
    # Per-arm data_dir for ablation (2026-12-02 fix): cline reads openAiBaseUrl
    # from globalState.json, NOT from OPENAI_BASE_URL env var.  When GW_PROXY_PORT
    # is set (ablation mode), use a per-arm data_dir and rewrite globalState.json
    # to point to the per-arm gw_proxy port so API calls are truly isolated.
    _gw_port = os.environ.get("GW_PROXY_PORT", "9090")
    if _gw_port != "9090":
        _thinking_tag = os.environ.get("ZHULONG_THINKING", "none")
        _run_tag = os.environ.get("ZHULONG_RUN", "1")
        data_dir = os.environ.get(
            "CLINE_DATA_DIR",
            f"/nas_train/app.e0031982/harness_work/cline_harness_data_ablate_{_thinking_tag}_run{_run_tag}")
    else:
        data_dir = os.environ.get(
            "CLINE_DATA_DIR", "/nas_train/app.e0031982/harness_work/cline_harness_data")
    _seed_cline_data_dir(data_dir)
    # Rewrite all base-URL configs to per-arm gw_proxy port (idempotent).
    # cline reads from settings/providers.json (NOT globalState.json or
    # OPENAI_BASE_URL env var), so we must patch ALL three config files.
    _arm_url = f"http://127.0.0.1:{_gw_port}/v1"
    _arm_key = os.environ.get("OPENAI_API_KEY", DUMMY_KEY)
    _arm_model = UNIFIED_MODEL
    _gs = Path(data_dir) / "globalState.json"
    if _gs.exists():
        _gsd = json.loads(_gs.read_text())
        _gsd["openAiBaseUrl"] = _arm_url
        _gsd["openAiApiKey"] = _arm_key
        _gsd["actModeOpenAiModelId"] = _arm_model
        _gsd["planModeOpenAiModelId"] = _arm_model
        _gs.write_text(json.dumps(_gsd, indent=2))
    _pv = Path(data_dir) / "settings" / "providers.json"
    if _pv.exists():
        _pvd = json.loads(_pv.read_text())
        for _prov_name, _prov in _pvd.get("providers", {}).items():
            _s = _prov.get("settings", {})
            if "baseUrl" in _s:
                _s["baseUrl"] = _arm_url
            if "apiKey" in _s:
                _s["apiKey"] = _arm_key
            if "model" in _s:
                _s["model"] = _arm_model
        _pvd["lastUsedProvider"] = "openai-compatible"
        _pv.write_text(json.dumps(_pvd, indent=2))
    _md = Path(data_dir) / "settings" / "models.json"
    if _md.exists():
        _mdd = json.loads(_md.read_text())
        for _prov in _mdd.get("providers", {}).values():
            _p = _prov.get("provider", {})
            if "baseUrl" in _p:
                _p["baseUrl"] = _arm_url
        _md.write_text(json.dumps(_mdd, indent=2))
    _bun = shutil.which("bun") or os.path.expanduser("~/.bun/bin/bun")
    ZHULONG_BIN = [_bun, "run", "/nas_train/app.e0031982/harness/eda_platform/apps/cli/src/index.ts"]
    def run_zhulong_impl(self, instance, workdir, timeout=3600):
        thinking_level = os.environ.get("ZHULONG_THINKING", "none")
        compaction_mode = os.environ.get("ZHULONG_COMPACTION", "basic")
        cmd = ZHULONG_BIN + ["-c", str(workdir), "--data-dir", data_dir,
               "-P", "openai-compatible", "-m", UNIFIED_MODEL, "-k", DUMMY_KEY,
               "--auto-approve", "true",
               "--compaction", compaction_mode,
               "--thinking", thinking_level,
               "--json", instance["problem_statement"]]
        r = _run(cmd, workdir, timeout, env={
            "OPENAI_API_KEY": DUMMY_KEY,
            "OPENAI_BASE_URL": f"http://127.0.0.1:{os.environ.get('GW_PROXY_PORT', '9090')}/v1",
        })
        r.harness = "zhulong"
        r.model_patch = git_patch(workdir)
        return r
    driver.run = types.MethodType(run_zhulong_impl, driver)
    return driver.run(instance, workdir, timeout)


def run_zhulong_policy(instance, workdir, timeout):
    """Zhulong CLI with agent policy engine plugin runner.
    复用zhulong参数配置，额外加载agent-policy-engine plugin。
    每题根据workdir动态生成policy文件。
    """
    import types
    from run_harness import UNIFIED_MODEL, ClineDriver
    driver = ClineDriver()
    data_dir = os.environ.get(
        "CLINE_DATA_DIR", "/nas_train/app.e0031982/harness_work/cline_harness_data")
    _seed_cline_data_dir(data_dir)
    _gw_port = os.environ.get("GW_PROXY_PORT", "9090")
    _arm_url = f"http://127.0.0.1:{_gw_port}/v1"
    _arm_key = os.environ.get("OPENAI_API_KEY", DUMMY_KEY)
    _arm_model = UNIFIED_MODEL
    _gs = Path(data_dir) / "globalState.json"
    if _gs.exists():
        _gsd = json.loads(_gs.read_text())
        _gsd["openAiBaseUrl"] = _arm_url
        _gsd["openAiApiKey"] = _arm_key
        _gsd["actModeOpenAiModelId"] = _arm_model
        _gsd["planModeOpenAiModelId"] = _arm_model
        _gs.write_text(json.dumps(_gsd, indent=2))
    _pv = Path(data_dir) / "settings" / "providers.json"
    if _pv.exists():
        _pvd = json.loads(_pv.read_text())
        for _prov_name, _prov in _pvd.get("providers", {}).items():
            _s = _prov.get("settings", {})
            if "baseUrl" in _s:
                _s["baseUrl"] = _arm_url
            if "apiKey" in _s:
                _s["apiKey"] = _arm_key
            if "model" in _s:
                _s["model"] = _arm_model
        _pvd["lastUsedProvider"] = "openai-compatible"
        _pv.write_text(json.dumps(_pvd, indent=2))
    _md = Path(data_dir) / "settings" / "models.json"
    if _md.exists():
        _mdd = json.loads(_md.read_text())
        for _prov in _mdd.get("providers", {}).values():
            _p = _prov.get("provider", {})
            if "baseUrl" in _p:
                _p["baseUrl"] = _arm_url
        _md.write_text(json.dumps(_mdd, indent=2))
    _bun = shutil.which("bun") or os.path.expanduser("~/.bun/bin/bun")
    ZHULONG_BIN = [_bun, "run", "/nas_train/app.e0031982/harness/eda_platform/apps/cli/src/index.ts"]

    POLICY_TEMPLATE = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/policy/agent-policy-template.json"
    _policy_dir = f"/tmp/zhulong_policy_{os.getpid()}"
    os.makedirs(_policy_dir, exist_ok=True)
    _policy_path = os.path.join(_policy_dir, "agent-policy.json")
    _audit_path = os.path.join(_policy_dir, "policy_audit.ndjson")
    _template = json.loads(Path(POLICY_TEMPLATE).read_text())
    _template_json = json.dumps(_template).replace("{WORKDIR}", str(workdir)).replace("{AUDIT_PATH}", _audit_path)
    Path(_policy_path).write_text(_template_json)

    def run_zhulong_policy_impl(self, instance, workdir, timeout=3600):
        thinking_level = os.environ.get("ZHULONG_THINKING", "none")
        compaction_mode = os.environ.get("ZHULONG_COMPACTION", "basic")
        cmd = ZHULONG_BIN + ["-c", str(workdir), "--data-dir", data_dir,
               "-P", "openai-compatible", "-m", UNIFIED_MODEL, "-k", DUMMY_KEY,
               "--auto-approve", "true",
               "--compaction", compaction_mode,
               "--thinking", thinking_level,
               "--json", instance["problem_statement"]]
        r = _run(cmd, workdir, timeout, env={
            "OPENAI_API_KEY": DUMMY_KEY,
            "OPENAI_BASE_URL": f"http://127.0.0.1:{os.environ.get('GW_PROXY_PORT', '9090')}/v1",
            "CLINE_DIR": "/nas_train/app.e0031982/harness_work/cline_policy_home",
            "CLINE_REQUIRED_PLUGINS": "agent-policy-engine",
            "CLINE_AGENT_POLICY_PATH": _policy_path,
        })
        r.harness = "zhulong-policy"
        r.model_patch = git_patch(workdir)
        return r
    driver.run = types.MethodType(run_zhulong_policy_impl, driver)
    return driver.run(instance, workdir, timeout)


def main():
    ap = argparse.ArgumentParser(
        description="Run a single harness on a single SWE-bench instance")
    ap.add_argument("--harness", required=True,
                    choices=list(DRIVERS.keys()) + ["cline-patched", "zhulong", "zhulong-policy"])
    ap.add_argument("--instance-json", required=True)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--base-commit", default="")
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--out-patch", default=None)
    ap.add_argument("--out-predictions", default=None)
    ap.add_argument("--model-name", default=None)
    args = ap.parse_args()

    inst = json.loads(Path(args.instance_json).read_text())
    print(f"[run_single] instance_id={inst['instance_id']}")
    print(f"[run_single] base_commit={inst.get('base_commit', 'N/A')}")
    print(f"[run_single] ps_len={len(inst.get('problem_statement', ''))}")

    # 防再犯机制② (2026-12-10 用户令): 起跑前打印 policy env 白名单快照
    # 只打变量名 + 是否为空，🚫 不打 key 值（凭证不入日志）。
    for _k in ("CLINE_REQUIRED_PLUGINS", "CLINE_AGENT_POLICY_PATH", "CLINE_DIR"):
        _v = os.environ.get(_k)
        _state = "EMPTY" if (_v is None or _v == "") else "set"
        print(f"[env_snapshot] {_k}={_state}")

    workdir = Path(args.workdir)
    base_commit = args.base_commit or inst.get("base_commit", "")

    if base_commit:
        print(f"[run_single] git reset --hard {base_commit}")
        reset_workdir(workdir, base_commit)

    harness_name = args.harness
    t_start = time.time()
    if harness_name == "cline-patched":
        print(f"[run_single] running cline (patched) ...")
        res = run_cline_patched(inst, workdir, args.timeout)
    elif harness_name == "zhulong":
        print(f"[run_single] running zhulong (no policy) ...")
        res = run_zhulong(inst, workdir, args.timeout)
    elif harness_name == "zhulong-policy":
        print(f"[run_single] running zhulong (with policy) ...")
        res = run_zhulong_policy(inst, workdir, args.timeout)
    else:
        driver = DRIVERS[harness_name]
        if not driver.available():
            print(f"[run_single] ERROR: {harness_name} not available", file=sys.stderr)
            return 2
        print(f"[run_single] running {harness_name} ...")
        res = driver.run(inst, workdir, timeout=args.timeout)
    t_end = time.time()

    usage = _aggregate_usage(t_start, t_end)
    if usage:
        print(f"[run_single] usage: input={usage['input_tokens']} "
              f"output={usage['output_tokens']} "
              f"total={usage['total_tokens']} "
              f"api_calls={usage['n_api_calls']}")

    print(f"== harness={res.harness} rc={res.returncode} "
          f"timed_out={res.timed_out} wall={res.wall_s:.1f}s ==")
    # Fix #2 (2026-11-04 per trace analysis): print stdout tail so that cline's
    # --json error output (API errors, startup crashes) is visible to predict_one's
    # blocked/forbidden detection.  Previously only stderr was printed, so cline's
    # stdout (where --json errors go) was silently swallowed.
    if res.stdout:
        print(f"[stdout tail] ...{res.stdout[-400:]}")
    if res.stderr:
        print(f"[stderr tail] ...{res.stderr[-400:]}")

    patch = res.model_patch
    print(f"[run_single] model_patch: {len(patch)} bytes")

    if args.out_patch:
        Path(args.out_patch).write_text(patch)
        print(f"[run_single] wrote patch -> {args.out_patch}")

    if args.out_predictions:
        model_name = args.model_name or f"{res.harness}-{os.environ.get('HARNESS_MODEL', 'kimi-k2.6-cloud')}"
        pred = {"instance_id": inst["instance_id"],
                "model_name_or_path": model_name, "model_patch": patch}
        if usage:
            pred["usage"] = usage
        Path(args.out_predictions).write_text(json.dumps([pred], indent=2))
        print(f"[run_single] wrote predictions -> {args.out_predictions}")

    if base_commit:
        print(f"[run_single] cleanup: git reset --hard {base_commit}")
        reset_workdir(workdir, base_commit)

    # R1744 fix: always return 0 — patch is extracted regardless of harness rc;
    # the official SWE-bench eval will judge the patch honestly.  A non-zero
    # harness rc (API error, timeout) should not prevent the prediction from
    # being saved and evaluated.
    return 0


if __name__ == "__main__":
    sys.exit(main())
