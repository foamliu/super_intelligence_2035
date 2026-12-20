#!/bin/bash
# launch_ablation_v3_fixed.sh — 5-arm thinking ablation with per-arm proxy isolation
# Fix 2026-12-02: cline reads openAiBaseUrl from globalState.json, NOT OPENAI_BASE_URL env.
# run_single.py now creates per-arm data_dir with per-arm globalState.json → per-arm proxy.
# Per-arm gw_proxy (9093-9097) must already be running (reuse, do NOT restart).
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
VF_DIR="$HERE/swebench_verified_full"
LOGDIR="$HERE/logs_doubao_pro"
mkdir -p "$LOGDIR"

DOUBAO_MODEL="doubao-seed-2.0-pro-cloud"

# Arms: thinking_level gw_port
ARMS=(
  "none 9093"
  "low 9094"
  "medium 9095"
  "high 9096"
  "xhigh 9097"
)

for arm_spec in "${ARMS[@]}"; do
  read -r thinking port <<< "$arm_spec"
  LOG="$LOGDIR/zhulong_thinking_${thinking}_run1.log"
  echo "Starting arm=$thinking port=$port -> $LOG"
  env \
    ZHULONG_THINKING="$thinking" \
    ZHULONG_RUN="1" \
    GW_PROXY_PORT="$port" \
    GW_USAGE_LOG="/tmp/gw_proxy_usage_${thinking}_run1.jsonl" \
    WORKDIR_TAG="_ablate_${thinking}_run1" \
    RUN_ID_PREFIX="verified_full_zhulong_thinking_${thinking}_run1" \
    PRED_SUBDIR="predictions_zhulong_thinking_${thinking}_run1" \
    EVAL_TAG="eval_zhulong_thinking_${thinking}_run1_" \
    HARNESS_MODEL="$DOUBAO_MODEL" \
    MODEL_SUFFIX="$DOUBAO_MODEL" \
    PREDICT_WORKERS="1" \
    PYTHONUNBUFFERED=1 \
    no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com" \
    NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com" \
    OPENAI_API_KEY="dummy-key-for-proxy" \
    PATH="$HOME/.bun/bin:$PATH" \
    nice -n 19 nohup python3 "$VF_DIR/run_verified_full.py" predict \
      --harness zhulong --workers 1 \
      > "$LOG" 2>&1 &
  echo "  PID=$!"
  sleep 2
done

echo ""
echo "All 5 arms launched. Monitor:"
echo "  ps -eo pid=,args= | grep run_verified_full | grep -v grep"
echo "  ss -tnp | grep '909[3-7]'"
echo "  for arm in none low medium high xhigh; do echo \"=== \$arm ===\"; wc -l /tmp/gw_proxy_usage_\${arm}_run1.jsonl 2>/dev/null; done"
