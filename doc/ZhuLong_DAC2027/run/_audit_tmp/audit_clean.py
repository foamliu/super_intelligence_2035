#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from datetime import datetime

LITE_TSV = "/nasdata/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/benchmark/designflow/lite_health_all.tsv"
CHG_TSV  = "/nasdata/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/benchmark/designflow/live_eval_changes.tsv"

def read_tsv(path):
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    if not lines:
        return [], []
    header = lines[0].split("\t")
    rows = [ln.split("\t") for ln in lines[1:] if ln.strip()]
    return header, rows

def main():
    h_lite, r_lite = read_tsv(LITE_TSV)
    h_chg,  r_chg  = read_tsv(CHG_TSV)
    lite_ids = set(r[0].strip() for r in r_lite if r and r[0].strip())
    print(f"== lite_health_all.tsv ==")
    print(f"data rows: {len(r_lite)} | unique case_ids: {len(lite_ids)}")
    print(f"== live_eval_changes.tsv ==")
    print(f"data rows: {len(r_chg)}")

    idx = {name:i for i,name in enumerate(h_chg)}
    c_ts, c_shard, c_cid, c_change, c_jlb, c_jla, c_rc, c_reason = (idx[k] for k in ["ts","shard","case_id","change","jl_before","jl_after","repo_commit","reason"])

    in_lite_rows, not_in_lite_rows = [], []
    for r in r_chg:
        cid = r[c_cid].strip()
        (in_lite_rows if cid in lite_ids else not_in_lite_rows).append(r)
    print(f"\n== Cross-reference ==")
    print(f"total change rows: {len(r_chg)}")
    print(f"  in Lite-500 : {len(in_lite_rows)}")
    print(f"  not in Lite-500 (non-Lite pool): {len(not_in_lite_rows)}")

    def parse_ts(s):
        try:
            return datetime.strptime(s[:16], "%Y-%m-%dT%H:%M")
        except Exception:
            return None
    in_lite_sorted = sorted(in_lite_rows, key=lambda r: parse_ts(r[c_ts]) or datetime.min)
    print(f"\n== First & last Lite-500 change ==")
    if in_lite_sorted:
        f0 = in_lite_sorted[0]; l0 = in_lite_sorted[-1]
        print(f"FIRST in Lite-500: ts={f0[c_ts]} shard={f0[c_shard]} case_id={f0[c_cid]} change={f0[c_change]} jl_before={f0[c_jlb]} jl_after={f0[c_jla]} commit={f0[c_rc]}")
        print(f"LAST  in Lite-500: ts={l0[c_ts]} shard={l0[c_shard]} case_id={l0[c_cid]} change={l0[c_change]} jl_before={l0[c_jlb]} jl_after={l0[c_jla]} commit={l0[c_rc]}")
        print(f"  reason(excerpt 300c): {l0[c_reason][:300]}")

    cutoff = datetime(2026, 11, 28, 0, 0)
    recent = [r for r in in_lite_sorted if (parse_ts(r[c_ts]) or datetime.min) >= cutoff]
    print(f"\n== Lite-500 changes since 2026-11-28 00:00 (last ~48h) ==")
    print(f"count: {len(recent)}")
    for r in recent:
        print(f"  {r[c_ts]} | {r[c_shard]} | {r[c_cid]} | {r[c_change]} | {r[c_jlb]} -> {r[c_jla]} | {r[c_rc]}")

    all_recent = [r for r in r_chg if (parse_ts(r[c_ts]) or datetime.min) >= cutoff]
    print(f"\n== ALL changes (any case) since 2026-11-28 00:00 ==")
    print(f"count: {len(all_recent)}")
    print(f"  of which in Lite-500: {len(recent)} | not in Lite-500: {len(all_recent)-len(recent)}")

    print(f"\n== Lite-500 changes that touch check (keyword 'check' in change col) ==")
    check_touch = [r for r in in_lite_rows if "check" in r[c_change].lower()]
    print(f"count: {len(check_touch)}")
    for r in check_touch[-12:]:
        print(f"  {r[c_ts]} | {r[c_shard]} | {r[c_cid]} | change={r[c_change]}")

    # Per-shard distribution of in-lite changes
    from collections import Counter
    shard_cnt = Counter(r[c_shard] for r in in_lite_rows)
    print(f"\n== in-Lite-500 changes per shard ==")
    for s,n in sorted(shard_cnt.items()):
        print(f"  shard {s}: {n}")

if __name__ == "__main__":
    main()
