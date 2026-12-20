#!/usr/bin/env bash
# ckpt_expBC_launcher.sh — run experiments B (WeightWatcher alpha) and C (delta) with strict
# pretrain-throughput safeguards. Launched via setsid, survives wake timeout.
set -u
PY=/tmp/baize_ckpt_venv/bin/python
DD=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data
LOG=/tmp/baize_ckpt_expBC.log
MASTER=/tmp/baize_s1_baize2b_master.log
MARK=$DD/ckpt_expBC.done

snap() {
  echo "=== step-time snapshot $(date '+%H:%M:%S') ===" >> "$LOG"
  tail -5 "$MASTER" | grep -aiE "Step Time" >> "$LOG" 2>/dev/null || echo "(no step time lines)" >> "$LOG"
}

{
  echo "=== expBC start $(date '+%H:%M:%S') ==="
  snap
  # avoid pretrain ckpt save window (546000 ~09:50); defer heavy reads until 10:05
  now=$(date +%s); target=$(date -d "10:05" +%s 2>/dev/null || echo $((now+600)))
  wait=$((target-now)); [ $wait -gt 0 ] && { echo "sleep ${wait}s to avoid ckpt save window"; sleep $wait; }
  echo "=== begin heavy phase $(date '+%H:%M:%S') ==="
  snap

  # Experiment B: WeightWatcher alpha on 2 points (validation)
  cd "$DD"
  echo "--- B: weightwatcher 2000 ---" >> "$LOG"
  nice -n 19 ionice -c 3 env CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 \
    "$PY" ckpt_expB_alpha.py 2000 >> "$LOG" 2>&1
  echo "--- B: weightwatcher 540000 ---" >> "$LOG"
  nice -n 19 ionice -c 3 env CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 \
    "$PY" ckpt_expB_alpha.py 540000 >> "$LOG" 2>&1

  # Experiment C: delta base(2000) -> latest(540000)
  echo "--- C: delta 2000 -> 540000 ---" >> "$LOG"
  nice -n 19 ionice -c 3 env CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 \
    "$PY" ckpt_expC_delta.py 2000 540000 >> "$LOG" 2>&1

  echo "=== expBC finished $(date '+%H:%M:%S') ===" >> "$LOG"
  snap
  touch "$MARK"
} > "$LOG" 2>&1
