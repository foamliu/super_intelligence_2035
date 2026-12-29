#!/bin/bash
# wait_l2_remaining_v3.sh — wait for 2 running gsm8k evals + 2 running SFTs, run remaining L2 sets
set -u
RUN_DIR=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
SCRIPT_DIR="$RUN_DIR/l2_eval_20261216"
OUTBASE="$RUN_DIR/l2_eval_20261216/results"
LOG=/tmp/wait_l2_remaining_v3.log
mkdir -p "$OUTBASE"

run_l2_set() {
  local model_path="$1"
  local tag="$2"
  local skip_gsm8k="${3:-no}"
  declare -A TASKS
  TASKS[gsm8k]="baize_l2_hf_gsm8k_direct.py"
  TASKS[math]="baize_l2_hf_math_direct.py"
  TASKS[humaneval]="baize_l2_hf_humaneval_direct.py"
  TASKS[mbpp]="baize_l2_hf_mbpp_direct.py"
  TASKS[bbh]="baize_l2_hf_bbh_direct.py"
  TASKS[mmlu]="baize_l2_hf_mmlu_direct.py"
  for task in gsm8k math humaneval mbpp bbh mmlu; do
    if [ "$skip_gsm8k" = "yes" ] && [ "$task" = "gsm8k" ]; then
      echo "[$(date '+%F %T')] SKIP $tag $task (already running)" >> "$LOG"
      continue
    fi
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
    CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 nice -n 19 python3 "$SCRIPT_DIR/$script" \
      --model_path "$model_path" --limit 100 --outdir "$outdir" "${extra[@]}" >> "$LOG" 2>&1
    echo "[$(date '+%F %T')] DONE  $tag $task rc=$?" >> "$LOG"
  done
  echo "[$(date '+%F %T')] aggregating $tag" >> "$LOG"
  cd "$RUN_DIR" && python3 "$SCRIPT_DIR/aggregate_l2.py" --results-dir "$OUTBASE" --tag "$tag" >> "$LOG" 2>&1
  echo "[$(date '+%F %T')] DONE aggregate $tag" >> "$LOG"
}

echo "[$(date '+%F %T')] === wait_l2_remaining_v3 START ===" > "$LOG"
echo "[$(date '+%F %T')] watching math_heavy gsm8k PID=1439143" >> "$LOG"
echo "[$(date '+%F %T')] watching metamath_200k_oh gsm8k PID=1485216" >> "$LOG"
echo "[$(date '+%F %T')] watching metamath_394k SFT PID=744405" >> "$LOG"
echo "[$(date '+%F %T')] watching focused_150k SFT PID=1489653" >> "$LOG"

(
  while kill -0 1439143 2>/dev/null; do sleep 60; done
  echo "[$(date '+%F %T')] math_heavy gsm8k done, starting remaining 5 sets" >> "$LOG"
  sleep 10
  run_l2_set "rl_baize2b_runs/baize2b_sft_math_heavy_300k_600k/final" "sft_math_heavy_300k_600k_final" "yes"
) &

(
  while kill -0 1485216 2>/dev/null; do sleep 60; done
  echo "[$(date '+%F %T')] metamath_200k_oh gsm8k done, starting remaining 5 sets" >> "$LOG"
  sleep 10
  run_l2_set "rl_baize2b_runs/baize2b_sft_metamath_200k_openhermes_50k_600k/final" "sft_metamath_200k_oh_600k_final" "yes"
) &

(
  while kill -0 744405 2>/dev/null; do sleep 120; done
  echo "[$(date '+%F %T')] metamath_394k SFT done, starting L2 6 sets" >> "$LOG"
  sleep 30
  run_l2_set "rl_baize2b_runs/baize2b_sft_metamath_394k_600k/final" "sft_metamath_394k_600k_final"
) &

(
  while kill -0 1489653 2>/dev/null; do sleep 120; done
  echo "[$(date '+%F %T')] focused_150k SFT done, starting L2 6 sets" >> "$LOG"
  sleep 30
  run_l2_set "rl_baize2b_runs/baize2b_sft_focused_150k_600k/final" "sft_focused_150k_600k_final"
) &

wait
echo "[$(date '+%F %T')] === ALL L2 REMAINING DONE ===" >> "$LOG"
