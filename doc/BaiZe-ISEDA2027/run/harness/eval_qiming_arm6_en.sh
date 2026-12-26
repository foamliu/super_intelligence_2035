#!/usr/bin/env bash
# eval_qiming_arm6_en.sh — arm6 = qiming + 英文 system prompt（SWE-bench Verified 500）单路 eval
#
# 2026-12-23 用户令：arm6 六路独立收口，哪路先收口就对该路独立 eval + 报告。
# 本脚本对「已收口的一路」arm6 qiming 英文预测做 swebench harness eval（check.py 判分），
# 产出 reports/eval_ablate_arm6_<RUN_TAG>.json（resolved/failed/infra_or_quota）。
#
# 用法:
#   bash eval_qiming_arm6_en.sh <MODEL_SUFFIX> <RUN_TAG>
#     MODEL_SUFFIX ∈ deepseek-v4-pro-cloud | qwen3.8-27b | kimi-k2.6-cloud | glm-5.2 | deepseek-v4-flash
#     RUN_TAG      = 1222_<模型>_arm6_en（与 predictions_ablate_arm6_<RUN_TAG> 目录对应）
#
# 前置: 该路 total 已达 500 且 infra 空 patch 已 resume 补齐（0-token 已重跑），否则先 clean。
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SWB_DIR="$HERE/swebench_verified_full"

MODEL_SUFFIX="${1:-}"
RUN_TAG="${2:-}"
if [ -z "$MODEL_SUFFIX" ] || [ -z "$RUN_TAG" ]; then
  echo "用法: bash $0 <MODEL_SUFFIX> <RUN_TAG>" >&2
  echo "  MODEL_SUFFIX ∈ deepseek-v4-pro-cloud | qwen3.8-27b | kimi-k2.6-cloud | glm-5.2 | deepseek-v4-flash" >&2
  exit 2
fi

PRED_DIR="$SWB_DIR/predictions_ablate_arm6_${RUN_TAG}"
IDS_FILE="$SWB_DIR/verified_500_ids.txt"
RUN_ID="verified_full_arm6_en_${RUN_TAG}"
EVAL_JSON="$SWB_DIR/reports/eval_ablate_arm6_${RUN_TAG}.json"
MERGED="$SWB_DIR/predictions_ablate_arm6_${RUN_TAG}_merged.json"
EVAL_MAX_WORKERS="${EVAL_MAX_WORKERS:-4}"
LOG="/tmp/eval_qiming_arm6_${RUN_TAG}.log"

echo "[$(date '+%T')] eval arm6 en ${RUN_TAG} start (model=$MODEL_SUFFIX workers=$EVAL_MAX_WORKERS)" | tee -a "$LOG"

if [ ! -d "$PRED_DIR" ]; then
  echo "[$(date '+%T')] ABORT: pred dir not found: $PRED_DIR" | tee -a "$LOG"; exit 2
fi

# ── 0-token infra 防御：先扫空 patch，报告但把 0-token 标 infra（不入能力 Pass@1）──
python3 - "$PRED_DIR" <<'PY' | tee -a "$LOG"
import json, glob, os, sys
pdir = sys.argv[1]
files = sorted(glob.glob(os.path.join(pdir, 'qiming__*.json')))
empty = []; n = 0
for f in files:
    try:
        d = json.load(open(f))
        items = d if isinstance(d, list) else [d]
        for p in items:
            n += 1
            if not (p.get('model_patch') or '').strip():
                u = p.get('usage') if isinstance(p.get('usage'), dict) else {}
                tt = u.get('total_tokens', p.get('total_tokens'))
                empty.append((os.path.basename(f), tt))
    except Exception as e:
        print(f'  WARN skip {f}: {e}')
print(f'  [scan] predictions={n} empty_patch={len(empty)}')
for e in empty:
    print(f'    empty: {e[0]} tok={e[1]}')
PY

# ── merge predictions ──
python3 -c "
import json, glob, os, sys
pdir = '$PRED_DIR'
files = sorted(glob.glob(os.path.join(pdir, 'qiming__*.json')))
merged = []
for f in files:
    try:
        d = json.load(open(f))
        if isinstance(d, list): merged.extend(d)
        elif isinstance(d, dict): merged.append(d)
    except Exception as e:
        print(f'  WARN: skip {f}: {e}', file=sys.stderr)
json.dump(merged, open('$MERGED', 'w'), indent=2)
print(f'  merged {len(merged)} predictions -> $MERGED')
" >> "$LOG" 2>&1

[ -f "$MERGED" ] || { echo "[$(date '+%T')] ABORT: merged not created" | tee -a "$LOG"; exit 2; }

EVAL_IDS=$(python3 -c "
import json
d = json.load(open('$MERGED'))
ids = [p.get('instance_id','') for p in d if p.get('instance_id','')]
print(' '.join(ids))
")
[ -z "$EVAL_IDS" ] && { echo "[$(date '+%T')] ABORT: no instance ids" | tee -a "$LOG"; exit 2; }

echo "[$(date '+%T')] run_evaluation run_id=$RUN_ID instances=$(echo $EVAL_IDS | wc -w)" | tee -a "$LOG"
cd "$SWB_DIR"
sg docker -c "python3 -m swebench.harness.run_evaluation \
  --predictions_path $MERGED \
  --dataset_name $SWB_DIR/enriched_500.json \
  --split test \
  --instance_ids $EVAL_IDS \
  --max_workers $EVAL_MAX_WORKERS \
  --run_id $RUN_ID \
  --timeout 1800" >> "$LOG" 2>&1
RC=$?
echo "[$(date '+%T')] run_evaluation rc=$RC" | tee -a "$LOG"

# ── 抽取 resolved/failed/infra ──
# no_report 分类（2026-12-26 修正）：空 patch + token>0 ⇒ ability 失败；空 patch + 0-token ⇒ infra；
# 非空 patch 但无 report ⇒ timeout/eval error ⇒ failed。🚫 一律 no_report 当 infra 会虚高 Pass@1。
python3 -c "
import json, os, glob
run_id = '$RUN_ID'
eval_log_root = os.path.join('$SWB_DIR', 'logs', 'evaluation')
model = 'qiming-$MODEL_SUFFIX'
all_ids = [l.strip() for l in open('$IDS_FILE') if l.strip()]
merged_map = {p.get('instance_id'): p for p in json.load(open('$MERGED'))}
summary = {'harness': 'qiming', 'harness_code': 'qiming', 'run_id': run_id,
           'model_suffix': '$MODEL_SUFFIX', 'run_tag': '$RUN_TAG', 'lang': 'en',
           'n': len(all_ids), 'resolved': [], 'failed': [], 'infra_or_quota': []}
for iid in all_ids:
    rj = os.path.join(eval_log_root, run_id, model, iid, 'report.json')
    if not os.path.exists(rj):
        cands = glob.glob(os.path.join(eval_log_root, run_id, '*', iid, 'report.json'))
        rj = cands[0] if cands else None
    if rj is None or not os.path.exists(rj):
        p = merged_map.get(iid)
        patch = (p.get('model_patch') or '').strip() if p else ''
        u = p.get('usage') if (p and isinstance(p.get('usage'), dict)) else {}
        tt = u.get('total_tokens', (p or {}).get('total_tokens'))
        if not patch and tt in (None, 0):
            summary['infra_or_quota'].append(iid + '(empty_patch_0token)')
        else:
            summary['failed'].append(iid)  # ability 空 patch 或 timeout/eval error
        continue
    try:
        rep = json.load(open(rj))
        inst_rep = rep.get(iid, rep) if isinstance(rep, dict) else {}
        resolved = inst_rep.get('resolved', False)
        (summary['resolved'] if resolved else summary['failed']).append(iid)
    except Exception as e:
        summary['infra_or_quota'].append(f'{iid}({e})')
json.dump(summary, open('$EVAL_JSON', 'w'), indent=2)
print(f'  arm6 en eval ({run_id}): resolved={len(summary[\"resolved\"])} failed={len(summary[\"failed\"])} infra={len(summary[\"infra_or_quota\"])}')
print(f'  -> $EVAL_JSON')
" >> "$LOG" 2>&1

echo "[$(date '+%T')] DONE. eval JSON: $EVAL_JSON" | tee -a "$LOG"
