#!/usr/bin/env python3
"""r2486 stop-loss (.75 infra-block r2460-r2486): batch-run negative_selftest.py
for unaudited D shard cases that have one. Extends anti_hardcode_audit_all.tsv D
coverage beyond 517/827. Pure-local, no .75 needed.

For each case:
  - run `python3 negative_selftest.py` in the reference dir
  - capture rc + tail of output
  - classify: PASS (rc=0 + all-fail signal) / GAP (rc!=0 or any-neg-passed) / REVIEW
  - append a row to anti_hardcode_audit_all.tsv (shard=D)
"""
import os, subprocess, sys, re, json, glob, time

REF_DIR = "/nasdata/app.e0031982/code/EDA-Flow-Bench/benchmarks/EDA-Eval-DesignFlow/reference"
CASES_DIR = "/nasdata/app.e0031982/code/EDA-Flow-Bench/benchmarks/EDA-Eval-DesignFlow/cases/D"
AUDIT_TSV = "/nasdata/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/benchmark/designflow/anti_hardcode_audit_all.tsv"

BATCH = int(sys.argv[1]) if len(sys.argv) > 1 else 25
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0  # skip first OFFSET batch-ready


def k_from_rationale(tid):
    p = os.path.join(CASES_DIR, tid + ".json")
    if not os.path.exists(p):
        return ""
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
        return "GAP", "batch-selftest rc=%d GAP-FAKEPASS | " + _last_line(out)
    if re.search(r"all_neg.*fail|all negatives fail|neg_rc=0|all_fail=true|all_negatives_fail|all neg fail|all-fail|all negatives? fail|neg_rc=0\b", o):
        return "PASS", "batch-selftest rc=0 OK | " + _last_line(out)
    if "unexpected pass" in o or "unexpectedly passed" in o or "some unexpected pass" in o:
        return "GAP", "batch-selftest rc=0 GAP-FAKEPASS | " + _last_line(out)
    if re.search(r"unexpected pass|unexpectedly passed|some unexpected pass|fake.*pass|neg.*pass|did not fail", o):
        return "GAP", "batch-selftest rc=0 GAP-FAKEPASS | " + _last_line(out)
    if re.search(r"all ok|all green|all good|all pass|selftest ok|selftest pass|all neg|all_fail|all-fail|neg_rc=0|all negatives|correctly fail|fail\(correct|fail_correct|fail \(expected|fail\(ok|fail ->|-> fail|fails=\[|all 3 neg|all 4 neg|all 5 neg", o):
        return "PASS", "batch-selftest rc=0 OK | " + _last_line(out)
    n_expected = len(re.findall(r"fail \(expected\)|fail\(ok\)|fail ->|-> fail|fails=\[|fail\(correct|correctly fail", o))
    if n_expected >= 3:
        return "PASS", "batch-selftest rc=0 OK | " + _last_line(out)
    return "REVIEW", "batch-selftest rc=0 REVIEW | " + _last_line(out)


def _last_line(out):
    lines = [l for l in out.splitlines() if l.strip()]
    return lines[-1][:140] if lines else ""


# load existing audit case_ids to avoid dup append
existing = set()
with open(AUDIT_TSV) as f:
    next(f)
    for line in f:
        parts = line.rstrip("\n").split("\t")
        if len(parts) >= 2:
            existing.add(parts[1])

# find batch-ready unaudited active D cases
ready = []
for f in sorted(glob.glob(CASES_DIR + "/*.json")):
    tid = os.path.basename(f)[:-5]
    if tid in existing:
        continue
    try:
        d = json.load(open(f))
    except Exception:
        continue
    if d.get("metadata", {}).get("status") == "retired" or d.get("status") == "retired":
        continue
    ref = os.path.join(REF_DIR, tid)
    if os.path.isfile(os.path.join(ref, "negative_selftest.py")):
        ready.append(tid)

print("batch-ready unaudited active D cases:", len(ready))
sel = ready[OFFSET:OFFSET + BATCH]
print("processing %d (offset=%d):" % (len(sel), OFFSET))
for t in sel:
    print("  ", t)
print("=" * 60)

results = []
gap_list = []
t_start = time.time()
for i, tid in enumerate(sel):
    ref = os.path.join(REF_DIR, tid)
    st = os.path.join(ref, "negative_selftest.py")
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, "negative_selftest.py"],
                           capture_output=True, text=True, timeout=120, cwd=ref)
        rc, out, err = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        rc, out, err = -1, "", "TIMEOUT 120s"
    except Exception as e:
        rc, out, err = -1, "", str(e)
    dt = time.time() - t0
    verdict, note = classify(rc, out + "\n" + err)
    k = k_from_rationale(tid)
    row = ["D", tid, k, "y", "y", "-", "-", "-", verdict, note]
    results.append(row)
    if verdict == "GAP":
        gap_list.append(tid)
    print("[%2d/%d] %s  rc=%d  %s  (%.1fs)" % (i + 1, len(sel), tid, rc, verdict, dt))

print("=" * 60)
print("batch done in %.1fs" % (time.time() - t_start))
n_pass = sum(1 for r in results if r[8] == "PASS")
n_gap = sum(1 for r in results if r[8] == "GAP")
n_review = sum(1 for r in results if r[8] == "REVIEW")
print("PASS=%d GAP=%d REVIEW=%d" % (n_pass, n_gap, n_review))
if gap_list:
    print("GAP cases:")
    for g in gap_list:
        print("  ", g)

# append to audit TSV with fcntl lock
import fcntl
with open(AUDIT_TSV, "a") as fa:
    fcntl.flock(fa.fileno(), fcntl.LOCK_EX)
    for row in results:
        fa.write("\t".join(str(x) for x in row) + "\n")
    fcntl.flock(fa.fileno(), fcntl.LOCK_UN)
print("appended %d rows to %s" % (len(results), os.path.basename(AUDIT_TSV)))
