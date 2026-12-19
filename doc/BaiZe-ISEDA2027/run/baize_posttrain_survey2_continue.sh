#!/usr/bin/env bash
# baize_posttrain_survey2_continue.sh
# 2026-12-09 Continuation of survey2 rerun after PID 1300732 died.
# Picks up from Qwen3.5-4B codegen (batch 2026_1209_145301, in progress).
# Then runs: Qwen3.5-9B → Gemma-4-E4B → Granite-4.2-8B

set -uo pipefail

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
EDA_BASE="/nas_data/app.e0031982/code/eda_fastmcp"
RESULTS_DIR="/nas_data/app.e0031982/posttrain_5run_eval"
MODELS_DIR="/nas_data/app.e0031982/models"
VENV_PY="$EDA_BASE/.venv/bin/python"
BENCHMARK="/nas_data/app.e0031982/code/EDA-Eval-Framework/benchmarks/EDA-Eval-pyAether/EDA-Eval-pyAether-158.jsonl"
CLINE_MCP_MASTER="$RUN_DIR/cline_mcp_settings.master.json"

GPU=4
PORT=8097
ORCH_LOG="/tmp/survey2_continue.log"
SERVE_TIMEOUT=600
VLLM_VENV="/tmp/vllm_local_venv"

# Qwen3.5-4B codegen batch (in progress when script starts)
QWEN35_4B_BATCH="2026_1209_145301"

log() { echo "[$(date '+%F %T')] $*" | tee -a "$ORCH_LOG"; }

kill_serve_on_port() {
  local port=$1
  local pids=$(lsof -ti :$port 2>/dev/null || true)
  if [ -n "$pids" ]; then
    log "Killing serve on port $port (PIDs: $pids)"
    kill -9 $pids 2>/dev/null || true
    sleep 3
  fi
}

kill_serve_on_gpu() {
  local gpu=$1
  local pids=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $gpu 2>/dev/null | grep -v '^$' || true)
  if [ -n "$pids" ]; then
    log "Killing GPU$gpu serves (PIDs: $(echo $pids | tr '\n' ' '))"
    for p in $pids; do
      kill -9 $p 2>/dev/null || true
    done
    sleep 5
  fi
}

wait_for_serve() {
  local port=$1
  local model_name=$2
  local max_wait=$SERVE_TIMEOUT
  local waited=0
  log "Waiting for serve on :$port (model=$model_name, max ${max_wait}s)..."
  while [ $waited -lt $max_wait ]; do
    local resp=$(curl -s -m 5 "http://127.0.0.1:$port/v1/models" 2>/dev/null || true)
    if echo "$resp" | python3 -c "import json,sys; d=json.load(sys.stdin); [m for m in d['data']]" 2>/dev/null; then
      log "Serve UP on :$port after ${waited}s"
      return 0
    fi
    sleep 10
    waited=$((waited + 10))
  done
  log "ERROR: serve on :$port not ready after ${max_wait}s"
  return 1
}

wait_for_codegen_done() {
  local max_wait=14400
  local waited=0
  log "Waiting for codegen (cline processes) to finish..."
  while [ $waited -lt $max_wait ]; do
    local n_cline=$(pgrep -f 'timeout 2500 cline' 2>/dev/null | wc -l)
    if [ "$n_cline" -eq 0 ]; then
      log "Codegen finished (no cline processes)."
      return 0
    fi
    if [ $((waited % 300)) -eq 0 ] && [ $waited -gt 0 ]; then
      log "Still waiting... $n_cline cline processes running (${waited}s elapsed)"
    fi
    sleep 30
    waited=$((waited + 30))
  done
  log "WARN: codegen still running after ${max_wait}s — proceeding anyway"
  return 1
}

serve_vllm() {
  local model_dir=$1
  local served_name=$2
  local gpu=$3
  local parser=$4
  shift 4
  local extra="$@"

  local log_file="/tmp/vllm_survey_${served_name}_gpu${gpu}_${PORT}_continue.log"

  export CUDA_VISIBLE_DEVICES="$gpu"

  log "Starting vLLM (local venv): model=$model_dir name=$served_name gpu=$gpu parser=$parser"
  setsid "$VLLM_VENV/bin/python" -m vllm.entrypoints.openai.api_server \
    --model "$model_dir" \
    --served-model-name "$served_name" \
    --host 0.0.0.0 --port "$PORT" \
    --max-model-len 32768 \
    --max-num-seqs 8 \
    --dtype bfloat16 \
    --gpu-memory-utilization 0.85 \
    --enable-auto-tool-choice \
    --tool-call-parser "$parser" \
    $extra \
    > "$log_file" 2>&1 < /dev/null &
  log "vLLM PID: $!"
}

score_eval() {
  local label=$1
  local jsonl=$2

  local run_out="$RESULTS_DIR/${label}_survey/rerun1"
  mkdir -p "$run_out"

  if [ ! -f "$jsonl" ]; then
    log "[$label] FATAL: JSONL not found: $jsonl"
    return 3
  fi

  cp "$jsonl" "$run_out/completed_code_generation.jsonl"
  local n_code=$(wc -l < "$jsonl" 2>/dev/null || echo 0)
  log "[$label] generated $n_code code entries"

  log "[$label] eval starting..."
  local eval_marker="$run_out/.eval_start"
  touch "$eval_marker"
  local eval_fw_dir="/nas_data/app.e0031982/code/EDA-Eval-Framework"
  cd "$EDA_BASE"
  export PYTHON="$VENV_PY"
  PYTHON="$VENV_PY" "$VENV_PY" scripts/run_eval.py --generations "$jsonl" --benchmark "$BENCHMARK" > "$run_out/eval.log" 2>&1
  local eval_rc=$?
  log "[$label] eval done (rc=$eval_rc)"

  local eval_fw_out="$eval_fw_dir/output_evaluation"
  local fr=$(find "$eval_fw_out" -name 'final_report*.json' -newer "$eval_marker" 2>/dev/null | head -1)
  local pass_rate="N/A"
  if [ -n "$fr" ]; then
    cp "$fr" "$run_out/final_report.json"
    pass_rate=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));m=d.get('metrics',{});print(m.get('pass_rate', d.get('pass_rate', d.get('pass@1','N/A'))))" 2>/dev/null)
    log "=========================================="
    log "  $label Survey Rerun Pass@1: $pass_rate"
    log "=========================================="
  else
    log "[$label] WARN: no final_report.json"
  fi

  echo "$pass_rate"
}

save_summary() {
  local label=$1
  local model_path=$2
  local served_name=$3
  local endpoint=$4
  local gpu=$5
  local parser=$6
  local engine=$7
  local run_out="$RESULTS_DIR/${label}_survey/rerun1"
  local summary_file="$RUN_DIR/baseline_${label}_survey_rerun1_summary.json"
  local pertask_file="$RUN_DIR/baseline_${label}_survey_rerun1_pertask.jsonl"

  local pass_rate="N/A"
  local n_pass=0
  local n_tasks=158
  if [ -f "$run_out/final_report.json" ]; then
    pass_rate=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));m=d.get('metrics',{});print(m.get('pass_rate',0))" 2>/dev/null || echo 0)
    n_pass=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));s=d.get('summary',{});print(s.get('total_correct_completions',0))" 2>/dev/null || echo 0)
    n_tasks=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));s=d.get('summary',{});print(s.get('total_problems_evaluated',158))" 2>/dev/null || echo 158)
  fi

  python3 -c "
import json
summary = {
    'arm': '${label}_survey_rerun1',
    'model': '$model_path'.split('/')[-1],
    'model_path': '$model_path',
    'served_model_name': '$served_name',
    'endpoint': '$endpoint',
    'gpu': 'GPU${gpu}(:${PORT})',
    'parser': '$parser',
    'serving_engine': '$engine',
    'run': 1,
    'n_tasks': $n_tasks,
    'n_pass': $n_pass,
    'pass_rate_pct': round(float('$pass_rate') * 100, 2) if '$pass_rate' != 'N/A' else 'N/A',
    'pass_rate_fraction': float('$pass_rate') if '$pass_rate' != 'N/A' else 'N/A',
    'caliber': 'A0_base_ragfix (has-RAG :9003 + sandbox reachable + no_sandbox prompt + cline harness + PreToolUse hook + -p 8 -n + 158 tasks + Pass@1 + 2500s + 1-run)',
    'timestamp': '$(date -Iseconds)',
}
json.dump(summary, open('$summary_file','w'), indent=2, ensure_ascii=False)
print(json.dumps(summary, indent=2))
"
  log "[$label] summary saved: $summary_file"

  if [ -f "$run_out/completed_code_generation.jsonl" ]; then
    cp "$run_out/completed_code_generation.jsonl" "$pertask_file"
    log "[$label] pertask saved: $pertask_file"
  fi
}

setup_cline_data() {
  local label=$1
  local model_id=$2
  local endpoint=$3
  local iso_data_dir="/tmp/cline_survey_${label}"
  mkdir -p "$iso_data_dir/settings"
  cp "$CLINE_MCP_MASTER" "$iso_data_dir/settings/cline_mcp_settings.json" 2>/dev/null || true

  python3 -c "
import json
cfg = {'version':1,'lastUsedProvider':'openai-compatible','providers':{'openai-compatible':{'settings':{'provider':'openai-compatible','apiKey':'dummy-key','model':'$model_id','baseUrl':'$endpoint'},'updatedAt':'2026-12-09T06:00:00.000Z','tokenSource':'migration'}}}
json.dump(cfg, open('$iso_data_dir/settings/providers.json','w'), indent=2)
"

  local served_info=$(curl -s -m 8 "$endpoint/models" 2>/dev/null || true)
  local served_id=$(echo "$served_info" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['data'][0]['id'])" 2>/dev/null || echo "UNKNOWN")
  log "[B1] served id: $served_id"

  local pf_model=$(python3 -c "import json;d=json.load(open('$iso_data_dir/settings/providers.json'));print(d['providers']['openai-compatible']['settings']['model'])" 2>/dev/null)
  log "[preflight] providers.json model=$pf_model baseUrl=$endpoint"

  case "$endpoint" in
    *localhost*|*127.0.0.1*) : ;;
    *) log "[PREFLIGHT FATAL] baseUrl=$endpoint is NOT local! Aborting."; return 4 ;;
  esac
  if [ "$pf_model" != "$served_id" ]; then
    log "[PREFLIGHT FATAL] model mismatch! Aborting."; return 4
  fi
  log "[PREFLIGHT] PASS"
  echo "$iso_data_dir"
}

run_codegen() {
  local label=$1
  local iso_data_dir=$2
  local batch_id="${label}_survey_rerun_$(date '+%Y_%m%d_%H%M%S')"
  local run_out="$RESULTS_DIR/${label}_survey/rerun1"
  mkdir -p "$run_out"

  log "[$label] codegen starting..."
  cd "$EDA_BASE"
  export PYTHON="$VENV_PY"
  export PATH="$HOME/.bun/bin:$PATH"
  export CLI_DATA_DIR="$iso_data_dir"
  export BATCH_ID="$batch_id"
  bash scripts/run_cline_script.sh -p 8 -n > "$run_out/codegen.log" 2>&1
  local codegen_rc=$?
  log "[$label] codegen done (rc=$codegen_rc)"

  local jsonl="$HOME/eda_code_eval/completed_code_generation_${batch_id}.jsonl"
  if [ ! -f "$jsonl" ]; then
    jsonl=$(ls -t "$HOME/eda_code_eval/completed_code_generation_${label}_survey_"*.jsonl 2>/dev/null | head -1)
  fi
  if [ ! -f "$jsonl" ]; then
    local cg_ts=$(grep -oP '生成代码文件:\s+\Kcode_generation_\S+\.jsonl' "$run_out/codegen.log" 2>/dev/null | head -1 | sed 's/code_generation_//; s/\.jsonl//')
    [ -n "$cg_ts" ] && jsonl="$HOME/eda_code_eval/completed_code_generation_${cg_ts}.jsonl"
  fi
  if [ ! -f "$jsonl" ]; then
    jsonl=$(grep -oP '输出文件: \K\S+' "$run_out/codegen.log" 2>/dev/null | head -1)
  fi
  if [ ! -f "$jsonl" ]; then
    jsonl=$(ls -t "$HOME/eda_code_eval/completed_code_generation_"*.jsonl 2>/dev/null | head -1)
  fi

  echo "$jsonl"
}

serve_eval_score_kill() {
  local label=$1
  local model_dir=$2
  local served_name=$3
  local engine=$4
  local parser=$5
  shift 5
  local extra_args="$@"

  log "========== START: $label =========="

  kill_serve_on_port "$PORT"
  kill_serve_on_gpu "$GPU"
  sleep 3

  serve_vllm "$model_dir" "$served_name" "$GPU" "$parser" $extra_args

  if ! wait_for_serve "$PORT" "$served_name"; then
    log "[$label] SERVE FAILED — saving infra-fail summary"
    save_summary "$label" "$model_dir" "$served_name" "http://127.0.0.1:$PORT/v1" "$GPU" "$parser" "$engine"
    kill_serve_on_port "$PORT"
    kill_serve_on_gpu "$GPU"
    log "========== END (FAIL): $label =========="
    return 1
  fi

  local iso_dir=$(setup_cline_data "$label" "$served_name" "http://127.0.0.1:$PORT/v1")
  if [ $? -ne 0 ]; then
    log "[$label] preflight failed — skipping"
    kill_serve_on_port "$PORT"
    kill_serve_on_gpu "$GPU"
    return 1
  fi

  local jsonl=$(run_codegen "$label" "$iso_dir")
  log "[$label] jsonl: $jsonl"

  local pass_rate=$(score_eval "$label" "$jsonl")

  save_summary "$label" "$model_dir" "$served_name" "http://127.0.0.1:$PORT/v1" "$GPU" "$parser" "$engine"

  kill_serve_on_port "$PORT"
  kill_serve_on_gpu "$GPU"

  log "========== END: $label (pass_rate=$pass_rate) =========="
}

# =====================================================================
# MAIN
# =====================================================================

log "================================================================"
log "Survey2 Continue Started at $(date '+%F %T')"
log "================================================================"

# --- 0. Wait for Qwen3.5-4B codegen (batch $QWEN35_4B_BATCH) to finish ---
log "Step 0: Waiting for Qwen3.5-4B codegen (batch $QWEN35_4B_BATCH)..."
wait_for_codegen_done

# Score Qwen3.5-4B
QWEN35_4B_JSONL="$HOME/eda_code_eval/completed_code_generation_${QWEN35_4B_BATCH}.jsonl"
if [ ! -f "$QWEN35_4B_JSONL" ]; then
  QWEN35_4B_JSONL=$(ls -t "$HOME/eda_code_eval/completed_code_generation_"*.jsonl 2>/dev/null | head -1)
fi
log "Qwen3.5-4B JSONL: $QWEN35_4B_JSONL"
if [ -f "$QWEN35_4B_JSONL" ]; then
  QWEN35_4B_RATE=$(score_eval "qwen3.5-4b" "$QWEN35_4B_JSONL")
  save_summary "qwen3.5-4b" "$MODELS_DIR/Qwen3.5-4B" "qwen3.5-4b" "http://127.0.0.1:8097/v1" "$GPU" "qwen3_coder" "vllm"
  log "Qwen3.5-4B scored: $QWEN35_4B_RATE"
else
  log "Qwen3.5-4B JSONL not found — saving infra-fail"
  save_summary "qwen3.5-4b" "$MODELS_DIR/Qwen3.5-4B" "qwen3.5-4b" "http://127.0.0.1:8097/v1" "$GPU" "qwen3_coder" "vllm"
fi

kill_serve_on_port "$PORT"
kill_serve_on_gpu "$GPU"
sleep 5

# --- 1. Qwen3.5-9B (vLLM local venv, qwen3_coder parser) ---
serve_eval_score_kill \
  "qwen3.5-9b" \
  "$MODELS_DIR/Qwen3.5-9B" \
  "qwen3.5-9b" \
  "vllm" \
  "qwen3_coder"

# --- 2. Gemma-4-E4B (vLLM local venv, gemma4 parser) ---
serve_eval_score_kill \
  "gemma-4-e4b" \
  "$MODELS_DIR/gemma-4-E4B-it" \
  "gemma-4-e4b" \
  "vllm" \
  "gemma4"

# --- 3. Granite-4.2-8B (vLLM local venv, granite4 parser) ---
serve_eval_score_kill \
  "granite-4.2-8b" \
  "$MODELS_DIR/granite-4.2-8b" \
  "granite-4.2-8b" \
  "vllm" \
  "granite4"

# --- 4. Phi-4-mini RETRY with correct parser (phi4_mini_json, not hermes) ---
serve_eval_score_kill \
  "phi-4-mini-v2" \
  "$MODELS_DIR/Phi-4-mini-instruct" \
  "phi-4-mini-v2" \
  "vllm" \
  "phi4_mini_json" \
  "--trust-remote-code"

# --- Cleanup ---
kill_serve_on_port "$PORT"
kill_serve_on_gpu "$GPU"

log "================================================================"
log "Survey2 Continue COMPLETE at $(date '+%F %T')"
log "================================================================"
