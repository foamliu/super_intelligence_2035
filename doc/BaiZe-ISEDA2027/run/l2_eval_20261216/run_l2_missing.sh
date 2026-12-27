#!/bin/bash
# Run missing L2 evals for 3 completed SFT models (CPU-only, nice 19)
set -u
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUN_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
OUTBASE="$RUN_ROOT/l2_eval_20261216/results"
LOG="$RUN_ROOT/l2_eval_20261216/run_l2_missing.log"

declare -A TASKS
TASKS[gsm8k]="baize_l2_hf_gsm8k_direct.py"
TASKS[math]="baize_l2_hf_math_direct.py"
TASKS[humaneval]="baize_l2_hf_humaneval_direct.py"
TASKS[mbpp]="baize_l2_hf_mbpp_direct.py"
TASKS[bbh]="baize_l2_hf_bbh_direct.py"
TASKS[mmlu]="baize_l2_hf_mmlu_direct.py"

run_one() {
  local tag="$1" mpath="$2" task="$3"
  local script="${TASKS[$task]}"
  local outdir="$OUTBASE/${tag}_${task}"
  if [ -f "$outdir/results.json" ]; then
    echo "[$(date '+%F %T')] SKIP $tag $task (already has results.json)" >> "$LOG"
    return 0
  fi
  mkdir -p "$outdir"
  echo "[$(date '+%F %T')] START $tag $task" >> "$LOG"
  local extra=()
  if [ "$task" = "bbh" ]; then
    extra=(--subtasks boolean_expressions)
  fi
  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 nice -n 19 python3 "$RUN_ROOT/$script" \
    --model_path "$mpath" --limit 100 --outdir "$outdir" "${extra[@]}" >> "$LOG" 2>&1
  echo "[$(date '+%F %T')] DONE  $tag $task rc=$?" >> "$LOG"
}

# metamath_50k_600k: has gsm8k=44%, needs math/humaneval/mbpp/bbh/mmlu
MM_PATH="$RUN_ROOT/rl_baize2b_runs/baize2b_sft_metamath_50k_600k/final"
for task in math humaneval mbpp bbh mmlu; do
  run_one "sft_metamath_50k_600k" "$MM_PATH" "$task"
done

# openhermes_50k_600k: needs all 6
OH_PATH="$RUN_ROOT/rl_baize2b_runs/baize2b_sft_openhermes_50k_600k/final"
for task in gsm8k math humaneval mbpp bbh mmlu; do
  run_one "sft_openhermes_50k_600k" "$OH_PATH" "$task"
done

# openmath2_50k: has gsm8k/math/humaneval/mbpp, needs bbh/mmlu
OM_PATH="$RUN_ROOT/rl_baize2b_runs/baize2b_sft_openmath2_50k/final"
for task in bbh mmlu; do
  run_one "sft_openmath2_50k" "$OM_PATH" "$task"
done

echo "[$(date '+%F %T')] ALL MISSING L2 EVALS DONE" >> "$LOG"
