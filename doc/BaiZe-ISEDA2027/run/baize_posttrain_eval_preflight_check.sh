#!/bin/bash
# Pre-flight check: verify providers.json model/baseUrl matches actual local serve
# Required by 2026-12-07 14:0x user directive (providers.json BUG fix)
# Usage: baize_posttrain_eval_preflight_check.sh <CLINE_DATA_DIR> <expected_model> <expected_port>
# Exit 0 = PASS, exit 1 = FAIL (do not start eval)

set -euo pipefail

CLINE_DATA_DIR="${1:-}"
EXPECTED_MODEL="${2:-}"
EXPECTED_PORT="${3:-}"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

if [ -z "$CLINE_DATA_DIR" ] || [ -z "$EXPECTED_MODEL" ] || [ -z "$EXPECTED_PORT" ]; then
    echo -e "${RED}[PREFLIGHT-FAIL] Missing arguments. Usage: $0 <CLINE_DATA_DIR> <expected_model> <expected_port>${NC}"
    exit 1
fi

PROVIDERS_FILE="$CLINE_DATA_DIR/data/settings/providers.json"
if [ ! -f "$PROVIDERS_FILE" ]; then
    PROVIDERS_FILE="$CLINE_DATA_DIR/settings/providers.json"
fi
if [ ! -f "$PROVIDERS_FILE" ]; then
    echo -e "${RED}[PREFLIGHT-FAIL] providers.json not found in $CLINE_DATA_DIR${NC}"
    exit 1
fi

echo -e "${YELLOW}[PREFLIGHT] Checking providers.json: $PROVIDERS_FILE${NC}"

# Extract model and baseUrl from providers.json
PROV_MODEL=$(python3 -c "
import json, sys
d = json.load(open('$PROVIDERS_FILE'))
p = d.get('providers', {})
for k, v in p.items():
    s = v.get('settings', {})
    if s.get('model'):
        print(s['model'])
        break
" 2>/dev/null)

PROV_BASEURL=$(python3 -c "
import json, sys
d = json.load(open('$PROVIDERS_FILE'))
p = d.get('providers', {})
for k, v in p.items():
    s = v.get('settings', {})
    if s.get('baseUrl'):
        print(s['baseUrl'])
        break
" 2>/dev/null)

if [ -z "$PROV_MODEL" ] || [ -z "$PROV_BASEURL" ]; then
    echo -e "${RED}[PREFLIGHT-FAIL] Could not extract model/baseUrl from providers.json${NC}"
    echo "  providers.json content:"
    cat "$PROVIDERS_FILE"
    exit 1
fi

echo "  providers.json model:   $PROV_MODEL"
echo "  providers.json baseUrl: $PROV_BASEURL"

# Check 1: model field matches expected
if [ "$PROV_MODEL" != "$EXPECTED_MODEL" ]; then
    echo -e "${RED}[PREFLIGHT-FAIL] Model mismatch: providers.json='$PROV_MODEL' vs expected='$EXPECTED_MODEL'${NC}"
    exit 1
fi

# Check 2: baseUrl points to local serve (not cloud)
if echo "$PROV_BASEURL" | grep -qiE 'agi-gateway|cloud'; then
    echo -e "${RED}[PREFLIGHT-FAIL] baseUrl points to CLOUD API: $PROV_BASEURL (should be local :$EXPECTED_PORT)${NC}"
    exit 1
fi

if ! echo "$PROV_BASEURL" | grep -q ":$EXPECTED_PORT"; then
    echo -e "${RED}[PREFLIGHT-FAIL] baseUrl does not contain expected port :$EXPECTED_PORT: $PROV_BASEURL${NC}"
    exit 1
fi

# Check 3: curl the serve to verify it's actually serving the expected model
SERVE_MODELS=$(curl -s --max-time 10 "${PROV_BASEURL}/models" 2>/dev/null || echo "CURL_FAILED")
if [ "$SERVE_MODELS" = "CURL_FAILED" ]; then
    echo -e "${RED}[PREFLIGHT-FAIL] Cannot reach serve at $PROV_BASEURL${NC}"
    exit 1
fi

SERVE_MODEL_ID=$(echo "$SERVE_MODELS" | python3 -c "
import json, sys
d = json.load(sys.stdin)
models = d.get('data', [])
if models:
    print(models[0].get('id', ''))
" 2>/dev/null)

echo "  serve /v1/models id:    $SERVE_MODEL_ID"

if [ "$SERVE_MODEL_ID" != "$EXPECTED_MODEL" ]; then
    echo -e "${RED}[PREFLIGHT-FAIL] Serve model id mismatch: serve='$SERVE_MODEL_ID' vs expected='$EXPECTED_MODEL'${NC}"
    exit 1
fi

# Check 4: quick smoke test - send a minimal chat completion
SMOKE=$(curl -s --max-time 30 "${PROV_BASEURL}/chat/completions" \
  -H "Content-Type: application/json" \
  -d "{\"model\": \"$EXPECTED_MODEL\", \"messages\": [{\"role\": \"user\", \"content\": \"Say OK\"}], \"max_tokens\": 5}" 2>/dev/null || echo "CURL_FAILED")

if [ "$SMOKE" = "CURL_FAILED" ]; then
    echo -e "${RED}[PREFLIGHT-FAIL] Smoke test chat completion failed${NC}"
    exit 1
fi

SMOKE_OK=$(echo "$SMOKE" | python3 -c "
import json, sys
d = json.load(sys.stdin)
c = d.get('choices', [])
if c and c[0].get('message', {}).get('content'):
    print('OK')
else:
    print('EMPTY')
" 2>/dev/null)

if [ "$SMOKE_OK" != "OK" ]; then
    echo -e "${YELLOW}[PREFLIGHT-WARN] Smoke test returned empty content (may be normal for some models)${NC}"
else
    echo -e "${GREEN}[PREFLIGHT] Smoke test OK${NC}"
fi

echo -e "${GREEN}[PREFLIGHT-PASS] All checks passed: model=$PROV_MODEL baseUrl=$PROV_BASEURL serve_id=$SERVE_MODEL_ID${NC}"
exit 0
