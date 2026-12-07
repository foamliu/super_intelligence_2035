#!/usr/bin/env bash
# baize_posttrain_survey_eval.sh — 1-run survey eval for small agentic models
#
# Uses CLI_DATA_DIR isolation to avoid clobbering the shared ~/.cline/data/settings/providers.json
# (which the A0 5-run chain uses). Each survey eval gets its own data dir.
#
# Usage:
#   bash baize_posttrain_survey_eval.sh --endpoint <URL> --model <MODEL_ID> --label <LABEL> [--port <PORT>]
#
# Example:
#   bash baize_posttrain_survey_eval.sh --endpoint http://127.0.0.1:8095/v1 --model phi-4-mini --label phi4_mini
set -uo pipefail

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
EDA_BASE="/nas_data/app.e0031982/code/eda_fastmcp"
VENV_PYTHON="$EDA_BASE/.venv/bin/python"
BENCHMARK="/nas_data/app.e0031982/code/EDA-Eval-Framework/benchmarks/EDA-Eval-pyAether/EDA-Eval-pyAether-158.jsonl"
CLINE_MCP_MASTER="$RUN_DIR/cline_mcp_settings.master.json"
RESULTS_DIR="/nas_data/app.e0031982/posttrain_5run_eval"

ENDPOINT=""; MODEL=""; LABEL=""
while [ $# -gt 0 ]; do
  case "$1" in
    --endpoint) ENDPOINT="$2"; shift ;;
    --model) MODEL="$2"; shift ;;
    --label) LABEL="$2"; shift ;;
    *) echo "未知参数: $1" ;;
  esac
  shift
done

[ -z "$ENDPOINT" ] || [ -z "$MODEL" ] || [ -z "$LABEL" ] && { echo "用法: $0 --endpoint <URL> --model <MODEL_ID> --label <LABEL>"; exit 1; }

BATCH_ID="${LABEL}_survey_run1_$(date '+%Y_%m%d_%H%M%S')"
RUN_OUT="$RESULTS_DIR/${LABEL}_survey/run1"
mkdir -p "$RUN_OUT"

# Isolated CLI_DATA_DIR — does NOT touch shared ~/.cline/data/settings/providers.json
ISO_DATA_DIR="/tmp/cline_survey_${LABEL}"
mkdir -p "$ISO_DATA_DIR/settings"

# Copy cline_mcp_settings.json master (pyAether_MCP_server :18888/sse)
cp "$CLINE_MCP_MASTER" "$ISO_DATA_DIR/settings/cline_mcp_settings.json"

# Write providers.json pointing to survey model
python3 -c "
import json
cfg = {'version':1,'lastUsedProvider':'openai-compatible','providers':{'openai-compatible':{'settings':{'provider':'openai-compatible','apiKey':'dummy-key','model':'$MODEL','baseUrl':'$ENDPOINT'},'updatedAt':'2026-12-01T06:00:00.000Z','tokenSource':'migration'}}}
json.dump(cfg, open('$ISO_DATA_DIR/settings/providers.json','w'), indent=2)
"

echo "===== Survey Eval @ $(date '+%F %T') ====="
echo "  endpoint=$ENDPOINT model=$MODEL label=$LABEL"
echo "  iso_data_dir=$ISO_DATA_DIR"
echo "  batch_id=$BATCH_ID"
echo "  protocol: 158 tasks, Pass@1, 2500s, 1-run, -p 8 -n"
echo "  caliber: A0_base_ragfix (has-RAG :9003 + sandbox reachable + no_sandbox prompt + cline harness + PreToolUse hook)"
echo "===== End ====="

# B1 identity check + PRE-FLIGHT providers.json verification (14:0x BUG fix)
# BUG root cause: eval framework sometimes copies default ~/.cline/providers.json (cloud glm-5.2)
# instead of the isolated one. Pre-flight check verifies providers.json model+baseUrl match local serve.
echo "[B1] curl $ENDPOINT/models ..."
SERVED_INFO=$(curl -s -m 8 "$ENDPOINT/models" 2>/dev/null) || { echo "[B1] FATAL: serve down at $ENDPOINT"; exit 3; }
SERVED_ID=$(echo "$SERVED_INFO" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['data'][0]['id'])" 2>/dev/null)
SERVED_ROOT=$(echo "$SERVED_INFO" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['data'][0].get('root',''))" 2>/dev/null)
echo "[B1] served id: $SERVED_ID"
echo "[B1] root: $SERVED_ROOT"

# Pre-flight: verify providers.json on disk points to LOCAL serve (not cloud API)
PF_MODEL=$(python3 -c "import json;d=json.load(open('$ISO_DATA_DIR/settings/providers.json'));print(d['providers']['openai-compatible']['settings']['model'])" 2>/dev/null)
PF_BASE=$(python3 -c "import json;d=json.load(open('$ISO_DATA_DIR/settings/providers.json'));print(d['providers']['openai-compatible']['settings']['baseUrl'])" 2>/dev/null)
echo "[preflight] providers.json model=$PF_MODEL baseUrl=$PF_BASE"

# Check 1: baseUrl must be local (not cloud)
case "$PF_BASE" in
  *localhost*|*127.0.0.1*) : ;;  # OK
  *) echo "[PREFLIGHT FATAL] baseUrl=$PF_BASE is NOT local — providers.json BUG (cloud API leak)! Aborting."; exit 4 ;;
esac

# Check 2: providers.json model must match served model id
if [ "$PF_MODEL" != "$SERVED_ID" ]; then
  echo "[PREFLIGHT FATAL] providers.json model='$PF_MODEL' != served model id='$SERVED_ID' — mismatch! Aborting."
  exit 4
fi
echo "[PREFLIGHT] PASS — providers.json matches local serve."

# Prechecks
curl -s -m 5 http://127.0.0.1:9003/health >/dev/null 2>&1 || { echo "[WARN] RAG :9003 down"; }
echo "[precheck] cline: $(command -v cline 2>/dev/null || echo MISSING)"

# Code generation with isolated CLI_DATA_DIR
echo "[codegen] starting..."
cd "$EDA_BASE"
export PYTHON="$VENV_PYTHON"
export PATH="$HOME/.bun/bin:$PATH"
export CLI_DATA_DIR="$ISO_DATA_DIR"
export BATCH_ID="$BATCH_ID"
bash scripts/run_cline_script.sh -p 8 -n > "$RUN_OUT/codegen.log" 2>&1
CODEGEN_RC=$?
echo "[codegen] done (rc=$CODEGEN_RC) $(date '+%F %T')"

# Find JSONL
JSONL="$HOME/eda_code_eval/completed_code_generation_${BATCH_ID}.jsonl"
if [ ! -f "$JSONL" ]; then
  JSONL=$(ls -t "$HOME/eda_code_eval/completed_code_generation_${LABEL}_survey_"*.jsonl 2>/dev/null | head -1)
fi
if [ ! -f "$JSONL" ]; then
  CG_TS=$(grep -oP '生成代码文件:\s+\Kcode_generation_\S+\.jsonl' "$RUN_OUT/codegen.log" 2>/dev/null | head -1 | sed 's/code_generation_//; s/\.jsonl//')
  [ -n "$CG_TS" ] && JSONL="$HOME/eda_code_eval/completed_code_generation_${CG_TS}.jsonl"
fi
if [ ! -f "$JSONL" ]; then
  JSONL=$(grep -oP '输出文件: \K\S+' "$RUN_OUT/codegen.log" 2>/dev/null | head -1)
fi
if [ ! -f "$JSONL" ]; then
  echo "[FATAL] no JSONL found"; exit 3
fi
if [ "$(basename "$JSONL")" = "completed_code_generation.jsonl" ]; then
  JSONL=$(ls -t "$HOME/eda_code_eval/completed_code_generation_"*.jsonl 2>/dev/null | head -1)
fi
cp "$JSONL" "$RUN_OUT/completed_code_generation.jsonl"
echo "[jsonl] $JSONL"

# Sandbox eval
echo "[eval] starting..."
EVAL_MARKER="$RUN_OUT/.eval_start"; touch "$EVAL_MARKER"
EVAL_FW_DIR="/nas_data/app.e0031982/code/EDA-Eval-Framework"
PYTHON="$VENV_PYTHON" "$VENV_PYTHON" scripts/run_eval.py --generations "$JSONL" --benchmark "$BENCHMARK" > "$RUN_OUT/eval.log" 2>&1
EVAL_RC=$?
echo "[eval] done (rc=$EVAL_RC) $(date '+%F %T')"

# Copy final report
EVAL_FW_OUT="$EVAL_FW_DIR/output_evaluation"
FR=$(find "$EVAL_FW_OUT" -name 'final_report*.json' -newer "$EVAL_MARKER" 2>/dev/null | head -1)
if [ -n "$FR" ]; then
  cp "$FR" "$RUN_OUT/final_report.json"
  PASS_RATE=$(python3 -c "import json;d=json.load(open('$RUN_OUT/final_report.json'));m=d.get('metrics',{});print(m.get('pass_rate', d.get('pass_rate', d.get('pass@1','N/A'))))" 2>/dev/null)
  echo "=========================================="
  echo "  $LABEL Survey Pass@1: $PASS_RATE"
  echo "=========================================="
else
  echo "[WARN] no final_report.json (checked $EVAL_FW_OUT)"
fi

echo "=== Survey eval $LABEL DONE ==="
