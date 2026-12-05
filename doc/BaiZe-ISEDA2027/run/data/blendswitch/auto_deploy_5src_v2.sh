#!/usr/bin/env bash
# ============================================================
# auto_deploy_5src_v2.sh — 等待 code_combined merge 完成 → 部署 5src TSV → 退出
# v2 fix: gen_blend.py requires --tok-root (v1 omitted it → Phase 3 FAIL)
# ============================================================
set -uo pipefail

CODE_COMBINED_DIR="/nas_user/app.e0031982/datasets/pre-blend-120/code_combined"
BAIZE_LLM_HOME="/nas_train/app.e0031982/code/baize-llm"
TSV_DIR="$BAIZE_LLM_HOME/configs"
PROD_TSV="$TSV_DIR/blend_s2_preblend.tsv"
SRC_TSV="$TSV_DIR/blend_s2_preblend_5src.tsv"
TOK_ROOT="/nas_train/app.e0031982/datasets/baize-data/tokenized"
TS=$(date +%Y%m%d_%H%M%S)
BACKUP_TSV="$TSV_DIR/blend_s2_preblend_7src.bak.$TS"
LOG="/tmp/s2_auto_deploy_5src_v2.log"

echo "===== auto_deploy_5src_v2 START $(date) =====" | tee "$LOG"
echo "[host] $(hostname) — deploy-only mode (no training restart)" | tee -a "$LOG"

# ---- Phase 1: Wait for code_combined merge completion ----
echo "[wait] Waiting for code_combined merge: 10 .bin + 10 .idx + process exit" | tee -a "$LOG"
MAX_WAIT=28800
ELAPSED=0
while [ "$ELAPSED" -lt "$MAX_WAIT" ]; do
  BIN_COUNT=$(ls "$CODE_COMBINED_DIR"/*.bin 2>/dev/null | wc -l)
  IDX_COUNT=$(ls "$CODE_COMBINED_DIR"/*.idx 2>/dev/null | wc -l)
  MERGE_PID=$(pgrep -f 'pre_blend.py.*code_combined' 2>/dev/null | head -1)

  if [ $((ELAPSED % 300)) -eq 0 ] || [ -n "$MERGE_PID" ]; then
    echo "[$(date)] bins=$BIN_COUNT/10 idxs=$IDX_COUNT/10 merge_pid=${MERGE_PID:-none} elapsed=${ELAPSED}s" | tee -a "$LOG"
  fi

  if [ -f "$CODE_COMBINED_DIR/.fail" ]; then
    echo "[$(date)] Merge .fail detected. Aborting deploy." | tee -a "$LOG"
    exit 1
  fi

  if [ "$BIN_COUNT" -ge 10 ] && [ "$IDX_COUNT" -ge 10 ] && [ -z "$MERGE_PID" ]; then
    echo "[$(date)] Merge appears complete. Verifying..." | tee -a "$LOG"
    sleep 10
    BIN_COUNT2=$(ls "$CODE_COMBINED_DIR"/*.bin 2>/dev/null | wc -l)
    IDX_COUNT2=$(ls "$CODE_COMBINED_DIR"/*.idx 2>/dev/null | wc -l)
    MERGE_PID2=$(pgrep -f 'pre_blend.py.*code_combined' 2>/dev/null | head -1)
    if [ "$BIN_COUNT2" -ge 10 ] && [ "$IDX_COUNT2" -ge 10 ] && [ -z "$MERGE_PID2" ]; then
      echo "[$(date)] Confirmed 10/10 .bin + .idx, merge process exited." | tee -a "$LOG"
      break
    fi
  fi

  sleep 30
  ELAPSED=$((ELAPSED + 30))
done

if [ "$ELAPSED" -ge "$MAX_WAIT" ]; then
  echo "[$(date)] Timeout waiting for merge ($MAX_WAIT s). Aborting." | tee -a "$LOG"
  exit 1
fi

# ---- Phase 2: Verify 5src TSV data paths exist ----
echo "[deploy] Verifying 5src TSV data paths..." | tee -a "$LOG"
while IFS=$'\t' read -r key path prop epoch; do
  [[ "$key" =~ ^# ]] && continue
  [ -z "$key" ] && continue
  if [ ! -d "$path" ]; then
    echo "[deploy] MISSING: $key -> $path" | tee -a "$LOG"
    exit 1
  fi
  BIN_COUNT=$(ls "$path"/*.bin 2>/dev/null | wc -l)
  echo "[deploy]   $key -> $path ($BIN_COUNT .bin files) OK" | tee -a "$LOG"
done < "$SRC_TSV"

# ---- Phase 3: gen_blend --verify (FIXED: added --tok-root) ----
PYTHON=/nas_train/app.e0031982/miniforge3/envs/py310/bin/python
GEN_BLEND="$BAIZE_LLM_HOME/scripts/gen_blend.py"
echo "[deploy] Running gen_blend --verify on 5src TSV (with --tok-root)..." | tee -a "$LOG"
$PYTHON "$GEN_BLEND" --tsv "$SRC_TSV" --tok-root "$TOK_ROOT" --verify 2>&1 | tee -a "$LOG"
RC=${PIPESTATUS[0]}
if [ $RC -ne 0 ]; then
  echo "[deploy] gen_blend --verify FAILED (rc=$RC). Aborting." | tee -a "$LOG"
  exit 1
fi
echo "[deploy] gen_blend --verify PASS" | tee -a "$LOG"

# ---- Phase 4: Deploy TSV ----
echo "[deploy] Backing up current prod TSV -> $BACKUP_TSV" | tee -a "$LOG"
cp "$PROD_TSV" "$BACKUP_TSV"
echo "[deploy] Deploying 5src TSV -> $PROD_TSV" | tee -a "$LOG"
cp "$SRC_TSV" "$PROD_TSV"
echo "[deploy] TSV deployed. Active TSV contents:" | tee -a "$LOG"
cat "$PROD_TSV" | tee -a "$LOG"

echo "" | tee -a "$LOG"
echo "===== 5src TSV DEPLOYED $(date) =====" | tee -a "$LOG"
echo "" | tee -a "$LOG"
echo "  TRAINING NOT STARTED — pretrain/ops must restart from .29:" | tee -a "$LOG"
echo "      ssh 10.239.2.29  then  bash \$BAIZE_LLM_HOME/scripts/train.sh s1" | tee -a "$LOG"
echo "  Checkpoint: iter_402000 (latest_checkpointed_iteration.txt)" | tee -a "$LOG"
echo "  Active TSV: $PROD_TSV (5src, 50 shards, 4:4:2)" | tee -a "$LOG"
echo "  Backup:     $BACKUP_TSV (7src)" | tee -a "$LOG"
echo "" | tee -a "$LOG"
echo "===== auto_deploy_5src_v2 END $(date) =====" | tee -a "$LOG"
