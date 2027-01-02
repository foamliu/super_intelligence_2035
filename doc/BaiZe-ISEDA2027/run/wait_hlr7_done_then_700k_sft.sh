#!/bin/bash
# wait_hlr7_done_then_700k_sft.sh
# Waits for hlr7 SFT (PID3840136) to finish, then:
# 1. If 700k ckpt available → start balanced_295k SFT on 700k on GPU5
# 2. If not → wait up to 6h checking every 10min for 700k; if still not, start on 600k with lr=3e-5
# Also: after hlr7 done, run hlr7 final L2 eval on GPU6 (after step6000 watcher PID413725 finishes)
set -u

RUN_DIR=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
HLR7_PID=3840136
STEP6000_WATCHER=413725
MODEL_700K=/nas_data/app.e0031982/models/baize2b/hf_iter_700000
MODEL_600K=/nas_data/app.e0031982/models/baize2b/hf_iter_600000
DATA="$RUN_DIR/sft_balanced_295k.jsonl"
LOG=/tmp/wait_hlr7_done.log

echo "[$(date '+%F %T')] Waiting for hlr7 SFT (PID $HLR7_PID) to finish..." > "$LOG"
while kill -0 "$HLR7_PID" 2>/dev/null; do
  sleep 60
done
echo "[$(date '+%F %T')] hlr7 SFT DONE. GPU5 free." >> "$LOG"
sleep 10

# Run hlr7 final L2 eval on GPU6 (after step6000 watcher finishes)
(
  echo "[$(date '+%F %T')] Waiting for step6000 watcher (PID $STEP6000_WATCHER) to finish before hlr7 final eval..." >> "$LOG"
  while kill -0 "$STEP6000_WATCHER" 2>/dev/null; do
    sleep 60
  done
  echo "[$(date '+%F %T')] step6000 watcher done. Starting hlr7 final L2 eval on GPU6." >> "$LOG"
  HLR7_FINAL="$RUN_DIR/rl_baize2b_runs/baize2b_sft_balanced_295k_600k_hlr7/final"
  if [ -d "$HLR7_FINAL" ]; then
    SCRIPT_DIR="$RUN_DIR/l2_eval_20261216/gpu6"
    OUTBASE="$RUN_DIR/l2_eval_20261216/results"
    for task in gsm8k math humaneval mbpp bbh mmlu; do
      outdir="$OUTBASE/balanced_295k_600k_hlr7_final_${task}"
      if [ -f "$outdir/results.json" ]; then
        echo "[$(date '+%F %T')] SKIP hlr7_final $task (done)" >> "$LOG"
        continue
      fi
      mkdir -p "$outdir"
      EXTRA=""
      if [ "$task" = "bbh" ]; then EXTRA="--subtasks boolean_expressions"; fi
      echo "[$(date '+%F %T')] START hlr7_final $task" >> "$LOG"
      CUDA_VISIBLE_DEVICES=6 python3 "$SCRIPT_DIR/baize_l2_hf_${task}_direct.py" \
        --model_path "$HLR7_FINAL" --limit 100 --outdir "$outdir" $EXTRA >> "$LOG" 2>&1
      echo "[$(date '+%F %T')] DONE hlr7_final $task" >> "$LOG"
    done
    cd "$RUN_DIR" && python3 "$RUN_DIR/l2_eval_20261216/aggregate_l2.py" "$OUTBASE" >> "$LOG" 2>&1
    echo "[$(date '+%F %T')] hlr7 final L2 eval + aggregate DONE" >> "$LOG"
  else
    echo "[$(date '+%F %T')] ERROR: hlr7 final dir not found at $HLR7_FINAL" >> "$LOG"
  fi
) &

# Check for 700k ckpt
echo "[$(date '+%F %T')] Checking for 700k ckpt..." >> "$LOG"
WAIT_COUNT=0
MAX_WAIT=36  # 6 hours * 6 checks/hour
while [ ! -d "$MODEL_700K" ] && [ "$WAIT_COUNT" -lt "$MAX_WAIT" ]; do
  echo "[$(date '+%F %T')] 700k not yet (check $WAIT_COUNT/$MAX_WAIT). Waiting 10min..." >> "$LOG"
  sleep 600
  WAIT_COUNT=$((WAIT_COUNT + 1))
done

if [ -d "$MODEL_700K" ]; then
  MODEL_PATH="$MODEL_700K"
  OUTDIR="$RUN_DIR/rl_baize2b_runs/baize2b_sft_balanced_295k_700k"
  echo "[$(date '+%F %T')] 700k ckpt FOUND! Starting SFT on 700k base." >> "$LOG"
else
  MODEL_PATH="$MODEL_600K"
  OUTDIR="$RUN_DIR/rl_baize2b_runs/baize2b_sft_balanced_295k_600k_lr3e5"
  echo "[$(date '+%F %T')] 700k NOT found after 6h. Fallback: 600k with lr=3e-5." >> "$LOG"
fi

cd "$RUN_DIR"
CUDA_VISIBLE_DEVICES=5 python3 baize_posttrain_sft_coldstart.py \
  --model-path "$MODEL_PATH" \
  --data "$DATA" \
  --output-dir "$OUTDIR" \
  --lr 3e-5 --epochs 1 --batch-size 2 --grad-accum 16 \
  --max-len 2048 --device cuda:0 --save-freq 500 --seed 42 \
  > /tmp/sft_${OUTDIR##*/}.log 2>&1

echo "[$(date '+%F %T')] SFT DONE: $OUTDIR" >> "$LOG"
