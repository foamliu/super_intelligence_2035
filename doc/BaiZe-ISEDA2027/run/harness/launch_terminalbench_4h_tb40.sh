#!/bin/bash
# launch_terminalbench_4h_tb40.sh — 新一轮评测 · Terminal-Bench 4.0 (66 题) × 4 harness，任意模型
#
# 用户令 2026-12-30：4 harness（Qiming/Cline/OpenCode/Pi）× 4 model × 4 benchmark。
# 本脚本 = 单个 benchmark(TB 4.0) × 单个 model 的 4-harness 启动器。
# 与 launch_terminalbench_4h_newround.sh（TB 2.1）同构，差异仅在数据源与 GPU 题过滤：
#   TB 4.0 = ~/terminal-bench-4.0（66 顶层任务，task.toml schema 1.2，[verifier] environment_mode="separate"）。
#   3 个 GPU 题（jax-speedrun-gpu / fp8-rmsnorm-gemm / math-eval-grader）要求 gpus=1 + H100，
#   而 .29 8×H100 全被 pretrain 占用（~2027-01-02 释放）⇒ 默认 -x 排除，仅跑 63 个 CPU 题。
#
# 4 臂（本新一轮口径，harness 名 = 该臂的 predict 目录前缀）：
#   arm0 qiming          -> terminalbench.agents.qiming:QimingTB        (--lang en)
#   arm1 cline-patched   -> terminalbench.agents.cline_patched:ClinePatched (--thinking medium)
#   arm2 opencode        -> terminalbench.agents.opencode:OpenCodeTB
#   arm3 pi              -> terminalbench.agents.pi:PiTB
#
# 用法：
#   bash launch_terminalbench_4h_tb40.sh <MODEL> [PORT_BASE] [RUN_TAG] [INCLUDE_GPU]
#   bash launch_terminalbench_4h_tb40.sh {status|stop|preflight|canary} <MODEL> [PORT_BASE] [RUN_TAG]
#
#   INCLUDE_GPU ∈ ""（默认，排除 3 GPU 题）| "1"（含 GPU 题，需 H100 可用）
#
# key 从 ~/.cline/data/settings/model_keys.json 按模型名读（非 repo、权限 600）。
# jobs 落 run/harness/terminalbench/jobs_arm<i>_<run_tag>/（NFS，按 run_tag 隔离）。

set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
GW_PROXY_PY="/nas_train/app.e0031982/harness_work/gw_proxy.py"
TB_DIR="${TB_DIR:-$HOME/terminal-bench-4.0}"
JOBS_ROOT="$HERE/terminalbench"
OVERLAY="$JOBS_ROOT/overlay-network-host.yml"

CMD="${1:-}"
MODEL="${2:-}"
PORT_BASE="${3:-9260}"
RUN_TAG="${4:-}"
INCLUDE_GPU="${5:-}"

case "$CMD" in
  status|stop|preflight|canary)
    ;;  # 子命令：$2=MODEL $3=PORT_BASE $4=RUN_TAG
  *)
    MODEL="$CMD"
    PORT_BASE="${2:-9260}"
    RUN_TAG="${3:-}"
    INCLUDE_GPU="${4:-}"
    ;;
esac
if [ -z "$MODEL" ]; then
  echo "用法: bash $0 <MODEL> [PORT_BASE] [RUN_TAG] [INCLUDE_GPU]" >&2
  echo "  或  bash $0 {status|stop|preflight|canary} <MODEL> [PORT_BASE] [RUN_TAG]" >&2
  exit 1
fi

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
  RUN_TAG="$(date +%m%d)_${_slug}_tb40_4h"
fi

# TB 4.0 的 3 个 GPU 题（gpus=1 + gpu_types=["H100"]）。H100 被 pretrain 占用，默认排除。
GPU_TASKS=(jax-speedrun-gpu fp8-rmsnorm-gemm math-eval-grader)

export PATH="$HOME/.bun/bin:$HOME/.local/bin:$PATH"
export PYTHONPATH="$HERE:${PYTHONPATH:-}"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

# 🔴 2027-01-01 用户令 · timeout 口径修复：TB4.0 官方 = 每任务 flat 8h(28800s)。
#   adapter 的 run() 用 self._timeout = opts.timeout or TB_AGENT_TIMEOUT 作为
#   environment.exec 的单次超时，默认 1800 会先于 harbor 的 task.toml [agent] timeout_sec=28800
#   触发，把真实求解中的 agent 杀掉（12-30 轮 kimi/glm/ds-pro 近乎全灭=1800s 截断，非能力）。
#   此 export 让 adapter 使用 28800，harbor 的 per-task 28800 成为唯一权威。
export TB_AGENT_TIMEOUT="${TB_AGENT_TIMEOUT:-28800}"

# 4 harness 臂（arm id / agent import_path / class / ak 参数，`|` 分隔多 ak）
CONFIGS=(
  "0:terminalbench.agents.qiming:QimingTB:lang=en"
  "1:terminalbench.agents.cline_patched:ClinePatched:thinking=medium"
  "2:terminalbench.agents.opencode:OpenCodeTB:opencode_version=1.19.6"
  "3:terminalbench.agents.pi:PiTB:"
)
ARM_NAMES=("qiming" "cline-patched" "opencode" "pi")

TB_TASKS=$(ls "$TB_DIR" 2>/dev/null | grep -v '^\.' | sort || true)
N_TASKS=$(echo "$TB_TASKS" | grep -c . || echo 0)
echo "TB 4.0 dataset: $TB_DIR  ($N_TASKS tasks)"

# GPU 题过滤参数（-x 可重复，glob 匹配任务名/目录名）
EXCLUDE_ARGS=()
if [ "$INCLUDE_GPU" != "1" ]; then
  for t in "${GPU_TASKS[@]}"; do
    EXCLUDE_ARGS+=(-x "$t")
  done
  echo "GPU tasks excluded (${GPU_TASKS[*]}); 有效 CPU 题 = $((N_TASKS - ${#GPU_TASKS[@]}))"
else
  echo "INCLUDE_GPU=1：包含全部 $N_TASKS 题（需 H100 可用）"
fi

if [ "$CMD" = "preflight" ]; then
  echo "=== preflight (${RUN_TAG}) ==="
  [ -d "$TB_DIR" ] || { echo "FAIL: TB 4.0 数据源不存在 $TB_DIR"; exit 1; }
  [ "$N_TASKS" -eq 66 ] || { echo "FAIL: TB 4.0 任务数=$N_TASKS，期望 66"; exit 1; }
  echo "  TB 4.0 dataset OK: $N_TASKS tasks"
  [ -f "$OVERLAY" ] || { echo "FAIL: overlay 不存在 $OVERLAY"; exit 1; }
  echo "  overlay OK: $OVERLAY"
  command -v harbor >/dev/null 2>&1 || { echo "FAIL: harbor 不在 PATH"; exit 1; }
  echo "  harbor OK: $(command -v harbor)"
  HBR_PY="$(dirname "$(readlink -f "$(command -v harbor)")")/python"
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id imp cls ak <<< "$cfg"
    if PYTHONPATH="$HERE" "$HBR_PY" -c "import ${imp}" >/dev/null 2>&1; then
      echo "  arm$id $cls OK (importable)"
    else
      echo "  arm$id $cls IMPORT FAIL: ${imp}"
    fi
  done
  echo "  GPU tasks in dataset:"
  for t in "${GPU_TASKS[@]}"; do
    [ -d "$TB_DIR/$t" ] && echo "    $t (excluded)" || echo "    $t (NOT FOUND)"
  done
  echo "PREFLIGHT: 结构核验完成"
  exit 0
fi

if [ "$CMD" = "status" ]; then
  echo "=== TerminalBench 4.0 · ${MODEL} 4-harness status (${RUN_TAG}) ==="
  python3 "$HERE/count_tb_progress.py" --run-tag "$RUN_TAG" --jobs-root "$JOBS_ROOT"
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id imp cls ak <<< "$cfg"
    jd="$JOBS_ROOT/jobs_arm${id}_${RUN_TAG}"
    run_n=$(pgrep -fc "harbor.*jobs_arm${id}_${RUN_TAG}" 2>/dev/null || echo 0)
    printf '  [%s] %-16s ak=%-20s harbor_procs=%s\n' \
      "$id" "${ARM_NAMES[$id]}" "$ak" "$run_n"
  done
  echo ""
  echo "Per-arm gw_proxy:"
  for i in $(seq 0 3); do
    p=$((PORT_BASE + i))
    echo "  arm$i ${ARM_NAMES[$i]} gw_proxy:$p $(ss -tln 2>/dev/null | grep -q ":${p} " && echo UP || echo DOWN)"
  done
  exit 0
fi

if [ "$CMD" = "stop" ]; then
  echo "Stopping ${RUN_TAG} (4 arms + proxies ${PORT_BASE}-$((PORT_BASE+3)))..."
  for i in $(seq 0 3); do
    pkill -f "jobs_arm${i}_${RUN_TAG}" 2>/dev/null || true
  done
  for i in $(seq 0 3); do
    p=$((PORT_BASE + i))
    fuser -k ${p}/tcp 2>/dev/null || true
  done
  echo "Done."
  exit 0
fi

echo "== Step 0: ${MODEL} API probe =="
HTTP_CODE=$(curl -sS -m 60 -o /tmp/probe_tb_${RUN_TAG}.txt -w '%{http_code}' \
  -X POST "${TARGET_UPSTREAM}/v1/chat/completions" \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer ${TARGET_KEY}" \
  -d "{\"model\":\"${MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"Say hello\"}],\"max_tokens\":10}" 2>&1 || echo "000")
[ "$HTTP_CODE" = "200" ] || { echo "ERROR: ${MODEL} probe HTTP $HTTP_CODE"; cat /tmp/probe_tb_${RUN_TAG}.txt 2>/dev/null | head -5; exit 1; }
echo "  API probe HTTP 200"

echo "== Step 1: gw_proxy ${PORT_BASE}-$((PORT_BASE+3)) =="
cd /nas_train/app.e0031982/harness_work
for i in $(seq 0 3); do
  port=$((PORT_BASE + i))
  fuser -k ${port}/tcp 2>/dev/null || true
  sleep 0.3
  : > "/tmp/gw_proxy_usage_${RUN_TAG}_tb_arm${i}.jsonl"
  GW_API_KEY="$TARGET_KEY" GW_UPSTREAM="$TARGET_UPSTREAM" \
    GW_PROXY_PORT="$port" GW_PROXY_HOST=127.0.0.1 \
    GW_USAGE_LOG="/tmp/gw_proxy_usage_${RUN_TAG}_tb_arm${i}.jsonl" \
    setsid python3 "$GW_PROXY_PY" > "/tmp/gw_proxy_${RUN_TAG}_tb_arm${i}.log" 2>&1 &
  echo "  arm$i ${ARM_NAMES[$i]} port=$port PID=$!"
  sleep 0.5
done
sleep 2

echo "== Step 2: launch 4 arms (harbor run --agent <import_path>) =="
mkdir -p "$JOBS_ROOT"
cd "$HERE"

N_TASKS_FLAG=""
if [ "$CMD" = "canary" ]; then
  N_TASKS_FLAG="--n-tasks 1"
  # 可指定 canary 任务名（默认首个任务 = atrx-vep-crispr 为 7h 专家题，不适合 canary）
  if [ -n "${CANARY_TASK:-}" ]; then
    N_TASKS_FLAG="$N_TASKS_FLAG -i $CANARY_TASK"
    echo "  canary mode: 每臂只跑 1 题（指定任务 $CANARY_TASK）"
  else
    echo "  canary mode: 每臂只跑 1 题（默认首个任务，⚠️ 建议 CANARY_TASK 指定简单题）"
  fi
fi

for cfg in "${CONFIGS[@]}"; do
  IFS=':' read -r id imp cls ak <<< "$cfg"
  port=$((PORT_BASE + id))
  jobs_dir="$JOBS_ROOT/jobs_arm${id}_${RUN_TAG}"
  mkdir -p "$jobs_dir"

  export TB_MODEL="$MODEL"
  export TB_BASE_URL="http://127.0.0.1:${port}/v1"
  export TB_GW_PROXY_URL="http://127.0.0.1:${port}/v1"
  export TB_GW_PROXY_BASE="http://127.0.0.1:${port}"
  export TB_API_KEY="dummy-key-for-proxy"

  AK_ARGS=()
  if [ -n "$ak" ]; then
    IFS='|' read -ra AK_LIST <<< "$ak"
    for a in "${AK_LIST[@]}"; do
      AK_ARGS+=(--ak "$a")
    done
  fi

  LOG="$JOBS_ROOT/manifests_arm${id}_${RUN_TAG}.log"
  mkdir -p "$JOBS_ROOT"

  echo "Starting [arm$id] ${ARM_NAMES[$id]} ak=$ak port=$port -> $jobs_dir"
  nice -n 19 setsid harbor run \
    -p "$TB_DIR" \
    --agent "${imp}:${cls}" \
    --model "$MODEL" \
    "${AK_ARGS[@]}" \
    -k 1 --n-concurrent 1 \
    "${EXCLUDE_ARGS[@]}" \
    --extra-docker-compose "$OVERLAY" \
    --jobs-dir "$jobs_dir" \
    $N_TASKS_FLAG \
    > "$LOG" 2>&1 &
  echo "  harbor PID=$!"
  sleep 3
done

echo ""
echo "All 4 arms launched. Monitor: bash $0 status $MODEL $PORT_BASE $RUN_TAG"
echo "Stop: bash $0 stop $MODEL $PORT_BASE $RUN_TAG"
echo "Eval: bash eval_terminalbench_4h_tb40.sh $RUN_TAG $MODEL"
echo "Logs: $JOBS_ROOT/manifests_arm*_${RUN_TAG}.log"
