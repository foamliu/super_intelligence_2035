#!/usr/bin/env python3
"""r1722 stop-loss pivot: batch-run negative_selftest.py for unaudited C shard cases.

Goal: extend the C row of anti_hardcode_audit_all.tsv beyond the 2 spot-checks
(DrcCloseOpenSwap r1481, CalibreOverlapArea r1721) by running the per-case
negative_selftest.py harness for a sample of C cases that still have one.

For each case:
  - run `python3 negative/negative_selftest.py` in the reference dir
  - capture rc + tail of output
  - classify: PASS (rc=0 + all-fail signal) / GAP (rc!=0 or any-neg-passed)
  - append a row to anti_hardcode_audit_all.tsv
"""
import os, subprocess, sys, re, json, glob

REF_DIR = "/nasdata/app.e0031982/code/EDA-Flow-Bench/benchmarks/EDA-Eval-DesignFlow/reference"
CASES_DIR = "/nasdata/app.e0031982/code/EDA-Flow-Bench/benchmarks/EDA-Eval-DesignFlow/cases/C"
AUDIT_TSV = "/nasdata/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/benchmark/designflow/anti_hardcode_audit_all.tsv"

# Already-audited C cases (skip)
ALREADY = {"EDA-Eval-DesignFlow-DrcCloseOpenSwap-001",
           "EDA-Eval-DesignFlow-CalibreOverlapArea-001"}

# candidate sample (passed via argv or default small set)
SAMPLE = sys.argv[1:] or [
    "EDA-Eval-DesignFlow-GdsRectGen-001",
    "EDA-Eval-DesignFlow-DrcRuleClassify-001",
    "EDA-Eval-DesignFlow-PwrFillAgentGen-001",
    "EDA-Eval-DesignFlow-SvrfPvrsRuleTranslate-001",
    "EDA-Eval-DesignFlow-PcellFinder-001",
    "EDA-Eval-DesignFlow-ImplantFillLayerPlan-001",
]

def k_from_rationale(tid):
    p = os.path.join(CASES_DIR, tid + ".json")
    if not os.path.exists(p): return ""
    try:
        d = json.load(open(p))
    except Exception:
        return ""
    rat = d.get("metadata", {}).get("test_rationale", "")
    m = re.match(r"(\d+)\s*条断言", rat)
    return m.group(1) if m else ""

def classify(rc, out):
    o = out.lower()
    if rc != 0:
        return "GAP", "batch-selftest rc=%d" % rc
    # signals that all negatives failed
    if re.search(r"all_neg.*fail|all negatives fail|neg_rc=0|all_fail=true|all_negatives_fail|all neg fail|all-fail|all negatives? fail", o):
        return "PASS", "batch-selftest rc=0 OK | " + _last_line(out)
    if "unexpected pass" in o or "unexpectedly passed" in o:
        return "GAP", "batch-selftest rc=0 GAP-FAKEPASS | " + _last_line(out)
    # fallback: rc=0 but no clear signal -> assume OK if "fail (expected)" repeats
    n_expected = len(re.findall(r"fail \(expected\)|fail\(ok\)|fail ->", o))
    if n_expected >= 3:
        return "PASS", "batch-selftest rc=0 OK | " + _last_line(out)
    return "REVIEW", "batch-selftest rc=0 REVIEW | " + _last_line(out)

def _last_line(out):
    lines = [l for l in out.splitlines() if l.strip()]
    return lines[-1][:120] if lines else ""

# load existing audit case_ids to avoid dup append
existing = set()
with open(AUDIT_TSV) as f:
    next(f)  # header
    for line in f:
        parts = line.rstrip("\n").split("\t")
        if len(parts) >= 2:
            existing.add(parts[1])

results = []
for tid in SAMPLE:
    if tid in ALREADY:
        print("SKIP (already audited):", tid)
        continue
    if tid in existing:
        print("SKIP (in audit tsv):", tid)
        continue
    ref = os.path.join(REF_DIR, tid)
    st = os.path.join(ref, "negative", "negative_selftest.py")
    if not os.path.exists(st):
        print("SKIP (no selftest):", tid)
        continue
    try:
        proc = subprocess.run([sys.executable, "negative/negative_selftest.py"],
                              cwd=ref, capture_output=True, text=True, timeout=90)
        out = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    except subprocess.TimeoutExpired:
        results.append((tid, "GAP", "batch-selftest TIMEOUT 90s"))
        print("TIMEOUT:", tid)
        continue
    verdict, note = classify(proc.returncode, out)
    k = k_from_rationale(tid)
    # Without parsing selftest internals we cannot attribute FAIL to a specific
    # negative (print_only / core_deleted / hardcode_a). Mark each as the overall
    # verdict; the 判定 column carries the authoritative result.
    row = ["C", tid, k, "y", "y", verdict, verdict, verdict, verdict, note]
    results.append(row)
    print("%-50s k=%-3s -> %s | %s" % (tid, k, verdict, note))

# append to audit tsv
if results:
    with open(AUDIT_TSV, "a") as f:
        for r in results:
            # pad to 10 columns
            while len(r) < 10: r.append("")
            f.write("\t".join(str(x) for x in r) + "\n")
    print("\nAppended %d rows to %s" % (len(results), AUDIT_TSV))
else:
    print("\nNo new rows to append.")
