#!/bin/bash
# launch_429poison_rerun.sh — rerun 429-poison cases for 7 arms (0,1,2,3,5,7,8)
# Uses is_predicted() fix: auto-skips has_patch + genuine ability_fail, only reruns empty+0tok.
# All arms use GW_PROXY_PORT=9100 (gw_proxy_dual, key1=project + key2=personal).
# Night shift: 7 arms parallel (arm4 already running separately).

set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
VF_DIR="$HERE/swebench_verified_full"
LOGDIR="$HERE/logs_doubao_pro"
RUN_TAG="run3"
IDS_FILE="$VF_DIR/ablation_set_200.txt"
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
export PRED_SUBDIR_BASE="predictions_ablate"

# 7 arms to rerun (arm4 already running, arm6 clean)
# id:harness:policy:compaction:thinking
CONFIGS=(
  "0:zhulong:none:basic:low"
  "1:zhulong:none:basic:medium"
  "2:zhulong:none:agentic:low"
  "3:zhulong:none:agentic:medium"
  "5:zhulong:policy:basic:medium"
  "7:zhulong:policy:agentic:medium"
  "8:cline-patched:none:basic:medium"
)

echo "========================================"
echo "429-poison rerun | 7 arms | $RUN_TAG"
echo "  Model: $HARNESS_MODEL  gw_proxy: :9100 (dual key)"
echo "  Start: $(date)"
echo "========================================"

PIDS=()
for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id h pol comp think <<< "$cfg"

  export ZHULONG_THINKING="$think"
  export ZHULONG_COMPACTION="$comp"
  export CLINE_THINKING="$think"
  export CLINE_COMPACTION="$comp"

  export GW_PROXY_PORT=9100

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

  LOG="$LOGDIR/ablate_${id}_${RUN_TAG}_429rerun.log"

  EXISTING_PID=$(pgrep -f "predictions_ablate_${id}_${RUN_TAG}" 2>/dev/null || true)
  if [ -n "$EXISTING_PID" ]; then
    echo "SKIP [#$id] already running (PID=$EXISTING_PID)"
    continue
  fi

  echo "Starting [#$id] $HARNESS_NAME pol=$pol comp=$comp think=$think -> $LOG"

  nice -n 19 setsid python3 "$VF_DIR/run_verified_full.py" predict \
    --harness "$HARNESS_NAME" --workers 1 --ids-file "$IDS_FILE" \
    > "$LOG" 2>&1 &
  PID=$!
  PIDS+=($PID)
  echo "  PID=$PID"
  sleep 10
done

echo ""
echo "429-poison rerun launched. PIDs: ${PIDS[*]}"
echo "Logs: $LOGDIR/ablate_*_${RUN_TAG}_429rerun.log"
