#!/bin/bash
# S2 cross-source merge: 3 code sources → 1 code_combined source (FALLBACK · not auto-executed)
# Purpose: if 7-source (math merged) still fails step ≤7.4s, merge code (3→1) for 5 total sources
# Root cause: source count drives COW memory; 5 sources ≈ 475GB Anon (well below S1's 666GB)
# Code total: ~3.9TB (code_l2 1.6TB + code_l3 0.48TB + stackv3_filt 1.8TB)
# Expected runtime: ~3.5h at ~300 MB/s
# Usage: bash s2_code_crosssource_merge.sh   (only run if 7src fails step ≤7.4s)
# Started: TBD (do NOT run until 7src verdict is in)
set -euo pipefail

PYTHON=/nas_train/app.e0031982/miniforge3/envs/py310/bin/python
SCRIPT=/nas_train/app.e0031982/code/baize-llm/scripts/pre_blend.py
SRC_BASE=/nas_user/app.e0031982/datasets/pre-blend-120
OUT_DIR="$SRC_BASE/code_combined"
LINK_DIR=/tmp/code_combined_links
LOG=/tmp/s2_code_cross_merge.log

# Code sources: "dir_name:prefix" (prefix = filename stem before _sNNN)
SOURCES=(
  "code_l2:code_l2_pb"
  "code_l3:code_l3_pb"
  "stackv3_filt:stackv3_filt"
)

echo "===== Code cross-source merge START $(date '+%Y-%m-%d %H:%M:%S') =====" | tee "$LOG"
echo "Merging 3 code sources (30 shards) → 1 combined source (10 shards)" | tee -a "$LOG"
echo "Total code data: ~3.9TB" | tee -a "$LOG"

# Create symlink directory with round-robin ordering for balanced output shard sizes
rm -rf "$LINK_DIR"
mkdir -p "$LINK_DIR"

total_links=0
for shard in $(seq 0 9); do
  for src_idx in "${!SOURCES[@]}"; do
    IFS=':' read -r src_name prefix <<< "${SOURCES[$src_idx]}"
    src_dir="$SRC_BASE/$src_name"
    out_name="cc_$(printf '%02d' $shard)_$(printf '%02d' $src_idx)"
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
echo "Symlinked $bin_count .bin files (expected 30)" | tee -a "$LOG"

if [ "$bin_count" -ne 30 ]; then
  echo "❌ Expected 30 .bin files, got $bin_count. Aborting." | tee -a "$LOG"
  exit 1
fi

# Run pre_blend.py (ionice -c 3 = idle I/O, nice -n 19 = lowest CPU)
# --skip-existing: resume from last completed shard after crash
mkdir -p "$OUT_DIR"
echo "Starting pre_blend.py at $(date '+%H:%M:%S')..." | tee -a "$LOG"
set +e
ionice -c 3 nice -n 19 $PYTHON "$SCRIPT" \
  --src-dir "$LINK_DIR" \
  --out-dir "$OUT_DIR" \
  --prefix code_combined \
  --target-shards 10 \
  --skip-existing \
  --verify >> "$LOG" 2>&1
rc=$?
set -e
if [ $rc -eq 0 ]; then
  echo "✅ Code cross-source merge DONE $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$LOG"
  out_bins=$(ls "$OUT_DIR"/*.bin 2>/dev/null | wc -l)
  out_size=$(du -sh "$OUT_DIR" 2>/dev/null | cut -f1)
  echo "   Output: $out_bins shards, $out_size" | tee -a "$LOG"
  touch "$OUT_DIR/.done"
else
  echo "❌ Code cross-source merge FAILED (rc=$rc) $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$LOG"
  touch "$OUT_DIR/.fail"
fi

echo "===== END $(date '+%Y-%m-%d %H:%M:%S') =====" | tee -a "$LOG"
