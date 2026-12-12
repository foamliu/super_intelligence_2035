#!/bin/bash
# Watch V2 eval completion → run analysis → kill VQA servers → start P13 (train+eval+McNemar)
set -euo pipefail

ROOT="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/vision/waveform_vqa_bench"
PY="/nas_data/app.e0031982/miniforge3/envs/py310/bin/python"
LOG="/tmp/v2_p13_pipeline.log"

echo "$(date '+%Y-%m-%d %H:%M:%S') [watch] Waiting for V2 eval processes (2459177, 2459178) to complete..." | tee -a "$LOG"

# Wait for both eval processes to finish
while true; do
  BL_ALIVE=$(ps -p 2459177 -o pid= 2>/dev/null | wc -l)
  P7_ALIVE=$(ps -p 2459178 -o pid= 2>/dev/null | wc -l)
  if [ "$BL_ALIVE" -eq 0 ] && [ "$P7_ALIVE" -eq 0 ]; then
    break
  fi
  echo "$(date '+%Y-%m-%d %H:%M:%S') [watch] baseline_alive=$BL_ALIVE p7_alive=$P7_ALIVE" | tee -a "$LOG"
  sleep 60
done

echo "$(date '+%Y-%m-%d %H:%M:%S') [watch] V2 eval complete!" | tee -a "$LOG"

cd "$ROOT"

# Check if 3-run summaries exist
for f in baseline_v2_full_3run_summary.json p7_v2_full_3run_summary.json; do
  if [ ! -f "$f" ]; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') [ERROR] $f not found! V2 eval may have failed." | tee -a "$LOG"
    exit 1
  fi
done

# Run V2 analysis
echo "$(date '+%Y-%m-%d %H:%M:%S') [watch] Running analyze_v2_results.py..." | tee -a "$LOG"
$PY analyze_v2_results.py 2>&1 | tee -a "$LOG"

# Kill old VQA servers (ports 30001 and 30010)
echo "$(date '+%Y-%m-%d %H:%M:%S') [watch] Killing VQA servers (2441650, 2442013)..." | tee -a "$LOG"
kill 2441650 2442013 2>/dev/null || true
sleep 5
for pid in 2441650 2442013; do
  if ps -p $pid -o pid= >/dev/null 2>&1; then
    kill -9 $pid 2>/dev/null || true
  fi
done
sleep 3

# Verify GPU7 is free
GPU7_MEM=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i 7 2>/dev/null || echo 99999)
echo "$(date '+%Y-%m-%d %H:%M:%S') [watch] GPU7 memory used: ${GPU7_MEM}MiB" | tee -a "$LOG"

# Start P13: train + eval + McNemar (all in one)
echo "$(date '+%Y-%m-%d %H:%M:%S') [watch] Starting P13 Balanced SFT (--stage all --gpu 7 --port 30015)..." | tee -a "$LOG"
$PY stage3_p13_balanced.py --stage all --gpu 7 --port 30015 --n-runs 3 --n-workers 8 2>&1 | tee -a "$LOG"

echo "$(date '+%Y-%m-%d %H:%M:%S') [watch] P13 pipeline complete!" | tee -a "$LOG"

# Print final results
echo "" | tee -a "$LOG"
echo "===== FINAL RESULTS =====" | tee -a "$LOG"
if [ -f "p13_v2_full_3run_summary.json" ]; then
  $PY -c "import json; d=json.load(open('p13_v2_full_3run_summary.json')); print(f'P13: {d[\"mean_accuracy\"]:.4f} ± {d[\"std_accuracy\"]:.4f} ({d[\"run_accuracies\"]})')" 2>&1 | tee -a "$LOG"
fi
if [ -f "p13_vs_p7_v2_comparison.json" ]; then
  $PY -c "import json; d=json.load(open('p13_vs_p7_v2_comparison.json')); print(f'P13 vs P7: delta={d[\"delta\"]:+.4f} McNemar b={d[\"mcnemar_b\"]} c={d[\"mcnemar_c\"]} p={d[\"mcnemar_p\"]:.6f} sig={d[\"significant\"]}')" 2>&1 | tee -a "$LOG"
fi
if [ -f "p13_vs_p0_v2_comparison.json" ]; then
  $PY -c "import json; d=json.load(open('p13_vs_p0_v2_comparison.json')); print(f'P13 vs P0: delta={d[\"delta\"]:+.4f} McNemar b={d[\"mcnemar_b\"]} c={d[\"mcnemar_c\"]} p={d[\"mcnemar_p\"]:.6f} sig={d[\"significant\"]}')" 2>&1 | tee -a "$LOG"
fi
echo "===== DONE =====" | tee -a "$LOG"
