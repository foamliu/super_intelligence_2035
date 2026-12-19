#!/usr/bin/env python3
"""Compute fresh D-pure candidates with ratio>=0.55 filter."""
import sys, os, re

BENCH = "/nasdata/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/benchmark"

# 1. Load all 4-shard ledger sessions
excluded = set()
for sh in ["A", "B", "C", "D"]:
    path = os.path.join(BENCH, f"designflow/trace_ledger_{sh}.tsv")
    with open(path) as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 6:
                continue
            sess = parts[0].strip()
            if not sess:
                continue
            slug = re.sub(r'\.(messages\.json|messages\.archive|compaction\.json|compaction\.archive)$', '', sess)
            excluded.add(slug)
            excluded.add(sess)

# 2. D-pure: D keywords must dominate (ratio>=0.55 of total keyword count)
# D domain keywords (netlist/waveform/analog_context/schematic_netlist)
D_KW = re.compile(r'waveview|cosmos|skill|netlist|spiros|spectrum|analog|schematic|cdl|verilog|rtl|cellview|dbget|dbopen|\.spi|mixed.signal|transistor|lib\.defs', re.I)
D_EXCLUDE = re.compile(r'hspice|finesim|siliconsmart|spectre|ngspice|custom_sim', re.I)

def kw_pairs(kw_str):
    """Parse 'drc:756;aether:662;...' into dict."""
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

def is_d_pure(kw_str, ratio_thresh=0.55):
    if D_EXCLUDE.search(kw_str):
        return False
    d = kw_pairs(kw_str)
    total = sum(d.values())
    if total == 0:
        return False
    # D keyword count
    d_count = 0
    for k, v in d.items():
        if D_KW.search(k):
            d_count += v
    ratio = d_count / total
    # must have at least one of the core D triggers
    if not re.search(r'waveview|cosmos|skill|netlist|spiros|spectrum|analog|schematic', kw_str, re.I):
        return False
    return ratio >= ratio_thresh

# 3. Read r2042 fresh pool
pool = []
with open(os.path.join(BENCH, "designflow/_dpure_fresh_r2042.tsv")) as f:
    for line in f:
        parts = line.rstrip("\n").split("\t")
        if len(parts) < 5:
            continue
        sess, user, host, mc, kw = parts[0], parts[1], parts[2], parts[3], parts[4]
        try:
            mc_i = int(mc)
        except:
            continue
        slug = re.sub(r'\.(messages\.json|messages\.archive|compaction\.json|compaction\.archive)$', '', sess)
        if slug in excluded or sess in excluded:
            continue
        if not is_d_pure(kw, 0.55):
            continue
        d = kw_pairs(kw)
        total = sum(d.values())
        d_count = sum(v for k, v in d.items() if D_KW.search(k))
        ratio = d_count / total if total else 0
        pool.append((mc_i, ratio, user, host, sess, kw))

pool.sort(key=lambda x: (-x[0]))
print(f"fresh D-pure (ratio>=0.55) candidates: {len(pool)}", file=sys.stderr)
print("mc\tratio\tuser\thost\tsession\tkeywords")
for mc, ratio, user, host, sess, kw in pool[:30]:
    print(f"{mc}\t{ratio:.2f}\t{user}\t{host}\t{sess}\t{kw}")
