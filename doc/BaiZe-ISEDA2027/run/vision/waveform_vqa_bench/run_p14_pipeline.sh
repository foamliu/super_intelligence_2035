#!/bin/bash
# P14 Hard-Skill SFT pipeline: train on GPU6 -> start VQA server on GPU7 -> eval 3-run -> McNemar vs P13
set -euo pipefail

ROOT="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/vision/waveform_vqa_bench"
VQA_TOOL="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/vision/vqa_tool"
PY="/nas_data/app.e0031982/miniforge3/envs/py310/bin/python"
LOG="/tmp/p14_pipeline.log"
PORT=30016
SFT_GPU=6
EVAL_GPU=7

echo "$(date '+%Y-%m-%d %H:%M:%S') [p14] === P14 Hard-Skill SFT Pipeline ===" | tee -a "$LOG"

cd "$ROOT"

# Step 1: SFT training on GPU6 (set CUDA_VISIBLE_DEVICES before Python import)
echo "$(date '+%Y-%m-%d %H:%M:%S') [p14] Step 1: SFT training on GPU${SFT_GPU} (4305 steps, ~9h ETA)" | tee -a "$LOG"
CUDA_VISIBLE_DEVICES=$SFT_GPU $PY stage3_p14_hardskill.py --stage sft --gpu 0 2>&1 | tee -a "$LOG"
echo "$(date '+%Y-%m-%d %H:%M:%S') [p14] SFT training complete" | tee -a "$LOG"

# Verify adapter exists
if [ ! -f "sft_p14_hardskill_adapter/adapter_model.safetensors" ]; then
  echo "$(date '+%Y-%m-%d %H:%M:%S') [p14] ERROR: adapter not found!" | tee -a "$LOG"
  exit 1
fi

# Step 2: Start VQA server on GPU7
echo "$(date '+%Y-%m-%d %H:%M:%S') [p14] Step 2: Starting VQA server on GPU${EVAL_GPU} port ${PORT}" | tee -a "$LOG"
CUDA_VISIBLE_DEVICES=$EVAL_GPU setsid $PY "${VQA_TOOL}/qwen35_vqa_server.py" --port $PORT --gpu 0 --adapter "$ROOT/sft_p14_hardskill_adapter" > /tmp/p14_vqa_server.log 2>&1 < /dev/null &
VQA_PID=$!
echo "$(date '+%Y-%m-%d %H:%M:%S') [p14] VQA server PID=$VQA_PID" | tee -a "$LOG"

# Wait for server to be ready
echo "$(date '+%Y-%m-%d %H:%M:%S') [p14] Waiting for VQA server to be ready..." | tee -a "$LOG"
for i in $(seq 1 120); do
  if curl -s "http://127.0.0.1:${PORT}/health" 2>/dev/null | grep -q '"ready": *true'; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') [p14] VQA server ready after ${i}0s" | tee -a "$LOG"
    break
  fi
  if ! ps -p $VQA_PID -o pid= >/dev/null 2>&1; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') [p14] ERROR: VQA server died!" | tee -a "$LOG"
    cat /tmp/p14_vqa_server.log | tail -30 | tee -a "$LOG"
    exit 1
  fi
  sleep 10
done

# Verify server is up
if ! curl -s "http://127.0.0.1:${PORT}/health" 2>/dev/null | grep -q '"ready": *true'; then
  echo "$(date '+%Y-%m-%d %H:%M:%S') [p14] ERROR: VQA server not ready after 1200s" | tee -a "$LOG"
  cat /tmp/p14_vqa_server.log | tail -30 | tee -a "$LOG"
  kill $VQA_PID 2>/dev/null || true
  exit 1
fi

# Step 3: Eval 3-run
echo "$(date '+%Y-%m-%d %H:%M:%S') [p14] Step 3: Running 3-run eval on V2 (313 items)" | tee -a "$LOG"
$PY stage3_p14_hardskill.py --stage eval --port $PORT --n-runs 3 --gpu $EVAL_GPU 2>&1 | tee -a "$LOG"
echo "$(date '+%Y-%m-%d %H:%M:%S') [p14] Eval complete" | tee -a "$LOG"

# Step 4: Kill VQA server
echo "$(date '+%Y-%m-%d %H:%M:%S') [p14] Step 4: Shutting down VQA server (PID=$VQA_PID)" | tee -a "$LOG"
curl -s "http://127.0.0.1:${PORT}/shutdown" 2>/dev/null || true
sleep 5
kill $VQA_PID 2>/dev/null || true

# Print final results
echo "" | tee -a "$LOG"
echo "===== P14 FINAL RESULTS =====" | tee -a "$LOG"
if [ -f "p14_v2_full_3run_summary.json" ]; then
  $PY -c "import json; d=json.load(open('p14_v2_full_3run_summary.json')); print(f'P14: {d[\"mean_accuracy\"]:.4f} ± {d[\"std_accuracy\"]:.4f} ({d[\"run_accuracies\"]})')" 2>&1 | tee -a "$LOG"
fi
if [ -f "p14_vs_p13_comparison.json" ]; then
  $PY -c "import json; d=json.load(open('p14_vs_p13_comparison.json')); print(f'P14 vs P13: delta={d[\"delta_pp\"]:+.2f}pp b={d[\"b\"]} c={d[\"c\"]} p={d[\"p_value\"]:.6f} sig={d[\"significant\"]}')" 2>&1 | tee -a "$LOG"
fi
echo "===== DONE =====" | tee -a "$LOG"
