#!/usr/bin/env python3
"""Reliable re-verification of GAP/REVIEW D cases.
Primary signal: negative_selftest.py exit code.
  rc=0  -> selftest considers all-OK (all neg FAIL, ref PASS) -> PASS (anti-hardcode OK)
  rc!=0 -> inspect output to distinguish: hole (neg passes) vs broken-ref vs infra
"""
import os, subprocess, sys, re, json
from collections import Counter

REF_DIR = "/nasdata/app.e0031982/code/EDA-Flow-Bench/benchmarks/EDA-Eval-DesignFlow/reference"
AUDIT_TSV = "/nasdata/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/benchmark/designflow/anti_hardcode_audit_all.tsv"

targets = []
with open(AUDIT_TSV) as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 10 and p[0] == "D" and p[8] in ("GAP", "REVIEW"):
            targets.append((p[1], p[8], p[9]))
print("verifying %d GAP/REVIEW D cases (rc-based)" % len(targets))

def _last(out):
    lines = [l for l in out.splitlines() if l.strip()]
    return lines[-1][:130] if lines else ""

def classify_rc(rc, out):
    o = out.lower()
    if rc == 0:
        # selftest exited clean -> all neg FAIL + ref PASS per selftest contract
        return "PASS", "VERIFY rc=0 OK | " + _last(out)
    # rc!=0: distinguish hole vs broken-ref vs infra
    # hole = a negative/fake actually passed check
    hole_pats = [
        r"unexpected pass", r"did not fail", r"fake.*pass(ed)?\b(?!.*\b0\b)",
        r"passed=True", r"correctly fails: false", r"all negatives fail: false",
        r"checker hole", r"leak detected", r"false positive",
        r"neg.*pass(ed)?\b.*\b[1-9]\b",  # "negatives passed: 1"
    ]
    for pat in hole_pats:
        m = re.search(pat, o)
        if m:
            return "GAP", "VERIFY GAP (rc=%d) | %s | " % (rc, m.group(0)) + _last(out)
    # broken ref
    if re.search(r"ref.*not.*pass|reference.*fail|ref.*did not|gold.*fail|ref.*error", o):
        return "REVIEW-BROKENREF", "VERIFY rc=%d broken-ref | " % rc + _last(out)
    # infra/timeout/import
    if re.search(r"timeout|moduleerror|importerror|filenotfound|permission|traceback", o):
        return "REVIEW-INFRA", "VERIFY rc=%d infra | " % rc + _last(out)
    return "REVIEW", "VERIFY rc=%d other | " % rc + _last(out)

results = {}
for i, (tid, old_v, old_note) in enumerate(targets):
    ref = os.path.join(REF_DIR, tid)
    st = os.path.join(ref, "negative_selftest.py")
    if not os.path.isfile(st):
        results[tid] = ("REVIEW-NOST", "NO negative_selftest.py (§4.4 gap)")
        continue
    try:
        r = subprocess.run([sys.executable, "negative_selftest.py"],
                           capture_output=True, text=True, timeout=120, cwd=ref)
        rc, out = r.returncode, r.stdout + "\n" + r.stderr
    except subprocess.TimeoutExpired:
        rc, out = -1, "TIMEOUT"
    except Exception as e:
        rc, out = -1, str(e)
    v, n = classify_rc(rc, out)
    results[tid] = (v, n)
    if (i + 1) % 25 == 0:
        print("  %d/%d" % (i + 1, len(targets)))

c = Counter(v for v, _ in results.values())
print("=" * 60)
print("reclassified:", dict(c))
gaps = [(t, n) for t, (v, n) in results.items() if v == "GAP"]
if gaps:
    print("GENUINE GAPs (%d):" % len(gaps))
    for t, n in gaps:
        print("  ", t, "|", n[:110])
broken = [(t, n) for t, (v, n) in results.items() if "BROKENREF" in v]
if broken:
    print("BROKEN-REF (%d):" % len(broken))
    for t, n in broken:
        print("  ", t, "|", n[:110])

out_path = os.path.join(os.path.dirname(AUDIT_TSV), "_ah_verify_r2486_results.json")
with open(out_path, "w") as fa:
    json.dump({t: {"verdict": v, "note": n} for t, (v, n) in results.items()}, fa, indent=1)
print("saved:", out_path)
