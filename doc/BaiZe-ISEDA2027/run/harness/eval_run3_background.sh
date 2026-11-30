#!/bin/bash
# eval_run3_background.sh — Run eval for all 8 harnesses (run3) sequentially
# Generated 2026-11-30 by harness agent (adapted from eval_run2_background.sh)
set -uo pipefail

HERE="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full"
LOG="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/logs_doubao_pro/eval_run3_background.log"
mkdir -p "$(dirname "$LOG")"

export EVAL_TAG="doubao_pro_run3_"
export PRED_SUBDIR="predictions_doubao_pro_run3"
export RUN_ID_PREFIX="verified_full_run3"
export EVAL_MAX_WORKERS="8"
export OMP_NUM_THREADS="8"
export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

HARNESSES=("claude-code" "cline-patched" "codex" "deepseek-harness" "hermes" "opencode" "pi" "zhulong")

echo "=== eval_run3_background START $(date '+%F %T') ===" | tee -a "$LOG"

for h in "${HARNESSES[@]}"; do
    echo "" | tee -a "$LOG"
    echo "[$(date '+%T')] === EVAL $h ===" | tee -a "$LOG"
    
    # Check if eval JSON already exists (skip if done)
    EVAL_JSON="$HERE/reports/eval_doubao_pro_${h}_run3.json"
    if [ -f "$EVAL_JSON" ]; then
        echo "[$(date '+%T')] SKIP $h — eval JSON already exists" | tee -a "$LOG"
        continue
    fi
    
    # Run eval with nice19
    cd "$HERE"
    nice -n19 python3 run_verified_full.py eval --harness "$h" >> "$LOG" 2>&1
    RC=$?
    echo "[$(date '+%T')] EVAL $h rc=$RC" | tee -a "$LOG"
    
    # Verify eval JSON was created
    if [ -f "$EVAL_JSON" ]; then
        RESOLVED=$(python3 -c "import json; d=json.load(open('$EVAL_JSON')); print(len(d.get('resolved',[])))" 2>/dev/null || echo "?")
        echo "[$(date '+%T')] $h resolved=$RESOLVED" | tee -a "$LOG"
    else
        echo "[$(date '+%T')] WARNING: $h eval JSON not created!" | tee -a "$LOG"
    fi
    
    # CPU guard: check for runaway processes
    MAX_CPU=$(ps -eo pcpu= | sort -rn | head -1 | awk '{print int($1)}')
    if [ "${MAX_CPU:-0}" -gt 8000 ]; then
        echo "[$(date '+%T')] CPU GUARD: max pcpu=${MAX_CPU}% > 8000%, but eval already done for $h" | tee -a "$LOG"
    fi
done

echo "" | tee -a "$LOG"
echo "=== eval_run3_background ALL DONE $(date '+%F %T') ===" | tee -a "$LOG"

# Verify all 8 eval JSONs exist
echo "=== Final verification ===" | tee -a "$LOG"
for h in "${HARNESSES[@]}"; do
    EVAL_JSON="$HERE/reports/eval_doubao_pro_${h}_run3.json"
    if [ -f "$EVAL_JSON" ]; then
        echo "  $h: OK" | tee -a "$LOG"
    else
        echo "  $h: MISSING!" | tee -a "$LOG"
    fi
done