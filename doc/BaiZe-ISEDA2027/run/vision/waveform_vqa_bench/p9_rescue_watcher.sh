#!/usr/bin/env bash
set -euo pipefail

# P9 rescue SFT watcher: polls for SFT completion, then auto-runs eval (3-run + McNemar vs P7/P0)
SFT_PID=368283
BENCH_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/vision/waveform_vqa_bench"
PY="/nas_data/app.e0031982/miniforge3/envs/py310/bin/python"
LOG="$BENCH_DIR/p9_rescue_watcher.log"

echo "[watcher] $(date) — start, waiting for SFT PID $SFT_PID to finish" | tee "$LOG"

while kill -0 "$SFT_PID" 2>/dev/null; do
  sleep 60
done

echo "[watcher] $(date) — SFT PID $SFT_PID exited, starting eval" | tee -a "$LOG"

cd "$BENCH_DIR"
CUDA_VISIBLE_DEVICES=7 "$PY" stage3_p9_rescue.py --stage eval --port 30012 --n-runs 3 --gpu 7 2>&1 | tee -a "$LOG"

echo "[watcher] $(date) — eval done" | tee -a "$LOG"
