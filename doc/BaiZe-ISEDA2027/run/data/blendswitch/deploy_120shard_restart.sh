#!/usr/bin/env bash
# ============================================================
# deploy_120shard_restart.sh — S2 120-shard 部署 + fork+nw=8 重启
# ============================================================
# 前提：stackv3_filt merge 10/10 完成（10 个 .bin + 10 个 .idx）
# 作用：
#   1. 验证 stackv3_filt 10/10 完成
#   2. 备份 180-shard TSV
#   3. 部署 120-shard TSV
#   4. 验证 blend 生成
#   5. 从 iter_402000 resume 重启 S2（fork+nw=8, S1 stable config）
#
# 用法：在 .29 上执行
#   bash /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/blendswitch/deploy_120shard_restart.sh
#
# ⚠️ 确保没有 inline env 覆盖（不要 BAIZE_NUM_WORKERS=3 ... 前缀）
# ============================================================
set -euo pipefail

BAIZE_LLM_HOME="/nas_train/app.e0031982/code/baize-llm"
CONFIG_DIR="$BAIZE_LLM_HOME/configs"
TSV_120="$CONFIG_DIR/blend_s2_preblend_120.tsv"
TSV_CURRENT="$CONFIG_DIR/blend_s2_preblend.tsv"
TSV_BACKUP="$CONFIG_DIR/blend_s2_preblend_180_backup.tsv"
PRE_BLEND_120="/nas_user/app.e0031982/datasets/pre-blend-120/stackv3_filt"

echo "===== S2 120-shard 部署脚本 · $(date) ====="

# ---- Step 1: 验证 stackv3_filt merge 完成 ----
echo "--- Step 1: 验证 stackv3_filt 10/10 ---"
BIN_COUNT=$(ls "$PRE_BLEND_120"/*.bin 2>/dev/null | wc -l)
IDX_COUNT=$(ls "$PRE_BLEND_120"/*.idx 2>/dev/null | wc -l)
echo "  .bin count: $BIN_COUNT / 10"
echo "  .idx count: $IDX_COUNT / 10"
if [ "$BIN_COUNT" -ne 10 ] || [ "$IDX_COUNT" -ne 10 ]; then
  echo "❌ stackv3_filt merge 未完成（需要 10 .bin + 10 .idx）"
  echo "   当前: $BIN_COUNT .bin, $IDX_COUNT .idx"
  echo "   请等待 merge 完成后重试"
  exit 1
fi
echo "  ✅ stackv3_filt 10/10 完成"

# ---- Step 2: 备份 180-shard TSV ----
echo "--- Step 2: 备份 180-shard TSV ---"
if [ -f "$TSV_BACKUP" ]; then
  echo "  备份已存在: $TSV_BACKUP（跳过）"
else
  cp "$TSV_CURRENT" "$TSV_BACKUP"
  echo "  ✅ 备份: $TSV_CURRENT → $TSV_BACKUP"
fi

# ---- Step 3: 部署 120-shard TSV ----
echo "--- Step 3: 部署 120-shard TSV ---"
cp "$TSV_120" "$TSV_CURRENT"
echo "  ✅ 部署: $TSV_120 → $TSV_CURRENT"

# ---- Step 4: 验证 common.env 是 S1 stable ----
echo "--- Step 4: 验证 common.env ---"
source "$CONFIG_DIR/common.env"
echo "  BAIZE_NUM_WORKERS=$BAIZE_NUM_WORKERS (期望 8)"
echo "  BAIZE_DATALOADER_START_METHOD=$BAIZE_DATALOADER_START_METHOD (期望 fork)"
echo "  BAIZE_PERSISTENT_WORKERS=$BAIZE_PERSISTENT_WORKERS (期望 0)"
echo "  BAIZE_NO_MMAP_BIN_FILES=$BAIZE_NO_MMAP_BIN_FILES (期望 0)"
if [ "$BAIZE_NUM_WORKERS" != "8" ] || [ "$BAIZE_DATALOADER_START_METHOD" != "fork" ] || \
   [ "$BAIZE_PERSISTENT_WORKERS" != "0" ] || [ "$BAIZE_NO_MMAP_BIN_FILES" != "0" ]; then
  echo "❌ common.env 不是 S1 stable config！请检查后重试"
  exit 1
fi
echo "  ✅ common.env = S1 stable"

# ---- Step 5: DRY RUN 验证 blend ----
echo "--- Step 5: DRY RUN 验证 blend ---"
cd "$BAIZE_LLM_HOME"
DRY=1 bash scripts/train.sh s1 2>&1 | tail -20
echo "  （确认 blend shard 数 = 120，无报错）"

# ---- Step 6: 确认 GPU 空闲 ----
echo "--- Step 6: 确认 GPU 空闲 ---"
GPU_USED=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | awk '{s+=$1} END{print s}')
echo "  .29 GPU total used: ${GPU_USED} MiB"
if [ "$GPU_USED" -gt 2000 ]; then
  echo "❌ .29 GPU 非空闲（>2GB total）"
  nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
  exit 1
fi
echo "  ✅ .29 GPU 空闲"

# ---- Step 7: 重启 S2 ----
echo "--- Step 7: 重启 S2（fork+nw=8, 从 iter_402000 resume）---"
echo "  启动命令: bash scripts/train.sh s1"
echo "  ⚠️ 不带任何 inline env 覆盖"
echo "  BLEND_TSV = blend_s2_preblend.tsv (120 shard)"
echo "  checkpoint = iter_402000 (latest_checkpointed_iteration.txt)"
echo ""
echo "  执行中..."
bash scripts/train.sh s1
