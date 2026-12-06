#!/usr/bin/env python3
"""D-shard fresh-diff r2291: fresh_candidates.tsv vs 4-shard ledger, D-pure filter. mc>=5."""
import os, re

BENCH = "/nasdata/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/benchmark"

exc = set()
for sh in ["A", "B", "C", "D"]:
    p = os.path.join(BENCH, f"designflow/trace_ledger_{sh}.tsv")
    if not os.path.exists(p):
        continue
    for line in open(p):
        parts = line.rstrip("\n").split("\t")
        if len(parts) < 1:
            continue
        s = parts[0].strip()
        if not s:
            continue
        slug = re.sub(r'\.(messages\.json|messages\.archive|compaction\.json|compaction\.archive)$', '', s)
        exc.add(slug)

D_KW = re.compile(r'netlist|waveview|schematic|analog|waveform|spectrum|cosmos|spiros|cdl|spice|hspice|finesim|spectre|ngspice|transistor|cmos|mixed|fsdb|verdi|vcd', re.I)
NOND_KW = re.compile(r'verilog|rtl|vcs|dc_shell|synthesis|innovus|primetime|pt_shell|sdc|design_compiler|formality|verilint|spyglass|sta|dft|coverage|vivado|yosys|openroad|lec|lint|icc2|icc|calibre|virtuoso|aether|pex|skill|assura|laker|siliconsmart|makefile|perl|tcl', re.I)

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
seen_slugs = set()
for line in open(os.path.join(BENCH, "designflow/fresh_candidates.tsv")):
    parts = line.rstrip("\n").split("\t")
    if len(parts) < 7:
        continue
    sid, host, user, mc_s, first_kw, sess, kw = parts[0], parts[1], parts[2], parts[3], parts[4], parts[5], parts[6]
    try:
        mc_i = int(mc_s)
    except:
        continue
    if mc_i < 5:
        continue
    slug = re.sub(r'\.(messages\.json|messages\.archive|compaction\.json|compaction\.archive)$', '', sess)
    if slug in exc or sess in exc:
        continue
    if slug in seen_slugs:
        continue
    seen_slugs.add(slug)
    d = kw_pairs(kw)
    total = sum(d.values())
    if total == 0:
        continue
    d_count = sum(v for k, v in d.items() if D_KW.search(k))
    nond_count = sum(v for k, v in d.items() if NOND_KW.search(k))
    if d_count == 0:
        continue
    if nond_count > d_count:
        continue
    ratio = d_count / total
    rows.append((mc_i, ratio, d_count, nond_count, sess, user, host, kw))

rows.sort(key=lambda r: (-r[0], -r[1]))
print(f"# D-pure fresh candidates (mc>=5, D kw dominates): {len(rows)} truly-remaining")
print(f"# {'mc':>4} {'rat':>5} {'D':>4} {'nD':>4} {'session':<44} {'user':<14} {'host':<14} keywords")
for mc, ratio, dc, nc, sess, user, host, kw in rows[:30]:
    print(f"{mc:>4} {ratio:>5.2f} {dc:>4} {nc:>4} {sess:<44} {user:<14} {host:<14} {kw[:90]}")
