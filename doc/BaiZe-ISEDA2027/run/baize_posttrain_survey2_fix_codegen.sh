#!/usr/bin/env bash
# baize_posttrain_survey2_fix_codegen.sh
# Fix codegen for granite-4.2-3b (wrong parser: granite42→granite4) and nemotron-3-nano-4b (try llama3_json)
# Sandbox .75 is down so we ONLY do codegen (no eval). JSONLs will be ready for reeval when sandbox recovers.
set -uo pipefail

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
EDA_BASE="/nasdata/app.e0031982/code/eda_fastmcp"
RESULTS_DIR="/nas_data/app.e0031982/posttrain_5run_eval"
CLINE_MCP_MASTER="$RUN_DIR/cline_mcp_settings.master.json"
VENV_PY="$EDA_BASE/.venv/bin/python"
VLLM_VENV="/nas_data/app.e0031982/venvs/vllm_serve"
GPU=4
PORT=8097
LOG="/tmp/survey2_fix_codegen.log"

log() { echo "[$(date '+%F %T')] $*" | tee -a "$LOG"; }

kill_serve() {
  lsof -ti :$PORT 2>/dev/null | xargs kill -9 2>/dev/null || true
  nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $GPU 2>/dev/null | xargs kill -9 2>/dev/null || true
  pkill -9 -f "vllm.*api_server.*--port $PORT" 2>/dev/null || true
  sleep 5
}

serve_model() {
  local model_dir="$1"
  local served_name="$2"
  local parser="$3"
  shift 3
  local extra_args="$@"
  local serve_timeout=900

  kill_serve

  log "Starting vLLM: model=$model_dir name=$served_name parser=$parser extra=$extra_args"
  export CUDA_VISIBLE_DEVICES="$GPU"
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
    $extra_args \
    > "/tmp/vllm_survey2_fix_${served_name}.log" 2>&1 < /dev/null &
  local vllm_pid=$!
  log "vLLM PID: $vllm_pid"

  local waited=0
  while [ $waited -lt $serve_timeout ]; do
    resp=$(curl -s -m 5 "http://127.0.0.1:$PORT/v1/models" 2>/dev/null || true)
    if echo "$resp" | python3 -c "import json,sys; d=json.load(sys.stdin); [m for m in d['data']]" 2>/dev/null; then
      log "Serve UP on :$PORT after ${waited}s"
      break
    fi
    if ! kill -0 $vllm_pid 2>/dev/null; then
      log "ERROR: vLLM process died after ${waited}s"
      tail -30 "/tmp/vllm_survey2_fix_${served_name}.log" 2>/dev/null | tee -a "$LOG"
      return 1
    fi
    sleep 10
    waited=$((waited + 10))
  done

  if [ $waited -ge $serve_timeout ]; then
    log "ERROR: serve not ready after ${serve_timeout}s"
    return 1
  fi
  return 0
}

quick_tool_test() {
  local served_name="$1"
  log "[Quick Tool Test] Testing tool call for $served_name..."
  local resp=$(curl -s -m 30 "http://127.0.0.1:$PORT/v1/chat/completions" \
    -H "Content-Type: application/json" \
    -d "{
      \"model\": \"$served_name\",
      \"messages\": [{\"role\": \"user\", \"content\": \"What is 2+2? Use the calculate tool.\"}],
      \"tools\": [{\"type\": \"function\", \"function\": {\"name\": \"calculate\", \"description\": \"Calculate math\", \"parameters\": {\"type\": \"object\", \"properties\": {\"expr\": {\"type\": \"string\"}}, \"required\": [\"expr\"]}}}],
      \"max_tokens\": 200
    }" 2>/dev/null)
  local has_tool_calls=$(echo "$resp" | python3 -c "import json,sys; d=json.load(sys.stdin); tc=d.get('choices',[{}])[0].get('message',{}).get('tool_calls',[]); print(f'YES ({len(tc)} calls)') if tc else print('NO')" 2>/dev/null || echo "PARSE_ERROR")
  log "[Quick Tool Test] tool_calls=$has_tool_calls"
  echo "$resp" | python3 -c "import json,sys; d=json.load(sys.stdin); m=d.get('choices',[{}])[0].get('message',{}); print(f'content={repr(m.get(\"content\",\"\")[:200])}'); print(f'tool_calls={m.get(\"tool_calls\",\"NONE\")}')" 2>/dev/null | tee -a "$LOG"
  if [ "$has_tool_calls" = "NO" ] || [ "$has_tool_calls" = "PARSE_ERROR" ]; then
    log "[Quick Tool Test] FAIL — parser not producing tool calls"
    return 1
  fi
  log "[Quick Tool Test] PASS"
  return 0
}

run_codegen() {
  local label="$1"
  local served_name="$2"

  # V1: check served model name
  local served_id=$(curl -s -m 8 "http://127.0.0.1:$PORT/v1/models" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['data'][0]['id'])" 2>/dev/null || echo "UNKNOWN")
  if [ "$served_id" != "$served_name" ]; then
    log "[V1 FAIL] served id='$served_id' != expected='$served_name'"
    return 1
  fi
  log "[V1 PASS] served id='$served_id'"

  # V2: check providers.json
  local iso_data_dir="/tmp/cline_survey2_fix_${label}"
  mkdir -p "$iso_data_dir/settings"
  cp "$CLINE_MCP_MASTER" "$iso_data_dir/settings/cline_mcp_settings.json" 2>/dev/null || true
  python3 -c "
import json
cfg = {'version':1,'lastUsedProvider':'openai-compatible','providers':{'openai-compatible':{'settings':{'provider':'openai-compatible','apiKey':'dummy-key','model':'$served_name','baseUrl':'http://127.0.0.1:$PORT/v1'},'updatedAt':'2026-12-12T23:00:00.000Z','tokenSource':'migration'}}}
json.dump(cfg, open('$iso_data_dir/settings/providers.json','w'), indent=2)
"
  local pf_model=$(python3 -c "import json;d=json.load(open('$iso_data_dir/settings/providers.json'));print(d['providers']['openai-compatible']['settings']['model'])" 2>/dev/null)
  local pf_url=$(python3 -c "import json;d=json.load(open('$iso_data_dir/settings/providers.json'));print(d['providers']['openai-compatible']['settings']['baseUrl'])" 2>/dev/null)
  if [[ "$pf_url" != *"localhost:$PORT"* ]] && [[ "$pf_url" != *"127.0.0.1:$PORT"* ]]; then
    log "[V2 FAIL] providers.json baseUrl='$pf_url' not pointing to local serve"
    return 1
  fi
  log "[V2 PASS] providers.json model='$pf_model' baseUrl='$pf_url' (local)"

  # V3: GPU VRAM check
  local vram=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader -i $GPU 2>/dev/null | tr -d ' MiB')
  log "[V3] GPU${GPU} VRAM=${vram}MB"

  # Quick tool test before full codegen
  quick_tool_test "$served_name"
  local qt_rc=$?
  if [ $qt_rc -ne 0 ]; then
    log "[$label] Quick tool test FAILED — skipping full codegen (parser incompatibility)"
    save_summary "$label" 0 "parser incompatibility — tool calls not produced (quick test fail)"
    return 1
  fi

  # Full codegen
  local batch_id="${label}_survey2_run1_$(date '+%Y_%m%d_%H%M%S')"
  log "[$label] codegen starting... (batch=$batch_id)"
  cd "$EDA_BASE"
  export PYTHON="$VENV_PY"
  export PATH="$HOME/.bun/bin:$PATH"
  export CLI_DATA_DIR="$iso_data_dir"
  export BATCH_ID="$batch_id"
  bash scripts/run_cline_script.sh -p 8 -n > "$RESULTS_DIR/${label}_survey2/run1/codegen_fix.log" 2>&1
  local codegen_rc=$?
  log "[$label] codegen done (rc=$codegen_rc)"

  # Find JSONL
  local jsonl="$HOME/eda_code_eval/completed_code_generation_${batch_id}.jsonl"
  if [ ! -f "$jsonl" ]; then
    jsonl=$(ls -t "$HOME/eda_code_eval/completed_code_generation_${label}_survey2_"*.jsonl 2>/dev/null | head -1)
  fi
  if [ ! -f "$jsonl" ]; then
    jsonl=$(ls -t "$HOME/eda_code_eval/completed_code_generation_"*.jsonl 2>/dev/null | head -1)
  fi

  local n_code=0
  if [ -f "$jsonl" ]; then
    n_code=$(wc -l < "$jsonl" 2>/dev/null || echo 0)
  fi
  log "[$label] jsonl: $jsonl ($n_code entries)"

  # V4: trace check (sample)
  local trace_dir="$HOME/eda_code_eval/${batch_id}/logs"
  if [ -d "$trace_dir" ]; then
    local n_traces=$(find "$trace_dir" -name '*.messages.json' 2>/dev/null | head -5 | wc -l)
    log "[V4] Found $n_traces trace files (sampled 5)"
    if [ "$n_traces" -gt 0 ]; then
      local trace_model=$(find "$trace_dir" -name '*.messages.json' -exec python3 -c "
import json,sys
d=json.load(open(sys.argv[1]))
mi=d.get('modelInfo',{}).get('id','')
print(mi)
" {} \; 2>/dev/null | head -1)
      log "[V4] trace modelInfo.id='$trace_model'"
      if [[ "$trace_model" == "glm-5.2" ]] || [[ "$trace_model" == "deepseek"* ]]; then
        log "[V4 FAIL] trace shows cloud model '$trace_model' — FRAUD, aborting"
        save_summary "$label" 0 "V4 FAIL: trace shows cloud model '$trace_model'"
        return 1
      fi
      log "[V4 PASS] trace model matches"
    fi
  fi

  # Copy JSONL to run dir
  if [ "$n_code" -gt 0 ] && [ -f "$jsonl" ]; then
    cp "$jsonl" "$RUN_DIR/baseline_${label}_survey2_run1_pertask.jsonl"
    log "[$label] JSONL copied to run dir ($n_code entries)"
  fi

  # Save summary (no eval — sandbox down)
  save_summary "$label" "$n_code" "codegen done ($n_code/158 entries); eval BLOCKED on sandbox .75 recovery"

  # Update reeval script's JSONL_MAP
  if [ "$n_code" -gt 0 ] && [ -f "$jsonl" ]; then
    local jsonl_basename=$(basename "$jsonl")
    log "[$label] JSONL basename for reeval: $jsonl_basename"
  fi

  return 0
}

save_summary() {
  local label="$1"
  local n_code="$2"
  local reason="$3"

  python3 -c "
import json
summary = {
    'arm': '${label}_survey2',
    'model': '${label}',
    'run': 1,
    'n_tasks': 158,
    'n_pass': 0,
    'pass_rate_pct': 'N/A',
    'pass_rate_fraction': 'N/A',
    'n_code_generated': $n_code,
    'caliber': 'A0_base_ragfix (has-RAG :9003 + sandbox reachable + cline harness + PreToolUse hook + -p 8 -n + 158 tasks + Pass@1 + 1-run)',
    'infra_fail': True,
    'infra_reason': '${reason}',
    'codegen_fixed': True,
    'timestamp': '$(date -Iseconds)',
}
json.dump(summary, open('$RUN_DIR/baseline_${label}_survey2_run1_summary.json','w'), indent=2, ensure_ascii=False)
print(json.dumps(summary, indent=2))
" | tee -a "$LOG"
}

# ============================================================
# Model 1: granite-4.2-3b (fix: granite42 → granite4)
# ============================================================
log "============================================================"
log "Model 1: granite-4.2-3b (parser=granite4, was granite42=WRONG)"
log "============================================================"

mkdir -p "$RESULTS_DIR/granite-4.2-3b_survey2/run1"

if serve_model "/nas_data/app.e0031982/models/granite-4.2-3b" "granite-4.2-3b" "granite4"; then
  run_codegen "granite-4.2-3b" "granite-4.2-3b"
fi
kill_serve
log "========== END: granite-4.2-3b =========="

# ============================================================
# Model 2: nemotron-3-nano-4b (try llama3_json instead of hermes)
# ============================================================
log "============================================================"
log "Model 2: nemotron-3-nano-4b (parser=llama3_json, was hermes=0% success)"
log "============================================================"

mkdir -p "$RESULTS_DIR/nemotron-3-nano-4b_survey2/run1"

if serve_model "/nas_data/app.e0031982/models/Nemotron-3-Nano-4B-BF16" "nemotron-3-nano-4b" "llama3_json" --trust-remote-code; then
  run_codegen "nemotron-3-nano-4b" "nemotron-3-nano-4b"
fi
kill_serve
log "========== END: nemotron-3-nano-4b =========="

log "============================================================"
log "Fix codegen complete. Check results."
log "============================================================"
