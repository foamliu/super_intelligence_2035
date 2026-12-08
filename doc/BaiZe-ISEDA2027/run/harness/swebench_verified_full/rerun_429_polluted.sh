#!/bin/bash
# rerun_429_polluted.sh — Rerun 121 429-polluted cases (9 arms serially)
# Uses project key via gw_proxy:9100
# Each arm overwrites its predictions_ablate_{i}_run2/ with fresh predictions
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
VF_DIR="$HERE"
LOGDIR="$HERE/../logs_doubao_pro"
mkdir -p "$LOGDIR"

export HARNESS_MODEL="deepseek-v4-flash"
export MODEL_SUFFIX="deepseek-v4-flash"
export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

export OPENAI_API_KEY="dummy-key-for-proxy"
export PREDICT_WORKERS=1
export GW_PROXY_PORT=9100
export GW_USAGE_LOG="/tmp/gw_proxy_usage_rerun429.jsonl"

# 9 configs: id:harness:policy:compaction:thinking
CONFIGS=(
  "0:zhulong:none:basic:low"
  "1:zhulong:none:basic:medium"
  "2:zhulong:none:agentic:low"
  "3:zhulong:none:agentic:medium"
  "4:zhulong:policy:basic:low"
  "5:zhulong:policy:basic:medium"
  "6:zhulong:policy:agentic:low"
  "7:zhulong:policy:agentic:medium"
  "8:cline-patched:none:basic:medium"
)

RUN_TAG="run2"

echo "========================================"
echo "Rerun 429-polluted cases | $RUN_TAG"
echo "  Start: $(date)"
echo "  gw_proxy:9100 (project key)"
echo "========================================"

for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id h pol comp think <<< "$cfg"

  IDS_FILE="$VF_DIR/rerun_429_suspect_arm${id}.txt"
  if [ ! -f "$IDS_FILE" ] || [ ! -s "$IDS_FILE" ]; then
    echo "[$(date)] arm$id: no suspect cases, skipping"
    continue
  fi

  N=$(wc -l < "$IDS_FILE")
  echo "[$(date)] arm$id: rerunning $N cases ($h pol=$pol comp=$comp think=$think)"

  # Delete old prediction files so is_predicted() doesn't skip them
  export PRED_SUBDIR="predictions_ablate_${id}_${RUN_TAG}"
  PRED_DIR="$VF_DIR/$PRED_SUBDIR"
  if [ "$h" = "zhulong" ] && [ "$pol" = "policy" ]; then
    HARNESS_PREFIX="zhulong-policy"
  elif [ "$h" = "zhulong" ]; then
    HARNESS_PREFIX="zhulong"
  else
    HARNESS_PREFIX="$h"
  fi
  DELETED=0
  while IFS= read -r sid; do
    [ -z "$sid" ] && continue
    PF="$PRED_DIR/${HARNESS_PREFIX}__${sid}.json"
    if [ -f "$PF" ]; then
      rm -f "$PF"
      DELETED=$((DELETED + 1))
    fi
  done < "$IDS_FILE"
  echo "[$(date)] arm$id: deleted $DELETED old prediction files"

  export ZHULONG_THINKING="$think"
  export ZHULONG_COMPACTION="$comp"
  export CLINE_THINKING="$think"
  export CLINE_COMPACTION="$comp"

  export PRED_SUBDIR="predictions_ablate_${id}_${RUN_TAG}"
  export WORKDIR_TAG="_ablate_${id}_${RUN_TAG}"
  export EVAL_TAG="ablate_${id}_${RUN_TAG}_"
  export RUN_ID_PREFIX="verified_full_ablate_${id}_${RUN_TAG}"

  if [ "$h" = "zhulong" ] && [ "$pol" = "policy" ]; then
    HARNESS_NAME="zhulong-policy"
  elif [ "$h" = "zhulong" ]; then
    HARNESS_NAME="zhulong"
  else
    HARNESS_NAME="$h"
  fi

  LOG="$LOGDIR/rerun429_ablate_${id}_${RUN_TAG}.log"

  nice -n 19 python3 "$VF_DIR/run_verified_full.py" predict \
    --harness "$HARNESS_NAME" --workers 1 \
    --ids-file "$IDS_FILE" \
    > "$LOG" 2>&1

  echo "[$(date)] arm$id: predict done, checking results..."
  
  python3 -c "
import json, os
pred_dir = '$VF_DIR/predictions_ablate_${id}_${RUN_TAG}'
ids = open('$IDS_FILE').read().strip().split('\n')
prefix = '${HARNESS_NAME}__'
nonempty = 0
total = 0
for sid in ids:
    sid = sid.strip()
    if not sid: continue
    total += 1
    fp = os.path.join(pred_dir, f'{prefix}{sid}.json')
    if not os.path.exists(fp): continue
    try:
        d = json.load(open(fp))
        if isinstance(d, list) and d and d[0].get('model_patch'):
            nonempty += 1
    except: pass
print(f'  arm${id}: {nonempty}/{total} non-empty patches after rerun')
" 2>/dev/null || echo "  (count failed)"

done

echo ""
echo "[$(date)] All 9 arms predict done. Starting eval..."

# Eval phase: re-eval all 9 arms (even unchanged ones, to regenerate consistent reports)
for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id h pol comp think <<< "$cfg"

  IDS_FILE="$VF_DIR/rerun_429_suspect_arm${id}.txt"
  if [ ! -f "$IDS_FILE" ] || [ ! -s "$IDS_FILE" ]; then
    continue
  fi

  if [ "$h" = "zhulong" ] && [ "$pol" = "policy" ]; then
    HARNESS_NAME="zhulong-policy"
  elif [ "$h" = "zhulong" ]; then
    HARNESS_NAME="zhulong"
  else
    HARNESS_NAME="$h"
  fi

  export PRED_SUBDIR="predictions_ablate_${id}_${RUN_TAG}"
  export WORKDIR_TAG="_ablate_${id}_${RUN_TAG}"
  export EVAL_TAG="ablate_${id}_${RUN_TAG}_"
  export RUN_ID_PREFIX="verified_full_ablate_${id}_${RUN_TAG}"

  LOG="$LOGDIR/rerun429_eval_ablate_${id}_${RUN_TAG}.log"
  echo "[$(date)] arm$id: eval..."
  nice -n 19 python3 "$VF_DIR/run_verified_full.py" eval \
    --harness "$HARNESS_NAME" --max_workers 8 \
    > "$LOG" 2>&1
  echo "[$(date)] arm$id: eval done"
done

echo ""
echo "[$(date)] All eval done. Regenerating report..."
# Regenerate report
python3 "$HERE/../gen_report_9way_ablation_run2.py" > "$LOGDIR/rerun429_report_gen.log" 2>&1 || true

echo "[$(date)] Rerun 429 polluted: COMPLETE"
