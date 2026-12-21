#!/usr/bin/env bash
# p4_nfs_watcher.sh -- Background watcher: poll NFS health every 5 min,
# auto-launch P4 selective then P4-aug when NFS recovers.
# Kill with: pkill -f p4_nfs_watcher
set -uo pipefail

PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
DIR="$(cd "$(dirname "$0")" && pwd)"
LOG="$DIR/p4_watcher.log"
GPU=6
MAX_WAIT=604800  # 7 days max (pretrain ETA ~12-25, NFS may stay jammed for weeks)

echo "[watcher] $(date) Start. Polling NFS every 5min. GPU=$GPU" >> "$LOG"
START_TS=$(date +%s)

while true; do
  ELAPSED=$(( $(date +%s) - START_TS ))
  if [ "$ELAPSED" -gt "$MAX_WAIT" ]; then
    echo "[watcher] $(date) Max wait ${MAX_WAIT}s exceeded. Exiting." >> "$LOG"
    exit 0
  fi

  # Check GPU6 free
  GPU_USED=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i "$GPU" 2>/dev/null | tr -d ' ')
  if [ -z "$GPU_USED" ] || [ "$GPU_USED" -gt 1000 ]; then
    echo "[watcher] $(date) GPU${GPU} busy (${GPU_USED}MiB). Wait 5min." >> "$LOG"
    sleep 300
    continue
  fi

  # Check NFS health
  if ! timeout 90 $PY -c "import torch" 2>/dev/null; then
    echo "[watcher] $(date) NFS still jammed (torch>90s). Wait 5min. elapsed=${ELAPSED}s" >> "$LOG"
    sleep 300
    continue
  fi

  echo "[watcher] $(date) NFS healthy! Launching P4 selective..." >> "$LOG"
  cd "$DIR"
  bash p4_auto_launch.sh 30008 3 "$GPU" >> "$LOG" 2>&1
  P4_EXIT=$?
  echo "[watcher] $(date) P4 selective exit=$P4_EXIT" >> "$LOG"

  echo "[watcher] $(date) Launching P4-aug..." >> "$LOG"
  bash p4_aug_auto_launch.sh "$GPU" >> "$LOG" 2>&1
  P4AUG_EXIT=$?
  echo "[watcher] $(date) P4-aug exit=$P4AUG_EXIT" >> "$LOG"

  echo "[watcher] $(date) Launching P5 code-augmented..." >> "$LOG"
  bash p5_auto_launch.sh 30009 3 "$GPU" >> "$LOG" 2>&1
  P5_EXIT=$?
  echo "[watcher] $(date) P5 exit=$P5_EXIT" >> "$LOG"

  echo "[watcher] $(date) All P4+P5 done. Exiting." >> "$LOG"
  exit 0
done
