#!/bin/bash
# Re-run eval for 7 failed arms (1,2,4,5,6,7,8) - huggingface_hub now installed
set -uo pipefail
VF_DIR="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full"
cd "$VF_DIR"

export OMP_NUM_THREADS="8"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

# arm: harness mapping
declare -A ARM_HARNESS
ARM_HARNESS[1]="zhulong"
ARM_HARNESS[2]="zhulong"
ARM_HARNESS[4]="zhulong-policy"
ARM_HARNESS[5]="zhulong-policy"
ARM_HARNESS[6]="zhulong-policy"
ARM_HARNESS[7]="zhulong-policy"
ARM_HARNESS[8]="cline-patched"

LOGFILE="$VF_DIR/eval_run2_remaining.log"
echo "=== eval_run2_remaining START $(date '+%Y-%m-%d %H:%M:%S') ===" | tee "$LOGFILE"

for arm in 1 2 4 5 6 7 8; do
    h="${ARM_HARNESS[$arm]}"
    PRED_SUBDIR="predictions_ablate_${arm}_run2"
    RUN_ID="verified_full_ablate_${arm}_run2_${h}"
    MERGED="$VF_DIR/${PRED_SUBDIR}/predictions_${h}.json"
    EVAL_LOG="$VF_DIR/logs/eval_${RUN_ID}.log"

    echo "" | tee -a "$LOGFILE"
    echo "[$(date '+%H:%M:%S')] === EVAL arm${arm} (${h}) ===" | tee -a "$LOGFILE"

    if [ ! -f "$MERGED" ]; then
        echo "  SKIP: no merged predictions at $MERGED" | tee -a "$LOGFILE"
        continue
    fi

    # Get instance_ids with non-empty patches
    IDS=$(python3 -c "
import json
d=json.load(open('$MERGED'))
ids=[p['instance_id'] for p in d if p.get('model_patch','').strip()]
print(' '.join(ids))
" 2>/dev/null)

    if [ -z "$IDS" ]; then
        echo "  SKIP: no non-empty patches" | tee -a "$LOGFILE"
        continue
    fi

    N_IDS=$(echo $IDS | wc -w)
    echo "  $N_IDS instances to eval" | tee -a "$LOGFILE"

    CMD="python3 -m swebench.harness.run_evaluation \
        --predictions_path $MERGED \
        --dataset_name $VF_DIR/enriched_500.json \
        --split test \
        --instance_ids $IDS \
        --max_workers 8 \
        --run_id $RUN_ID \
        --timeout 1800"

    sg docker -c "$CMD" > "$EVAL_LOG" 2>&1
    RC=$?
    echo "  eval finished rc=$RC" | tee -a "$LOGFILE"

    # Parse results
    python3 -c "
import json, os
from pathlib import Path
run_id='$RUN_ID'
h='$h'
arm=$arm
all_ids=[l.strip() for l in open('$VF_DIR/ablation_set_100.txt') if l.strip()]
model=f'{h}-deepseek-v4-flash'
eval_root=Path('$VF_DIR/logs/evaluation')/run_id
summary={'harness':h,'harness_code':h,'run_id':run_id,'n':len(all_ids),'resolved':[],'failed':[],'infra_or_quota':[]}
for iid in all_ids:
    rj=eval_root/model/iid/'report.json'
    if not rj.exists():
        cands=list(eval_root.glob(f'*/{iid}/report.json'))
        rj=cands[0] if cands else None
    if rj is None or not rj.exists():
        summary['failed'].append(iid)
        continue
    try:
        rep=json.loads(rj.read_text())
        inst_rep=rep.get(iid,rep) if isinstance(rep,dict) else {}
        resolved=inst_rep.get('resolved',False)
        (summary['resolved'] if resolved else summary['failed']).append(iid)
    except Exception as e:
        summary['infra_or_quota'].append(f'{iid}({e})')
out=Path('$VF_DIR/reports/eval_ablate_${arm}_run2_${h}.json')
out.write_text(json.dumps(summary,indent=2))
print(f'  arm{arm}: resolved={len(summary[\"resolved\"])}/{summary[\"n\"]}={len(summary[\"resolved\"])}%  failed={len(summary[\"failed\"])}  infra={len(summary[\"infra_or_quota\"])}')
" 2>&1 | tee -a "$LOGFILE"
done

echo "" | tee -a "$LOGFILE"
echo "=== eval_run2_remaining DONE $(date '+%Y-%m-%d %H:%M:%S') ===" | tee -a "$LOGFILE"
