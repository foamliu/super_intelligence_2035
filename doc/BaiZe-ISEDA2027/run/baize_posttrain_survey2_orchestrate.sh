#!/usr/bin/env bash
# baize_posttrain_survey2_orchestrate.sh
# 2026-12-09 user order: expand 2-10B model survey
#
# Orchestrates serial serve → eval → score → kill for all remaining models.
# Waits for in-progress Gemma-4-E2B eval (PID 1164104) to finish first.
#
# Models (serial, one GPU at a time):
#   1. Gemma-4-E2B    — eval IN PROGRESS (served :8097 GPU4, vLLM, gemma4 parser)
#   2. Phi-4-mini     — re-serve with hermes parser (was phi4_mini_json → 0% infra)
#   3. Qwen3.5-4B     — SGLang, qwen3_coder parser
#   4. Qwen3.5-9B     — SGLang, qwen3_coder parser
#   5. Gemma-4-E4B    — vLLM, gemma4 parser (SGLang may not support Gemma4)
#   6. Granite-4.2-8B — SGLang, hermes parser
#   7. Ministral-3-8B — SGLang, mistral parser (if downloaded)
#
# GPU: GPU4 for all serves (posttrain own). Never touch GPU0-3 (root) / GPU6-7 (vision).
# Protocol: 158 tasks, Pass@1, 2500s, 1-run, -p 8 -n, same caliber as A0_base_ragfix.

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
ORCH_LOG="/tmp/survey2_orchestrate.log"

log() { echo "[$(date '+%F %T')] $*" | tee -a "$ORCH_LOG"; }

# === Helper: kill serve on port ===
kill_serve_on_port() {
  local port=$1
  local pids=$(lsof -ti :$port 2>/dev/null || true)
  if [ -n "$pids" ]; then
    log "Killing serve on port $port (PIDs: $pids)"
    kill -9 $pids 2>/dev/null || true
    sleep 3
  fi
}

# === Helper: kill all vLLM/sglang on a GPU ===
kill_serve_on_gpu() {
  local gpu=$1
  local pids=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $gpu 2>/dev/null | grep -v '^$' || true)
  if [ -n "$pids" ]; then
    log "Killing GPU$pids serves (PIDs: $(echo $pids | tr '\n' ' '))"
    for p in $pids; do
      kill -9 $p 2>/dev/null || true
    done
    sleep 5
  fi
}

# === Helper: wait for serve to be ready ===
wait_for_serve() {
  local port=$1
  local model_name=$2
  local max_wait=300  # 5 minutes (CUDA init ~100s)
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

# === Helper: run survey eval (codegen + sandbox eval) ===
run_survey_eval() {
  local endpoint=$1
  local model_id=$2
  local label=$3

  local batch_id="${label}_survey_run1_$(date '+%Y_%m%d_%H%M%S')"
  local run_out="$RESULTS_DIR/${label}_survey/run1"
  mkdir -p "$run_out"

  local iso_data_dir="/tmp/cline_survey_${label}"
  mkdir -p "$iso_data_dir/settings"
  cp "$CLINE_MCP_MASTER" "$iso_data_dir/settings/cline_mcp_settings.json" 2>/dev/null || true

  python3 -c "
import json
cfg = {'version':1,'lastUsedProvider':'openai-compatible','providers':{'openai-compatible':{'settings':{'provider':'openai-compatible','apiKey':'dummy-key','model':'$model_id','baseUrl':'$endpoint'},'updatedAt':'2026-12-09T06:00:00.000Z','tokenSource':'migration'}}}
json.dump(cfg, open('$iso_data_dir/settings/providers.json','w'), indent=2)
"

  # B1 identity check
  local served_info=$(curl -s -m 8 "$endpoint/models" 2>/dev/null || true)
  local served_id=$(echo "$served_info" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['data'][0]['id'])" 2>/dev/null || echo "UNKNOWN")
  log "[B1] served id: $served_id"

  local pf_model=$(python3 -c "import json;d=json.load(open('$iso_data_dir/settings/providers.json'));print(d['providers']['openai-compatible']['settings']['model'])" 2>/dev/null)
  local pf_base=$(python3 -c "import json;d=json.load(open('$iso_data_dir/settings/providers.json'));print(d['providers']['openai-compatible']['settings']['baseUrl'])" 2>/dev/null)
  log "[preflight] providers.json model=$pf_model baseUrl=$pf_base"

  case "$pf_base" in
    *localhost*|*127.0.0.1*) : ;;
    *) log "[PREFLIGHT FATAL] baseUrl=$pf_base is NOT local! Aborting."; return 4 ;;
  esac
  if [ "$pf_model" != "$served_id" ]; then
    log "[PREFLIGHT FATAL] model mismatch! Aborting."; return 4
  fi
  log "[PREFLIGHT] PASS"

  # Codegen
  log "[$label] codegen starting..."
  cd "$EDA_BASE"
  export PYTHON="$VENV_PY"
  export PATH="$HOME/.bun/bin:$PATH"
  export CLI_DATA_DIR="$iso_data_dir"
  export BATCH_ID="$batch_id"
  bash scripts/run_cline_script.sh -p 8 -n > "$run_out/codegen.log" 2>&1
  local codegen_rc=$?
  log "[$label] codegen done (rc=$codegen_rc)"

  # Find JSONL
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
    log "[$label] FATAL: no JSONL found"
    return 3
  fi
  if [ "$(basename "$jsonl")" = "completed_code_generation.jsonl" ]; then
    jsonl=$(ls -t "$HOME/eda_code_eval/completed_code_generation_"*.jsonl 2>/dev/null | head -1)
  fi
  cp "$jsonl" "$run_out/completed_code_generation.jsonl"
  log "[$label] jsonl: $jsonl"

  # Count generated .py files
  local n_code=$(wc -l < "$jsonl" 2>/dev/null || echo 0)
  log "[$label] generated $n_code code entries"

  # Sandbox eval
  log "[$label] eval starting..."
  local eval_marker="$run_out/.eval_start"
  touch "$eval_marker"
  local eval_fw_dir="/nas_data/app.e0031982/code/EDA-Eval-Framework"
  PYTHON="$VENV_PY" "$VENV_PY" scripts/run_eval.py --generations "$jsonl" --benchmark "$BENCHMARK" > "$run_out/eval.log" 2>&1
  local eval_rc=$?
  log "[$label] eval done (rc=$eval_rc)"

  # Copy final report
  local eval_fw_out="$eval_fw_dir/output_evaluation"
  local fr=$(find "$eval_fw_out" -name 'final_report*.json' -newer "$eval_marker" 2>/dev/null | head -1)
  if [ -n "$fr" ]; then
    cp "$fr" "$run_out/final_report.json"
    local pass_rate=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));m=d.get('metrics',{});print(m.get('pass_rate', d.get('pass_rate', d.get('pass@1','N/A'))))" 2>/dev/null)
    log "=========================================="
    log "  $label Survey Pass@1: $pass_rate"
    log "=========================================="
  else
    log "[$label] WARN: no final_report.json"
    pass_rate="N/A"
  fi

  echo "$pass_rate"
}

# === Helper: save summary JSON ===
save_summary() {
  local label=$1
  local model_path=$2
  local served_name=$3
  local endpoint=$4
  local gpu=$5
  local parser=$6
  local engine=$7
  local run_out="$RESULTS_DIR/${label}_survey/run1"
  local summary_file="$RUN_DIR/baseline_${label}_survey_run1_summary.json"
  local pertask_file="$RUN_DIR/baseline_${label}_survey_run1_pertask.jsonl"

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
    'arm': '${label}_survey',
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

  # Copy pertask if exists
  if [ -f "$run_out/completed_code_generation.jsonl" ]; then
    cp "$run_out/completed_code_generation.jsonl" "$pertask_file"
    log "[$label] pertask saved: $pertask_file"
  fi
}

# === Helper: serve with SGLang ===
serve_sglang() {
  local model_dir=$1
  local served_name=$2
  local gpu=$3
  local parser=$4
  shift 4
  local extra="$@"

  local conda_py="/nas_data/app.e0031982/miniforge3/envs/py310"
  local log_file="/tmp/sglang_survey_${served_name}_gpu${gpu}_${PORT}.log"

  export CUDA_VISIBLE_DEVICES="$gpu"
  export CUDA_HOME="/usr/local/cuda-13.1"

  log "Starting SGLang: model=$model_dir name=$served_name gpu=$gpu parser=$parser"
  setsid "$conda_py/bin/python" -m sglang.launch_server \
    --model-path "$model_dir" \
    --served-model-name "$served_name" \
    --host 0.0.0.0 --port "$PORT" \
    --mem-fraction-static 0.88 \
    --tool-call-parser "$parser" \
    --context-length 32768 \
    $extra \
    > "$log_file" 2>&1 < /dev/null &
  log "SGLang PID: $!"
}

# === Helper: serve with vLLM ===
serve_vllm() {
  local model_dir=$1
  local served_name=$2
  local gpu=$3
  local parser=$4
  shift 4
  local extra="$@"

  local venv="/nas_data/app.e0031982/venvs/vllm_serve"
  local log_file="/tmp/vllm_survey_${served_name}_gpu${gpu}_${PORT}.log"

  export CUDA_VISIBLE_DEVICES="$gpu"

  log "Starting vLLM: model=$model_dir name=$served_name gpu=$gpu parser=$parser"
  setsid "$venv/bin/python" -m vllm.entrypoints.openai.api_server \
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

# === Helper: full serve → eval → score → kill cycle ===
serve_eval_score_kill() {
  local label=$1
  local model_dir=$2
  local served_name=$3
  local engine=$4
  local parser=$5
  shift 5
  local extra_args="$@"

  log "========== START: $label =========="

  # Kill any previous serve on port
  kill_serve_on_port "$PORT"
  kill_serve_on_gpu "$GPU"
  sleep 2

  # Serve
  if [ "$engine" = "sglang" ]; then
    serve_sglang "$model_dir" "$served_name" "$GPU" "$parser" $extra_args
  else
    serve_vllm "$model_dir" "$served_name" "$GPU" "$parser" $extra_args
  fi

  # Wait for serve
  if ! wait_for_serve "$PORT" "$served_name"; then
    log "[$label] SERVE FAILED — saving infra-fail summary"
    save_summary "$label" "$model_dir" "$served_name" "http://127.0.0.1:$PORT/v1" "$GPU" "$parser" "$engine"
    kill_serve_on_port "$PORT"
    kill_serve_on_gpu "$GPU"
    log "========== END (FAIL): $label =========="
    return 1
  fi

  # Eval
  local pass_rate=$(run_survey_eval "http://127.0.0.1:$PORT/v1" "$served_name" "$label")

  # Score
  save_summary "$label" "$model_dir" "$served_name" "http://127.0.0.1:$PORT/v1" "$GPU" "$parser" "$engine"

  # Kill serve
  kill_serve_on_port "$PORT"
  kill_serve_on_gpu "$GPU"

  log "========== END: $label (pass_rate=$pass_rate) =========="
}

# =====================================================================
# MAIN ORCHESTRATION
# =====================================================================

log "================================================================"
log "Survey2 Orchestration Started at $(date '+%F %T')"
log "================================================================"

# --- Step 1: Wait for in-progress Gemma-4-E2B eval (PID 1164104) ---
GEMMA_EVAL_PID=1164104
log "Step 1: Waiting for Gemma-4-E2B eval (PID $GEMMA_EVAL_PID) to finish..."
while kill -0 $GEMMA_EVAL_PID 2>/dev/null; do
  sleep 30
done
log "Gemma-4-E2B eval finished."

# Also wait for GLM-5.2 rerun2 eval if running
GLM_EVAL_PID=1184616
if kill -0 $GLM_EVAL_PID 2>/dev/null; then
  log "Waiting for GLM-5.2 rerun2 eval (PID $GLM_EVAL_PID) to finish..."
  while kill -0 $GLM_EVAL_PID 2>/dev/null; do
    sleep 30
  done
  log "GLM-5.2 rerun2 eval finished."
fi

# Score Gemma-4-E2B (eval was run by survey_eval.sh, results in run1 dir)
GEMMA_RUN_OUT="$RESULTS_DIR/gemma-4-e2b_survey/run1"
if [ -f "$GEMMA_RUN_OUT/final_report.json" ]; then
  log "Scoring Gemma-4-E2B..."
  save_summary "gemma-4-e2b" "$MODELS_DIR/gemma-4-E2B-it" "gemma-4-e2b" "http://127.0.0.1:8097/v1" "4" "gemma4" "vLLM"
else
  log "Gemma-4-E2B: no final_report.json found — checking if eval script already scored"
  # The survey_eval.sh might still be running its eval phase
  # Try to find final_report from eval framework
  fr=$(find /nas_data/app.e0031982/code/EDA-Eval-Framework/output_evaluation -name 'final_report*.json' -newer "$GEMMA_RUN_OUT/.eval_start" 2>/dev/null | head -1)
  if [ -n "$fr" ]; then
    cp "$fr" "$GEMMA_RUN_OUT/final_report.json"
    save_summary "gemma-4-e2b" "$MODELS_DIR/gemma-4-E2B-it" "gemma-4-e2b" "http://127.0.0.1:8097/v1" "4" "gemma4" "vLLM"
  else
    log "Gemma-4-E2B: eval may still be in sandbox phase — saving incomplete summary"
    save_summary "gemma-4-e2b" "$MODELS_DIR/gemma-4-E2B-it" "gemma-4-e2b" "http://127.0.0.1:8097/v1" "4" "gemma4" "vLLM"
  fi
fi

# Kill Gemma-4-E2B serve (GPU4) to free GPU
kill_serve_on_port 8097
kill_serve_on_gpu 4
sleep 3

# --- Step 2: Phi-4-mini (re-serve with hermes parser, was phi4_mini_json → 0% infra) ---
# Kill old Phi serve on :8096 GPU5
kill_serve_on_port 8096
kill_serve_on_gpu 5
sleep 3

serve_eval_score_kill \
  "phi-4-mini" \
  "$MODELS_DIR/Phi-4-mini-instruct" \
  "phi-4-mini" \
  "vllm" \
  "hermes" \
  "--trust-remote-code"

# --- Step 3: Qwen3.5-4B (SGLang, qwen3_coder parser) ---
serve_eval_score_kill \
  "qwen3.5-4b" \
  "$MODELS_DIR/Qwen3.5-4B" \
  "qwen3.5-4b" \
  "sglang" \
  "qwen3_coder"

# --- Step 4: Qwen3.5-9B (SGLang, qwen3_coder parser) ---
serve_eval_score_kill \
  "qwen3.5-9b" \
  "$MODELS_DIR/Qwen3.5-9B" \
  "qwen3.5-9b" \
  "sglang" \
  "qwen3_coder"

# --- Step 5: Gemma-4-E4B (vLLM, gemma4 parser — SGLang may not support Gemma4) ---
serve_eval_score_kill \
  "gemma-4-e4b" \
  "$MODELS_DIR/gemma-4-E4B-it" \
  "gemma-4-e4b" \
  "vllm" \
  "gemma4"

# --- Step 6: Granite-4.2-8B (SGLang, hermes parser) ---
serve_eval_score_kill \
  "granite-4.2-8b" \
  "$MODELS_DIR/granite-4.2-8b" \
  "granite-4.2-8b" \
  "sglang" \
  "hermes"

# --- Step 7: Ministral-3-8B (if downloaded) ---
MINISTRAL_DIR="$MODELS_DIR/Ministral-3-8B-Instruct-2512"
if [ -d "$MINISTRAL_DIR" ] && [ -n "$(ls -A $MINISTRAL_DIR 2>/dev/null)" ]; then
  # Check if it has model files (not just a partial download)
  if ls "$MINISTRAL_DIR"/*.safetensors 2>/dev/null | grep -q .; then
    serve_eval_score_kill \
      "ministral-3-8b" \
      "$MINISTRAL_DIR" \
      "ministral-3-8b" \
      "sglang" \
      "mistral"
  else
    log "Ministral-3-8B: directory exists but no .safetensors found — SKIP"
  fi
else
  log "Ministral-3-8B: not yet downloaded — SKIP (will be tested when available)"
fi

# --- Cleanup ---
kill_serve_on_port "$PORT"
kill_serve_on_gpu "$GPU"

log "================================================================"
log "Survey2 Orchestration COMPLETE at $(date '+%F %T')"
log "All models processed. Results in $RUN_DIR/baseline_*_survey_run1_summary.json"
log "================================================================"
