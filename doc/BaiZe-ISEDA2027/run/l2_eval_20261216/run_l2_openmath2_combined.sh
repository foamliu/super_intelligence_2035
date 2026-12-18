#!/bin/bash
# L2 六集对齐（改选更张 · 新 ckpt）：OpenMath2 SFT / combined_math SFT
# limit=100, CPU-only, nice 19, HF transformers 直跑。与 run_l2_sixset.sh 同口径。
set -u
export PATH="/nas_data/app.e0031982/miniforge3/envs/py310/bin:$PATH"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUN_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
OUTBASE="$RUN_ROOT/l2_eval_20261216/results"
mkdir -p "$OUTBASE"
LOG="$RUN_ROOT/l2_eval_20261216/run_l2_openmath2_combined.log"

MODELS=(
  "sft_openmath2_final|$RUN_ROOT/rl_baize2b_runs/baize2b_sft_openmath2/final"
  "sft_combined_math_final|$RUN_ROOT/rl_baize2b_runs/baize2b_sft_combined_math/final"
)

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
  mkdir -p "$outdir"
  echo "[$(date '+%F %T')] START $tag $task" >> "$LOG"
  local extra=()
  if [ "$task" = "bbh" ]; then
    extra=(--subtasks boolean_expressions)
  fi
  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 nice -n 19 python3 "$SCRIPT_DIR/$script" \
    --model_path "$mpath" --limit 100 --outdir "$outdir" "${extra[@]}" >> "$LOG" 2>&1
  echo "[$(date '+%F %T')] DONE  $tag $task rc=$?" >> "$LOG"
}

for entry in "${MODELS[@]}"; do
  tag="${entry%%|*}"; mpath="${entry#*|}"
  if [ ! -d "$mpath" ]; then
    echo "[$(date '+%F %T')] SKIP $tag (model dir not ready: $mpath)" >> "$LOG"
    continue
  fi
  for task in gsm8k math humaneval mbpp bbh mmlu; do
    outdir="$OUTBASE/${tag}_${task}"
    if [ -f "$outdir/results.json" ]; then
      echo "[$(date '+%F %T')] SKIP $tag $task (results.json exists)" >> "$LOG"
      continue
    fi
    run_one "$tag" "$mpath" "$task"
  done
done

echo "[$(date '+%F %T')] ALL DONE" >> "$LOG"
