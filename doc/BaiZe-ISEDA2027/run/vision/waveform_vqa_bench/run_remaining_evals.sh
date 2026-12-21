#!/usr/bin/env bash
# run_remaining_evals.sh -- Run P4-aug eval, P4 selective eval, P5 eval sequentially.
# Fixes the LOCAL_MODEL unbound variable bug from p4_aug_auto_launch.sh / p5_auto_launch.sh.
set -eo pipefail

GPU="${1:-6}"
PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
DIR="$(cd "$(dirname "$0")" && pwd)"
LOG="$DIR/remaining_evals.log"

export CUDA_VISIBLE_DEVICES="$GPU"
export QWEN35_VQA_MODEL=/tmp/Qwen3.5-2B

cd "$DIR"

echo "=== Remaining Evals Pipeline $(date) ===" | tee -a "$LOG"

# --- Stage 1: P4-aug eval (adapter already trained) ---
SUMMARY_AUG="$DIR/sft_p4_aug_3run_summary.json"
if [ -f "$SUMMARY_AUG" ]; then
  echo "[eval] P4-aug summary already exists, skipping." | tee -a "$LOG"
else
  echo "[eval] $(date) Running P4-aug eval (3-run, port 30008)..." | tee -a "$LOG"
  $PY stage3_p4_aug.py --stage eval --port 30008 --n-runs 3 --gpu "$GPU" 2>&1 | tee -a "$LOG"
  echo "[eval] $(date) P4-aug eval done." | tee -a "$LOG"
fi

# --- Wait for GPU to settle ---
sleep 15

# --- Stage 2: P4 selective eval ---
SUMMARY_SEL="$DIR/p4_selective_3run_summary.json"
if [ -f "$SUMMARY_SEL" ]; then
  echo "[eval] P4 selective summary already exists, skipping." | tee -a "$LOG"
else
  echo "[eval] $(date) Running P4 selective eval (3-run, port 30008)..." | tee -a "$LOG"
  $PY stage3_p4_selective.py --stage eval --port 30008 --n-runs 3 --gpu "$GPU" 2>&1 | tee -a "$LOG"
  echo "[eval] $(date) P4 selective eval done." | tee -a "$LOG"
fi

# --- Wait for GPU to settle ---
sleep 15

# --- Stage 3: P5 code-augmented eval ---
SUMMARY_P5="$DIR/p5_code_3run_summary.json"
if [ -f "$SUMMARY_P5" ]; then
  echo "[eval] P5 summary already exists, skipping." | tee -a "$LOG"
else
  echo "[eval] $(date) Running P5 code-augmented eval (3-run, port 30009)..." | tee -a "$LOG"
  $PY stage3_p5_code.py --stage eval --port 30009 --n-runs 3 --gpu "$GPU" 2>&1 | tee -a "$LOG"
  echo "[eval] $(date) P5 eval done." | tee -a "$LOG"
fi

echo "=== All evals complete $(date) ===" | tee -a "$LOG"
