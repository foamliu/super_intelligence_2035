#!/bin/bash
# L2 六集对齐：base / SFT / GRPO-G8@200upd / DAPO@200upd 在 GSM8K/MATH/HumanEval/MBPP/BBH/MMLU
# limit=100, CPU-only, nice 19. HF transformers 直跑（llama.cpp 在 .17 无二进制，且 NemotronH SSM 需验证）。
# 每集独立 results.json；跑完写 rl_baize2b_l2_<ckpt>_summary.json 聚合。
set -u
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUN_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
OUTBASE="$RUN_ROOT/l2_eval_20261216/results"
mkdir -p "$OUTBASE"
LOG="$RUN_ROOT/l2_eval_20261216/run_l2_sixset.log"

MODELS=(
  "base|/nas_data/app.e0031982/models/baize2b/hf_iter_480000"
  "sft_coldstart_final|/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/rl_baize2b_runs/baize2b_sft_coldstart/final"
  "grpo_g8_200upd|/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/rl_baize2b_runs/baize2b_grpo_g8_medium/global_step_200"
  "dapo_200upd|/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/rl_baize2b_runs/baize2b_dapo_200upd_medium/global_step_200"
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
  for task in gsm8k math humaneval mbpp bbh mmlu; do
    run_one "$tag" "$mpath" "$task"
  done
done

echo "[$(date '+%F %T')] ALL DONE" >> "$LOG"
