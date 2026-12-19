#!/bin/bash
# launch_swebench_6x500_any_model.sh — SWE-bench Verified 500 × 6 臂，任意模型（并发多组评测框架）
#
# 用途：一套脚本跑「任意模型 × SWE-bench Verified 500 × 6 臂」，
#       支持多组并发（每组独立端口段 + run_tag + trace 隔离）。
#
# 6 臂（与 6x500 消融一致）：
#   arm0 zhulong        无 policy / thinking low
#   arm1 zhulong        无 policy / thinking medium
#   arm2 zhulong-policy 有 policy / thinking low
#   arm3 zhulong-policy 有 policy / thinking medium
#   arm4 cline-patched  无 policy / thinking medium
#   arm5 qiming         无 policy / N/A
#
# 用法：
#   bash launch_swebench_6x500_any_model.sh <MODEL> [PORT_BASE] [RUN_TAG]
#     MODEL     = model_keys.json 里的模型名（如 glm-5.2 / kimi-k2.6-cloud / qwen3.8-27b / deepseek-v4-flash）
#     PORT_BASE = 端口段基址（每组 6 臂占 PORT_BASE ~ PORT_BASE+5；默认 9110）
#     RUN_TAG   = 实验 tag（默认 MMDD_<模型名缩写>6x500；必带日期，见 2026-12-11 用户令）
#
#   子命令：
#     bash $0 status [PORT_BASE] [RUN_TAG]
#     bash $0 stop   [PORT_BASE] [RUN_TAG]
#     bash $0 preflight [PORT_BASE] [RUN_TAG]
#
# key 从 ~/.cline/data/settings/model_keys.json 按模型名读（非 repo、权限 600，绝不入 git）。

set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
VF_DIR="$HERE/swebench_verified_full"
GW_PROXY_PY="/nas_train/app.e0031982/harness_work/gw_proxy.py"

CMD="${1:-}"
MODEL="${2:-}"
PORT_BASE="${3:-9110}"
RUN_TAG="${4:-}"

case "$CMD" in
  status|stop|preflight)
    ;;  # 子命令：$2=MODEL $3=PORT_BASE $4=RUN_TAG（已按位置解析）
  *)
    # 无子命令（放全量）：$1=MODEL $2=PORT_BASE $3=RUN_TAG
    MODEL="$CMD"
    PORT_BASE="${2:-9110}"
    RUN_TAG="${3:-}"
    ;;
esac
if [ -z "$MODEL" ]; then
  echo "用法: bash $0 <MODEL> [PORT_BASE] [RUN_TAG]" >&2
  echo "  或  bash $0 {status|stop|preflight} [PORT_BASE] [RUN_TAG]" >&2
  exit 1
fi

# 读 key + upstream（从 model_keys.json，非 providers.json）
MODEL_KEYS="$HOME/.cline/data/settings/model_keys.json"
if [ ! -f "$MODEL_KEYS" ]; then
  echo "ERROR: 找不到 $MODEL_KEYS（多组评测框架的 key 存储）" >&2
  exit 1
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
  echo "ERROR: model_keys.json 里没有模型 '$MODEL' 的 key" >&2
  exit 1
fi
echo "model=$MODEL  key长度=${#TARGET_KEY}  upstream=$TARGET_UPSTREAM"

# 默认 run_tag：MMDD_<模型名去点去连字符>6x500
if [ -z "$RUN_TAG" ]; then
  _slug=$(echo "$MODEL" | tr '.-' '__')
  RUN_TAG="$(date +%m%d)_${_slug}6x500"
fi

LOGDIR="$HERE/logs_multi/${RUN_TAG}"
mkdir -p "$LOGDIR"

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

# 6 臂（arm0-4 config + arm5 qiming 单独启动）
CONFIGS=(
  "0:zhulong:none:low"
  "1:zhulong:none:medium"
  "2:zhulong:policy:low"
  "3:zhulong:policy:medium"
  "4:cline-patched:none:medium"
)
IDS_FILE="$VF_DIR/verified_500_ids.txt"

# ── preflight ──
if [ "$CMD" = "preflight" ]; then
  echo "=== preflight policy check (${RUN_TAG}) ==="
  PFC="$HERE/preflight_policy_check.sh"
  FAIL=0
  for id in 2 3; do
    n=$(ls "$VF_DIR/predictions_ablate_${id}_${RUN_TAG}"/*__*__*.json 2>/dev/null | wc -l || echo 0)
    bash "$PFC" "$id" "zhulong-policy" "/tmp/zhulong_policy_*/policy_audit.ndjson" "$n" "ablate_${id}_${RUN_TAG}" \
      || { echo "  arm${id} preflight FAILED"; FAIL=1; }
  done
  bash "$PFC" "4" "cline-patched" "/tmp/cline_policy_*/policy_audit.ndjson" "0" "ablate_4_${RUN_TAG}" \
    || { echo "  arm4 preflight FAILED"; FAIL=1; }
  [ "$FAIL" -eq 1 ] && { echo "PREFLIGHT RESULT: ABORT"; exit 1; }
  echo "PREFLIGHT RESULT: ALL PASS"
  exit 0
fi

# ── status ──
if [ "$CMD" = "status" ]; then
  echo "=== SWE-bench Verified · ${MODEL} 6×500 status (${RUN_TAG}) ==="
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id h pol think <<< "$cfg"
    case "$h:$pol" in
      zhulong:policy) hn="zhulong-policy";;
      zhulong:*)      hn="zhulong";;
      *)              hn="$h";;
    esac
    pf="$VF_DIR/reports/progress_ablate_${id}_${RUN_TAG}_${hn}.json"
    done_n=0; patch_n=0; infra_n=0
    if [ -f "$pf" ]; then
      read -r done_n patch_n infra_n < <(python3 -c "
import json
d=json.load(open('$pf'))
r=d.get('results',[])
print(len(r), sum(1 for x in r if x.get('model_patch_len',0)>0), sum(1 for x in r if x.get('classification') in ('infra','blocked')))
" 2>/dev/null || echo "0 0 0")
    fi
    LOG_FILE="$LOGDIR/ablate_${id}_${RUN_TAG}.log"
    running="idle"
    if [ -f "$LOG_FILE" ]; then
      age=$(( $(date +%s) - $(stat -c %Y "$LOG_FILE" 2>/dev/null || echo 0) ))
      running=$( [ "$age" -lt 300 ] && echo "RUN" || echo "idle" )
    fi
    printf '  [%s] %-14s pol=%-6s think=%-6s  %3s/500 done | patch=%3s infra=%3s | %s\n' \
      "$id" "$h" "$pol" "$think" "$done_n" "$patch_n" "$infra_n" "$running"
  done
  QIMING_DIR="$VF_DIR/predictions_ablate_arm5_${RUN_TAG}"
  # 去重计数：只数逐 instance 文件（qiming__repo__inst.json），🚫 不数 merged 汇总 predictions_*.json
  # （2026-12-14 用户令：修复「多文件重复计数」——merged 文件 + 重复 instance 都不得计入完成数）
  q_done=$(ls "$QIMING_DIR"/*__*__*.json 2>/dev/null | wc -l || echo 0)
  printf '  [5] %-14s %-22s  %3s/500 done | %s\n' "qiming" "" "$q_done" "idle"
  echo ""
  echo "Per-arm gw_proxy status:"
  for i in $(seq 0 5); do
    p=$((PORT_BASE + i))
    echo "  arm$i gw_proxy:$p $(ss -tln 2>/dev/null | grep -q ":${p} " && echo UP || echo DOWN)"
  done
  exit 0
fi

# ── stop ──
if [ "$CMD" = "stop" ]; then
  echo "Stopping ${RUN_TAG} (6 arms + proxies ${PORT_BASE}-$((PORT_BASE+5)))..."
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id _ _ _ <<< "$cfg"
    pkill -f "predictions_ablate_${id}_${RUN_TAG}" 2>/dev/null || true
  done
  pkill -f "run_qiming_predict.*arm5_${RUN_TAG}" 2>/dev/null || true
  for i in $(seq 0 5); do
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
HTTP_CODE=$(curl -sS -m 60 -o /tmp/probe_${RUN_TAG}.txt -w '%{http_code}' \
  -X POST "${TARGET_UPSTREAM}/v1/chat/completions" \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer ${TARGET_KEY}" \
  -d "{\"model\":\"${MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"Say hello\"}],\"max_tokens\":10}" 2>&1 || echo "000")
echo "  HTTP response code: $HTTP_CODE"
if [ "$HTTP_CODE" != "200" ]; then
  echo "ERROR: ${MODEL} API probe failed (HTTP $HTTP_CODE)"
  echo "  Response: $(cat /tmp/probe_${RUN_TAG}.txt 2>/dev/null | head -5)"
  exit 1
fi
echo "API probe passed (HTTP 200)"

echo ""
echo "========================================"
echo "Step 1: Start 6 per-arm gw_proxy (${PORT_BASE}-$((PORT_BASE+5))) with ${MODEL}"
echo "========================================"
cd /nas_train/app.e0031982/harness_work
for i in $(seq 0 5); do
  port=$((PORT_BASE + i))
  fuser -k ${port}/tcp 2>/dev/null || true
  sleep 0.3
  # usage log 带 run_tag，避免多组并发互相覆盖
  : > "/tmp/gw_proxy_usage_${RUN_TAG}_arm${i}.jsonl"
  GW_API_KEY="$TARGET_KEY" GW_UPSTREAM="$TARGET_UPSTREAM" \
    GW_PROXY_PORT="$port" GW_PROXY_HOST=127.0.0.1 \
    GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}_arm${i}.jsonl" \
    setsid python3 "$GW_PROXY_PY" > "/tmp/gw_proxy_${RUN_TAG}_arm${i}.log" 2>&1 &
  echo "  arm$i port=$port PID=$!"
  sleep 0.5
done
sleep 2
echo ""
echo "=== Proxy status ==="
for i in $(seq 0 5); do
  port=$((PORT_BASE + i))
  echo "  arm$i port=$port $(ss -tln 2>/dev/null | grep -q ":${port} " && echo UP || echo DOWN)"
done

cd "$HERE"

echo ""
echo "========================================"
echo "Step 2: Update cline/zhulong configs for ${MODEL}"
echo "========================================"
# 注意：多组并发时这里写的是共享 cline_harness_data；实际 predict 走 per-arm
# DATA_DIRS（带 run_tag 隔离，见 run_verified_full.py），此步仅为兼容旧 serial 路径。
CLINE_HARNESS_GS="/nas_train/app.e0031982/harness_work/cline_harness_data/globalState.json"
if [ -f "$CLINE_HARNESS_GS" ]; then
  python3 -c "
import json, pathlib
p = pathlib.Path('$CLINE_HARNESS_GS')
d = json.loads(p.read_text())
d['openAiBaseUrl'] = 'http://127.0.0.1:${PORT_BASE}/v1'
d['openAiApiKey'] = 'dummy-key-for-proxy'
d['actModeOpenAiModelId'] = '${MODEL}'
d['planModeOpenAiModelId'] = '${MODEL}'
p.write_text(json.dumps(d, indent=2))
print('  cline harness GS → model ${MODEL}')
"
fi

echo ""
echo "========================================"
echo "Step 3: Launch 6 arms × 500 cases | ${MODEL} | ${RUN_TAG} | Start: $(date)"
echo "  Port base: ${PORT_BASE}-$((PORT_BASE+5))"
echo "  Cases: $IDS_FILE ($(wc -l < "$IDS_FILE" 2>/dev/null) ids)"
echo "  Workers per arm: $PREDICT_WORKERS"
echo "========================================"

export WORKDIR_TAG="_${RUN_TAG}"

for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id h pol think <<< "$cfg"

  export ZHULONG_THINKING="$think"
  export CLINE_THINKING="$think"
  unset ZHULONG_COMPACTION CLINE_COMPACTION 2>/dev/null || true
  export GW_PROXY_PORT=$((PORT_BASE + id))
  export GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}_arm${id}.jsonl"
  export PRED_SUBDIR="predictions_ablate_${id}_${RUN_TAG}"
  export WORKDIR_TAG="_ablate_${id}_${RUN_TAG}"
  export EVAL_TAG="ablate_${id}_${RUN_TAG}_"
  export RUN_ID_PREFIX="verified_full_ablate_${id}_${RUN_TAG}"

  case "$h:$pol" in
    zhulong:policy) HARNESS_NAME="zhulong-policy";;
    zhulong:*)      HARNESS_NAME="zhulong";;
    *)              HARNESS_NAME="$h";;
  esac

  LOG="$LOGDIR/ablate_${id}_${RUN_TAG}.log"

  EXISTING_PID=$(pgrep -f "predictions_ablate_${id}_${RUN_TAG}" 2>/dev/null || true)
  if [ -n "$EXISTING_PID" ]; then
    echo "SKIP [#$id] already running (PID=$EXISTING_PID)"
    continue
  fi

  echo "Starting [#$id] $HARNESS_NAME pol=$pol think=$think workers=$PREDICT_WORKERS -> $LOG"
  nice -n 19 setsid python3 "$VF_DIR/run_verified_full.py" predict \
    --harness "$HARNESS_NAME" --workers "$PREDICT_WORKERS" \
    --ids-file "$IDS_FILE" \
    > "$LOG" 2>&1 &
  echo "  PID=$!"
  sleep 5
done

# arm5 (Qiming)
export GW_PROXY_PORT=$((PORT_BASE + 5))
export HARNESS_MODEL="$MODEL"
QIMING_OUT="$VF_DIR/predictions_ablate_arm5_${RUN_TAG}"
mkdir -p "$QIMING_OUT"
export QIMING_HOME_ROOT="/nas_inference/app.e0031982/harness_traces/qiming_arm5_sessions_${RUN_TAG}"
LOG="$LOGDIR/arm5_qiming_${RUN_TAG}.log"
echo "Starting [#5] qiming workers=3 -> $LOG"
nice -n 19 setsid python3 "$HERE/run_qiming_predict.py" \
  --ids-file "$IDS_FILE" \
  --out-dir "$QIMING_OUT" \
  --timeout 1800 \
  --shard-id 0 --num-shards 1 \
  --run-tag "$RUN_TAG" \
  > "$LOG" 2>&1 &
echo "  PID=$!"

echo ""
echo "All 6 arms launched. Monitor: bash $0 status $PORT_BASE $RUN_TAG"
echo "Stop: bash $0 stop $PORT_BASE $RUN_TAG"
echo "Logs: $LOGDIR/"
