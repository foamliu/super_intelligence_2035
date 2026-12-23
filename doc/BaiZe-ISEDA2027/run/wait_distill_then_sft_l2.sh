#!/bin/bash
# wait_distill_then_sft_l2.sh — Wait for GLM-5.2 distillation to finish, then SFT→L2
set -u
export PYTHONPATH="/home/app.e0031982/miniforge3/envs/py310/lib/python3.10/site-packages${PYTHONPATH:+:$PYTHONPATH}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUN_DIR="$SCRIPT_DIR"
DISTILL_DATA="$RUN_DIR/sft_distill_glm52.jsonl"
SFT_OUT="$RUN_DIR/rl_baize2b_runs/baize2b_sft_distill_glm52"
GPU_ID="${1:-5}"
LOG="/tmp/distill_glm52_pipeline.log"

echo "[$(date '+%F %T')] === Wait for GLM-5.2 distillation → SFT → L2 (GPU$GPU_ID) ===" > "$LOG"

# Wait for distillation process to finish
echo "[$(date '+%F %T')] Waiting for distill_cloud_strong.py to finish..." >> "$LOG"
while pgrep -f distill_cloud_strong.py >/dev/null 2>&1; do
  N=$(wc -l < "$DISTILL_DATA" 2>/dev/null || echo 0)
  echo "[$(date '+%F %T')] distillation still running, $N samples so far..." >> "$LOG"
  sleep 120
done

N_SAMPLES=$(wc -l < "$DISTILL_DATA" 2>/dev/null || echo 0)
echo "[$(date '+%F %T')] Distillation finished: $N_SAMPLES samples" >> "$LOG"

MIN_DISTILL=5000
if [ "$N_SAMPLES" -lt "$MIN_DISTILL" ]; then
  echo "[$(date '+%F %T')] ERROR: too few samples ($N_SAMPLES < $MIN_DISTILL)" >> "$LOG"
  exit 1
fi

# SFT BaiZe-2B
echo "[$(date '+%F %T')] Step 2: SFT BaiZe-2B (lr=5e-5, 1 epoch)" >> "$LOG"
mkdir -p "$SFT_OUT"
CUDA_VISIBLE_DEVICES="$GPU_ID" python3 "$RUN_DIR/baize_posttrain_sft_coldstart.py" \
  --data "$DISTILL_DATA" \
  --output-dir "$SFT_OUT" \
  --epochs 1 \
  --batch-size 4 \
  --grad-accum 8 \
  --lr 5e-5 \
  --max-len 2048 \
  --device cuda:0 \
  --seed 42 \
  >> /tmp/distill_glm52_sft.log 2>&1
SFT_RC=$?
echo "[$(date '+%F %T')] SFT done rc=$SFT_RC" >> "$LOG"

if [ ! -d "$SFT_OUT/final" ]; then
  echo "[$(date '+%F %T')] ERROR: SFT final/ not found" >> "$LOG"
  exit 1
fi

# L2 six-set eval
echo "[$(date '+%F %T')] Step 3: L2 six-set eval" >> "$LOG"
L2DIR="$RUN_DIR/l2_eval_20261216"
OUTBASE="$L2DIR/results"
TAG="sft_distill_glm52_final"
MPATH="$SFT_OUT/final"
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
    echo "[$(date '+%F %T')] SKIP $TAG $task (already done)" >> "$L2LOG"
    continue
  fi
  extra=()
  if [ "$task" = "bbh" ]; then
    extra=(--subtasks boolean_expressions)
  fi
  echo "[$(date '+%F %T')] START $TAG $task" >> "$L2LOG"
  setsid bash -c "export PYTHONPATH=/home/app.e0031982/miniforge3/envs/py310/lib/python3.10/site-packages; CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=4 nice -n 19 python3 '$L2DIR/$script' --model_path '$MPATH' --limit 100 --outdir '$outdir' ${extra[@]:-}" >> "$L2LOG" 2>&1 < /dev/null &
  PIDS+=($!)
  sleep 2
done

echo "[$(date '+%F %T')] Waiting for ${#PIDS[@]} L2 tasks..." >> "$L2LOG"
for p in "${PIDS[@]}"; do
  wait "$p"
  echo "[$(date '+%F %T')] task PID=$p done rc=$?" >> "$L2LOG"
done

echo "[$(date '+%F %T')] PIPELINE COMPLETE: GLM-5.2-distill→SFT→L2 for $TAG" >> "$LOG"
