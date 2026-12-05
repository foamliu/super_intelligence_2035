#!/usr/bin/env python3
"""A-shard fresh produce-candidate picker (r2029).
Reads _adom_unique.tsv, diffs vs 4-shard ledger, filters A-leaning produce-like."""
import os, re

BENCH = "/nasdata/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/benchmark"

# 1. Load all 4-shard ledger slugs (de-suffixed)
excluded = set()
for sh in ["A", "B", "C", "D"]:
    p = os.path.join(BENCH, f"designflow/trace_ledger_{sh}.tsv")
    if not os.path.exists(p):
        continue
    for line in open(p):
        parts = line.rstrip("\n").split("\t")
        if len(parts) < 6:
            continue
        s = parts[0].strip()
        if not s:
            continue
        slug = re.sub(r'\.(messages\.json|messages\.archive|compaction\.json|compaction\.archive)$', '', s)
        excluded.add(slug)
        excluded.add(s)

# 2. A-leaning keyword regex (digital/verification/pnr_signoff/eda_other produce)
A_KW = re.compile(r'verilog|rtl|vcs|dc_shell|synthesis|innovus|primetime|pt_shell|sdc|design_compiler|formality|verilint|spyglass|sta|dft|coverage|vivado|yosys|openroad|lec|lint|icc2|icc|netlist|synopsys|cadence|makefile|perl|tcl', re.I)
# C/D dominant — exclude if these dominate
CD_KW = re.compile(r'virtuoso|hspice|spectre|calibre|aether|pex|skill|cosmos|waveview|spectrum|cdl|transistor|mixed|pdk|assura|calibredrv|laker|custom_sim|siliconsmart|ngspice', re.I)

def kw_pairs(kw_str):
    d = {}
    for tok in kw_str.split(';'):
        tok = tok.strip()
        if not tok or ':' not in tok:
            continue
        k, v = tok.rsplit(':', 1)
        try:
            d[k] = int(v)
        except:
            pass
    return d

def a_ratio(kw_str):
    d = kw_pairs(kw_str)
    total = sum(d.values())
    if total == 0:
        return 0.0, 0
    a = sum(v for k, v in d.items() if A_KW.search(k))
    return a / total, a

# 3. Known dup families / over-mined users to deprioritize
DUP_USERS = re.compile(r'wellesc|tongfanl|lorikx|jason17w|e0039602|alan3zh|e0047472|e0018687', re.I)

rows = []
with open(os.path.join(BENCH, "designflow/_adom_unique.tsv")) as f:
    for line in f:
        parts = line.rstrip("\n").split("\t")
        if len(parts) < 7:
            continue
        col1, sess, user, host, col5, col6, kw = parts[0], parts[1], parts[2], parts[3], parts[4], parts[5], parts[6]
        slug = re.sub(r'\.(messages\.json|messages\.archive|compaction\.json|compaction\.archive)$', '', sess)
        if slug in excluded or sess in excluded:
            continue
        # mc proxy: col5 (top keyword count) — use as match_count
        try:
            mc = int(col5)
        except:
            mc = 0
        if mc < 15 or mc > 200:
            continue
        ratio, a_count = a_ratio(kw)
        if ratio < 0.45:
            continue
        # exclude C/D-dominated
        cd_count = sum(v for k, v in kw_pairs(kw).items() if CD_KW.search(k))
        if cd_count > a_count:
            continue
        dup_flag = bool(DUP_USERS.search(user))
        rows.append((dup_flag, mc, ratio, sess, user, host, kw))

# sort: fresh (non-dup) first, then by mc descending within band
rows.sort(key=lambda r: (r[0], -r[1]))
fresh = [r for r in rows if not r[0]]
print(f"# fresh produce candidates (A-leaning, mc 15-200, ratio>=0.45): {len(rows)} total, {len(fresh)} non-dup-family")
print(f"# {'dup':<3} {'mc':>4} {'ratio':>5} {'session':<40} {'user':<14} {'host':<14} keywords")
for dup_flag, mc, ratio, sess, user, host, kw in rows[:50]:
    flag = "DUP" if dup_flag else "   "
    print(f"{flag:<3} {mc:>4} {ratio:>5.2f} {sess:<40} {user:<14} {host:<14} {kw[:90]}")
