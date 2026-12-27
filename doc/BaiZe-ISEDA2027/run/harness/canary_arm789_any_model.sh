#!/bin/bash
# canary_arm789_any_model.sh — arm7/8/9（opencode/pi/codex）canary：每臂 1 题验模型身份 + 打分出 patch
# Usage: bash canary_arm789_any_model.sh <MODEL> [PORT_BASE] [RUN_TAG] [INSTANCE_ID]
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
VF_DIR="$HERE/swebench_verified_full"
GW_PROXY_PY="/nas_train/app.e0031982/harness_work/gw_proxy.py"
CFG_DIR="/nas_inference/app.e0031982/harness_traces/arm789_config"

MODEL="${1:?用法: bash $0 <MODEL> [PORT_BASE] [RUN_TAG] [INSTANCE_ID]}"
PORT_BASE="${2:-9170}"
RUN_TAG="${3:-}"
INSTANCE="${4:-django__django-10924}"

MODEL_KEYS="$HOME/.cline/data/settings/model_keys.json"
read -r TARGET_KEY TARGET_UPSTREAM < <(python3 -c "
import json, os
d = json.load(open(os.path.expanduser('~/.cline/data/settings/model_keys.json')))
e = d.get('$MODEL')
print(e.get('key',''), e.get('upstream','')) if e else print('', '')
")
[ -z "$TARGET_KEY" ] && { echo "ERROR: no key for $MODEL"; exit 1; }

if [ -z "$RUN_TAG" ]; then
  _slug=$(echo "$MODEL" | tr '.-' '__')
  RUN_TAG="$(date +%m%d)_${_slug}6x500"
fi
mkdir -p "$CFG_DIR"

export HARNESS_MODEL="$MODEL"
export MODEL_SUFFIX="$MODEL"
export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true
export OPENAI_API_KEY="dummy-key-for-proxy"

# 1) start 3 gw_proxy
cd /nas_train/app.e0031982/harness_work
for arm in 7 8 9; do
  port=$((PORT_BASE + arm - 7))
  fuser -k ${port}/tcp 2>/dev/null || true; sleep 0.3
  : > "/tmp/gw_proxy_usage_${RUN_TAG}_arm${arm}.jsonl"
  GW_API_KEY="$TARGET_KEY" GW_UPSTREAM="$TARGET_UPSTREAM" GW_PROXY_PORT="$port" \
    GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}_arm${arm}.jsonl" \
    setsid python3 "$GW_PROXY_PY" > "/tmp/gw_proxy_${RUN_TAG}_arm${arm}.log" 2>&1 &
  echo "gw_proxy arm$arm port=$port PID=$!"
done
sleep 2

OPCODE_PORT=$((PORT_BASE + 0)); PI_PORT=$((PORT_BASE + 1))
OPCODE_CFG="$CFG_DIR/opencode_arm7_${RUN_TAG}.json"; PI_DIR="$CFG_DIR/pi_arm8_${RUN_TAG}"
python3 - "$MODEL" "$OPCODE_PORT" "$OPCODE_CFG" <<'PY'
import json, sys
model, port, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
cfg = {"$schema": "https://opencode.ai/config.json", "model": f"gw/{model}",
       "provider": {"gw": {"npm": "@ai-sdk/openai-compatible", "name": f"gw_proxy arm7 ({model})",
           "options": {"baseURL": f"http://127.0.0.1:{port}/v1", "apiKey": "dummy-key-for-proxy"},
           "models": {model: {"name": model, "tool_call": True, "reasoning": True}}}}}
json.dump(cfg, open(out, "w"), indent=2)
PY
mkdir -p "$PI_DIR"
python3 - "$MODEL" "$PI_PORT" "$PI_DIR/models.json" <<'PY'
import json, sys
model, port, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
cfg = {"providers": {"gw": {"baseUrl": f"http://127.0.0.1:{port}/v1", "api": "openai-completions",
       "apiKey": "dummy-key-for-proxy",
       "compat": {"supportsDeveloperRole": False, "supportsReasoningEffort": False},
       "models": [{"id": model, "name": f"{model} (via gw_proxy)", "reasoning": False,
                   "input": ["text"], "contextWindow": 131072, "maxTokens": 8192}], "options": {}}}}
json.dump(cfg, open(out, "w"), indent=2)
PY

# 2) canary predict 1 case per arm
CANARY_IDS="$VF_DIR/canary_789_${RUN_TAG}.txt"
echo "$INSTANCE" > "$CANARY_IDS"
cd "$HERE"

for arm in 7 8 9; do
  case "$arm" in
    7) h=opencode; export OPENCODE_CONFIG="$OPCODE_CFG"; unset PI_CODING_AGENT_DIR;;
    8) h=pi; export PI_CODING_AGENT_DIR="$PI_DIR"; unset OPENCODE_CONFIG;;
    9) h=codex; unset OPENCODE_CONFIG PI_CODING_AGENT_DIR;;
  esac
  port=$((PORT_BASE + arm - 7))
  export GW_PROXY_PORT="$port"
  export GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}_arm${arm}.jsonl"
  export PRED_SUBDIR="predictions_ablate_arm${arm}_${RUN_TAG}"
  export WORKDIR_TAG="_ablate_arm${arm}_${RUN_TAG}"
  export EVAL_TAG="ablate_arm${arm}_${RUN_TAG}_"
  export RUN_ID_PREFIX="verified_full_ablate_arm${arm}_${RUN_TAG}"
  LOG="$HERE/logs_multi/${RUN_TAG}/canary_arm${arm}_${RUN_TAG}.log"
  mkdir -p "$(dirname "$LOG")"
  echo "=== canary arm$arm ($h) on $INSTANCE -> $LOG ==="
  nice -n 19 python3 "$VF_DIR/run_verified_full.py" predict \
    --harness "$h" --workers 1 --ids-file "$CANARY_IDS" > "$LOG" 2>&1
  echo "--- rc=$? ---"
  PF="$VF_DIR/predictions_ablate_arm${arm}_${RUN_TAG}/${h}__${INSTANCE}.json"
  if [ -f "$PF" ]; then
    python3 -c "
import json
d = json.load(open('$PF'))
p = d[0] if isinstance(d, list) else d
print('  model_name_or_path =', p.get('model_name_or_path'))
print('  model_patch_len   =', len(p.get('model_patch','')))
print('  usage             =', p.get('usage'))
"
  else
    echo "  !! no prediction file $PF"
    tail -20 "$LOG"
  fi
  echo "  --- gw_proxy usage (model identity) ---"
  tail -3 "/tmp/gw_proxy_usage_${RUN_TAG}_arm${arm}.jsonl" 2>/dev/null | python3 -c "
import json, sys
for line in sys.stdin:
    line=line.strip()
    if not line: continue
    try:
        r=json.loads(line)
        print('    model=', r.get('model'), 'prompt_tok=', r.get('prompt_tokens'), 'completion_tok=', r.get('completion_tokens'))
    except: pass
"
done

echo ""
echo "Canary done. Check patch_len>0 and model=<MODEL> for each arm."
