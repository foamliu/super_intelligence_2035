import json
import sys
import os
from collections import defaultdict
from math import sqrt

BENCH_DIR = os.path.dirname(os.path.abspath(__file__))

def load_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]

def majority_vote(runs):
    qid_to_oks = defaultdict(list)
    for run_data in runs:
        for item in run_data:
            qid_to_oks[item['qid']].append(item.get('correct', False))
    qid_to_pass = {}
    for qid, oks in qid_to_oks.items():
        qid_to_pass[qid] = sum(oks) > len(oks) / 2
    return qid_to_pass

def mcnemar(a_pass, b_pass, qids=None):
    if qids is None:
        qids = sorted(set(a_pass.keys()) & set(b_pass.keys()))
    b_count = 0
    c_count = 0
    for qid in qids:
        a = a_pass.get(qid, False)
        b = b_pass.get(qid, False)
        if not a and b:
            b_count += 1
        elif a and not b:
            c_count += 1
    n_common = len(qids)
    n_a = sum(1 for qid in qids if a_pass.get(qid, False))
    n_b = sum(1 for qid in qids if b_pass.get(qid, False))
    if b_count + c_count == 0:
        p_value = 1.0
    elif b_count + c_count < 25:
        from scipy.stats import binomtest
        result = binomtest(min(b_count, c_count), b_count + c_count, 0.5)
        p_value = result.pvalue
    else:
        chi2 = (abs(b_count - c_count) - 1) ** 2 / (b_count + c_count)
        from scipy.stats import chi2 as chi2_dist
        p_value = 1 - chi2_dist.cdf(chi2, df=1)
    return {
        'n_common': n_common,
        'a_pass': n_a,
        'b_pass': n_b,
        'a_acc': n_a / n_common if n_common else 0,
        'b_acc': n_b / n_common if n_common else 0,
        'delta_pp': (n_b - n_a) / n_common * 100 if n_common else 0,
        'b_count': b_count,
        'c_count': c_count,
        'p_value': p_value,
        'significant': p_value < 0.05,
    }

def load_runs(prefix, n_runs=3):
    runs = []
    for i in range(1, n_runs + 1):
        path = os.path.join(BENCH_DIR, f'{prefix}_run{i}_scored.json')
        if os.path.exists(path):
            runs.append(load_jsonl(path))
        else:
            print(f'WARNING: {path} not found', file=sys.stderr)
    return runs

def main():
    p13_available = all(os.path.exists(os.path.join(BENCH_DIR, f'p13_v2_full_run{i}_pertask.json')) for i in range(1, 4))

    # Load P7 (3 runs on 313)
    p7_runs = load_runs('p7_v2_full')
    if not p7_runs:
        print('ERROR: No P7 runs found', file=sys.stderr)
        sys.exit(1)
    p7_mv = majority_vote(p7_runs)

    # Load baseline (3 runs on 313)
    bl_runs = load_runs('baseline_v2_full')
    bl_mv = majority_vote(bl_runs) if bl_runs else {}

    # Load P13 runs
    p13_runs = load_runs('p13_v2_full')
    n_p13_runs = len(p13_runs)

    if n_p13_runs == 0:
        print('ERROR: No P13 runs found', file=sys.stderr)
        sys.exit(1)

    p13_mv = majority_vote(p13_runs)

    # Individual run accuracies
    print(f'=== P13 V2 Full Eval ({n_p13_runs} run(s) available) ===')
    for i, run in enumerate(p13_runs, 1):
        acc = sum(1 for item in run if item.get('correct', False)) / len(run)
        print(f'  Run {i}: {acc:.4f} ({sum(1 for item in run if item.get("correct", False))}/{len(run)})')

    print(f'\n=== P7 V2 Full (3 runs) ===')
    for i, run in enumerate(p7_runs, 1):
        acc = sum(1 for item in run if item.get('correct', False)) / len(run)
        print(f'  Run {i}: {acc:.4f} ({sum(1 for item in run if item.get("correct", False))}/{len(run)})')

    if bl_runs:
        print(f'\n=== Baseline V2 Full (3 runs) ===')
        for i, run in enumerate(bl_runs, 1):
            acc = sum(1 for item in run if item.get('correct', False)) / len(run)
            print(f'  Run {i}: {acc:.4f} ({sum(1 for item in run if item.get("correct", False))}/{len(run)})')

    # McNemar: P13 vs P7
    print(f'\n=== McNemar: P13 vs P7 (majority vote, {n_p13_runs} run(s)) ===')
    result = mcnemar(p7_mv, p13_mv)
    print(f'  n_common: {result["n_common"]}')
    print(f'  P7 pass: {result["a_pass"]}/{result["n_common"]} = {result["a_acc"]:.4f}')
    print(f'  P13 pass: {result["b_pass"]}/{result["n_common"]} = {result["b_acc"]:.4f}')
    print(f'  Delta: {result["delta_pp"]:+.2f}pp')
    print(f'  b={result["b_count"]} (P7 fail, P13 pass)')
    print(f'  c={result["c_count"]} (P7 pass, P13 fail)')
    print(f'  p-value: {result["p_value"]:.6f}')
    print(f'  Significant (p<0.05): {result["significant"]}')

    if bl_mv:
        print(f'\n=== McNemar: P13 vs Baseline ===')
        result_bl = mcnemar(bl_mv, p13_mv)
        print(f'  n_common: {result_bl["n_common"]}')
        print(f'  BL pass: {result_bl["a_pass"]}/{result_bl["n_common"]} = {result_bl["a_acc"]:.4f}')
        print(f'  P13 pass: {result_bl["b_pass"]}/{result_bl["n_common"]} = {result_bl["b_acc"]:.4f}')
        print(f'  Delta: {result_bl["delta_pp"]:+.2f}pp')
        print(f'  b={result_bl["b_count"]} c={result_bl["c_count"]}')
        print(f'  p-value: {result_bl["p_value"]:.6e}')
        print(f'  Significant: {result_bl["significant"]}')

    # Per-skill comparison
    print(f'\n=== Per-skill: P7 vs P13 (majority vote) ===')
    bench = load_jsonl(os.path.join(BENCH_DIR, 'bench_v2.jsonl'))
    qid_to_skill = {item['qid']: item.get('skill', 'unknown') for item in bench}
    qid_to_level = {item['qid']: item.get('level', 'unknown') for item in bench}

    skills = sorted(set(qid_to_skill.values()))
    print(f'{"Skill":<25} {"P7 acc":>8} {"P13 acc":>8} {"Delta":>8} {"b":>4} {"c":>4}')
    print('-' * 65)
    for skill in skills:
        skill_qids = [qid for qid in qid_to_skill if qid_to_skill[qid] == skill and qid in p7_mv and qid in p13_mv]
        if not skill_qids:
            continue
        p7_correct = sum(1 for qid in skill_qids if p7_mv[qid])
        p13_correct = sum(1 for qid in skill_qids if p13_mv[qid])
        p7_acc = p7_correct / len(skill_qids)
        p13_acc = p13_correct / len(skill_qids)
        delta = (p13_acc - p7_acc) * 100
        b = sum(1 for qid in skill_qids if not p7_mv[qid] and p13_mv[qid])
        c = sum(1 for qid in skill_qids if p7_mv[qid] and not p13_mv[qid])
        print(f'{skill:<25} {p7_acc:>8.2%} {p13_acc:>8.2%} {delta:>+7.1f}pp {b:>4} {c:>4}')

    # Save results
    output = {
        'p13_n_runs': n_p13_runs,
        'p13_run_accuracies': [sum(1 for item in run if item.get('correct', False)) / len(run) for run in p13_runs],
        'p13_majority_acc': sum(1 for qid in p13_mv if p13_mv[qid]) / len(p13_mv),
        'p7_majority_acc': sum(1 for qid in p7_mv if p7_mv[qid]) / len(p7_mv),
        'mcnemar_p13_vs_p7': result,
    }
    if bl_mv:
        output['mcnemar_p13_vs_baseline'] = result_bl
        output['baseline_majority_acc'] = sum(1 for qid in bl_mv if bl_mv[qid]) / len(bl_mv)

    out_path = os.path.join(BENCH_DIR, 'p13_mcnemar_analysis.json')
    with open(out_path, 'w') as f:
        json.dump(output, f, indent=2, ensure_ascii=False, default=str)
    print(f'\nSaved: {out_path}')

if __name__ == '__main__':
    main()
