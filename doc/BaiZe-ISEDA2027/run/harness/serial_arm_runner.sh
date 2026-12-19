#!/bin/bash
# serial_arm_runner.sh — Start a single ablation arm for serial execution
# Preserves existing gw_proxy usage logs (does NOT truncate).
#
# Usage: bash serial_arm_runner.sh <arm_id> <run_tag>
# Example: bash serial_arm_runner.sh 2 run2
#
# Env: ABLATION_IDS_FILE must be set to the ablation set file.

set -euo pipefail

ARM_ID="${1:?Usage: $0 <arm_id> <run_tag>}"
RUN_TAG="${2:-run2}"

HERE="$(cd "$(dirname "$0")" && pwd)"
VF_DIR="$HERE/swebench_verified_full"
LOGDIR="$HERE/logs_doubao_pro"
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

# Find the config for this arm
cfg=""
for c in "${CONFIGS[@]}"; do
  IFS=':' read -r id rest <<< "$c"
  if [ "$id" = "$ARM_ID" ]; then cfg="$c"; break; fi
done
if [ -z "$cfg" ]; then echo "ERROR: arm $ARM_ID not found in CONFIGS"; exit 1; fi

IFS=':' read -r id h pol comp think <<< "$cfg"

export ZHULONG_THINKING="$think"
export ZHULONG_COMPACTION="$comp"
export CLINE_THINKING="$think"
export CLINE_COMPACTION="$comp"

if [ -n "${GW_PROXY_PORT_OVERRIDE:-}" ]; then
  export GW_PROXY_PORT="$GW_PROXY_PORT_OVERRIDE"
else
  export GW_PROXY_PORT=$((9100 + ARM_ID))
fi
export GW_USAGE_LOG="/tmp/gw_proxy_usage_arm${ARM_ID}.jsonl"
# DO NOT truncate GW_USAGE_LOG — preserve existing token data

export PRED_SUBDIR="predictions_ablate_${ARM_ID}_${RUN_TAG}"
export WORKDIR_TAG="_ablate_${ARM_ID}_${RUN_TAG}"
export EVAL_TAG="ablate_${ARM_ID}_${RUN_TAG}_"
export RUN_ID_PREFIX="verified_full_ablate_${ARM_ID}_${RUN_TAG}"

if [ "$h" = "zhulong" ] && [ "$pol" = "policy" ]; then
  HARNESS_NAME="zhulong-policy"
elif [ "$h" = "zhulong" ]; then
  HARNESS_NAME="zhulong"
else
  HARNESS_NAME="$h"
fi

# Guard against duplicate
EXISTING_PID=""
for pid in $(pgrep -f "run_verified_full.py predict" 2>/dev/null); do
  subdir=$(tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep "^PRED_SUBDIR=" | cut -d= -f2)
  if [ "$subdir" = "predictions_ablate_${ARM_ID}_${RUN_TAG}" ]; then
    EXISTING_PID=$pid
    break
  fi
done
if [ -n "$EXISTING_PID" ]; then
  echo "SKIP [#$ARM_ID] already running (PID=$EXISTING_PID)"
  exit 0
fi

IDS_ARG=()
if [ -n "${ABLATION_IDS_FILE:-}" ] && [ -f "$ABLATION_IDS_FILE" ]; then
  IDS_ARG=(--ids-file "$ABLATION_IDS_FILE")
fi

LOG="$LOGDIR/ablate_${ARM_ID}_${RUN_TAG}.log"
echo "Starting [#$ARM_ID] $HARNESS_NAME pol=$pol comp=$comp think=$think -> $LOG"
echo "  GW_USAGE_LOG=$GW_USAGE_LOG (preserved, not truncated)"
echo "  Remaining cases will resume from existing predictions."

nice -n 19 setsid python3 "$VF_DIR/run_verified_full.py" predict \
  --harness "$HARNESS_NAME" --workers "$PREDICT_WORKERS" "${IDS_ARG[@]}" \
  >> "$LOG" 2>&1 &
PID=$!
echo "  PID=$PID"
echo "  Started at $(date)"
