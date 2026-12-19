#!/usr/bin/env bash
# p4p5_watcher_v2.sh -- Replacement watcher: wait for P4-aug pipeline to finish,
# then run P4 selective (rerun with 1200s+local model fix) and P5.
# Kill with: pkill -f p4p5_watcher_v2
set -uo pipefail

PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
DIR="$(cd "$(dirname "$0")" && pwd)"
LOG="$DIR/p4p5_watcher_v2.log"
GPU=6
P4AUG_PID=1656413

echo "[watcher2] $(date) Start. Waiting for p4_aug_auto_launch.sh (PID=$P4AUG_PID) to finish." >> "$LOG"

# Phase 1: Wait for P4-aug pipeline (PID) to complete
while kill -0 "$P4AUG_PID" 2>/dev/null; do
  sleep 120
done
echo "[watcher2] $(date) P4-aug pipeline (PID=$P4AUG_PID) finished." >> "$LOG"

# Check P4-aug results
if [ -f "$DIR/sft_p4_aug_3run_summary.json" ]; then
  echo "[watcher2] $(date) P4-aug eval summary exists. Good." >> "$LOG"
else
  echo "[watcher2] $(date) WARNING: P4-aug summary missing. Pipeline may have failed." >> "$LOG"
fi

# Phase 2: Wait for GPU6 to be free (P4-aug eval may still be releasing GPU)
sleep 30
while true; do
  GPU_USED=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i "$GPU" 2>/dev/null | tr -d ' ')
  if [ -z "$GPU_USED" ]; then
    echo "[watcher2] $(date) Cannot query GPU${GPU}. Wait 5min." >> "$LOG"
    sleep 300
    continue
  fi
  if [ "$GPU_USED" -gt 1000 ]; then
    echo "[watcher2] $(date) GPU${GPU} still busy (${GPU_USED}MiB). Wait 5min." >> "$LOG"
    sleep 300
    continue
  fi
  break
done
echo "[watcher2] $(date) GPU${GPU} free (${GPU_USED}MiB)." >> "$LOG"

# Phase 3: Run P4 selective eval (rerun — previous attempt failed with 600s timeout)
if [ -f "$DIR/p4_selective_3run_summary.json" ]; then
  echo "[watcher2] $(date) P4 selective summary already exists, skipping." >> "$LOG"
else
  echo "[watcher2] $(date) Launching P4 selective eval (1200s timeout + local model)..." >> "$LOG"
  cd "$DIR"
  bash p4_auto_launch.sh 30008 3 "$GPU" >> "$LOG" 2>&1
  P4_EXIT=$?
  echo "[watcher2] $(date) P4 selective exit=$P4_EXIT" >> "$LOG"
fi

# Phase 4: Wait for GPU6 to free again after P4 selective
sleep 30
while true; do
  GPU_USED=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i "$GPU" 2>/dev/null | tr -d ' ')
  if [ -z "$GPU_USED" ] || [ "$GPU_USED" -gt 1000 ]; then
    sleep 300
    continue
  fi
  break
done

# Phase 5: Run P5 code-augmented eval
if [ -f "$DIR/p5_code_3run_summary.json" ]; then
  echo "[watcher2] $(date) P5 summary already exists, skipping." >> "$LOG"
else
  echo "[watcher2] $(date) Launching P5 code-augmented eval..." >> "$LOG"
  cd "$DIR"
  bash p5_auto_launch.sh 30009 3 "$GPU" >> "$LOG" 2>&1
  P5_EXIT=$?
  echo "[watcher2] $(date) P5 exit=$P5_EXIT" >> "$LOG"
fi

echo "[watcher2] $(date) All done. Exiting." >> "$LOG"
exit 0
