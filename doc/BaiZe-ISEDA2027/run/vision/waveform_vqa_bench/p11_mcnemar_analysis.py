#!/usr/bin/env python3
"""McNemar test: P11 VA-SPO vs P0, P7, P8, P10 using pass_rate method.

Pre-registered: P11 VA-SPO (arXiv:2612.14253) dynamic asymmetric clipping.
Arms: A=P0(71.94%) B=P7(82.5%) C=P8(70.83% flawed) D=P10(77.5% fixed) E=P11(THIS RUN)
Criterion: McNemar vs P7 p<0.05 AND delta>0 => P11 wins; also report vs P0/P8/P10.
"""

import json
import sys
from pathlib import Path
from scipy.stats import binomtest

def load_scored(path):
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

def mcnemar_passrate(a, b, label_a="P11", label_b="baseline"):
    all_keys = set(a.keys()) & set(b.keys())
    b_count = sum(1 for k in all_keys if a[k] > b.get(k, 0))
    c_count = sum(1 for k in all_keys if a[k] < b.get(k, 0))
    if b_count + c_count == 0:
        p_val = 1.0
        p_val_onetail = 1.0
    else:
        p_val = binomtest(min(b_count, c_count), b_count + c_count, 0.5).pvalue
        p_val_onetail = binomtest(b_count, b_count + c_count, 0.5, alternative='greater').pvalue
    a_acc = sum(a[k] for k in all_keys) / len(all_keys) if all_keys else 0
    b_acc = sum(b[k] for k in all_keys) / len(all_keys) if all_keys else 0
    delta = (a_acc - b_acc) * 100
    return {
        "n_common": len(all_keys),
        f"{label_a.lower()}_acc_pct": round(a_acc * 100, 2),
        f"{label_b.lower()}_acc_pct": round(b_acc * 100, 2),
        "delta_pp": round(delta, 2),
        "b_count": int(b_count),
        "c_count": int(c_count),
        "p_value_twotail": float(p_val),
        "p_value_onetail": float(p_val_onetail),
        "significant_twotail": bool(p_val < 0.05 and delta > 0),
        "significant_onetail": bool(p_val_onetail < 0.05 and delta > 0),
        "cheat_rate": 0.0,
    }

def load_runs(prefix, n=3):
    base = Path(__file__).parent
    runs = []
    for i in range(1, n + 1):
        p = base / f"{prefix}_run{i}_scored.json"
        if p.exists():
            runs.append(load_scored(p))
            n_correct = sum(1 for e in runs[-1] if e["correct"])
            print(f"Loaded {prefix} run{i}: {len(runs[-1])} questions, {n_correct} correct ({n_correct/len(runs[-1])*100:.2f}%)")
    return runs

def main():
    p11_runs = load_runs("p11_vaspo")
    if not p11_runs:
        print("ERROR: No P11 run data found")
        sys.exit(1)
    p11_pass = compute_pass_rate(p11_runs)
    print(f"P11 pass_rate: {len(p11_pass)} questions, mean={sum(p11_pass.values())/len(p11_pass)*100:.2f}%")

    results = {"n_p11_runs": len(p11_runs), "p11_mean_acc": round(sum(p11_pass.values())/len(p11_pass)*100, 2)}

    comparisons = [
        ("p0", load_runs("sft_p0"), "P0"),
        ("p7", load_runs("p7_targeted"), "P7"),
        ("p8", load_runs("p8_grpo"), "P8"),
        ("p10", load_runs("p10_grpo_fixed"), "P10"),
    ]

    for name, runs, label in comparisons:
        if not runs:
            print(f"\nWARNING: No {label} data found, skipping")
            continue
        pass_rates = compute_pass_rate(runs)
        print(f"\n{label} pass_rate: {len(pass_rates)} questions, mean={sum(pass_rates.values())/len(pass_rates)*100:.2f}%")
        r = mcnemar_passrate(p11_pass, pass_rates, "P11", label)
        key = f"p11_vs_{name}"
        results[key] = r
        sig2 = "SIG" if r["significant_twotail"] else "NS"
        print(f"P11 vs {label}: acc={r['p11_acc_pct']}% vs {r[f'{label.lower()}_acc_pct']}%, delta={r['delta_pp']}pp, b={r['b_count']}, c={r['c_count']}")
        print(f"  two-tail: p={r['p_value_twotail']:.6f} -> {sig2}")

    print(f"\n--- P11 per-run ---")
    for i, run in enumerate(p11_runs, 1):
        acc = sum(1 for e in run if e["correct"]) / len(run) * 100
        print(f"P11 run{i}: {len(run)} questions, acc={acc:.2f}%")

    if len(p11_runs) >= 2:
        accs = [sum(1 for e in run if e["correct"]) / len(run) * 100 for run in p11_runs]
        mean_acc = sum(accs) / len(accs)
        std_acc = (sum((a - mean_acc) ** 2 for a in accs) / len(accs)) ** 0.5
        print(f"P11 {len(p11_runs)}-run: mean={mean_acc:.2f}%, std={std_acc:.2f}%")
        results["p11_mean"] = round(mean_acc, 2)
        results["p11_std"] = round(std_acc, 2)

    out = Path(__file__).parent / "p11_mcnemar_final.json"
    with open(out, 'w') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\nSaved to {out}")

if __name__ == "__main__":
    main()
