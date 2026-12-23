#!/usr/bin/env python3
"""RCA: kimi/flash/glm 三组 arm5 qiming 低分根因（先排 infra，再析结构性）。

逐题拿证据：join eval results.json + predictions_qiming.json，
产出每组每桶计数 + 逐题 case_id + token 循环失控 + 同题对照(McNemar)。
"""
import json, os

SPEC = {
    'kimi':  'kimik266x500',
    'glm':   'glm526x500',
    'flash': 'deepseekv4flash6x500',
}
EVAL_DIR = 'logs/evaluation'
PRED_DIR = 'predictions_ablate_arm5_1214_'

def load_eval(tag, arm):
    suffix = '' if arm == 'arm5' else '_zhulong'
    p = f'{EVAL_DIR}/verified_full_ablate_{arm}_1214_{tag}{suffix}/results.json'
    d = json.load(open(p))
    return d

def load_preds(tag):
    p = json.load(open(f'{PRED_DIR}{tag}/predictions_qiming.json'))
    return {e['instance_id']: e for e in p}

out = {}
for name, tag in SPEC.items():
    a5 = load_eval(tag, 'arm5')
    a0 = load_eval(tag, '0')
    preds = load_preds(tag)

    def idset(k):
        return set(a5.get(k + '_ids', []))

    resolved = idset('resolved')
    unresolved = idset('unresolved')
    error = idset('error')
    empty = idset('empty_patch')
    infra = idset('infra_failure')
    ambiguous = idset('ambiguous_failure')

    # 建立逐题分类（disjoint 优先级：infra > empty > error > ambiguous > unresolved > resolved）
    all_ids = resolved | unresolved | error | empty | infra | ambiguous
    per = {}
    for iid in sorted(all_ids):
        pred = preds.get(iid, {})
        usage = pred.get('usage', {})
        patch = pred.get('model_patch', '')
        has_patch = bool(patch and patch.strip())
        itok = usage.get('input_tokens', 0)
        otok = usage.get('output_tokens', 0)
        ncall = usage.get('n_api_calls', 0)
        if iid in infra:
            cat = 'infra'
        elif iid in empty:
            cat = 'empty_patch'
        elif iid in error:
            cat = 'eval_error'
        elif iid in ambiguous:
            cat = 'ambiguous'
        elif iid in unresolved:
            cat = 'test_fail'
        elif iid in resolved:
            cat = 'resolved'
        else:
            cat = 'unknown'
        per[iid] = dict(cat=cat, has_patch=has_patch, itok=itok, otok=otok,
                        ncall=ncall, patch_len=len(patch) if has_patch else 0)

    # failure_reasons
    fr = a5.get('failure_reasons', {})

    # 分桶统计
    def bucket(cond):
        return [iid for iid, v in per.items() if cond(v, iid)]

    empty_ids   = sorted(empty)
    infra_ids   = sorted(infra)
    error_ids   = sorted(error - infra)
    ambiguous_ids = sorted(ambiguous)
    test_fail_ids = sorted((unresolved - ambiguous) - error)  # unresolved 且非 error 非 ambiguous

    # error reason 细分
    reason_buckets = {}
    for iid in error_ids:
        r = fr.get(iid)
        if r is None:
            r = 'no_reason'
        reason_buckets.setdefault(r, []).append(iid)

    # token 循环失控：failed 且 input>1M
    def failed(iid):
        return per[iid]['cat'] in ('empty_patch', 'eval_error', 'test_fail', 'ambiguous')
    loop_gt1m = sorted([iid for iid in per if failed(iid) and per[iid]['itok'] > 1_000_000])
    loop_gt1m_ncall_hi = sorted([iid for iid in loop_gt1m if per[iid]['ncall'] >= 100])

    # empty patch 细分：是否 token>0（能力型）
    empty_tok0 = [iid for iid in empty_ids if per[iid]['itok'] == 0 and per[iid]['otok'] == 0]
    empty_tok_pos = [iid for iid in empty_ids if per[iid]['itok'] > 0 or per[iid]['otok'] > 0]

    # 同题对照：qiming 错(非 resolved) 且 arm0 对(resolved)
    a0_resolved = set(a0.get('resolved_ids', []))
    qiming_wrong = set(all_ids) - resolved  # 所有非 resolved
    mc = sorted(qiming_wrong & a0_resolved)   # qiming 错、arm0 对
    mc_reverse = sorted((resolved) - a0_resolved)  # qiming 对、arm0 错

    out[name] = dict(
        pass_at_1=dict(arm5=len(resolved), arm0=len(a0_resolved),
                       arm5_pct=round(100*len(resolved)/500, 1),
                       arm0_pct=round(100*len(a0_resolved)/500, 1)),
        buckets=dict(
            infra=dict(n=len(infra_ids), ids=infra_ids),
            empty_patch=dict(n=len(empty_ids), ids=empty_ids,
                             token0=len(empty_tok0), token_pos=len(empty_tok_pos)),
            eval_error=dict(n=len(error_ids), ids=error_ids, reasons=reason_buckets),
            ambiguous=dict(n=len(ambiguous_ids), ids=ambiguous_ids),
            test_fail=dict(n=len(test_fail_ids)),
            loop_input_gt_1M=dict(n=len(loop_gt1m), ncall_ge100=len(loop_gt1m_ncall_hi)),
        ),
        mcnemar=dict(qiming_wrong_arm0_right=len(mc),
                     qiming_right_arm0_wrong=len(mc_reverse), ids=mc[:80]),
        token=dict(
            arm5_mean_input=round(sum(v['itok'] for v in per.values())/len(per), 0),
            arm5_total_input=sum(v['itok'] for v in per.values()),
            arm5_total_output=sum(v['otok'] for v in per.values()),
            arm5_total_ncall=sum(v['ncall'] for v in per.values()),
        ),
    )
    print(f"=== {name} ===")
    print(f"  Pass@1 arm5={len(resolved)} ({100*len(resolved)/500:.1f}%)  arm0={len(a0_resolved)} ({100*len(a0_resolved)/500:.1f}%)")
    print(f"  infra={len(infra_ids)} empty={len(empty_ids)}(tok0={len(empty_tok0)},tok>0={len(empty_tok_pos)}) error={len(error_ids)} ambiguous={len(ambiguous_ids)} test_fail={len(test_fail_ids)}")
    print(f"  error reasons: { {k:len(v) for k,v in reason_buckets.items()} }")
    print(f"  loop(input>1M)={len(loop_gt1m)}  (ncall>=100: {len(loop_gt1m_ncall_hi)})")
    print(f"  McNemar: qiming错arm0对={len(mc)}  qiming对arm0错={len(mc_reverse)}")
    print()

with open('reports/rca_qiming_arm5_3group_20261221.json', 'w') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("saved -> reports/rca_qiming_arm5_3group_20261221.json")
