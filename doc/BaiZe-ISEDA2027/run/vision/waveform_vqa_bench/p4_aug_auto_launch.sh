#!/usr/bin/env bash
# p4_aug_auto_launch.sh -- Auto-launch P4 augmented SFT pipeline when NFS clears.
# Stages: prep (CoT) -> sft (train) -> eval (3-run)
# Resumes from whichever stage is incomplete.
# Usage: bash p4_aug_auto_launch.sh [gpu]
set -euo pipefail

GPU="${1:-6}"
PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
DIR="$(cd "$(dirname "$0")" && pwd)"

echo "[p4_aug] === P4 Augmented SFT Auto-Launch $(date '+%H:%M:%S') ==="

# 0. Check NFS health
echo "[p4_aug] Checking NFS health (torch import, 180s timeout)..."
if ! timeout 180 $PY -c "import torch; print('torch OK')" 2>/dev/null; then
  echo "[p4_aug] NFS jam (torch import >180s). Skipping."
  exit 1
fi
echo "[p4_aug] NFS healthy."

# 1. Check GPU availability
GPU_USED=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i "$GPU" 2>/dev/null | tr -d ' ')
if [ -z "$GPU_USED" ]; then
  echo "[p4_aug] Cannot query GPU $GPU. Aborting."
  exit 3
fi
if [ "$GPU_USED" -gt 1000 ]; then
  echo "[p4_aug] GPU $GPU has ${GPU_USED}MiB used, not free. Aborting."
  exit 1
fi
echo "[p4_aug] GPU $GPU is free (${GPU_USED}MiB)."

export CUDA_VISIBLE_DEVICES=$GPU
cd "$DIR"

# 2. Prep: add CoT to augmented data (skip if done)
AUG_COT="$DIR/augmented_sft_data/sft_augmented_cot.jsonl"
if [ ! -f "$AUG_COT" ]; then
  echo "[p4_aug] Step 1/3: prep CoT..."
  $PY stage3_p4_aug.py --stage prep
else
  echo "[p4_aug] Step 1/3: CoT data already exists, skipping prep."
fi

# 3. SFT: train adapter (skip if done)
ADAPTER="$DIR/sft_p4_aug_adapter/adapter_model.safetensors"
if [ ! -f "$ADAPTER" ]; then
  echo "[p4_aug] Step 2/3: training SFT adapter (~40min)..."
  LOCAL_MODEL=""
  [ -d /tmp/Qwen3.5-2B ] && LOCAL_MODEL="QWEN35_VQA_MODEL=/tmp/Qwen3.5-2B"
  CUDA_VISIBLE_DEVICES=$GPU $LOCAL_MODEL $PY stage3_p4_aug.py --stage sft --gpu "$GPU"
else
  echo "[p4_aug] Step 2/3: adapter already exists, skipping training."
fi

# 4. Eval: 3-run (skip if done)
SUMMARY="$DIR/sft_p4_aug_3run_summary.json"
if [ ! -f "$SUMMARY" ]; then
  echo "[p4_aug] Step 3/3: running 3-run eval..."
  LOCAL_MODEL=""
  [ -d /tmp/Qwen3.5-2B ] && LOCAL_MODEL="QWEN35_VQA_MODEL=/tmp/Qwen3.5-2B"
  $LOCAL_MODEL $PY stage3_p4_aug.py --stage eval --port 30008 --n-runs 3 --gpu "$GPU"
else
  echo "[p4_aug] Step 3/3: eval summary already exists, skipping."
fi

echo "[p4_aug] === Pipeline complete ==="
exit 0
