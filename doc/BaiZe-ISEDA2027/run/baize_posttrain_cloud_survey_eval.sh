#!/usr/bin/env bash
# baize_posttrain_cloud_survey_eval.sh — 1-run survey eval for CLOUD models (e.g. GLM-5.2)
#
# Modified from baize_posttrain_survey_eval.sh to support cloud API endpoints.
# Key differences:
#   - Accepts --api-key parameter (real API key, not "dummy-key")
#   - Skips localhost preflight check (allows cloud endpoints)
#   - Uses chat completion probe instead of /models for B1 identity check
#
# Usage:
#   bash baize_posttrain_cloud_survey_eval.sh \
#     --endpoint <URL> --model <MODEL_ID> --api-key <KEY> --label <LABEL>
set -uo pipefail

RUN_DIR="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
EDA_BASE="/nas_data/app.e0031982/code/eda_fastmcp"
VENV_PYTHON="$EDA_BASE/.venv/bin/python"
BENCHMARK="/nas_data/app.e0031982/code/EDA-Eval-Framework/benchmarks/EDA-Eval-pyAether/EDA-Eval-pyAether-158.jsonl"
CLINE_MCP_MASTER="$RUN_DIR/cline_mcp_settings.master.json"
RESULTS_DIR="/nas_data/app.e0031982/posttrain_5run_eval"

ENDPOINT=""; MODEL=""; API_KEY=""; LABEL=""
while [ $# -gt 0 ]; do
  case "$1" in
    --endpoint) ENDPOINT="$2"; shift ;;
    --model) MODEL="$2"; shift ;;
    --api-key) API_KEY="$2"; shift ;;
    --label) LABEL="$2"; shift ;;
    *) echo "未知参数: $1" ;;
  esac
  shift
done

[ -z "$ENDPOINT" ] || [ -z "$MODEL" ] || [ -z "$API_KEY" ] || [ -z "$LABEL" ] && {
  echo "用法: $0 --endpoint <URL> --model <MODEL_ID> --api-key <KEY> --label <LABEL>"
  exit 1
}

RUN_OUT="$RESULTS_DIR/${LABEL}_survey/run1"
mkdir -p "$RUN_OUT"

# Isolated CLI_DATA_DIR
ISO_DATA_DIR="/tmp/cline_survey_${LABEL}"
mkdir -p "$ISO_DATA_DIR/settings"

# Copy cline_mcp_settings.json master (pyAether_MCP_server :18888/sse)
cp "$CLINE_MCP_MASTER" "$ISO_DATA_DIR/settings/cline_mcp_settings.json"

# Write providers.json pointing to cloud model with REAL API key
python3 -c "
import json
cfg = {'version':1,'lastUsedProvider':'openai-compatible','providers':{'openai-compatible':{'settings':{'provider':'openai-compatible','apiKey':'$API_KEY','model':'$MODEL','baseUrl':'$ENDPOINT'},'updatedAt':'2026-12-09T09:00:00.000Z','tokenSource':'migration'}}}
json.dump(cfg, open('$ISO_DATA_DIR/settings/providers.json','w'), indent=2)
"

echo "===== Cloud Survey Eval @ $(date '+%F %T') ====="
echo "  endpoint=$ENDPOINT model=$MODEL label=$LABEL"
echo "  iso_data_dir=$ISO_DATA_DIR"
echo "  protocol: 158 tasks, Pass@1, 2500s, 1-run, -p 8 -n"
echo "  caliber: A0_base_ragfix (has-RAG :9003 + sandbox reachable + no_sandbox prompt + cline harness + PreToolUse hook)"
echo "===== End ====="

# B1 identity check via chat completion probe (cloud API may not support /models properly)
echo "[B1] probing $ENDPOINT/chat/completions ..."
PROBE_RC=$(curl -s -o /dev/null -w '%{http_code}' --max-time 20 \
  -H "Authorization: Bearer $API_KEY" -H 'Content-Type: application/json' \
  -d "{\"model\":\"$MODEL\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":2}" \
  "$ENDPOINT/chat/completions" 2>/dev/null)
echo "[B1] probe HTTP code: $PROBE_RC"
if [ "$PROBE_RC" != "200" ]; then
  echo "[B1] FATAL: cloud API probe failed (HTTP $PROBE_RC) at $ENDPOINT"
  exit 3
fi
echo "[B1] PASS — cloud API reachable, model=$MODEL"

# Pre-flight: verify providers.json on disk
PF_MODEL=$(python3 -c "import json;d=json.load(open('$ISO_DATA_DIR/settings/providers.json'));print(d['providers']['openai-compatible']['settings']['model'])" 2>/dev/null)
PF_BASE=$(python3 -c "import json;d=json.load(open('$ISO_DATA_DIR/settings/providers.json'));print(d['providers']['openai-compatible']['settings']['baseUrl'])" 2>/dev/null)
echo "[preflight] providers.json model=$PF_MODEL baseUrl=$PF_BASE"

if [ "$PF_MODEL" != "$MODEL" ]; then
  echo "[PREFLIGHT FATAL] providers.json model='$PF_MODEL' != expected='$MODEL'"
  exit 4
fi
echo "[PREFLIGHT] PASS — providers.json matches cloud model config."

# Prechecks
curl -s -m 5 http://127.0.0.1:9003/health >/dev/null 2>&1 || { echo "[WARN] RAG :9003 down"; }
echo "[precheck] cline: $(command -v cline 2>/dev/null || echo MISSING)"

# Code generation with isolated CLI_DATA_DIR
echo "[codegen] starting..."
cd "$EDA_BASE"
export PYTHON="$VENV_PYTHON"
export PATH="$HOME/.bun/bin:$PATH"
export CLI_DATA_DIR="$ISO_DATA_DIR"
bash scripts/run_cline_script.sh -p 8 -n > "$RUN_OUT/codegen.log" 2>&1
CODEGEN_RC=$?
echo "[codegen] done (rc=$CODEGEN_RC) $(date '+%F %T')"

# Find JSONL — run_cline_script.sh generates its own BATCH_ID from timestamp
JSONL=""
# Method 1: grep from codegen log
CG_TS=$(grep -oP '生成代码文件:\s+\Kcode_generation_\S+\.jsonl' "$RUN_OUT/codegen.log" 2>/dev/null | head -1 | sed 's/code_generation_//; s/\.jsonl//')
if [ -n "$CG_TS" ]; then
  JSONL="$HOME/eda_code_eval/completed_code_generation_${CG_TS}.jsonl"
fi
# Method 2: find newest completed jsonl
if [ ! -f "$JSONL" ]; then
  JSONL=$(ls -t "$HOME/eda_code_eval/completed_code_generation_"*.jsonl 2>/dev/null | head -1)
fi
# Method 3: find from output file path in log
if [ ! -f "$JSONL" ]; then
  JSONL=$(grep -oP '输出文件: \K\S+' "$RUN_OUT/codegen.log" 2>/dev/null | head -1)
fi
if [ ! -f "$JSONL" ]; then
  echo "[FATAL] no JSONL found after codegen"
  exit 3
fi
cp "$JSONL" "$RUN_OUT/completed_code_generation.jsonl"
echo "[jsonl] $JSONL"

# Extract BATCH_ID from JSONL filename
BATCH_ID=$(basename "$JSONL" | sed 's/completed_code_generation_//; s/\.jsonl//')
echo "[batch_id] $BATCH_ID"

# Sandbox eval with explicit benchmark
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
  echo "  $LABEL Cloud Survey Pass@1: $PASS_RATE"
  echo "=========================================="
else
  echo "[WARN] no final_report.json (checked $EVAL_FW_OUT)"
fi

# Save summary JSON
python3 -c "
import json, os
summary = {
    'model': '$MODEL',
    'serving_engine': 'cloud API (agi-gateway)',
    'endpoint': '$ENDPOINT',
    'batch_id': '$BATCH_ID',
    'generations_file': os.path.basename('$JSONL'),
    'total_cases': 158,
    'caliber': 'A0_base_ragfix (has-RAG :9003 + sandbox reachable + no_sandbox prompt + cline harness + PreToolUse hook)',
    'protocol': '158 tasks, Pass@1, 2500s, 1-run, -p 8 -n',
    'codegen_rc': $CODEGEN_RC,
    'eval_rc': $EVAL_RC,
}
fr_path = '$RUN_OUT/final_report.json'
if os.path.isfile(fr_path):
    fr = json.load(open(fr_path))
    m = fr.get('metrics', fr)
    summary['pass_rate'] = m.get('pass_rate', m.get('pass@1', 'N/A'))
    summary['correct'] = m.get('correct', m.get('passed', 'N/A'))
    summary['total_evaluated'] = m.get('total', m.get('evaluated', 158))
out_path = os.path.expanduser('~/eda_code_eval/baseline_${LABEL}_cloud_survey_run1_summary.json')
json.dump(summary, open(out_path, 'w'), indent=2, ensure_ascii=False)
print(f'[summary] saved to {out_path}')
# Also copy pertask if available
import glob, shutil
pertask_candidates = glob.glob('$EVAL_FW_OUT/*/execution_results.jsonl')
if pertask_candidates:
    pertask = max(pertask_candidates, key=os.path.getmtime)
    pt_out = os.path.expanduser('~/eda_code_eval/baseline_${LABEL}_cloud_survey_run1_pertask.jsonl')
    shutil.copy2(pertask, pt_out)
    print(f'[pertask] saved to {pt_out}')
"

echo "=== Cloud Survey eval $LABEL DONE ==="
