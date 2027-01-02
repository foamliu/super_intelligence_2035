#!/bin/bash
# L2 eval for balanced_295k_600k_lr4e5 step1500 on GPU5
set -u
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/gpu5"
RUN_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUTBASE="$RUN_ROOT/l2_eval_20261216/results"
mkdir -p "$OUTBASE"
LOG="$RUN_ROOT/l2_eval_20261216/run_l2_lr4e5_step1500_gpu5.log"

MODEL_PATH="$RUN_ROOT/rl_baize2b_runs/baize2b_sft_balanced_295k_600k_lr4e5/global_step_1500"
TAG="balanced_295k_600k_lr4e5_step1500"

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
  if [ -f "$outdir/results.json" ]; then
    echo "[$(date '+%F %T')] SKIP $TAG $task (done)" >> "$LOG"
    continue
  fi
  echo "[$(date '+%F %T')] START $TAG $task" >> "$LOG"
  extra=()
  if [ "$task" = "bbh" ]; then
    extra=(--subtasks boolean_expressions)
  fi
  OMP_NUM_THREADS=4 python3 "$SCRIPT_DIR/$script" \
    --model_path "$MODEL_PATH" --limit 100 --outdir "$outdir" "${extra[@]}" >> "$LOG" 2>&1
  echo "[$(date '+%F %T')] DONE  $TAG $task rc=$?" >> "$LOG"
done
echo "[$(date '+%F %T')] ALL DONE" >> "$LOG"
