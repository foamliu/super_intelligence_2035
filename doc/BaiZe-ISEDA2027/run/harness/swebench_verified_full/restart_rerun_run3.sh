#!/bin/bash
# restart_rerun_run3.sh — Restart 429-poison rerun with per-arm gw_proxy + GW_USAGE_LOG
# Fixes: all 7 arms were on port 9100 without GW_USAGE_LOG → token usage not captured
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
export OPENAI_API_KEY="dummy-key-for-proxy"
export PREDICT_WORKERS=1
export RUN_TAG="run3"

# arm:harness:compaction:thinking:gw_port:gw_usage_log
CONFIGS=(
  "0:zhulong:basic:low:9100:/tmp/gw_proxy_usage_arm0.jsonl"
  "1:zhulong:basic:medium:9101:/tmp/gw_proxy_usage_arm1.jsonl"
  "2:zhulong:agentic:low:9106:/tmp/gw_proxy_usage_arm2.jsonl"
  "3:zhulong:agentic:medium:9102:/tmp/gw_proxy_usage_arm3.jsonl"
  "5:zhulong-policy:basic:medium:9104:/tmp/gw_proxy_usage_arm5.jsonl"
  "7:zhulong-policy:agentic:medium:9105:/tmp/gw_proxy_usage_arm7.jsonl"
  "8:cline-patched:basic:medium:9103:/tmp/gw_proxy_usage_arm4.jsonl"
)

echo "========================================"
echo "Restart rerun run3 (per-arm gw_proxy) | $(date)"
echo "========================================"

for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id h comp think gw_port gw_log <<< "$cfg"

  export PRED_SUBDIR="predictions_ablate_${id}_${RUN_TAG}"
  export PRED_SUBDIR_BASE="predictions_ablate"
  export WORKDIR_TAG="_ablate_${id}_${RUN_TAG}"
  export EVAL_TAG="ablate_${id}_${RUN_TAG}_"
  export RUN_ID_PREFIX="verified_full_ablate_${id}_${RUN_TAG}"
  export GW_PROXY_PORT="$gw_port"
  export GW_USAGE_LOG="$gw_log"
  export ZHULONG_THINKING="$think"
  export ZHULONG_COMPACTION="$comp"
  export CLINE_THINKING="$think"
  export CLINE_COMPACTION="$comp"

  if [ "$h" = "zhulong-policy" ]; then
    HARNESS_NAME="zhulong-policy"
  elif [ "$h" = "zhulong" ]; then
    HARNESS_NAME="zhulong"
  else
    HARNESS_NAME="$h"
  fi

  LOG="$LOGDIR/rerun3_ablate_${id}_${RUN_TAG}.log"
  echo "[$(date)] Starting arm$id ($h comp=$comp think=$think) gw_port=$gw_port gw_log=$gw_log"

  nice -n 19 python3 "$VF_DIR/run_verified_full.py" predict \
    --harness "$HARNESS_NAME" --workers 1 \
    --ids-file "$VF_DIR/ablation_set_200.txt" \
    > "$LOG" 2>&1 &

  echo "[$(date)] arm$id PID=$!"
  sleep 2
done

echo ""
echo "[$(date)] All 7 arms launched. Monitoring..."
wait
echo "[$(date)] All 7 arms done."
