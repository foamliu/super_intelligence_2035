#!/usr/bin/env python3
"""McNemar test: P7 vs P6 and vs P0, using pass_rate method (matching stage3_p6/p7 scripts).

The project standard (per stage3_p6_merged.py / stage3_p7_targeted.py):
- Compute per-question pass_rate = correct_runs / total_runs across N runs
- b = questions where P7 pass_rate > baseline pass_rate
- c = questions where P7 pass_rate < baseline pass_rate
- McNemar exact binomial test: P(X >= b | n=b+c, p=0.5)
"""

import json
import sys
from pathlib import Path

def load_scored(path):
    """Load scored JSONL: returns list of {qid, correct}."""
    results = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            results.append({"qid": d["qid"], "correct": d.get("correct", False)})
    return results

def compute_pass_rate(scored_runs):
    """Given list of scored run lists, compute per-qid pass_rate.
    For duplicate qids, uses line-index as disambiguator (key = qid#idx).
    Returns {qid#idx: pass_rate}.
    """
    all_keys = []
    for run in scored_runs:
        for i, entry in enumerate(run):
            key = f"{entry['qid']}#{i}"
            if key not in all_keys:
                all_keys.append(key)
    
    pass_rates = {}
    for key in all_keys:
        correct = 0
        total = 0
        for run in scored_runs:
            idx = int(key.split('#')[1])
            if idx < len(run):
                correct += 1 if run[idx]["correct"] else 0
                total += 1
        pass_rates[key] = correct / total if total > 0 else 0
    return pass_rates

def mcnemar_passrate(a, b):
    """McNemar using pass_rate comparison (project standard).
    b_count = a pass_rate > b pass_rate (P7 wins)
    c_count = a pass_rate < b pass_rate (P7 loses)
    """
    all_keys = set(a.keys()) & set(b.keys())
    b_count = sum(1 for k in all_keys if a[k] > b.get(k, 0))
    c_count = sum(1 for k in all_keys if a[k] < b.get(k, 0))
    
    from scipy.stats import binomtest
    if b_count + c_count == 0:
        p_val = 1.0
        p_val_onetail = 1.0
    else:
        # Two-tailed (project standard, matches stage3_p6/p7 scripts)
        p_val = binomtest(min(b_count, c_count), b_count + c_count, 0.5).pvalue
        # One-tailed (directional, for pre-registered hypothesis)
        p_val_onetail = binomtest(b_count, b_count + c_count, 0.5, alternative='greater').pvalue
    
    a_acc = sum(a[k] for k in all_keys) / len(all_keys)
    b_acc = sum(b[k] for k in all_keys) / len(all_keys)
    delta = (a_acc - b_acc) * 100
    
    return {
        "n_common": len(all_keys),
        "a_acc_pct": round(a_acc * 100, 2),
        "b_acc_pct": round(b_acc * 100, 2),
        "delta_pp": round(delta, 2),
        "b_count": int(b_count),
        "c_count": int(c_count),
        "p_value_twotail": float(p_val),
        "p_value_onetail": float(p_val_onetail),
        "significant_twotail": bool(p_val < 0.05 and delta > 0),
        "significant_onetail": bool(p_val_onetail < 0.05 and delta > 0),
        "method": "pass_rate comparison (project standard, matches stage3_p6/p7 scripts)",
    }

def main():
    base = Path(__file__).parent
    
    # Load P7 scored runs
    p7_runs = []
    for i in range(1, 4):
        p = base / f"p7_targeted_run{i}_scored.json"
        if p.exists():
            p7_runs.append(load_scored(p))
            n_correct = sum(1 for e in p7_runs[-1] if e["correct"])
            print(f"Loaded P7 run{i}: {len(p7_runs[-1])} questions, {n_correct} correct ({n_correct/len(p7_runs[-1])*100:.2f}%)")
    
    if not p7_runs:
        print("ERROR: No P7 run data found")
        sys.exit(1)
    
    p7_pass = compute_pass_rate(p7_runs)
    print(f"P7 pass_rate: {len(p7_pass)} questions, mean={sum(p7_pass.values())/len(p7_pass)*100:.2f}%")
    
    # Load P6 scored runs
    p6_runs = []
    for i in range(1, 4):
        p = base / f"p6_merged_run{i}_scored.json"
        if p.exists():
            p6_runs.append(load_scored(p))
    
    # Load P0 SFT scored runs
    p0_runs = []
    for i in range(1, 4):
        p = base / f"sft_p0_run{i}_scored.json"
        if p.exists():
            p0_runs.append(load_scored(p))
    
    results = {"n_p7_runs": len(p7_runs)}
    
    if p6_runs:
        p6_pass = compute_pass_rate(p6_runs)
        print(f"P6 pass_rate: {len(p6_pass)} questions, mean={sum(p6_pass.values())/len(p6_pass)*100:.2f}%")
        r = mcnemar_passrate(p7_pass, p6_pass)
        results["p7_vs_p6"] = r
        sig2 = "✅ SIG" if r["significant_twotail"] else "❌ NS"
        sig1 = "✅ SIG" if r["significant_onetail"] else "❌ NS"
        print(f"\nP7 vs P6: acc={r['a_acc_pct']}% vs {r['b_acc_pct']}%, Δ={r['delta_pp']}pp, b={r['b_count']}, c={r['c_count']}")
        print(f"  two-tail:   p={r['p_value_twotail']:.6f} → {sig2}")
        print(f"  one-tail:   p={r['p_value_onetail']:.6f} → {sig1}")
    
    if p0_runs:
        p0_pass = compute_pass_rate(p0_runs)
        print(f"P0 pass_rate: {len(p0_pass)} questions, mean={sum(p0_pass.values())/len(p0_pass)*100:.2f}%")
        r = mcnemar_passrate(p7_pass, p0_pass)
        results["p7_vs_p0"] = r
        sig2 = "✅ SIG" if r["significant_twotail"] else "❌ NS"
        sig1 = "✅ SIG" if r["significant_onetail"] else "❌ NS"
        print(f"\nP7 vs P0: acc={r['a_acc_pct']}% vs {r['b_acc_pct']}%, Δ={r['delta_pp']}pp, b={r['b_count']}, c={r['c_count']}")
        print(f"  two-tail:   p={r['p_value_twotail']:.6f} → {sig2}")
        print(f"  one-tail:   p={r['p_value_onetail']:.6f} → {sig1}")
    
    # Per-run summaries
    print(f"\n--- P7 per-run ---")
    for i, run in enumerate(p7_runs, 1):
        acc = sum(1 for e in run if e["correct"]) / len(run) * 100
        print(f"P7 run{i}: {len(run)} questions, acc={acc:.2f}%")
    
    if len(p7_runs) >= 2:
        accs = [sum(1 for e in run if e["correct"]) / len(run) * 100 for run in p7_runs]
        mean_acc = sum(accs) / len(accs)
        std_acc = (sum((a - mean_acc) ** 2 for a in accs) / len(accs)) ** 0.5
        print(f"P7 {len(p7_runs)}-run: mean={mean_acc:.2f}%, std={std_acc:.2f}%")
    
    # Save results
    out = base / "p7_mcnemar_vs_p0_p6.json"
    with open(out, 'w') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\nSaved to {out}")

if __name__ == "__main__":
    main()
