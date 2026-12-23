#!/bin/bash
# wait_ck23_then_sft_570k_balanced.sh
# Waits for ck23 (PID 4152469) to finish → GPU6 free
# → SFT on ckpt 570000 + balanced_295k (lr=5e-5, 1 epoch, GPU6)
# → L2 six-set eval (CPU)
set -u
export PYTHONPATH="/home/app.e0031982/miniforge3/envs/py310/lib/python3.10/site-packages${PYTHONPATH:+:$PYTHONPATH}"

WAIT_PID=4152469
GPU=6
BASE_MODEL="/nas_data/app.e0031982/models/baize2b/hf_iter_570000"
DATA="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/sft_balanced_295k.jsonl"
SFT_OUT="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/rl_baize2b_runs/baize2b_sft_balanced_295k_570k"
TAG="sft_balanced_295k_570k_final"
SCRIPT_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
L2DIR="$SCRIPT_DIR/l2_eval_20261216"
LOG="/tmp/wait_ck23_then_sft_570k.log"

echo "[$(date '+%F %T')] Waiting for ck23 PID=$WAIT_PID to finish..." > "$LOG"

while kill -0 "$WAIT_PID" 2>/dev/null; do sleep 60; done
echo "[$(date '+%F %T')] ck23 done, waiting 30s for ckpt flush" >> "$LOG"
sleep 30

echo "[$(date '+%F %T')] Starting SFT: base=$BASE_MODEL data=balanced_295k lr=5e-5 1epoch GPU$GPU" >> "$LOG"
mkdir -p "$SFT_OUT"
CUDA_VISIBLE_DEVICES="$GPU" python3 "$SCRIPT_DIR/baize_posttrain_sft_coldstart.py" \
  --model-path "$BASE_MODEL" \
  --data "$DATA" \
  --output-dir "$SFT_OUT" \
  --epochs 1 \
  --batch-size 4 \
  --grad-accum 8 \
  --lr 5e-5 \
  --max-len 2048 \
  --device cuda:0 \
  --seed 42 \
  >> /tmp/sft_balanced_295k_570k_train.log 2>&1
SFT_RC=$?
echo "[$(date '+%F %T')] SFT done rc=$SFT_RC" >> "$LOG"

if [ ! -d "$SFT_OUT/final" ]; then
  echo "[$(date '+%F %T')] ERROR: SFT final/ not found" >> "$LOG"
  exit 1
fi

MPATH="$SFT_OUT/final"
OUTBASE="$L2DIR/results"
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

echo "[$(date '+%F %T')] PIPELINE COMPLETE: SFT(570k+balanced_295k)→L2 for $TAG" >> "$LOG"
