#!/bin/bash
# run_base_l2_gpu6.sh — run L2 6/6 on 600k and 650k base models on GPU6 (with mamba_ssm)
# Replaces the CPU-only run_base_l2_600k_650k.sh which was too slow (mamba fallback, ~0 results in 1h+)
set -u
RUN_DIR=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
SCRIPT_DIR="$RUN_DIR/l2_eval_20261216/gpu6"
OUTBASE="$RUN_DIR/l2_eval_20261216/results"
LOG=/tmp/run_base_l2_gpu6.log

run_l2_set() {
  local model_path="$1"
  local tag="$2"
  declare -A TASKS
  TASKS[gsm8k]="baize_l2_hf_gsm8k_direct.py"
  TASKS[math]="baize_l2_hf_math_direct.py"
  TASKS[humaneval]="baize_l2_hf_humaneval_direct.py"
  TASKS[mbpp]="baize_l2_hf_mbpp_direct.py"
  TASKS[bbh]="baize_l2_hf_bbh_direct.py"
  TASKS[mmlu]="baize_l2_hf_mmlu_direct.py"
  for task in gsm8k math humaneval mbpp bbh mmlu; do
    local script="${TASKS[$task]}"
    local outdir="$OUTBASE/${tag}_${task}"
    if [ -f "$outdir/results.json" ]; then
      echo "[$(date '+%F %T')] SKIP $tag $task (already done)" >> "$LOG"
      continue
    fi
    mkdir -p "$outdir"
    local extra=()
    if [ "$task" = "bbh" ]; then extra=(--subtasks boolean_expressions); fi
    echo "[$(date '+%F %T')] START $tag $task" >> "$LOG"
    CUDA_VISIBLE_DEVICES=6 python3 "$SCRIPT_DIR/$script" \
      --model_path "$model_path" --limit 100 --outdir "$outdir" "${extra[@]}" >> "$LOG" 2>&1
    echo "[$(date '+%F %T')] DONE  $tag $task rc=$?" >> "$LOG"
  done
  echo "[$(date '+%F %T')] aggregating $tag" >> "$LOG"
  cd "$RUN_DIR" && python3 "$RUN_DIR/l2_eval_20261216/aggregate_l2.py" "$OUTBASE" >> "$LOG" 2>&1
  echo "[$(date '+%F %T')] DONE aggregate $tag" >> "$LOG"
}

echo "[$(date '+%F %T')] === run_base_l2_gpu6 START (GPU6, mamba_ssm enabled) ===" > "$LOG"

# Run 600k base and 650k base sequentially (GPU6 shared, 46GB enough for one 2B model at a time)
run_l2_set "/nas_data/app.e0031982/models/baize2b/hf_iter_600000" "base_600k"
run_l2_set "/nas_data/app.e0031982/models/baize2b/hf_iter_650000" "base_650k"

echo "[$(date '+%F %T')] === run_base_l2_gpu6 ALL DONE ===" >> "$LOG"
