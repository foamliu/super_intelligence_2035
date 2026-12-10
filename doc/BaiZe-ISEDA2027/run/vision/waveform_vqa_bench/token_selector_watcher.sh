#!/bin/bash
# token_selector_watcher.sh — monitor token_selector_experiment.py completion
# When PID exits, check results and print summary
PID=269473
RESULTS_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/vision/waveform_vqa_bench/token_selector_results"
LOG="/tmp/token_selector_experiment.log"

echo "[watcher] Monitoring PID $PID for token selector experiment..."
echo "[watcher] Results dir: $RESULTS_DIR"

while kill -0 $PID 2>/dev/null; do
  sleep 60
done

echo "[watcher] PID $PID exited at $(date)"
echo "[watcher] Checking results..."

if [ -f "$RESULTS_DIR/all_summaries.json" ]; then
  echo "[watcher] ✅ all_summaries.json found!"
  cat "$RESULTS_DIR/all_summaries.json"
  echo ""
  echo "[watcher] Per-arm results:"
  ls -la "$RESULTS_DIR/"
else
  echo "[watcher] ❌ all_summaries.json NOT found — experiment may have crashed"
  echo "[watcher] Last 50 lines of log:"
  tail -50 "$LOG"
fi
