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

# 2026-12-04: 9090 now serves the harness LOOP's own cline agent (glm-5.2 via
# /cloud, restarted by ops RUN_ID 313). The ablation must use a DEDICATED proxy
# so it does not collide with / break the loop's cline. Default = 9100 (first of
# the 9100-9108 per-arm range). Override with GW_PROXY_PORT env if needed.
export OPENAI_API_KEY="dummy-key-for-proxy"
export PREDICT_WORKERS="${PREDICT_WORKERS:-1}"
# Per-arm proxy: arm i uses port 9100+i with its own GW_USAGE_LOG.
# GW_PROXY_PORT and GW_USAGE_LOG are set PER-ARM inside the launch loop below.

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
    # Compute harness name (same logic as launch section)
    if [ "$h" = "zhulong" ] && [ "$pol" = "policy" ]; then
      HARNESS_NAME_FOR_STATUS="zhulong-policy"
    elif [ "$h" = "zhulong" ]; then
      HARNESS_NAME_FOR_STATUS="zhulong"
    else
      HARNESS_NAME_FOR_STATUS="$h"
    fi
    pf="$VF_DIR/reports/progress_ablate_${id}_${RUN_TAG}_${HARNESS_NAME_FOR_STATUS}.json"
    done_n=0; patch_n=0; infra_n=0
    if [ -f "$pf" ]; then
      read -r done_n patch_n infra_n < <(python3 -c "
import json,sys
d=json.load(open('$pf'))
r=d.get('results',[])
print(len(r), sum(1 for x in r if x.get('model_patch_len',0)>0), sum(1 for x in r if x.get('classification') in ('infra','blocked')))
" 2>/dev/null || echo "0 0 0")
    fi
    # Check if arm is running: log file modified in last 5 min (setsid detaches from parent)
    LOG_FILE="$LOGDIR/ablate_${id}_${RUN_TAG}.log"
    if [ -f "$LOG_FILE" ]; then
      age=$(( $(date +%s) - $(stat -c %Y "$LOG_FILE" 2>/dev/null || echo 0) ))
      running=$( [ "$age" -lt 300 ] && echo "RUN" || echo "idle" )
    else
      running="idle"
    fi
    printf '  [%s] %-12s pol=%-6s comp=%-7s think=%-6s  %3s/500 done | patch=%3s infra=%3s | %s\n' \
      "$id" "$h" "$pol" "$comp" "$think" "$done_n" "$patch_n" "$infra_n" "$running"
  done
  echo ""
  echo "Per-arm gw_proxy status:"
  for i in $(seq 0 8); do
    p=$((9100 + i))
    echo "  arm$i gw_proxy:$p $(ss -tlnp 2>/dev/null | grep -q \":${p} \" && echo UP || echo DOWN)"
  done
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
  *) echo "Usage: $0 {run1|run2|run3|status|stop} [arm_id]"; echo "  arm_id (optional): launch only that single arm (0-8), for L1 canary / staggered ladder"; exit 1 ;;
esac

# Optional 2nd positional arg = single arm id (0-8) to launch ONLY that arm.
# Used for the concurrency ladder (L1=1 arm, L2=2 arms launched one-by-one, ...).
# When empty, all 9 arms launch (legacy behaviour).
ARM_FILTER="${2:-}"

export PRED_SUBDIR_BASE="predictions_ablate"
# NOTE: EVAL_TAG and RUN_ID_PREFIX are set PER-ARM inside the loop (include arm id)
# to prevent arms with the same harness name from sharing progress/eval files.
export WORKDIR_TAG="_ablate_${RUN_TAG}"

echo "========================================"
echo "SWE-bench Verified 500 × 9 configs | $RUN_TAG"
echo "  Model: $HARNESS_MODEL  per-arm gw_proxy: 9100-9108"
echo "  Token collection: GW_USAGE_LOG per arm (/tmp/gw_proxy_usage_arm{0-8}.jsonl)"
echo "  Arm filter: ${ARM_FILTER:-all 9}"
echo "  Start: $(date)"
echo "========================================"

# Verify per-arm proxies are up (start them if missing)
for i in $(seq 0 8); do
  port=$((9100 + i))
  if ! ss -tlnp 2>/dev/null | grep -q ":${port} "; then
    echo "WARNING: gw_proxy:$port (arm$i) not running — start with: bash /nas_train/app.e0031982/harness_work/start_per_arm_proxies.sh"
  fi
done

PIDS=()
for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id h pol comp think <<< "$cfg"

  # Single-arm filter: skip arms that don't match ARM_FILTER
  if [ -n "$ARM_FILTER" ] && [ "$id" != "$ARM_FILTER" ]; then
    continue
  fi

  # Per-arm env
  export ZHULONG_THINKING="$think"
  export ZHULONG_COMPACTION="$comp"
  export CLINE_THINKING="$think"
  export CLINE_COMPACTION="$comp"

  # Per-arm proxy + token usage log (2026-12-06 user令: 采集token使用量)
  # arm i → port 9100+i → usage log /tmp/gw_proxy_usage_arm{i}.jsonl
  export GW_PROXY_PORT=$((9100 + id))
  export GW_USAGE_LOG="/tmp/gw_proxy_usage_arm${id}.jsonl"
  : > "$GW_USAGE_LOG"

  # Per-arm isolations
  arm_tag="ablate_${id}_${h}_${pol}_${comp}_${think}"
  export PRED_SUBDIR="predictions_ablate_${id}_${RUN_TAG}"
  export WORKDIR_TAG="_ablate_${id}_${RUN_TAG}"
  # CRITICAL FIX 2026-12-04: per-arm EVAL_TAG + RUN_ID_PREFIX (include arm id)
  # Without this, arms 0-3 (all harness=zhulong) share one progress file → race condition.
  export EVAL_TAG="ablate_${id}_${RUN_TAG}_"
  export RUN_ID_PREFIX="verified_full_ablate_${id}_${RUN_TAG}"

  # Determine harness name for run_verified_full.py
  if [ "$h" = "zhulong" ] && [ "$pol" = "policy" ]; then
    HARNESS_NAME="zhulong-policy"
  elif [ "$h" = "zhulong" ]; then
    HARNESS_NAME="zhulong"
  else
    HARNESS_NAME="$h"
  fi

  LOG="$LOGDIR/ablate_${id}_${RUN_TAG}.log"

  # Guard against duplicate launches: skip if a runner for this arm is already alive.
  # Check by pgrep for the exact pred subdir pattern in the process args.
  EXISTING_PID=$(pgrep -f "predictions_ablate_${id}_${RUN_TAG}" 2>/dev/null || true)
  if [ -n "$EXISTING_PID" ]; then
    echo "SKIP [#$id] already running (PID=$EXISTING_PID) — predictions_ablate_${id}_${RUN_TAG}"
    continue
  fi

  echo "Starting [#$id] $HARNESS_NAME pol=$pol comp=$comp think=$think -> $LOG"

  # 用户令 2026-12-06: 9 臂跑同一固定 ablation 清单（禁止事后取交集）。
  # 设 ABLATION_IDS_FILE=<绝对路径> 即启用；9 臂读到同一份 instance_id 清单 → 同集可比。
  # 未设则行为与旧版完全一致（跑 verified_500 全量，由 stop_arms_at_100.sh 截断）。
  IDS_ARG=()
  if [ -n "${ABLATION_IDS_FILE:-}" ]; then
    if [ -f "$ABLATION_IDS_FILE" ]; then
      IDS_ARG=(--ids-file "$ABLATION_IDS_FILE")
      echo "  ablation set: $ABLATION_IDS_FILE ($(wc -l < "$ABLATION_IDS_FILE" 2>/dev/null) ids)"
    else
      echo "  WARNING: ABLATION_IDS_FILE=$ABLATION_IDS_FILE 不存在，回退为全量" >&2
    fi
  fi

  # CRITICAL FIX 2026-12-04: use setsid (not nohup) to fully detach from parent
  # process group. nohup only ignores SIGHUP; setsid creates a new session so
  # SIGTERM to the parent (cline agent timeout) does not kill background predicts.
  nice -n 19 setsid python3 "$VF_DIR/run_verified_full.py" predict \
    --harness "$HARNESS_NAME" --workers "$PREDICT_WORKERS" "${IDS_ARG[@]}" \
    > "$LOG" 2>&1 &
  PID=$!
  PIDS+=($PID)
  echo "  PID=$PID"
  sleep 10  # stagger startup to reduce 429 pressure on shared gw_proxy
done

echo ""
if [ -n "$ARM_FILTER" ]; then
  echo "Arm #$ARM_FILTER launched for $RUN_TAG. PID: ${PIDS[*]}"
else
  echo "All 9 arms launched for $RUN_TAG. PIDs: ${PIDS[*]}"
fi
echo "Logs: $LOGDIR/ablate_*_${RUN_TAG}.log"
echo "Monitor: bash $0 status"
