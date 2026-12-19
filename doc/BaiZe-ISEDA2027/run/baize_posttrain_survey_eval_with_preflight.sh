#!/usr/bin/env bash
# baize_posttrain_survey_eval_with_preflight.sh
# 
# Pre-flight check + eval launch for survey models.
# Per 2026-12-07 14:0x user order: providers.json BUG fix.
#
# Usage:
#   bash baize_posttrain_survey_eval_with_preflight.sh <served_model_name> <port> <label>
#
# Example:
#   bash baize_posttrain_survey_eval_with_preflight.sh qwen4-35b-a3b 8098 qwen4-35b-a3b
#   bash baize_posttrain_survey_eval_with_preflight.sh glm-4-9b-chat 8096 glm-4-9b
#   bash baize_posttrain_survey_eval_with_preflight.sh mistral-small-24b 8095 mistral-24b

set -uo pipefail

SERVED_MODEL="$1"
PORT="$2"
LABEL="$3"

BASE_URL="http://localhost:${PORT}/v1"
API_KEY="none"
EDA_FASTMCP="/nas_data/app.e0031982/code/eda_fastmcp"
CLINE_DATA_DIR="/tmp/cline_survey_${LABEL}"

echo "============================================="
echo "[PREFLIGHT] model=${SERVED_MODEL} port=${PORT} label=${LABEL}"
echo "[PREFLIGHT] base_url=${BASE_URL}"
echo "[PREFLIGHT] CLINE_DATA_DIR=${CLINE_DATA_DIR}"
echo "============================================="

# === Step 1: Wait for serve to be ready ===
echo "[PREFLIGHT] Step 1: Waiting for serve at :${PORT}..."
MAX_WAIT=600
WAITED=0
while ! curl -s --max-time 5 "${BASE_URL}/models" 2>/dev/null | grep -q "id"; do
    sleep 10
    WAITED=$((WAITED + 10))
    if [ $WAITED -ge $MAX_WAIT ]; then
        echo "[PREFLIGHT] FAIL: Serve not ready after ${MAX_WAIT}s"
        exit 1
    fi
    echo "[PREFLIGHT] Waiting... ${WAITED}s"
done

# === Step 2: Verify served model name (B1 identity check) ===
echo "[PREFLIGHT] Step 2: Verifying served model name..."
SERVE_RESPONSE=$(curl -s --max-time 10 "${BASE_URL}/models" 2>/dev/null)
SERVED_ID=$(echo "$SERVE_RESPONSE" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['data'][0]['id'])" 2>/dev/null)
echo "[PREFLIGHT] Served model ID: ${SERVED_ID}"
echo "[PREFLIGHT] Expected model:  ${SERVED_MODEL}"

if [ "$SERVED_ID" != "$SERVED_MODEL" ]; then
    echo "[PREFLIGHT] FAIL: Served model name mismatch!"
    echo "[PREFLIGHT]   served=${SERVED_ID} vs expected=${SERVED_MODEL}"
    exit 1
fi
echo "[PREFLIGHT] B1 identity check PASS"

# === Step 3: Create CLINE_DATA_DIR with correct providers.json ===
echo "[PREFLIGHT] Step 3: Setting up CLINE_DATA_DIR..."
mkdir -p "${CLINE_DATA_DIR}/settings"

# Write providers.json pointing to LOCAL serve
python3 -c "
import json, datetime
providers = {
    'version': 1,
    'lastUsedProvider': 'openai-compatible',
    'modes': {},
    'providers': {
        'openai-compatible': {
            'settings': {
                'provider': 'openai-compatible',
                'apiKey': '${API_KEY}',
                'model': '${SERVED_MODEL}',
                'baseUrl': '${BASE_URL}'
            },
            'updatedAt': datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S.000Z'),
            'tokenSource': 'migration'
        }
    }
}
with open('${CLINE_DATA_DIR}/settings/providers.json', 'w') as f:
    json.dump(providers, f, indent=2)
print('providers.json written')
"

# Copy cline_mcp_settings.json and global-settings.json from default
cp ~/.cline/data/settings/cline_mcp_settings.json "${CLINE_DATA_DIR}/settings/" 2>/dev/null || true
cp ~/.cline/data/settings/global-settings.json "${CLINE_DATA_DIR}/settings/" 2>/dev/null || true

# === Step 4: Pre-flight verify providers.json matches serve ===
echo "[PREFLIGHT] Step 4: Verifying providers.json..."
PROV_MODEL=$(python3 -c "import json; d=json.load(open('${CLINE_DATA_DIR}/settings/providers.json')); print(d['providers']['openai-compatible']['settings']['model'])" 2>/dev/null)
PROV_BASE=$(python3 -c "import json; d=json.load(open('${CLINE_DATA_DIR}/settings/providers.json')); print(d['providers']['openai-compatible']['settings']['baseUrl'])" 2>/dev/null)
echo "[PREFLIGHT] providers.json model=${PROV_MODEL} baseUrl=${PROV_BASE}"

if [ "$PROV_MODEL" != "$SERVED_MODEL" ]; then
    echo "[PREFLIGHT] FAIL: providers.json model mismatch!"
    exit 1
fi
if [ "$PROV_BASE" != "$BASE_URL" ]; then
    echo "[PREFLIGHT] FAIL: providers.json baseUrl mismatch!"
    exit 1
fi

echo "[PREFLIGHT] ALL CHECKS PASS. Starting eval..."

# === Step 5: Run eval ===
cd "$EDA_FASTMCP"
export CLINE_DATA_DIR
export TASK_INPUT_DIR=""

echo "[EVAL] Starting run_cline_script.sh -p 8 -n (158 cases, 8 workers)"
echo "[EVAL] Log: /tmp/eval_${LABEL}.log"

setsid bash scripts/run_cline_script.sh -p 8 -n > "/tmp/eval_${LABEL}.log" 2>&1 < /dev/null &
EVAL_PID=$!
echo "[EVAL] PID: ${EVAL_PID}"
echo "[EVAL] Monitor: tail -f /tmp/eval_${LABEL}.log"
echo "[EVAL] CLINE_DATA_DIR=${CLINE_DATA_DIR}"
