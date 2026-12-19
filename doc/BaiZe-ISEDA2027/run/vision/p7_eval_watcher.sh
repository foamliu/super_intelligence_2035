#!/bin/bash
set -euo pipefail
LOG=/tmp/p7_sft_train.log
EVAL_LOG=/tmp/p7_eval.log
SCRIPT_DIR=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/vision/waveform_vqa_bench
PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python

echo "[watcher] $(date) - waiting for P7 SFT training to finish (PID 3085564)..."

# Wait for training process to exit
while kill -0 3085564 2>/dev/null; do
  sleep 30
done
echo "[watcher] $(date) - P7 training process exited"

# Wait a bit for cleanup
sleep 10

# Check if adapter was saved
ADAPTER="$SCRIPT_DIR/sft_p7_targeted_adapter"
if [ ! -d "$ADAPTER" ]; then
  echo "[watcher] ERROR: adapter dir not found at $ADAPTER"
  exit 1
fi
echo "[watcher] $(date) - adapter found at $ADAPTER"

# Run eval on GPU7 (P7 training just freed it)
cd "$SCRIPT_DIR"
echo "[watcher] $(date) - starting P7 eval (3-run, GPU7, port 30010)..."
CUDA_VISIBLE_DEVICES=7 $PY -u stage3_p7_targeted.py --stage eval --port 30010 --n-runs 3 --gpu 7 > "$EVAL_LOG" 2>&1
EVAL_EXIT=$?
echo "[watcher] $(date) - P7 eval finished, exit=$EVAL_EXIT"

# Print summary
tail -30 "$EVAL_LOG"
echo "[watcher] $(date) - DONE"
