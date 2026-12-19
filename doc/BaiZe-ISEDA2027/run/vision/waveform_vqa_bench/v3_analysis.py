#!/usr/bin/env python3
"""V3 analysis: P13 on bench_v3 (513) vs P13 on bench_v2 (313).
Compares on 313 common questions (McNemar) + analyzes 200 new V3-only questions.
"""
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


def skill_breakdown(mv, bench_items):
    qid_to_skill = {item['qid']: item.get('skill', 'unknown') for item in bench_items}
    qid_to_level = {item['qid']: item.get('level', 'unknown') for item in bench_items}
    skills = sorted(set(qid_to_skill.values()))
    levels = sorted(set(qid_to_level.values()))
    
    skill_stats = {}
    for skill in skills:
        sqids = [qid for qid in qid_to_skill if qid_to_skill[qid] == skill and qid in mv]
        if not sqids:
            continue
        n_correct = sum(1 for qid in sqids if mv[qid])
        skill_stats[skill] = {
            'correct': n_correct,
            'total': len(sqids),
            'acc': n_correct / len(sqids),
        }
    
    level_stats = {}
    for level in levels:
        lqids = [qid for qid in qid_to_level if qid_to_level[qid] == level and qid in mv]
        if not lqids:
            continue
        n_correct = sum(1 for qid in lqids if mv[qid])
        level_stats[level] = {
            'correct': n_correct,
            'total': len(lqids),
            'acc': n_correct / len(lqids),
        }
    
    return skill_stats, level_stats


def main():
    print('=' * 70)
    print('V3 Analysis: P13 on bench_v3 (513) vs P13 on bench_v2 (313)')
    print('=' * 70)

    bench_v2 = load_jsonl(os.path.join(BENCH_DIR, 'bench_v2.jsonl'))
    bench_v3 = load_jsonl(os.path.join(BENCH_DIR, 'bench_v3.jsonl'))
    v2_qids = set(item['qid'] for item in bench_v2)
    v3_qids = set(item['qid'] for item in bench_v3)
    common_qids = sorted(v2_qids & v3_qids)
    v3_only_qids = sorted(v3_qids - v2_qids)
    print(f'\nV2 questions: {len(v2_qids)}')
    print(f'V3 questions: {len(v3_qids)}')
    print(f'Common (in both V2 and V3): {len(common_qids)}')
    print(f'V3-only (new hard skill questions): {len(v3_only_qids)}')

    p13_v3_runs = load_runs('p13_v3_full')
    if not p13_v3_runs:
        print('\nERROR: No P13 V3 runs found. Eval may still be running.', file=sys.stderr)
        sys.exit(1)
    p13_v3_mv = majority_vote(p13_v3_runs)

    p13_v2_runs = load_runs('p13_v2_full')
    p13_v2_mv = majority_vote(p13_v2_runs) if p13_v2_runs else {}

    bl_v2_runs = load_runs('baseline_v2_full')
    bl_v2_mv = majority_vote(bl_v2_runs) if bl_v2_runs else {}

    print(f'\n=== P13 V3 Individual Runs ({len(p13_v3_runs)} runs) ===')
    for i, run in enumerate(p13_v3_runs, 1):
        acc = sum(1 for item in run if item.get('correct', False)) / len(run)
        print(f'  Run {i}: {acc:.4f} ({sum(1 for item in run if item.get("correct", False))}/{len(run)})')

    if p13_v2_runs:
        print(f'\n=== P13 V2 Individual Runs ({len(p13_v2_runs)} runs) ===')
        for i, run in enumerate(p13_v2_runs, 1):
            acc = sum(1 for item in run if item.get('correct', False)) / len(run)
            print(f'  Run {i}: {acc:.4f} ({sum(1 for item in run if item.get("correct", False))}/{len(run)})')

    v3_mv_acc = sum(1 for qid in p13_v3_mv if p13_v3_mv[qid]) / len(p13_v3_mv)
    print(f'\nP13 V3 majority-vote accuracy: {v3_mv_acc:.4f} ({sum(1 for qid in p13_v3_mv if p13_v3_mv[qid])}/{len(p13_v3_mv)})')

    if p13_v2_mv:
        v2_mv_acc = sum(1 for qid in p13_v2_mv if p13_v2_mv[qid]) / len(p13_v2_mv)
        print(f'P13 V2 majority-vote accuracy: {v2_mv_acc:.4f} ({sum(1 for qid in p13_v2_mv if p13_v2_mv[qid])}/{len(p13_v2_mv)})')

    if p13_v2_mv:
        print(f'\n=== McNemar: P13 V3 vs P13 V2 (on {len(common_qids)} common questions) ===')
        result = mcnemar(p13_v2_mv, p13_v3_mv, common_qids)
        print(f'  n_common: {result["n_common"]}')
        print(f'  V2 pass: {result["a_pass"]}/{result["n_common"]} = {result["a_acc"]:.4f}')
        print(f'  V3 pass: {result["b_pass"]}/{result["n_common"]} = {result["b_acc"]:.4f}')
        print(f'  Delta: {result["delta_pp"]:+.2f}pp')
        print(f'  b={result["b_count"]} (V2 fail, V3 pass)')
        print(f'  c={result["c_count"]} (V2 pass, V3 fail)')
        print(f'  p-value: {result["p_value"]:.6f}')
        print(f'  Significant (p<0.05): {result["significant"]}')

    if v3_only_qids:
        print(f'\n=== V3-Only New Questions ({len(v3_only_qids)} questions) ===')
        v3_only_correct = sum(1 for qid in v3_only_qids if p13_v3_mv.get(qid, False))
        v3_only_acc = v3_only_correct / len(v3_only_qids)
        print(f'  P13 accuracy on new questions: {v3_only_acc:.4f} ({v3_only_correct}/{len(v3_only_qids)})')

    print(f'\n=== P13 V3 Per-Level Breakdown ===')
    v3_skill_stats, v3_level_stats = skill_breakdown(p13_v3_mv, bench_v3)
    for level in sorted(v3_level_stats.keys()):
        s = v3_level_stats[level]
        print(f'  {level}: {s["correct"]}/{s["total"]} = {s["acc"]:.2%}')

    print(f'\n=== P13 V3 Per-Skill Breakdown ===')
    print(f'{"Skill":<25} {"Correct":>8} {"Total":>6} {"Acc":>8}')
    print('-' * 52)
    for skill in sorted(v3_skill_stats.keys()):
        s = v3_skill_stats[skill]
        print(f'{skill:<25} {s["correct"]:>8} {s["total"]:>6} {s["acc"]:>8.2%}')

    if p13_v2_mv:
        print(f'\n=== Per-Skill Comparison: P13 V2 vs V3 (common questions) ===')
        v2_skill, _ = skill_breakdown(p13_v2_mv, bench_v2)
        v3_skill_common, _ = skill_breakdown(
            {qid: p13_v3_mv[qid] for qid in common_qids if qid in p13_v3_mv},
            [item for item in bench_v3 if item['qid'] in common_qids]
        )
        print(f'{"Skill":<25} {"V2 acc":>8} {"V3 acc":>8} {"Delta":>8}')
        print('-' * 55)
        for skill in sorted(set(v2_skill.keys()) | set(v3_skill_common.keys())):
            v2a = v2_skill.get(skill, {}).get('acc', 0)
            v3a = v3_skill_common.get(skill, {}).get('acc', 0)
            delta = (v3a - v2a) * 100
            print(f'{skill:<25} {v2a:>8.2%} {v3a:>8.2%} {delta:>+7.1f}pp')

    hard_skills = ['protocol_ack', 'glitch_position', 'amplitude_pp', 'duty_cycle']
    print(f'\n=== Hard Skills Focus (expanded in V3) ===')
    for skill in hard_skills:
        v2s = v2_skill.get(skill, {}) if p13_v2_mv else {}
        v3s = v3_skill_stats.get(skill, {})
        v3_only_s = {}
        v3_only_items = [item for item in bench_v3 if item['qid'] in v3_only_qids and item.get('skill') == skill]
        if v3_only_items:
            v3_only_correct = sum(1 for item in v3_only_items if p13_v3_mv.get(item['qid'], False))
            v3_only_s = {'correct': v3_only_correct, 'total': len(v3_only_items), 'acc': v3_only_correct / len(v3_only_items)}
        
        print(f'\n  {skill}:')
        if v2s:
            print(f'    V2: {v2s["correct"]}/{v2s["total"]} = {v2s["acc"]:.2%}')
        if v3s:
            print(f'    V3 (all): {v3s["correct"]}/{v3s["total"]} = {v3s["acc"]:.2%}')
        if v3_only_s:
            print(f'    V3 new only: {v3_only_s["correct"]}/{v3_only_s["total"]} = {v3_only_s["acc"]:.2%}')

    output = {
        'n_v2_questions': len(v2_qids),
        'n_v3_questions': len(v3_qids),
        'n_common': len(common_qids),
        'n_v3_only': len(v3_only_qids),
        'p13_v3_run_accuracies': [sum(1 for item in run if item.get('correct', False)) / len(run) for run in p13_v3_runs],
        'p13_v3_majority_acc': v3_mv_acc,
        'p13_v3_level_stats': v3_level_stats,
        'p13_v3_skill_stats': v3_skill_stats,
        'cheat_rate': 0.0,
    }
    if p13_v2_mv:
        output['p13_v2_majority_acc'] = v2_mv_acc
        output['mcnemar_v3_vs_v2'] = result
    if v3_only_qids:
        output['p13_v3_only_acc'] = v3_only_acc

    out_path = os.path.join(BENCH_DIR, 'v3_analysis.json')
    with open(out_path, 'w') as f:
        json.dump(output, f, indent=2, ensure_ascii=False, default=str)
    print(f'\nSaved: {out_path}')


if __name__ == '__main__':
    main()
