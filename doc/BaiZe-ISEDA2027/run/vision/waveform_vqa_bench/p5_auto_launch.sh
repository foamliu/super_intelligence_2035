#!/usr/bin/env bash
# p5_auto_launch.sh -- Auto-launch P5 code-augmented eval when NFS is healthy.
# Usage: bash p5_auto_launch.sh <port> <n_runs> <gpu>
set -uo pipefail

PORT="${1:-30009}"
N_RUNS="${2:-3}"
GPU="${3:-6}"
PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
DIR="$(cd "$(dirname "$0")" && pwd)"

echo "[p5_auto] $(date) Starting P5 code-augmented eval (port=$PORT n_runs=$N_RUNS gpu=$GPU)"

# Quick NFS health check
if ! timeout 180 $PY -c "import torch" 2>/dev/null; then
  echo "[p5_auto] $(date) NFS still jammed (torch>180s). Aborting."
  exit 1
fi
echo "[p5_auto] $(date) NFS healthy. Launching P5 eval."

cd "$DIR"
LOCAL_MODEL=""
[ -d /tmp/Qwen3.5-2B ] && LOCAL_MODEL="QWEN35_VQA_MODEL=/tmp/Qwen3.5-2B"
$LOCAL_MODEL $PY stage3_p5_code.py --stage eval --port "$PORT" --n-runs "$N_RUNS" --gpu "$GPU"
EXIT=$?
echo "[p5_auto] $(date) P5 eval exit=$EXIT"
exit $EXIT
