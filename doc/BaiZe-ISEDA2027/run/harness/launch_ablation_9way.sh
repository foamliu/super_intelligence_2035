#!/bin/bash
# launch_ablation_9way.sh — SWE-bench Verified 500 × 9 configs × 3 runs
# Ablation: policy(无/有) × compact(basic/agentic) × thinking(low/medium) + cline baseline
# Model: deepseek-v4-flash via gw_proxy
#
# Usage:
#   bash launch_ablation_9way.sh run1      # launch all 9 arms for run1
#   bash launch_ablation_9way.sh run2      # launch all 9 arms for run2
#   bash launch_ablation_9way.sh run3      # launch all 9 arms for run3
#   bash launch_ablation_9way.sh status    # show progress
#   bash launch_ablation_9way.sh stop      # kill all
#

set -euo pipefail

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

export GW_PROXY_PORT="9090"
export OPENAI_API_KEY="dummy-key-for-proxy"
export PREDICT_WORKERS="${PREDICT_WORKERS:-1}"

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

RUN_TAG="${2:-run1}"

# ── status ──
if [ "${1:-}" = "status" ]; then
  echo "=== Ablation 9-way status (deepseek-v4-flash) ==="
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id h pol comp think <<< "$cfg"
    tag="ablate_${id}_${h}_${pol}_${comp}_${think}"
    pf="$VF_DIR/reports/progress_ablate_${id}_${RUN_TAG}.json"
    done_n=0; patch_n=0; infra_n=0
    if [ -f "$pf" ]; then
      read -r done_n patch_n infra_n < <(python3 -c "
import json,sys
d=json.load(open('$pf'))
r=d.get('results',[])
print(len(r), sum(1 for x in r if x.get('model_patch_len',0)>0), sum(1 for x in r if x.get('classification') in ('infra','blocked')))
" 2>/dev/null || echo "0 0 0")
    fi
    running=$(pgrep -f "predict.*ablate_${id}" >/dev/null 2>&1 && echo "RUN" || echo "idle")
    printf '  [%s] %-12s pol=%-6s comp=%-7s think=%-6s  %3s/500 done | patch=%3s infra=%3s | %s\n' \
      "$id" "$h" "$pol" "$comp" "$think" "$done_n" "$patch_n" "$infra_n" "$running"
  done
  echo ""
  echo "gw_proxy: $(pgrep -f 'gw_proxy.*9090' >/dev/null 2>&1 && echo UP || echo DOWN)"
  exit 0
fi

# ── stop ──
if [ "${1:-}" = "stop" ]; then
  echo "Stopping all ablation arms..."
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id _ _ _ _ <<< "$cfg"
    pkill -f "predict.*ablate_${id}" 2>/dev/null || true
  done
  echo "Done."
  exit 0
fi

# ── launch ──
ACTION="${1:-run1}"
case "$ACTION" in
  run1|run2|run3) RUN_TAG="$ACTION" ;;
  *) echo "Usage: $0 {run1|run2|run3|status|stop}"; exit 1 ;;
esac

export PRED_SUBDIR_BASE="predictions_ablate"
export EVAL_TAG="ablate_${RUN_TAG}_"
export RUN_ID_PREFIX="verified_full_ablate_${RUN_TAG}"
export WORKDIR_TAG="_ablate_${RUN_TAG}"

echo "========================================"
echo "SWE-bench Verified 500 × 9 configs | $RUN_TAG"
echo "  Model: $HARNESS_MODEL"
echo "  Start: $(date)"
echo "========================================"

PIDS=()
for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id h pol comp think <<< "$cfg"

  # Per-arm env
  export ZHULONG_THINKING="$think"
  export ZHULONG_COMPACTION="$comp"
  export CLINE_THINKING="$think"
  export CLINE_COMPACTION="$comp"

  # Per-arm isolations
  arm_tag="ablate_${id}_${h}_${pol}_${comp}_${think}"
  export PRED_SUBDIR="predictions_ablate_${id}_${RUN_TAG}"
  export WORKDIR_TAG="_ablate_${id}_${RUN_TAG}"

  # Determine harness name for run_verified_full.py
  if [ "$h" = "zhulong" ] && [ "$pol" = "policy" ]; then
    HARNESS_NAME="zhulong-policy"
  elif [ "$h" = "zhulong" ]; then
    HARNESS_NAME="zhulong"
  else
    HARNESS_NAME="$h"
  fi

  LOG="$LOGDIR/ablate_${id}_${RUN_TAG}.log"
  echo "Starting [#$id] $HARNESS_NAME pol=$pol comp=$comp think=$think -> $LOG"

  nice -n 19 nohup python3 "$VF_DIR/run_verified_full.py" predict \
    --harness "$HARNESS_NAME" --workers "$PREDICT_WORKERS" \
    > "$LOG" 2>&1 &
  PID=$!
  PIDS+=($PID)
  echo "  PID=$PID"
  sleep 2
done

echo ""
echo "All 9 arms launched for $RUN_TAG. PIDs: ${PIDS[*]}"
echo "Logs: $LOGDIR/ablate_*_${RUN_TAG}.log"
echo "Monitor: bash $0 status"
