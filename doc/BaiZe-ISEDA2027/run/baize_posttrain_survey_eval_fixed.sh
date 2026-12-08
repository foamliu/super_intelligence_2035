#!/bin/bash
# =============================================
# Fixed survey eval launcher with proper CLINE_DATA_DIR isolation
# Usage: bash baize_posttrain_survey_eval_fixed.sh <label> <model_name> <base_url> <api_key> [port_check]
# Example: bash baize_posttrain_survey_eval_fixed.sh qwen38_rerun qwen3.8-27b http://127.0.0.1:8099/v1 dummy-key 8099
# =============================================
set -uo pipefail

LABEL="$1"
MODEL_NAME="$2"
BASE_URL="$3"
API_KEY="$4"
PORT_CHECK="${5:-}"

EDA_FASTMCP=/nas_data/app.e0031982/code/eda_fastmcp
cd "$EDA_FASTMCP"

# Optional: verify serve is up before launching
if [[ -n "$PORT_CHECK" ]]; then
    echo "[$(date)] Checking serve on port $PORT_CHECK..."
    for i in $(seq 1 10); do
        if curl -s --max-time 5 "http://127.0.0.1:${PORT_CHECK}/v1/models" | grep -q "$MODEL_NAME"; then
            echo "[$(date)] Serve READY ($MODEL_NAME @ :$PORT_CHECK)"
            break
        fi
        echo "[$(date)] Attempt $i: serve not ready, waiting 10s..."
        sleep 10
    done
    if ! curl -s --max-time 5 "http://127.0.0.1:${PORT_CHECK}/v1/models" | grep -q "$MODEL_NAME"; then
        echo "[$(date)] ERROR: Serve $MODEL_NAME @ :$PORT_CHECK not available after 100s. Aborting."
        exit 1
    fi
fi

# Create proper isolation directory with correct providers.json
ISO_DIR="/tmp/cline_survey_${LABEL}"
rm -rf "$ISO_DIR"
mkdir -p "$ISO_DIR/settings"

# Write correct providers.json for this model
cat > "$ISO_DIR/settings/providers.json" << PROV_EOF
{
  "version": 1,
  "lastUsedProvider": "openai-compatible",
  "providers": {
    "openai-compatible": {
      "settings": {
        "provider": "openai-compatible",
        "apiKey": "${API_KEY}",
        "model": "${MODEL_NAME}",
        "baseUrl": "${BASE_URL}"
      },
      "updatedAt": "$(date -u +%Y-%m-%dT%H:%M:%S.000Z)",
      "tokenSource": "migration"
    }
  }
}
PROV_EOF

# Copy shared settings (MCP, global) from global cline data
GLOBAL_CLINE_DATA="$HOME/.cline/data"
cp "${GLOBAL_CLINE_DATA}/settings/cline_mcp_settings.json" "$ISO_DIR/settings/" 2>/dev/null || true
cp "${GLOBAL_CLINE_DATA}/settings/global-settings.json" "$ISO_DIR/settings/" 2>/dev/null || true
cp "${GLOBAL_CLINE_DATA}/settings/models.json" "$ISO_DIR/settings/" 2>/dev/null || true

# Verify the isolation dir is correct
echo "[$(date)] Isolation dir: $ISO_DIR"
echo "[$(date)] providers.json model: $(python3 -c "import json; print(json.load(open('$ISO_DIR/settings/providers.json'))['providers']['openai-compatible']['settings']['model'])" 2>/dev/null)"
echo "[$(date)] providers.json baseUrl: $(python3 -c "import json; print(json.load(open('$ISO_DIR/settings/providers.json'))['providers']['openai-compatible']['settings']['baseUrl'])" 2>/dev/null)"

# Set env vars and launch eval
export CLINE_DATA_DIR="$ISO_DIR"
export BATCH_ID="2026_1208_${LABEL}_rerun"

# Reuse existing full_tasks if available, otherwise generate new ones
EXISTING_TASKS=$(ls -d /home/app.e0031982/eda_code_eval/2026_1208_*/full_tasks 2>/dev/null | head -1)
if [[ -n "$EXISTING_TASKS" ]]; then
    export TASK_INPUT_DIR="$EXISTING_TASKS"
    echo "[$(date)] Reusing tasks from: $EXISTING_TASKS"
else
    echo "[$(date)] No existing full_tasks found, will generate from benchmark"
fi

echo "[$(date)] Starting eval: $LABEL (model=$MODEL_NAME, baseUrl=$BASE_URL)"
echo "[$(date)] BATCH_ID=$BATCH_ID, CLINE_DATA_DIR=$CLINE_DATA_DIR"

setsid bash scripts/run_cline_script.sh -p 8 -n > "/tmp/${LABEL}_eval.log" 2>&1 < /dev/null &
EVAL_PID=$!
echo "[$(date)] Eval PID: $EVAL_PID"
echo "[$(date)] Log: /tmp/${LABEL}_eval.log"

# Wait a moment and verify the first worker got the correct providers.json
sleep 5
WORKER1_PROV="/home/app.e0031982/eda_code_eval/${BATCH_ID}/cli_data/worker_1/data/settings/providers.json"
if [[ -f "$WORKER1_PROV" ]]; then
    W1_MODEL=$(python3 -c "import json; print(json.load(open('$WORKER1_PROV'))['providers']['openai-compatible']['settings']['model'])" 2>/dev/null)
    echo "[$(date)] Worker 1 providers.json model: $W1_MODEL"
    if [[ "$W1_MODEL" == "$MODEL_NAME" ]]; then
        echo "[$(date)] ✅ ISOLATION VERIFIED: worker using correct model ($MODEL_NAME)"
    else
        echo "[$(date)] ❌ ISOLATION FAILED: worker using '$W1_MODEL' instead of '$MODEL_NAME'"
        echo "[$(date)] Killing eval PID $EVAL_PID"
        kill "$EVAL_PID" 2>/dev/null || true
        exit 1
    fi
else
    echo "[$(date)] ⚠️  Worker 1 providers.json not yet created, check log: /tmp/${LABEL}_eval.log"
fi
