#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compute r40 closeout: tallies, McNemar vs r39, shard breakdown, regressions,
plus Lite-only CLEAN/MIXED audit (commits_touching_lite + live_eval_changes window)."""
import json, os, sys, csv
from collections import defaultdict
from math import comb

BENCH = "/nasdata/app.e0031982/code/EDA-Flow-Bench"
ZL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREFIX = "EDA-Eval-DesignFlow-"
REF_SUBDIR = "benchmarks/EDA-Eval-DesignFlow/reference"
CASES_SUBDIR = "benchmarks/EDA-Eval-DesignFlow/cases"
LITE_TSV = os.path.join(ZL_ROOT, "benchmark", "designflow", "lite_health_all.tsv")
LIVE_TSV = os.path.join(ZL_ROOT, "benchmark", "designflow", "live_eval_changes.tsv")

R40_START = "ceefb26e2"   # r40 起跑 start_commit (MEMORY wake#2555)
R40_END   = "fcb45b6c3"   # last commit before r40 completion (16:32 < 16:35); 17:18+ commits are post-run
R40_T_START = "2026-12-10T10:20"   # +08:00
R40_T_END   = "2026-12-10T16:35"

def load(path):
    d = {}
    with open(path) as f:
        for l in f:
            l = l.strip()
            if not l: continue
            r = json.loads(l)
            d[r["task_id"]] = r
    return d

def tally(d):
    v = defaultdict(int)
    for r in d.values():
        v[r.get("verdict","?")] += 1
    return dict(v)

def git(*args):
    import subprocess
    r = subprocess.run(["git", "-C", BENCH, *args], capture_output=True, text=True)
    return r.stdout

def normalize_cid(cid):
    cid = cid.strip()
    if cid.startswith(PREFIX):
        return cid, cid[len(PREFIX):]
    return PREFIX + cid, cid

def load_lite():
    fulls, bares = [], set()
    with open(LITE_TSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            cid = row["case_id"].strip()
            if cid:
                full, bare = normalize_cid(cid)
                fulls.append(full); bares.add(bare)
    return fulls, bares

def commits_touching_lite(start, end, lite_fulls, lite_bares):
    out = git("log", f"{start}..{end}", "--name-only", "--format=COMMIT_%H_%cI")
    blocks = out.split("COMMIT_")
    lite_prefixes = [f"{REF_SUBDIR}/{full}/" for full in lite_fulls]
    total = lite_touch = checkpy_touch = 0
    lite_touch_commits = []
    for blk in blocks:
        blk = blk.strip()
        if not blk: continue
        lines = blk.split("\n")
        meta = lines[0].strip()
        parts = meta.split("_", 2)
        commit_hash = parts[0] if len(parts) > 0 else ""
        cdate = parts[1] if len(parts) > 1 else ""
        files = [l.strip() for l in lines[1:] if l.strip()]
        if not commit_hash or not files: continue
        total += 1
        touched_lite = False; touched_checkpy = False
        for fpath in files:
            for pfx in lite_prefixes:
                if fpath.startswith(pfx):
                    touched_lite = True
                    if fpath.endswith("/check.py"): touched_checkpy = True
                    break
            if fpath.startswith(CASES_SUBDIR + "/"):
                fname = os.path.basename(fpath)
                fname_noext = fname[:-5] if fname.endswith(".json") else fname
                if fname_noext.startswith(PREFIX): fname_noext = fname_noext[len(PREFIX):]
                if fname_noext in lite_bares: touched_lite = True
        if touched_lite:
            lite_touch += 1
            lite_touch_commits.append((commit_hash[:10], cdate, touched_checkpy))
        if touched_checkpy: checkpy_touch += 1
    return total, lite_touch, checkpy_touch, lite_touch_commits

def live_eval_lite_in_window(lite_bares):
    rows = []
    with open(LIVE_TSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            rows.append(row)
    hits = []
    for r in rows:
        cid = r.get("case_id","").strip()
        full, bare = normalize_cid(cid)
        if bare in lite_bares:
            ts = r.get("ts","")
            if R40_T_START <= ts[:16] <= R40_T_END:
                hits.append(r)
    return hits

def main():
    r40 = load(f"{BENCH}/eval/status_thermo_r40.jsonl")
    r39 = load(f"{BENCH}/eval/status_thermo_r39.jsonl")
    t40 = tally(r40); t39 = tally(r39)
    print("=== r40 tally ===", t40)
    d40 = t40.get("PASS",0)+t40.get("FAIL",0)
    print("r40 decided=", d40, "Pass@1=%.4f" % (t40.get("PASS",0)/d40))
    print("=== r39 tally ===", t39)
    d39 = t39.get("PASS",0)+t39.get("FAIL",0)
    print("r39 decided=", d39, "Pass@1=%.4f" % (t39.get("PASS",0)/d39))

    # McNemar r39 vs r40
    common = set(r40) & set(r39)
    bothP=bothF=b=c=0
    newERROR=[]
    for tid in common:
        v39=r39[tid].get("verdict"); v40=r40[tid].get("verdict")
        if v39=="PASS" and v40=="PASS": bothP+=1
        elif v39=="FAIL" and v40=="FAIL": bothF+=1
        elif v39=="PASS" and v40=="FAIL": b+=1
        elif v39=="FAIL" and v40=="PASS": c+=1
    for tid in set(r40)-set(r39):
        if r40[tid].get("verdict")=="ERROR": newERROR.append(tid)
    for tid in common:
        if r40[tid].get("verdict")=="ERROR" and r39[tid].get("verdict")!="ERROR": newERROR.append(tid)
    n=b+c
    if n>0:
        k=min(b,c); p_one=sum(comb(n,i) for i in range(k+1))*(0.5**n); p_exact=min(1.0,2*p_one)
    else: p_exact=1.0
    chi2=(abs(b-c)-1)**2/n if n>0 else 0.0
    print(f"\n=== McNemar r39 vs r40 ===")
    print(f"common={len(common)} bothP={bothP} bothF={bothF} b(r39P->r40F)={b} c(r39F->r40P)={c} n={n}")
    print(f"exact two-sided p={p_exact:.6f}  chi2_cc={chi2:.3f}")
    print(f"Δ(r40-r39)={(t40.get('PASS',0)-t39.get('PASS',0)):+d} PASS, Pass@1 Δ={t40.get('PASS',0)/d40 - t39.get('PASS',0)/d39:+.4f}")
    print(f"new ERROR in r40: {len(newERROR)}")

    regr=sorted([tid for tid in common if r39[tid].get("verdict")=="PASS" and r40[tid].get("verdict")=="FAIL"])
    impr=sorted([tid for tid in common if r39[tid].get("verdict")=="FAIL" and r40[tid].get("verdict")=="PASS"])
    print(f"\n=== regressions (r39 PASS -> r40 FAIL): {len(regr)} ===")
    for t in regr: print(" ", t, f"[shard {r40[t].get('shard')}]")
    print(f"\n=== improvements (r39 FAIL -> r40 PASS): {len(impr)} ===")
    for t in impr: print(" ", t, f"[shard {r40[t].get('shard')}]")

    print("\n=== r40 shard breakdown ===")
    sh=defaultdict(lambda: defaultdict(int))
    for tid,r in r40.items(): sh[r.get("shard","?")][r.get("verdict","?")]+=1
    for s in sorted(sh):
        v=sh[s]; dec=v.get("PASS",0)+v.get("FAIL",0)
        print(f"  shard {s}: {dict(v)} decided={dec} Pass@1={v.get('PASS',0)/dec*100:.2f}%" if dec else f"  shard {s}: {dict(v)}")

    print("\n=== r40 ERROR/ABSENT cases ===")
    for tid,r in r40.items():
        if r.get("verdict") in ("ERROR","ABSENT"):
            print(f"  {tid} [{r.get('shard')}] {r.get('verdict')} reason={str(r.get('reason'))[:80]}")

    # ── CLEAN/MIXED audit (Lite-only) ──
    print("\n" + "="*60)
    print("=== CLEAN/MIXED audit (Lite-only) ===")
    print("="*60)
    lite_fulls, lite_bares = load_lite()
    print(f"Lite-500 loaded: {len(lite_fulls)} cases")
    total, lite_t, ck_t, lite_commits = commits_touching_lite(R40_START, R40_END, lite_fulls, lite_bares)
    print(f"window {R40_START}..{R40_END}: total commits={total} lite_touch={lite_t} checkpy_touch={ck_t}")
    for ch, cd, ck in lite_commits:
        print(f"  - {ch} {cd} checkpy={ck}")
    live_hits = live_eval_lite_in_window(lite_bares)
    print(f"live_eval_changes.tsv Lite-500 rows in r40 window: {len(live_hits)}")
    for r in live_hits:
        print(f"  - {r.get('ts')} {r.get('shard')} {r.get('case_id')} jl {r.get('jl_before')}->{r.get('jl_after')}")
    fuse = t40.get("FUSE",0)
    is_void = fuse > 0
    is_mixed = (lite_t > 0) or (len(live_hits) > 0)
    if is_void: status="VOID"
    elif is_mixed: status="MIXED"
    else: status="CLEAN"
    print(f"\nFUSE count={fuse}  lite_touch_commits={lite_t}  live_lite_hits={len(live_hits)}")
    print(f">>> r40 round status = {status}")

if __name__ == "__main__":
    main()
