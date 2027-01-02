#!/bin/bash
# wait_3sft_then_l2_v3.sh — wait for 3 current SFT PIDs (2ep/lr4e5/numina), run L2 six-set eval for each as it completes
# Created 2027-01-03 02:0x by posttrain wake3978
set -u
RUN_DIR=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
SCRIPT_DIR="$RUN_DIR/l2_eval_20261216"
OUTBASE="$RUN_DIR/l2_eval_20261216/results"
LOG=/tmp/wait_3sft_then_l2_v3.log
mkdir -p "$OUTBASE"

declare -A PIDMAP TAGMAP DIRMAP
PIDMAP[balanced_295k_600k_2ep]=3840135
PIDMAP[balanced_295k_600k_lr4e5]=751293
PIDMAP[numina150k_oh50k_600k]=1092231
TAGMAP[balanced_295k_600k_2ep]="sft_balanced_295k_600k_2ep_final"
TAGMAP[balanced_295k_600k_lr4e5]="sft_balanced_295k_600k_lr4e5_final"
TAGMAP[numina150k_oh50k_600k]="sft_numina150k_oh50k_600k_final"
DIRMAP[balanced_295k_600k_2ep]="rl_baize2b_runs/baize2b_sft_balanced_295k_600k_2ep"
DIRMAP[balanced_295k_600k_lr4e5]="rl_baize2b_runs/baize2b_sft_balanced_295k_600k_lr4e5"
DIRMAP[numina150k_oh50k_600k]="rl_baize2b_runs/baize2b_sft_numina150k_oh50k_600k"

run_l2_for() {
  local key="$1"
  local tag="${TAGMAP[$key]}"
  local rundir="$RUN_DIR/${DIRMAP[$key]}"
  local model_path="$rundir/final"
  if [ ! -d "$model_path" ]; then
    model_path=$(ls -d "$rundir/global_step_"* 2>/dev/null | sort -t_ -k3 -n | tail -1)
    if [ -z "$model_path" ]; then
      echo "[$(date '+%F %T')] FATAL: no checkpoint in $rundir, skip $tag" >> "$LOG"
      return
    fi
    tag="${tag%_final}_$(basename $model_path | sed 's/global_step_//')"
  fi
  echo "[$(date '+%F %T')] START L2 for $tag ($model_path)" >> "$LOG"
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
    CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 nice -n 19 python3 "$SCRIPT_DIR/$script" \
      --model_path "$model_path" --limit 100 --outdir "$outdir" "${extra[@]}" >> "$LOG" 2>&1
    echo "[$(date '+%F %T')] DONE  $tag $task rc=$?" >> "$LOG"
  done
  echo "[$(date '+%F %T')] aggregating $tag" >> "$LOG"
  cd "$RUN_DIR" && python3 "$SCRIPT_DIR/aggregate_l2.py" --results-dir "$OUTBASE" --tag "$tag" >> "$LOG" 2>&1
  echo "[$(date '+%F %T')] DONE aggregate $tag" >> "$LOG"
}

echo "[$(date '+%F %T')] === wait_3sft_then_l2_v3 START ===" > "$LOG"
for key in "${!PIDMAP[@]}"; do
  echo "[$(date '+%F %T')] watching $key PID=${PIDMAP[$key]}" >> "$LOG"
done

for key in "${!PIDMAP[@]}"; do
  pid="${PIDMAP[$key]}"
  (
    while kill -0 "$pid" 2>/dev/null; do sleep 120; done
    echo "[$(date '+%F %T')] SFT done: $key (PID=$pid)" >> "$LOG"
    sleep 30
    run_l2_for "$key"
  ) &
done
wait
echo "[$(date '+%F %T')] === ALL 3 SFT L2 DONE ===" >> "$LOG"
