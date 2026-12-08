#!/usr/bin/env python3
"""Post-eval analysis: McNemar comparison of P4-aug / P4-selective / P5 vs P0.

Run after all 3 evals complete (sft_p4_aug_3run_summary.json,
p4_selective_3run_summary.json, p5_code_3run_summary.json all exist).

Usage:
    python p4p5_post_analysis.py
"""
import json, os, sys
from scipy.stats import binomtest

DIR = os.path.dirname(os.path.abspath(__file__))

def load_pertask(path):
    d = {}
    if not os.path.exists(path):
        return d
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                p = json.loads(line)
                d[p["qid"]] = p.get("pass_rate", 0)
    return d

def load_summary(path):
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)

def mcnemar_exact(b, c):
    if b + c == 0:
        return 1.0
    return binomtest(min(b, c), b + c, 0.5).pvalue

def compare(name, exp_pertask, exp_summary, p0_pertask, p0_summary):
    if exp_summary is None:
        print(f"\n{'='*60}\n{name}: SUMMARY NOT FOUND — skipping\n{'='*60}")
        return None
    p0_mean = p0_summary.get("mean_accuracy", 0) if p0_summary else 0
    exp_mean = exp_summary.get("mean_accuracy", 0)
    b_disc = c_disc = 0
    for qid in exp_pertask:
        exp_pr = exp_pertask[qid]
        p0_pr = p0_pertask.get(qid, 0)
        if exp_pr > p0_pr:
            b_disc += 1
        elif exp_pr < p0_pr:
            c_disc += 1
    p_val = mcnemar_exact(b_disc, c_disc)
    result = {
        "experiment": name,
        "exp_mean": round(exp_mean, 4),
        "p0_mean": round(p0_mean, 4),
        "delta_pp": round((exp_mean - p0_mean) * 100, 2),
        "mcnemar_b": b_disc,
        "mcnemar_c": c_disc,
        "mcnemar_p": round(p_val, 6),
        "significant": bool(p_val < 0.05),
        "cheat_rate": exp_summary.get("cheat_rate", 0),
        "n_runs": exp_summary.get("n_runs", 0),
        "n_questions": exp_summary.get("n_questions", 0),
        "exp_run_accs": exp_summary.get("run_accuracies", []),
        "p0_run_accs": p0_summary.get("run_accuracies", []) if p0_summary else [],
    }
    print(f"\n{'='*60}\n{name} vs P0\n{'='*60}")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result

def main():
    p0_pertask = load_pertask(os.path.join(DIR, "sft_p0_3run_pertask.json"))
    p0_summary = load_summary(os.path.join(DIR, "sft_p0_3run_summary.json"))
    if p0_summary is None:
        print("ERROR: P0 summary not found. Cannot compare.")
        sys.exit(1)
    print(f"P0 baseline: {p0_summary['mean_accuracy']:.4f} +/- {p0_summary.get('std_accuracy',0):.4f}")

    results = []
    configs = [
        ("P4-aug", "sft_p4_aug_3run_pertask.json", "sft_p4_aug_3run_summary.json"),
        ("P4-selective", "p4_selective_3run_pertask.json", "p4_selective_3run_summary.json"),
        ("P5-code", "p5_code_3run_pertask.json", "p5_code_3run_summary.json"),
    ]
    for name, pertask_f, summary_f in configs:
        exp_pertask = load_pertask(os.path.join(DIR, pertask_f))
        exp_summary = load_summary(os.path.join(DIR, summary_f))
        r = compare(name, exp_pertask, exp_summary, p0_pertask, p0_summary)
        if r:
            results.append(r)

    out_path = os.path.join(DIR, "p4p5_vs_p0_analysis.json")
    with open(out_path, "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n{'='*60}\nSaved unified analysis -> {out_path}\n{'='*60}")

    print("\nSUMMARY TABLE:")
    print(f"{'Experiment':<16} {'Mean':>8} {'Delta':>8} {'p-value':>10} {'Sig?':>6}")
    print("-" * 52)
    print(f"{'P0 (baseline)':<16} {p0_summary['mean_accuracy']:>8.4f} {'--':>8} {'--':>10} {'--':>6}")
    for r in results:
        sig = "YES" if r["significant"] else "no"
        print(f"{r['experiment']:<16} {r['exp_mean']:>8.4f} {r['delta_pp']:>+7.2f}pp {r['mcnemar_p']:>10.6f} {sig:>6}")

if __name__ == "__main__":
    main()
