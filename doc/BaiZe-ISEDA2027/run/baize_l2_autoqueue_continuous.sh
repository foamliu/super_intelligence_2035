#!/usr/bin/env bash
# baize_l2_autoqueue_continuous.sh
# Continuous L2 autoqueue: poll for HF ckpts at 10k intervals (from 410k),
# run L2 six-set eval (GSM8K/MATH/HumanEval/MBPP/BBH/MMLU) with HF transformers.
# CPU-only, nice 19, PYTHONUNBUFFERED=1 for visible progress.
# Per 2026-12-07 user order: limit=100, same rhythm as L1.
# MUST use HF transformers (llama.cpp has SSM generation bug → all 0%).
# Usage: setsid bash baize_l2_autoqueue_continuous.sh > /tmp/baize_l2_autoqueue.log 2>&1 < /dev/null &
set -uo pipefail
export CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=4
export PYTHONUNBUFFERED=1
export HF_DATASETS_OFFLINE=1
export HF_HUB_OFFLINE=1
export HF_DATASETS_CACHE="/nas_train/app.e0031982/hf_cache"
export HF_HOME="/nas_train/app.e0031982/.cache"
export PYTHONPATH="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/p6_tf5:${PYTHONPATH:-}"
export HF_ALLOW_CODE_EVAL="1"

RUN_DIR="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
EXP_BASE="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b"
PY="/nas_train/app.e0031982/miniforge3/envs/sglang/bin/python"
LIMIT=100
START_ITER=410000
LOG="/tmp/baize_l2_autoqueue.log"
TRAIN_LOG="/tmp/baize_s1_baize2b_master.log"

ts() { date '+%Y-%m-%d %H:%M:%S'; }

run_one() {
  local name="$1"; local script="$2"; local model="$3"; local out_base="$4"; local extra="${5:-}"
  local out="${out_base}/${name}"
  mkdir -p "$out"
  if [ -f "$out/results.json" ]; then
    echo "$(ts) [skip] $name already has results.json" | tee -a "$LOG"
    return 0
  fi
  echo "$(ts) >>> $name (limit=$LIMIT) -> $out" | tee -a "$LOG"
  nice -n 19 "$PY" "$RUN_DIR/$script" \
    --model_path "$model" --limit "$LIMIT" --outdir "$out" $extra \
    2>&1 | tee "$out/run.log"
  echo "$(ts) <<< $name done" | tee -a "$LOG"
}

eval_l2() {
  local iter=$1
  local model="$EXP_BASE/hf_iter_${iter}"
  local base="$EXP_BASE/lm_eval_results/hf_iter_${iter}_l2"

  if [ ! -f "$model/model.safetensors" ]; then
    echo "$(ts) [skip] HF ckpt not found: $model" | tee -a "$LOG"
    return 1
  fi

  if [ -f "$base/l2_summary.json" ]; then
    echo "$(ts) [skip] L2 already done for iter $iter" | tee -a "$LOG"
    return 0
  fi

  echo "$(ts) ===== L2 eval START (iter=$iter limit=$LIMIT CPU-only) =====" | tee -a "$LOG"
  echo "$(ts) Pre-flight step: $(tail -1 "$TRAIN_LOG" 2>/dev/null | grep -oP 'Step Time : \K[0-9.]+s' || echo '?')" | tee -a "$LOG"
  mkdir -p "$base"

  run_one gsm8k      baize_l2_hf_gsm8k_direct.py    "$model" "$base"
  run_one math       baize_l2_hf_math_direct.py     "$model" "$base"
  run_one humaneval  baize_l2_hf_humaneval_direct.py "$model" "$base"
  run_one mbpp       baize_l2_hf_mbpp_direct.py     "$model" "$base"
  run_one bbh        baize_l2_hf_bbh_direct.py      "$model" "$base" "--subtasks boolean_expressions"
  run_one mmlu       baize_l2_hf_mmlu_direct.py     "$model" "$base"

  echo "$(ts) Post-flight step: $(tail -1 "$TRAIN_LOG" 2>/dev/null | grep -oP 'Step Time : \K[0-9.]+s' || echo '?')" | tee -a "$LOG"

  # Aggregate
  "$PY" - "$base" "$iter" <<'PYEOF'
import json, os, sys
base, iter_str = sys.argv[1], sys.argv[2]
rows = []
order = ["gsm8k","math","humaneval","mbpp","bbh","mmlu"]
for name in order:
    rj = os.path.join(base, name, "results.json")
    if not os.path.exists(rj):
        rows.append((name, None, None)); continue
    d = json.load(open(rj))
    if name == "bbh":
        acc = d.get("overall_accuracy")
        n = sum(v["total"] for v in d.get("per_subtask",{}).values()) if "per_subtask" in d else d.get("total")
    elif name == "mmlu":
        acc = d.get("accuracy"); n = d.get("total")
    else:
        acc = d.get("pass_at_1", d.get("accuracy", d.get("acc")))
        n = d.get("total", d.get("limit"))
    rows.append((name, acc, n))
print("\n=== L2 SUMMARY (iter=%s, limit=100) ===" % iter_str)
vals = []
for name, acc, n in rows:
    if acc is None:
        print(f"  {name:12s} MISSING")
    else:
        pct = acc*100
        vals.append(acc)
        print(f"  {name:12s} {pct:6.2f}%  (n={n})")
if vals:
    avg = sum(vals)/len(vals)*100
    print(f"  {'AVG':12s} {avg:6.2f}%")
summary = {"iter": int(iter_str), "limit": 100, "results": {n:{"acc":a,"n":nn} for n,a,nn in rows}, "avg": (sum(vals)/len(vals) if vals else None)}
json.dump(summary, open(os.path.join(base, "l2_summary.json"),"w"), indent=2)
print(f"Saved {base}/l2_summary.json")
PYEOF

  echo "$(ts) ===== L2 eval DONE (iter=$iter) =====" | tee -a "$LOG"
  return 0
}

echo "$(ts) L2 autoqueue started (from iter=$START_ITER, 10k interval, limit=$LIMIT, CPU-only, HF transformers)" | tee "$LOG"

while true; do
  for hf_dir in $(ls -d "${EXP_BASE}"/hf_iter_*0000 2>/dev/null | sort); do
    iter_str=$(basename "$hf_dir" | grep -oP 'hf_iter_\K\d+')
    iter=$((10#$iter_str))
    [ $((iter % 10000)) -ne 0 ] && continue
    [ "$iter" -lt "$START_ITER" ] && continue
    eval_l2 "$iter" || true
  done
  echo "$(ts) sleeping 300s ..." | tee -a "$LOG"
  sleep 300
done
