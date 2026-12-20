#!/usr/bin/env python3
"""A-shard fresh-diff r2029: afresh_uniq.tsv vs 4-shard ledger, A-leaning produce filter."""
import os, re

BENCH = "/nasdata/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/benchmark"

exc = set()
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
        exc.add(slug)

A_KW = re.compile(r'verilog|rtl|vcs|dc_shell|synthesis|innovus|primetime|pt_shell|sdc|design_compiler|formality|verilint|spyglass|sta|dft|coverage|vivado|yosys|openroad|lec|lint|icc2|icc|netlist|synopsys|makefile|perl|tcl|cadence', re.I)
CD_KW = re.compile(r'virtuoso|hspice|spectre|calibre|aether|pex|skill|cosmos|waveview|spectrum|cdl|siliconsmart|ngspice|custom_sim|assura|laker|transistor|cmos|analog|schematic|mixed', re.I)
DUP_USERS = re.compile(r'wellesc|tongfanl|lorikx|jason17w|e0039602|alan3zh|e0047472|e0018687|reedchen|jcgu|chuanqiz|shaoyou|jialeshan|jolinz|e0046913|e0049233|e0046952|dsgao|yiyangx|shaoli|e0039602', re.I)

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

rows = []
for line in open(os.path.join(BENCH, "designflow/_afresh_uniq_r2029.tsv")):
    parts = line.rstrip("\n").split("\t")
    if len(parts) < 5:
        continue
    mc, sess, user, host, kw = parts[0], parts[1], parts[2], parts[3], parts[4]
    try:
        mc_i = int(mc)
    except:
        continue
    slug = re.sub(r'\.(messages\.json|messages\.archive|compaction\.json|compaction\.archive)$', '', sess)
    if slug in exc or sess in exc:
        continue
    d = kw_pairs(kw)
    total = sum(d.values())
    if total == 0:
        continue
    a_count = sum(v for k, v in d.items() if A_KW.search(k))
    cd_count = sum(v for k, v in d.items() if CD_KW.search(k))
    ratio = a_count / total
    # A-leaning: A kw must dominate, C/D must not exceed A
    if ratio < 0.40:
        continue
    if cd_count > a_count:
        continue
    dup = bool(DUP_USERS.search(user))
    rows.append((dup, mc_i, ratio, sess, user, host, kw))

rows.sort(key=lambda r: (r[0], -r[1]))
fresh = [r for r in rows if not r[0]]
print(f"# A-leaning fresh produce candidates: {len(rows)} total, {len(fresh)} non-dup-family")
print(f"# {'fl':<3} {'mc':>4} {'rat':>5} {'session':<42} {'user':<14} {'host':<14} keywords")
for dup, mc, ratio, sess, user, host, kw in rows[:60]:
    flag = "DUP" if dup else "   "
    print(f"{flag:<3} {mc:>4} {ratio:>5.2f} {sess:<42} {user:<14} {host:<14} {kw[:80]}")
