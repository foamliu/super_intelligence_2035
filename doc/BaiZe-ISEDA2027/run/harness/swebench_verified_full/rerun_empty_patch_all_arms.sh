#!/bin/bash
# rerun_empty_patch_all_arms.sh — Rerun all empty-patch cases in run2 (2026-12-08 21:2x user order).
# Uses existing dual-key proxy on port 9100 (gw_proxy_dual PID 3566007).
# Runs 1 arm at a time (serial), overwrites prediction files in predictions_ablate_<arm>_run2/.
# Each case runs once; no retry loop.

set -uo pipefail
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
export GW_PROXY_PORT=9100

LOG="/tmp/rerun_empty_patch_all_arms.log"
exec > >(tee -a "$LOG") 2>&1
echo "=== rerun_empty_patch_all_arms.sh started $(date '+%Y-%m-%d %H:%M:%S') ==="

# Verify proxy is alive
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:9100/v1/models 2>/dev/null)
if [ "$HTTP_CODE" != "200" ]; then
    echo "ERROR: gw_proxy_dual on port 9100 not responding (HTTP $HTTP_CODE). Cannot rerun."
    exit 1
fi
echo "[$(date '+%H:%M:%S')] Proxy port 9100 OK (HTTP 200)"

ARM_HARNESS=(zhulong zhulong zhulong zhulong zhulong-policy zhulong-policy zhulong-policy zhulong-policy cline-patched)
ARM_POLICY=(none none none none policy policy policy policy none)
ARM_COMPACTION=(basic basic agentic agentic basic basic agentic agentic basic)
ARM_THINKING=(low medium low medium low medium low medium medium)

TOTAL_DONE=0
TOTAL_FAIL=0

for i in 0 1 2 3 4 5 6 7 8; do
    HARNESS="${ARM_HARNESS[$i]}"
    IDS_FILE="rerun_empty_patch_arm${i}.txt"
    
    if [ ! -s "$IDS_FILE" ]; then
        echo "[$(date '+%H:%M:%S')] arm${i}: no empty patches, skipping"
        continue
    fi
    
    NUM=$(wc -l < "$IDS_FILE")
    echo ""
    echo "[$(date '+%H:%M:%S')] === arm${i} ($HARNESS): $NUM empty-patch cases ==="
    
    export ZHULONG_THINKING="${ARM_THINKING[$i]}"
    export ZHULONG_COMPACTION="${ARM_COMPACTION[$i]}"
    export ZHULONG_POLICY="${ARM_POLICY[$i]}"
    export PRED_SUBDIR="predictions_ablate_${i}_run2"
    export WORKDIR_TAG="_ablate_${i}_run2"
    export RUN_ID_PREFIX="verified_full_ablate_${i}_run2"
    export EVAL_TAG="ablate_${i}_run2_"
    export GW_USAGE_LOG="/tmp/gw_proxy_usage_rerun_emptypatch_arm${i}.jsonl"
    
    python3 run_verified_full.py predict \
        --harness "$HARNESS" \
        --workers 1 \
        --ids-file "$IDS_FILE" \
        2>&1 | tee "/tmp/rerun_emptypatch_arm${i}.log"
    
    PRED_RC=${PIPESTATUS[0]}
    echo "[$(date '+%H:%M:%S')] arm${i} predict done (rc=$PRED_RC)"
    
    # Check results: how many now have non-empty patches
    ARM_DONE=0
    ARM_FAIL=0
    while read id; do
        f="predictions_ablate_${i}_run2/${HARNESS}__$(echo "$id" | tr '/' '_').json"
        if [ -f "$f" ]; then
            PATCH_SZ=$(python3 -c "
import json,sys
try:
    d=json.load(open('$f'))
    if isinstance(d,list): d=d[0] if d else {}
    p=d.get('model_patch','') or ''
    print(len(p.strip()))
except: print(0)
" 2>/dev/null)
            if [ "$PATCH_SZ" -gt 0 ]; then
                ARM_DONE=$((ARM_DONE + 1))
            else
                ARM_FAIL=$((ARM_FAIL + 1))
                # Classify: ability_fail or infra
                TOKS=$(python3 -c "
import json
try:
    d=json.load(open('$f'))
    if isinstance(d,list): d=d[0] if d else {}
    u=d.get('usage',{}) or {}
    if isinstance(u,list): u=u[0] if u else {}
    print(u.get('total_tokens',0) or 0)
except: print(0)
" 2>/dev/null)
                if [ "$TOKS" -gt 0 ]; then
                    echo "  arm${i} $id: still empty (ability_fail, tokens=$TOKS)"
                else
                    echo "  arm${i} $id: still empty (infra, 0 tokens)"
                fi
            fi
        else
            ARM_FAIL=$((ARM_FAIL + 1))
            echo "  arm${i} $id: MISSING"
        fi
    done < "$IDS_FILE"
    
    TOTAL_DONE=$((TOTAL_DONE + ARM_DONE))
    TOTAL_FAIL=$((TOTAL_FAIL + ARM_FAIL))
    echo "[$(date '+%H:%M:%S')] arm${i}: $ARM_DONE fixed, $ARM_FAIL still empty"
done

echo ""
echo "=== RERUN SUMMARY $(date '+%Y-%m-%d %H:%M:%S') ==="
echo "Total fixed: $TOTAL_DONE"
echo "Total still empty: $TOTAL_FAIL (classified as ability_fail or infra)"

# Re-eval all 9 arms (in case predictions changed)
echo ""
echo "[$(date '+%H:%M:%S')] Starting re-eval for all 9 arms..."
for i in 0 1 2 3 4 5 6 7 8; do
    HARNESS="${ARM_HARNESS[$i]}"
    echo "[$(date '+%H:%M:%S')] Eval arm${i} ($HARNESS)..."
    PRED_SUBDIR="predictions_ablate_${i}_run2" \
    WORKDIR_TAG="_ablate_${i}_run2" \
    RUN_ID_PREFIX="verified_full_ablate_${i}_run2" \
    EVAL_TAG="ablate_${i}_run2_" \
    EVAL_MAX_WORKERS=8 \
    python3 run_verified_full.py eval \
        --harness "$HARNESS" \
        2>&1 | tee "/tmp/eval_emptypatch_arm${i}.log"
    echo "[$(date '+%H:%M:%S')] arm${i} eval done (rc=$?)"
done

# Regenerate v3 report
echo "[$(date '+%H:%M:%S')] Regenerating v3 report..."
cd /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness
python3 gen_report_9way_ablation_run2_v3.py 2>&1 | tee /tmp/gen_report_v3.log
echo "[$(date '+%H:%M:%S')] Report v3 generation done (rc=$?)"

echo ""
echo "=== rerun_empty_patch_all_arms.sh COMPLETED $(date '+%Y-%m-%d %H:%M:%S') ==="
