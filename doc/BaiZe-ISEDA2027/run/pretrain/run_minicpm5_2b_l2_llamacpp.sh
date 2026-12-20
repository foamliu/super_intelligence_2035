#!/usr/bin/env bash
# run_minicpm5_2b_l2_llamacpp.sh
# Switch MiniCPM5-2B L2 eval from slow HF transformers to fast llama.cpp.
# Starts llama-server, runs 6 L2 tasks, aggregates L1+L2, creates reference JSON,
# updates report generator, regenerates report. All CPU, nice 19.
set -uo pipefail
export CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=4
export PYTHONPATH="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/p6_tf5:${PYTHONPATH:-}"
export HF_DATASETS_CACHE="/nas_train/app.e0031982/hf_cache"
export HF_HOME="/nas_train/app.e0031982/.cache"
export HF_HUB_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_ALLOW_CODE_EVAL=1
export PYTHONUNBUFFERED=1

RUN_DIR="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
MODEL_DIR="/nas_train/app.e0031982/models/MiniCPM5-2B"
GGUF="/nas_train/app.e0031982/models/baize2b_gguf/minicpm5-2b-f16.gguf"
SERVER="/nas_train/app.e0031982/code/llama.cpp/build/bin/llama-server"
EXP_BASE="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b"
L1_OUT="$EXP_BASE/lm_eval_results/minicpm5_2b_ref/gguf_l1_8set"
L2_BASE="$EXP_BASE/lm_eval_results/minicpm5_2b_ref/llamacpp_l2_6set"
REF_JSON="$RUN_DIR/pretrain/minicpm5_2b_l1_l2_reference.json"
REPORT_GEN="$RUN_DIR/gen_llamacpp_scaling_report.py"
REPORT_OUT="$RUN_DIR/reports/report_pretrain_llamacpp_scaling_zh.html"
LOG="/tmp/minicpm5_2b_l2_llamacpp.log"
PORT=8193
LIMIT=100
PY_SGLANG="/nas_train/app.e0031982/miniforge3/envs/sglang/bin/python"
PY310="/nas_train/app.e0031982/miniforge3/envs/py310/bin/python"

ts() { date '+%Y-%m-%d %H:%M:%S'; }

echo "$(ts) === MiniCPM5-2B L2 llama.cpp Eval START ===" | tee -a "$LOG"

# ---- Kill old HF-based L2 process ----
echo "$(ts) [0] Killing old HF-based L2 process ..." | tee -a "$LOG"
pkill -f "baize_l2_hf_gsm8k_direct.py.*minicpm5_2b_ref" 2>/dev/null
pkill -f "run_minicpm5_2b_reference.sh" 2>/dev/null
sleep 2

# ---- Start llama-server ----
echo "$(ts) [1] Starting llama-server (port $PORT) ..." | tee -a "$LOG"
pkill -f "llama-server.*--port $PORT" 2>/dev/null; sleep 1
setsid nice -n 19 "$SERVER" -m "$GGUF" -t 8 -c 8192 --parallel 2 \
  --host 127.0.0.1 --port "$PORT" --no-warmup --temp 0 --top-k 1 --seed 1234 \
  > /tmp/minicpm5_l2_server.log 2>&1 < /dev/null &
i=0
while [ $i -lt 60 ]; do
  curl -s -m 2 "http://127.0.0.1:$PORT/health" 2>/dev/null | grep -q '"ok"' && break
  sleep 2; i=$((i+1))
done
if [ $i -ge 60 ]; then
  echo "$(ts) [FAIL] llama-server did not start" | tee -a "$LOG"
  exit 1
fi
echo "$(ts) [1] llama-server ready" | tee -a "$LOG"

# ---- Run L2 eval ----
echo "$(ts) [2] Running L2 eval (6 tasks, limit=$LIMIT) ..." | tee -a "$LOG"
nice -n 19 "$PY_SGLANG" "$RUN_DIR/pretrain/minicpm5_2b_l2_llamacpp.py" \
  --base-url "http://127.0.0.1:$PORT" \
  --limit "$LIMIT" \
  --outdir "$L2_BASE" \
  2>&1 | tee -a "$LOG"

# ---- Kill llama-server ----
pkill -f "llama-server.*--port $PORT" 2>/dev/null
echo "$(ts) [2] L2 eval DONE, llama-server stopped" | tee -a "$LOG"

# ---- Phase 3: Aggregate L1+L2 + create reference JSON ----
echo "$(ts) [3] Aggregating results ..." | tee -a "$LOG"
"$PY310" - "$L1_OUT" "$L2_BASE" "$REF_JSON" "$MODEL_DIR" "$GGUF" <<'PYEOF'
import json, os, sys, datetime

l1_dir, l2_base, ref_path, model_dir, gguf_path = sys.argv[1:6]

# --- L1 ---
l1_results = {}
l1_avg = None
l1_rj = os.path.join(l1_dir, "results.json")
if os.path.isfile(l1_rj):
    d = json.load(open(l1_rj))
    norm_tasks = {"arc_challenge","arc_easy","hellaswag","openbookqa","piqa","sciq"}
    task_names = {
        "arc_challenge":"ARC-C","arc_easy":"ARC-E","boolq":"BoolQ",
        "hellaswag":"HellaSwag","openbookqa":"OpenBookQA","piqa":"PIQA",
        "sciq":"SciQ","winogrande":"Winogrande",
    }
    vals = []
    for tkey, tname in task_names.items():
        tv = d.get("results",{}).get(tkey,{})
        if tkey in norm_tasks:
            v = tv.get("acc_norm,none")
            if v is None: v = tv.get("acc,none")
        else:
            v = tv.get("acc,none")
        l1_results[tkey] = {"acc": tv.get("acc,none"), "acc_norm": tv.get("acc_norm,none"), "harness": v}
        if v is not None:
            vals.append(v)
            print(f"  L1 {tname:12s}: {v*100:.2f}%")
        else:
            print(f"  L1 {tname:12s}: MISSING")
    l1_avg = sum(vals)/len(vals) if vals else None
    print(f"  L1 Avg: {l1_avg*100:.2f}%" if l1_avg else "  L1 Avg: MISSING")

# --- L2 ---
l2_results = {}
l2_avg = None
order = ["gsm8k","math","humaneval","mbpp","bbh","mmlu"]
l2_names = {"gsm8k":"GSM8K","math":"MATH","humaneval":"HumanEval","mbpp":"MBPP","bbh":"BBH","mmlu":"MMLU"}
vals = []
for name in order:
    rj = os.path.join(l2_base, name, "results.json")
    if not os.path.exists(rj):
        print(f"  L2 {l2_names[name]:12s}: MISSING")
        l2_results[name] = {"acc": None}
        continue
    d = json.load(open(rj))
    if name == "bbh":
        acc = d.get("overall_accuracy")
        n = sum(v["total"] for v in d.get("per_subtask",{}).values()) if "per_subtask" in d else d.get("total")
    elif name == "mmlu":
        acc = d.get("accuracy"); n = d.get("total")
    else:
        acc = d.get("pass_at_1", d.get("accuracy", d.get("acc")))
        n = d.get("total", d.get("limit"))
    l2_results[name] = {"acc": acc, "n": n}
    if acc is not None:
        vals.append(acc)
        print(f"  L2 {l2_names[name]:12s}: {acc*100:.2f}%  (n={n})")
    else:
        print(f"  L2 {l2_names[name]:12s}: MISSING (n={n})")
l2_avg = sum(vals)/len(vals) if vals else None
print(f"  L2 Avg: {l2_avg*100:.2f}%" if l2_avg else "  L2 Avg: MISSING")

ref = {
    "model": "MiniCPM5-2B",
    "model_dir": model_dir,
    "gguf": gguf_path,
    "l1_backend": "llama.cpp (llama-server, logit_bias teacher forcing, GGUF F16)",
    "l2_backend": "llama.cpp (llama-server, GGUF F16, CPU generation)",
    "limit": 100,
    "l1_avg": l1_avg,
    "l2_avg": l2_avg,
    "l1_results": l1_results,
    "l2_results": l2_results,
    "repro": {
        "l1": f"llama-server -m {gguf_path} -t 4 -c 4096 --parallel 2 --port 8192 && python3 pretrain_cpu_eval_gguf/gguf_lmeval_run.py --base-url http://127.0.0.1:8192 --hf-dir {model_dir} --output <out> --tasks arc_challenge,arc_easy,boolq,hellaswag,openbookqa,piqa,sciq,winogrande --limit 100",
        "l2": f"llama-server -m {gguf_path} -t 8 -c 8192 --parallel 2 --port 8193 && python3 pretrain/minicpm5_2b_l2_llamacpp.py --base-url http://127.0.0.1:8193 --limit 100 --outdir <out>",
    },
    "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
}
os.makedirs(os.path.dirname(ref_path), exist_ok=True)
json.dump(ref, open(ref_path, "w"), indent=2, ensure_ascii=False)
print(f"\nReference JSON saved: {ref_path}")
print(f"  l1_avg={l1_avg}, l2_avg={l2_avg}")
PYEOF

# ---- Phase 4: Update report generator + regenerate report ----
echo "$(ts) [4] Updating report generator ..." | tee -a "$LOG"
"$PY310" - "$REF_JSON" "$REPORT_GEN" <<'PYEOF'
import json, sys, re
ref_path, gen_path = sys.argv[1], sys.argv[2]
ref = json.load(open(ref_path))
l1_avg = ref.get("l1_avg")
l2_avg = ref.get("l2_avg")
with open(gen_path, "r") as f:
    content = f.read()
new_line = f'MINICPM5_2B_REF = {{"l1_avg": {l1_avg}, "l2_avg": {l2_avg}}}'
content = re.sub(r'MINICPM5_2B_REF\s*=\s*.*', new_line, content)
with open(gen_path, "w") as f:
    f.write(content)
print(f"Updated {gen_path}: MINICPM5_2B_REF = {new_line}")
PYEOF

echo "$(ts) [4] Regenerating report ..." | tee -a "$LOG"
BAIZE_REPORT_PATH="$REPORT_OUT" "$PY310" "$REPORT_GEN" 2>&1 | tee -a "$LOG"

echo "$(ts) === MiniCPM5-2B L2 llama.cpp Eval COMPLETE ===" | tee -a "$LOG"
