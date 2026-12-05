#!/bin/bash
# S2 cross-source merge: 6 math sources → 1 math_combined source
# Purpose: reduce BlendedDataset source count 12→7 (match S1) to eliminate COW memory explosion
# Root cause: 12 sources × 64 workers/node = 1.4TB Anon (2.1× S1's 666GB) → swap thrash → 7.9s step (FAIL ≤7.4s)
# Merging math (6→1) gives 7 total sources = S1 level → expected ~666GB / ~7.0s
# Math total: 2.7TB (finemath 36G + megamath_pb 245G + math_l3 293G + math_l1 615G + nemotron 733G + megamath_web 816G)
# Started: 2026-12-05
set -euo pipefail

PYTHON=/nas_train/app.e0031982/miniforge3/envs/py310/bin/python
SCRIPT=/nas_train/app.e0031982/code/baize-llm/scripts/pre_blend.py
SRC_BASE=/nas_user/app.e0031982/datasets/pre-blend-120
OUT_DIR="$SRC_BASE/math_combined"
LINK_DIR=/tmp/math_combined_links
LOG=/tmp/s2_math_cross_merge.log

# Math sources: "dir_name:prefix"
SOURCES=(
  "finemath:finemath"
  "math_l1:math_l1_pb"
  "math_l3:math_l3_pb"
  "megamath_pb:megamath"
  "nemotron:nemotron"
  "megamath_web:megamath_web"
)

echo "===== Math cross-source merge START $(date '+%Y-%m-%d %H:%M:%S') =====" | tee "$LOG"
echo "Merging 6 math sources (60 shards) → 1 combined source (10 shards)" | tee -a "$LOG"
echo "Total math data: ~2.7TB" | tee -a "$LOG"

# Create symlink directory with round-robin ordering for balanced output shard sizes
rm -rf "$LINK_DIR"
mkdir -p "$LINK_DIR"

total_links=0
for shard in $(seq 0 9); do
  for src_idx in "${!SOURCES[@]}"; do
    IFS=':' read -r src_name prefix <<< "${SOURCES[$src_idx]}"
    src_dir="$SRC_BASE/$src_name"
    # Round-robin name: mc_<shard>_<src> sorts interleaved by natkey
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
  echo "❌ Expected 60 .bin files, got $bin_count. Aborting." | tee -a "$LOG"
  exit 1
fi

# Run pre_blend.py (ionice -c 3 = idle I/O, nice -n 19 = lowest CPU)
mkdir -p "$OUT_DIR"
echo "Starting pre_blend.py at $(date '+%H:%M:%S')..." | tee -a "$LOG"
ionice -c 3 nice -n 19 $PYTHON "$SCRIPT" \
  --src-dir "$LINK_DIR" \
  --out-dir "$OUT_DIR" \
  --prefix math_combined \
  --target-shards 10 \
  --verify >> "$LOG" 2>&1

rc=$?
if [ $rc -eq 0 ]; then
  echo "✅ Math cross-source merge DONE $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$LOG"
  out_bins=$(ls "$OUT_DIR"/*.bin 2>/dev/null | wc -l)
  out_size=$(du -sh "$OUT_DIR" 2>/dev/null | cut -f1)
  echo "   Output: $out_bins shards, $out_size" | tee -a "$LOG"
  touch "$OUT_DIR/.done"
else
  echo "❌ Math cross-source merge FAILED (rc=$rc) $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$LOG"
  touch "$OUT_DIR/.fail"
fi

echo "===== END $(date '+%Y-%m-%d %H:%M:%S') =====" | tee -a "$LOG"
