#!/usr/bin/env bash
# baize_l1_autoqueue_continuous.sh
# Continuous L1 autoqueue: poll for iter%10000==0 ckpts, eval each, refresh report.
# Per 2026-11-26 user order: eval every 10k steps. Per 2026-11-09: serial/-t4/nice19/CPU.
# Gate: step avg5 < 8500ms (blockwise FP8 baseline ~7.9s + power wall 0x4; 7400ms unreachable).
# Usage: setsid bash baize_l1_autoqueue_continuous.sh > /tmp/baize_l1_autoq_daemon.log 2>&1 < /dev/null &
set -uo pipefail
export CUDA_VISIBLE_DEVICES=''
export OMP_NUM_THREADS=4
export PYTHONPATH="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/p6_tf5:${PYTHONPATH:-}"
export PYTHONNOUSERSITE=1
export HF_DATASETS_CACHE="/nas_train/app.e0031982/hf_cache"
export HF_HOME="/nas_train/app.e0031982/.cache"
export HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 TRANSFORMERS_OFFLINE=1

GATE_MS=8500
POLL_SEC=300
EXP_BASE=/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b
CKPT_BASE=$EXP_BASE/checkpoints
RES_DIR=$EXP_BASE/lm_eval_results
GGUF_DIR=/nas_train/app.e0031982/models/baize2b_gguf
CONVERTER=/nas_train/app.e0031982/code/BaiZe-ISEDA2027/convert_mcore_to_hf.py
CHECK_ROPE=/nas_train/app.e0031982/code/super_intelligence_2035/code/baize-llm/scripts/check_rope.py
GGUF_SCRIPT=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/pretrain_cpu_eval_gguf/01_convert_hf_to_gguf.sh
LMEVAL_SCRIPT=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/pretrain_cpu_eval_gguf/gguf_lmeval_run.py
REPORT_GEN=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/gen_llamacpp_scaling_report.py
REPORT_OUT=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/reports/report_pretrain_llamacpp_scaling_zh.html
PY=/nas_train/app.e0031982/miniforge3/envs/py310/bin/python
SERVER=/nas_train/app.e0031982/code/llama.cpp/build/bin/llama-server
TASKS="arc_challenge,arc_easy,boolq,hellaswag,openbookqa,piqa,sciq,winogrande"
PORT=8191
TRAIN_LOG=/tmp/baize_s1_baize2b_worker.log
MASTER_LOG=/tmp/baize_s1_baize2b_master.log
LOG=/tmp/baize_l1_autoqueue_continuous.log

ts() { date '+%Y-%m-%d %H:%M:%S'; }
find_train_pid() { pgrep -f "pretrain_launcher.*baize2b" 2>/dev/null | head -1; }

check_train_health() {
  local pid; pid=$(find_train_pid)
  if [ -z "$pid" ]; then echo "$(ts) [WARN] no train PID — deferring" | tee -a "$LOG"; return 1; fi
  local avg_ms; avg_ms=$(tail -50 "$TRAIN_LOG" 2>/dev/null | grep 'elapsed time per iteration' | tail -5 | grep -oP 'elapsed time per iteration \(ms\): \K[0-9.]+' | awk '{s+=$1;n++} END{if(n>0) printf "%.0f", s/n; else print "9999"}')
  if [ "$avg_ms" = "9999" ]; then
    avg_ms=$(tail -80 "$MASTER_LOG" 2>/dev/null | grep -oP 'Step Time : \K[0-9.]+' | tail -5 | awk '{s+=$1;n++} END{if(n>0) printf "%.0f", s/n*1000; else print "9999"}')
  fi
  if [ "$avg_ms" = "9999" ]; then
    local remote_steps
    remote_steps=$(ssh -o ConnectTimeout=5 -o BatchMode=yes 10.239.2.12 "tail -80 /tmp/baize_s1_baize2b_master.log 2>/dev/null | grep -oP 'Step Time : \\K[0-9.]+' | tail -5" 2>/dev/null)
    [ -n "$remote_steps" ] && avg_ms=$(printf '%s\n' "$remote_steps" | awk '{s+=$1;n++} END{if(n>0) printf "%.0f", s/n*1000; else print "9999"}')
  fi
  local avg_int=${avg_ms%.*}
  echo "$(ts) [gate] PID=$pid step_avg5=${avg_ms}ms (gate ${GATE_MS}ms)" | tee -a "$LOG"
  [ "${avg_int:-9999}" -le "$GATE_MS" ] 2>/dev/null
}

pkill_server() {
  local pid; pid=$(pgrep -f "llama-server.*--port $PORT" 2>/dev/null | head -1)
  [ -n "$pid" ] && { kill "$pid" 2>/dev/null; sleep 3; kill -9 "$pid" 2>/dev/null; sleep 1; }
}

start_server() {
  pkill_server
  setsid nice -n 19 "$SERVER" -m "$1" -t 4 -c 4096 --parallel 2 --host 127.0.0.1 --port "$PORT" --no-warmup --temp 0 --top-k 1 --seed 1234 --no-jinja --chat-template chatml > /tmp/baize_server_continuous.log 2>&1 < /dev/null &
  local i=0
  while [ $i -lt 60 ]; do curl -s -m 2 "http://127.0.0.1:$PORT/health" 2>/dev/null | grep -q '"ok"' && return 0; sleep 2; i=$((i+1)); done
  echo "$(ts) [FAIL] server timeout" | tee -a "$LOG"; return 1
}

eval_one_ckpt() {
  local iter=$1
  local iter_padded; iter_padded=$(printf '%07d' "$iter")
  local ckpt_dir="$CKPT_BASE/iter_$iter_padded"
  local hf_dir="$EXP_BASE/hf_iter_$iter"
  local gguf_out="$GGUF_DIR/bz2b-${iter}-f16.gguf"
  local out_dir="$RES_DIR/gguf_iter_${iter}_fixed_8set"
  echo "$(ts) ===== eval iter $iter =====" | tee -a "$LOG"
  [ -f "$out_dir/results.json" ] && { echo "$(ts) [skip] already evaluated" | tee -a "$LOG"; return 0; }
  [ ! -d "$ckpt_dir" ] && { echo "$(ts) [skip] ckpt not on disk" | tee -a "$LOG"; return 1; }
  check_train_health || { echo "$(ts) [defer] step > gate, will retry next poll" | tee -a "$LOG"; return 1; }
  # Phase 1: HF export
  if [ -f "$hf_dir/model.safetensors" ]; then echo "$(ts) [1/6] [skip] HF exists" | tee -a "$LOG"; else
    echo "$(ts) [1/6] mcore -> HF ..." | tee -a "$LOG"
    nice -n 19 "$PY" "$CONVERTER" --arch hybrid --ckpt-dir "$ckpt_dir" --output-dir "$hf_dir" 2>&1 | tee -a "$LOG"
    [ -f "$hf_dir/model.safetensors" ] || { echo "$(ts) [FAIL] HF export" | tee -a "$LOG"; return 1; }
    echo "$(ts) [1/6] HF DONE" | tee -a "$LOG"; fi
  # Phase 2: Patch config
  echo "$(ts) [2/6] Patch config.json ..." | tee -a "$LOG"
  nice -n 19 "$PY" - "$hf_dir/config.json" <<'PYEOF' 2>&1 | tee -a "$LOG"
import json, sys
c = json.load(open(sys.argv[1]))
c["max_position_embeddings"] = 1048576
c["rope_theta"] = 1000000
c["rope_scaling"] = None
if "mamba_dt_limit" in c: del c["mamba_dt_limit"]; print("  removed mamba_dt_limit")
json.dump(c, open(sys.argv[1], "w"), indent=2, ensure_ascii=False)
print(f"  max_pos={c['max_position_embeddings']}, rope_theta={c['rope_theta']}")
PYEOF
  # Phase 3: check_rope
  echo "$(ts) [3/6] check_rope ..." | tee -a "$LOG"
  [ -f "$CHECK_ROPE" ] && nice -n 19 "$PY" "$CHECK_ROPE" "$hf_dir/config.json" 2>&1 | tee -a "$LOG" || echo "  [warn] skip" | tee -a "$LOG"
  # Phase 4: GGUF F16
  if [ -s "$gguf_out" ]; then echo "$(ts) [4/6] [skip] GGUF exists" | tee -a "$LOG"; else
    echo "$(ts) [4/6] HF -> GGUF F16 ..." | tee -a "$LOG"
    mkdir -p "$GGUF_DIR"
    nice -n 19 bash "$GGUF_SCRIPT" "$hf_dir" "$gguf_out" f16 2>&1 | tee -a "$LOG"
    [ -s "$gguf_out" ] || { echo "$(ts) [FAIL] GGUF" | tee -a "$LOG"; return 1; }
    echo "$(ts) [4/6] GGUF DONE" | tee -a "$LOG"; fi
  # Phase 5: Eval
  echo "$(ts) [5/6] eval (limit=100, -t4, nice19)" | tee -a "$LOG"
  start_server "$gguf_out" || { echo "$(ts) [FAIL] server" | tee -a "$LOG"; return 1; }
  mkdir -p "$out_dir"
  nice -n 19 "$PY" "$LMEVAL_SCRIPT" --base-url "http://127.0.0.1:$PORT" --hf-dir "$hf_dir" --output "$out_dir" --tasks "$TASKS" --limit 100 --parallel 2 --batch-size 32 --gguf "$gguf_out" 2>&1 | grep -vE 'gguf-ll:|it/s' | tee -a "$LOG"
  pkill_server
  if [ -f "$out_dir/results.json" ]; then
    echo "$(ts) [5/6] results.json OK" | tee -a "$LOG"
    "$PY" - "$out_dir/results.json" <<'PYEOF2' 2>&1 | tee -a "$LOG"
import sys, json
d = json.load(open(sys.argv[1])); r = d.get("results", {})
NORM = {"arc_challenge","arc_easy","hellaswag","openbookqa","piqa","sciq"}
scores = []
for k in ["arc_challenge","arc_easy","boolq","hellaswag","openbookqa","piqa","sciq","winogrande"]:
    v = r.get(k, {}); s = v.get("acc_norm") if k in NORM else None
    if s is None: s = v.get("acc")
    if s is not None: scores.append(s); print(f"  {k}: {s:.4f}")
if scores: print(f"  harness_avg = {sum(scores)/len(scores):.4f}")
PYEOF2
  else echo "$(ts) [FAIL] no results.json" | tee -a "$LOG"; return 1; fi
  # Cleanup old GGUFs (keep latest only)
  local latest; latest=$(ls -t "$GGUF_DIR"/bz2b-*-f16.gguf 2>/dev/null | head -1)
  for old in "$GGUF_DIR"/bz2b-*-f16.gguf; do [ "$old" = "$latest" ] && continue; [ -f "$old" ] && rm -f "$old" && echo "$(ts) [cleanup] rm $(basename "$old")" | tee -a "$LOG"; done
  echo "$(ts) ===== iter $iter DONE =====" | tee -a "$LOG"
  return 0
}

echo "$(ts) continuous L1 autoqueue started (gate=${GATE_MS}ms, 10k interval)" | tee "$LOG"
while true; do
  for ckpt_dir in $(ls -d "${CKPT_BASE}"/iter_0*000 2>/dev/null | sort); do
    iter_str=$(basename "$ckpt_dir" | grep -oP 'iter_\K\d+')
    iter=$((10#$iter_str))
    [ $((iter % 10000)) -ne 0 ] && continue
    eval_one_ckpt "$iter" || true
  done
  echo "$(ts) refreshing report ..." | tee -a "$LOG"
  BAIZE_REPORT_PATH="$REPORT_OUT" nice -n 19 "$PY" "$REPORT_GEN" 2>&1 | tail -3 | tee -a "$LOG"
  echo "$(ts) sleeping ${POLL_SEC}s ..." | tee -a "$LOG"
  sleep "$POLL_SEC"
done
