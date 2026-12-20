#!/usr/bin/env bash
# BaiZe 2B L2 six-set eval on hf_iter_410000 (user令 2026-12-07)
# CPU-only, nice 19, serial, limit=100 per dataset. Reuses baize_l2_hf_*_direct.py.
# Usage: setsid bash baize_l2_eval_410k.sh > /tmp/baize_l2_eval_410k.log 2>&1 < /dev/null &
set -uo pipefail
export CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=4
export HF_DATASETS_OFFLINE=1
export HF_HUB_OFFLINE=1
export HF_DATASETS_CACHE="/nas_train/app.e0031982/hf_cache"
export HF_HOME="/nas_train/app.e0031982/.cache"
export PYTHONPATH="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/p6_tf5:${PYTHONPATH:-}"
export HF_ALLOW_CODE_EVAL="1"

RUN_DIR="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
MODEL="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/hf_iter_410000"
BASE="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/lm_eval_results/hf_iter_410000_l2"
PY="/nas_train/app.e0031982/miniforge3/envs/sglang/bin/python"
LIMIT=100
mkdir -p "$BASE"

echo "[$(date +%T)] === L2 six-set eval START (model=$MODEL limit=$LIMIT CPU-only) ==="
echo "[$(date +%T)] Pre-flight step time: $(tail -1 /tmp/baize_s1_baize2b_master.log | grep -oP 'Step Time : \K[0-9.]+s')"

run_one () {
  local name="$1"; local script="$2"; shift 2
  local out="$BASE/${name}"
  mkdir -p "$out"
  echo "[$(date +%T)] >>> $name (limit=$LIMIT) -> $out"
  nice -n 19 "$PY" "$RUN_DIR/$script" \
    --model_path "$MODEL" --limit "$LIMIT" --outdir "$out" "$@" \
    2>&1 | tee "$out/run.log"
  echo "[$(date +%T)] <<< $name done"
}

# 1. GSM8K (4-shot)
run_one gsm8k baize_l2_hf_gsm8k_direct.py
# 2. MATH (MATH-500, 4-shot) — same methodology as 160k baseline
run_one math baize_l2_hf_math_direct.py
# 3. HumanEval (0-shot generation)
run_one humaneval baize_l2_hf_humaneval_direct.py
# 4. MBPP (0-shot generation)
run_one mbpp baize_l2_hf_mbpp_direct.py
# 5. BBH (3-shot CoT, 3 subtasks) — boolean_expressions + date_understanding + multistep_arithmetic_two
run_one bbh baize_l2_hf_bbh_direct.py
# 6. MMLU (5-shot MCQ)
run_one mmlu baize_l2_hf_mmlu_direct.py

echo "[$(date +%T)] Post-flight step time: $(tail -1 /tmp/baize_s1_baize2b_master.log | grep -oP 'Step Time : \K[0-9.]+s')"
echo "[$(date +%T)] === L2 six-set eval COMPLETE ==="

# Aggregate summary
"$PY" - "$BASE" <<'PYEOF'
import json, os, sys, glob
base = sys.argv[1]
rows = []
order = ["gsm8k","math","humaneval","mbpp","bbh","mmlu"]
for name in order:
    rj = os.path.join(base, name, "results.json")
    if not os.path.exists(rj):
        rows.append((name, None, None)); continue
    d = json.load(open(rj))
    if name == "bbh":
        acc = d.get("overall_accuracy")
        n = sum(v["total"] for v in d.get("per_subtask",{}).values())
    elif name == "mmlu":
        acc = d.get("accuracy"); n = d.get("total")
    else:
        acc = d.get("pass_at_1", d.get("accuracy", d.get("acc")))
        n = d.get("total", d.get("limit"))
    rows.append((name, acc, n))
print("\n=== L2 SUMMARY (hf_iter_410000, limit=100) ===")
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
summary = {"model": "hf_iter_410000", "limit": 100, "results": {n:{"acc":a,"n":nn} for n,a,nn in rows}, "avg": (sum(vals)/len(vals) if vals else None)}
json.dump(summary, open(os.path.join(base, "l2_summary.json"),"w"), indent=2)
print(f"Saved {base}/l2_summary.json")
PYEOF
