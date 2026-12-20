#!/usr/bin/env python3
"""Consolidate experiment B (alpha) + C (delta) JSON outputs into a single summary
for the report. Idempotent: reads whatever .json files currently exist, skips missing.

Usage: python3 ckpt_expBC_consolidate.py
Writes: ckpt_expBC_summary.json (full, overwrite) + prints markdown tables to stdout.
"""
import json, os, glob, sys
import numpy as np

DD = os.path.dirname(os.path.abspath(__file__))
B_DIR = os.path.join(DD, "ckpt_expB_alpha")
C_DIR = os.path.join(DD, "ckpt_expC_delta")

B_ITERS = [2000, 10000, 50000, 100000, 200000, 300000, 400000, 500000, 540000]
C_PAIRS = [("2000", "540000"), ("100000", "200000"), ("200000", "300000"),
           ("300000", "400000"), ("400000", "500000")]

def load_json(p):
    try:
        with open(p) as f:
            return json.load(f)
    except Exception as e:
        return None

# ---- B: alpha evolution ----
B_rows = []
for it in B_ITERS:
    p = os.path.join(B_DIR, f"{it}.json")
    d = load_json(p)
    if not d:
        continue
    s = d["summary"]
    layers = d.get("layers", [])
    by_class = {}
    for cls in ("attention", "mamba", "mlp"):
        alphas = [r["alpha"] for r in layers
                  if r.get("class") == cls and r.get("alpha") is not None
                  and not (isinstance(r["alpha"], float) and np.isnan(r["alpha"]))]
        by_class[cls] = {"n": len(alphas),
                         "alpha_mean": round(float(np.mean(alphas)), 3) if alphas else None,
                         "alpha_std": round(float(np.std(alphas)), 3) if alphas else None}
    B_rows.append({"iter": it, "alpha_mean": s["alpha_mean"], "alpha_std": s["alpha_std"],
                   "n_lt2": s["n_alpha_lt2"], "n_2_6": s["n_alpha_2_6"],
                   "n_gt6": s["n_alpha_gt6"], "wall_s": s["wall_seconds"],
                   "by_class": by_class})

# ---- C: delta trajectory ----
C_rows = []
for a, b in C_PAIRS:
    p = os.path.join(C_DIR, f"{a}_to_{b}.json")
    d = load_json(p)
    if not d:
        continue
    s = d["summary"]
    C_rows.append({"a": int(a), "b": int(b),
                   "mean_rel_delta": s["mean_rel_delta"], "max_rel_delta": s["max_rel_delta"],
                   "mean_cosine": s["mean_cosine"], "label": s["diagnostic_label"],
                   "wall_s": s["wall_seconds"], "by_class": s.get("by_class", {})})

summary = {"B_iters": B_rows, "C_pairs": C_rows}
with open(os.path.join(DD, "ckpt_expBC_summary.json"), "w") as f:
    json.dump(summary, f, indent=1, ensure_ascii=False)

# ---- print markdown ----
print("### B alpha evolution (iter -> alpha_mean/std [attention/mamba/mlp])")
print("| iter | alpha_mean | alpha_std | <2 | 2-6 | >6 | attn | mamba | mlp |")
print("|:--|:--|:--|:--|:--|:--|:--|:--|:--|")
for r in B_rows:
    bc = r["by_class"]
    def fmt(x): return ("%.2f" % x) if isinstance(x, (int, float)) else "n/a"
    print(f"| {r['iter']} | {r['alpha_mean']:.3f} | {r['alpha_std']:.3f} | "
          f"{r['n_lt2']} | {r['n_2_6']} | {r['n_gt6']} | "
          f"{fmt(bc['attention']['alpha_mean'])} | {fmt(bc['mamba']['alpha_mean'])} | {fmt(bc['mlp']['alpha_mean'])} |")

print("\n### C delta trajectory (pair -> rel_delta/cosine/label)")
print("| a -> b | mean_rel_delta | max_rel_delta | mean_cosine | label | mlp | mamba | attn |")
print("|:--|:--|:--|:--|:--|:--|:--|:--|")
for r in C_rows:
    bc = r["by_class"]
    def f2(cls): return ("%.3f" % bc[cls]["rel_delta_mean"]) if cls in bc else "n/a"
    print(f"| {r['a']}->{r['b']} | {r['mean_rel_delta']:.4f} | {r['max_rel_delta']:.4f} | "
          f"{r['mean_cosine']:.4f} | {r['label']} | {f2('mlp')} | {f2('mamba')} | {f2('attention')} |")

print(f"\n[done] B {len(B_rows)}/{len(B_ITERS)} points, C {len(C_rows)}/{len(C_PAIRS)} pairs -> ckpt_expBC_summary.json")
