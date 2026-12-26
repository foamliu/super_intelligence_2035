#!/bin/bash
# wait_grpo_gsm8k_math_then_l2.sh — wait for GRPO-G8 GSM8K+MATH 400upd, then run L2 six-set eval
GRPO_PID=$1
LOG=/tmp/wait_grpo_gsm8k_math_then_l2.log
RUN_DIR=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
MODEL_PATH="$RUN_DIR/rl_baize2b_runs/baize2b_grpo_g8_on_sft_gsm8k_math_400upd/global_step_400"
TAG="grpo_gsm8k_math_400upd"

echo "[$(date '+%F %T')] wait_l2: waiting for GRPO-G8 GSM8K+MATH PID=$GRPO_PID" > "$LOG"

while kill -0 "$GRPO_PID" 2>/dev/null; do sleep 60; done
echo "[$(date '+%F %T')] GRPO PID done" >> "$LOG"

sleep 30

if [ ! -d "$MODEL_PATH" ]; then
  echo "[$(date '+%F %T')] ERROR: $MODEL_PATH not found, trying alternatives" >> "$LOG"
  LAST_CKPT=$(ls -d "$RUN_DIR/rl_baize2b_runs/baize2b_grpo_g8_on_sft_gsm8k_math_400upd/global_step_"* 2>/dev/null | sort -t_ -k3 -n | tail -1)
  if [ -n "$LAST_CKPT" ]; then
    MODEL_PATH="$LAST_CKPT"
    TAG="grpo_gsm8k_math_$(basename $LAST_CKPT | sed 's/global_step_//')upd"
  else
    echo "[$(date '+%F %T')] FATAL: no checkpoint found, aborting L2 eval" >> "$LOG"
    exit 1
  fi
fi

echo "[$(date '+%F %T')] launching L2 six-set eval on $TAG ($MODEL_PATH)" >> "$LOG"

SCRIPT_DIR="$RUN_DIR/l2_eval_20261216"
OUTBASE="$RUN_DIR/l2_eval_20261216/results"
mkdir -p "$OUTBASE"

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
  mkdir -p "$outdir"
  extra=()
  if [ "$task" = "bbh" ]; then
    extra=(--subtasks boolean_expressions)
  fi
  echo "[$(date '+%F %T')] START $TAG $task" >> "$LOG"
  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 nice -n 19 python3 "$SCRIPT_DIR/$script" \
    --model_path "$MODEL_PATH" --limit 100 --outdir "$outdir" "${extra[@]}" >> "$LOG" 2>&1
  echo "[$(date '+%F %T')] DONE  $TAG $task rc=$?" >> "$LOG"
done

echo "[$(date '+%F %T')] ALL DONE — aggregating" >> "$LOG"
cd "$RUN_DIR"
python3 "$SCRIPT_DIR/aggregate_l2.py" --results-dir "$OUTBASE" --tag "$TAG" >> "$LOG" 2>&1
echo "[$(date '+%F %T')] aggregation done" >> "$LOG"
