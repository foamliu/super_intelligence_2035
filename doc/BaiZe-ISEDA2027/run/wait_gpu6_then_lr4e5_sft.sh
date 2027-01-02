#!/bin/bash
# wait_gpu6_then_lr4e5_sft.sh
# lr4e5 SFT OOM'd on GPU6 (vision uses 10.5GB). Restart with batch_size=2 after GPU6 is free.
# Waits for: hlr7 SFT done + hlr7 final L2 eval done on GPU6 (no python on GPU6).
# Then starts: balanced_295k 600k lr=4e-5 1ep batch_size=2 grad_accum=16 on GPU6.
set -u

RUN_DIR=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
HLR7_PID=3840136
MODEL_600K=/nas_data/app.e0031982/models/baize2b/hf_iter_600000
DATA="$RUN_DIR/sft_balanced_295k.jsonl"
OUTDIR="$RUN_DIR/rl_baize2b_runs/baize2b_sft_balanced_295k_600k_lr4e5"
LOG=/tmp/wait_gpu6_lr4e5.log

echo "[$(date '+%F %T')] Started. Waiting for hlr7 SFT (PID $HLR7_PID) to finish first..." > "$LOG"
while kill -0 "$HLR7_PID" 2>/dev/null; do
  sleep 60
done
echo "[$(date '+%F %T')] hlr7 SFT done. Now waiting for GPU6 to be free (no python eval running)..." >> "$LOG"

# Wait until no python process is using GPU6 (hlr7 final L2 eval must finish)
while true; do
  GPU6_PIDS=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader -i 6 2>/dev/null | grep -v '^619198$' || true)
  if [ -z "$GPU6_PIDS" ]; then
    break
  fi
  echo "[$(date '+%F %T')] GPU6 still has eval process(es): $GPU6_PIDS. Waiting 120s..." >> "$LOG"
  sleep 120
done
echo "[$(date '+%F %T')] GPU6 free (except vision PID619198). Starting lr4e5 SFT with batch_size=2." >> "$LOG"

cd "$RUN_DIR"
CUDA_VISIBLE_DEVICES=6 python3 baize_posttrain_sft_coldstart.py \
  --model-path "$MODEL_600K" \
  --data "$DATA" \
  --output-dir "$OUTDIR" \
  --lr 4e-5 --epochs 1 --batch-size 2 --grad-accum 16 \
  --max-len 2048 --device cuda:0 --save-freq 500 --seed 42 \
  > /tmp/sft_balanced_295k_600k_lr4e5.log 2>&1

echo "[$(date '+%F %T')] lr4e5 SFT DONE: $OUTDIR" >> "$LOG"
