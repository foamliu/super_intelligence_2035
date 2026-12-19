#!/usr/bin/env python3
"""analyze_v2_results.py -- Compare baseline vs P7 on expanded bench_v2 (313 items).

Outputs:
  - v2_comparison_summary.json: overall + by-level + by-skill comparison
  - v2_mcnemar.json: McNemar test on common items
  - Prints human-readable summary
"""
import json
import os
import sys
from collections import Counter, defaultdict
from math import comb

ROOT = os.path.dirname(os.path.abspath(__file__))

def load_pertask(path):
    items = {}
    if not os.path.exists(path):
        return items
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                d = json.loads(line)
                items[d["qid"]] = d
    return items

def load_summary(path):
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)

def mcnemar(a_correct, b_correct, common_qids):
    b = sum(1 for q in common_qids if a_correct[q] and not b_correct[q])
    c = sum(1 for q in common_qids if not a_correct[q] and b_correct[q])
    n = b + c
    if n == 0:
        p = 1.0
    else:
        k = min(b, c)
        p = 2 * sum(comb(n, i) for i in range(k + 1)) / (2 ** n)
    return b, c, p

def main():
    baseline_pertask = load_pertask(os.path.join(ROOT, "baseline_v2_full_3run_pertask.json"))
    p7_pertask = load_pertask(os.path.join(ROOT, "p7_v2_full_3run_pertask.json"))
    baseline_summary = load_summary(os.path.join(ROOT, "baseline_v2_full_3run_summary.json"))
    p7_summary = load_summary(os.path.join(ROOT, "p7_v2_full_3run_summary.json"))

    if not baseline_summary or not p7_summary:
        print("ERROR: Missing summary files. Run evaluations first.")
        sys.exit(1)

    print("=" * 70)
    print("V2 Expanded Benchmark (313 items) · Baseline vs P7 Comparison")
    print("=" * 70)

    print(f"\nBaseline: {baseline_summary['mean_accuracy']:.4f} ± {baseline_summary['std_accuracy']:.4f}")
    print(f"  Run accuracies: {baseline_summary['run_accuracies']}")
    print(f"  N questions: {baseline_summary['n_questions']}")
    print(f"P7:       {p7_summary['mean_accuracy']:.4f} ± {p7_summary['std_accuracy']:.4f}")
    print(f"  Run accuracies: {p7_summary['run_accuracies']}")
    print(f"  N questions: {p7_summary['n_questions']}")

    common_qids = set(baseline_pertask.keys()) & set(p7_pertask.keys())
    print(f"\nCommon qids for McNemar: {len(common_qids)}")

    baseline_correct = {q: baseline_pertask[q]["correct_runs"] > 0 for q in common_qids}
    p7_correct = {q: p7_pertask[q]["correct_runs"] > 0 for q in common_qids}

    b, c, p = mcnemar(p7_correct, baseline_correct, common_qids)
    delta = sum(p7_correct.values()) / len(common_qids) - sum(baseline_correct.values()) / len(common_qids)

    print(f"\nMcNemar (P7 vs Baseline): b={b} c={c} p={p:.6f} delta={delta:+.4f}")
    if p < 0.05 and delta > 0:
        print("  => SIGNIFICANT POSITIVE (P7 > Baseline)")
    elif p < 0.05 and delta < 0:
        print("  => SIGNIFICANT NEGATIVE (P7 < Baseline)")
    else:
        print("  => NOT SIGNIFICANT")

    print(f"\n{'='*70}")
    print("By Level")
    print(f"{'='*70}")
    print(f"{'Level':<8} {'Baseline':>12} {'P7':>12} {'Delta':>10}")
    for level in ["L1", "L2", "L3"]:
        bl = baseline_summary.get("by_level", {}).get(level, {})
        p7l = p7_summary.get("by_level", {}).get(level, {})
        bl_acc = bl.get("acc", 0)
        p7_acc = p7l.get("acc", 0)
        print(f"{level:<8} {bl_acc:>12.4f} {p7_acc:>12.4f} {p7_acc - bl_acc:>+10.4f}")

    print(f"\n{'='*70}")
    print("By Skill")
    print(f"{'='*70}")
    print(f"{'Skill':<25} {'BL_acc':>8} {'P7_acc':>8} {'Delta':>8} {'BL_n':>6} {'P7_n':>6}")
    all_skills = sorted(set(list(baseline_summary.get("by_skill", {}).keys()) + list(p7_summary.get("by_skill", {}).keys())))
    for skill in all_skills:
        bl = baseline_summary.get("by_skill", {}).get(skill, {})
        p7s = p7_summary.get("by_skill", {}).get(skill, {})
        bl_acc = bl.get("acc", 0)
        p7_acc = p7s.get("acc", 0)
        bl_n = bl.get("total", 0)
        p7_n = p7s.get("total", 0)
        print(f"{skill:<25} {bl_acc:>8.4f} {p7_acc:>8.4f} {p7_acc - bl_acc:>+8.4f} {bl_n:>6} {p7_n:>6}")

    print(f"\n{'='*70}")
    print("Hard Skills (original 120-item ceiling analysis)")
    print(f"{'='*70}")
    hard_skills = ["duty_cycle", "high_time_fraction", "amplitude_read", "amplitude_pp", "protocol_ack"]
    for skill in hard_skills:
        p7s = p7_summary.get("by_skill", {}).get(skill, {})
        print(f"  {skill}: P7 = {p7s.get('acc', 0):.4f} ({p7s.get('correct', 0)}/{p7s.get('total', 0)})")

    # Save comparison
    comparison = {
        "baseline": {
            "mean_acc": baseline_summary["mean_accuracy"],
            "std_acc": baseline_summary["std_accuracy"],
            "run_accs": baseline_summary["run_accuracies"],
            "n_questions": baseline_summary["n_questions"],
        },
        "p7": {
            "mean_acc": p7_summary["mean_accuracy"],
            "std_acc": p7_summary["std_accuracy"],
            "run_accs": p7_summary["run_accuracies"],
            "n_questions": p7_summary["n_questions"],
        },
        "mcnemar": {"b": b, "c": c, "p": p, "delta": delta, "n_common": len(common_qids)},
        "by_level_baseline": baseline_summary.get("by_level", {}),
        "by_level_p7": p7_summary.get("by_level", {}),
        "by_skill_baseline": baseline_summary.get("by_skill", {}),
        "by_skill_p7": p7_summary.get("by_skill", {}),
    }
    out_path = os.path.join(ROOT, "v2_comparison_summary.json")
    with open(out_path, "w") as f:
        json.dump(comparison, f, ensure_ascii=False, indent=2)
    print(f"\nSaved: {out_path}")

if __name__ == "__main__":
    main()
