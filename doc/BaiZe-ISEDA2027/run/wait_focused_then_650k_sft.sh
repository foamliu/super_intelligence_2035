#!/bin/bash
# wait_focused_then_650k_sft.sh — wait for focused_150k SFT (PID 1845519) to finish,
# then launch balanced_295k SFT on 650k base on GPU4, then run L2 6/6.
set -u
RUN_DIR=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
SCRIPT_DIR="$RUN_DIR/l2_eval_20261216"
OUTBASE="$RUN_DIR/l2_eval_20261216/results"
LOG=/tmp/wait_focused_then_650k_sft.log
FOCUSED_PID=1845519

echo "[$(date '+%F %T')] === wait_focused_then_650k_sft START ===" > "$LOG"
echo "[$(date '+%F %T')] waiting for focused_150k SFT PID=$FOCUSED_PID to finish" >> "$LOG"

while kill -0 $FOCUSED_PID 2>/dev/null; do
  sleep 120
done
echo "[$(date '+%F %T')] focused_150k SFT done, GPU4 free" >> "$LOG"
sleep 30

# Launch balanced_295k SFT on 650k base
SFT_OUTDIR="$RUN_DIR/rl_baize2b_runs/baize2b_sft_balanced_295k_650k"
SFT_LOG=/tmp/sft_balanced_295k_650k.log
echo "[$(date '+%F %T')] launching balanced_295k SFT on 650k base, GPU4" >> "$LOG"

cd "$RUN_DIR"
CUDA_VISIBLE_DEVICES=4 python3 baize_posttrain_sft_coldstart.py \
  --model-path /nas_data/app.e0031982/models/baize2b/hf_iter_650000 \
  --data sft_balanced_295k.jsonl \
  --output-dir "$SFT_OUTDIR" \
  --lr 5e-5 --epochs 1 --batch-size 2 --grad-accum 16 --max-len 2048 \
  --device cuda:0 --seed 42 --save-freq 500 > "$SFT_LOG" 2>&1 &
SFT_PID=$!
echo "[$(date '+%F %T')] 650k SFT started PID=$SFT_PID" >> "$LOG"

# Wait for SFT to finish
while kill -0 $SFT_PID 2>/dev/null; do
  sleep 120
done
echo "[$(date '+%F %T')] 650k SFT done, starting L2 6/6" >> "$LOG"
sleep 30

# Run L2 6/6 on final ckpt
MODEL_PATH="$SFT_OUTDIR/final"
TAG="sft_balanced_295k_650k_final"

if [ ! -d "$MODEL_PATH" ]; then
  echo "[$(date '+%F %T')] ERROR: final ckpt not found at $MODEL_PATH" >> "$LOG"
  # Try last global_step
  LAST_STEP=$(ls -d "$SFT_OUTDIR"/global_step_* 2>/dev/null | sort -t_ -k3 -n | tail -1)
  if [ -n "$LAST_STEP" ]; then
    MODEL_PATH="$LAST_STEP"
    TAG="sft_balanced_295k_650k_$(basename $LAST_STEP)"
    echo "[$(date '+%F %T')] fallback to $MODEL_PATH tag=$TAG" >> "$LOG"
  else
    echo "[$(date '+%F %T')] FATAL: no ckpt found, aborting L2" >> "$LOG"
    exit 1
  fi
fi

declare -A TASKS
TASKS[gsm8k]="baize_l2_hf_gsm8k_direct.py"
TASKS[math]="baize_l2_hf_math_direct.py"
TASKS[humaneval]="baize_l2_hf_humaneval_direct.py"
TASKS[mbpp]="baize_l2_hf_mbpp_direct.py"
TASKS[bbh]="baize_l2_hf_bbh_direct.py"
TASKS[mmlu]="baize_l2_hf_mmlu_direct.py"

for task in gsm8k math humaneval mbpp bbh mmlu; do
  script="${TASKS[$task]}"
  outdir="$OUTBASE/${TAG}_${task}"
  if [ -f "$outdir/results.json" ]; then
    echo "[$(date '+%F %T')] SKIP $TAG $task (already done)" >> "$LOG"
    continue
  fi
  mkdir -p "$outdir"
  extra=()
  if [ "$task" = "bbh" ]; then extra=(--subtasks boolean_expressions); fi
  echo "[$(date '+%F %T')] START $TAG $task" >> "$LOG"
  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 nice -n 19 python3 "$SCRIPT_DIR/$script" \
    --model_path "$MODEL_PATH" --limit 100 --outdir "$outdir" "${extra[@]}" >> "$LOG" 2>&1
  echo "[$(date '+%F %T')] DONE $TAG $task rc=$?" >> "$LOG"
done

echo "[$(date '+%F %T')] aggregating $TAG" >> "$LOG"
cd "$RUN_DIR" && python3 "$SCRIPT_DIR/aggregate_l2.py" "$OUTBASE" >> "$LOG" 2>&1
echo "[$(date '+%F %T')] DONE aggregate $TAG" >> "$LOG"
echo "[$(date '+%F %T')] === wait_focused_then_650k_sft END ===" >> "$LOG"
