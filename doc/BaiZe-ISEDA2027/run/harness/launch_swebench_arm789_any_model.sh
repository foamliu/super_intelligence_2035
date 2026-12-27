#!/bin/bash
# launch_swebench_arm789_any_model.sh — SWE-bench Verified 500 新增 arm7/8/9（opencode / pi / codex）
#
# 2026-12-27 用户令（10-way 扩 3 臂）：在 arm0-6 基础上加 arm7=opencode / arm8=pi / arm9=codex。
# 复用 run_harness.py 现成 OpencodeDriver / PiDriver / CodexDriver（run_verified_full.py 已支持）。
#
# 3 臂（与 6/7-way arm 口径一致；harness 名 = predict 文件前缀）：
#   arm7 opencode  none  默认    opencode v1.19.6 (--model gw/<MODEL> --auto)
#   arm8 pi        none  默认    @earendil-works/pi-coding-agent v1.6.1 (bun + -p print mode)
#   arm9 codex     none  默认    codex exec (--sandbox workspace-write --skip-git-repo-check --json)
#
# 用法：
#   bash launch_swebench_arm789_any_model.sh <MODEL> [PORT_BASE] [RUN_TAG]
#     MODEL     = model_keys.json 里的模型名（deepseek-v4-pro-cloud / kimi-k2.6-cloud / glm-5.2 / deepseek-v4-flash）
#     PORT_BASE = 3 个 arm 端口基址（arm7=PORT_BASE+0 / arm8=+1 / arm9=+2；默认 9170）
#     RUN_TAG   = 与 arm0-5 同批 run_tag（如 1213_deepseek6x500）；默认 MMDD_<slug>6x500
#
#   子命令：
#     bash $0 status [PORT_BASE] [RUN_TAG]     # 需第 2 参放 MODEL 前？→ 见下方参数解析
#     bash $0 stop   [PORT_BASE] [RUN_TAG]
#
# key 从 ~/.cline/data/settings/model_keys.json 按模型名读（非 repo、权限 600，绝不入 git）。
#
# predict 产物：predictions_ablate_arm<7|8|9>_<RUN_TAG>/<harness>__*.json
# eval 产物：  eval_ablate_arm<7|8|9>_<RUN_TAG>_<harness>.json
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
VF_DIR="$HERE/swebench_verified_full"
GW_PROXY_PY="/nas_train/app.e0031982/harness_work/gw_proxy.py"
CFG_DIR="/nas_inference/app.e0031982/harness_traces/arm789_config"

CMD="${1:-}"
MODEL="${2:-}"
PORT_BASE="${3:-9170}"
RUN_TAG="${4:-}"

case "$CMD" in
  status|stop)
    ;;  # 子命令：$2=MODEL $3=PORT_BASE $4=RUN_TAG
  *)
    MODEL="$CMD"; PORT_BASE="${2:-9170}"; RUN_TAG="${3:-}"
    ;;
esac
if [ -z "$MODEL" ]; then
  echo "用法: bash $0 <MODEL> [PORT_BASE] [RUN_TAG]" >&2
  echo "  或  bash $0 {status|stop} <MODEL> [PORT_BASE] [RUN_TAG]" >&2
  exit 1
fi

MODEL_KEYS="$HOME/.cline/data/settings/model_keys.json"
if [ ! -f "$MODEL_KEYS" ]; then
  echo "ERROR: 找不到 $MODEL_KEYS" >&2; exit 1
fi
read -r TARGET_KEY TARGET_UPSTREAM < <(python3 -c "
import json, os
d = json.load(open(os.path.expanduser('~/.cline/data/settings/model_keys.json')))
e = d.get('$MODEL')
print(e.get('key',''), e.get('upstream','')) if e else print('', '')
")
if [ -z "$TARGET_KEY" ]; then
  echo "ERROR: model_keys.json 里没有模型 '$MODEL' 的 key" >&2; exit 1
fi
echo "model=$MODEL  key长度=${#TARGET_KEY}  upstream=$TARGET_UPSTREAM"

if [ -z "$RUN_TAG" ]; then
  _slug=$(echo "$MODEL" | tr '.-' '__')
  RUN_TAG="$(date +%m%d)_${_slug}6x500"
fi

LOGDIR="$HERE/logs_multi/${RUN_TAG}"
mkdir -p "$LOGDIR" "$CFG_DIR"

export HARNESS_REPORT_MODEL="$MODEL"
export HARNESS_RUN_TAG="$RUN_TAG"
export HARNESS_REPORT_SLUG=$(echo "$MODEL" | tr '.-' '_')
export HARNESS_MODEL="$MODEL"
export MODEL_SUFFIX="$MODEL"
export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true
export OPENAI_API_KEY="dummy-key-for-proxy"
export PREDICT_WORKERS="${PREDICT_WORKERS:-8}"

IDS_FILE="$VF_DIR/verified_500_ids.txt"

# 3 臂：id:harness（端口 = PORT_BASE + (id-7)）
CONFIGS=(
  "7:opencode"
  "8:pi"
  "9:codex"
)

# ── status ──
if [ "$CMD" = "status" ]; then
  echo "=== SWE-bench Verified · ${MODEL} arm7/8/9 status (${RUN_TAG}) ==="
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id h <<< "$cfg"
    pf="$VF_DIR/predictions_ablate_arm${id}_${RUN_TAG}"
    done_n=$(ls "$pf"/${h}__*.json 2>/dev/null | wc -l || echo 0)
    LOG_FILE="$LOGDIR/ablate_arm${id}_${RUN_TAG}.log"
    running="idle"
    if [ -f "$LOG_FILE" ]; then
      age=$(( $(date +%s) - $(stat -c %Y "$LOG_FILE" 2>/dev/null || echo 0) ))
      running=$( [ "$age" -lt 300 ] && echo "RUN" || echo "idle" )
    fi
    port=$((PORT_BASE + id - 7))
    printf '  [%s] %-9s  %3s/500 done | gw_proxy:%s %s | %s\n' \
      "$id" "$h" "$done_n" "$port" \
      "$(ss -tln 2>/dev/null | grep -q ":${port} " && echo UP || echo DOWN)" "$running"
  done
  exit 0
fi

# ── stop ──
if [ "$CMD" = "stop" ]; then
  echo "Stopping ${RUN_TAG} arm7/8/9 (proxies ${PORT_BASE}-$((PORT_BASE+2)))..."
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id _ <<< "$cfg"
    pkill -f "predictions_ablate_arm${id}_${RUN_TAG}" 2>/dev/null || true
  done
  for i in 0 1 2; do
    p=$((PORT_BASE + i))
    fuser -k ${p}/tcp 2>/dev/null || true
  done
  echo "Done."
  exit 0
fi

# ── launch ──
echo "========================================"
echo "Step 0: ${MODEL} API connectivity probe"
echo "========================================"
HTTP_CODE=$(curl -sS -m 60 -o /tmp/probe_arm789_${RUN_TAG}.txt -w '%{http_code}' \
  -X POST "${TARGET_UPSTREAM}/v1/chat/completions" \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer ${TARGET_KEY}" \
  -d "{\"model\":\"${MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"Say hello\"}],\"max_tokens\":10}" 2>&1 || echo "000")
echo "  HTTP response code: $HTTP_CODE"
if [ "$HTTP_CODE" != "200" ]; then
  echo "ERROR: ${MODEL} API probe failed (HTTP $HTTP_CODE)"
  echo "  Response: $(cat /tmp/probe_arm789_${RUN_TAG}.txt 2>/dev/null | head -5)"
  exit 1
fi
echo "API probe passed (HTTP 200)"

echo ""
echo "Step 1: Start 3 per-arm gw_proxy (${PORT_BASE}-$((PORT_BASE+2))) + per-arm config"
cd /nas_train/app.e0031982/harness_work
for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id h <<< "$cfg"
  port=$((PORT_BASE + id - 7))
  fuser -k ${port}/tcp 2>/dev/null || true
  sleep 0.3
  : > "/tmp/gw_proxy_usage_${RUN_TAG}_arm${id}.jsonl"
  GW_API_KEY="$TARGET_KEY" GW_UPSTREAM="$TARGET_UPSTREAM" \
    GW_PROXY_PORT="$port" GW_PROXY_HOST=127.0.0.1 \
    GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}_arm${id}.jsonl" \
    setsid python3 "$GW_PROXY_PY" > "/tmp/gw_proxy_${RUN_TAG}_arm${id}.log" 2>&1 &
  echo "  arm$id ($h) port=$port PID=$!"
  sleep 0.5
done
sleep 2

# 生成 per-arm opencode config（arm7）与 pi models.json（arm8），把 gw 指到本 arm 端口。
# （opencode 用 OPENCODE_CONFIG 覆盖；pi 用 PI_CODING_AGENT_DIR 覆盖；codex 走 GW_PROXY_PORT env。）
OPCODE_PORT=$((PORT_BASE + 0))
PI_PORT=$((PORT_BASE + 1))
OPCODE_CFG="$CFG_DIR/opencode_arm7_${RUN_TAG}.json"
PI_DIR="$CFG_DIR/pi_arm8_${RUN_TAG}"

python3 - "$MODEL" "$OPCODE_PORT" "$OPCODE_CFG" <<'PY'
import json, sys
model, port, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
cfg = {
    "$schema": "https://opencode.ai/config.json",
    "model": f"gw/{model}",
    "provider": {
        "gw": {
            "npm": "@ai-sdk/openai-compatible",
            "name": f"gw_proxy arm7 ({model})",
            "options": {
                "baseURL": f"http://127.0.0.1:{port}/v1",
                "apiKey": "dummy-key-for-proxy",
            },
            "models": {
                model: {"name": model, "tool_call": True, "reasoning": True},
            },
        }
    },
}
json.dump(cfg, open(out, "w"), indent=2)
print(f"  opencode config -> {out} (gw baseURL 127.0.0.1:{port})")
PY

mkdir -p "$PI_DIR"
python3 - "$MODEL" "$PI_PORT" "$PI_DIR/models.json" <<'PY'
import json, sys
model, port, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
cfg = {
    "providers": {
        "gw": {
            "baseUrl": f"http://127.0.0.1:{port}/v1",
            "api": "openai-completions",
            "apiKey": "dummy-key-for-proxy",
            "compat": {"supportsDeveloperRole": False, "supportsReasoningEffort": False},
            "models": [
                {"id": model, "name": f"{model} (via gw_proxy)",
                 "reasoning": False, "input": ["text"],
                 "contextWindow": 131072, "maxTokens": 8192}
            ],
            "options": {},
        }
    }
}
json.dump(cfg, open(out, "w"), indent=2)
print(f"  pi config -> {out} (gw baseUrl 127.0.0.1:{port})")
PY

cd "$HERE"

echo ""
echo "Step 2: Launch 3 arms × 500 cases | ${MODEL} | ${RUN_TAG} | Start: $(date)"
echo "  Port base: ${PORT_BASE}-$((PORT_BASE+2))  Cases: $IDS_FILE ($(wc -l < "$IDS_FILE" 2>/dev/null) ids)"

for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id h <<< "$cfg"
  port=$((PORT_BASE + id - 7))

  export GW_PROXY_PORT="$port"
  export GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}_arm${id}.jsonl"
  export PRED_SUBDIR="predictions_ablate_arm${id}_${RUN_TAG}"
  export WORKDIR_TAG="_ablate_arm${id}_${RUN_TAG}"
  export EVAL_TAG="ablate_arm${id}_${RUN_TAG}_"
  export RUN_ID_PREFIX="verified_full_ablate_arm${id}_${RUN_TAG}"
  unset OPENCODE_CONFIG PI_CODING_AGENT_DIR 2>/dev/null || true

  if [ "$h" = "opencode" ]; then
    export OPENCODE_CONFIG="$OPCODE_CFG"
  elif [ "$h" = "pi" ]; then
    export PI_CODING_AGENT_DIR="$PI_DIR"
  fi

  LOG="$LOGDIR/ablate_arm${id}_${RUN_TAG}.log"
  EXISTING_PID=$(pgrep -f "predictions_ablate_arm${id}_${RUN_TAG}" 2>/dev/null || true)
  if [ -n "$EXISTING_PID" ]; then
    echo "SKIP [#$id] already running (PID=$EXISTING_PID)"
    continue
  fi

  echo "Starting [#$id] $h workers=$PREDICT_WORKERS port=$port -> $LOG"
  nice -n 19 setsid python3 "$VF_DIR/run_verified_full.py" predict \
    --harness "$h" --workers "$PREDICT_WORKERS" \
    --ids-file "$IDS_FILE" \
    > "$LOG" 2>&1 &
  echo "  PID=$!"
  sleep 5
done

echo ""
echo "All 3 arms launched. Monitor: bash $0 status $PORT_BASE $RUN_TAG"
echo "Stop: bash $0 stop $PORT_BASE $RUN_TAG"
echo "Logs: $LOGDIR/"
