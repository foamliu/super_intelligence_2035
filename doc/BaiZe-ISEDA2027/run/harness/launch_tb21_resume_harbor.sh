#!/bin/bash
# launch_tb21_resume_harbor.sh — TB2.1 16 组 harbor master 断点续跑（只重启 harbor，不动 gw_proxy）
#
# 背景：12-31 08:3x 发现 TB2.1 16 组 harbor master 全死（0/16，~12-30 23:08 停摆），
# 根因 = 任务容器被 SIGKILL(137)（pretrain loadavg 83-89 + ~85 并发 docker 容器）→
# harbor `docker compose down` "did not receive exit event" → master 异常退出（infra，非 429 非能力）。
# gw_proxy 9200-9215 仍存活（usage jsonl 持续累积），故本脚本**只重启 harbor**，绝不 kill/truncate gw_proxy。
#
# harbor run 用同一 --jobs-dir 会自动跳过已 finished 的任务（断点续跑），已完成 result.json 保留。
#
# 用法：bash launch_tb21_resume_harbor.sh [status]

set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
TB_DIR="${TB_DIR:-$HOME/terminal-bench}"
OVERLAY="$HERE/terminalbench/overlay-network-host.yml"
JOBS_ROOT="$HERE/terminalbench"

export PATH="$HOME/.bun/bin:$HOME/.local/bin:$PATH"
export PYTHONPATH="$HERE:${PYTHONPATH:-}"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

# model -> (PORT_BASE, RUN_TAG)
declare -A PORT_BASE RUN_TAG
PORT_BASE[deepseek-v4-pro-cloud]=9200; RUN_TAG[deepseek-v4-pro-cloud]=1230_deepseekv4pro_tb21
PORT_BASE[deepseek-v4-flash]=9204;      RUN_TAG[deepseek-v4-flash]=1230_deepseekv4flash_tb21
PORT_BASE[kimi-k2.6-cloud]=9208;        RUN_TAG[kimi-k2.6-cloud]=1230_kimik26_tb21
PORT_BASE[glm-5.2]=9212;                RUN_TAG[glm-5.2]=1230_glm52_tb21
MODELS=(deepseek-v4-pro-cloud deepseek-v4-flash kimi-k2.6-cloud glm-5.2)

# 4 harness 臂（与 launch_terminalbench_4h_newround.sh 逐字一致）
ARM_IMP=( \
  "terminalbench.agents.qiming:QimingTB" \
  "terminalbench.agents.cline_patched:ClinePatched" \
  "terminalbench.agents.opencode:OpenCodeTB" \
  "terminalbench.agents.pi:PiTB" \
)
ARM_AK=( "lang=en" "thinking=medium" "opencode_version=1.19.6" "" )
ARM_NAMES=(qiming cline-patched opencode pi)

CMD="${1:-launch}"

if [ "$CMD" = "status" ]; then
  echo "=== TB2.1 harbor resume status ==="
  for m in "${MODELS[@]}"; do
    rt="${RUN_TAG[$m]}"
    n=$(pgrep -fc "jobs_arm._${rt}" 2>/dev/null || echo 0)
    echo "  $m ($rt): harbor_procs=$n"
  done
  exit 0
fi

echo "== TB2.1 harbor master resume（只重启 harbor，复用 gw_proxy 9200-9215）=="
for m in "${MODELS[@]}"; do
  pb="${PORT_BASE[$m]}"
  rt="${RUN_TAG[$m]}"
  for id in 0 1 2 3; do
    imp="${ARM_IMP[$id]}"; cls="${imp##*:}"
    ak="${ARM_AK[$id]}"
    port=$((pb + id))
    jobs_dir="$JOBS_ROOT/jobs_arm${id}_${rt}"
    [ -d "$jobs_dir" ] || { echo "  [skip] arm$id $rt: jobs_dir 不存在 $jobs_dir"; continue; }

    # 已活的 harbor 不重复起
    if pgrep -f "jobs_arm${id}_${rt}" >/dev/null 2>&1; then
      echo "  [skip] arm$id ${ARM_NAMES[$id]} $rt 已在跑"
      continue
    fi

    export TB_MODEL="$m"
    export TB_BASE_URL="http://127.0.0.1:${port}/v1"
    export TB_GW_PROXY_URL="http://127.0.0.1:${port}/v1"
    export TB_GW_PROXY_BASE="http://127.0.0.1:${port}"
    export TB_API_KEY="dummy-key-for-proxy"

    AK_ARGS=()
    if [ -n "$ak" ]; then AK_ARGS+=(--ak "$ak"); fi

    LOG="$JOBS_ROOT/resume_arm${id}_${rt}.log"
    echo "  [start] arm$id ${ARM_NAMES[$id]} $m port=$port -> $jobs_dir (resume)"
    nice -n 19 setsid harbor run \
      -p "$TB_DIR" \
      --agent "$imp" \
      --model "$m" \
      "${AK_ARGS[@]}" \
      -k 1 --n-concurrent 1 \
      --extra-docker-compose "$OVERLAY" \
      --jobs-dir "$jobs_dir" \
      > "$LOG" 2>&1 &
    sleep 2
  done
done

echo ""
echo "All TB2.1 harbor masters relaunched (resume). Monitor: bash $0 status"
