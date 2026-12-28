#!/bin/bash
set -euo pipefail
cd /nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run

MAGICODER_PID=3162685
LOG=/tmp/sft_metamath_200k_openhermes_50k_600k.log

echo "$(date '+%H:%M:%S') [watcher] waiting for magicoder PID $MAGICODER_PID to exit..."
while kill -0 "$MAGICODER_PID" 2>/dev/null; do
  sleep 30
done
echo "$(date '+%H:%M:%S') [watcher] magicoder exited. starting metamath_200k_openhermes_50k SFT on GPU4..."

sleep 5

CUDA_VISIBLE_DEVICES=4 python3 baize_posttrain_sft_coldstart.py \
  --model-path /nas_data/app.e0031982/models/baize2b/hf_iter_600000 \
  --data sft_metamath_200k_openhermes_50k.jsonl \
  --output-dir rl_baize2b_runs/baize2b_sft_metamath_200k_openhermes_50k_600k \
  --lr 5e-5 --epochs 1 --batch-size 2 --grad-accum 16 --max-len 2048 \
  --device cuda:0 --seed 42 \
  > "$LOG" 2>&1

echo "$(date '+%H:%M:%S') [watcher] SFT exited." >> "$LOG"
