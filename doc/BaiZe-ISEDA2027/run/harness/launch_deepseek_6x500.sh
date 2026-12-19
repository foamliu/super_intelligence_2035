#!/bin/bash
# launch_deepseek_6x500.sh — SWE-bench Verified 500 × 6 arms with deepseek-v4-pro-cloud
#
# User order 2026-12-11: 修改设定 10臂→6臂，去掉 compaction 维度，重启评测。
# 6 臂 = zhulong (policy × thinking 2×2=4) + cline-patched 基线 + qiming 基线。
#
# | # | harness | policy | thinking |
# | 0 | zhulong        | none   | low      |
# | 1 | zhulong        | none   | medium   |
# | 2 | zhulong(policy)| policy | low      |
# | 3 | zhulong(policy)| policy | medium   |
# | 4 | cline-patched  | none   | medium   |
# | 5 | qiming         | none   | N/A      |
#
# Policy 修复沿用：arm2/3 补 CLINE_REQUIRED_PLUGINS=agent-policy-engine；arm0/1/4/5 无 policy。
# Usage:
#   bash launch_deepseek_6x500.sh                # launch all 6 arms
#   bash launch_deepseek_6x500.sh status         # show progress
#   bash launch_deepseek_6x500.sh stop           # kill all 6 + proxies
#   bash launch_deepseek_6x500.sh preflight      # policy 配置断言
#

set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
VF_DIR="$HERE/swebench_verified_full"
LOGDIR="$HERE/logs_deepseek_pro"
mkdir -p "$LOGDIR"

TARGET_MODEL="deepseek-v4-pro-cloud"
TARGET_UPSTREAM="http://agi-gateway.cxmt.com/cloud"
GW_PROXY_PY="/nas_train/app.e0031982/harness_work/gw_proxy.py"

# Read deepseek key from providers.json (not hardcoded, not in repo).
# 2026-12-13 用户令: 允许复用任一 model 名以 "deepseek" 开头的 provider（同网关同 key），
# 或显式 export DEEPSEEK_API_KEY；key 绝不入 repo。
TARGET_KEY=$(python3 -c "
import json, os
p = os.path.expanduser('~/.cline/data/settings/providers.json')
d = json.load(open(p))
for name, prov in d.get('providers', {}).items():
    s = prov.get('settings', {})
    m = str(s.get('model', ''))
    if m == '$TARGET_MODEL' or m.startswith('deepseek'):
        print(s.get('apiKey', ''))
        break
" 2>/dev/null || echo "")

if [ -z "$TARGET_KEY" ]; then TARGET_KEY="${DEEPSEEK_API_KEY:-}"; fi
if [ -z "$TARGET_KEY" ]; then
  echo "ERROR: no API key for $TARGET_MODEL. Add a providers.json entry (model=$TARGET_MODEL) or export DEEPSEEK_API_KEY; key must NOT enter the repo." >&2
  exit 1
fi
echo "DeepSeek key read (length=${#TARGET_KEY})"

# 5 条 config（arm0-4）+ arm5 = qiming（单独启动）
# 格式 id:harness:policy:thinking（compaction 维度已去掉，全部默认 basic）
CONFIGS=(
  "0:zhulong:none:low"
  "1:zhulong:none:medium"
  "2:zhulong:policy:low"
  "3:zhulong:policy:medium"
  "4:cline-patched:none:medium"
)

IDS_FILE="$VF_DIR/verified_500_ids.txt"
RUN_TAG="1213_deepseek6x500"
# 2026-12-13 用户令: config-hash manifest 与报告必须按 deepseek 口径生成
export HARNESS_REPORT_MODEL="$TARGET_MODEL"
export HARNESS_RUN_TAG="$RUN_TAG"
export HARNESS_REPORT_SLUG="deepseek_v4_pro"

export HARNESS_MODEL="$TARGET_MODEL"
export MODEL_SUFFIX="$TARGET_MODEL"
export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true
export OPENAI_API_KEY="dummy-key-for-proxy"
export PREDICT_WORKERS="${PREDICT_WORKERS:-8}"

# ── preflight ──（防再犯机制④ · 2026-12-10 用户令）
# 用法: bash launch_deepseek_6x500.sh preflight
# 对 arm2/3（应带 policy）与 arm4（应无 policy）跑 preflight_policy_check.sh，
# 未满足则 ABORT（exit 1）。
if [ "${1:-}" = "preflight" ]; then
  echo "=== preflight policy check (6x500) ==="
  PFC="$HERE/preflight_policy_check.sh"
  FAIL=0
  for id in 2 3; do
    n=$(ls "$VF_DIR/predictions_ablate_${id}_${RUN_TAG}"/*__*__*.json 2>/dev/null | wc -l || echo 0)
    bash "$PFC" "$id" "zhulong-policy" "/tmp/zhulong_policy_*/policy_audit.ndjson" "$n" "ablate_${id}_${RUN_TAG}" \
      || { echo "  arm${id} preflight FAILED"; FAIL=1; }
  done
  # arm4 应无 policy：audit glob 应 0 匹配（限定当前 run_tag）
  bash "$PFC" "4" "cline-patched" "/tmp/cline_policy_*/policy_audit.ndjson" "0" "ablate_4_${RUN_TAG}" \
    || { echo "  arm4 preflight FAILED"; FAIL=1; }
  if [ "$FAIL" -eq 1 ]; then
    echo "PREFLIGHT RESULT: ABORT (some arm failed)"
    exit 1
  fi
  echo "PREFLIGHT RESULT: ALL PASS"
  exit 0
fi

# ── status ──
if [ "${1:-}" = "status" ]; then
  echo "=== SWE-bench Verified · deepseek-pro 6×500 status ==="
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id h pol think <<< "$cfg"
    if [ "$h" = "zhulong" ] && [ "$pol" = "policy" ]; then
      hn="zhulong-policy"
    elif [ "$h" = "zhulong" ]; then
      hn="zhulong"
    else
      hn="$h"
    fi
    pf="$VF_DIR/reports/progress_ablate_${id}_${RUN_TAG}_${hn}.json"
    done_n=0; patch_n=0; infra_n=0; tok_in=0; tok_out=0
    if [ -f "$pf" ]; then
      read -r done_n patch_n infra_n tok_in tok_out < <(python3 -c "
import json
d=json.load(open('$pf'))
r=d.get('results',[])
print(len(r), sum(1 for x in r if x.get('model_patch_len',0)>0), sum(1 for x in r if x.get('classification') in ('infra','blocked')), sum(x.get('input_tokens',0) or 0 for x in r), sum(x.get('output_tokens',0) or 0 for x in r))
" 2>/dev/null || echo "0 0 0 0 0")
    fi
    LOG_FILE="$LOGDIR/ablate_${id}_${RUN_TAG}.log"
    if [ -f "$LOG_FILE" ]; then
      age=$(( $(date +%s) - $(stat -c %Y "$LOG_FILE" 2>/dev/null || echo 0) ))
      running=$( [ "$age" -lt 300 ] && echo "RUN" || echo "idle" )
    else
      running="idle"
    fi
    printf '  [%s] %-14s pol=%-6s think=%-6s  %3s/500 done | patch=%3s infra=%3s | tok_in=%s tok_out=%s | %s\n' \
      "$id" "$h" "$pol" "$think" "$done_n" "$patch_n" "$infra_n" "$tok_in" "$tok_out" "$running"
  done
  # arm5 (Qiming)
  QIMING_DIR="$VF_DIR/predictions_ablate_arm5_${RUN_TAG}"
  q_done=$(ls "$QIMING_DIR"/*.json 2>/dev/null | wc -l || echo 0)
  LOG_FILE="$LOGDIR/arm5_qiming_${RUN_TAG}.log"
  if [ -f "$LOG_FILE" ]; then
    age=$(( $(date +%s) - $(stat -c %Y "$LOG_FILE" 2>/dev/null || echo 0) ))
    running=$( [ "$age" -lt 300 ] && echo "RUN" || echo "idle" )
  else
    running="idle"
  fi
  printf '  [5] %-14s %-22s  %3s/500 done | %s\n' "qiming" "" "$q_done" "$running"
  echo ""
  echo "Per-arm gw_proxy status:"
  for i in $(seq 0 5); do
    p=$((9100 + i))
    echo "  arm$i gw_proxy:$p $(ss -tlnp 2>/dev/null | grep -q \":${p} \" && echo UP || echo DOWN)"
  done
  exit 0
fi

# ── stop ──
if [ "${1:-}" = "stop" ]; then
  echo "Stopping all 6 arms + proxies..."
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id _ _ _ <<< "$cfg"
    pkill -f "predictions_ablate_${id}_${RUN_TAG}" 2>/dev/null || true
  done
  pkill -f "run_qiming_predict.*arm5_${RUN_TAG}" 2>/dev/null || true
  pkill -f "run_verified_full.py predict" 2>/dev/null || true
  pkill -f "run_qiming_predict.py" 2>/dev/null || true
  for i in $(seq 0 5); do
    p=$((9100 + i))
    fuser -k ${p}/tcp 2>/dev/null || true
  done
  echo "Done."
  exit 0
fi

# ── launch ──
echo "========================================"
echo "Step 0: deepseek-pro API connectivity probe"
echo "========================================"
HTTP_CODE=$(curl -sS -m 60 -o /tmp/deepseek_probe_resp.txt -w '%{http_code}' \
  -X POST "${TARGET_UPSTREAM}/v1/chat/completions" \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer ${TARGET_KEY}" \
  -d "{\"model\":\"${TARGET_MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"Say hello\"}],\"max_tokens\":10}" 2>&1 || echo "000")
echo "  HTTP response code: $HTTP_CODE"
if [ "$HTTP_CODE" != "200" ]; then
  echo "ERROR: deepseek-pro API probe failed (HTTP $HTTP_CODE)"
  echo "  Response: $(cat /tmp/deepseek_probe_resp.txt 2>/dev/null | head -5)"
  exit 1
fi
echo "API probe passed (HTTP 200)"

echo ""
echo "========================================"
echo "Step 1: Start 6 per-arm gw_proxy (9100-9105) with deepseek-pro"
echo "========================================"
cd /nas_train/app.e0031982/harness_work
for i in $(seq 0 5); do
  port=$((9100 + i))
  fuser -k ${port}/tcp 2>/dev/null || true
  sleep 0.3
  : > "/tmp/gw_proxy_usage_arm${i}.jsonl"
  GW_API_KEY="$TARGET_KEY" GW_UPSTREAM="$TARGET_UPSTREAM" \
    GW_PROXY_PORT="$port" GW_PROXY_HOST=127.0.0.1 \
    GW_USAGE_LOG="/tmp/gw_proxy_usage_arm${i}.jsonl" \
    setsid python3 "$GW_PROXY_PY" > "/tmp/gw_proxy_arm${i}.log" 2>&1 &
  echo "  arm$i port=$port PID=$!"
  sleep 0.5
done
sleep 2
echo ""
echo "=== Proxy status ==="
for i in $(seq 0 5); do
  port=$((9100 + i))
  echo "  arm$i port=$port $(ss -tlnp 2>/dev/null | grep -q \":${port} \" && echo UP || echo DOWN)"
done

cd "$HERE"

echo ""
echo "========================================"
echo "Step 2: Update cline/zhulong configs for deepseek-pro"
echo "========================================"
CLINE_HARNESS_GS="/nas_train/app.e0031982/harness_work/cline_harness_data/globalState.json"
if [ -f "$CLINE_HARNESS_GS" ]; then
  python3 -c "
import json, pathlib
p = pathlib.Path('$CLINE_HARNESS_GS')
d = json.loads(p.read_text())
d['openAiBaseUrl'] = 'http://127.0.0.1:9100/v1'
d['openAiApiKey'] = 'dummy-key-for-proxy'
d['actModeOpenAiModelId'] = '${TARGET_MODEL}'
d['planModeOpenAiModelId'] = '${TARGET_MODEL}'
p.write_text(json.dumps(d, indent=2))
print(f'  cline harness GS → model ${TARGET_MODEL}')
"
fi
# Also update providers.json in cline data dir
CLINE_HARNESS_PV="/nas_train/app.e0031982/harness_work/cline_harness_data/settings/providers.json"
if [ -f "$CLINE_HARNESS_PV" ]; then
  python3 -c "
import json, pathlib
p = pathlib.Path('$CLINE_HARNESS_PV')
d = json.loads(p.read_text())
for name, prov in d.get('providers', {}).items():
    s = prov.get('settings', {})
    if 'baseUrl' in s:
        s['baseUrl'] = 'http://127.0.0.1:9100/v1'
    if 'apiKey' in s:
        s['apiKey'] = 'dummy-key-for-proxy'
    if 'model' in s:
        s['model'] = '${TARGET_MODEL}'
p.write_text(json.dumps(d, indent=2))
print(f'  cline harness providers.json → model ${TARGET_MODEL}')
"
fi

echo ""
echo "========================================"
echo "Step 3: Launch 6 arms × 500 cases | deepseek-pro | Start: $(date)"
echo "  Model: $TARGET_MODEL"
echo "  Cases: $IDS_FILE ($(wc -l < "$IDS_FILE" 2>/dev/null) ids)"
echo "  Workers per arm: $PREDICT_WORKERS"
echo "  Per-arm proxy: 9100-9105"
echo "========================================"

export WORKDIR_TAG="_${RUN_TAG}"

# Launch arm0-4
for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id h pol think <<< "$cfg"

  export ZHULONG_THINKING="$think"
  export CLINE_THINKING="$think"
  # compaction 维度已去掉（2026-12-11 用户令），不设 ⇒ 全部默认 basic
  unset ZHULONG_COMPACTION CLINE_COMPACTION 2>/dev/null || true
  export GW_PROXY_PORT=$((9100 + id))
  export GW_USAGE_LOG="/tmp/gw_proxy_usage_arm${id}.jsonl"
  export PRED_SUBDIR="predictions_ablate_${id}_${RUN_TAG}"
  export WORKDIR_TAG="_ablate_${id}_${RUN_TAG}"
  export EVAL_TAG="ablate_${id}_${RUN_TAG}_"
  export RUN_ID_PREFIX="verified_full_ablate_${id}_${RUN_TAG}"

  if [ "$h" = "zhulong" ] && [ "$pol" = "policy" ]; then
    HARNESS_NAME="zhulong-policy"
  elif [ "$h" = "zhulong" ]; then
    HARNESS_NAME="zhulong"
  else
    HARNESS_NAME="$h"
  fi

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

# Launch arm5 (Qiming)
export GW_PROXY_PORT=9105
export HARNESS_MODEL="$TARGET_MODEL"
QIMING_OUT="$VF_DIR/predictions_ablate_arm5_${RUN_TAG}"
mkdir -p "$QIMING_OUT"
# qiming trace 按 run_tag + arm5 隔离（用户令 2026-12-11）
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
echo "All 6 arms launched. Monitor: bash $0 status"
echo "Stop: bash $0 stop"
echo "Logs: $LOGDIR/"

# ── 防再犯机制⑤ config hash 绑定（2026-12-10 用户令）──
CONFIG_HASH_MANIFEST="$HERE/reports/config_hash_1213_deepseek6x500.json"
mkdir -p "$HERE/reports"
python3 "$HERE/policy_config_hash_6x500.py" --write "$CONFIG_HASH_MANIFEST" >> "$LOGDIR/config_hash.log" 2>&1
echo "config hash manifest -> $CONFIG_HASH_MANIFEST"
