#!/usr/bin/env bash
# ckpt_expBC_full_launcher.sh — 补齐实验 B（7 点）+ 实验 C（4 相邻对）。
# 严格吞吐护栏：纯 CPU / nice19 / ionice-c3 / 4 线程 / 串行读 / 每步测 step time。
# 经 setsid 后台运行，可跨 wake 存活；脚本本身 resumable（跳过已存在输出）。
set -u
PY=/tmp/baize_ckpt_venv/bin/python
DD=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data
LOG=/tmp/baize_ckpt_expBC_full.log
MASTER=/tmp/baize_s1_baize2b_master.log
MARK=$DD/ckpt_expBC_full.done

snap() {
  echo "=== step-time snapshot $(date '+%H:%M:%S') ===" >> "$LOG"
  tail -6 "$MASTER" | grep -aiE "Step Time" >> "$LOG" 2>/dev/null || echo "(no step time lines)" >> "$LOG"
}

runB() {
  nice -n 19 ionice -c 3 env CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 \
    "$PY" ckpt_expB_alpha.py "$1" >> "$LOG" 2>&1
}

runC() {
  nice -n 19 ionice -c 3 env CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 \
    "$PY" ckpt_expC_delta.py "$1" "$2" >> "$LOG" 2>&1
}

{
  echo "=== expBC full start $(date '+%H:%M:%S') ==="
  snap
  cd "$DD"

  echo "--- B: alpha 10000 ---" >> "$LOG"; runB 10000; snap
  echo "--- B: alpha 50000 ---" >> "$LOG"; runB 50000; snap
  echo "--- B: alpha 100000 ---" >> "$LOG"; runB 100000; snap
  echo "--- B: alpha 200000 ---" >> "$LOG"; runB 200000; snap
  echo "--- B: alpha 300000 ---" >> "$LOG"; runB 300000; snap
  echo "--- B: alpha 400000 ---" >> "$LOG"; runB 400000; snap
  echo "--- B: alpha 500000 ---" >> "$LOG"; runB 500000; snap

  echo "--- C: delta 100000 -> 200000 ---" >> "$LOG"; runC 100000 200000; snap
  echo "--- C: delta 200000 -> 300000 ---" >> "$LOG"; runC 200000 300000; snap
  echo "--- C: delta 300000 -> 400000 ---" >> "$LOG"; runC 300000 400000; snap
  echo "--- C: delta 400000 -> 500000 ---" >> "$LOG"; runC 400000 500000; snap

  echo "=== expBC full finished $(date '+%H:%M:%S') ===" >> "$LOG"
  snap
  touch "$MARK"
} > "$LOG" 2>&1
