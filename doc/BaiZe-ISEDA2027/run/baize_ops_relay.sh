#!/bin/bash
# BaiZe OPS RELAY — 纯 bash 的"经 git 中继的命令执行通道"（不含 LLM）
# 基于 zhulong_ops_relay.sh 改路径为 BaiZe-ISEDA2027
# 启动: setsid bash .../baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &
# 停止: pkill -f baize_ops_relay.sh
set -u

export http_proxy=http://172.19.92.23:13128
export https_proxy=http://172.19.92.23:13128
export HTTP_PROXY=http://172.19.92.23:13128
export HTTPS_PROXY=http://172.19.92.23:13128

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GIT_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel 2>/dev/null || echo '/nas_data/app.e0031982/code/super_intelligence_2035')"
REL="doc/BaiZe-ISEDA2027/run"
OPS="$SCRIPT_DIR/ops"
INBOX="$OPS/inbox.md"
OUTBOX="$OPS/outbox.md"
STATE="$OPS/.last_run_id.17"

POLL=20
FETCH_EVERY=3
CMD_TIMEOUT=600
MAX_OUT_CHARS=20000

mkdir -p "$OPS"

inbox_run_id() {
    [ -f "$INBOX" ] || { echo 0; return; }
    sed -n 's/.*RUN_ID:[[:space:]]*\([0-9]\+\).*/\1/p' "$INBOX" | head -1
}
inbox_cmd_block() {
    [ -f "$INBOX" ] || return 0
    awk '/^```bash/{f=1;next} /^```/{if(f){exit}} f' "$INBOX"
}
last_run_id() {
    [ -f "$STATE" ] && cat "$STATE" 2>/dev/null || echo 0
}

guard_block() {
    local block="$1" pat
    local -a bad=(
        'rm[[:space:]]+-[^[:space:]]*[[:space:]]+/($|[[:space:]])'
        'rm[[:space:]]+-[^[:space:]]*[[:space:]]+/\*'
        'mkfs'
        'dd[[:space:]]+.*of=/dev/'
        '>[[:space:]]*/dev/sd'
        ':()[[:space:]]*\{'
        '>[[:space:]]*/dev/nvme'
    )
    for pat in "${bad[@]}"; do
        if printf '%s' "$block" | grep -qE -- "$pat"; then
            echo "REFUSED: hit dangerous pattern [${pat}]"
            return 1
        fi
    done
    return 0
}

git_sync() {
    local counts behind
    cd "$GIT_ROOT" || return 0
    timeout 60 git fetch origin >/dev/null 2>&1 || return 0
    counts="$(git rev-list --left-right --count origin/main...HEAD 2>/dev/null || echo '0 0')"
    behind="$(echo "$counts" | awk '{print $1}')"
    if [ "${behind:-0}" -gt 0 ]; then
        git pull --rebase --autostash origin main >/dev/null 2>&1 || { git rebase --abort >/dev/null 2>&1; return 0; }
    fi
}
git_publish() {
    cd "$GIT_ROOT" || return 0
    git add -- "$REL/ops/outbox.md" "$REL/ops/inbox.md" "$REL/ops/.last_run_id.17" 2>/dev/null
    if git diff --cached --quiet; then return 0; fi
    git commit -m "baize-ops-relay[17]: result @ $(date '+%F %T')" >/dev/null 2>&1 || return 0
    git push origin main >/dev/null 2>&1 || echo "[baize-relay] push FAILED (will retry)"
}

run_once() {
    local rid="$1"
    local block; block="$(inbox_cmd_block)"
    [ -n "$block" ] || { echo "[baize-relay] RUN_ID=$rid but empty block, skip"; return; }
    local ts host out rc guard
    ts="$(date '+%F %T')"
    host="$(hostname 2>/dev/null || echo '?')"
    if guard="$(guard_block "$block")"; then
        local tmp; tmp="$(mktemp)"
        printf '%s\n' "$block" > "$tmp"
        out="$(cd "$GIT_ROOT" && timeout "$CMD_TIMEOUT" bash -c "set -o pipefail; bash '$tmp'" 2>&1)"
        rc=$?
        rm -f "$tmp"
        if [ "$rc" -eq 124 ]; then
            out="${out}\n[baize-relay] timeout (>${CMD_TIMEOUT}s)"
        fi
    else
        out="$guard"; rc=126
    fi
    if [ "${#out}" -gt "$MAX_OUT_CHARS" ]; then
        out="$(printf '%s' "$out" | head -c "$MAX_OUT_CHARS")\n[baize-relay] output truncated"
    fi
    { echo ""; echo "---"; echo ""; echo "## RUN_ID $rid · $ts · host=$host · exit=$rc"; echo ""; echo "**Command**"; echo '```bash'; printf '%s\n' "$block"; echo '```'; echo ""; echo "**Output**"; echo '```'; printf '%s\n' "$out"; echo '```'; } >> "$OUTBOX"
    echo "$rid" > "$STATE"
    echo "[baize-relay] RUN_ID=$rid executed, exit=$rc"
    git_publish
}

echo "[baize-relay] $(date '+%F %T') started on .17. state=$STATE poll=${POLL}s"
i=0
while true; do
    i=$((i + 1))
    if [ $((i % FETCH_EVERY)) -eq 1 ]; then git_sync; fi
    rid="$(inbox_run_id)"
    if [ "${rid:-0}" -gt "$(last_run_id)" ]; then
        run_once "$rid"
    fi
    sleep "$POLL"
done
