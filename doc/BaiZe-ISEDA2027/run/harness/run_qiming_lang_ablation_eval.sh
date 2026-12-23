#!/usr/bin/env bash
# qiming prompt 语言消融（zh vs en）英文重跑 60 题的 eval（swebench harness docker）
# 用途：把 predictions_qiming_langablation_flash_en_1221/ 的 60 条 en 预测 merge 后跑 check.py 判分，
#       产出 reports/eval_ablate_lang_ablation_flash_en_1221.json（resolved/failed/infra_or_quota）。
# 前置：r4 resume 已把 5 条 infra-403 补出真 patch（否则 eval 会把 0-token 当能力失败判掉，需先 clean）。
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SWB_DIR="$HERE/swebench_verified_full"
PRED_DIR="$SWB_DIR/predictions_qiming_langablation_flash_en_1221"
IDS_FILE="$SWB_DIR/qiming_lang_ablation_flash_en_1221_ids.txt"
RUN_TAG="lang_ablation_flash_en_1221"
RUN_ID="verified_full_qiming_lang_en_1221"
MODEL_SUFFIX="deepseek-v4-flash"
EVAL_JSON="$SWB_DIR/reports/eval_ablate_lang_ablation_flash_en_1221.json"
EVAL_MAX_WORKERS="${EVAL_MAX_WORKERS:-4}"
LOG="/tmp/eval_qiming_lang_ablation_flash_en_1221.log"

echo "[$(date '+%T')] eval lang-ablation en 60 题 start (workers=$EVAL_MAX_WORKERS)" | tee -a "$LOG"

if [ ! -d "$PRED_DIR" ]; then
  echo "[$(date '+%T')] ABORT: pred dir not found: $PRED_DIR" | tee -a "$LOG"; exit 2
fi

# 0-token infra 防御：任何 model_patch 为空（真 infra 未重跑完）都先报出来，不静默当能力失败
python3 - "$PRED_DIR" <<'PY' | tee -a "$LOG"
import json, glob, os, sys
pdir = sys.argv[1]
files = sorted(glob.glob(os.path.join(pdir, 'qiming__*.json')))
empty = []
n = 0
for f in files:
    try:
        d = json.load(open(f))
        items = d if isinstance(d, list) else [d]
        for p in items:
            n += 1
            if not (p.get('model_patch') or '').strip():
                empty.append((os.path.basename(f), p.get('total_tokens', p.get('usage', {}).get('total_tokens') if isinstance(p.get('usage'), dict) else None)))
    except Exception as e:
        print(f'  WARN skip {f}: {e}')
print(f'  [scan] predictions={n} empty_patch={len(empty)}')
for e in empty:
    print(f'    empty: {e[0]} tok={e[1]}')
PY

MERGED="$SWB_DIR/predictions_qiming_lang_ablation_merged.json"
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

if [ ! -f "$MERGED" ]; then
  echo "[$(date '+%T')] ABORT: merged not created" | tee -a "$LOG"; exit 2
fi

EVAL_IDS=$(python3 -c "
import json
d = json.load(open('$MERGED'))
ids = [p.get('instance_id','') for p in d if p.get('instance_id','')]
print(' '.join(ids))
")

if [ -z "$EVAL_IDS" ]; then
  echo "[$(date '+%T')] ABORT: no instance ids" | tee -a "$LOG"; exit 2
fi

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

python3 -c "
import json, os, glob
run_id = '$RUN_ID'
eval_log_root = os.path.join('$SWB_DIR', 'logs', 'evaluation')
model = 'qiming-$MODEL_SUFFIX'
all_ids = [l.strip() for l in open('$IDS_FILE') if l.strip()]
summary = {'harness': 'qiming', 'harness_code': 'qiming', 'run_id': run_id,
           'n': len(all_ids), 'resolved': [], 'failed': [], 'infra_or_quota': []}
for iid in all_ids:
    rj = os.path.join(eval_log_root, run_id, model, iid, 'report.json')
    if not os.path.exists(rj):
        cands = glob.glob(os.path.join(eval_log_root, run_id, '*', iid, 'report.json'))
        rj = cands[0] if cands else None
    if rj is None or not os.path.exists(rj):
        summary['failed'].append(iid); continue
    try:
        rep = json.load(open(rj))
        inst_rep = rep.get(iid, rep) if isinstance(rep, dict) else {}
        resolved = inst_rep.get('resolved', False)
        (summary['resolved'] if resolved else summary['failed']).append(iid)
    except Exception as e:
        summary['infra_or_quota'].append(f'{iid}({e})')
json.dump(summary, open('$EVAL_JSON', 'w'), indent=2)
print(f'  qiming lang-ablation eval: resolved={len(summary[\"resolved\"])} failed={len(summary[\"failed\"])} infra={len(summary[\"infra_or_quota\"])}')
print(f'  -> $EVAL_JSON')
" >> "$LOG" 2>&1

echo "[$(date '+%T')] DONE. eval JSON: $EVAL_JSON" | tee -a "$LOG"
