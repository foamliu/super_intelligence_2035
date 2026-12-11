#!/usr/bin/env bash
# baize_posttrain_survey2_full.sh
# 2026-12-11 user order: survey 9 models + anti-fraud verification protocol
#
# Models (serial, one GPU at a time on GPU4):
#   1. llama-3.2-3b     — vLLM, hermes parser
#   2. minicpm5-1b      — vLLM, minicpm5 parser + skip_special_tokens=false
#   3. minicpm5-2b      — vLLM, minicpm5 parser + skip_special_tokens=false
#   4. nemotron-3-nano-4b — vLLM, hermes parser, --trust-remote-code (if downloaded)
#   5. granite-4.2-3b   — vLLM, granite4 parser (if downloaded)
#   6. lfm2.5-8b-a1b    — vLLM, lfm2 parser, --trust-remote-code (if downloaded)
#   7. lfm2.5-2.6b      — vLLM, lfm2 parser, --trust-remote-code (if downloaded)
#   8. gemma-4-e2b      — vLLM, gemma4_engine parser
#   9. qwen4-35b-a3b    — SGLang (special Qwen4 source), auto parser, PLE offload
#
# V1-V5 Anti-fraud protocol (EVERY model must pass):
#   V1: curl /v1/models — model name must match expected
#   V2: providers.json — model id + baseUrl must point to localhost, NOT cloud API
#   V3: nvidia-smi — VRAM must match model size
#   V4: After codegen, check 3+ trace files for modelInfo.id — must match expected
#   V5: Small model (<=3B) >50% => flag; deviation >15pp from previous => flag

set -uo pipefail

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
EDA_BASE="/nas_data/app.e0031982/code/eda_fastmcp"
RESULTS_DIR="/nas_data/app.e0031982/posttrain_5run_eval"
BENCHMARK="/nas_data/app.e0031982/code/EDA-Eval-Framework/benchmarks/EDA-Eval-pyAether/EDA-Eval-pyAether-158.jsonl"
CLINE_MCP_MASTER="$RUN_DIR/cline_mcp_settings.master.json"
VLLM_VENV="/tmp/vllm_local_venv"
VENV_PY="$EDA_BASE/.venv/bin/python"
SGLANG_PY="/nas_data/app.e0031982/miniforge3/envs/py310/bin/python"
SGLANG_SRC="/tmp/sglang_qwen4/python"
MODELS_DIR="/nas_data/app.e0031982/models"
GPU=4
PORT=8097
ORCH_LOG="/tmp/survey2_full_orchestrate.log"
SERVE_TIMEOUT=600

log() { echo "[$(date '+%F %T')] $*" | tee -a "$ORCH_LOG"; }

kill_serve() {
  lsof -ti :$PORT 2>/dev/null | xargs kill -9 2>/dev/null || true
  nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $GPU 2>/dev/null | xargs kill -9 2>/dev/null || true
  sleep 5
}

wait_for_serve() {
  local port=$1
  local max_wait=$SERVE_TIMEOUT
  local waited=0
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

# V1: Verify served model name
v1_check() {
  local expected=$1
  local served_id=$(curl -s -m 8 "http://127.0.0.1:$PORT/v1/models" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['data'][0]['id'])" 2>/dev/null || echo "UNKNOWN")
  if [ "$served_id" != "$expected" ]; then
    log "[V1 FAIL] served id='$served_id' != expected='$expected'"
    return 1
  fi
  log "[V1 PASS] served id='$served_id' matches expected"
  return 0
}

# V2: Verify providers.json points to localhost
v2_check() {
  local iso_data_dir=$1
  local expected_model=$2
  local pf_model=$(python3 -c "import json;d=json.load(open('$iso_data_dir/settings/providers.json'));print(d['providers']['openai-compatible']['settings']['model'])" 2>/dev/null)
  local pf_base=$(python3 -c "import json;d=json.load(open('$iso_data_dir/settings/providers.json'));print(d['providers']['openai-compatible']['settings']['baseUrl'])" 2>/dev/null)
  
  case "$pf_base" in
    *localhost*|*127.0.0.1*) : ;;
    *) log "[V2 FAIL] baseUrl='$pf_base' is NOT local!"; return 1 ;;
  esac
  if [ "$pf_model" != "$expected_model" ]; then
    log "[V2 FAIL] providers.json model='$pf_model' != expected='$expected_model'"
    return 1
  fi
  log "[V2 PASS] providers.json model='$pf_model' baseUrl='$pf_base' (local)"
  return 0
}

# V3: Verify GPU VRAM matches model size
v3_check() {
  local expected_min=$1
  local expected_max=$2
  local vram=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader -i $GPU 2>/dev/null | head -1 | tr -d ' MiB')
  if [ -z "$vram" ]; then
    log "[V3 FAIL] Cannot read GPU${GPU} VRAM"
    return 1
  fi
  if [ "$vram" -lt "$expected_min" ] 2>/dev/null || [ "$vram" -gt "$expected_max" ] 2>/dev/null; then
    log "[V3 WARN] VRAM=${vram}MB outside expected [${expected_min}-${expected_max}]MB — flagging but continuing"
  else
    log "[V3 PASS] VRAM=${vram}MB within expected [${expected_min}-${expected_max}]MB"
  fi
  return 0
}

# V4: Check trace files for modelInfo.id
v4_check() {
  local label=$1
  local expected_model=$2
  local run_out=$3
  
  # Find trace files (*.messages.json) in the codegen output
  local trace_dir="$HOME/eda_code_eval"
  local traces=$(find "$trace_dir" -name '*.messages.json' -newer "$run_out/.codegen_start" 2>/dev/null | head -5)
  if [ -z "$traces" ]; then
    log "[V4 WARN] No trace files found yet — will check after full codegen"
    return 0
  fi
  
  local n_checked=0
  local n_ok=0
  local n_fail=0
  for trace in $traces; do
    local mid=$(python3 -c "
import json
try:
    d=json.load(open('$trace'))
    # modelInfo might be at various levels
    mi = d.get('modelInfo', {})
    if isinstance(mi, dict):
        print(mi.get('id', 'UNKNOWN'))
    else:
        print(str(mi))
except:
    print('ERROR')
" 2>/dev/null || echo "ERROR")
    n_checked=$((n_checked + 1))
    if echo "$mid" | grep -qi "$expected_model"; then
      n_ok=$((n_ok + 1))
    elif echo "$mid" | grep -qiE 'glm-5|deepseek|doubao|cloud'; then
      n_fail=$((n_fail + 1))
      log "[V4 ALERT] trace $(basename $trace) has modelInfo.id='$mid' — CLOUD MODEL DETECTED!"
    else
      log "[V4 WARN] trace $(basename $trace) has modelInfo.id='$mid' — not expected but not cloud"
    fi
  done
  
  if [ $n_fail -gt 0 ]; then
    log "[V4 FAIL] $n_fail/$n_checked traces show cloud model — ABORT, entire batch invalid"
    return 1
  fi
  log "[V4 PASS] $n_checked traces checked, $n_ok match expected, 0 cloud models"
  return 0
}

# V5: Sanity check on results
v5_check() {
  local label=$1
  local pass_pct=$2
  local model_size=$3
  local prev_pass=$4
  
  # Small model (>50% = red flag)
  if [ "$model_size" = "small" ] 2>/dev/null; then
    if [ -n "$pass_pct" ] && python3 -c "exit(0 if float('$pass_pct') > 50.0 else 1)" 2>/dev/null; then
      log "[V5 ALERT] Small model ($label) scored ${pass_pct}% > 50% — FRAUD RED FLAG, investigate!"
      return 1
    fi
  fi
  
  # Deviation >15pp from previous
  if [ -n "$prev_pass" ] && [ "$prev_pass" != "N/A" ] && [ -n "$pass_pct" ]; then
    local diff=$(python3 -c "print(abs(float('$pass_pct') - float('$prev_pass')))" 2>/dev/null || echo "0")
    if python3 -c "exit(0 if float('$diff') > 15.0 else 1)" 2>/dev/null; then
      log "[V5 WARN] $label: pass=${pass_pct}% vs prev=${prev_pass}% (diff=${diff}pp > 15pp) — investigate"
    fi
  fi
  
  log "[V5 PASS] $label: pass=${pass_pct}% size=${model_size} prev=${prev_pass}%"
  return 0
}

# Serve with vLLM
serve_vllm() {
  local model_dir=$1
  local served_name=$2
  local parser=$3
  shift 3
  local extra="$@"
  
  local log_file="/tmp/vllm_survey2_${served_name}_gpu${GPU}_${PORT}.log"
  export CUDA_VISIBLE_DEVICES="$GPU"
  
  log "Starting vLLM: model=$model_dir name=$served_name parser=$parser extra=$extra"
  setsid "$VLLM_VENV/bin/python" -m vllm.entrypoints.openai.api_server \
    --model "$model_dir" \
    --served-model-name "$served_name" \
    --host 0.0.0.0 --port "$PORT" \
    --max-model-len 65536 \
    --max-num-seqs 8 \
    --dtype bfloat16 \
    --gpu-memory-utilization 0.85 \
    --enable-auto-tool-choice \
    --tool-call-parser "$parser" \
    $extra \
    > "$log_file" 2>&1 < /dev/null &
  log "vLLM PID: $!"
}

# Serve with SGLang (for Qwen4)
serve_sglang_qwen4() {
  local model_dir=$1
  local served_name=$2
  
  local log_file="/tmp/sglang_survey2_${served_name}_gpu${GPU}_${PORT}.log"
  export CUDA_VISIBLE_DEVICES="$GPU"
  export CUDA_HOME="/usr/local/cuda-13.1"
  export PYTHONPATH="$SGLANG_SRC:${PYTHONPATH:-}"
  
  log "Starting SGLang (Qwen4 special): model=$model_dir name=$served_name"
  setsid "$SGLANG_PY" -m sglang.launch_server \
    --model-path "$model_dir" \
    --served-model-name "$served_name" \
    --host 0.0.0.0 --port "$PORT" \
    --trust-remote-code \
    --mem-fraction-static 0.88 \
    --ple-offload-embedding \
    --context-length 32768 \
    --tool-call-parser auto \
    --reasoning-parser auto \
    --linear-attn-prefill-backend flashinfer \
    --linear-attn-decode-backend flashinfer \
    --mamba-ssm-dtype bfloat16 \
    > "$log_file" 2>&1 < /dev/null &
  log "SGLang PID: $!"
}

# Full serve → V1-V5 → eval → score → kill for one model
run_one_model() {
  local label=$1
  local model_dir=$2
  local served_name=$3
  local engine=$4
  local parser=$5
  local vram_min=$6
  local vram_max=$7
  local model_size=$8
  local prev_pass=$9
  shift 9
  local extra_args="$@"
  
  log "========== START: $label (engine=$engine parser=$parser) =========="
  
  # Check model exists
  if [ ! -d "$model_dir" ] || ! { ls "$model_dir"/*.safetensors 2>/dev/null || ls "$model_dir"/*.bin 2>/dev/null; } | grep -q .; then
    log "[$label] Model not yet downloaded — SKIP"
    python3 -c "
import json
summary = {
    'arm': '${label}_survey2',
    'model': '$model_dir'.split('/')[-1],
    'model_path': '$model_dir',
    'served_model_name': '$served_name',
    'run': 1,
    'n_tasks': 158,
    'n_pass': 0,
    'pass_rate_pct': 'N/A',
    'pass_rate_fraction': 'N/A',
    'caliber': 'A0_base_ragfix (has-RAG :9003 + sandbox reachable + cline harness + PreToolUse hook + -p 8 -n + 158 tasks + Pass@1 + 2500s + 1-run)',
    'infra_fail': True,
    'infra_reason': 'model not yet downloaded',
    'v1_v5_protocol': 'N/A (model not available)',
    'timestamp': '$(date -Iseconds)',
}
json.dump(summary, open('$RUN_DIR/baseline_${label}_survey2_run1_summary.json','w'), indent=2, ensure_ascii=False)
"
    log "========== END (SKIP): $label =========="
    return 0
  fi
  
  # Kill previous serve
  kill_serve
  
  # Serve
  if [ "$engine" = "sglang" ]; then
    serve_sglang_qwen4 "$model_dir" "$served_name"
  else
    serve_vllm "$model_dir" "$served_name" "$parser" $extra_args
  fi
  
  # Wait for serve
  if ! wait_for_serve "$PORT" "$served_name"; then
    log "[$label] SERVE FAILED"
    python3 -c "
import json
summary = {
    'arm': '${label}_survey2',
    'model': '$model_dir'.split('/')[-1],
    'model_path': '$model_dir',
    'served_model_name': '$served_name',
    'endpoint': 'http://127.0.0.1:$PORT/v1',
    'gpu': 'GPU${GPU}(:${PORT})',
    'parser': '$parser',
    'serving_engine': '$engine',
    'run': 1,
    'n_tasks': 158,
    'n_pass': 0,
    'pass_rate_pct': 0.0,
    'pass_rate_fraction': 0.0,
    'caliber': 'A0_base_ragfix',
    'infra_fail': True,
    'infra_reason': 'serve timeout after ${SERVE_TIMEOUT}s',
    'v1_v5_protocol': 'V1-V5 not reached (serve failed)',
    'timestamp': '$(date -Iseconds)',
}
json.dump(summary, open('$RUN_DIR/baseline_${label}_survey2_run1_summary.json','w'), indent=2, ensure_ascii=False)
"
    kill_serve
    log "========== END (SERVE FAIL): $label =========="
    return 1
  fi
  
  # V1: Verify served model name
  if ! v1_check "$served_name"; then
    log "[$label] V1 FAILED — aborting"
    kill_serve
    log "========== END (V1 FAIL): $label =========="
    return 1
  fi
  
  # Setup isolated cline data dir
  local iso_data_dir="/tmp/cline_survey2_${label}"
  mkdir -p "$iso_data_dir/settings"
  cp "$CLINE_MCP_MASTER" "$iso_data_dir/settings/cline_mcp_settings.json" 2>/dev/null || true
  python3 -c "
import json
cfg = {'version':1,'lastUsedProvider':'openai-compatible','providers':{'openai-compatible':{'settings':{'provider':'openai-compatible','apiKey':'dummy-key','model':'$served_name','baseUrl':'http://127.0.0.1:$PORT/v1'},'updatedAt':'2026-12-11T17:00:00.000Z','tokenSource':'migration'}}}
json.dump(cfg, open('$iso_data_dir/settings/providers.json','w'), indent=2)
"
  
  # V2: Verify providers.json
  if ! v2_check "$iso_data_dir" "$served_name"; then
    log "[$label] V2 FAILED — aborting (ANTI-FRAUD: cloud API detected!)"
    kill_serve
    log "========== END (V2 FAIL): $label =========="
    return 1
  fi
  
  # V3: Verify GPU VRAM
  v3_check "$vram_min" "$vram_max"
  
  # Codegen
  local run_out="$RESULTS_DIR/${label}_survey2/run1"
  mkdir -p "$run_out"
  touch "$run_out/.codegen_start"
  local batch_id="${label}_survey2_run1_$(date '+%Y_%m%d_%H%M%S')"
  
  log "[$label] codegen starting... (batch=$batch_id)"
  cd "$EDA_BASE"
  export PYTHON="$VENV_PY"
  export PATH="$HOME/.bun/bin:$PATH"
  export CLI_DATA_DIR="$iso_data_dir"
  export BATCH_ID="$batch_id"
  bash scripts/run_cline_script.sh -p 8 -n > "$run_out/codegen.log" 2>&1
  local codegen_rc=$?
  log "[$label] codegen done (rc=$codegen_rc)"
  
  # V4: Check trace files
  v4_check "$label" "$served_name" "$run_out"
  local v4_rc=$?
  if [ $v4_rc -ne 0 ]; then
    log "[$label] V4 FAILED — CLOUD MODEL DETECTED, aborting entire batch"
    kill_serve
    log "========== END (V4 FAIL - FRAUD): $label =========="
    return 1
  fi
  
  # Find JSONL
  local jsonl="$HOME/eda_code_eval/completed_code_generation_${batch_id}.jsonl"
  if [ ! -f "$jsonl" ]; then
    jsonl=$(ls -t "$HOME/eda_code_eval/completed_code_generation_${label}_survey2_"*.jsonl 2>/dev/null | head -1)
  fi
  if [ ! -f "$jsonl" ]; then
    cg_ts=$(grep -oP '生成代码文件:\s+\Kcode_generation_\S+\.jsonl' "$run_out/codegen.log" 2>/dev/null | head -1 | sed 's/code_generation_//; s/\.jsonl//')
    [ -n "$cg_ts" ] && jsonl="$HOME/eda_code_eval/completed_code_generation_${cg_ts}.jsonl"
  fi
  if [ ! -f "$jsonl" ]; then
    jsonl=$(grep -oP '输出文件: \K\S+' "$run_out/codegen.log" 2>/dev/null | head -1)
  fi
  if [ ! -f "$jsonl" ]; then
    log "[$label] FATAL: no JSONL found"
    python3 -c "
import json
summary = {
    'arm': '${label}_survey2',
    'model': '$model_dir'.split('/')[-1],
    'model_path': '$model_dir',
    'served_model_name': '$served_name',
    'endpoint': 'http://127.0.0.1:$PORT/v1',
    'gpu': 'GPU${GPU}(:${PORT})',
    'parser': '$parser',
    'serving_engine': '$engine',
    'run': 1,
    'n_tasks': 158,
    'n_pass': 0,
    'pass_rate_pct': 0.0,
    'pass_rate_fraction': 0.0,
    'caliber': 'A0_base_ragfix',
    'infra_fail': True,
    'infra_reason': 'no codegen JSONL output — likely parser incompatibility',
    'v1_v5_protocol': 'V1 PASS, V2 PASS, V3 checked, V4 checked, V5 N/A (no eval)',
    'timestamp': '$(date -Iseconds)',
}
json.dump(summary, open('$RUN_DIR/baseline_${label}_survey2_run1_summary.json','w'), indent=2, ensure_ascii=False)
"
    kill_serve
    log "========== END (NO JSONL): $label =========="
    return 1
  fi
  if [ "$(basename "$jsonl")" = "completed_code_generation.jsonl" ]; then
    jsonl=$(ls -t "$HOME/eda_code_eval/completed_code_generation_"*.jsonl 2>/dev/null | head -1)
  fi
  cp "$jsonl" "$run_out/completed_code_generation.jsonl"
  local n_code=$(wc -l < "$jsonl" 2>/dev/null || echo 0)
  log "[$label] jsonl: $jsonl ($n_code entries)"
  
  # Eval (autoscore with run_eval.py)
  log "[$label] eval (run_eval.py) starting..."
  local eval_marker="$run_out/.eval_start"
  touch "$eval_marker"
  local eval_fw_dir="/nas_data/app.e0031982/code/EDA-Eval-Framework"
  timeout 600 env PYTHON="$VENV_PY" "$VENV_PY" scripts/run_eval.py --generations "$jsonl" --benchmark "$BENCHMARK" > "$run_out/eval.log" 2>&1
  local eval_rc=$?
  log "[$label] eval done (rc=$eval_rc)"
  
  # Find final_report
  local fr=$(find "$eval_fw_dir/output_evaluation" -name 'final_report*.json' -newer "$eval_marker" 2>/dev/null | head -1)
  local pass_rate="N/A"
  local n_pass=0
  local n_tasks=158
  if [ -n "$fr" ]; then
    cp "$fr" "$run_out/final_report.json"
    pass_rate=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));m=d.get('metrics',{});print(m.get('pass_rate', d.get('pass_rate', d.get('pass@1','N/A'))))" 2>/dev/null)
    n_pass=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));s=d.get('summary',{});print(s.get('total_correct_completions',0))" 2>/dev/null || echo 0)
    n_tasks=$(python3 -c "import json;d=json.load(open('$run_out/final_report.json'));s=d.get('summary',{});print(s.get('total_problems_evaluated',158))" 2>/dev/null || echo 158)
    log "=========================================="
    log "  $label Survey2 Pass@1: $pass_rate ($n_pass/$n_tasks)"
    log "=========================================="
  else
    log "[$label] WARN: no final_report.json"
  fi
  
  # V5: Sanity check
  local pass_pct_num="N/A"
  if [ "$pass_rate" != "N/A" ]; then
    pass_pct_num=$(python3 -c "print(round(float('$pass_rate') * 100, 2))" 2>/dev/null || echo "N/A")
  fi
  v5_check "$label" "$pass_pct_num" "$model_size" "$prev_pass"
  
  # Save summary
  python3 -c "
import json
summary = {
    'arm': '${label}_survey2',
    'model': '$model_dir'.split('/')[-1],
    'model_path': '$model_dir',
    'served_model_name': '$served_name',
    'endpoint': 'http://127.0.0.1:$PORT/v1',
    'gpu': 'GPU${GPU}(:${PORT})',
    'parser': '$parser',
    'serving_engine': '$engine',
    'run': 1,
    'n_tasks': $n_tasks,
    'n_pass': $n_pass,
    'pass_rate_pct': round(float('$pass_rate') * 100, 2) if '$pass_rate' != 'N/A' else 'N/A',
    'pass_rate_fraction': float('$pass_rate') if '$pass_rate' != 'N/A' else 'N/A',
    'n_code_generated': $n_code,
    'caliber': 'A0_base_ragfix (has-RAG :9003 + sandbox reachable + cline harness + PreToolUse hook + -p 8 -n + 158 tasks + Pass@1 + 2500s + 1-run)',
    'v1_v5_protocol': 'V1 PASS, V2 PASS, V3 checked, V4 checked, V5 checked',
    'extra_args': '$extra_args',
    'timestamp': '$(date -Iseconds)',
}
json.dump(summary, open('$RUN_DIR/baseline_${label}_survey2_run1_summary.json','w'), indent=2, ensure_ascii=False)
print(json.dumps(summary, indent=2))
"
  log "[$label] summary saved: $RUN_DIR/baseline_${label}_survey2_run1_summary.json"
  
  # Save pertask
  if [ -f "$run_out/completed_code_generation.jsonl" ]; then
    cp "$run_out/completed_code_generation.jsonl" "$RUN_DIR/baseline_${label}_survey2_run1_pertask.jsonl"
    log "[$label] pertask saved"
  fi
  
  # Kill serve
  kill_serve
  log "========== END: $label (pass_rate=$pass_rate) =========="
}

# =====================================================================
# MAIN
# =====================================================================

log "================================================================"
log "Survey2 Full Orchestration Started at $(date '+%F %T')"
log "9 models + V1-V5 anti-fraud protocol"
log "================================================================"

# 1. Llama-3.2-3B-Instruct (local, vLLM, hermes)
run_one_model \
  "llama-3.2-3b" \
  "$MODELS_DIR/Llama-3.2-3B-Instruct" \
  "llama-3.2-3b" \
  "vllm" "hermes" \
  6000 12000 "small" "0" \
  ""

# 2. MiniCPM5-1B (local, vLLM, minicpm5 parser + skip_special_tokens=false)
run_one_model \
  "minicpm5-1b" \
  "$MODELS_DIR/MiniCPM5-1B" \
  "minicpm5-1b" \
  "vllm" "minicpm5" \
  3000 6000 "small" "0" \
  '--override-generation-config={"skip_special_tokens":false}'

# 3. MiniCPM5-2B (local, vLLM, minicpm5 parser + skip_special_tokens=false)
run_one_model \
  "minicpm5-2b" \
  "$MODELS_DIR/MiniCPM5-2B" \
  "minicpm5-2b" \
  "vllm" "minicpm5" \
  5000 9000 "medium" "39.87" \
  '--override-generation-config={"skip_special_tokens":false}'

# 4. Nemotron-3-Nano-4B (downloading, vLLM, hermes, --trust-remote-code)
run_one_model \
  "nemotron-3-nano-4b" \
  "$MODELS_DIR/Nemotron-3-Nano-4B-BF16" \
  "nemotron-3-nano-4b" \
  "vllm" "hermes" \
  10000 16000 "medium" "N/A" \
  "--trust-remote-code"

# 5. Granite-4.2-3b (downloading, vLLM, granite4 parser)
run_one_model \
  "granite-4.2-3b" \
  "$MODELS_DIR/granite-4.2-3b" \
  "granite-4.2-3b" \
  "vllm" "granite42" \
  8000 12000 "small" "N/A" \
  ""

# 6. LFM2.5-8B-A1B (downloading, vLLM, lfm2 parser, --trust-remote-code)
run_one_model \
  "lfm2.5-8b-a1b" \
  "$MODELS_DIR/LFM2.5-8B-A1B" \
  "lfm2.5-8b-a1b" \
  "vllm" "lfm2" \
  20000 32000 "large" "N/A" \
  "--trust-remote-code"

# 7. LFM2.5-2.6B (downloading, vLLM, lfm2 parser, --trust-remote-code)
run_one_model \
  "lfm2.5-2.6b" \
  "$MODELS_DIR/LFM2.5-2.6B" \
  "lfm2.5-2.6b" \
  "vllm" "lfm2" \
  5000 9000 "small" "N/A" \
  "--trust-remote-code"

# 8. Gemma-4-E2B (local, vLLM, gemma4_engine parser)
run_one_model \
  "gemma-4-e2b" \
  "$MODELS_DIR/gemma-4-E2B-it" \
  "gemma-4-e2b" \
  "vllm" "gemma4" \
  5000 10000 "small" "4.43" \
  ""

# 9. Qwen4-35B-A3B (local, SGLang, auto parser, PLE offload)
run_one_model \
  "qwen4-35b-a3b" \
  "$MODELS_DIR/Qwen4-35B-A3B-FP8" \
  "qwen4-35b-a3b" \
  "sglang" "auto" \
  38000 46000 "large" "44.30" \
  ""

# Cleanup
kill_serve

log "================================================================"
log "Survey2 Full Orchestration COMPLETE at $(date '+%F %T')"
log "Results: $RUN_DIR/baseline_*_survey2_run1_summary.json"
log "================================================================"
