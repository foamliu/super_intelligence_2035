#!/bin/bash
# Wait for distill_glm52_3ep SFT (PID 2376816) to finish, then start SFT with
# sft_balanced_distill_code.jsonl on GPU5 (313K = balanced_295k + distill_glm52 math + distill_glm52 code x10)
set -u
WAIT_PID=2376816
RUN_DIR=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
MODEL_PATH=/nas_data/app.e0031982/models/baize2b/hf_iter_480000
DATA="$RUN_DIR/sft_balanced_distill_code.jsonl"
OUTPUT_DIR="$RUN_DIR/rl_baize2b_runs/baize2b_sft_balanced_distill_code"
LOG="/tmp/sft_balanced_distill_code.log"

echo "[$(date '+%F %T')] Waiting for PID $WAIT_PID (distill_glm52_3ep) to free GPU5..." > "$LOG"

while kill -0 "$WAIT_PID" 2>/dev/null; do sleep 60; done
echo "[$(date '+%F %T')] PID $WAIT_PID finished. Waiting 30s for GPU cleanup..." >> "$LOG"
sleep 30

cd "$RUN_DIR"
export PYTHONPATH=/home/app.e0031982/miniforge3/envs/py310/lib/python3.10/site-packages
export CUDA_VISIBLE_DEVICES=5

echo "[$(date '+%F %T')] Starting SFT: balanced_distill_code (313K) on GPU5" >> "$LOG"
setsid python3 baize_posttrain_sft_coldstart.py \
  --model-path "$MODEL_PATH" \
  --data "$DATA" \
  --output-dir "$OUTPUT_DIR" \
  --epochs 1 \
  --batch-size 4 \
  --grad-accum 8 \
  --lr 5e-5 \
  --max-len 2048 \
  --device cuda:0 \
  --seed 42 \
  >> "$LOG" 2>&1 &

SFT_PID=$!
echo "[$(date '+%F %T')] SFT started PID=$SFT_PID. Setting up L2 watcher..." >> "$LOG"

# Watcher: wait for SFT to finish, then auto L2 eval
setsid bash "$RUN_DIR/wait_pid_then_l2.sh" \
  "$SFT_PID" \
  "balanced_distill_code" \
  "$OUTPUT_DIR/final" \
  >> "/tmp/wait_l2_balanced_distill_code.log" 2>&1 &

echo "[$(date '+%F %T')] L2 watcher started. Done." >> "$LOG"
