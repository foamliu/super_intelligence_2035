#!/bin/bash
# p8_watcher.sh — wait for P8 GRPO training to finish, then auto-run eval.
# Monitors PID 3861263; when it exits, runs stage_eval on GPU7.

PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
BENCH=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/vision/waveform_vqa_bench
TRAIN_PID=3934064
LOG=/tmp/p8_watcher.log

echo "[watcher] $(date) — waiting for PID $TRAIN_PID to exit" > "$LOG"

while kill -0 "$TRAIN_PID" 2>/dev/null; do
    sleep 60
done

echo "[watcher] $(date) — training PID $TRAIN_PID exited" >> "$LOG"
echo "[watcher] checking adapter..." >> "$LOG"

if [ ! -f "$BENCH/sft_p8_grpo_adapter/adapter_model.safetensors" ]; then
    echo "[watcher] ERROR: adapter not found, training likely failed" >> "$LOG"
    exit 1
fi

echo "[watcher] adapter found, starting eval (3 runs, GPU7, port 30011)" >> "$LOG"

cd "$BENCH"
CUDA_VISIBLE_DEVICES=7 $PY -u stage3_p8_grpo.py \
    --stage eval --gpu 0 --port 30011 --n-runs 3 \
    >> "$LOG" 2>&1

echo "[watcher] $(date) — eval done" >> "$LOG"

# Compute McNemar comparisons
echo "[watcher] checking comparison files..." >> "$LOG"
for f in p8_vs_p7_comparison.json p8_vs_p0_comparison.json; do
    if [ -f "$BENCH/$f" ]; then
        echo "[watcher] $f:" >> "$LOG"
        cat "$BENCH/$f" >> "$LOG"
        echo "" >> "$LOG"
    fi
done

echo "[watcher] $(date) — all done" >> "$LOG"
