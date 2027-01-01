#!/bin/bash
# launch_terminalbench_6x89_any_model.sh — TerminalBench 2.1 (89 题) × 6 臂，任意模型
#
# 用途：一套脚本跑「任意模型 × TerminalBench 2.1 89 题 × 6 臂」。
#       与 launch_swebench_6x500_any_model.sh 同构（key 读取 / gw_proxy per-arm /
#       run_tag 隔离 / 429 回退），但 driver 换成 harbor（docker/trial 框架），
#       🚫 不复用 run_verified_full.py（那是 SWE-bench 专用）。
#
# 6 臂（与 SWE-bench 6x500 消融一致，用户 2026-12-14 定稿）：
#   arm0 zhulong        无 policy / thinking low     -> terminalbench.agents.zhulong:Zhulong
#   arm1 zhulong        无 policy / thinking medium  -> terminalbench.agents.zhulong:Zhulong
#   arm2 zhulong-policy 有 policy / thinking low     -> terminalbench.agents.zhulong_policy:ZhulongPolicy
#   arm3 zhulong-policy 有 policy / thinking medium  -> terminalbench.agents.zhulong_policy:ZhulongPolicy
#   arm4 cline-patched  无 policy / thinking medium  -> terminalbench.agents.cline_patched:ClinePatched
#   arm5 qiming         无 policy / N/A              -> terminalbench.agents.qiming:QimingTB
#
# 用法（子命令也必须带 MODEL，因为它从 model_keys.json 按模型名读 key）：
#   bash launch_terminalbench_6x89_any_model.sh <MODEL> [PORT_BASE] [RUN_TAG]
#   bash launch_terminalbench_6x89_any_model.sh {status|stop|preflight|canary} <MODEL> [PORT_BASE] [RUN_TAG]
#
# key 从 ~/.cline/data/settings/model_keys.json 按模型名读（非 repo、权限 600，绝不入 git）。
# TB 2.1 数据源 = ~/terminal-bench/（89 task dirs，docker_image=alexgshaw/<t>:20251031）。
# jobs 落 run/harness/terminalbench/jobs_<arm>_<run_tag>/（NFS，按 run_tag 隔离）。

set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
GW_PROXY_PY="/nas_train/app.e0031982/harness_work/gw_proxy.py"
TB_DIR="${TB_DIR:-$HOME/terminal-bench}"
JOBS_ROOT="$HERE/terminalbench"
OVERLAY="$JOBS_ROOT/overlay-network-host.yml"

CMD="${1:-}"
MODEL="${2:-}"
PORT_BASE="${3:-9150}"
RUN_TAG="${4:-}"

case "$CMD" in
  status|stop|preflight|canary)
    ;;  # 子命令：$2=MODEL $3=PORT_BASE $4=RUN_TAG（已按位置解析）
  *)
    # 无子命令（放全量）：$1=MODEL $2=PORT_BASE $3=RUN_TAG
    MODEL="$CMD"
    PORT_BASE="${2:-9150}"
    RUN_TAG="${3:-}"
    ;;
esac
if [ -z "$MODEL" ]; then
  echo "用法: bash $0 <MODEL> [PORT_BASE] [RUN_TAG]" >&2
  echo "  或  bash $0 {status|stop|preflight|canary} <MODEL> [PORT_BASE] [RUN_TAG]" >&2
  exit 1
fi

# ── 读 key + upstream（model_keys.json） ──
MODEL_KEYS="$HOME/.cline/data/settings/model_keys.json"
[ -f "$MODEL_KEYS" ] || { echo "ERROR: 找不到 $MODEL_KEYS"; exit 1; }
read -r TARGET_KEY TARGET_UPSTREAM < <(python3 -c "
import json, os
d = json.load(open(os.path.expanduser('~/.cline/data/settings/model_keys.json')))
e = d.get('$MODEL')
print(e.get('key','') if e else '', e.get('upstream','') if e else '')
")
[ -n "$TARGET_KEY" ] || { echo "ERROR: model_keys.json 里没有 '$MODEL'"; exit 1; }
echo "model=$MODEL  key长度=${#TARGET_KEY}  upstream=$TARGET_UPSTREAM"

if [ -z "$RUN_TAG" ]; then
  _slug=$(echo "$MODEL" | tr '.-' '__')
  RUN_TAG="$(date +%m%d)_${_slug}tb6x89"
fi

export PATH="$HOME/.bun/bin:$HOME/.local/bin:$PATH"
export PYTHONPATH="$HERE:${PYTHONPATH:-}"
export PYTHONUNBUFFERED=1
# harbor 需要能 import terminalbench.agents.*（TB adapter 框架）
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

# 🔴 2027-01-01 用户令 · timeout 口径修复：TB2.1 task.toml [agent] timeout_sec 分布在 600–12000s
#   （16 题 > 1800：2400×2 / 3600×12 / 7200×1 / 12000×1）。adapter 默认 1800 会先于 harbor 的
#   per-task timeout 触发，把那 16 题真实求解中的 agent 提前杀掉。设 12000（=本地最大值）让
#   harbor 的 per-task timeout 成为唯一权威（≤1800 的题仍由 harbor 正确截断，不受影响）。
export TB_AGENT_TIMEOUT="${TB_AGENT_TIMEOUT:-12000}"

# 6 臂（arm id / agent import_path / policy / thinking）
CONFIGS=(
  "0:terminalbench.agents.zhulong:Zhulong:none:low"
  "1:terminalbench.agents.zhulong:Zhulong:none:medium"
  "2:terminalbench.agents.zhulong_policy:ZhulongPolicy:policy:low"
  "3:terminalbench.agents.zhulong_policy:ZhulongPolicy:policy:medium"
  "4:terminalbench.agents.cline_patched:ClinePatched:none:medium"
  "5:terminalbench.agents.qiming:QimingTB:none:N/A"
)

TB_TASKS=$(ls "$TB_DIR" 2>/dev/null | grep -v '^\.' | sort || true)
N_TASKS=$(echo "$TB_TASKS" | grep -c . || echo 0)
echo "TB dataset: $TB_DIR  ($N_TASKS tasks)"

# ── preflight ──
if [ "$CMD" = "preflight" ]; then
  echo "=== preflight (${RUN_TAG}) ==="
  [ -d "$TB_DIR" ] || { echo "FAIL: TB 数据源不存在 $TB_DIR"; exit 1; }
  [ "$N_TASKS" -eq 89 ] || { echo "FAIL: TB 任务数=$N_TASKS，期望 89"; exit 1; }
  echo "  TB dataset OK: $N_TASKS tasks"
  [ -f "$OVERLAY" ] || { echo "FAIL: overlay 不存在 $OVERLAY"; exit 1; }
  echo "  overlay OK: $OVERLAY"
  command -v harbor >/dev/null 2>&1 || { echo "FAIL: harbor 不在 PATH"; exit 1; }
  echo "  harbor OK: $(command -v harbor)"
  # harbor 自带 uv Python 3.14（`typing.override` 需 3.12+，系统 python3.10 会误报）
  HBR_PY="$(dirname "$(readlink -f "$(command -v harbor)")")/python"
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id imp cls pol think <<< "$cfg"
    if PYTHONPATH="$HERE" "$HBR_PY" -c "import ${imp}" >/dev/null 2>&1; then
      echo "  arm$id $cls OK (importable)"
    else
      echo "  arm$id $cls IMPORT FAIL: ${imp}"
    fi
  done
  echo "PREFLIGHT: 结构核验完成"
  exit 0
fi

# ── status ──
if [ "$CMD" = "status" ]; then
  echo "=== TerminalBench 2.1 · ${MODEL} 6×89 status (${RUN_TAG}) ==="
  # 去重计数：只认全量轮（最新 job 目录）的 task 目录，按 task_name 去重，🚫 不数 json 文件
  # （2026-12-14 用户令：修复「141 虚高」——find -name result.json 会把 3 轮 + 多 json 重复叠加）
  python3 "$HERE/count_tb_progress.py" --run-tag "$RUN_TAG" --jobs-root "$JOBS_ROOT"
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id imp cls pol think <<< "$cfg"
    jd="$JOBS_ROOT/jobs_arm${id}_${RUN_TAG}"
    run_n=$(pgrep -fc "harbor.*jobs_arm${id}_${RUN_TAG}" 2>/dev/null || echo 0)
    printf '  [%s] %-16s pol=%-6s think=%-6s  harbor_procs=%s\n' \
      "$id" "$cls" "$pol" "$think" "$run_n"
  done
  echo ""
  echo "Per-arm gw_proxy:"
  for i in $(seq 0 5); do
    p=$((PORT_BASE + i))
    echo "  arm$i gw_proxy:$p $(ss -tln 2>/dev/null | grep -q ":${p} " && echo UP || echo DOWN)"
  done
  exit 0
fi

# ── stop ──
if [ "$CMD" = "stop" ]; then
  echo "Stopping ${RUN_TAG} (6 arms + proxies ${PORT_BASE}-$((PORT_BASE+5)))..."
  for i in $(seq 0 5); do
    pkill -f "jobs_arm${i}_${RUN_TAG}" 2>/dev/null || true
  done
  for i in $(seq 0 5); do
    p=$((PORT_BASE + i))
    fuser -k ${p}/tcp 2>/dev/null || true
  done
  echo "Done."
  exit 0
fi

# ── API probe ──
echo "== Step 0: ${MODEL} API probe =="
HTTP_CODE=$(curl -sS -m 60 -o /tmp/probe_tb_${RUN_TAG}.txt -w '%{http_code}' \
  -X POST "${TARGET_UPSTREAM}/v1/chat/completions" \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer ${TARGET_KEY}" \
  -d "{\"model\":\"${MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"Say hello\"}],\"max_tokens\":10}" 2>&1 || echo "000")
[ "$HTTP_CODE" = "200" ] || { echo "ERROR: ${MODEL} probe HTTP $HTTP_CODE"; cat /tmp/probe_tb_${RUN_TAG}.txt 2>/dev/null | head -5; exit 1; }
echo "  API probe HTTP 200"

# ── Step 1: 6 per-arm gw_proxy ──
echo "== Step 1: gw_proxy ${PORT_BASE}-$((PORT_BASE+5)) =="
cd /nas_train/app.e0031982/harness_work
for i in $(seq 0 5); do
  port=$((PORT_BASE + i))
  fuser -k ${port}/tcp 2>/dev/null || true
  sleep 0.3
  : > "/tmp/gw_proxy_usage_${RUN_TAG}_tb_arm${i}.jsonl"
  GW_API_KEY="$TARGET_KEY" GW_UPSTREAM="$TARGET_UPSTREAM" \
    GW_PROXY_PORT="$port" GW_PROXY_HOST=127.0.0.1 \
    GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}_tb_arm${i}.jsonl" \
    setsid python3 "$GW_PROXY_PY" > "/tmp/gw_proxy_${RUN_TAG}_tb_arm${i}.log" 2>&1 &
  echo "  arm$i port=$port PID=$!"
  sleep 0.5
done
sleep 2

# ── Step 2: per-arm harbor run ──
echo "== Step 2: launch 6 arms (harbor run --agent <import_path>) =="
mkdir -p "$JOBS_ROOT"
cd "$HERE"

N_TASKS_FLAG=""
if [ "$CMD" = "canary" ]; then
  N_TASKS_FLAG="--n-tasks 1"
  echo "  canary mode: 每臂只跑 1 题"
fi

for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id imp cls pol think <<< "$cfg"
  port=$((PORT_BASE + id))
  jobs_dir="$JOBS_ROOT/jobs_arm${id}_${RUN_TAG}"
  mkdir -p "$jobs_dir"

  export TB_MODEL="$MODEL"
  export TB_BASE_URL="http://127.0.0.1:${port}/v1"
  export TB_API_KEY="dummy-key-for-proxy"

  AK_ARGS=()
  [ "$think" != "N/A" ] && AK_ARGS+=(--ak "thinking=$think")

  LOG="$JOBS_ROOT/manifests_arm${id}_${RUN_TAG}.log"
  mkdir -p "$JOBS_ROOT"

  echo "Starting [arm$id] $cls pol=$pol think=$think port=$port -> $jobs_dir"
  nice -n 19 setsid harbor run \
    -p "$TB_DIR" \
    --agent "${imp}:${cls}" \
    --model "$MODEL" \
    "${AK_ARGS[@]}" \
    -k 1 --n-concurrent 1 \
    --extra-docker-compose "$OVERLAY" \
    --jobs-dir "$jobs_dir" \
    $N_TASKS_FLAG \
    > "$LOG" 2>&1 &
  echo "  harbor PID=$!"
  sleep 3
done

echo ""
echo "All 6 arms launched. Monitor: bash $0 status $MODEL $PORT_BASE $RUN_TAG"
echo "Stop: bash $0 stop $MODEL $PORT_BASE $RUN_TAG"
echo "Eval: bash eval_terminalbench_6x89.sh $RUN_TAG"
echo "Logs: $JOBS_ROOT/manifests_arm*_${RUN_TAG}.log"
