#!/bin/bash
# BaiZe 正式训练数据准备（Stage i/iii/iv 数据侧）自动推进循环（opencode 版）
# 让 opencode 读任务书连续推进，并每约 PUSH_INTERVAL 秒兜底做一次 git 同步 + commit + push。
# 唤醒间隔自适应：读 MEMORY_DATA.md 的 WAITING 标志——无阻塞(0)约 1 分钟续跑，有异步阻塞(1)约 2 分钟轮询省 token。
#
# 启动方式（脱离进程组，防工具超时误杀）:
#   setsid bash /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_data_loop.sh \
#     > /tmp/baize_data_loop.log 2>&1 < /dev/null &
#
# 停止方式:
#   pkill -f baize_data_loop.sh
#
# ⚠️ 已避开 pretrain/vision/cline 版踩过的坑:
#   1) push 前先 fetch + pull --rebase（旧版只 push 不 pull：远端一旦前进就永久卡死）
#   2) WAITING 正则收紧为**行首**匹配（旧版会误匹配正文里的散文）
#   3) commit 只 add 本任务自己的文件（旧版 git add -A 会把别的任务在途文件一起卷进提交）
#   4) 编排 harness 用 opencode（config 在 ~/.config/opencode/），与被采样对象 cline 完全隔离。
set -u

# 确保 opencode 在 PATH（.29 的 login shell 默认不含 ~/.npm-global/bin）
export PATH="$HOME/.npm-global/bin:$PATH"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TASK_MD="$SCRIPT_DIR/BAIZE_DATA_TASK.md"
CWD="$SCRIPT_DIR"
GIT_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel 2>/dev/null || echo '/nas_train/app.e0031982/code/super_intelligence_2035')"
REL="doc/BaiZe-ISEDA2027/run"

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
PUSH_INTERVAL=900               # 每 15 分钟兜底同步一次（2026-10-28 由 30min 再缩：用户令 1800→900）
SLEEP_BUSY=60                   # 无阻塞时的唤醒间隔
SLEEP_WAIT=120                  # 有异步阻塞时的唤醒间隔：2 分钟（2026-12-01 由 900s 缩短，防止异步任务静默崩溃后空转太久）
MEMORY="$SCRIPT_DIR/MEMORY_DATA.md"
LAST_PUSH="/tmp/baize_data_last_push"

git_sync_and_push() {
    local now last counts behind ahead
    now=$(date +%s)
    last=0
    [ -f "$LAST_PUSH" ] && last="$(cat "$LAST_PUSH" 2>/dev/null || echo 0)"
    # 2027-01-01 fix: 同 pretrain/posttrain —— LAST_PUSH 曾被写成非数字（日期串 / commit hash）→
    #   $((now-last)) 算术报 syntax error / unbound variable → set -u 下 loop 直接死。
    case "$last" in
        ''|*[!0-9]*) echo "[push] WARN: LAST_PUSH 内容非数字 → 按 0 处理并自愈"; last=0; date +%s > "$LAST_PUSH" ;;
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
        # 2026-12-21 fix: 共享副本上 `git pull --rebase --autostash` 会 stash 别线/用户未提交改动再 rebase，
        # pop 冲突或失败会丢文件（曾误伤 doc/idea 等非本线目录）。改为 `reset --mixed origin/main`：
        # 只对齐 HEAD/index，不动工作树；本线未提交改动仍在工作树，随后白名单 add + commit 重新落盘。
        git reset --mixed origin/main >/dev/null 2>&1 || return
        echo "[push] reset --mixed origin/main OK (behind was ${behind})."
    fi

    # 2) 只提交本任务自己的文件（共享工作副本：git add -A 会卷入其他任务的在途文件）
    # 🧭 data 线与 pretrain/harness/vision/posttrain 共享 run/ 目录，不能用 `git add -- "$REL"`（会卷入别线）。
    #    逐项判存在后再 add；glob 模式匹配 data 线动态创建的文件（S2_*.md / DECAY_*.md 等），不匹配时 [ -e ] 安全跳过。
    # 2026-12-27 fix：BAIZE_*_TASK.md 是用户资产（只读）——先对齐 origin 最新版（只动这两个路径），
    #   且不再进提交白名单（旧写法会用陈旧本地副本 add 回去 → 删掉用户令；事故：data-prep auto-commit da8a3ebc60 删过 V4 令）。
    git checkout origin/main -- "$REL/BAIZE_DATA_TASK.md" "$REL/BAIZE_DATA_R3_TASK.md" >/dev/null 2>&1 || true
    for p in "$REL/MEMORY_DATA.md" "$REL/DATA_LEDGER.md" "$REL/CONTAMINATION_CHECK.md" \
             "$REL/DATA_MIX_RECIPE.md" "$REL/DATA_RESEARCH.md" \
             "$REL/DISK_CLEANUP_INVENTORY.md" "$REL/GPU29_ALLOC.md" \
             "$REL/PLAN_V5_DATA_PREREQ.md" \
             "$REL/data_pipeline" "$REL/daily-memories-data" "$REL/llm_rotate.sh"; do
        [ -e "$p" ] && git add -- "$p"
    done
    for g in "$REL"/S2_*.md "$REL"/DECAY_*.md "$REL"/report_data_*.html doc/BaiZe-ISEDA2027/report_data_*.html; do
        [ -e "$g" ] && git add -- "$g"
    done
    if git diff --cached --quiet; then
        echo "[push] nothing of ours to commit."
    else
        if git commit -m "data-prep auto-commit $(date '+%F %T')" >/dev/null 2>&1; then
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

# WAITING 判定：只认**行首**的 WAITING 字段；文件不存在时按"等待"处理（省 token）
waiting_is_1() {
    [ -f "$MEMORY" ] || return 0
    grep -qE '^WAITING:[[:space:]]*1' "$MEMORY" 2>/dev/null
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
- 每轮结束必须更新 MEMORY_DATA.md 心跳（进度快照 + 当前动作 + 下一步）。
- 如果发现异步任务已停止或异常，立即将 MEMORY 首行改为 WAITING: 0。
- 不要在同一轮花全部时间 debug 单个问题；如果 >10 分钟无进展，记录状态并退出。
- **交付后必须把 MEMORY 首行写成 WAITING: 0**（loop 60s 后立刻唤醒续跑）；WAITING: 1 仅用于真外部阻塞（异步任务 running / 推送失败 / 等人工）。
CARD
)"
        card="${card//__TS__/$(date '+%F %T')}"
        card="${card//__BUDGET__/$budget_min}"
        card="${card//__TIMEOUT__/$AGENT_TIMEOUT}"
        prompt="$(< "$TASK_MD")${card}"
        # 🚫 剥代理环境变量：内网网关 agi-gateway.cxmt.com 不该走外网代理。
        #    ⚠️ 只作用于本行 opencode；loop 自身 git push 到内网 devops.cxmt.com 不需要代理。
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
