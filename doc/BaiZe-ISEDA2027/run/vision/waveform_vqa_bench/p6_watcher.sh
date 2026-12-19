#!/bin/bash
# P6 watcher: wait for SFT to complete, then auto-run eval + post-analysis
set -e

PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
BENCH=/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/vision/waveform_vqa_bench
LOG=/tmp/p6_watcher.log

echo "[watcher] $(date) P6 watcher started" | tee "$LOG"
echo "[watcher] waiting for SFT training to complete..." | tee -a "$LOG"

# Wait for SFT to complete by checking for adapter_model.safetensors
ADAPTER="$BENCH/sft_p6_merged_adapter/adapter_model.safetensors"
TRAIN_LOG="$BENCH/sft_p6_merged_adapter/training_log.json"
SFT_PID=""

while true; do
    # Check if SFT process is still running
    SFT_PID=$(pgrep -f "stage3_p6_merged.py --stage sft" || true)
    
    if [ -f "$TRAIN_LOG" ] && [ -z "$SFT_PID" ]; then
        echo "[watcher] $(date) SFT training completed!" | tee -a "$LOG"
        echo "[watcher] training_log:" | tee -a "$LOG"
        cat "$TRAIN_LOG" | tee -a "$LOG"
        break
    fi
    
    if [ -n "$SFT_PID" ]; then
        echo "[watcher] $(date) SFT still running (PID=$SFT_PID)..." | tee -a "$LOG"
    fi
    
    sleep 120
done

# Run eval
echo "[watcher] $(date) starting P6 eval (3 runs)..." | tee -a "$LOG"
cd "$BENCH"
$PY stage3_p6_merged.py --stage eval --port 30009 --n-runs 3 --gpu 6 2>&1 | tee -a "$LOG"

echo "[watcher] $(date) P6 eval complete!" | tee -a "$LOG"

# Print summary
echo "[watcher] $(date) Summary:" | tee -a "$LOG"
cat "$BENCH/p6_merged_3run_summary.json" 2>/dev/null | tee -a "$LOG"
cat "$BENCH/p6_vs_p0_comparison.json" 2>/dev/null | tee -a "$LOG"

echo "[watcher] $(date) DONE" | tee -a "$LOG"
