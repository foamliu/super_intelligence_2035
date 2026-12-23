#!/bin/bash
# distill_cloud_sft_l2.sh — Cloud distillation pipeline (strong model → SFT → L2)
# Replaces MiniCPM5-2B distillation per user令 RUN_ID 368.
# Uses DeepSeek-V4-Pro-Cloud API (no GPU needed for distillation step).
# GPU5: distillation (CPU-only API calls) → SFT BaiZe-2B → L2 six-set eval
set -u
export PYTHONPATH="/home/app.e0031982/miniforge3/envs/py310/lib/python3.10/site-packages${PYTHONPATH:+:$PYTHONPATH}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUN_DIR="$SCRIPT_DIR"
BAIZE_BASE="/nas_data/app.e0031982/models/baize2b/hf_iter_480000"
DISTILL_DATA="$RUN_DIR/sft_distill_glm52.jsonl"
SFT_OUT="$RUN_DIR/rl_baize2b_runs/baize2b_sft_distill_glm52"
GPU_ID="${1:-5}"
LOG="/tmp/distill_cloud_pipeline.log"

echo "[$(date '+%F %T')] === Cloud Distillation Pipeline START (DSV4-Pro → SFT → L2) GPU$GPU_ID ===" > "$LOG"

# Step 1: Cloud distillation (CPU-only, concurrent API calls)
echo "[$(date '+%F %T')] Step 1: Cloud distillation DeepSeek-V4-Pro-Cloud → CoT data" >> "$LOG"
CUDA_VISIBLE_DEVICES="" python3 "$RUN_DIR/distill_cloud_strong.py" \
  --output "$DISTILL_DATA" \
  --max-tokens 1024 \
  --temperature 0.0 \
  --workers 16 \
  --resume \
  >> /tmp/distill_cloud_generate.log 2>&1
DISTILL_RC=$?
echo "[$(date '+%F %T')] Cloud distillation done rc=$DISTILL_RC" >> "$LOG"

if [ ! -f "$DISTILL_DATA" ]; then
  echo "[$(date '+%F %T')] ERROR: no distill data produced" >> "$LOG"
  exit 1
fi
N_SAMPLES=$(wc -l < "$DISTILL_DATA")
echo "[$(date '+%F %T')] Distill data: $N_SAMPLES samples" >> "$LOG"

MIN_DISTILL=5000
if [ "$N_SAMPLES" -lt "$MIN_DISTILL" ]; then
  echo "[$(date '+%F %T')] ERROR: too few samples ($N_SAMPLES < $MIN_DISTILL), not proceeding to SFT" >> "$LOG"
  exit 1
fi

# Step 2: SFT BaiZe-2B with distilled data
echo "[$(date '+%F %T')] Step 2: SFT BaiZe-2B with $N_SAMPLES distilled samples (lr=5e-5, 1 epoch)" >> "$LOG"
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
  >> /tmp/distill_cloud_sft_train.log 2>&1
SFT_RC=$?
echo "[$(date '+%F %T')] SFT done rc=$SFT_RC" >> "$LOG"

if [ ! -d "$SFT_OUT/final" ]; then
  echo "[$(date '+%F %T')] ERROR: SFT final/ not found" >> "$LOG"
  exit 1
fi

# Step 3: L2 six-set eval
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

echo "[$(date '+%F %T')] PIPELINE COMPLETE: cloud-distill→SFT→L2 for $TAG" >> "$LOG"
