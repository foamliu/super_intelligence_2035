#!/bin/bash
# BaiZe Stage(iii) 视觉编码器预训练（四架构对比）自动推进循环：
# 让 cline 读任务书连续推进，并每约 PUSH_INTERVAL 秒兜底做一次 git commit + push（无人值守时保证成果不丢）。
# 唤醒间隔自适应：读 MEMORY_VISION.md 的 WAITING 标志——无阻塞(0)约 1 分钟续跑，有异步阻塞(1)约 30 分钟轮询省 token。
# 十一假期 2026-09-30 ~ 10-08 由本脚本驱动 research agent 逐步推进。
# 启动方式（脱离进程组，防工具超时误杀）:
#   setsid bash /path/to/baize_vision_loop.sh > /tmp/baize_vision_loop.log 2>&1 < /dev/null &
set -u

# 以脚本自身所在目录为基准，任务书 + 记忆文件均与脚本同目录（run/）
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TASK_MD="$SCRIPT_DIR/BAIZE_VISION_TASK.md"
CWD="$SCRIPT_DIR"
# git 仓库根目录（run/ 的上级 super_intelligence_2035）
GIT_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel 2>/dev/null || echo '/nas_train/app.e0031982/code/super_intelligence_2035')"

MODEL="glm-5.2"                     # 编排模型（llm_pick 优先选 glm-5.2；deepseek-v4-pro-cloud 额度耗尽→Forbidden）

# 🔒 2026-10-04 运维（RUN_ID 55）：本线专用 cline 隔离配置目录
#   背景：多条线共用 ~/.cline/data/globalState.json，谁改了 openAiBaseUrl 就会影响别人
#         （.29 曾因此让 pretrain 的 cline 被指到 gw_proxy → 静默停摆）。
#   隔离目录已由 ops 建好：含 globalState.json + secrets.json + settings/（base=agi-gateway …/cloud/v1）。
DATA_DIR="/nas_data/app.e0031982/.cline_vision"
LLM_DATA_DIR="$DATA_DIR"            # 让 llm_rotate.sh 把 openAiBaseUrl 写进【本线隔离目录】

# 🔑 glm-5.2 key（编排模型；llm_pick 优先选 glm-5.2）
CLINE_KEY="02_088EE9051AAE4BF0ABFC7130331BF697_c2759d74-49f1-410a-89ea-2cf188ea2f23"

CLINE_TIMEOUT=2400              # 单次 opencode 最多 40 分钟（与 designflow/SWE-bench 一致，外部 timeout -k 15 硬杀）
PUSH_INTERVAL=1800              # 每 30 分钟兜底同步一次（=SLEEP_WAIT；2026-10-06 由 5h 缩短：心跳 >30min 即按卡死处理）
SLEEP_BUSY=60                   # 无阻塞任务时的唤醒间隔：约 1 分钟（连续推进，不空耗假期）
SLEEP_WAIT=1800                 # 有异步阻塞任务(训练 running)时的唤醒间隔：30 分钟（省 token）
MEMORY="$SCRIPT_DIR/MEMORY_VISION.md"
LAST_PUSH="/tmp/baize_vision_last_push"

# 🔑 额度/鉴权体检 + 自动轮换（2026-10-04 用户指令）：额度耗尽时 agent 自己在任务书里也动不了 → 必须在 loop 里。
#   候选来自 doc/keys.txt（10 项 → 取 8 个 chat/coding LLM，排除 ASR/文生图）；
#   探针 = curl /chat/completions（200 可用 / 429 额度耗尽 / 403 base 不匹配）——现场实测见 run/ops/outbox.md RUN_ID 43/44。
#   ⚠️ base 必须与模型匹配（flash@/v1=200 但 flash@/cloud/v1=403）→ llm_pick 会自动改写 cline 的 openAiBaseUrl（首次改动前备份 .llmrot.bak）。
KEYS_TXT="$GIT_ROOT/doc/keys.txt"
LLM_STATE="/tmp/baize_vision_llm_idx"
[ -f "$SCRIPT_DIR/llm_rotate.sh" ] && . "$SCRIPT_DIR/llm_rotate.sh"

git_push_if_needed() {
    local now last
    now=$(date +%s)
    last=0
    [ -f "$LAST_PUSH" ] && last="$(cat "$LAST_PUSH" 2>/dev/null)"
    # 2027-01-01 fix: 同 pretrain/posttrain —— LAST_PUSH 曾被写成非数字 → $((now-last)) 算术崩 → set -u 下 loop 死。
    case "$last" in
        ''|*[!0-9]*) echo "[push] WARN: LAST_PUSH 内容非数字 → 按 0 处理并自愈"; last=0; date +%s > "$LAST_PUSH" ;;
    esac
    if [ $((now - last)) -lt "$PUSH_INTERVAL" ]; then
        return
    fi
    echo "[push] $(date '+%F %T') push interval reached, committing + pushing (worktree-isolated) ..."
    # 🧭 2026-11-19 wake#1688（用户令 22:1x）：vision 与 posttrain 共享 .17 同一工作副本。
    #   旧做法「共享树 `git add -A` + `git push origin main`」会让 vision auto-commit 永远推不上去
    #   （origin 被各线持续前进 → non-ff reject）→ 堆成「N ahead」→ posttrain `pull --rebase --autostash`
    #   必冲突 + index.lock 争用。改用 worktree 隔离 helper：detached worktree at origin/main → 只 add
    #   vision 白名单 → push HEAD:main → merge-base 复验 → reset --mixed 对齐共享 HEAD。
    #   RCA + 协议：run/vision/SHARED_REPO_GIT_PROTOCOL_RCA.md ；helper：run/vision/vision_line_commit.sh
    local helper="$SCRIPT_DIR/vision/vision_line_commit.sh"
    if [ -x "$helper" ]; then
        bash "$helper" "vision auto-commit $(date '+%F %T')"
    elif [ -f "$helper" ]; then
        bash "$helper" "vision auto-commit $(date '+%F %T')"
    else
        echo "[push] WARNING: $helper missing — skip push (do NOT fall back to shared-tree git add -A)."
    fi
    date +%s > "$LAST_PUSH"
}

while true; do
    echo "[loop] $(date '+%F %T') wake up, invoking cline ..."
    if [[ -f "$TASK_MD" ]]; then
        prompt="$(< "$TASK_MD")"
          # 🔑 额度/鉴权体检 + 自动轮换（候选 = doc/keys.txt 的 8 个 chat LLM；200 可用 / 429 额度耗尽 / 403 base 不匹配）
          #    全挂 → 跳过本轮（不静默空转）；选中项的 base 会自动写进 cline 的 openAiBaseUrl
          if llm_pick "$LLM_STATE" "$KEYS_TXT"; then
        env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY -u all_proxy -u ALL_PROXY -u ftp_proxy -u FTP_PROXY \
            -u OPENAI_API_KEY -u OPENAI_API_URL -u API_TYPE \
          timeout -k 15 "$CLINE_TIMEOUT" opencode run --auto -m "cxmt/$LLM_MODEL" --dir "$CWD" "$prompt" < /dev/null
          else
            echo "[loop] $(date '+%F %T') !!! 无可用 LLM 候选 → 跳过本轮 cline"
          fi
        echo "[loop] $(date '+%F %T') cline returned (exit $?), checking git push ..."
    else
        echo "[loop] $(date '+%F %T') TASK_MD missing at $TASK_MD"
    fi
    git_push_if_needed
    # 自适应睡眠：WAITING=1（有训练等异步任务 running）→ 长睡 30 分钟省 token；
    # WAITING=0（无阻塞、应连续推进）→ 短睡 1 分钟，让 cline 尽快续跑下一轮。
    SLEEP="$SLEEP_BUSY"
    if grep -qE '^[- ]*WAITING: *1' "$MEMORY" 2>/dev/null; then
        SLEEP="$SLEEP_WAIT"
        echo "[loop] $(date '+%F %T') WAITING=1（异步任务 running）→ sleep ${SLEEP}s"
    else
        echo "[loop] $(date '+%F %T') WAITING=0（无阻塞）→ sleep ${SLEEP}s"
    fi
    sleep "$SLEEP"
done
