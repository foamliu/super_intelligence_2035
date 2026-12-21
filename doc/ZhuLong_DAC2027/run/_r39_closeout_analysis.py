#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compute r39 closeout data: tallies, McNemar vs r38, shard breakdown, regressions."""
import json, sys, math
from collections import defaultdict

BENCH = "/nasdata/app.e0031982/code/EDA-Flow-Bench"

def load(path):
    d = {}
    with open(path) as f:
        for l in f:
            l = l.strip()
            if not l: continue
            r = json.loads(l)
            d[r["task_id"]] = r
    return d

r39 = load(f"{BENCH}/eval/status_thermo_r39.jsonl")
r38 = load(f"{BENCH}/eval/status_thermo_r38.jsonl")

def tally(d):
    v = defaultdict(int)
    for r in d.values():
        v[r.get("verdict","?")] += 1
    return dict(v)

t39 = tally(r39); t38 = tally(r38)
print("=== r39 tally ===", t39)
decided39 = t39.get("PASS",0)+t39.get("FAIL",0)
print("r39 decided=", decided39, "Pass@1=%.4f" % (t39.get("PASS",0)/decided39))
print("=== r38 tally ===", t38)
decided38 = t38.get("PASS",0)+t38.get("FAIL",0)
print("r38 decided=", decided38, "Pass@1=%.4f" % (t38.get("PASS",0)/decided38))

# McNemar r38 vs r39 (common task_ids, both decided PASS/FAIL)
common = set(r39) & set(r38)
bothP = bothF = b = c = 0  # b=r38P->r39F, c=r38F->r39P
r39_newERROR = []
for tid in common:
    v38 = r38[tid].get("verdict"); v39 = r39[tid].get("verdict")
    if v38 == "PASS" and v39 == "PASS": bothP += 1
    elif v38 == "FAIL" and v39 == "FAIL": bothF += 1
    elif v38 == "PASS" and v39 == "FAIL": b += 1
    elif v38 == "FAIL" and v39 == "PASS": c += 1
# new ERROR in r39 (not ERROR in r38)
for tid in set(r39) - set(r38):
    if r39[tid].get("verdict") == "ERROR": r39_newERROR.append(tid)
for tid in common:
    if r39[tid].get("verdict") == "ERROR" and r38[tid].get("verdict") != "ERROR":
        r39_newERROR.append(tid)

n = b + c
# McNemar exact (binomial) two-sided p
from math import comb
if n > 0:
    k = min(b, c)
    # two-sided exact
    p_one = sum(comb(n, i) for i in range(k+1)) * (0.5**n)
    p_exact = min(1.0, 2 * p_one)
else:
    p_exact = 1.0
# chi2 approx with continuity correction
chi2 = (abs(b - c) - 1)**2 / n if n > 0 else 0.0

print(f"\n=== McNemar r38 vs r39 ===")
print(f"common={len(common)} bothP={bothP} bothF={bothF} b(r38P->r39F)={b} c(r38F->r39P)={c} n={n}")
print(f"exact two-sided p={p_exact:.6f}  chi2_cc={chi2:.3f}")
print(f"Δ(r39-r38)={(t39.get('PASS',0)-t38.get('PASS',0)):+d} PASS, Pass@1 Δ={t39.get('PASS',0)/decided39 - t38.get('PASS',0)/decided38:+.4f}")
print(f"new ERROR in r39: {len(r39_newERROR)}")

# regressions (r38 PASS -> r39 FAIL) and improvements (r38 FAIL -> r39 PASS)
regr = sorted([tid for tid in common if r38[tid].get("verdict")=="PASS" and r39[tid].get("verdict")=="FAIL"])
impr = sorted([tid for tid in common if r38[tid].get("verdict")=="FAIL" and r39[tid].get("verdict")=="PASS"])
print(f"\n=== regressions (r38 PASS -> r39 FAIL): {len(regr)} ===")
for t in regr: print(" ", t, f"[shard {r39[t].get('shard')}]")
print(f"\n=== improvements (r38 FAIL -> r39 PASS): {len(impr)} ===")
for t in impr: print(" ", t, f"[shard {r39[t].get('shard')}]")

# shard breakdown
print("\n=== r39 shard breakdown ===")
sh = defaultdict(lambda: defaultdict(int))
for tid, r in r39.items():
    sh[r.get("shard","?")][r.get("verdict","?")] += 1
for s in sorted(sh):
    v = sh[s]; dec = v.get("PASS",0)+v.get("FAIL",0)
    print(f"  shard {s}: {dict(v)} decided={dec} Pass@1={v.get('PASS',0)/dec*100:.2f}%" if dec else f"  shard {s}: {dict(v)}")

# ERROR/ABSENT list
print("\n=== r39 ERROR/ABSENT cases ===")
for tid, r in r39.items():
    if r.get("verdict") in ("ERROR","ABSENT"):
        print(f"  {tid} [{r.get('shard')}] {r.get('verdict')} reason={str(r.get('reason'))[:80]}")
