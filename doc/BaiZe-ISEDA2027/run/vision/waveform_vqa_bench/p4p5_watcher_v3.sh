#!/usr/bin/env bash
# p4p5_watcher_v3.sh -- Poll NFS+GPU6, auto-run P4-aug eval -> P4 selective -> P5.
# Fixed: env var bug ($LOCAL_MODEL -> export), 120s NFS timeout, sequential pipeline.
# Kill with: pkill -f p4p5_watcher_v3
set -uo pipefail

PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
DIR="$(cd "$(dirname "$0")" && pwd)"
LOG="$DIR/p4p5_watcher_v3.log"
GPU=6

echo "[w3] $(date) Start. Polling NFS+GPU${GPU} every 5min." >> "$LOG"

while true; do
  # Check GPU6 free
  GPU_USED=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i "$GPU" 2>/dev/null | tr -d ' ')
  if [ -z "$GPU_USED" ] || [ "$GPU_USED" -gt 1000 ]; then
    echo "[w3] $(date) GPU${GPU} busy (${GPU_USED}MiB). Wait 5min." >> "$LOG"
    sleep 300
    continue
  fi

  # Check NFS health (120s timeout — normal <5s, jam >60s)
  if ! timeout 120 $PY -c "import torch" 2>/dev/null; then
    echo "[w3] $(date) NFS jammed (torch>120s). Wait 5min." >> "$LOG"
    sleep 300
    continue
  fi
  echo "[w3] $(date) NFS healthy + GPU${GPU} free. Starting pipeline." >> "$LOG"

  cd "$DIR"

  # 1. P4-aug eval (if not done)
  if [ ! -f "$DIR/sft_p4_aug_3run_summary.json" ]; then
    echo "[w3] $(date) Running P4-aug eval..." >> "$LOG"
    bash p4_aug_auto_launch.sh "$GPU" >> "$LOG" 2>&1
    echo "[w3] $(date) P4-aug eval exit=$?" >> "$LOG"
  else
    echo "[w3] $(date) P4-aug eval already done." >> "$LOG"
  fi

  # 2. P4 selective eval (if not done)
  if [ ! -f "$DIR/p4_selective_3run_summary.json" ]; then
    echo "[w3] $(date) Running P4 selective eval..." >> "$LOG"
    bash p4_auto_launch.sh 30008 3 "$GPU" >> "$LOG" 2>&1
    echo "[w3] $(date) P4 selective exit=$?" >> "$LOG"
  else
    echo "[w3] $(date) P4 selective already done." >> "$LOG"
  fi

  # 3. P5 eval (if not done)
  if [ ! -f "$DIR/p5_code_3run_summary.json" ]; then
    echo "[w3] $(date) Running P5 eval..." >> "$LOG"
    bash p5_auto_launch.sh 30009 3 "$GPU" >> "$LOG" 2>&1
    echo "[w3] $(date) P5 exit=$?" >> "$LOG"
  else
    echo "[w3] $(date) P5 already done." >> "$LOG"
  fi

  # Check if all done
  if [ -f "$DIR/sft_p4_aug_3run_summary.json" ] && \
     [ -f "$DIR/p4_selective_3run_summary.json" ] && \
     [ -f "$DIR/p5_code_3run_summary.json" ]; then
    echo "[w3] $(date) All 3 evals done. Running post-analysis." >> "$LOG"
    $PY "$DIR/p4p5_post_analysis.py" >> "$LOG" 2>&1
    echo "[w3] $(date) Post-analysis done. Exiting." >> "$LOG"
    exit 0
  fi

  # Some failed, wait and retry
  echo "[w3] $(date) Not all done. Wait 5min and retry." >> "$LOG"
  sleep 300
done
