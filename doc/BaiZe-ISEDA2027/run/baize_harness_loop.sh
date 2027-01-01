#!/bin/bash
# BaiZe Harness 研究线（H-A: SWE-bench 横评 / H-B: harness 源码分析）自动推进循环
# 让 opencode 读任务书连续推进，并每约 PUSH_INTERVAL 秒兜底做一次 git 同步 + commit + push。
# （2026-12-05 用户令：编排 agent 由 cline 换成 opencode，照 designflow_bench_loop_shard.sh 的
#   `opencode run --auto -m provider/model` 模式；auth 读 ~/.config/opencode/opencode.json，
#   不再在命令行传 key。）
# 唤醒间隔自适应：读 MEMORY_HARNESS.md 的 WAITING 标志——无阻塞(0)约 1 分钟续跑，有异步阻塞(1)约 30 分钟轮询省 token。
#
# 启动方式（脱离进程组，防工具超时误杀）:
#   setsid bash /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_harness_loop.sh \
#     > /tmp/baize_harness_loop.log 2>&1 < /dev/null &
#
# 停止方式:
#   pkill -f baize_harness_loop.sh
#
# ⚠️ 本脚本以 baize_data_loop.sh 为模板，已避开 vision/pretrain 两版踩过的坑:
#   1) push 前先 fetch + pull --rebase --autostash（那两版只 push 不 pull，远端一旦前进就永久卡死）
#   2) WAITING 正则收紧为**行首**匹配（旧版 WAITING:[* ]*1 会误匹配正文里的散文）
#   3) commit 只 add 本任务自己的文件（旧版 git add -A 会把别的任务在途文件一起卷进提交）
set -u

# 2026-12-05 修复（Bug B）：sentinel 用 `setsid bash -lc` 重启本脚本时，login profile 未必把
# ~/.npm-global/bin 放进 PATH → `ionice: failed to execute opencode` exit 127 静默空转。
# 在脚本内显式补 PATH（opencode 在 ~/.npm-global/bin；cline 在 ~/.bun/bin，保留兼容）。
export PATH="${HOME:-/home/app.e0031982}/.npm-global/bin:${HOME:-/home/app.e0031982}/.bun/bin:${HOME:-/home/app.e0031982}/.local/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH:-}"

# 确保 opencode 在 PATH（.29 的 login shell 默认不含 ~/.npm-global/bin）
export PATH="$HOME/.npm-global/bin:$PATH"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TASK_MD="$SCRIPT_DIR/BAIZE_HARNESS_TASK.md"
CWD="$SCRIPT_DIR"
GIT_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel 2>/dev/null || echo '/nas_train/app.e0031982/code/super_intelligence_2035')"
REL="doc/BaiZe-ISEDA2027/run"

MODEL="agi/deepseek-v4-pro-cloud"                 # 编排模型（.29 opencode config 的 provider 名 = agi；.12 是 agi-gateway，pretrain/data 在 .12 跑用 agi-gateway/glm-5.2）
# 🔑 key 不再传命令行：opencode 从 ~/.config/opencode/opencode.json 的 agi provider 读
#    （该 provider 的 apiKey 与原 CLINE_KEY 同值，2026-12-05 冒烟测试通过）

# 🔑 2026-12-05 fix: 显式注入代理（loop 自身 git fetch/push 需访问 GitHub 外网）。
# 启动环境注入不可靠（login shell / setsid 多次 fork 后 environ 丢失）→ 直接在脚本内 export。
# 只作用于 loop 自身 git；opencode 调用的 `env -u http_proxy -u https_proxy` 不受影响（剥代理给 opencode）。
# ⚠️ 统一用 172.19.92.23（.25 只适合下载数据，推 GitHub 不通）。
export https_proxy="http://172.19.92.23:13128"
export http_proxy="http://172.19.92.23:13128"

AGENT_TIMEOUT=2400              # 单次 opencode 最多 40 分钟（2026-12-01 统一为 2400s，同 designflow / SWE-bench 默认值）
PUSH_INTERVAL=900               # 每 15 分钟兜底同步一次（=SLEEP_WAIT；2026-10-28 运维由 30min 缩短：更快发现失控内存）
SLEEP_BUSY=60                   # 无阻塞时的唤醒间隔（源码分析是连续任务，用短睡尽快续跑）
SLEEP_WAIT=120                  # 有异步阻塞时的唤醒间隔：2 分钟（2026-12-01 由 900s 缩短，防止异步任务静默崩溃后空转太久）
MEMORY="$SCRIPT_DIR/MEMORY_HARNESS.md"
LAST_PUSH="/tmp/baize_harness_last_push"

# 2026-11-20 用户令（Phase 0 step 2 / 08:2x）：harness 不得影响 pretrain 进度
HARNESS_CPUS="${HARNESS_CPUS:-}"             # 空=不绑核；设了则 taskset -c 绑核（如 "0-111"）
HARNESS_NICE="${HARNESS_NICE:-19}"           # 最低 CPU 优先级
HARNESS_IONICE="${HARNESS_IONICE:-3}"        # idle IO（ionice -c 3）
HARNESS_OMP="${HARNESS_OMP:-8}"              # 线程上限，禁跑满 224 核
HARNESS_LOAD_MAX="${HARNESS_LOAD_MAX:-120}"  # .29 1min load 阈值（224 核 ~54%），超则本轮跳过 opencode


git_sync_and_push() {
    local now last counts behind ahead
    now=$(date +%s)
    last=0
    [ -f "$LAST_PUSH" ] && last="$(cat "$LAST_PUSH" 2>/dev/null || echo 0)"
    # 2027-01-01 fix: 同 pretrain/posttrain —— LAST_PUSH 曾被写成非数字 → $((now-last)) 算术崩 → set -u 下 loop 死。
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
    # 🧭 harness 与 pretrain/data/vision/posttrain 共享 run/ 目录，不能用 `git add -- "$REL"`（会卷入别线）。
    #    逐项判存在后再 add；glob 模式匹配 harness 动态创建的文件，不匹配时 [ -e ] 安全跳过。
    # 2026-12-27 fix（用户令反复被回滚的根因：2393d07fb1 / 417afe843f 两次删掉 BAIZE_HARNESS_TASK.md 顶部 54 行）：
    #   BAIZE_HARNESS_TASK.md 是用户资产（只读）：reset --mixed 不动工作树 ⇒ 本机这份 TASK 可能比 origin 陈旧，
    #   一旦 git add 它，就会把用户刚写进去的令「删掉」再推回 origin。
    #   处理：① 提交前先把 TASK 对齐 origin 最新版（只动这一个路径，等价于「只 pull 这一个文件」）；
    #        ② TASK 不再进提交白名单（loop 只读不写）。
    git checkout origin/main -- "$REL/BAIZE_HARNESS_TASK.md" >/dev/null 2>&1 || true
    for p in "$REL/MEMORY_HARNESS.md" \
             "$REL/harness" "$REL/daily-memories-harness" "$REL/GPU29_ALLOC.md"; do
        [ -e "$p" ] && git add -- "$p"
    done
    for g in "$REL"/harness_*.md "$REL"/report_harness_*.html doc/BaiZe-ISEDA2027/report_harness_*.html; do
        [ -e "$g" ] && git add -- "$g"
    done
    if git diff --cached --quiet; then
        echo "[push] nothing of ours to commit."
    else
        if git commit -m "harness auto-commit $(date '+%F %T')" >/dev/null 2>&1; then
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

AGENT_KILLED=0; OOM_STREAK=0
OOMLOG="${OOMLOG:-/tmp/baize_harness_oom_events.log}"
while true; do
    echo "[loop] $(date '+%F %T') wake up, invoking opencode ..."
    if [[ -f "$TASK_MD" ]]; then
        prompt="$(< "$TASK_MD")"
        # 2026-12-01：注入任务卡（仿 designflow loop），明确本轮约束
        budget_min=$(( AGENT_TIMEOUT / 60 - 5 ))
        # 任务卡用引号 heredoc 生成（避免反引号/$ 被当命令替换），占位符再替换
        card="$(cat <<'CARD'

---

## 本轮任务卡（loop 自动生成 · __TS__）
- 硬预算：__BUDGET__ 分钟（进程 __TIMEOUT__s 后被 timeout -k 15 强杀，不会静默 exit 0）。
- 每轮结束必须更新 MEMORY_HARNESS.md 心跳（进度快照 + 当前动作 + 下一步）。
- 如果发现异步任务（predict/eval）已停止或异常，立即将 MEMORY 首行改为 WAITING: 0。
- 不要在同一轮花全部时间 debug 单个问题；如果 >10 分钟无进展，记录状态并退出。
- **交付后必须把 MEMORY 首行写成 WAITING: 0**（loop 60s 后立刻唤醒续跑）；WAITING: 1 仅用于真外部阻塞（eval running / 推送失败 / 等人工）。
CARD
)"
        card="${card//__TS__/$(date '+%F %T')}"
        card="${card//__BUDGET__/$budget_min}"
        card="${card//__TIMEOUT__/$AGENT_TIMEOUT}"
        prompt="$(< "$TASK_MD")${card}"
        # 🚫 2026-10-04 运维修复：给 opencode 剥掉代理环境变量。
        #   内网网关 (OPENAI_API_URL=http://agi-gateway.cxmt.com/v1) 不该走外网代理，
        #   否则网关返回 `error: Forbidden`，而 agent 仍 exit 0 → loop 静默空转（.29 曾因此瞎跑 ~9h，
        #   10-04 07:15 ops 探查定位；.12 于 2026-09-29 遇过同样问题，unset http_proxy 即解决）。
        #   ⚠️ 只作用于本行：loop 自身/`git push` 仍保留 proxy（外网仍需代理）。
          # 2026-11-20 用户令：pretrain 保护闸——.29 的 1min load 超阈值 → 本轮跳过 cline（让 pretrain 先跑）
          if [ "$(hostname -I | grep -c '10.239.2.29')" -gt 0 ]; then
            L1=$(awk '{print int($1)}' /proc/loadavg)
            if [ "${L1:-0}" -gt "$HARNESS_LOAD_MAX" ]; then
              echo "[loop] $(date '+%F %T') SKIP opencode: load=${L1} > ${HARNESS_LOAD_MAX}（让 pretrain）"
              git_sync_and_push; sleep "$SLEEP_WAIT"; continue
            fi
          fi
        # 2026-11-28 用户令：移除 llm_rotate.sh / llm_pick 额度轮换，直接用脚本内配好的 MODEL
        # 2026-11-20 用户令：受控启动（nice/ionice/OMP 节流；可选 taskset 绑核）
        taskline=(nice -n "$HARNESS_NICE" ionice -c "$HARNESS_IONICE")
        [ -n "$HARNESS_CPUS" ] && taskline=(taskset -c "$HARNESS_CPUS" "${taskline[@]}")
        # 2026-12-01：用 timeout -k 15 包裹（仿 designflow loop），防止 agent 静默卡死不退出
        # 2026-12-05：cline → opencode run --auto（照 designflow_bench_loop_shard.sh；cd 到 CWD 代替 cline 的 -c）
        cd "$CWD" && env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY -u all_proxy -u ALL_PROXY -u ftp_proxy -u FTP_PROXY \
            -u OPENAI_API_KEY -u OPENAI_API_URL -u API_TYPE \
            OMP_NUM_THREADS="$HARNESS_OMP" MKL_NUM_THREADS="$HARNESS_OMP" \
            OPENBLAS_NUM_THREADS="$HARNESS_OMP" NUMEXPR_NUM_THREADS="$HARNESS_OMP" \
          timeout -k 15 "$AGENT_TIMEOUT" "${taskline[@]}" opencode run --auto -m "$MODEL" "$prompt" < /dev/null
        rc=$?
        if [ "$rc" -eq 137 ] || [ "$rc" -eq 143 ]; then
          echo "[loop] $(date '+%F %T') AGENT_KILLED rc=$rc (OOM/SIGKILL) -- NOT success" | tee -a "$OOMLOG"
          echo "$(date '+%F %T') rc=$rc mem_avail=$(awk '/MemAvailable/{printf "%.0fG",$2/1024/1024}' /proc/meminfo)" >> "$OOMLOG"
          AGENT_KILLED=1
        else
          echo "[loop] $(date '+%F %T') opencode returned (exit $rc), checking git sync ..."
          AGENT_KILLED=0
        fi
    else
        echo "[loop] $(date '+%F %T') TASK_MD missing at $TASK_MD"
    fi
    git_sync_and_push
    if [ "${AGENT_KILLED:-0}" -eq 1 ]; then
        OOM_STREAK=$(( ${OOM_STREAK:-0} + 1 ))
        BACKOFF=$(( SLEEP_WAIT + OOM_STREAK * 60 )); [ "$BACKOFF" -gt 600 ] && BACKOFF=600
        echo "[loop] $(date '+%F %T') OOM streak=$OOM_STREAK -> backoff ${BACKOFF}s" | tee -a "$OOMLOG"
        sleep "$BACKOFF"
    elif waiting_is_1; then
        echo "[loop] $(date '+%F %T') WAITING=1 (async task running) → sleep ${SLEEP_WAIT}s"
        sleep "$SLEEP_WAIT"
    else
        echo "[loop] $(date '+%F %T') WAITING=0 (no blocker) → sleep ${SLEEP_BUSY}s"
        OOM_STREAK=0
        sleep "$SLEEP_BUSY"
    fi
done
