#!/bin/bash
# launch_terminalbench_6x89_any_model.sh — TerminalBench 2.1 (89 题) × 6 臂，任意模型
#
# 用途：一套脚本跑「任意模型 × TerminalBench 2.1 89 题 × 6 臂」。
#       与 launch_swebench_6x500_any_model.sh 同构（key 读取 / gw_proxy per-arm /
#       run_tag 隔离 / 429 回退），但 driver 换成 harbor（docker/trial 框架），
#       🚫 不复用 run_verified_full.py（那是 SWE-bench 专用）。
#
# 6 臂（与 SWE-bench 6x500 消融一致，用户 2026-12-14 定稿）：
#   arm0 zhulong        无 policy / thinking low
#   arm1 zhulong        无 policy / thinking medium
#   arm2 zhulong-policy 有 policy / thinking low
#   arm3 zhulong-policy 有 policy / thinking medium
#   arm4 cline-patched  无 policy / thinking medium
#   arm5 qiming         无 policy / N/A
#
# 用法：
#   bash launch_terminalbench_6x89_any_model.sh <MODEL> [PORT_BASE] [RUN_TAG]
#   bash launch_terminalbench_6x89_any_model.sh {status|stop|preflight|canary} [PORT_BASE] [RUN_TAG]
#
# key 从 ~/.cline/data/settings/model_keys.json 按模型名读（非 repo、权限 600，绝不入 git）。
# TB 2.1 数据源 = ~/terminal-bench/（89 task dirs，task-name__随机后缀）。
# jobs 落 run/harness/terminalbench/jobs_<arm>_<run_tag>/（NFS，按 run_tag 隔离）。

set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
GW_PROXY_PY="/nas_train/app.e0031982/harness_work/gw_proxy.py"
TB_DIR="$(cd "$HOME/terminal-bench" 2>/dev/null && pwd || echo "$HOME/terminal-bench")"
JOBS_ROOT="$HERE/terminalbench"

CMD="${1:-}"
MODEL="${2:-}"
PORT_BASE="${3:-9150}"
RUN_TAG="${4:-}"

if [ "$CMD" != "status" ] && [ "$CMD" != "stop" ] && [ "$CMD" != "preflight" ] && [ "$CMD" != "canary" ]; then
  MODEL="$CMD"
fi
if [ -z "$MODEL" ]; then
  echo "用法: bash $0 <MODEL> [PORT_BASE] [RUN_TAG]" >&2
  echo "  或  bash $0 {status|stop|preflight|canary} [PORT_BASE] [RUN_TAG]" >&2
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

export HARNESS_MODEL="$MODEL"
export HARNESS_RUN_TAG="$RUN_TAG"
export PATH="$HOME/.bun/bin:$PATH"
export PYTHONUNBUFFERED=1
export no_proxy="127.0.0.1,localhost,agi-gateway.cxmt.com"
export NO_PROXY="127.0.0.1,localhost,agi-gateway.cxmt.com"
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true
export OPENAI_API_KEY="dummy-key-for-proxy"

# 6 臂（arm0-4 走 cline-family fork/plugin；arm5 qiming 走自定义 adapter）
# agent 字段 = harbor --agent 名称（cline-cli 内建支持 fork/plugin；qiming 需 import_path）
CONFIGS=(
  "0:zhulong:none:low:cline-cli"
  "1:zhulong:none:medium:cline-cli"
  "2:zhulong-policy:low:policy:cline-cli"
  "3:zhulong-policy:medium:policy:cline-cli"
  "4:cline-patched:medium:none:cline-cli"
  "5:qiming:N/A:none:qiming"
)

# TB 2.1 官方 89 题（task-name 无 __hash 后缀的目录名）
TB_TASKS=$(ls "$TB_DIR" 2>/dev/null | grep -v '^\.' | sort || true)
N_TASKS=$(echo "$TB_TASKS" | grep -c . || echo 0)
echo "TB dataset: $TB_DIR  ($N_TASKS tasks)"

# ── preflight：核验数据源 + harbor 能解析 6 臂 agent ──
if [ "$CMD" = "preflight" ]; then
  echo "=== preflight (${RUN_TAG}) ==="
  [ -d "$TB_DIR" ] || { echo "FAIL: TB 数据源不存在 $TB_DIR"; exit 1; }
  [ "$N_TASKS" -eq 89 ] || { echo "FAIL: TB 任务数=$N_TASKS，期望 89"; exit 1; }
  echo "  TB dataset OK: $N_TASKS tasks"
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id h pol think agent <<< "$cfg"
    if harbor agent schema "$agent" >/dev/null 2>&1; then
      echo "  arm$id agent=$agent OK (builtin)"
    else
      echo "  arm$id agent=$agent 非内建 → 需 import_path 自定义 adapter（见 terminalbench/agents/）"
    fi
  done
  echo "PREFLIGHT: 结构核验完成（agent adapter 解析由 canary 验证）"
  exit 0
fi

# ── status ──
if [ "$CMD" = "status" ]; then
  echo "=== TerminalBench 2.1 · ${MODEL} 6×89 status (${RUN_TAG}) ==="
  for cfg in "${CONFIGS[@]}"; do
    IFS=':' read -r id h pol think agent <<< "$cfg"
    jd="$JOBS_ROOT/jobs_${h}_${RUN_TAG}"
    done_n=$(find "$jd" -name result.json 2>/dev/null | wc -l)
    run_n=$(ps -eo args= 2>/dev/null | grep -c "harbor.*${RUN_TAG}.*${h}" || echo 0)
    printf '  [%s] %-14s pol=%-6s think=%-6s  %3s/89 result.json | harbor_procs=%s\n' \
      "$id" "$h" "$pol" "$think" "$done_n" "$run_n"
  done
  echo ""
  echo "Per-arm gw_proxy:"
  for i in $(seq 0 5); do
    p=$((PORT_BASE + i))
    echo "  arm$i gw_proxy:$p $(ss -tlnp 2>/dev/null | grep -q \":${p} \" && echo UP || echo DOWN)"
  done
  exit 0
fi

# ── stop ──
if [ "$CMD" = "stop" ]; then
  echo "Stopping ${RUN_TAG} (6 arms + proxies ${PORT_BASE}-$((PORT_BASE+5)))..."
  pkill -f "harbor.*${RUN_TAG}" 2>/dev/null || true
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

# ── Step 2: 生成 harbor job config 并启动 6 臂 ──
echo "== Step 2: harbor job config + launch =="
CONFIG_DIR="$JOBS_ROOT/manifests"
mkdir -p "$CONFIG_DIR" "$JOBS_ROOT"
CFG="$CONFIG_DIR/job_${RUN_TAG}.json"

python3 - "$CFG" "$RUN_TAG" "$MODEL" "$PORT_BASE" "$TB_DIR" <<'PYEOF'
import json, sys, os
cfg_path, run_tag, model, port_base, tb_dir = sys.argv[1:6]
arm_specs = [
    ("zhulong", "none", "low", "cline-cli", {}),
    ("zhulong", "none", "medium", "cline-cli", {}),
    ("zhulong-policy", "policy", "low", "cline-cli", {}),
    ("zhulong-policy", "policy", "medium", "cline-cli", {}),
    ("cline-patched", "none", "medium", "cline-cli", {}),
    ("qiming", "none", "N/A", "qiming", {}),
]
agents = []
for i, (h, pol, think, agent, kw) in enumerate(arm_specs):
    port = int(port_base) + i
    a = {
        "name": agent,
        "model_name": model,
        "kwargs": {"thinking": think if think != "N/A" else None},
        "env": {
            "OPENAI_BASE_URL": f"http://127.0.0.1:{port}/v1",
            "OPENAI_API_KEY": "dummy-key-for-proxy",
            "TB_AGENT_TIMEOUT": "3600",
        },
    }
    # policy 臂：plugin_source 指向 agent-policy-engine（与 SWE-bench zhulong-policy 同源）
    if pol == "policy":
        a["kwargs"]["plugin_source"] = os.environ.get(
            "TB_POLICY_PLUGIN_SOURCE",
            "/nas_train/app.e0031982/harness/eda_platform/agent-policy-engine",
        )
    agents.append(a)

job = {
    "job_name": f"tb6x89_{run_tag}",
    "jobs_dir": os.path.join(os.path.dirname(cfg_path), "..", "jobs"),
    "n_concurrent_trials": 6,
    "agent_timeout_multiplier": 1.0,
    "verifier_timeout_multiplier": 1.0,
    "environment": {"type": "docker"},
    "datasets": [{"path": tb_dir, "n_tasks": 89}],
    "agents": agents,
}
json.dump(job, open(cfg_path, "w"), indent=2)
print(f"  wrote {cfg_path}")
PYEOF

# canary 子命令：每臂只跑 1 题，验证 agent adapter 解析 + 身份核验，再放全量
if [ "$CMD" = "canary" ]; then
  echo "== canary (每臂 1 题) =="
  python3 - "$CFG" <<'PYEOF'
import json, sys
cfg = json.load(open(sys.argv[1]))
cfg["n_concurrent_trials"] = 1
for ds in cfg["datasets"]:
    ds["n_tasks"] = 1
json.dump(cfg, open(sys.argv[1], "w"), indent=2)
print("  job config -> 1 task (canary)")
PYEOF
fi

# 启动（harbor job start；如需 docker 权限用 sg docker -c）
echo "  launching: harbor job start --config $CFG --yes"
if ! command -v harbor >/dev/null 2>&1; then
  echo "ERROR: harbor 不在 PATH（~/.local/bin/harbor）"; exit 1
fi
(setsid harbor job start --config "$CFG" --yes > "$JOBS_ROOT/manifests/launch_${RUN_TAG}.log" 2>&1 &)
echo "  harbor PID=$!"
echo ""
echo "Monitor: bash $0 status $PORT_BASE $RUN_TAG"
echo "Eval:    bash eval_terminalbench_6x89.sh $RUN_TAG"
echo "Logs:    $JOBS_ROOT/manifests/launch_${RUN_TAG}.log"
