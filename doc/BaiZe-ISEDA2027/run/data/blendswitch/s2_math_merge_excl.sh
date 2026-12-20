#!/bin/bash
# S2 cross-source merge with S1-consumed docs EXCLUDED from math_l1/math_l3
# Merges: math_l1_excl + math_l3_excl + finemath + megamath_pb + nemotron + megamath_web -> math_combined_excl (10 shards)
# Result: math_combined_excl contains ZERO S1-consumed documents -> zero S1/S2 overlap for math
set -euo pipefail

PYTHON=/nas_train/app.e0031982/miniforge3/envs/py310/bin/python
SCRIPT=/nas_train/app.e0031982/code/baize-llm/scripts/pre_blend.py
EXCL_BASE=/nas_user/app.e0031982/datasets/pre-blend-excl
SRC_BASE=/nas_user/app.e0031982/datasets/pre-blend-120
OUT_DIR="$SRC_BASE/math_combined_excl"
LINK_DIR=/tmp/math_combined_excl_links
LOG=/tmp/s2_math_merge_excl.log

# Sources: math_l1/math_l3 from excluded dir, rest from original (new sources)
SOURCES=(
  "finemath:finemath"
  "math_l1_excl_dir:math_l1_pb"
  "math_l3_excl_dir:math_l3_pb"
  "megamath_pb:megamath"
  "nemotron:nemotron"
  "megamath_web:megamath_web"
)

echo "===== Math merge (EXCLUDED) START $(date '+%Y-%m-%d %H:%M:%S') =====" | tee "$LOG"
echo "Merging 6 math sources (excl math_l1+math_l3, orig rest) -> 10 shards" | tee -a "$LOG"

rm -rf "$LINK_DIR"
mkdir -p "$LINK_DIR"

total_links=0
for shard in $(seq 0 9); do
  for src_idx in "${!SOURCES[@]}"; do
    IFS=':' read -r src_name prefix <<< "${SOURCES[$src_idx]}"
    case "$src_name" in
      math_l1_excl_dir) src_dir="$EXCL_BASE/math_l1" ;;
      math_l3_excl_dir) src_dir="$EXCL_BASE/math_l3" ;;
      *) src_dir="$SRC_BASE/$src_name" ;;
    esac
    out_name="mc_$(printf '%02d' $shard)_$(printf '%02d' $src_idx)"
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
echo "Symlinked $bin_count .bin files (expected 60)" | tee -a "$LOG"

if [ "$bin_count" -ne 60 ]; then
  echo "WARN: Expected 60 .bin files, got $bin_count. Continuing anyway." | tee -a "$LOG"
fi

mkdir -p "$OUT_DIR"
echo "Starting pre_blend.py at $(date '+%H:%M:%S')..." | tee -a "$LOG"
set +e
ionice -c 3 nice -n 19 $PYTHON "$SCRIPT" \
  --src-dir "$LINK_DIR" \
  --out-dir "$OUT_DIR" \
  --prefix math_combined_excl \
  --target-shards 10 \
  --skip-existing \
  --verify >> "$LOG" 2>&1
rc=$?
set -e
if [ $rc -eq 0 ]; then
  echo "✅ Math merge (EXCLUDED) DONE $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$LOG"
  out_bins=$(ls "$OUT_DIR"/*.bin 2>/dev/null | wc -l)
  out_size=$(du -sh "$OUT_DIR" 2>/dev/null | cut -f1)
  echo "   Output: $out_bins shards, $out_size" | tee -a "$LOG"
  touch "$OUT_DIR/.done"
else
  echo "❌ Math merge (EXCLUDED) FAILED (rc=$rc)" | tee -a "$LOG"
  touch "$OUT_DIR/.fail"
fi
echo "===== END $(date '+%Y-%m-%d %H:%M:%S') =====" | tee -a "$LOG"
