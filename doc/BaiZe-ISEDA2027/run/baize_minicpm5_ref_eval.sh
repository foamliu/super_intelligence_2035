#!/usr/bin/env bash
# MiniCPM5-2B L1+L2 reference eval (user令 2026-12-11)
# L1: llama.cpp (GGUF F16) loglikelihood, 8 tasks, limit=100
# L2: HF transformers direct, 6 tasks, limit=100
# CPU-only, nice 19, serial — must not affect S2 training or L1/L2 autoqueue.
# Usage: setsid bash baize_minicpm5_ref_eval.sh > /tmp/baize_minicpm5_ref_eval.log 2>&1 < /dev/null &
set -uo pipefail
export CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=4
export HF_DATASETS_OFFLINE=1
export HF_HUB_OFFLINE=1
export HF_DATASETS_CACHE="/nas_train/app.e0031982/hf_cache"
export HF_HOME="/nas_train/app.e0031982/.cache"
export PYTHONPATH="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/p6_tf5:${PYTHONPATH:-}"
export HF_ALLOW_CODE_EVAL="1"
export TRANSFORMERS_OFFLINE=1

RUN_DIR="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
GGUF="/nas_train/app.e0031982/models/baize2b_gguf/minicpm5-2b-f16.gguf"
HF_DIR="/nas_train/app.e0031982/models/MiniCPM5-2B"
SERVER="/nas_train/app.e0031982/code/llama.cpp/build/bin/llama-server"
LMEVAL_SCRIPT="$RUN_DIR/pretrain_cpu_eval_gguf/gguf_lmeval_run.py"
PORT=8192
PY310="/nas_train/app.e0031982/miniforge3/envs/py310/bin/python"
PY_SGLANG="/nas_train/app.e0031982/miniforge3/envs/sglang/bin/python"
OUTDIR="$RUN_DIR/pretrain/minicpm5_2b_ref"
L1_OUT="$OUTDIR/l1"
L2_OUT="$OUTDIR/l2"
REF_JSON="$RUN_DIR/pretrain/minicpm5_2b_l1_l2_reference.json"
LIMIT=100

mkdir -p "$L1_OUT" "$L2_OUT"

ts() { date '+%Y-%m-%d %H:%M:%S'; }

echo "[$(ts)] === MiniCPM5-2B L1+L2 reference eval START ==="
echo "[$(ts)] GGUF=$GGUF"
echo "[$(ts)] HF_DIR=$HF_DIR"
echo "[$(ts)] LIMIT=$LIMIT PORT=$PORT"

# ---- Phase 1: L1 (8 tasks, llama.cpp loglikelihood) ----
echo "[$(ts)] === Phase 1: L1 (llama.cpp, 8 tasks, limit=$LIMIT) ==="

# Start llama-server
echo "[$(ts)] Starting llama-server (port $PORT, -t 4, nice 19)..."
pkill -f "llama-server.*--port $PORT" 2>/dev/null; sleep 2
setsid nice -n 19 "$SERVER" \
  -m "$GGUF" -t 4 -c 4096 --parallel 2 \
  --host 127.0.0.1 --port "$PORT" \
  --no-warmup --metrics --slots \
  --cache-prompt --temp 0 --top-k 1 --seed 1234 \
  > /tmp/minicpm5_l1_server.log 2>&1 &
SERVER_PID=$!
echo "$SERVER_PID" > /tmp/minicpm5_l1_server.pid
echo "[$(ts)] Server PID=$SERVER_PID"

for i in $(seq 1 90); do
  curl -sf "http://127.0.0.1:${PORT}/health" >/dev/null 2>&1 && { echo "[$(ts)] Server ready after ${i}x2s"; break; }
  sleep 2
done
curl -sf "http://127.0.0.1:${PORT}/health" >/dev/null 2>&1 || { echo "[$(ts)] FAIL: server not ready"; kill "$SERVER_PID" 2>/dev/null; exit 1; }

# Run L1 eval
echo "[$(ts)] Running L1 eval (gguf_lmeval_run.py)..."
nice -n 19 "$PY310" "$LMEVAL_SCRIPT" \
  --base-url "http://127.0.0.1:${PORT}" \
  --hf-dir "$HF_DIR" \
  --output "$L1_OUT" \
  --tasks "arc_challenge,arc_easy,boolq,hellaswag,openbookqa,piqa,sciq,winogrande" \
  --limit "$LIMIT" \
  --parallel 2 \
  --batch-size 32 \
  --max-length 2048 \
  --gguf "$GGUF" \
  2>&1 | tee "$L1_OUT/l1_eval.log"
L1_RC=${PIPESTATUS[0]}
echo "[$(ts)] L1 eval done (rc=$L1_RC)"

# Kill server
echo "[$(ts)] Killing llama-server PID=$SERVER_PID..."
kill "$SERVER_PID" 2>/dev/null; wait "$SERVER_PID" 2>/dev/null

# ---- Phase 2: L2 (6 tasks, HF transformers) ----
echo "[$(ts)] === Phase 2: L2 (HF transformers, 6 tasks, limit=$LIMIT) ==="

run_l2_one () {
  local name="$1"; local script="$2"; shift 2
  local out="$L2_OUT/${name}"
  mkdir -p "$out"
  echo "[$(ts)] >>> L2 $name (limit=$LIMIT) -> $out"
  nice -n 19 "$PY_SGLANG" "$RUN_DIR/$script" \
    --model_path "$HF_DIR" --limit "$LIMIT" --outdir "$out" "$@" \
    2>&1 | tee "$out/run.log"
  echo "[$(ts)] <<< L2 $name done"
}

run_l2_one gsm8k baize_l2_hf_gsm8k_direct.py
run_l2_one math baize_l2_hf_math_direct.py
run_l2_one humaneval baize_l2_hf_humaneval_direct.py
run_l2_one mbpp baize_l2_hf_mbpp_direct.py
run_l2_one bbh baize_l2_hf_bbh_direct.py
run_l2_one mmlu baize_l2_hf_mmlu_direct.py

# ---- Phase 3: Aggregate into reference JSON ----
echo "[$(ts)] === Phase 3: Aggregating results ==="
"$PY310" - "$L1_OUT" "$L2_OUT" "$REF_JSON" <<'PYEOF'
import json, os, sys, re

l1_dir, l2_dir, ref_path = sys.argv[1], sys.argv[2], sys.argv[3]

# L1: parse results.json
l1_results = {}
l1_avg = None
l1_rj = os.path.join(l1_dir, "results.json")
if os.path.isfile(l1_rj):
    d = json.load(open(l1_rj))
    norm_tasks = {"arc_challenge","arc_easy","hellaswag","openbookqa","piqa","sciq"}
    task_names = {
        "arc_challenge":"ARC-C","arc_easy":"ARC-E","boolq":"BoolQ",
        "hellaswag":"HellaSwag","openbookqa":"OpenBookQA","piqa":"PIQA",
        "sciq":"SciQ","winogrande":"Winogrande"
    }
    vals = []
    for tkey, tname in task_names.items():
        tv = d.get("results",{}).get(tkey,{})
        if tkey in norm_tasks:
            v = tv.get("acc_norm,none")
            if v is None:
                v = tv.get("acc,none")
        else:
            v = tv.get("acc,none")
        if v is not None:
            l1_results[tkey] = v
            vals.append(v)
    if vals:
        l1_avg = sum(vals)/len(vals)
    print(f"[agg] L1: {len(vals)} tasks, avg={l1_avg}")

# L2: parse each task results.json
l2_results = {}
l2_avg = None
order = ["gsm8k","math","humaneval","mbpp","bbh","mmlu"]
vals = []
for name in order:
    rj = os.path.join(l2_dir, name, "results.json")
    if not os.path.isfile(rj):
        print(f"[agg] L2 {name}: MISSING")
        l2_results[name] = None
        continue
    d = json.load(open(rj))
    if name == "bbh":
        acc = d.get("overall_accuracy")
    elif name == "mmlu":
        acc = d.get("accuracy")
    else:
        acc = d.get("pass_at_1", d.get("accuracy", d.get("acc")))
    l2_results[name] = acc
    if acc is not None:
        vals.append(acc)
    print(f"[agg] L2 {name}: {acc}")
if vals:
    l2_avg = sum(vals)/len(vals)
    print(f"[agg] L2: {len(vals)} tasks, avg={l2_avg}")

# Build reference JSON
ref = {
    "model": "MiniCPM5-2B",
    "l1_avg": l1_avg,
    "l2_avg": l2_avg,
    "l1_backend": "llama.cpp (GGUF F16, build 5dc38db00, logit_bias teacher forcing)",
    "l2_backend": "HF transformers (AutoModelForCausalLM, bfloat16, CPU)",
    "l1_limit": 100,
    "l2_limit": 100,
    "l1_results": l1_results,
    "l2_results": l2_results,
    "l1_tasks": {
        "arc_challenge":"ARC-C","arc_easy":"ARC-E","boolq":"BoolQ",
        "hellaswag":"HellaSwag","openbookqa":"OpenBookQA","piqa":"PIQA",
        "sciq":"SciQ","winogrande":"Winogrande"
    },
    "l2_tasks": {
        "gsm8k":"GSM8K","math":"MATH","humaneval":"HumanEval",
        "mbpp":"MBPP","bbh":"BBH","mmlu":"MMLU"
    },
    "l1_harness_standard": "ARC-C/E/HellaSwag/OBQA/PIQA/SciQ=acc_norm, BoolQ/Winogrande=acc",
    "reproduce_l1": f"llama-server -m minicpm5-2b-f16.gguf -t 4 -c 4096 --parallel 2 --port 8192 && python3 gguf_lmeval_run.py --base-url http://127.0.0.1:8192 --hf-dir /nas_train/app.e0031982/models/MiniCPM5-2B --output <outdir> --tasks arc_challenge,arc_easy,boolq,hellaswag,openbookqa,piqa,sciq,winogrande --limit 100 --parallel 2",
    "reproduce_l2": "CUDA_VISIBLE_DEVICES='' nice -n 19 /nas_train/app.e0031982/miniforge3/envs/sglang/bin/python baize_l2_hf_<task>_direct.py --model_path /nas_train/app.e0031982/models/MiniCPM5-2B --limit 100 --outdir <outdir>",
    "timestamp": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
}
with open(ref_path, "w") as f:
    json.dump(ref, f, indent=2, ensure_ascii=False)
print(f"[agg] Saved {ref_path}")
print(f"[agg] L1 Avg={l1_avg*100:.2f}%  L2 Avg={l2_avg*100:.2f}%" if l1_avg and l2_avg else f"[agg] L1 Avg={l1_avg}  L2 Avg={l2_avg}")
PYEOF

echo "[$(ts)] === MiniCPM5-2B L1+L2 reference eval COMPLETE ==="
echo "[$(ts)] Reference JSON: $REF_JSON"
