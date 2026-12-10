#!/bin/bash
# Auto-score watcher: waits for codegen batch to finish, then runs run_eval.py
# Usage: bash baize_posttrain_autoscore_watcher.sh <batch_id> <label> <model_name> <serving_engine> <gpu> <parser>
# Example: bash baize_posttrain_autoscore_watcher.sh 2026_1210_110359 minicpm5-2b-survey MiniCPM5-2B vLLM GPU5 minicpm5
set -uo pipefail

BATCH_ID="$1"
LABEL="$2"
MODEL_NAME="$3"
SERVING_ENGINE="${4:-vLLM}"
GPU="${5:-GPU5}"
PARSER="${6:-unknown}"

BATCH_DIR="/nas_data/app.e0031982/eda_code_eval/${BATCH_ID}"
EDA_BASE="/nas_data/app.e0031982/code/eda_fastmcp"
VENV_PYTHON="$EDA_BASE/.venv/bin/python"
BENCHMARK="/nas_data/app.e0031982/code/EDA-Eval-Framework/benchmarks/EDA-Eval-pyAether/EDA-Eval-pyAether-158.jsonl"
EVAL_FW_DIR="/nas_data/app.e0031982/code/EDA-Eval-Framework"
RUN_OUT="/nas_data/app.e0031982/posttrain_5run_eval/${LABEL}_survey/run1"
mkdir -p "$RUN_OUT"

echo "[$(date)] Auto-score watcher started for batch=$BATCH_ID label=$LABEL"
echo "[$(date)] Waiting for codegen to complete (all 158 tasks)..."

MAX_WAIT=7200
WAITED=0
while [ $WAITED -lt $MAX_WAIT ]; do
    SUCCESS=$(cat "$BATCH_DIR/stats/success" 2>/dev/null || echo 0)
    FAILURE=$(cat "$BATCH_DIR/stats/failure" 2>/dev/null || echo 0)
    TIMEOUT=$(cat "$BATCH_DIR/stats/timeout" 2>/dev/null || echo 0)
    TOTAL=$((SUCCESS + FAILURE + TIMEOUT))
    if [ $TOTAL -ge 158 ]; then
        echo "[$(date)] Codegen complete! success=$SUCCESS failure=$FAILURE timeout=$TIMEOUT"
        break
    fi
    if [ $((WAITED % 300)) -eq 0 ] && [ $WAITED -gt 0 ]; then
        echo "[$(date)] Still waiting... ($WAITED s) success=$SUCCESS failure=$FAILURE timeout=$TIMEOUT total=$TOTAL/158"
    fi
    sleep 30
    WAITED=$((WAITED + 30))
done

if [ $WAITED -ge $MAX_WAIT ]; then
    echo "[$(date)] FATAL: timed out waiting for codegen after ${MAX_WAIT}s"
    exit 1
fi

sleep 10

JSONL=$(ls -t /nas_data/app.e0031982/eda_code_eval/completed_code_generation_${BATCH_ID}*.jsonl 2>/dev/null | head -1)
if [ -z "$JSONL" ]; then
    JSONL=$(ls -t /nas_data/app.e0031982/eda_code_eval/completed_code_generation_*.jsonl 2>/dev/null | head -1)
fi
if [ -z "$JSONL" ]; then
    echo "[$(date)] FATAL: no completed JSONL found for batch $BATCH_ID"
    exit 2
fi
echo "[$(date)] JSONL: $JSONL"
cp "$JSONL" "$RUN_OUT/completed_code_generation.jsonl"

echo "[$(date)] Starting eval/scoring..."
EVAL_MARKER="$RUN_OUT/.eval_start"
touch "$EVAL_MARKER"
cd "$EDA_BASE"
PYTHON="$VENV_PYTHON" "$VENV_PYTHON" scripts/run_eval.py --generations "$JSONL" --benchmark "$BENCHMARK" > "$RUN_OUT/eval.log" 2>&1
EVAL_RC=$?
echo "[$(date)] Eval done (rc=$EVAL_RC)"

EVAL_FW_OUT="$EVAL_FW_DIR/output_evaluation"
FR=$(find "$EVAL_FW_OUT" -name 'final_report*.json' -newer "$EVAL_MARKER" 2>/dev/null | head -1)
if [ -n "$FR" ]; then
    cp "$FR" "$RUN_OUT/final_report.json"
    PASS_RATE=$(python3 -c "import json;d=json.load(open('$RUN_OUT/final_report.json'));m=d.get('metrics',{});print(m.get('pass_rate', d.get('pass_rate', d.get('pass@1','N/A'))))" 2>/dev/null)
    echo "=========================================="
    echo "  $LABEL Survey Pass@1: $PASS_RATE"
    echo "=========================================="
else
    echo "[$(date)] WARN: no final_report.json found"
fi

python3 -c "
import json, os, glob, shutil
summary = {
    'arm': '${LABEL}_survey_run1',
    'model': '${MODEL_NAME}',
    'served_model_name': '${LABEL}',
    'serving_engine': '${SERVING_ENGINE}',
    'gpu': '${GPU}',
    'parser': '${PARSER}',
    'endpoint': 'http://127.0.0.1:8098/v1' if '${GPU}' == 'GPU5' else 'http://127.0.0.1:8097/v1',
    'run': 1,
    'n_tasks': 158,
    'batch_id': '${BATCH_ID}',
    'caliber': 'A0_base_ragfix (has-RAG :9003 + sandbox reachable + no_sandbox prompt + cline harness + PreToolUse hook + -p 8 -n + 158 tasks + Pass@1 + 2500s + 1-run)',
    'infra_fail': False,
    'infra_reason': '',
}
fr_path = '$RUN_OUT/final_report.json'
if os.path.isfile(fr_path):
    fr = json.load(open(fr_path))
    m = fr.get('metrics', fr)
    summary['n_pass'] = m.get('correct', m.get('passed', 0))
    summary['pass_rate_pct'] = round(float(m.get('pass_rate', m.get('pass@1', 0))) * 100, 2) if isinstance(m.get('pass_rate', m.get('pass@1', 0)), (int, float)) else m.get('pass_rate', m.get('pass@1', 'N/A'))
    summary['pass_rate_fraction'] = m.get('pass_rate', m.get('pass@1', 0))
    summary['n_code_generated'] = $(cat "$BATCH_DIR/stats/success" 2>/dev/null || echo 0)
out_path = os.path.expanduser('~/eda_code_eval/baseline_${LABEL}_survey_run1_summary.json')
json.dump(summary, open(out_path, 'w'), indent=2, ensure_ascii=False)
print(f'[summary] saved to {out_path}')
pertask_candidates = glob.glob('$EVAL_FW_OUT/*/execution_results.jsonl')
if pertask_candidates:
    pertask = max(pertask_candidates, key=os.path.getmtime)
    pt_out = os.path.expanduser('~/eda_code_eval/baseline_${LABEL}_survey_run1_pertask.jsonl')
    shutil.copy2(pertask, pt_out)
    print(f'[pertask] saved to {pt_out}')
"

echo "[$(date)] Auto-score watcher DONE for $LABEL"
