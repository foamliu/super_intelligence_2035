#!/usr/bin/env bash
set -euo pipefail

# Rerun arm4 (cline-patched) deepseek-v4-pro 54 timeout-empty-patch instances
# with timeout=3600s instead of 1800s.
#
# Usage: bash rerun_arm4_cline_3600s.sh
#
# Prerequisites:
#   - gw_proxy running on port 9125 (for deepseek-v4-pro-cloud)
#   - cline binary available
#   - instances/ dir populated

set -a
export MODEL="deepseek-v4-pro-fp4"
export HARNESS_MODEL="deepseek-v4-pro-fp4"
export MODEL_SUFFIX="deepseek-v4-pro-fp4"
export RUN_TAG="1213_deepseek6x500"
export HARNESS="cline-patched"
export HARNESS_NAME="cline-patched"
export TIMEOUT=3600
export WORKERS=4
export GW_PROXY_PORT=9106
export CLINE_THINKING="medium"
export CLINE_COMPACTION="basic"
export GW_USAGE_LOG="/tmp/gw_proxy_usage_rerun_arm4_3600s.jsonl"
export PRED_SUBDIR="predictions_ablate_4_${RUN_TAG}"
export IDS_FILE="swebench_verified_full/manifests/rerun_arm4_cline_3600s.txt"
export EVAL_TAG="ablate_4_${RUN_TAG}_"
export RUN_ID_PREFIX="verified_full_ablate_4_${RUN_TAG}"
export WORKDIR_TAG="_ablate_4_${RUN_TAG}"
set +a

HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

echo "============================================"
echo "Rerun arm4 cline-patched (timeout=3600s)"
echo "  Model: $MODEL"
echo "  Run tag: $RUN_TAG"
echo "  Timeout: ${TIMEOUT}s (was 1800s)"
echo "  Workers: $WORKERS"
echo "  GW proxy port: $GW_PROXY_PORT"
echo "  Thinking: $CLINE_THINKING"
echo "  IDs file: $IDS_FILE ($(wc -l < "$IDS_FILE" 2>/dev/null || echo 0) instances)"
echo "  Start: $(date)"
echo "============================================"

# Step 1: Verify gw_proxy on $GW_PROXY_PORT is healthy (must already be running for deepseek-v4-pro)
echo "[setup] Checking gw_proxy on port $GW_PROXY_PORT..."
if ! ss -tln | grep -q ":${GW_PROXY_PORT} "; then
    echo "[ERROR] gw_proxy not running on port $GW_PROXY_PORT. Start it first:"
    echo "  GW_API_KEY=<key> GW_PROXY_PORT=$GW_PROXY_PORT python3 /nas_train/app.e0031982/harness_work/gw_proxy.py &"
    exit 1
fi
# Quick health check
HEALTH=$(curl -s -m 5 http://127.0.0.1:${GW_PROXY_PORT}/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{"model":"deepseek-v4-pro-cloud","messages":[{"role":"user","content":"hi"}],"max_tokens":5}' 2>/dev/null \
    | python3 -c "import sys,json; d=json.load(sys.stdin); print('OK' if d.get('choices') else 'FAIL')" 2>/dev/null || echo "FAIL")
if [ "$HEALTH" != "OK" ]; then
    echo "[ERROR] gw_proxy on port $GW_PROXY_PORT is not healthy"
    exit 1
fi
echo "[setup] gw_proxy on $GW_PROXY_PORT is healthy"

# Step 2: Backup the 54 existing prediction files (they have empty patches, safe to overwrite)
PRED_DIR_ABS="swebench_verified_full/predictions_ablate_4_${RUN_TAG}"
BACKUP_DIR="${PRED_DIR_ABS}/_backup_3600s_rerun_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"
echo "[backup] Backing up 54 existing predictions to $BACKUP_DIR"
while IFS= read -r iid; do
    [ -z "$iid" ] && continue
    src="${PRED_DIR_ABS}/${HARNESS_NAME}__${iid}.json"
    if [ -f "$src" ]; then
        cp "$src" "$BACKUP_DIR/"
    fi
done < "$IDS_FILE"
echo "[backup] Done ($(ls "$BACKUP_DIR"/*.json 2>/dev/null | wc -l) files)"

# Step 3: Remove the 54 existing prediction files so is_predicted() returns false
echo "[cleanup] Removing 54 existing prediction files..."
removed=0
while IFS= read -r iid; do
    [ -z "$iid" ] && continue
    src="${PRED_DIR_ABS}/${HARNESS_NAME}__${iid}.json"
    if [ -f "$src" ]; then
        rm -f "$src"
        removed=$((removed + 1))
    fi
done < "$IDS_FILE"
echo "[cleanup] Removed $removed files"

# Step 4: Run predict phase with timeout=3600
# We patch TIMEOUT_RUN via env override (run_verified_full.py reads it as module global)
# Actually, run_verified_full.py hardcodes TIMEOUT_RUN=1800. We need to override it.
# Approach: use a Python wrapper that sets TIMEOUT_RUN before importing.
echo ""
echo "[predict] Starting predict phase (timeout=${TIMEOUT}s, workers=${WORKERS})..."
echo ""

python3 -c "
import sys, os, json, time, threading, subprocess
from pathlib import Path

# Override TIMEOUT_RUN before importing run_verified_full
import importlib
sys.path.insert(0, os.getcwd() + '/swebench_verified_full')
import run_verified_full as rvf
rvf.TIMEOUT_RUN = ${TIMEOUT}
rvf.TIMEOUT_EVAL = 1800  # eval timeout unchanged

ids_file = '${IDS_FILE}'
harness = '${HARNESS_NAME}'
workers = ${WORKERS}

# Load IDs
ids = [line.strip() for line in open(ids_file) if line.strip()]
print(f'Loaded {len(ids)} IDs from {ids_file}')

# Load instances
insts = rvf.load_instances()

# Set env vars that predict_one / run_single need
os.environ['GW_PROXY_PORT'] = '${GW_PROXY_PORT}'
os.environ['CLINE_THINKING'] = '${CLINE_THINKING}'
os.environ['CLINE_COMPACTION'] = '${CLINE_COMPACTION}'
os.environ['PREDICT_WORKERS'] = str(workers)
os.environ['WORKDIR_TAG'] = '_ablate_4_${RUN_TAG}_rerun3600'
os.environ['EVAL_TAG'] = 'ablate_4_${RUN_TAG}_'
os.environ['RUN_ID_PREFIX'] = 'verified_full_ablate_4_${RUN_TAG}'

# Run predict
t0 = time.time()
results = rvf.phase_predict(harness, ids, insts, workers=workers)
elapsed = time.time() - t0

# Summary
total = len(results)
has_patch = sum(1 for r in results if r.get('model_patch_len', 0) > 0)
empty = sum(1 for r in results if r.get('model_patch_len', 0) == 0)
timeout = sum(1 for r in results if r.get('timeout', False))
print(f'')
print(f'=== Predict complete ===')
print(f'  Total: {total}')
print(f'  Has patch: {has_patch}')
print(f'  Empty patch: {empty}')
print(f'  Timeout: {timeout}')
print(f'  Elapsed: {elapsed/3600:.1f}h')
print(f'  Done: {time.strftime(\"%Y-%m-%d %H:%M\")}')
" 2>&1 | tee /tmp/rerun_arm4_cline_3600s_predict.log

echo ""
echo "[predict] Done. Check /tmp/rerun_arm4_cline_3600s_predict.log for details."

# Step 5: Merge predictions (the rerun files replace the old ones in PRED_DIR)
echo "[merge] Merging predictions..."
python3 -c "
import sys, os, json
sys.path.insert(0, os.getcwd() + '/swebench_verified_full')
import run_verified_full as rvf
rvf.merge_predictions('${HARNESS_NAME}', None)
print('Merge complete')
"

# Step 6: Eval (only the 54 rerun instances need eval, but re-eval all 500 is simplest)
echo ""
echo "[eval] Running eval on all 500 instances (re-eval)..."
echo "  (eval only re-judges instances with patches; 54 rerun instances now have new patches)"
python3 -c "
import sys, os
sys.path.insert(0, os.getcwd() + '/swebench_verified_full')
import run_verified_full as rvf
rvf.TIMEOUT_EVAL = 1800
# Load all 500 IDs
ids = rvf.load_ids(None, 0, None)
rvf.phase_eval('${HARNESS_NAME}', ids)
" 2>&1 | tee /tmp/rerun_arm4_cline_3600s_eval.log

echo ""
echo "============================================"
echo "Rerun complete: $(date)"
echo "  Eval results: swebench_verified_full/reports/eval_ablate_4_${RUN_TAG}_${HARNESS_NAME}.json"
echo "  Backup: $BACKUP_DIR"
echo "============================================"
