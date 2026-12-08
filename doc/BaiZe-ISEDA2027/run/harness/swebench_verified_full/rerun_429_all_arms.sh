#!/bin/bash
# rerun_429_all_arms.sh — Sequentially rerun 121 429-polluted cases across 9 arms.
# Created: 2026-12-08 12:20
#
# Flow:
#   1. Wait for arm0 (PID 3794059) to finish (currently running with personal key)
#   2. Kill personal key gw_proxy on port 9100
#   3. Wait for project-level key to be available (test with curl)
#   4. Start gw_proxy with project-level key on port 9100
#   5. Run arms 1-8 sequentially (each with its own rerun list)
#   6. Re-eval all 9 arms
#   7. Regenerate report
#
# Keys (NOT committed to git, only in this script's env):
PROJECT_KEY="02_088EE9051AAE4BF0ABFC7130331BF697_c43c1f4a-03c6-4148-b722-f4c8604c78d3"
PROJECT_BASE="http://agi-gateway.cxmt.com/v1"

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

LOG="/tmp/rerun_429_all_arms.log"
exec > >(tee -a "$LOG") 2>&1
echo "=== rerun_429_all_arms.sh started $(date '+%Y-%m-%d %H:%M:%S') ==="

# --- Arm configs: harness:policy:compaction:thinking ---
ARM_HARNESS=(zhulong zhulong zhulong zhulong zhulong-policy zhulong-policy zhulong-policy zhulong-policy cline-patched)
ARM_POLICY=(none none none none policy policy policy policy none)
ARM_COMPACTION=(basic basic agentic agentic basic basic agentic agentic basic)
ARM_THINKING=(low medium low medium low medium low medium medium)

# === Step 1: Wait for arm0 to finish ===
echo "[$(date '+%H:%M:%S')] Waiting for arm0 (PID 3794059) to finish..."
while kill -0 3794059 2>/dev/null; do
    sleep 30
done
echo "[$(date '+%H:%M:%S')] arm0 finished."

# Verify arm0 rerun completed (all 17 cases should have non-tiny files)
ARM0_MISSING=0
while read id; do
    f="predictions_ablate_0_run2/zhulong__$(echo "$id" | tr '/' '_').json"
    if [ ! -f "$f" ] || [ "$(stat -c %s "$f" 2>/dev/null)" -lt 200 ]; then
        echo "  WARN: arm0 $id still missing/tiny"
        ARM0_MISSING=$((ARM0_MISSING + 1))
    fi
done < rerun_429_suspect_arm0.txt
echo "[$(date '+%H:%M:%S')] arm0 check: $ARM0_MISSING missing/tiny files"

# === Step 2: Kill personal key gw_proxy on port 9100 ===
echo "[$(date '+%H:%M:%S')] Killing personal key gw_proxy on port 9100..."
fuser -k 9100/tcp 2>/dev/null || true
sleep 2

# === Step 3: Wait for project-level key to be available ===
echo "[$(date '+%H:%M:%S')] Testing project-level key..."
while true; do
    HTTP_CODE=$(curl -s -o /tmp/key_test_body.txt -w "%{http_code}" \
        -X POST "${PROJECT_BASE}/chat/completions" \
        -H "Content-Type: application/json" \
        -H "Authorization: Bearer ${PROJECT_KEY}" \
        -d '{"model":"deepseek-v4-flash","messages":[{"role":"user","content":"hi"}],"max_tokens":5}' 2>/dev/null)
    if [ "$HTTP_CODE" = "200" ]; then
        echo "[$(date '+%H:%M:%S')] Project key OK (HTTP 200)"
        break
    elif [ "$HTTP_CODE" = "429" ]; then
        WAIT_MIN=$(python3 -c "
import re,sys
try:
    t=open('/tmp/key_test_body.txt').read()
    m=re.search(r'(\d+)分钟(\d+)秒', t)
    if m: print(int(m.group(1))*60+int(m.group(2)))
    else: print(300)
except: print(300)
" 2>/dev/null)
        echo "[$(date '+%H:%M:%S')] Project key 429, waiting ${WAIT_MIN}s..."
        sleep "$WAIT_MIN"
    else
        echo "[$(date '+%H:%M:%S')] Project key returned HTTP $HTTP_CODE, retrying in 60s..."
        sleep 60
    fi
done

# === Step 4: Start gw_proxy with project-level key ===
echo "[$(date '+%H:%M:%S')] Starting gw_proxy with project-level key on port 9100..."
GW_API_KEY="$PROJECT_KEY" \
  GW_UPSTREAM="$PROJECT_BASE" \
  GW_PROXY_PORT=9100 \
  GW_PROXY_HOST=127.0.0.1 \
  GW_USAGE_LOG=/tmp/gw_proxy_usage_rerun429_project.jsonl \
  setsid python3 /nas_train/app.e0031982/harness_work/gw_proxy.py > /tmp/gw_proxy_rerun429_project.log 2>&1 &
GW_PID=$!
sleep 3
if ! kill -0 $GW_PID 2>/dev/null; then
    echo "[$(date '+%H:%M:%S')] ERROR: gw_proxy failed to start"
    exit 1
fi
echo "[$(date '+%H:%M:%S')] gw_proxy started (PID=$GW_PID) on port 9100 with project key"

# === Step 5: Run arms 1-8 sequentially ===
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
    export GW_USAGE_LOG="/tmp/gw_proxy_usage_rerun429_arm${i}.jsonl"

    python3 run_verified_full.py predict \
        --harness "$HARNESS" \
        --workers 1 \
        --ids-file "$IDS_FILE" \
        2>&1 | tee "/tmp/rerun_arm${i}.log"

    PRED_RC=${PIPESTATUS[0]}
    echo "[$(date '+%H:%M:%S')] arm${i} predict done (rc=$PRED_RC)"

    # Check for 429 pollution (empty patch + 0 tokens)
    POLLUTED=0
    while read id; do
        f="predictions_ablate_${i}_run2/${HARNESS}__$(echo "$id" | tr '/' '_').json"
        if [ -f "$f" ]; then
            SZ=$(stat -c %s "$f")
            if [ "$SZ" -lt 200 ]; then
                POLLUTED=$((POLLUTED + 1))
                echo "  WARN: arm${i} $id still tiny ($SZ bytes) - possible 429"
            fi
        else
            POLLUTED=$((POLLUTED + 1))
            echo "  WARN: arm${i} $id MISSING"
        fi
    done < "$IDS_FILE"

    if [ "$POLLUTED" -gt 0 ]; then
        echo "[$(date '+%H:%M:%S')] arm${i}: $POLLUTED cases still polluted, waiting 120s and retrying..."
        sleep 120
        # Retry just the polluted cases
        RETRY_FILE="/tmp/retry_arm${i}.txt"
        > "$RETRY_FILE"
        while read id; do
            f="predictions_ablate_${i}_run2/${HARNESS}__$(echo "$id" | tr '/' '_').json"
            if [ ! -f "$f" ] || [ "$(stat -c %s "$f" 2>/dev/null)" -lt 200 ]; then
                echo "$id" >> "$RETRY_FILE"
            fi
        done < "$IDS_FILE"

        if [ -s "$RETRY_FILE" ]; then
            echo "[$(date '+%H:%M:%S')] arm${i}: retrying $(wc -l < "$RETRY_FILE") cases..."
            export GW_USAGE_LOG="/tmp/gw_proxy_usage_rerun429_arm${i}_retry.jsonl"
            python3 run_verified_full.py predict \
                --harness "$HARNESS" \
                --workers 1 \
                --ids-file "$RETRY_FILE" \
                2>&1 | tee "/tmp/rerun_arm${i}_retry.log"
        fi
    fi
done

echo ""
echo "[$(date '+%H:%M:%S')] === All arms rerun complete ==="

# === Step 6: Re-eval all 9 arms ===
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
        2>&1 | tee "/tmp/eval_arm${i}.log"

    echo "[$(date '+%H:%M:%S')] arm${i} eval done (rc=$?)"
done

echo "[$(date '+%H:%M:%S')] === All evals complete ==="

# === Step 7: Regenerate report ===
echo "[$(date '+%H:%M:%S')] Regenerating report..."
cd /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness
python3 gen_report_9way_ablation_run2.py 2>&1 | tee /tmp/gen_report_run2.log
echo "[$(date '+%H:%M:%S')] Report generation done (rc=$?)"

# === Cleanup: kill gw_proxy ===
echo "[$(date '+%H:%M:%S')] Cleaning up gw_proxy (PID=$GW_PID)..."
kill $GW_PID 2>/dev/null || true

echo ""
echo "=== rerun_429_all_arms.sh COMPLETED $(date '+%Y-%m-%d %H:%M:%S') ==="
