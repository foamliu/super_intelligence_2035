#!/bin/bash
# wait_pid_then_l2.sh — wait for SFT PID to finish, then run L2 six-set eval
# Usage: wait_pid_then_l2.sh <PID> <tag> <model_path>
set -u
PID="$1"
TAG="$2"
MPATH="$3"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
L2DIR="$SCRIPT_DIR/l2_eval_20261216"
export PYTHONPATH="/home/app.e0031982/miniforge3/envs/py310/lib/python3.10/site-packages${PYTHONPATH:+:$PYTHONPATH}"
OUTBASE="$L2DIR/results"
LOG="/tmp/wait_l2_${TAG}.log"

echo "[$(date '+%F %T')] wait_l2: waiting for PID=$PID tag=$TAG model=$MPATH" > "$LOG"

while kill -0 "$PID" 2>/dev/null; do sleep 60; done
echo "[$(date '+%F %T')] PID=$PID done, waiting 30s for ckpt flush" >> "$LOG"
sleep 30

if [ ! -d "$MPATH" ]; then
  echo "[$(date '+%F %T')] ERROR: model dir not found: $MPATH" >> "$LOG"
  echo "[$(date '+%F %T')] ABORT" >> "$LOG"
  exit 1
fi

mkdir -p "$OUTBASE"
L2LOG="$L2DIR/run_l2_${TAG}.log"

declare -A TASKS
TASKS[gsm8k]="baize_l2_hf_gsm8k_direct.py"
TASKS[math]="baize_l2_hf_math_direct.py"
TASKS[humaneval]="baize_l2_hf_humaneval_direct.py"
TASKS[mbpp]="baize_l2_hf_mbpp_direct.py"
TASKS[bbh]="baize_l2_hf_bbh_direct.py"
TASKS[mmlu]="baize_l2_hf_mmlu_direct.py"

PIDS=()
for task in gsm8k math humaneval mbpp bbh mmlu; do
  script="${TASKS[$task]}"
  outdir="$OUTBASE/${TAG}_${task}"
  mkdir -p "$outdir"
  if [ -f "$outdir/results.json" ]; then
    echo "[$(date '+%F %T')] SKIP $TAG $task (already has results.json)" >> "$L2LOG"
    continue
  fi
  echo "[$(date '+%F %T')] START(parallel) $TAG $task" >> "$L2LOG"
  EXTRA_ARGS=""
  if [ "$task" = "bbh" ]; then
    EXTRA_ARGS="--subtasks boolean_expressions"
  fi
  setsid bash -c "CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=4 nice -n 19 python3 '$L2DIR/$script' --model_path '$MPATH' --limit 100 --outdir '$outdir' $EXTRA_ARGS" >> "$L2LOG" 2>&1 < /dev/null &
  PIDS+=($!)
  sleep 2
done

echo "[$(date '+%F %T')] Waiting for ${#PIDS[@]} parallel L2 tasks..." >> "$L2LOG"
for p in "${PIDS[@]}"; do
  wait "$p"
  echo "[$(date '+%F %T')] task PID=$p done rc=$?" >> "$L2LOG"
done

echo "[$(date '+%F %T')] ALL DONE $TAG" >> "$L2LOG"
echo "[$(date '+%F %T')] L2 finished for $TAG" >> "$LOG"
