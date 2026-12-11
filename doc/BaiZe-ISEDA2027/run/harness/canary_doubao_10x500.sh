#!/bin/bash
# canary_doubao_10x500.sh — 10×500 起跑前 canary（每臂 1 题）验证 policy/agent 正常
#
# 用户令 2026-12-11：启动 10×500 前先跑 canary（每臂 1 题）确认 policy/agent 正常，再放 500 全量。
#
# Usage:
#   bash canary_doubao_10x500.sh          # run canary for all 10 arms (1 id each)
#   bash canary_doubao_10x500.sh status   # show canary status
#
set -uo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
VF_DIR="$HERE/swebench_verified_full"
LOGDIR="$HERE/logs_doubao_pro"
mkdir -p "$LOGDIR"

DOUBAO_MODEL="doubao-seed-2.0-pro-cloud"
DOUBAO_UPSTREAM="http://agi-gateway.cxmt.com/cloud"
GW_PROXY_PY="/nas_train/app.e0031982/harness_work/gw_proxy.py"
RUN_TAG="doubao10x500"
CANARY_IDS="$VF_DIR/canary_500_1id.txt"

DOUBAO_KEY=$(python3 -c "
import json, os
p = os.path.expanduser('~/.cline/data/settings/providers.json')
d = json.load(open(p))
for name, prov in d.get('providers', {}).items():
    s = prov.get('settings', {})
    if s.get('model') == '$DOUBAO_MODEL':
        print(s.get('apiKey', ''))
        break
" 2>/dev/null || echo "")

if [ -z "$DOUBAO_KEY" ]; then
  echo "ERROR: could not read doubao key" >&2
  exit 1
fi

CONFIGS=(
  "0:zhulong:none:basic:low"
  "1:zhulong:none:basic:medium"
  "2:zhulong:none:agentic:low"
  "3:zhulong:none:agentic:medium"
  "4:zhulong:policy:basic:low"
  "5:zhulong:policy:basic:medium"
  "6:zhulong:policy:agentic:low"
  "7:zhulong:policy:agentic:medium"
  "8:cline-patched:none:basic:medium"
)

export HARNESS_MODEL="$DOUBAO_MODEL"
export MODEL_SUFFIX="$DOUBAO_MODEL"
export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true
export OPENAI_API_KEY="dummy-key-for-proxy"

if [ "${1:-}" = "status" ]; then
  echo "=== canary 10x500 status ==="
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id _ _ _ _ <<< "$cfg"
    pd="$VF_DIR/predictions_ablate_${id}_${RUN_TAG}"
    n=$(ls "$pd"/*__*__*.json 2>/dev/null | wc -l || echo 0)
    echo "  arm${id}: preds=$n"
  done
  qd="$VF_DIR/predictions_ablate_arm9_${RUN_TAG}"
  echo "  arm9(qiming): preds=$(ls "$qd"/*.json 2>/dev/null | wc -l || echo 0)"
  echo "  policy audit files (run_tag=$RUN_TAG):"
  echo "    zhulong_policy: $(ls /tmp/zhulong_policy_*/policy_audit.ndjson 2>/dev/null | xargs grep -l "$RUN_TAG" 2>/dev/null | wc -l)"
  echo "    cline_policy:   $(ls /tmp/cline_policy_*/policy_audit.ndjson 2>/dev/null | xargs grep -l "$RUN_TAG" 2>/dev/null | wc -l)"
  exit 0
fi

echo "========================================"
echo "canary 10x500: each arm 1 case ($CANARY_IDS)"
echo "========================================"

# Start 10 proxies
cd /nas_train/app.e0031982/harness_work
for i in $(seq 0 9); do
  port=$((9100 + i))
  fuser -k ${port}/tcp 2>/dev/null || true
  sleep 0.3
  : > "/tmp/gw_proxy_usage_arm${i}.jsonl"
  GW_API_KEY="$DOUBAO_KEY" GW_UPSTREAM="$DOUBAO_UPSTREAM" \
    GW_PROXY_PORT="$port" GW_PROXY_HOST=127.0.0.1 \
    GW_USAGE_LOG="/tmp/gw_proxy_usage_arm${i}.jsonl" \
    setsid python3 "$GW_PROXY_PY" > "/tmp/gw_proxy_arm${i}.log" 2>&1 &
  sleep 0.3
done
sleep 2
echo "proxies started"
for i in $(seq 0 9); do
  port=$((9100 + i))
  echo "  arm$i port=$port $(ss -tlnp 2>/dev/null | grep -q \":${port} \" && echo UP || echo DOWN)"
done

cd "$HERE"

# Launch arm0-8 in background (workers=1 for canary)
PIDS=()
for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id h pol comp think <<< "$cfg"
  if [ "$h" = "zhulong" ] && [ "$pol" = "policy" ]; then
    HARNESS_NAME="zhulong-policy"
  elif [ "$h" = "zhulong" ]; then
    HARNESS_NAME="zhulong"
  else
    HARNESS_NAME="$h"
  fi
  export ZHULONG_THINKING="$think"
  export ZHULONG_COMPACTION="$comp"
  export CLINE_THINKING="$think"
  export CLINE_COMPACTION="$comp"
  export GW_PROXY_PORT=$((9100 + id))
  export GW_USAGE_LOG="/tmp/gw_proxy_usage_arm${id}.jsonl"
  export PRED_SUBDIR="predictions_ablate_${id}_${RUN_TAG}"
  export WORKDIR_TAG="_ablate_${id}_${RUN_TAG}"
  export EVAL_TAG="ablate_${id}_${RUN_TAG}_"
  export RUN_ID_PREFIX="verified_full_ablate_${id}_${RUN_TAG}"
  LOG="$LOGDIR/canary_ablate_${id}_${RUN_TAG}.log"
  echo "Starting canary [#$id] $HARNESS_NAME -> $LOG"
  nice -n 19 setsid python3 "$VF_DIR/run_verified_full.py" predict \
    --harness "$HARNESS_NAME" --workers 1 --ids-file "$CANARY_IDS" \
    > "$LOG" 2>&1 &
  PIDS+=($!)
done

# Launch arm9 (Qiming)
export GW_PROXY_PORT=9109
export HARNESS_MODEL="$DOUBAO_MODEL"
QIMING_OUT="$VF_DIR/predictions_ablate_arm9_${RUN_TAG}"
mkdir -p "$QIMING_OUT"
LOG="$LOGDIR/canary_arm9_qiming_${RUN_TAG}.log"
echo "Starting canary [#9] qiming -> $LOG"
nice -n 19 setsid python3 "$HERE/run_qiming_predict.py" \
  --ids-file "$CANARY_IDS" --out-dir "$QIMING_OUT" \
  --timeout 1800 --shard-id 0 --num-shards 1 \
  --run-tag "$RUN_TAG" \
  > "$LOG" 2>&1 &
PIDS+=($!)

echo "All 10 canary arms launched (PIDs: ${PIDS[*]})"
echo "Monitor: bash canary_doubao_10x500.sh status"
