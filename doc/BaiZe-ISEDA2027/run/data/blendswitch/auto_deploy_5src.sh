#!/usr/bin/env bash
# ============================================================
# auto_deploy_5src.sh — 等待 code_combined merge 完成 → 部署 5src TSV → 从 iter_402000 resume S2
# ============================================================
# 用法：setsid bash -lc 'bash auto_deploy_5src.sh' > /tmp/s2_auto_deploy_5src.log 2>&1 < /dev/null &
# ============================================================
set -uo pipefail

CODE_COMBINED_DIR="/nas_user/app.e0031982/datasets/pre-blend-120/code_combined"
BAIZE_LLM_HOME="/nas_train/app.e0031982/code/baize-llm"
TSV_DIR="$BAIZE_LLM_HOME/configs"
PROD_TSV="$TSV_DIR/blend_s2_preblend.tsv"
SRC_TSV="$TSV_DIR/blend_s2_preblend_5src.tsv"
BACKUP_TSV="$TSV_DIR/blend_s2_preblend_7src.bak.$(date +%Y%m%d_%H%M%S)"
LOG="/tmp/s2_auto_deploy_5src.log"

echo "===== auto_deploy_5src START $(date) ====="

# ---- Phase 1: Wait for code_combined merge completion ----
echo "[wait] Waiting for code_combined merge: 10 .bin + 10 .idx + process exit"
MAX_WAIT=28800  # 8 hours max
ELAPSED=0
while [ "$ELAPSED" -lt "$MAX_WAIT" ]; do
  BIN_COUNT=$(ls "$CODE_COMBINED_DIR"/*.bin 2>/dev/null | wc -l)
  IDX_COUNT=$(ls "$CODE_COMBINED_DIR"/*.idx 2>/dev/null | wc -l)
  MERGE_PID=$(pgrep -f 'pre_blend.py.*code_combined' 2>/dev/null | head -1)

  if [ $((ELAPSED % 300)) -eq 0 ] || [ -n "$MERGE_PID" ]; then
    echo "[$(date)] bins=$BIN_COUNT/10 idxs=$IDX_COUNT/10 merge_pid=${MERGE_PID:-none} elapsed=${ELAPSED}s"
  fi

  if [ "$BIN_COUNT" -ge 10 ] && [ "$IDX_COUNT" -ge 10 ] && [ -z "$MERGE_PID" ]; then
    echo "[$(date)] Merge appears complete. Verifying..."
    sleep 10
    BIN_COUNT2=$(ls "$CODE_COMBINED_DIR"/*.bin 2>/dev/null | wc -l)
    IDX_COUNT2=$(ls "$CODE_COMBINED_DIR"/*.idx 2>/dev/null | wc -l)
    MERGE_PID2=$(pgrep -f 'pre_blend.py.*code_combined' 2>/dev/null | head -1)
    if [ "$BIN_COUNT2" -ge 10 ] && [ "$IDX_COUNT2" -ge 10 ] && [ -z "$MERGE_PID2" ]; then
      echo "[$(date)] ✅ Confirmed 10/10 .bin + .idx, merge process exited."
      break
    fi
  fi

  sleep 30
  ELAPSED=$((ELAPSED + 30))
done

if [ "$ELAPSED" -ge "$MAX_WAIT" ]; then
  echo "[$(date)] ❌ Timeout waiting for merge ($MAX_WAIT s). Aborting."
  exit 1
fi

# ---- Phase 2: Verify 5src TSV paths exist ----
echo "[deploy] Verifying 5src TSV data paths..."
while IFS=$'\t' read -r key path prop epoch; do
  [[ "$key" =~ ^# ]] && continue
  [ -z "$key" ] && continue
  if [ ! -d "$path" ]; then
    echo "[deploy] ❌ MISSING: $key -> $path"
    exit 1
  fi
  BIN_COUNT=$(ls "$path"/*.bin 2>/dev/null | wc -l)
  echo "[deploy]   $key -> $path ($BIN_COUNT .bin files) ✅"
done < "$SRC_TSV"

# ---- Phase 3: Deploy TSV ----
echo "[deploy] Backing up current prod TSV -> $BACKUP_TSV"
cp "$PROD_TSV" "$BACKUP_TSV"
echo "[deploy] Deploying 5src TSV -> $PROD_TSV"
cp "$SRC_TSV" "$PROD_TSV"
echo "[deploy] ✅ TSV deployed. Contents:"
cat "$PROD_TSV"

# ---- Phase 4: Start training from iter_402000 ----
echo "[train] Starting S2 training from iter_402000 with 5src blend..."
echo "[train] Command: bash $BAIZE_LLM_HOME/scripts/train.sh s1"
cd "$BAIZE_LLM_HOME"
setsid bash -lc "bash $BAIZE_LLM_HOME/scripts/train.sh s1" > /tmp/baize_s1_5src.log 2>&1 < /dev/null &
TRAIN_PID=$!
echo "[train] Launched PID=$TRAIN_PID at $(date)"
echo "[train] Log: /tmp/baize_s1_5src.log"

# ---- Phase 5: Monitor first 50 steps ----
echo "[monitor] Waiting for training to produce steps..."
sleep 120  # wait for init

MONITOR_LOG="/tmp/baize_s1_5src.log"
STEPS_SEEN=0
FAIL=0
for i in $(seq 1 120); do  # up to 60 min of monitoring
  # Check for NaN/skip
  if grep -qi 'nan\|skip' "$MONITOR_LOG" 2>/dev/null | grep -v '0 NaN\|0 skip\|no NaN\|no skip'; then
    echo "[monitor] ⚠️ NaN/skip detected at $(date)"
    tail -20 "$MONITOR_LOG"
    FAIL=1
    break
  fi

  # Count steps
  STEP_LINES=$(grep -c 'iteration' "$MONITOR_LOG" 2>/dev/null || echo 0)
  if [ "$STEP_LINES" -gt "$STEPS_SEEN" ]; then
    STEPS_SEEN=$STEP_LINES
    echo "[monitor] $(date): $STEPS_SEEN steps seen"
    if [ "$STEPS_SEEN" -ge 50 ]; then
      echo "[monitor] ✅ 50 steps reached at $(date)"
      break
    fi
  fi

  # Check process alive
  if ! kill -0 $TRAIN_PID 2>/dev/null; then
    echo "[monitor] ❌ Training process died at $(date)"
    tail -30 "$MONITOR_LOG"
    FAIL=1
    break
  fi

  sleep 30
done

# ---- Phase 6: Extract step time stats ----
echo "[stats] === Step time analysis ==="
if [ "$FAIL" -eq 0 ]; then
  echo "[stats] Last 10 step times:"
  grep 'iteration' "$MONITOR_LOG" 2>/dev/null | tail -10
  echo "[stats] Step times (s):"
  grep 'iteration' "$MONITOR_LOG" 2>/dev/null | tail -10 | grep -oP 'elapsed[:\s]+\K[0-9.]+' || true
fi

echo "===== auto_deploy_5src END $(date) ====="
