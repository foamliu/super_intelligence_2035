#!/bin/bash
# run_step6000_l2_gpu6.sh — run L2 6/6 for 2ep and hlr7 step6000 ckpts on GPU6
# Waits for step5000 watcher (PID 285163) to finish, then waits for step6000 ckpts.
set -u
RUN_DIR=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
SCRIPT_DIR="$RUN_DIR/l2_eval_20261216/gpu6"
OUTBASE="$RUN_DIR/l2_eval_20261216/results"
LOG=/tmp/run_step6000_l2_gpu6.log

declare -A TASKS
TASKS[gsm8k]="baize_l2_hf_gsm8k_direct.py"
TASKS[math]="baize_l2_hf_math_direct.py"
TASKS[humaneval]="baize_l2_hf_humaneval_direct.py"
TASKS[mbpp]="baize_l2_hf_mbpp_direct.py"
TASKS[bbh]="baize_l2_hf_bbh_direct.py"
TASKS[mmlu]="baize_l2_hf_mmlu_direct.py"

run_l2_set() {
  local model_path="$1"
  local tag="$2"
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
  cd "$RUN_DIR" && python3 "$RUN_DIR/l2_eval_20261216/aggregate_l2.py" "$OUTBASE" >> "$LOG" 2>&1
  echo "[$(date '+%F %T')] DONE aggregate $tag" >> "$LOG"
}

echo "[$(date '+%F %T')] === step6000 L2 GPU6 WAITING for step5000 watcher (PID 285163) ===" > "$LOG"

while kill -0 285163 2>/dev/null; do
  sleep 60
done
echo "[$(date '+%F %T')] === step5000 watcher done ===" >> "$LOG"

while [ ! -d "$RUN_DIR/rl_baize2b_runs/baize2b_sft_balanced_295k_600k_2ep/global_step_6000" ]; do
  echo "[$(date '+%F %T')] waiting for 2ep step6000 ckpt..." >> "$LOG"
  sleep 120
done
while [ ! -d "$RUN_DIR/rl_baize2b_runs/baize2b_sft_balanced_295k_600k_hlr7/global_step_6000" ]; do
  echo "[$(date '+%F %T')] waiting for hlr7 step6000 ckpt..." >> "$LOG"
  sleep 120
done
echo "[$(date '+%F %T')] === step6000 ckpts ready, L2 GPU6 START ===" >> "$LOG"

run_l2_set "$RUN_DIR/rl_baize2b_runs/baize2b_sft_balanced_295k_600k_2ep/global_step_6000" "balanced_295k_600k_2ep_step6000"

run_l2_set "$RUN_DIR/rl_baize2b_runs/baize2b_sft_balanced_295k_600k_hlr7/global_step_6000" "balanced_295k_600k_hlr7_step6000"

echo "[$(date '+%F %T')] === step6000 L2 GPU6 ALL DONE ===" >> "$LOG"
