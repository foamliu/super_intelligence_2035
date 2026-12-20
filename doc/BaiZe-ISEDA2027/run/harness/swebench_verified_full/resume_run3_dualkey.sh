#!/bin/bash
# resume_run3_dualkey.sh — Resume 9×200 run3 through dual-key proxy (port 9100).
# Skips already-predicted cases (run_verified_full.py has checkpoint resume).
# Created: 2026-12-08
set -uo pipefail
trap '' TERM INT HUP

cd /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full

export HARNESS_MODEL="deepseek-v4-flash"
export MODEL_SUFFIX="deepseek-v4-flash"
export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true
export OPENAI_API_KEY="dummy-key-for-proxy"
export PREDICT_WORKERS=1

# All arms use the dual-key proxy on port 9100
export GW_PROXY_PORT=9100
export GW_USAGE_LOG="/tmp/gw_proxy_dual_usage.jsonl"

LOG="/tmp/resume_run3_dualkey.log"
exec > >(tee -a "$LOG") 2>&1
echo "=== resume_run3_dualkey.sh started $(date '+%Y-%m-%d %H:%M:%S') ==="

# Verify dual-key proxy
if ! curl -s --max-time 10 -o /dev/null -w "%{http_code}" http://127.0.0.1:9100/v1/models 2>/dev/null | grep -q 200; then
    echo "ERROR: dual-key proxy on port 9100 not responding!"
    exit 1
fi
echo "[$(date '+%H:%M:%S')] Dual-key proxy on 9100 verified"

IDS_FILE="ablation_set_200.txt"
TOTAL_IDS=$(wc -l < "$IDS_FILE")
echo "Ablation set: $IDS_FILE ($TOTAL_IDS ids)"

ARM_HARNESS=(zhulong zhulong zhulong zhulong zhulong-policy zhulong-policy zhulong-policy zhulong-policy cline-patched)
RUN_TAG="run3"

# Count remaining per arm
declare -a REMAINING
for i in 0 1 2 3 4 5 6 7 8; do
    HARNESS="${ARM_HARNESS[$i]}"
    PRED_DIR="predictions_ablate_${i}_${RUN_TAG}"
    DONE=$(ls "${PRED_DIR}"/*.json 2>/dev/null | wc -l)
    REMAIN=$((TOTAL_IDS - DONE))
    REMAINING[$i]=$REMAIN
    echo "arm${i} (${HARNESS}): ${DONE}/${TOTAL_IDS} done, ${REMAIN} remaining"
done

# Launch arms with remaining cases (all through port 9100)
PIDS=()
for i in 0 1 2 3 4 5 6 7 8; do
    if [ "${REMAINING[$i]}" -le 0 ]; then
        echo "arm${i}: complete, skipping"
        continue
    fi

    HARNESS="${ARM_HARNESS[$i]}"
    PRED_DIR="predictions_ablate_${i}_${RUN_TAG}"
    LOG_FILE="/tmp/run3_arm${i}.log"

    # Skip if already running
    EXISTING=$(pgrep -f "predictions_ablate_${i}_${RUN_TAG}" 2>/dev/null || true)
    if [ -n "$EXISTING" ]; then
        echo "arm${i}: already running (PID=$EXISTING), skipping"
        continue
    fi

    echo "[$(date '+%H:%M:%S')] Starting arm${i} (${HARNESS}), ${REMAINING[$i]} cases remaining -> $LOG_FILE"

    nice -n 19 setsid python3 run_verified_full.py predict \
        --harness "$HARNESS" --workers 1 --ids-file "$IDS_FILE" \
        > "$LOG_FILE" 2>&1 &
    PID=$!
    PIDS+=($PID)
    echo "  PID=$PID"
    sleep 5  # stagger startup
done

echo ""
echo "=== Launched ${#PIDS[@]} arms at $(date '+%Y-%m-%d %H:%M:%S') ==="
echo "PIDs: ${PIDS[*]}"
echo "Logs: /tmp/run3_arm*.log"
echo "Monitor: tail -f /tmp/resume_run3_dualkey.log"
