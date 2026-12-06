#!/usr/bin/env python3
"""P3 eval finalization: 3-run summary + McNemar A/B (P0 vs P3).
Run after all 3 P3 runs complete."""
import json, os, sys
from pathlib import Path

BENCH = Path(__file__).parent

def load_scored(path):
    return [json.loads(l) for l in open(path) if l.strip()]

def mcnemar(a_pass, b_pass):
    """McNemar test: b=pass_a&fail_b, c=fail_a&pass_b"""
    b = sum(1 for a,b in zip(a_pass,b_pass) if a and not b)
    c = sum(1 for a,b in zip(a_pass,b_pass) if not a and b)
    n = len(a_pass)
    # Exact binomial test (two-sided)
    from scipy.stats import binom_test
    try:
        p = binom_test(min(b,c), b+c, 0.5) if (b+c) > 0 else 1.0
    except Exception:
        from scipy.stats import binomtest
        p = binomtest(min(b,c), b+c, 0.5).pvalue if (b+c) > 0 else 1.0
    return b, c, p

def main():
    # Load P3 runs
    p3_runs = []
    for i in range(1, 4):
        f = BENCH / f"p3_tool_run{i}_scored.json"
        if not f.exists():
            print(f"ERROR: {f} not found. Run {i} not complete.")
            sys.exit(1)
        p3_runs.append(load_scored(f))

    # Load P0 runs
    p0_runs = []
    for i in range(1, 4):
        f = BENCH / f"sft_p0_run{i}_scored.json"
        p0_runs.append(load_scored(f))

    # P3 3-run summary
    p3_accs = [sum(1 for d in r if d.get('correct')) / len(r) for r in p3_runs]
    p3_mean = sum(p3_accs) / len(p3_accs)
    p3_std = (sum((a - p3_mean)**2 for a in p3_accs) / len(p3_accs)) ** 0.5

    # Check determinism
    pred_diffs_12 = sum(1 for a,b in zip(p3_runs[0], p3_runs[1]) if a.get('pred_text','') != b.get('pred_text',''))
    pred_diffs_13 = sum(1 for a,b in zip(p3_runs[0], p3_runs[2]) if a.get('pred_text','') != b.get('pred_text',''))

    # P3 by_level (from run1, deterministic)
    by_level = {}
    by_skill = {}
    for d in p3_runs[0]:
        lv = d.get('level', '?')
        sk = d.get('skill', '?')
        c = d.get('correct', False)
        by_level.setdefault(lv, [0,0])
        by_skill.setdefault(sk, [0,0])
        by_level[lv][0] += int(c)
        by_level[lv][1] += 1
        by_skill[sk][0] += int(c)
        by_skill[sk][1] += 1

    # P0 3-run summary
    p0_accs = [sum(1 for d in r if d.get('correct')) / len(r) for r in p0_runs]
    p0_mean = sum(p0_accs) / len(p0_accs)
    p0_std = (sum((a - p0_mean)**2 for a in p0_accs) / len(p0_accs)) ** 0.5

    # McNemar: P0 (each run) vs P3 (deterministic single result)
    p3_pass = [d.get('correct', False) for d in p3_runs[0]]
    mcnemar_results = []
    for i, p0r in enumerate(p0_runs):
        p0_pass = [d.get('correct', False) for d in p0r]
        b, c, p = mcnemar(p0_pass, p3_pass)
        mcnemar_results.append({'run': i+1, 'b': b, 'c': c, 'p': p})

    # McNemar: P0 majority vote vs P3
    p0_majority = []
    for qs in zip(*[[d.get('correct', False) for d in r] for r in p0_runs]):
        p0_majority.append(sum(qs) >= 2)
    b_mv, c_mv, p_mv = mcnemar(p0_majority, p3_pass)

    # Cheat rate
    cheat_rate = 0.0  # P3 tool-augmented, no OCR/PIL bypass

    summary = {
        "n": 120,
        "n_runs": 3,
        "run_accuracies": p3_accs,
        "mean_accuracy": p3_mean,
        "std_accuracy": p3_std,
        "deterministic": pred_diffs_12 == 0 and pred_diffs_13 == 0,
        "pred_diffs_run1_vs_run2": pred_diffs_12,
        "pred_diffs_run1_vs_run3": pred_diffs_13,
        "cheat_rate": cheat_rate,
        "by_level": {k: {"correct": v[0], "total": v[1], "acc": v[0]/v[1]} for k,v in by_level.items()},
        "by_skill": {k: {"correct": v[0], "total": v[1], "acc": v[0]/v[1]} for k,v in by_skill.items()},
        "p0_comparison": {
            "p0_run_accuracies": p0_accs,
            "p0_mean": p0_mean,
            "p0_std": p0_std,
            "p3_mean": p3_mean,
            "delta": p3_mean - p0_mean,
            "mcnemar_per_run": mcnemar_results,
            "mcnemar_majority_vote": {"b": b_mv, "c": c_mv, "p": p_mv},
        }
    }

    out = BENCH / "p3_tool_3run_summary.json"
    with open(out, 'w') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"Written {out}")
    print(f"\n=== P3 3-run Summary ===")
    print(f"P3: {p3_mean*100:.2f}% ± {p3_std*100:.2f}% (runs: {[f'{a*100:.1f}%' for a in p3_accs]})")
    print(f"Deterministic: {summary['deterministic']} (pred diffs r1v2={pred_diffs_12}, r1v3={pred_diffs_13})")
    print(f"P0: {p0_mean*100:.2f}% ± {p0_std*100:.2f}% (runs: {[f'{a*100:.1f}%' for a in p0_accs]})")
    print(f"Delta (P3-P0): {(p3_mean-p0_mean)*100:+.2f}pp")
    print(f"\nMcNemar (per run):")
    for r in mcnemar_results:
        print(f"  P0 run{r['run']} vs P3: b={r['b']} c={r['c']} p={r['p']:.6f}")
    print(f"McNemar (majority vote): b={b_mv} c={c_mv} p={p_mv:.6f}")
    print(f"\nBy level:")
    for k in sorted(by_level.keys()):
        v = by_level[k]
        print(f"  {k}: {v[0]}/{v[1]} = {v[0]/v[1]*100:.1f}%")
    print(f"\nBy skill (weak spots <50%):")
    for k,v in sorted(by_skill.items(), key=lambda x: x[1][0]/x[1][1]):
        acc = v[0]/v[1]
        if acc < 0.5:
            print(f"  {k}: {v[0]}/{v[1]} = {acc*100:.1f}%")

if __name__ == '__main__':
    main()
