#!/bin/bash
# wait_for_sft_then_l2.sh — wait for both SFT PIDs to finish, then run L2 eval
OPENMATH_PID=351484
COMBINED_PID=634181
LOG=/tmp/wait_l2_openmath_combined.log

echo "[$(date '+%F %T')] wait_l2: waiting for openmath2 PID=$OPENMATH_PID and combined PID=$COMBINED_PID" > "$LOG"

while kill -0 "$OPENMATH_PID" 2>/dev/null; do sleep 60; done
echo "[$(date '+%F %T')] openmath2 PID done" >> "$LOG"

while kill -0 "$COMBINED_PID" 2>/dev/null; do sleep 60; done
echo "[$(date '+%F %T')] combined PID done" >> "$LOG"

sleep 30
echo "[$(date '+%F %T')] launching L2 eval" >> "$LOG"
cd /nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
bash l2_eval_20261216/run_l2_openmath2_combined.sh >> "$LOG" 2>&1
echo "[$(date '+%F %T')] L2 eval finished" >> "$LOG"
