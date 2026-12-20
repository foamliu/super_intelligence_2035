#!/usr/bin/env bash
# ============================================================
# auto_deploy_5src.sh — 等待 code_combined merge 完成 → 部署 5src TSV → 退出
# ============================================================
# 用法：setsid bash -lc 'bash auto_deploy_5src.sh' > /tmp/s2_auto_deploy_5src.log 2>&1 < /dev/null &
# 注意：本脚本只负责部署 TSV。训练重启由 pretrain/ops 从 .29 执行 train.sh s1。
# ============================================================
set -uo pipefail

CODE_COMBINED_DIR="/nas_user/app.e0031982/datasets/pre-blend-120/code_combined"
BAIZE_LLM_HOME="/nas_train/app.e0031982/code/baize-llm"
TSV_DIR="$BAIZE_LLM_HOME/configs"
PROD_TSV="$TSV_DIR/blend_s2_preblend.tsv"
SRC_TSV="$TSV_DIR/blend_s2_preblend_5src.tsv"
TS=$(date +%Y%m%d_%H%M%S)
BACKUP_TSV="$TSV_DIR/blend_s2_preblend_7src.bak.$TS"

echo "===== auto_deploy_5src START $(date) ====="
echo "[host] $(hostname) — deploy-only mode (no training restart)"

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

  # Check for .fail marker
  if [ -f "$CODE_COMBINED_DIR/.fail" ]; then
    echo "[$(date)] ❌ Merge .fail detected. Aborting deploy."
    exit 1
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

# ---- Phase 2: Verify 5src TSV data paths exist ----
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

# ---- Phase 3: gen_blend --verify ----
PYTHON=/nas_train/app.e0031982/miniforge3/envs/py310/bin/python
GEN_BLEND="$BAIZE_LLM_HOME/scripts/gen_blend.py"
echo "[deploy] Running gen_blend --verify on 5src TSV..."
$PYTHON "$GEN_BLEND" --tsv "$SRC_TSV" --verify
RC=$?
if [ $RC -ne 0 ]; then
  echo "[deploy] ❌ gen_blend --verify FAILED (rc=$RC). Aborting."
  exit 1
fi
echo "[deploy] gen_blend --verify PASS ✅"

# ---- Phase 4: Deploy TSV ----
echo "[deploy] Backing up current prod TSV -> $BACKUP_TSV"
cp "$PROD_TSV" "$BACKUP_TSV"
echo "[deploy] Deploying 5src TSV -> $PROD_TSV"
cp "$SRC_TSV" "$PROD_TSV"
echo "[deploy] ✅ TSV deployed. Active TSV contents:"
cat "$PROD_TSV"

echo ""
echo "===== 5src TSV DEPLOYED $(date) ====="
echo ""
echo "  ⚠️  TRAINING NOT STARTED — pretrain/ops must restart from .29:"
echo "      ssh 10.239.2.29  then  bash \$BAIZE_LLM_HOME/scripts/train.sh s1"
echo "  Checkpoint: iter_402000 (latest_checkpointed_iteration.txt)"
echo "  Active TSV: $PROD_TSV (5src, 50 shards, 4:4:2)"
echo "  Backup:     $BACKUP_TSV (7src)"
echo ""
echo "===== auto_deploy_5src END $(date) ====="
