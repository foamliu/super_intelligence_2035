#!/bin/bash
# launch_tb_arm6_en.sh — TerminalBench 2.1 arm6 = qiming + 英文 system prompt（89 题，doubao）
#
# 2026-12-23 用户令：TB 2.1 + doubao 这组也补 arm6（qiming + --lang en）。
#   与 TB arm5（terminalbench.agents.qiming:QimingTB，中文）唯一不同 = --lang en
#   （逐字等价翻译，commit 08a3ec3，复用 qiming CLI 的 --lang zh|en）。
#   走 harbor 框架（docker/trial），不复用 SWE-bench 的 run_qiming_predict.py。
#
# 用法：
#   bash $0 [MODEL] [PORT] [RUN_TAG] [canary|full]
#     默认 MODEL=doubao-seed-2.0-pro-cloud PORT=9156 RUN_TAG=1222_doubao_tb6x89_arm6_en
#   status / stop：
#   bash $0 status [PORT] [RUN_TAG]
#   bash $0 stop   [PORT] [RUN_TAG]
#
# key 从 ~/.cline/data/settings/model_keys.json 按模型名读（非 repo、权限 600，绝不入 git）。

set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
GW_PROXY_PY="/nas_train/app.e0031982/harness_work/gw_proxy.py"
TB_DIR="${TB_DIR:-$HOME/terminal-bench}"
JOBS_ROOT="$HERE/terminalbench"
OVERLAY="$JOBS_ROOT/overlay-network-host.yml"

CMD="${1:-full}"
case "$CMD" in
  status|stop)
    PORT="${2:-9156}"; RUN_TAG="${3:-1222_doubao_tb6x89_arm6_en}"
    ;;
  *)
    MODEL="$CMD"; PORT="${2:-9156}"; RUN_TAG="${3:-1222_doubao_tb6x89_arm6_en}"; SUB="${4:-full}"
    ;;
esac

if [ "$CMD" = "status" ]; then
  jd="$JOBS_ROOT/jobs_arm6_${RUN_TAG}"
  n=$(find "$jd" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l || echo 0)
  run_n=$(pgrep -fc "harbor.*jobs_arm6_${RUN_TAG}" 2>/dev/null || echo 0)
  printf '[arm6] %s  %s/89 task dirs | harbor_procs=%s | gw_proxy:%s %s\n' \
    "$RUN_TAG" "$n" "$run_n" "$PORT" \
    "$(ss -tln 2>/dev/null | grep -q ":${PORT} " && echo UP || echo DOWN)"
  exit 0
fi

if [ "$CMD" = "stop" ]; then
  echo "Stopping TB arm6 ${RUN_TAG} (port ${PORT})..."
  pkill -f "jobs_arm6_${RUN_TAG}" 2>/dev/null || true
  fuser -k ${PORT}/tcp 2>/dev/null || true
  echo "Done."
  exit 0
fi

MODEL="${MODEL:-doubao-seed-2.0-pro-cloud}"
N_TASKS_FLAG=""
if [ "$SUB" = "canary" ]; then
  N_TASKS_FLAG="--n-tasks 1"
  echo "  canary mode: 只跑 1 题"
fi

# ── 读 key + upstream ──
MODEL_KEYS="$HOME/.cline/data/settings/model_keys.json"
[ -f "$MODEL_KEYS" ] || { echo "ERROR: 找不到 $MODEL_KEYS"; exit 1; }
read -r TARGET_KEY TARGET_UPSTREAM < <(python3 -c "
import json, os
d = json.load(open(os.path.expanduser('~/.cline/data/settings/model_keys.json')))
e = d.get('$MODEL')
print(e.get('key','') if e else '', e.get('upstream','') if e else '')
")
[ -n "$TARGET_KEY" ] || { echo "ERROR: model_keys.json 里没有 '$MODEL'"; exit 1; }
echo "model=$MODEL  key长度=${#TARGET_KEY}  upstream=$TARGET_UPSTREAM  port=$PORT  run_tag=$RUN_TAG"

export PATH="$HOME/.bun/bin:$HOME/.local/bin:$PATH"
export PYTHONPATH="$HERE:${PYTHONPATH:-}"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

# ── preflight ──
[ -d "$TB_DIR" ] || { echo "ERROR: TB 数据源不存在 $TB_DIR"; exit 1; }
N_TASKS=$(ls "$TB_DIR" 2>/dev/null | grep -v '^\.' | grep -c . || echo 0)
echo "TB dataset: $TB_DIR ($N_TASKS tasks, 期望 89)"
command -v harbor >/dev/null 2>&1 || { echo "ERROR: harbor 不在 PATH"; exit 1; }
echo "harbor: $(command -v harbor)"
[ -f "$OVERLAY" ] || { echo "ERROR: overlay 不存在 $OVERLAY"; exit 1; }

# ── API probe ──
HTTP_CODE=$(curl -sS -m 60 -o /tmp/probe_tb_arm6_${RUN_TAG}.txt -w '%{http_code}' \
  -X POST "${TARGET_UPSTREAM}/v1/chat/completions" \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer ${TARGET_KEY}" \
  -d "{\"model\":\"${MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"Say hello\"}],\"max_tokens\":10}" 2>&1 || echo "000")
[ "$HTTP_CODE" = "200" ] || { echo "ERROR: ${MODEL} probe HTTP $HTTP_CODE"; cat /tmp/probe_tb_arm6_${RUN_TAG}.txt 2>/dev/null | head -5; exit 1; }
echo "API probe HTTP 200"

# ── gw_proxy（arm6 单臂 1 端口）──
cd /nas_train/app.e0031982/harness_work
fuser -k ${PORT}/tcp 2>/dev/null || true
sleep 0.3
: > "/tmp/gw_proxy_usage_${RUN_TAG}_tb_arm6.jsonl"
GW_API_KEY="$TARGET_KEY" GW_UPSTREAM="$TARGET_UPSTREAM" \
  GW_PROXY_PORT="$PORT" GW_PROXY_HOST=127.0.0.1 \
  GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}_tb_arm6.jsonl" \
  setsid python3 "$GW_PROXY_PY" > "/tmp/gw_proxy_${RUN_TAG}_tb_arm6.log" 2>&1 &
echo "  gw_proxy port=$PORT PID=$!"
sleep 2
ss -tln 2>/dev/null | grep -q ":${PORT} " && echo "  proxy UP" || { echo "  proxy DOWN (见 /tmp/gw_proxy_${RUN_TAG}_tb_arm6.log)"; exit 1; }

cd "$HERE"

# ── harbor run arm6 ──
export TB_MODEL="$MODEL"
export TB_BASE_URL="http://127.0.0.1:${PORT}/v1"
export TB_API_KEY="dummy-key-for-proxy"

jobs_dir="$JOBS_ROOT/jobs_arm6_${RUN_TAG}"
mkdir -p "$jobs_dir"
LOG="$JOBS_ROOT/manifests_arm6_${RUN_TAG}.log"

echo "Starting [arm6] QimingTB lang=en port=$PORT -> $jobs_dir"
nice -n 19 setsid harbor run \
  -p "$TB_DIR" \
  --agent "terminalbench.agents.qiming:QimingTB" \
  --model "$MODEL" \
  --ak "lang=en" \
  -k 1 --n-concurrent 1 \
  --extra-docker-compose "$OVERLAY" \
  --jobs-dir "$jobs_dir" \
  $N_TASKS_FLAG \
  > "$LOG" 2>&1 &
echo "  harbor PID=$!"

echo ""
echo "TB arm6 launched. Monitor: bash $0 status $PORT $RUN_TAG"
echo "Stop: bash $0 stop $PORT $RUN_TAG"
echo "Log: $LOG"
