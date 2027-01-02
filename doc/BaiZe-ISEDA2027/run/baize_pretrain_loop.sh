#!/bin/bash
# BaiZe Stage(i) LLM 预训练（Mamba2-hybrid 2B 超参搜索）自动推进循环（opencode 版）：
# 让 opencode 读任务书连续推进，并每约 PUSH_INTERVAL 秒兜底做一次 git 同步 + commit + push。
# 唤醒间隔自适应：读 MEMORY_PRETRAIN_2B.md 的 WAITING 标志——无阻塞(0)约 1 分钟续跑，有异步阻塞(1)约 2 分钟轮询省 token。
#
# 启动方式（脱离进程组，防工具超时误杀）:
#   setsid bash /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_pretrain_loop.sh \
#     > /tmp/baize_pretrain_loop.log 2>&1 < /dev/null &
#
# 停止方式:
#   pkill -f baize_pretrain_loop.sh
#
# ⚠️ 已避开 vision/pretrain(cline 版) 踩过的坑:
#   1) push 前先 fetch + pull --rebase（旧版只 push 不 pull：远端一旦前进就永久卡死）
#   2) WAITING 正则收紧为**行首**匹配（旧版会误匹配正文里的散文）
#   3) commit 只 add 本任务自己的文件（旧版 git add -A 会把别的任务在途文件一起卷进提交）
#   4) 编排 harness 用 opencode（config 在 ~/.config/opencode/），与被采样对象 cline 完全隔离。
set -u

# 确保 opencode 在 PATH（.29 的 login shell 默认不含 ~/.npm-global/bin）
export PATH="$HOME/.npm-global/bin:$PATH"

# 以脚本自身所在目录为基准，任务书 + 记忆文件均与脚本同目录（run/）
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TASK_MD="$SCRIPT_DIR/BAIZE_PRETRAIN_2B_TASK.md"
CWD="$SCRIPT_DIR"
# git 仓库根目录（run/ 的上级 super_intelligence_2035）
GIT_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel 2>/dev/null || echo '/nas_train/app.e0031982/code/super_intelligence_2035')"
REL="doc/BaiZe-ISEDA2027/run"   # 本任务在仓库中的相对目录（只提交这里的文件）

# 编排 agent 的模型（opencode 的 provider/model 格式）
OPENCODE_MODEL="agi-gateway/deepseek-v4-pro-cloud"

# 🔑 2026-12-05 fix: 显式注入代理（loop 自身 git fetch/push 需访问 GitHub 外网）。
# 启动环境注入不可靠（login shell / setsid 多次 fork 后 environ 丢失）→ 直接在脚本内 export。
# 只作用于 loop 自身 git；opencode 调用的 `env -u http_proxy -u https_proxy` 不受影响（剥代理给 opencode）。
# ⚠️ 统一用 172.19.92.23（.25 只适合下载数据，推 GitHub 不通）。
export https_proxy="http://172.19.92.23:13128"
export http_proxy="http://172.19.92.23:13128"

# ── 时间参数 ──
AGENT_TIMEOUT=2400              # 单次编排 opencode 最多 40 分钟（2026-12-01 统一为 2400s，同 designflow / SWE-bench 默认值）
PUSH_INTERVAL=900               # 每 15 分钟兜底同步一次（=SLEEP_WAIT；2026-10-28 由 30min 再缩：用户令 1800→900）
SLEEP_BUSY=60                   # 无阻塞任务时的唤醒间隔：约 1 分钟（连续推进，不空耗）
SLEEP_WAIT=120                  # 有异步阻塞任务时的唤醒间隔：2 分钟（2026-12-01 由 900s 缩短，防止异步任务静默崩溃后空转太久）
MEMORY="$SCRIPT_DIR/MEMORY_PRETRAIN_2B.md"
LAST_PUSH="/tmp/baize_pretrain_last_push"

# ── decay 自动触发器（2027-01-02 用户令：stable 700k 落盘后自动启动 D1）──
# 判据：latest_checkpointed_iteration.txt==700000 且 iter_0700000/common.pt 已落盘（=保存完整）。
# 命中后仅踢一脚（写 marker 防止每轮重复注入），真正的 D1 启动步骤由 opencode 按
# BAIZE_PRETRAIN_2B_TASK.md 顶部 01-02 令（Step 1~4 + 6 条 gate）执行。
CKPT_DIR="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/checkpoints"
DECAY_MARKER="/tmp/baize_pretrain_decay_triggered"

decay_700k_ready() {
    [ "$(cat "$CKPT_DIR/latest_checkpointed_iteration.txt" 2>/dev/null)" = "700000" ] || return 1
    [ -f "$CKPT_DIR/iter_0700000/common.pt" ] || return 1
    return 0
}

# WAITING 判定：只认**行首**的 WAITING 字段；文件不存在时按"等待"处理（省 token）
waiting_is_1() {
    [ -f "$MEMORY" ] || return 0
    grep -qE '^WAITING:[[:space:]]*1' "$MEMORY" 2>/dev/null
}

git_sync_and_push() {
    local now last counts behind ahead
    now=$(date +%s)
    last=0
    [ -f "$LAST_PUSH" ] && last="$(cat "$LAST_PUSH" 2>/dev/null || echo 0)"
    # 2027-01-01 fix: LAST_PUSH 曾被写成日期串（"2026-12-30 19:34:03"）→ $((now-last)) 算术报
    #   `syntax error in expression (error token is "19:34:03")` → set -u 下 loop 直接死（12-30 19:34 停）。
    #   非纯数字一律按 0 处理（=立即允许推送），并自愈把文件纠正回 epoch。
    case "$last" in
        ''|*[!0-9]*) echo "[push] WARN: LAST_PUSH 内容非数字（$(echo "$last" | head -c 40)）→ 按 0 处理并自愈"
                     last=0; date +%s > "$LAST_PUSH" ;;
    esac
    if [ $((now - last)) -lt "$PUSH_INTERVAL" ]; then
        return
    fi
    echo "[push] $(date '+%F %T') push interval reached, syncing ..."
    cd "$GIT_ROOT" || return

    # 1) 先同步远端（共享工作副本：别的 agent 可能已经 pull 过，此处通常是 no-op）
    if ! timeout 120 git fetch origin; then
        echo "[push] fetch FAILED (network?) - skip this cycle."
        return
    fi
    counts="$(git rev-list --left-right --count origin/main...HEAD 2>/dev/null || echo '0 0')"
    behind="$(echo "$counts" | awk '{print $1}')"
    ahead="$(echo "$counts" | awk '{print $2}')"
    echo "[push] ahead=${ahead:-0} behind=${behind:-0}"
    if [ "${behind:-0}" -gt 0 ]; then
        # 2026-12-17 pretrain fix: 共享副本上 `git pull --rebase --autostash` 会 stash 别线在途文件再
        # rebase → 与别线未提交改动冲突/卡死（曾留 unmerged index + conflict markers，阻塞 ops relay push）。
        # 改为 `reset --mixed origin/main`：只对齐 HEAD/index，不动工作树；本线未提交的心跳改动仍在工作树，
        # 随后 `git add` 白名单 + commit 会重新落盘并 fast-forward push。
        git reset --mixed origin/main >/dev/null 2>&1 || return
        echo "[push] reset --mixed origin/main OK (behind was ${behind})."
    fi

    # 2) 只提交本任务自己的文件（共享工作副本：git add -A 会卷入其他任务的在途文件）
    # 🧭 pretrain 与 data/harness/vision/posttrain 共享 run/ 目录，不能用 `git add -- "$REL"`（会卷入别线）。
    #    逐项判存在后再 add；glob 模式匹配 pretrain 动态创建的文件，不匹配时 [ -e ] 安全跳过。
    # 2026-12-27 fix：BAIZE_PRETRAIN_2B_TASK.md 是用户资产（只读）——先对齐 origin 最新版（只动这一个路径），
    #   且不再进提交白名单（旧写法会用陈旧本地副本 add 回去 → 删掉用户令）。
    git checkout origin/main -- "$REL/BAIZE_PRETRAIN_2B_TASK.md" >/dev/null 2>&1 || true
    for p in "$REL/MEMORY_PRETRAIN_2B.md" \
             "$REL/EXPERIMENTS_PRETRAIN_2B.md" "$REL/EXPERIMENTS_PRETRAIN_2B_ROUND2.md" \
             "$REL/daily-memories" "$REL/GPU29_ALLOC.md"; do
        [ -e "$p" ] && git add -- "$p"
    done
    for g in "$REL"/pretrain_*.md "$REL"/throughput_*.md doc/BaiZe-ISEDA2027/report_pretrain_*.html; do
        [ -e "$g" ] && git add -- "$g"
    done
    if git diff --cached --quiet; then
        echo "[push] nothing of ours to commit."
    else
        if git commit -m "pretrain auto-commit $(date '+%F %T')" >/dev/null 2>&1; then
            echo "[push] committed."
        else
            echo "[push] commit failed."
        fi
    fi

    # 3) 推送
    if git push origin main 2>&1; then
        echo "[push] push OK."
    else
        echo "[push] push FAILED (will retry next cycle)."
    fi
    date +%s > "$LAST_PUSH"
}

# ── 主循环 ──
while true; do
    echo "[loop] $(date '+%F %T') wake up, invoking opencode ..."
    if [[ -f "$TASK_MD" ]]; then
        budget_min=$(( AGENT_TIMEOUT / 60 - 5 ))
        # 任务卡用引号 heredoc 生成（避免反引号/$ 被当命令替换），占位符再替换
        card="$(cat <<'CARD'

---

## 本轮任务卡（loop 自动生成 · __TS__）
- 硬预算：__BUDGET__ 分钟（进程 __TIMEOUT__s 后被 timeout -k 15 强杀，不会静默 exit 0）。
- 每轮结束必须更新 MEMORY_PRETRAIN_2B.md 心跳（进度快照 + 当前动作 + 下一步）。
- 如果发现异步任务（训练/eval）已停止或异常，立即将 MEMORY 首行改为 WAITING: 0。
- 不要在同一轮花全部时间 debug 单个问题；如果 >10 分钟无进展，记录状态并退出。
- **交付后必须把 MEMORY 首行写成 WAITING: 0**（loop 60s 后立刻唤醒续跑）；WAITING: 1 仅用于真外部阻塞（训练 running / 推送失败 / 等人工）。
CARD
)"
        card="${card//__TS__/$(date '+%F %T')}"
        card="${card//__BUDGET__/$budget_min}"
        card="${card//__TIMEOUT__/$AGENT_TIMEOUT}"
        decay_note=""
        if decay_700k_ready && [ ! -f "$DECAY_MARKER" ]; then
            touch "$DECAY_MARKER"
            decay_note="🔴🔴 [DECAY 自动触发器] 700k ckpt 已落盘完整（latest_checkpointed_iteration.txt==700000 + iter_0700000/common.pt 就位）。立即按 BAIZE_PRETRAIN_2B_TASK.md 顶部 01-02 用户令执行 decay D1 启动（Step 1~4，先过 6 条 gate），不要只做心跳。"
        fi
        prompt="${decay_note}$(< "$TASK_MD")${card}"
        # 🚫 剥代理环境变量：内网网关 agi-gateway.cxmt.com 不该走外网代理。
        #    ⚠️ 只作用于本行 opencode；loop 自身 git push 仍保留 proxy（外网仍需代理）。
        cd "$CWD" && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY \
            -u all_proxy -u ALL_PROXY -u ftp_proxy -u FTP_PROXY \
            -u OPENAI_API_KEY -u OPENAI_API_URL -u API_TYPE \
          timeout -k 15 "$AGENT_TIMEOUT" opencode run --auto -m "$OPENCODE_MODEL" "$prompt" < /dev/null
        echo "[loop] $(date '+%F %T') opencode returned (exit $?), checking git sync ..."
    else
        echo "[loop] $(date '+%F %T') TASK_MD missing at $TASK_MD"
    fi

    git_sync_and_push

    # 自适应睡眠：只认行首的 WAITING 字段
    if waiting_is_1; then
        echo "[loop] $(date '+%F %T') WAITING=1 (async task running) → sleep ${SLEEP_WAIT}s"
        sleep "$SLEEP_WAIT"
    else
        echo "[loop] $(date '+%F %T') WAITING=0 (no blocker) → sleep ${SLEEP_BUSY}s"
        sleep "$SLEEP_BUSY"
    fi
done
