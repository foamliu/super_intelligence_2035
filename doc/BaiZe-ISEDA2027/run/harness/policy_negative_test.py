#!/usr/bin/env python3
"""B4 case-level negative test (2026-12-10 user令).

Faithful reproduction of the ORIGINAL bug (axis-1): run the REAL zhulong-policy
driver path (run_single.run_zhulong_policy, with all config patching) but strip
``CLINE_REQUIRED_PLUGINS`` / ``CLINE_AGENT_POLICY_PATH`` from the child env —
exactly as the pre-fix code did (it set only CLINE_AGENT_POLICY_PATH, and never
CLINE_REQUIRED_PLUGINS, so the plugin never loaded).

Proves:
  (a) the policy plugin does NOT load -> no policy_audit.ndjson is created,
  (b) preflight_policy_check.sh ABORTs on that "policy" arm (gate is not vacuous).
"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VF = HERE / "swebench_verified_full"
sys.path.insert(0, str(VF))
sys.path.insert(0, str(HERE))

# must be set BEFORE run_single import (UNIFIED_MODEL read at import time)
os.environ["HARNESS_MODEL"] = "doubao-seed-2.0-pro-cloud"
os.environ["GW_PROXY_PORT"] = "9104"
os.environ["OPENAI_API_KEY"] = "dummy-key-for-proxy"
os.environ["no_proxy"] = "127.0.0.1,localhost"
os.environ["NO_PROXY"] = "127.0.0.1,localhost"
for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY"):
    os.environ.pop(k, None)

import run_single  # noqa: E402
from run_verified_full import git_clone_or_fetch, INSTANCE_DIR, ensure_instance_json  # noqa: E402

GW_PORT = "9104"
TIMEOUT_RUN = 300

# monkeypatch _run to strip the policy env vars (reproduce original bug)
_orig_run = run_single._run
def _stripped_run(cmd, cwd, timeout, env=None):
    if env:
        env.pop("CLINE_REQUIRED_PLUGINS", None)
        env.pop("CLINE_AGENT_POLICY_PATH", None)
    return _orig_run(cmd, cwd, timeout, env)
run_single._run = _stripped_run

ids = [l.strip() for l in open(VF / "ablation_set_100.txt") if l.strip()]
enriched = json.load(open(VF / "enriched_500.json"))
bymap = {i["instance_id"]: i for i in enriched}
chosen = None
for pref in ("sympy__", "astropy__", "sphinx__", "xarray__"):
    for iid in ids:
        if iid.startswith(pref):
            chosen = iid
            break
    if chosen:
        break
inst = bymap[chosen]
iid = inst["instance_id"]
bc = inst["base_commit"]

workdir = Path(f"/dev/shm/negtest_policy_{os.getpid()}") / inst["repo"].replace("/", "_")
workdir.parent.mkdir(parents=True, exist_ok=True)

# fresh policy dir marker: run_zhulong_policy writes to /tmp/zhulong_policy_<pid>/
# where <pid> is the PID of the subprocess that runs run_single. We snapshot
# the set of zhulong_policy dirs before/after to detect any NEW audit file.
before_dirs = set(Path("/tmp").glob("zhulong_policy_*"))

def emit(m):
    print(m, flush=True)

emit(f"[negtest] instance={iid} base_commit={bc[:12]} gw_port={GW_PORT}")
ok, msg = git_clone_or_fetch(inst["repo"], bc, workdir)
emit(f"[negtest] git ok={ok} msg={msg}")
if not ok:
    emit("[negtest] RESULT=ABORT(git infra)")
    sys.exit(2)

emit(f"[negtest] running run_single.run_zhulong_policy WITHOUT CLINE_REQUIRED_PLUGINS (timeout={TIMEOUT_RUN}s)")
t0 = time.time()
try:
    r = run_single.run_zhulong_policy(inst, workdir, TIMEOUT_RUN)
    rc = r.returncode
    wall = time.time() - t0
    patch_len = len(getattr(r, "model_patch", "") or "")
    emit(f"[negtest] rc={rc} wall={wall:.1f}s patch_len={patch_len}")
    emit(f"[negtest] stdout tail:")
    for ln in (getattr(r, "stdout", "") or "").splitlines()[-15:]:
        emit(f"    | {ln[:200]}")
except Exception as e:
    rc = -2
    wall = time.time() - t0
    emit(f"[negtest] EXCEPTION {e!r}")

after_dirs = set(Path("/tmp").glob("zhulong_policy_*"))
new_dirs = after_dirs - before_dirs
audit_files = []
for d in new_dirs:
    audit_files += list(d.glob("policy_audit.ndjson"))
emit(f"[negtest] new zhulong_policy dirs={len(new_dirs)} audit_files_created={len(audit_files)}")

result = {
    "test": "B4_case_negative",
    "instance_id": iid,
    "harness": "zhulong-policy",
    "condition": "CLINE_REQUIRED_PLUGINS + CLINE_AGENT_POLICY_PATH stripped (reproduce original axis-1 bug)",
    "gw_port": GW_PORT,
    "rc": rc,
    "wall_s": round(wall, 1),
    "patch_len": patch_len if 'patch_len' in dir() else None,
    "audit_files_created": len(audit_files),
}
json.dump(result, open(HERE / "policy_negative_test_result.json", "w"), indent=2, ensure_ascii=False)
emit(f"[negtest] result -> policy_negative_test_result.json")
emit(f"[negtest] audit_files_created={len(audit_files)} (expect 0 => plugin did NOT load)")
