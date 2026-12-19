#!/bin/bash
# Deploy 5-source S2 blend (code merge must be DONE first)
# Usage: bash deploy_5src.sh
# Steps: verify code_combined .done → backup 7src TSV → cp 5src → gen_blend --verify
set -euo pipefail

CONFIG_DIR=/nas_train/app.e0031982/code/baize-llm/configs
TSV_ACTIVE=$CONFIG_DIR/blend_s2_preblend.tsv
TSV_5SRC=$CONFIG_DIR/blend_s2_preblend_5src.tsv
CODE_MERGE_DIR=/nas_user/app.e0031982/datasets/pre-blend-120/code_combined
TS=$(date '+%Y%m%d_%H%M')

echo "=== 5src deployment START $(date '+%Y-%m-%d %H:%M:%S') ==="

# 1. Verify code merge completed
if [ ! -f "$CODE_MERGE_DIR/.done" ]; then
  echo "❌ code_combined/.done not found — merge not complete. Aborting."
  exit 1
fi

CODE_BINS=$(ls "$CODE_MERGE_DIR"/*.bin 2>/dev/null | wc -l)
echo "  code_combined: $CODE_BINS .bin files"
if [ "$CODE_BINS" -ne 10 ]; then
  echo "❌ Expected 10 code_combined .bin files, got $CODE_BINS. Aborting."
  exit 1
fi

# 2. Verify math_combined still intact
MATH_BINS=$(ls /nas_user/app.e0031982/datasets/pre-blend-120/math_combined/*.bin 2>/dev/null | wc -l)
echo "  math_combined: $MATH_BINS .bin files"
if [ "$MATH_BINS" -ne 10 ]; then
  echo "❌ Expected 10 math_combined .bin files, got $MATH_BINS. Aborting."
  exit 1
fi

# 3. Backup current active TSV (7src)
BACKUP=$CONFIG_DIR/blend_s2_preblend_7src.tsv.bak.$TS
cp "$TSV_ACTIVE" "$BACKUP"
echo "  Backed up 7src TSV → $BACKUP"

# 4. Deploy 5src
cp "$TSV_5SRC" "$TSV_ACTIVE"
echo "  Deployed 5src TSV → $TSV_ACTIVE"

# 5. gen_blend --verify
PYTHON=/nas_train/app.e0031982/miniforge3/envs/py310/bin/python
GEN_BLEND=/nas_train/app.e0031982/code/baize-llm/scripts/gen_blend.py

echo "  Running gen_blend --verify..."
$PYTHON "$GEN_BLEND" --tsv "$TSV_ACTIVE" --verify
RC=$?

if [ $RC -ne 0 ]; then
  echo "❌ gen_blend --verify FAILED (rc=$RC). Rolling back to 7src."
  cp "$BACKUP" "$TSV_ACTIVE"
  echo "  Rolled back. Manual investigation needed."
  exit 1
fi

echo "=== 5src deployment DONE $(date '+%Y-%m-%d %H:%M:%S') ==="
echo "  Active TSV: $TSV_ACTIVE (5src)"
echo "  Backup: $BACKUP (7src)"
echo ""
echo "  Next: pretrain resume from iter_402000 + 50-step smoke (step ≤7.4s)"
