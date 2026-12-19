#!/bin/bash
# Kill all deepseek r32 stragglers — find xargs/run_batch parents first, then workers
# Do NOT kill r34's xargs (PID 1148012) or any doubao workers

echo "=== Step 1: Find ALL xargs processes ==="
ps -eo pid,ppid,etime,cmd | grep 'xargs' | grep -v grep | grep -v opencode

echo "=== Step 2: Find ALL run_batch.sh processes ==="
ps -eo pid,ppid,etime,cmd | grep 'run_batch.sh' | grep -v grep | grep -v opencode

echo "=== Step 3: Find ALL deepseek run_one.sh workers ==="
ps -eo pid,ppid,etime,cmd | grep 'run_one.*deepseek' | grep -v grep | grep -v opencode

echo "=== Step 4: Kill all xargs EXCEPT r34's (1148012) ==="
for PID in $(ps -eo pid,cmd | grep 'xargs.*run_task' | grep -v grep | awk '{print $1}'); do
  if [ "$PID" != "1148012" ]; then
    echo "KILLING xargs PID $PID (non-r34)"
    kill -9 "$PID" 2>/dev/null
  else
    echo "SPARING xargs PID $PID (r34 doubao)"
  fi
done

echo "=== Step 5: Kill all deepseek run_batch.sh ==="
for PID in $(ps -eo pid,cmd | grep 'run_batch.sh.*deepseek' | grep -v grep | awk '{print $1}'); do
  echo "KILLING run_batch PID $PID"
  kill -9 "$PID" 2>/dev/null
done

echo "=== Step 6: Kill all deepseek run_one.sh + timeout + cline workers ==="
# Kill run_one.sh with deepseek
for PID in $(ps -eo pid,cmd | grep 'run_one.*deepseek-v4-pro-cloud' | grep -v grep | grep -v opencode | awk '{print $1}'); do
  kill -9 "$PID" 2>/dev/null
  echo "KILLING run_one PID $PID"
done
# Kill timeout wrappers with deepseek
for PID in $(ps -eo pid,cmd | grep 'timeout.*deepseek-v4-pro-cloud' | grep -v grep | grep -v opencode | awk '{print $1}'); do
  kill -9 "$PID" 2>/dev/null
  echo "KILLING timeout PID $PID"
done
# Kill cline processes with deepseek
for PID in $(ps -eo pid,cmd | grep 'cline.*deepseek-v4-pro-cloud' | grep -v grep | grep -v opencode | awk '{print $1}'); do
  kill -9 "$PID" 2>/dev/null
  echo "KILLING cline PID $PID"
done

sleep 2
echo "=== Step 7: Verify — any deepseek stragglers left? ==="
COUNT=$(ps -eo pid,cmd | grep 'deepseek-v4-pro-cloud' | grep -v grep | grep -v opencode | grep -vE 'ps -eo|grep|\.cleanup' | wc -l)
echo "Remaining deepseek procs: $COUNT"
if [ "$COUNT" -gt 0 ]; then
  ps -eo pid,ppid,cmd | grep 'deepseek-v4-pro-cloud' | grep -v grep | grep -v opencode | grep -vE 'ps -eo|grep|\.cleanup' | head -10
fi

echo "=== Step 8: Verify r34 doubao workers still alive ==="
ps -eo pid,etime,cmd | grep 'doubao.*run_one' | grep -v grep | grep -v opencode | head -5

echo "=== Step 9: Isolate status_thermo_r32.jsonl if recreated ==="
if [ -f /nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r32.jsonl ]; then
  TS=$(date +%H%M%S)
  mv /nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r32.jsonl /nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r32.STRAGGLER_r32e_${TS}.bak
  echo "Isolated status_thermo_r32.jsonl → STRAGGLER_r32e_${TS}.bak"
else
  echo "status_thermo_r32.jsonl not present"
fi

echo "=== Step 10: Check zhulong_loop.sh — is it spawning deepseek? ==="
ps -eo pid,etime,cmd | grep zhulong_loop | grep -v grep
echo "--- loop's children ---"
LOOP_PID=$(pgrep -f zhulong_loop.sh | head -1)
if [ -n "$LOOP_PID" ]; then
  ps --ppid "$LOOP_PID" -o pid,cmd 2>/dev/null | head -10
fi

echo "=== DONE ==="
