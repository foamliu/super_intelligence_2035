#!/bin/bash
# rerun_429_dualkey.sh — Rerun 103 remaining 429-polluted cases using dual-key proxy.
# Created: 2026-12-08 13:20
#
# The dual-key gw_proxy (PID 3566007) is already running on port 9100 with:
#   key1 = project key (http://agi-gateway.cxmt.com/v1)
#   key2 = personal key (http://agi-gateway.cxmt.com/token) — fallback on 429
#
# arm0 = 17/17 done (skip)
# arm1 = 1/14 done (13 remaining, empty files deleted)
# arm2-8 = 0 done (all remaining)
# Total: 103 cases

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

LOG="/tmp/rerun_429_dualkey.log"
exec > >(tee -a "$LOG") 2>&1
echo "=== rerun_429_dualkey.sh started $(date '+%Y-%m-%d %H:%M:%S') ==="

# Verify dual-key proxy is alive
if ! curl -s --max-time 10 -o /dev/null -w "%{http_code}" http://127.0.0.1:9100/v1/models 2>/dev/null | grep -q 200; then
    echo "ERROR: dual-key proxy on port 9100 not responding!"
    exit 1
fi
echo "[$(date '+%H:%M:%S')] Dual-key proxy on 9100 verified ✅"

# --- Arm configs: harness:policy:compaction:thinking ---
ARM_HARNESS=(zhulong zhulong zhulong zhulong zhulong-policy zhulong-policy zhulong-policy zhulong-policy cline-patched)
ARM_POLICY=(none none none none policy policy policy policy none)
ARM_COMPACTION=(basic basic agentic agentic basic basic agentic agentic basic)
ARM_THINKING=(low medium low medium low medium low medium medium)

# === Run arms 1-8 sequentially ===
for i in 1 2 3 4 5 6 7 8; do
    HARNESS="${ARM_HARNESS[$i]}"
    IDS_FILE="rerun_429_suspect_arm${i}.txt"
    NUM=$(wc -l < "$IDS_FILE")

    echo ""
    echo "[$(date '+%H:%M:%S')] === arm${i} ($HARNESS): $NUM cases ==="

    export ZHULONG_THINKING="${ARM_THINKING[$i]}"
    export ZHULONG_COMPACTION="${ARM_COMPACTION[$i]}"
    export ZHULONG_POLICY="${ARM_POLICY[$i]}"
    export PRED_SUBDIR="predictions_ablate_${i}_run2"
    export WORKDIR_TAG="_ablate_${i}_run2"
    export RUN_ID_PREFIX="verified_full_ablate_${i}_run2"
    export EVAL_TAG="ablate_${i}_run2_"
    export GW_PROXY_PORT=9100
    export GW_USAGE_LOG="/tmp/gw_proxy_dual_usage_arm${i}.jsonl"

    python3 run_verified_full.py predict \
        --harness "$HARNESS" \
        --workers 1 \
        --ids-file "$IDS_FILE" \
        2>&1 | tee "/tmp/rerun_dualkey_arm${i}.log"

    PRED_RC=${PIPESTATUS[0]}
    echo "[$(date '+%H:%M:%S')] arm${i} predict done (rc=$PRED_RC)"

    # Check for remaining pollution (empty patch + 0 tokens)
    POLLUTED=0
    while read id; do
        f="predictions_ablate_${i}_run2/${HARNESS}__$(echo "$id" | tr '/' '_').json"
        if [ -f "$f" ]; then
            result=$(python3 -c "
import json
d=json.load(open('$f'))
if isinstance(d,list) and len(d)>0: d=d[0]
patch=len(d.get('model_patch',''))
toks=d.get('usage',{}).get('total_tokens',0)
print(f'{patch},{toks}')
" 2>/dev/null)
            patch_len=$(echo "$result" | cut -d, -f1)
            tokens=$(echo "$result" | cut -d, -f2)
            if [ "$patch_len" -eq 0 ] 2>/dev/null || [ "$tokens" -eq 0 ] 2>/dev/null; then
                POLLUTED=$((POLLUTED + 1))
                echo "  WARN: arm${i} $id still polluted (patch=$patch_len, tokens=$tokens)"
            fi
        else
            POLLUTED=$((POLLUTED + 1))
            echo "  WARN: arm${i} $id MISSING"
        fi
    done < "$IDS_FILE"

    if [ "$POLLUTED" -gt 0 ]; then
        echo "[$(date '+%H:%M:%S')] arm${i}: $POLLUTED cases still polluted, deleting and retrying..."
        # Delete polluted files and retry
        RETRY_FILE="/tmp/retry_dualkey_arm${i}.txt"
        > "$RETRY_FILE"
        while read id; do
            f="predictions_ablate_${i}_run2/${HARNESS}__$(echo "$id" | tr '/' '_').json"
            need_retry=0
            if [ ! -f "$f" ]; then
                need_retry=1
            else
                result=$(python3 -c "
import json
d=json.load(open('$f'))
if isinstance(d,list) and len(d)>0: d=d[0]
patch=len(d.get('model_patch',''))
toks=d.get('usage',{}).get('total_tokens',0)
print(f'{patch},{toks}')
" 2>/dev/null)
                patch_len=$(echo "$result" | cut -d, -f1)
                tokens=$(echo "$result" | cut -d, -f2)
                if [ "$patch_len" -eq 0 ] 2>/dev/null || [ "$tokens" -eq 0 ] 2>/dev/null; then
                    need_retry=1
                    rm -f "$f"
                fi
            fi
            if [ "$need_retry" -eq 1 ]; then
                echo "$id" >> "$RETRY_FILE"
            fi
        done < "$IDS_FILE"

        if [ -s "$RETRY_FILE" ]; then
            echo "[$(date '+%H:%M:%S')] arm${i}: retrying $(wc -l < "$RETRY_FILE") cases..."
            export GW_USAGE_LOG="/tmp/gw_proxy_dual_usage_arm${i}_retry.jsonl"
            python3 run_verified_full.py predict \
                --harness "$HARNESS" \
                --workers 1 \
                --ids-file "$RETRY_FILE" \
                2>&1 | tee "/tmp/rerun_dualkey_arm${i}_retry.log"
        fi
    fi

    echo "[$(date '+%H:%M:%S')] arm${i} COMPLETE"
done

echo ""
echo "[$(date '+%H:%M:%S')] === All arms rerun complete ==="

# === Re-eval all 9 arms ===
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
        2>&1 | tee "/tmp/eval_dualkey_arm${i}.log"

    echo "[$(date '+%H:%M:%S')] arm${i} eval done (rc=$?)"
done

echo "[$(date '+%H:%M:%S')] === All evals complete ==="

# === Regenerate report ===
echo "[$(date '+%H:%M:%S')] Regenerating report..."
cd /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness
python3 gen_report_9way_ablation_run2.py 2>&1 | tee /tmp/gen_report_run2_dualkey.log
echo "[$(date '+%H:%M:%S')] Report generation done (rc=$?)"

echo ""
echo "=== rerun_429_dualkey.sh COMPLETED $(date '+%Y-%m-%d %H:%M:%S') ==="
