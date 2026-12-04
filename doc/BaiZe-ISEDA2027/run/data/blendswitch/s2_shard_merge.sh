#!/bin/bash
# S2 shard reduction merge: 180 shards → 114 shards (11 sources × 10 + ufw_zh 4)
# Purpose: reduce NFS random read overhead to bring step time ≤7.4s
# Started: 2026-12-04
set -euo pipefail

PYTHON=/nas_train/app.e0031982/miniforge3/envs/py310/bin/python
SCRIPT=/nas_train/app.e0031982/code/baize-llm/scripts/pre_blend.py
SRC_BASE=/nas_user/app.e0031982/datasets/pre-blend
OUT_BASE=/nas_user/app.e0031982/datasets/pre-blend-120
LOG_DIR=/tmp/s2_shard_merge
mkdir -p "$LOG_DIR"

# Source definitions: "src_dir_name|prefix|target_shards"
SOURCES=(
  "en_v1_4|en_v1_4_pb|10"
  "ufw_l1_en_hq|ufw_l1_en_hq_pb|10"
  "code_l2|code_l2_pb|10"
  "code_l3|code_l3_pb|10"
  "stackv3_filt|stackv3_filt|10"
  "math_l1|math_l1_pb|10"
  "math_l3|math_l3_pb|10"
  "megamath_pb|megamath|10"
  "finemath|finemath|10"
  "nemotron|nemotron|10"
  "megamath_web|megamath_web|10"
)

merge_one() {
  local src_name="$1" prefix="$2" target="$3"
  local src_dir="$SRC_BASE/$src_name"
  local out_dir="$OUT_BASE/$src_name"
  local log="$LOG_DIR/${src_name}.log"
  
  echo "[$(date '+%H:%M:%S')] START $src_name (target=$target shards)" | tee "$log"
  mkdir -p "$out_dir"
  
  $PYTHON "$SCRIPT" \
    --src-dir "$src_dir" \
    --out-dir "$out_dir" \
    --prefix "$prefix" \
    --target-shards "$target" \
    --verify >> "$log" 2>&1
  
  local rc=$?
  if [ $rc -eq 0 ]; then
    echo "[$(date '+%H:%M:%S')] DONE $src_name ✅" | tee -a "$log"
    touch "$LOG_DIR/${src_name}.done"
  else
    echo "[$(date '+%H:%M:%S')] FAIL $src_name ❌ (rc=$rc)" | tee -a "$log"
    touch "$LOG_DIR/${src_name}.fail"
  fi
  return $rc
}

echo "===== S2 Shard Merge START $(date '+%Y-%m-%d %H:%M:%S') =====" | tee "$LOG_DIR/main.log"
echo "Merging 11 sources from 16 shards each → 10 shards each" | tee -a "$LOG_DIR/main.log"
echo "Total: 180 shards → 114 shards (11×10 + ufw_zh 4)" | tee -a "$LOG_DIR/main.log"
echo "" | tee -a "$LOG_DIR/main.log"

# Run 3 sources in parallel
BATCH_SIZE=3
FAILED=0
for ((i=0; i<${#SOURCES[@]}; i+=BATCH_SIZE)); do
  pids=()
  for ((j=i; j<i+BATCH_SIZE && j<${#SOURCES[@]}; j++)); do
    IFS='|' read -r src_name prefix target <<< "${SOURCES[$j]}"
    echo "[$(date '+%H:%M:%S')] Launching: $src_name" | tee -a "$LOG_DIR/main.log"
    merge_one "$src_name" "$prefix" "$target" &
    pids+=($!)
  done
  
  # Wait for this batch
  for pid in "${pids[@]}"; do
    wait "$pid" || FAILED=$((FAILED+1))
  done
  echo "[$(date '+%H:%M:%S')] Batch done (failed so far: $FAILED)" | tee -a "$LOG_DIR/main.log"
done

echo "" | tee -a "$LOG_DIR/main.log"
echo "===== S2 Shard Merge END $(date '+%Y-%m-%d %H:%M:%S') =====" | tee -a "$LOG_DIR/main.log"
echo "Failed sources: $FAILED / ${#SOURCES[@]}" | tee -a "$LOG_DIR/main.log"

# Summary
echo "" | tee -a "$LOG_DIR/main.log"
echo "=== Shard counts ===" | tee -a "$LOG_DIR/main.log"
for src in en_v1_4 ufw_l1_en_hq code_l2 code_l3 stackv3_filt math_l1 math_l3 megamath_pb finemath nemotron megamath_web; do
  count=$(ls "$OUT_BASE/$src"/*.bin 2>/dev/null | wc -l)
  echo "$src: $count shards" | tee -a "$LOG_DIR/main.log"
done

if [ $FAILED -eq 0 ]; then
  touch "$LOG_DIR/ALL_DONE"
  echo "✅ ALL DONE" | tee -a "$LOG_DIR/main.log"
else
  touch "$LOG_DIR/SOME_FAILED"
  echo "❌ $FAILED sources failed" | tee -a "$LOG_DIR/main.log"
fi
