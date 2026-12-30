#!/bin/bash
# Run remaining L2 evals for metamath_394k_step2000 on GPU6
# Already done: gsm8k=35%, math=10%. Need: humaneval(redo), mbpp, bbh, mmlu
set -u
RUN_DIR=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
SCRIPT_DIR="$RUN_DIR/l2_eval_20261216/gpu6"
OUTBASE="$RUN_DIR/l2_eval_20261216/results"
LOG=/tmp/run_metamath_step2000_l2_gpu6.log
MODEL_PATH="$RUN_DIR/rl_baize2b_runs/baize2b_sft_metamath_394k_600k/global_step_2000"
TAG="sft_metamath_394k_600k_step2000"

declare -A TASKS
TASKS[humaneval]="baize_l2_hf_humaneval_direct.py"
TASKS[mbpp]="baize_l2_hf_mbpp_direct.py"
TASKS[bbh]="baize_l2_hf_bbh_direct.py"
TASKS[mmlu]="baize_l2_hf_mmlu_direct.py"

echo "[$(date '+%F %T')] === metamath_step2000 L2 remaining (GPU6) START ===" > "$LOG"

for task in humaneval mbpp bbh mmlu; do
  script="${TASKS[$task]}"
  outdir="$OUTBASE/${TAG}_${task}"
  if [ -f "$outdir/results.json" ]; then
    echo "[$(date '+%F %T')] SKIP $task (exists)" >> "$LOG"
    continue
  fi
  mkdir -p "$outdir"
  extra=()
  if [ "$task" = "bbh" ]; then extra=(--subtasks boolean_expressions); fi
  echo "[$(date '+%F %T')] START $task" >> "$LOG"
  CUDA_VISIBLE_DEVICES=6 python3 "$SCRIPT_DIR/$script" \
    --model_path "$MODEL_PATH" --limit 100 --outdir "$outdir" "${extra[@]}" >> "$LOG" 2>&1
  echo "[$(date '+%F %T')] DONE $task rc=$?" >> "$LOG"
done

cd "$RUN_DIR" && python3 "$RUN_DIR/l2_eval_20261216/aggregate_l2.py" "$OUTBASE" >> "$LOG" 2>&1
echo "[$(date '+%F %T')] === ALL DONE ===" >> "$LOG"
