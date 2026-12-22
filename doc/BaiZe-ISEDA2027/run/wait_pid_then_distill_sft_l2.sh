#!/bin/bash
# wait_pid_then_distill_sft_l2.sh
# Waits for a training PID to finish → frees GPU5 → serves MiniCPM5-2B via vLLM
# → distills CoT data → SFTs BaiZe-2B → L2 six-set eval
#
# Usage: wait_pid_then_distill_sft_l2.sh <WAIT_PID> <GPU_ID>
set -u
WAIT_PID="${1:-37361}"
GPU_ID="${2:-5}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUN_DIR="$SCRIPT_DIR"
VLLM_VENV="/nas_data/app.e0031982/venvs/vllm_serve"
MINICPM5_2B="/nas_data/app.e0031982/models/MiniCPM5-2B"
BAIZE_BASE="/nas_data/app.e0031982/models/baize2b/hf_iter_480000"
DISTILL_DATA="$RUN_DIR/sft_distill_minicpm5_2b.jsonl"
SFT_OUT="$RUN_DIR/rl_baize2b_runs/baize2b_sft_distill_minicpm5"
PORT=30000
LOG="/tmp/distill_sft_l2_pipeline.log"

echo "[$(date '+%F %T')] pipeline: waiting for PID=$WAIT_PID to free GPU$GPU_ID" > "$LOG"

while kill -0 "$WAIT_PID" 2>/dev/null; do sleep 60; done
echo "[$(date '+%F %T')] PID=$WAIT_PID done, waiting 30s for GPU cleanup" >> "$LOG"
sleep 30

# Step 1: Serve MiniCPM5-2B on GPU with vLLM
echo "[$(date '+%F %T')] Step 1: Starting vLLM serve MiniCPM5-2B on GPU$GPU_ID port $PORT" >> "$LOG"
CUDA_VISIBLE_DEVICES="$GPU_ID" "$VLLM_VENV/bin/python" -m vllm.entrypoints.openai.api_server \
  --model "$MINICPM5_2B" \
  --port "$PORT" \
  --tensor-parallel-size 1 \
  --gpu-memory-utilization 0.85 \
  --max-model-len 4096 \
  --trust-remote-code \
  --dtype auto \
  > /tmp/vllm_distill_serve.log 2>&1 &
VLLM_PID=$!
echo "[$(date '+%F %T')] vLLM PID=$VLLM_PID, waiting for ready..." >> "$LOG"

# Wait for vLLM to be ready (up to 300s)
for i in $(seq 1 60); do
  sleep 5
  if curl -s "http://127.0.0.1:$PORT/v1/models" | grep -q "model"; then
    echo "[$(date '+%F %T')] vLLM ready after ${i}x5s" >> "$LOG"
    break
  fi
  if ! kill -0 "$VLLM_PID" 2>/dev/null; then
    echo "[$(date '+%F %T')] vLLM died, check /tmp/vllm_distill_serve.log" >> "$LOG"
    exit 1
  fi
done

if ! curl -s "http://127.0.0.1:$PORT/v1/models" | grep -q "model"; then
  echo "[$(date '+%F %T')] vLLM not ready after 300s, ABORT" >> "$LOG"
  kill "$VLLM_PID" 2>/dev/null
  exit 1
fi

# Step 2: Run distillation (concurrent, 32 workers)
echo "[$(date '+%F %T')] Step 2: Running distillation (32 workers)" >> "$LOG"
cd "$RUN_DIR"
"$VLLM_VENV/bin/python" distill_minicpm5_2b.py \
  --api-base "http://127.0.0.1:$PORT/v1" \
  --model "$MINICPM5_2B" \
  --output "$DISTILL_DATA" \
  --workers 32 \
  --max-tokens 2048 \
  --temperature 0.7 \
  >> /tmp/distill_generate.log 2>&1
DISTILL_RC=$?
echo "[$(date '+%F %T')] Distillation done rc=$DISTILL_RC" >> "$LOG"

# Count samples
if [ -f "$DISTILL_DATA" ]; then
  N_SAMPLES=$(wc -l < "$DISTILL_DATA")
  echo "[$(date '+%F %T')] Distill data: $N_SAMPLES samples" >> "$LOG"
else
  echo "[$(date '+%F %T')] ERROR: no distill data produced" >> "$LOG"
  kill "$VLLM_PID" 2>/dev/null
  exit 1
fi

# Step 3: Kill vLLM, free GPU for SFT
echo "[$(date '+%F %T')] Step 3: Killing vLLM PID=$VLLM_PID" >> "$LOG"
kill "$VLLM_PID" 2>/dev/null
sleep 10
kill -9 "$VLLM_PID" 2>/dev/null
sleep 5

# Step 4: SFT BaiZe-2B with distilled data
echo "[$(date '+%F %T')] Step 4: SFT BaiZe-2B with $N_SAMPLES distilled samples (lr=5e-5, 1 epoch)" >> "$LOG"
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
  >> /tmp/distill_sft_train.log 2>&1
SFT_RC=$?
echo "[$(date '+%F %T')] SFT done rc=$SFT_RC" >> "$LOG"

if [ ! -d "$SFT_OUT/final" ]; then
  echo "[$(date '+%F %T')] ERROR: SFT final/ not found" >> "$LOG"
  exit 1
fi

# Step 5: L2 six-set eval (reuse wait_pid_then_l2 logic but inline)
echo "[$(date '+%F %T')] Step 5: L2 six-set eval" >> "$LOG"
L2DIR="$RUN_DIR/l2_eval_20261216"
OUTBASE="$L2DIR/results"
TAG="sft_distill_minicpm5_final"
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
  extra=()
  if [ "$task" = "bbh" ]; then
    extra=(--subtasks boolean_expressions)
  fi
  echo "[$(date '+%F %T')] START $TAG $task" >> "$L2LOG"
  setsid bash -c "CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=4 nice -n 19 python3 '$L2DIR/$script' --model_path '$MPATH' --limit 100 --outdir '$outdir' ${extra[@]:-}" >> "$L2LOG" 2>&1 < /dev/null &
  PIDS+=($!)
  sleep 2
done

echo "[$(date '+%F %T')] Waiting for ${#PIDS[@]} L2 tasks..." >> "$L2LOG"
for p in "${PIDS[@]}"; do
  wait "$p"
  echo "[$(date '+%F %T')] task PID=$p done rc=$?" >> "$L2LOG"
done

echo "[$(date '+%F %T')] PIPELINE COMPLETE: distill→SFT→L2 for $TAG" >> "$LOG"
