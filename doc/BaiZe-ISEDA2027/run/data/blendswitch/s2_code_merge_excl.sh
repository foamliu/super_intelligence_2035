#!/bin/bash
# S2 cross-source merge with S1-consumed docs EXCLUDED from code_l2/code_l3
# Merges: code_l2_excl + code_l3_excl + stackv3_filt -> code_combined_excl (10 shards)
# Result: code_combined_excl contains ZERO S1-consumed documents -> zero S1/S2 overlap for code
set -euo pipefail

PYTHON=/nas_train/app.e0031982/miniforge3/envs/py310/bin/python
SCRIPT=/nas_train/app.e0031982/code/baize-llm/scripts/pre_blend.py
EXCL_BASE=/nas_user/app.e0031982/datasets/pre-blend-excl
SRC_BASE=/nas_user/app.e0031982/datasets/pre-blend-120
OUT_DIR="$SRC_BASE/code_combined_excl"
LINK_DIR=/tmp/code_combined_excl_links
LOG=/tmp/s2_code_merge_excl.log

# Sources: "dir:prefix" — code_l2/code_l3 from excluded dir, stackv3_filt from original (new source)
SOURCES=(
  "code_l2_excl_dir:code_l2_pb"
  "code_l3_excl_dir:code_l3_pb"
  "stackv3_filt:stackv3_filt"
)

echo "===== Code merge (EXCLUDED) START $(date '+%Y-%m-%d %H:%M:%S') =====" | tee "$LOG"
echo "Merging 3 code sources (excl code_l2+code_l3, orig stackv3_filt) -> 10 shards" | tee -a "$LOG"

rm -rf "$LINK_DIR"
mkdir -p "$LINK_DIR"

total_links=0
for shard in $(seq 0 9); do
  for src_idx in "${!SOURCES[@]}"; do
    IFS=':' read -r src_name prefix <<< "${SOURCES[$src_idx]}"
    case "$src_name" in
      code_l2_excl_dir) src_dir="$EXCL_BASE/code_l2" ;;
      code_l3_excl_dir) src_dir="$EXCL_BASE/code_l3" ;;
      *) src_dir="$SRC_BASE/$src_name" ;;
    esac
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
  echo "WARN: Expected 30 .bin files, got $bin_count. Continuing anyway." | tee -a "$LOG"
fi

mkdir -p "$OUT_DIR"
echo "Starting pre_blend.py at $(date '+%H:%M:%S')..." | tee -a "$LOG"
set +e
ionice -c 3 nice -n 19 $PYTHON "$SCRIPT" \
  --src-dir "$LINK_DIR" \
  --out-dir "$OUT_DIR" \
  --prefix code_combined_excl \
  --target-shards 10 \
  --skip-existing \
  --verify >> "$LOG" 2>&1
rc=$?
set -e
if [ $rc -eq 0 ]; then
  echo "✅ Code merge (EXCLUDED) DONE $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$LOG"
  out_bins=$(ls "$OUT_DIR"/*.bin 2>/dev/null | wc -l)
  out_size=$(du -sh "$OUT_DIR" 2>/dev/null | cut -f1)
  echo "   Output: $out_bins shards, $out_size" | tee -a "$LOG"
  touch "$OUT_DIR/.done"
else
  echo "❌ Code merge (EXCLUDED) FAILED (rc=$rc)" | tee -a "$LOG"
  touch "$OUT_DIR/.fail"
fi
echo "===== END $(date '+%Y-%m-%d %H:%M:%S') =====" | tee -a "$LOG"
