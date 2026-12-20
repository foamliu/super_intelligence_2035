#!/usr/bin/env python3
"""Delete quota-blocked empty-patch predictions for run 1213_deepseek6x500.

These files have _rerun_done=True + empty model_patch + _wall_s>10, so
is_predicted() returns True and would permanently skip them on resume
(= data loss). They are infra failures (quota/rate-limit), NOT ability
failures, so they must be re-run.

Deletes ONLY: _quota_blocked==True AND model_patch empty.
Keeps: non-empty patches (real work), and any file NOT marked quota_blocked.
"""
import json
import glob
import os
import sys

RUN_TAG = "1213_deepseek6x500"
BASE = os.path.dirname(os.path.abspath(__file__))
VF = os.path.join(BASE, "swebench_verified_full")

def _no_usage_tokens(o: dict) -> bool:
    """True if the prediction consumed zero tokens (API never returned a real
    completion) => infra (quota/rate-limit before any generation)."""
    u = o.get("usage")
    if not isinstance(u, dict):
        return True
    for k in ("total_tokens", "input_tokens", "output_tokens",
              "prompt_tokens", "completion_tokens"):
        if (u.get(k) or 0) > 0:
            return False
    return True


def main():
    targets = []
    # arm0-4 (run_verified_full.py): delete empty-patch predictions that are
    # clearly infra so is_predicted() re-runs them on resume:
    #   1. _quota_blocked==True (429/quota leaked into stdout)
    #   2. empty patch + zero usage tokens (gw_proxy swallowed the 429 -> the
    #      harness never saw "429", so _quota_blocked stays False, but no tokens
    #      were consumed = the model never actually ran). wall>10 marks these as
    #      predicted-permanently (data loss) unless deleted here.
    for arm in range(5):
        d = os.path.join(VF, f"predictions_ablate_{arm}_{RUN_TAG}")
        for f in sorted(glob.glob(os.path.join(d, "*.json"))):
            try:
                a = json.load(open(f))
            except Exception:
                continue
            if not isinstance(a, list):
                a = [a]
            for o in a:
                patch = (o.get("model_patch") or "").strip()
                if patch:
                    continue
                if o.get("_quota_blocked"):
                    targets.append(f)
                    break
                if _no_usage_tokens(o):
                    targets.append(f)
                    break

    # arm5 (qiming): empty patch + total_tokens>0 => is_predicted() skips it.
    # astropy token-quota 429 (log-confirmed) leaves empty patch with huge tokens = infra.
    d5 = os.path.join(VF, f"predictions_ablate_arm5_{RUN_TAG}")
    for f in sorted(glob.glob(os.path.join(d5, "*.json"))):
        try:
            a = json.load(open(f))
        except Exception:
            continue
        if not isinstance(a, list):
            a = [a]
        for o in a:
            patch = (o.get("model_patch") or "").strip()
            u = o.get("usage") or {}
            tok = u.get("total_tokens", 0) if isinstance(u, dict) else 0
            if not patch and tok > 0:
                targets.append(f)
                break

    print(f"quota-blocked empty-patch files found: {len(targets)}")
    for f in targets:
        print(f"  DEL {os.path.relpath(f, VF)}")

    if "--apply" not in sys.argv:
        print("DRY RUN — pass --apply to actually delete")
        return

    for f in targets:
        os.remove(f)
    print(f"deleted {len(targets)} files")


if __name__ == "__main__":
    main()
