#!/bin/bash
# rerun_l2_2arms.sh — re-run 8 incomplete L2 tasks for grpo_combined_on_balanced + grpo_math_on_balanced
RUN_DIR=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
SCRIPT_DIR="$RUN_DIR/l2_eval_20261216"
OUTBASE="$RUN_DIR/l2_eval_20261216/results"
LOG=/tmp/rerun_l2_2arms.log

echo "[$(date '+%F %T')] starting rerun of 8 L2 tasks" > "$LOG"

declare -A SCRIPTS
SCRIPTS[math]="baize_l2_hf_math_direct.py"
SCRIPTS[bbh]="baize_l2_hf_bbh_direct.py"
SCRIPTS[humaneval]="baize_l2_hf_humaneval_direct.py"
SCRIPTS[mbpp]="baize_l2_hf_mbpp_direct.py"

run_task() {
  local model_path="$1"
  local tag="$2"
  local task="$3"
  local script="${SCRIPTS[$task]}"
  local outdir="$OUTBASE/${tag}_${task}"
  mkdir -p "$outdir"
  local extra=()
  if [ "$task" = "bbh" ]; then
    extra=(--subtasks boolean_expressions)
  fi
  echo "[$(date '+%F %T')] START $tag $task" >> "$LOG"
  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 nice -n 19 python3 "$SCRIPT_DIR/$script" \
    --model_path "$model_path" --limit 100 --outdir "$outdir" "${extra[@]}" \
    >> "/tmp/l2_${tag}_${task}.log" 2>&1
  echo "[$(date '+%F %T')] DONE  $tag $task rc=$?" >> "$LOG"
}

COMBINED_MODEL="$RUN_DIR/rl_baize2b_runs/baize2b_grpo_combined_on_balanced/global_step_200"
MATH_MODEL="$RUN_DIR/rl_baize2b_runs/baize2b_grpo_math_on_balanced/global_step_200"

for task in math bbh humaneval mbpp; do
  run_task "$COMBINED_MODEL" "grpo_combined_on_balanced_200upd" "$task" &
  run_task "$MATH_MODEL" "grpo_math_on_balanced_200upd" "$task" &
done

wait
echo "[$(date '+%F %T')] ALL 8 tasks done" >> "$LOG"
