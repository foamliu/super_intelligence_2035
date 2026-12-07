#!/usr/bin/env bash
# p4_auto_launch.sh -- Check NFS health, then fire P4 selective eval if torch imports OK.
# Usage: bash p4_auto_launch.sh [port] [n_runs] [gpu]
# Exit codes: 0 = eval launched, 1 = NFS jam (skip), 2 = eval already done, 3 = error
set -euo pipefail

PORT="${1:-30008}"
N_RUNS="${2:-3}"
GPU="${3:-6}"

PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
DIR="$(cd "$(dirname "$0")" && pwd)"

# 1. Check if P4 already completed
if [ -f "$DIR/p4_selective_3run_summary.json" ]; then
  echo "[p4_auto] P4 summary already exists, skipping."
  exit 2
fi

# 2. Check GPU availability
GPU_USED=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i "$GPU" 2>/dev/null | tr -d ' ')
if [ -z "$GPU_USED" ]; then
  echo "[p4_auto] Cannot query GPU $GPU, aborting."
  exit 3
fi
if [ "$GPU_USED" -gt 1000 ]; then
  echo "[p4_auto] GPU $GPU has ${GPU_USED}MiB used, not free. Aborting."
  exit 1
fi
echo "[p4_auto] GPU $GPU is free (${GPU_USED}MiB used)."

# 3. Check NFS health via torch import (90s timeout — normal <5s, jam >60s)
echo "[p4_auto] Checking NFS health (torch import, 90s timeout)..."
if ! timeout 90 $PY -c "import torch; print('torch OK', torch.__version__)" 2>/dev/null; then
  echo "[p4_auto] NFS jam detected (torch import >90s). Skipping this round."
  exit 1
fi
echo "[p4_auto] NFS healthy. Launching P4 eval."

# 4. Launch P4 eval
cd "$DIR"
LOCAL_MODEL=""
[ -d /tmp/Qwen3.5-2B ] && LOCAL_MODEL="QWEN35_VQA_MODEL=/tmp/Qwen3.5-2B"
$LOCAL_MODEL $PY stage3_p4_selective.py --stage eval --port "$PORT" --n-runs "$N_RUNS" --gpu "$GPU"
echo "[p4_auto] P4 eval completed."
exit 0
