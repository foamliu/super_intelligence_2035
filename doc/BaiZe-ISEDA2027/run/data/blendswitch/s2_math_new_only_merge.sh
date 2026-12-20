#!/bin/bash
# Merge ONLY the 4 new math sources (not in S1) into math_new_combined
# Sources: finemath + megamath_pb + nemotron + megamath_web -> math_new_combined (10 shards)
# math_l1/math_l3 are NOT included (they stay as separate S1-shared sources with cursor offsets)
set -euo pipefail

PYTHON=/nas_train/app.e0031982/miniforge3/envs/py310/bin/python
SCRIPT=/nas_train/app.e0031982/code/baize-llm/scripts/pre_blend.py
SRC_BASE=/nas_user/app.e0031982/datasets/pre-blend-120
OUT_DIR="$SRC_BASE/math_new_combined"
LINK_DIR=/tmp/math_new_combined_links
LOG=/tmp/s2_math_new_merge.log

SOURCES=(
  "finemath:finemath"
  "megamath_pb:megamath"
  "nemotron:nemotron"
  "megamath_web:megamath_web"
)

echo "===== Math NEW-ONLY merge START $(date '+%Y-%m-%d %H:%M:%S') =====" | tee "$LOG"
echo "Merging 4 NEW math sources (40 shards) -> 10 shards" | tee -a "$LOG"

rm -rf "$LINK_DIR"
mkdir -p "$LINK_DIR"

total_links=0
for shard in $(seq 0 9); do
  for src_idx in "${!SOURCES[@]}"; do
    IFS=':' read -r src_name prefix <<< "${SOURCES[$src_idx]}"
    src_dir="$SRC_BASE/$src_name"
    out_name="mn_$(printf '%02d' $shard)_$(printf '%02d' $src_idx)"
    for ext in bin idx json; do
      src_file="$src_dir/${prefix}_s$(printf '%03d' $shard).$ext"
      if [ -f "$src_file" ]; then
        ln -sf "$src_file" "$LINK_DIR/${out_name}.${ext}"
        total_links=$((total_links + 1))
      fi
    done
  done
done

bin_count=$(ls "$LINK_DIR"/*.bin 2>/dev/null | wc -l)
echo "Symlinked $bin_count .bin files (expected 40)" | tee -a "$LOG"

mkdir -p "$OUT_DIR"
echo "Starting pre_blend.py at $(date '+%H:%M:%S')..." | tee -a "$LOG"
set +e
ionice -c 3 nice -n 19 $PYTHON "$SCRIPT" \
  --src-dir "$LINK_DIR" \
  --out-dir "$OUT_DIR" \
  --prefix math_new_combined \
  --target-shards 10 \
  --skip-existing \
  --verify >> "$LOG" 2>&1
rc=$?
set -e
if [ $rc -eq 0 ]; then
  echo "✅ Math NEW-ONLY merge DONE $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$LOG"
  out_bins=$(ls "$OUT_DIR"/*.bin 2>/dev/null | wc -l)
  out_size=$(du -sh "$OUT_DIR" 2>/dev/null | cut -f1)
  echo "   Output: $out_bins shards, $out_size" | tee -a "$LOG"
  touch "$OUT_DIR/.done"
else
  echo "❌ Math NEW-ONLY merge FAILED (rc=$rc)" | tee -a "$LOG"
  touch "$OUT_DIR/.fail"
fi
echo "===== END $(date '+%Y-%m-%d %H:%M:%S') =====" | tee -a "$LOG"
