#!/usr/bin/env python3
"""§4.9 anti-hardcode Q2 survey for Check-family cases (shard C) — r1553."""
import json, os, re, glob

CASES_DIR = "/nasdata/app.e0031982/code/EDA-Flow-Bench/benchmarks/EDA-Eval-DesignFlow/cases/C"
REF_DIR   = "/nasdata/app.e0031982/code/EDA-Flow-Bench/benchmarks/EDA-Eval-DesignFlow/reference"

def k_count(rationale):
    m = re.match(r"(\d+)\s*条断言", rationale or "")
    return int(m.group(1)) if m else 0

rows = []
cases = sorted(glob.glob(os.path.join(CASES_DIR, "*Check-*.json")))
for cp in cases:
    name = os.path.basename(cp).replace("EDA-Eval-DesignFlow-","").replace(".json","")
    try:
        d = json.load(open(cp))
    except Exception as e:
        rows.append((name,"JSON-ERR","","","","","",""))
        continue
    md = d.get("metadata",{})
    jl = ",".join(md.get("judge_layers",[]))
    rat = md.get("test_rationale","")
    k = k_count(rat)
    tid = d.get("task_id","")
    check_path = os.path.join(REF_DIR, tid, "check.py")
    src = ""
    if os.path.exists(check_path):
        src = open(check_path, errors="replace").read()
    flags = []
    has_subprocess = bool(re.search(r"subprocess\.(run|Popen|call|check)|os\.system|os\.popen", src))
    if not has_subprocess:
        flags.append("NO-SUBPROCESS")
    if re.search(r"assert\s+['\"].{1,40}['\"]\s+in\s+(content|text|out|data|s\b)", src):
        flags.append("PRESENCE-SUBSTR")
    if re.search(r"\bmock\b|_MOCK_VALUES|\bstub_|stub_count|stub_pin", src, re.I):
        flags.append("MOCK/STUB")
    n_assert = len(re.findall(r"\bassert\b", src))
    n_raise = len(re.findall(r"raise AssertionError", src))
    has_importlib = bool(re.search(r"importlib|sys\.modules|__import__", src))
    has_oracle = bool(re.search(r"oracle|_expected|exp_|ref_|_recompute|_rederive|_derive", src, re.I))
    has_exact = bool(re.search(r"==\s|!=\s|\.get\(['\"]\w+['\"]\)\s*==|exact", src))
    flags2 = []
    if has_importlib: flags2.append("MODULE-IMPORT")
    if has_oracle: flags2.append("ORACLE")
    if has_exact: flags2.append("EXACT-CMP")
    rows.append((name, jl, str(k), str(n_assert), str(n_raise), ",".join(flags) or "clean", ",".join(flags2)))

print(f"{'case':<40} {'jl':<16} {'k':>3} {'asrt':>4} {'raise':>5}  flags                flags2")
print("-"*130)
flagged = 0
for r in rows:
    name,jl,k,asrt,raise_,flags,flags2 = r
    if flags != "clean":
        flagged += 1
    print(f"{name:<40} {jl:<16} {k:>3} {asrt:>4} {raise_:>5}  {flags:<20} {flags2}")
print("-"*130)
print(f"TOTAL {len(rows)} cases, flagged {flagged}")
