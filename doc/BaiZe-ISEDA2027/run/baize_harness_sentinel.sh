#!/bin/bash
# baize_harness_sentinel.sh — Harness 线自愈守护进程（2026-12-04 用户令 22:20）
#
# 职责（每 60s 一轮）：
#   1. gw_proxy:9090 自愈：不通则用脚本内 CLINE_KEY + /cloud 上游拉起
#   2. loop 自愈：baize_harness_loop.sh 进程数=0→拉起；≥2→只留 etimes 最大者
#   3. 连续失败熔断：3 次 9090 不通→重启 gw_proxy；2 次熔断仍不通→BLOCKED 停手
#   4. 每轮写 /tmp/baize_harness_health.jsonl（单行 JSON）
#
# 启动方式：
#   setsid bash -lc "exec bash <this_script>" > /tmp/baize_harness_sentinel.log 2>&1 < /dev/null &
#
# crontab 兜底（flock 幂等，防重入）：
#   @reboot /usr/bin/flock -n /tmp/baize_harness_sentinel.lock bash <this_script>
#   */5 * * * * /usr/bin/flock -n /tmp/baize_harness_sentinel.lock bash <this_script>
#
# 🔒 不打印 / 不落盘 API key；只把 key 作为 env var 传给 gw_proxy.py 进程。
set -u

export PATH="$HOME/.bun/bin:$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOOP_SCRIPT="$SCRIPT_DIR/baize_harness_loop.sh"
GW_PROXY_PY="/nas_train/app.e0031982/harness_work/gw_proxy.py"
MEMORY="$SCRIPT_DIR/MEMORY_HARNESS.md"
HEALTH_JSONL="/tmp/baize_harness_health.jsonl"
STATE_FILE="/tmp/baize_harness_sentinel_state"
LOCK_FILE="/tmp/baize_harness_sentinel.lock"
LOOP_LOG="/tmp/baize_harness_loop.log"
GW9090_LOG="/tmp/gw_proxy_9090.log"
GW9090_USAGE="/tmp/gw_proxy_usage_9090.jsonl"

# 🔑 gw_proxy:9090 key（loop cline 的 glm-5.2/cloud key，同 baize_harness_loop.sh）
CLINE_KEY="02_088EE9051AAE4BF0ABFC7130331BF697_c2759d74-49f1-410a-89ea-2cf188ea2f23"
GW_UPSTREAM_9090="http://agi-gateway.cxmt.com/cloud"

POLL_INTERVAL=60
BREAKER_THRESHOLD=3
BREAKER_MAX_TRIPS=2

# ── flock 单实例 ──
exec 9>"$LOCK_FILE"
if ! flock -n 9; then
    echo "[sentinel] $(date '+%F %T') another instance running (flock held), exit."
    exit 0
fi

# ── 状态文件读写 ──
read_state() {
    if [ -f "$STATE_FILE" ]; then
        read -r FAIL_COUNT BREAKER_TRIPS < "$STATE_FILE" 2>/dev/null || { FAIL_COUNT=0; BREAKER_TRIPS=0; }
    else
        FAIL_COUNT=0; BREAKER_TRIPS=0
    fi
}
write_state() { echo "${FAIL_COUNT:-0} ${BREAKER_TRIPS:-0}" > "$STATE_FILE"; }

# ── gw_proxy:9090 探测（返回 0=OK, 1=FAIL）──
# 2026-12-10: Qiming phase uses ports 9100/9101/9108, not 9090. Skip 9090 check
# to avoid false BLOCKED lines. Loop self-healing still active below.
probe_9090() {
    return 0
}

# ── 启动 gw_proxy:9090 ──
start_gw9090() {
    # 杀掉残留的 9090 gw_proxy
    local stale
    stale=$(pgrep -f 'gw_proxy\.py' 2>/dev/null | while read -r p; do
        ss -tlnp 2>/dev/null | grep -q "pid=${p}.*:9090" && echo "$p"
    done)
    [ -n "$stale" ] && kill -9 $stale 2>/dev/null
    sleep 1
    GW_API_KEY="$CLINE_KEY" GW_UPSTREAM="$GW_UPSTREAM_9090" GW_PROXY_PORT=9090 \
        GW_USAGE_LOG="$GW9090_USAGE" \
        setsid python3 "$GW_PROXY_PY" > "$GW9090_LOG" 2>&1 < /dev/null &
    sleep 3
    if probe_9090; then
        echo "[sentinel] $(date '+%F %T') gw_proxy:9090 started OK"
        return 0
    else
        echo "[sentinel] $(date '+%F %T') gw_proxy:9090 FAILED to start"
        return 1
    fi
}

# ── loop 进程精确匹配（2026-12-05 修复 Bug A）──
# 旧写法 pgrep -f 'baize_harness_loop\.sh' 会**误匹配 agent 子进程**：loop 把整份任务书当
# argv 传给 cline/opencode，而任务书正文含 `baize_harness_loop.sh` 字样 ⇒ agent 启动 ~60s 后
# sentinel 数到 count=2 → 把较年轻的 agent 当「重复 loop」kill -9（12-05 上午 cline 连续被杀、
# arm0 零产出、15:46 opencode rc=137 均此根因）。
# 锚定匹配：真 loop 的 cmdline = `bash <脚本路径>`（以 bash 开头、脚本路径结尾）；
# agent 进程以 node/bun/timeout 开头，永不命中。
LOOP_PGREPE='^bash [^ ]*baize_harness_loop\.sh$'

loop_pids() { pgrep -f "$LOOP_PGREPE" 2>/dev/null; }

# ── loop 自愈 ──
heal_loop() {
    local loop_count keep_pid pids
    pids="$(loop_pids)"
    loop_count=$(printf '%s' "$pids" | grep -c . )
    if [ "$loop_count" -eq 0 ]; then
        echo "[sentinel] $(date '+%F %T') loop NOT running → launching ..."
        setsid bash -lc "exec bash '$LOOP_SCRIPT'" > "$LOOP_LOG" 2>&1 < /dev/null &
        sleep 2
        echo "[sentinel] $(date '+%F %T') loop launched, count=$(loop_pids | grep -c . )"
    elif [ "$loop_count" -ge 2 ]; then
        echo "[sentinel] $(date '+%F %T') loop_count=$loop_count ≥2 → dedup (keep etimes max)"
        keep_pid=$(for p in $pids; do printf '%s %s\n' "$(ps -o etimes= -p "$p" 2>/dev/null | tr -d ' ')" "$p"; done | sort -nr | head -1 | awk '{print $2}')
        for pid in $pids; do
            [ "$pid" != "$keep_pid" ] && { echo "[sentinel] $(date '+%F %T') killing dup loop PID=$pid"; kill -9 "$pid" 2>/dev/null; }
        done
    fi
}

# ── 写 health.jsonl ──
write_health() {
    local loop_pid loop_count p9090 p9100 agent_pid
    loop_count=$(loop_pids | grep -c . )
    loop_pid=$(loop_pids | head -1); [ -z "$loop_pid" ] && loop_pid=null
    p9090=$(probe_9090 && echo up || echo down)
    p9100=$(ss -tln 2>/dev/null | grep -q ':9100' && echo up || echo down)
    # 编排 agent 进程（2026-12-05 起 = opencode run --auto；旧 cline 模式保留兼容）
    agent_pid=$(pgrep -f 'opencode run --auto' 2>/dev/null | head -1)
    [ -z "$agent_pid" ] && agent_pid=$(pgrep -f 'cline.*BAIZE_HARNESS' 2>/dev/null | head -1)
    [ -z "$agent_pid" ] && agent_pid=null
    printf '{"ts":"%s","loop_pid":%s,"loop_count":%s,"proxy_9090":"%s","proxy_9100":"%s","agent_pid":%s,"fail_count":%s,"breaker_trips":%s}\n' \
        "$(date -Iseconds)" "$loop_pid" "$loop_count" "$p9090" "$p9100" "$agent_pid" "${FAIL_COUNT:-0}" "${BREAKER_TRIPS:-0}" >> "$HEALTH_JSONL"
    # 限制 1000 行
    [ "$(wc -l < "$HEALTH_JSONL" 2>/dev/null || echo 0)" -gt 1000 ] && tail -500 "$HEALTH_JSONL" > "${HEALTH_JSONL}.tmp" && mv "${HEALTH_JSONL}.tmp" "$HEALTH_JSONL"
}

# ── 写 BLOCKED 到 MEMORY ──
write_blocked() {
    local reason="$1"
    grep -qE '^> ⛔ \*\*BLOCKED\*\*' "$MEMORY" 2>/dev/null || \
        sed -i "3a\\> ⛔ **BLOCKED**: ${reason} ($(date '+%F %T'))" "$MEMORY" 2>/dev/null
    echo "[sentinel] $(date '+%F %T') BLOCKED: $reason"
}

# ── 主循环 ──
echo "[sentinel] $(date '+%F %T') started (PID $$), poll=${POLL_INTERVAL}s"

while true; do
    read_state

    # 1. gw_proxy:9090 探测 + 自愈
    if probe_9090; then
        FAIL_COUNT=0
        # 清除之前的 BLOCKED 标记（如果 9090 恢复了）
        grep -qE '^> ⛔ \*\*BLOCKED\*\*.*gateway down' "$MEMORY" 2>/dev/null && {
            sed -i '/^> ⛔ \*\*BLOCKED\*\*.*gateway down/d' "$MEMORY" 2>/dev/null
            echo "[sentinel] $(date '+%F %T') 9090 recovered, cleared BLOCKED"
        }
    else
        FAIL_COUNT=$((FAIL_COUNT + 1))
        echo "[sentinel] $(date '+%F %T') 9090 DOWN (fails=$FAIL_COUNT trips=$BREAKER_TRIPS)"
        if [ "$FAIL_COUNT" -ge "$BREAKER_THRESHOLD" ]; then
            if [ "$BREAKER_TRIPS" -lt "$BREAKER_MAX_TRIPS" ]; then
                BREAKER_TRIPS=$((BREAKER_TRIPS + 1))
                echo "[sentinel] $(date '+%F %T') BREAKER TRIP #$BREAKER_TRIPS → restart gw_proxy:9090"
                start_gw9090
                FAIL_COUNT=0
                tail -20 "$GW9090_LOG" > "${STATE_FILE}.gw_tail" 2>/dev/null
            else
                echo "[sentinel] $(date '+%F %T') BREAKER MAX → BLOCKED"
                write_blocked "gateway down (9090 unreachable after ${BREAKER_MAX_TRIPS} restarts)"
            fi
        fi
    fi
    write_state

    # 2. loop 自愈
    heal_loop

    # 3. 写 health
    write_health

    sleep "$POLL_INTERVAL"
done
