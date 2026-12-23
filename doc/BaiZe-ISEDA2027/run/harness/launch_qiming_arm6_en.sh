#!/bin/bash
# launch_qiming_arm6_en.sh — arm6 = qiming + 英文 system prompt（SWE-bench Verified 500）
#
# 2026-12-22 用户令：在 Phase 10 五组并发评测基础上新增 arm6 = qiming + --lang en。
#   与同组 arm5（qiming 中文）唯一不同 = --lang en（逐字等价翻译，commit 08a3ec3，无加引导）。
#   覆盖五组：deepseek-v4-pro / kimi-k2.6 / glm-5.2 / deepseek-v4-flash / qwen3.8-27b，
#   每组 N=500（verified_500_ids.txt），与 arm0-5 对齐；唯一自变量 = system prompt 语言。
#
# 用法：
#   bash $0 <MODEL> <PORT> <RUN_TAG>                    # 启动：gw_proxy + 500 全量
#   bash $0 canary <MODEL> <PORT> <RUN_TAG> [IID]       # 单题 canary（默认 astropy-12907）
#   bash $0 status <PORT> <RUN_TAG>                     # 进度
#   bash $0 stop   <PORT> <RUN_TAG>                     # 停止
#
# key 从 ~/.cline/data/settings/model_keys.json 按模型名读（非 repo、权限 600，绝不入 git）。

set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
VF_DIR="$HERE/swebench_verified_full"
GW_PROXY_PY="/nas_train/app.e0031982/harness_work/gw_proxy.py"
IDS_FILE="$VF_DIR/verified_500_ids.txt"
CANARY_DEFAULT="astropy__astropy-12907"

CMD="${1:-}"
MODEL=""
PORT=""
RUN_TAG=""

usage() {
  cat >&2 <<'EOF'
用法:
  bash launch_qiming_arm6_en.sh <MODEL> <PORT> <RUN_TAG>              # 500 全量
  bash launch_qiming_arm6_en.sh canary <MODEL> <PORT> <RUN_TAG> [IID] # 单题 canary
  bash launch_qiming_arm6_en.sh status <PORT> <RUN_TAG>               # 进度
  bash launch_qiming_arm6_en.sh stop   <PORT> <RUN_TAG>               # 停止
EOF
  exit 1
}

case "$CMD" in
  canary) MODEL="${2:-}"; PORT="${3:-}"; RUN_TAG="${4:-}"; IID="${5:-$CANARY_DEFAULT}" ;;
  status|stop) PORT="${2:-}"; RUN_TAG="${3:-}" ;;
  *) MODEL="$CMD"; PORT="${2:-}"; RUN_TAG="${3:-}" ;;
esac

if [ "$CMD" = "status" ]; then
  OUT="$VF_DIR/predictions_ablate_arm6_${RUN_TAG}"
  done_n=$(ls "$OUT"/*__*__*.json 2>/dev/null | wc -l || echo 0)
  patch_n=$(python3 -c "
import json, glob, os
n=0
for f in glob.glob('$OUT/*__*__*.json'):
    try:
        d=json.load(open(f))
        if d and d[0].get('model_patch','').strip(): n+=1
    except Exception: pass
print(n)
" 2>/dev/null || echo 0)
  printf '[arm6] %s  %s/500 done | patch=%s | gw_proxy:%s %s\n' \
    "$RUN_TAG" "$done_n" "$patch_n" "$PORT" \
    "$(ss -tln 2>/dev/null | grep -q ":${PORT} " && echo UP || echo DOWN)"
  exit 0
fi

if [ "$CMD" = "stop" ]; then
  echo "Stopping arm6 ${RUN_TAG} (port ${PORT})..."
  pkill -f "run_qiming_predict.*arm6.*${RUN_TAG}" 2>/dev/null || true
  fuser -k ${PORT}/tcp 2>/dev/null || true
  echo "Done."
  exit 0
fi

if [ -z "$MODEL" ] || [ -z "$PORT" ] || [ -z "$RUN_TAG" ]; then
  usage
fi

# ── 读 key + upstream（从 model_keys.json，非 providers.json）──
MODEL_KEYS="$HOME/.cline/data/settings/model_keys.json"
if [ ! -f "$MODEL_KEYS" ]; then
  echo "ERROR: 找不到 $MODEL_KEYS" >&2; exit 1
fi
read -r TARGET_KEY TARGET_UPSTREAM < <(python3 -c "
import json, os
d = json.load(open(os.path.expanduser('~/.cline/data/settings/model_keys.json')))
e = d.get('$MODEL')
if not e:
    print('', '')
else:
    print(e.get('key',''), e.get('upstream',''))
")
if [ -z "$TARGET_KEY" ]; then
  echo "ERROR: model_keys.json 里没有模型 '$MODEL' 的 key" >&2; exit 1
fi
echo "model=$MODEL  key长度=${#TARGET_KEY}  upstream=$TARGET_UPSTREAM  port=$PORT  run_tag=$RUN_TAG"

LOGDIR="$HERE/logs_multi/${RUN_TAG}"
mkdir -p "$LOGDIR"

export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

# ── API probe ──
HTTP_CODE=$(curl -sS -m 60 -o /tmp/probe_${RUN_TAG}.txt -w '%{http_code}' \
  -X POST "${TARGET_UPSTREAM}/v1/chat/completions" \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer ${TARGET_KEY}" \
  -d "{\"model\":\"${MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"Say hello\"}],\"max_tokens\":10}" 2>&1 || echo "000")
if [ "$HTTP_CODE" != "200" ]; then
  echo "ERROR: ${MODEL} API probe failed (HTTP $HTTP_CODE)"
  echo "  Response: $(cat /tmp/probe_${RUN_TAG}.txt 2>/dev/null | head -5)"
  exit 1
fi
echo "API probe passed (HTTP 200)"

# ── 启动 gw_proxy（arm6 单臂 1 个端口）──
cd /nas_train/app.e0031982/harness_work
fuser -k ${PORT}/tcp 2>/dev/null || true
sleep 0.3
: > "/tmp/gw_proxy_usage_${RUN_TAG}_arm6.jsonl"
GW_API_KEY="$TARGET_KEY" GW_UPSTREAM="$TARGET_UPSTREAM" \
  GW_PROXY_PORT="$PORT" GW_PROXY_HOST=127.0.0.1 \
  GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}_arm6.jsonl" \
  setsid python3 "$GW_PROXY_PY" > "/tmp/gw_proxy_${RUN_TAG}_arm6.log" 2>&1 &
echo "  gw_proxy port=$PORT PID=$!"
sleep 2
ss -tln 2>/dev/null | grep -q ":${PORT} " && echo "  proxy UP" || { echo "  proxy DOWN (check /tmp/gw_proxy_${RUN_TAG}_arm6.log)"; exit 1; }

cd "$HERE"

# ── 启动 arm6（qiming + --lang en）──
export GW_PROXY_PORT="$PORT"
export HARNESS_MODEL="$MODEL"
export GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}_arm6.jsonl"
export QIMING_WORKDIRS="/dev/shm/harness_qiming_arm6_${RUN_TAG}/workdirs"
QIMING_OUT="$VF_DIR/predictions_ablate_arm6_${RUN_TAG}"
mkdir -p "$QIMING_OUT"
export QIMING_HOME_ROOT="/nas_inference/app.e0031982/harness_traces/qiming_arm6_sessions_${RUN_TAG}"

if [ "$CMD" = "canary" ]; then
  echo "Starting arm6 CANARY (1 题 $IID) ..."
  python3 "$HERE/run_qiming_predict.py" \
    --canary "$IID" \
    --out-dir "$QIMING_OUT" \
    --timeout 1800 \
    --run-tag "$RUN_TAG" \
    --lang en 2>&1
else
  LOG="$LOGDIR/arm6_qiming_en_${RUN_TAG}.log"
  echo "Starting arm6 FULL 500 (--lang en) -> $LOG"
  nice -n 19 setsid python3 "$HERE/run_qiming_predict.py" \
    --ids-file "$IDS_FILE" \
    --out-dir "$QIMING_OUT" \
    --timeout 1800 \
    --shard-id 0 --num-shards 1 \
    --run-tag "$RUN_TAG" \
    --lang en \
    > "$LOG" 2>&1 &
  echo "  PID=$!"
  echo ""
  echo "arm6 launched. Monitor: bash $0 status $PORT $RUN_TAG"
  echo "Logs: $LOG"
fi
