# OPS INBOX — 运维下发命令（外部运维编辑，中继只读）
<!-- RUN_ID: 321 -->
## RUN_ID 321 — **data agent 探查 + 若死则拉起（2026-12-05 · 用户令 · 需在 .12 执行）**

> **用户令**：「用 .12 的 ops 中继把 data agent 拉起来，它可能死了」。
> **背景**：`ops/.last_run_id.12 = 310`，`.12` 中继最后执行 **RUN 310 @ 2026-11-30 20:03**（已停 ~5 天）；
> data 线 MEMORY 最后心跳 **2026-12-04 15:58（R1728）**，S2 pre-blend RUN#4 后 **VERDICT PENDING** 再无记录。
> **本 RUN 需在 `.12` 执行**（data agent 跑在 `.12`）。若落在 `.29`，**只探查不拉起**（脚本内已判断）。
>
> ① 探查 data agent + `.12` 中继健康 ② data agent 若死 → `setsid` 拉起（用法见 `baize_data_loop.sh` L6-8）。
> 🚫 不碰 pretrain 训练、不改 data 配置、不 kill 别线。

```bash
set -u
IS12=0; [ "$(hostname -I 2>/dev/null | grep -c '10.239.2.12')" -gt 0 ] && IS12=1
echo "[0] exec_host=$(hostname) is_.12=$IS12 date=$(date '+%F %T')"
REPO=/nas_train/app.e0031982/code/super_intelligence_2035
RUN=$REPO/doc/BaiZe-ISEDA2027/run
DL=$RUN/baize_data_loop.sh
DL_LOG=/tmp/baize_data_loop.log

echo "== A. ops 中继健康 =="
echo "  .12_last_run_id=$(cat $RUN/ops/.last_run_id.12 2>/dev/null || echo NA)  .29_last_run_id=$(cat $RUN/ops/.last_run_id 2>/dev/null || echo NA)"
ls -l --time-style=+%F_%T /tmp/baize_ops_relay.12.log 2>/dev/null | awk '{print "  relay.12.log mtime="$6" size="$5}' || echo "  relay.12.log MISS"
echo "  relay procs: $(pgrep -af 'ops_relay|relay\.sh' 2>/dev/null | cut -c1-100 | head -3 | tr '\n' '|')"

echo "== B. data agent 死活 =="
echo "  data_loop count=$(pgrep -fc 'baize_data_loop\.sh' 2>/dev/null || echo 0) pids=[$(pgrep -af 'baize_data_loop\.sh' 2>/dev/null | awk '{print $1}' | tr '\n' ' ')]"
echo "  cline=$(pgrep -xc cline 2>/dev/null || echo 0) bun=$(pgrep -xc bun 2>/dev/null || echo 0)"
ls -l --time-style=+%F_%T $DL_LOG 2>/dev/null | awk '{print "  data_loop.log mtime="$6" size="$5}' || echo "  data_loop.log MISS"
echo "  --- log tail 10 ---"; tail -10 $DL_LOG 2>/dev/null | cut -c1-150
echo "  --- MEMORY_DATA 前 6 行 ---"; head -6 $RUN/MEMORY_DATA.md 2>/dev/null | cut -c1-140

echo "== C. 前置文件 =="
for f in "$DL" "$RUN/BAIZE_DATA_TASK.md" "/nas_train/app.e0031982/.cline_data/globalState.json" "$REPO/doc/keys.txt"; do [ -f "$f" ] && echo "  OK   $f ($(stat -c %s "$f")B)" || echo "  MISS $f"; done
echo "  llm_rotate.sh: $([ -f "$RUN/llm_rotate.sh" ] && echo OK || echo MISS)"
echo "  MemAvail=$(awk '/MemAvailable/{printf "%.0fG", $2/1024/1024}' /proc/meminfo) loadavg=$(cut -d' ' -f1-3 /proc/loadavg)"

echo "== D. 拉起（仅 .12 且已死）=="
if [ "$IS12" -eq 0 ]; then
  echo "  SKIP spawn: 本机非 .12（data agent 属 .12）"
elif [ "$(pgrep -fc 'baize_data_loop\.sh' 2>/dev/null || echo 0)" -ge 1 ]; then
  echo "  ALIVE(count>=1) -> 不拉起，仅记录"
else
  echo "  DEAD -> setsid 拉起"
  cd "$RUN" && setsid bash "$DL" > /tmp/baize_data_loop.log 2>&1 < /dev/null &
  sleep 8
  echo "  after_start count=$(pgrep -fc 'baize_data_loop\.sh' 2>/dev/null || echo 0) pids=[$(pgrep -af 'baize_data_loop\.sh' 2>/dev/null | awk '{print $1}' | tr '\n' ' ')]"
  echo "  boot tail:"; tail -6 $DL_LOG 2>/dev/null | cut -c1-140
fi

echo "== E. 验收快照 =="
echo "  data_loop count=$(pgrep -fc 'baize_data_loop\.sh' 2>/dev/null || echo 0) cline=$(pgrep -xc cline 2>/dev/null || echo 0)"
echo "  log_mtime=$(stat -c %y $DL_LOG 2>/dev/null | cut -c1-19)"
echo "=== DONE 321 | $(date '+%F %T') ==="
```

> **判据**：① A 段看出 `.12` 中继是否还活；② B 段给出 data agent 存活证据；③ 若在 `.12` 且原 DEAD，D 段拉起后 `count=1`；④ 若落在 `.29`，D 段显示 `SKIP spawn`（**不算失败**，需另让 `.12` 中继执行）。

---
<!-- RUN_ID: 320 -->
## RUN_ID 320 — **kill opencode 孤儿 + 修 loop 三处 bug + 重启 loop（重发 RUN 318 · 修复 CRLF/heredoc 问题）**

> **用户令**：「kill 孤儿 改三处 重启 harness agent loop」。
> **RUN 318 为何失败**：中继把 inbox 的 CRLF 喂给 bash ⇒ `set: -\r: invalid option` + `line 11: syntax error near $'do\r'` + 嵌套 heredoc `PYEOF\r` 无法匹配终止。
> **本 RUN 规避**：① 全程无 heredoc；② python 补丁脚本以 **base64 单行**传输（`base64 -d` 解码，天然无换行问题）；③ 所有 `for/if` 写成单行式。
> **已本地验证**：补丁脚本对 `baize_harness_loop.sh` 的 C1–C5 五处全部命中，且 `bash -n` = exit 0。
>
> 🚫 不碰 pretrain 训练/GPU；不杀 `cline-checkpoint-off`（hub daemon）与 `opencode.exe serve`（他人）。

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
[ "$(hostname -I 2>/dev/null | grep -c '10.239.2.29')" -eq 0 ] && { echo "not-.29 skip"; exit 0; }
REPO=/nas_train/app.e0031982/code/super_intelligence_2035
RUN=$REPO/doc/BaiZe-ISEDA2027/run
H=$RUN/baize_harness_loop.sh
OOMLOG=/tmp/baize_harness_oom_events.log

echo "== A. kill 两个 opencode 孤儿 =="
for p in 3259765 3194364; do if ps -p $p >/dev/null 2>&1; then echo "  pid=$p alive etime=$(ps -o etime= -p $p|tr -d ' ') rss=$(ps -o rss= -p $p|awk '{printf "%.0fMB",$1/1024}')"; kill -TERM $p 2>/dev/null; echo "    SIGTERM"; else echo "  pid=$p gone"; fi; done
sleep 5
for p in 3259765 3194364; do if ps -p $p >/dev/null 2>&1; then kill -9 $p 2>/dev/null; echo "  pid=$p SIGKILL"; else echo "  pid=$p confirmed gone"; fi; done
echo "  MemAvail_after_kill=$(awk '/MemAvailable/{printf "%.0fG", $2/1024/1024}' /proc/meminfo)"

echo "== B. 备份 loop 脚本 =="
TS=$(date +%Y%m%d_%H%M%S); BAK="${H}.bak_${TS}"
cp -a "$H" "$BAK"; echo "  backup=$BAK size=$(stat -c %s "$BAK")"
echo "  md5_before=$(md5sum "$H"|cut -d' ' -f1)"

echo "== C. 写补丁脚本(base64) 并执行 =="
printf '%s' 'aW1wb3J0IHN5cywgaW8NCnAgPSBzeXMuYXJndlsxXQ0KcyA9IGlvLm9wZW4ocCwgZW5jb2Rpbmc9J3V0Zi04JykucmVhZCgpOyBvcmlnID0gcw0KDQpvbGQxID0gJycnICAgICAgICBlY2hvICJbbG9vcF0gJChkYXRlICcrJUYgJVQnKSBjbGluZSByZXR1cm5lZCAoZXhpdCAkPyksIGNoZWNraW5nIGdpdCBzeW5jIC4uLiInJycNCm5ldzEgPSAnJycgICAgICAgIHJjPSQ/DQogICAgICAgIGlmIFsgIiRyYyIgLWVxIDEzNyBdIHx8IFsgIiRyYyIgLWVxIDE0MyBdOyB0aGVuDQogICAgICAgICAgZWNobyAiW2xvb3BdICQoZGF0ZSAnKyVGICVUJykgQ0xJTkVfS0lMTEVEIHJjPSRyYyAoT09NL1NJR0tJTEwpIC0tIE5PVCBzdWNjZXNzIiB8IHRlZSAtYSAiJE9PTUxPRyINCiAgICAgICAgICBlY2hvICIkKGRhdGUgJyslRiAlVCcpIHJjPSRyYyBtZW1fYXZhaWw9JChhd2sgJy9NZW1BdmFpbGFibGUve3ByaW50ZiAiJS4wZkciLCQyLzEwMjQvMTAyNH0nIC9wcm9jL21lbWluZm8pIiA+PiAiJE9PTUxPRyINCiAgICAgICAgICBDTElORV9LSUxMRUQ9MQ0KICAgICAgICBlbHNlDQogICAgICAgICAgZWNobyAiW2xvb3BdICQoZGF0ZSAnKyVGICVUJykgY2xpbmUgcmV0dXJuZWQgKGV4aXQgJHJjKSwgY2hlY2tpbmcgZ2l0IHN5bmMgLi4uIg0KICAgICAgICAgIENMSU5FX0tJTExFRD0wDQogICAgICAgIGZpJycnDQpwcmludCgiQzEgIiArICgiT0siIGlmIG9sZDEgaW4gcyBlbHNlICJNSVNTIikpDQpzID0gcy5yZXBsYWNlKG9sZDEsIG5ldzEsIDEpDQoNCm9sZDIgPSAnJycgICAgZ2l0X3N5bmNfYW5kX3B1c2gNCiAgICBpZiB3YWl0aW5nX2lzXzE7IHRoZW4nJycNCm5ldzIgPSAnJycgICAgZ2l0X3N5bmNfYW5kX3B1c2gNCiAgICBpZiBbICIke0NMSU5FX0tJTExFRDotMH0iIC1lcSAxIF07IHRoZW4NCiAgICAgICAgT09NX1NUUkVBSz0kKCggJHtPT01fU1RSRUFLOi0wfSArIDEgKSkNCiAgICAgICAgQkFDS09GRj0kKCggU0xFRVBfV0FJVCArIE9PTV9TVFJFQUsgKiA2MCApKTsgWyAiJEJBQ0tPRkYiIC1ndCA2MDAgXSAmJiBCQUNLT0ZGPTYwMA0KICAgICAgICBlY2hvICJbbG9vcF0gJChkYXRlICcrJUYgJVQnKSBPT00gc3RyZWFrPSRPT01fU1RSRUFLIC0+IGJhY2tvZmYgJHtCQUNLT0ZGfXMiIHwgdGVlIC1hICIkT09NTE9HIg0KICAgICAgICBzbGVlcCAiJEJBQ0tPRkYiDQogICAgZWxpZiB3YWl0aW5nX2lzXzE7IHRoZW4nJycNCnByaW50KCJDMiAiICsgKCJPSyIgaWYgb2xkMiBpbiBzIGVsc2UgIk1JU1MiKSkNCnMgPSBzLnJlcGxhY2Uob2xkMiwgbmV3MiwgMSkNCg0Kb2xkMyA9ICcnJyAgICAgICAgc2xlZXAgIiRTTEVFUF9CVVNZIg0KICAgIGZpDQpkb25lJycnDQpuZXczID0gJycnICAgICAgICBPT01fU1RSRUFLPTANCiAgICAgICAgc2xlZXAgIiRTTEVFUF9CVVNZIg0KICAgIGZpDQpkb25lJycnDQpwcmludCgiQzMgIiArICgiT0siIGlmIG9sZDMgaW4gcyBlbHNlICJNSVNTIikpDQpzID0gcy5yZXBsYWNlKG9sZDMsIG5ldzMsIDEpDQoNCmlmICdDTElORV9LSUxMRUQ9MDsgT09NX1NUUkVBSz0wJyBub3QgaW4gczoNCiAgICBzID0gcy5yZXBsYWNlKCd3aGlsZSB0cnVlOyBkbycsICdDTElORV9LSUxMRUQ9MDsgT09NX1NUUkVBSz0wXG53aGlsZSB0cnVlOyBkbycsIDEpDQogICAgcHJpbnQoIkM0IE9LIikNCmVsc2U6DQogICAgcHJpbnQoIkM0IGFscmVhZHkiKQ0KDQppZiAnT09NTE9HPScgbm90IGluIHM6DQogICAgcyA9IHMucmVwbGFjZSgnd2hpbGUgdHJ1ZTsgZG8nLCAnT09NTE9HPSIke09PTUxPRzotL3RtcC9iYWl6ZV9oYXJuZXNzX29vbV9ldmVudHMubG9nfSJcbndoaWxlIHRydWU7IGRvJywgMSkNCiAgICBwcmludCgiQzUgT0sgKE9PTUxPRyBkZWYpIikNCmVsc2U6DQogICAgcHJpbnQoIkM1IGFscmVhZHkiKQ0KDQppZiBzICE9IG9yaWc6DQogICAgaW8ub3BlbihwLCAndycsIGVuY29kaW5nPSd1dGYtOCcsIG5ld2xpbmU9J1xuJykud3JpdGUocykNCiAgICBwcmludCgiV1JJVEUgZG9uZSIpDQplbHNlOg0KICAgIHByaW50KCJXUklURSBub25lIikNCg==' | base64 -d > /tmp/fix_loop_320.py
echo "  py_size=$(stat -c %s /tmp/fix_loop_320.py)"
python3 /tmp/fix_loop_320.py "$H"
echo "  md5_after=$(md5sum "$H"|cut -d' ' -f1)"

echo "== D. 复核改后关键行 =="
grep -n 'rc=\$?\|CLINE_KILLED\|OOM_STREAK\|OOMLOG' "$H" | cut -c1-100

echo "== E. 语法校验（失败自动还原）=="
if bash -n "$H"; then echo "  bash -n OK"; else echo "  bash -n FAILED -> restore"; cp -a "$BAK" "$H"; echo "  restored, abort"; exit 1; fi

echo "== F. 重启 loop =="
echo "  before pids=[$(pgrep -f 'baize_harness_loop\.sh'|tr '\n' ' ')]"
pkill -TERM -f 'baize_harness_loop\.sh' 2>/dev/null; sleep 3
pkill -KILL -f 'baize_harness_loop\.sh' 2>/dev/null; sleep 1
echo "  after_stop=$(pgrep -fc 'baize_harness_loop\.sh' 2>/dev/null || echo 0)"
cd "$RUN" && setsid bash "$H" > /tmp/baize_harness_loop_boot.log 2>&1 < /dev/null &
sleep 8
echo "  after_start pids=[$(pgrep -f 'baize_harness_loop\.sh'|tr '\n' ' ')] count=$(pgrep -fc 'baize_harness_loop\.sh' 2>/dev/null || echo 0)"
echo "  boot tail:"; tail -4 /tmp/baize_harness_loop_boot.log 2>/dev/null | cut -c1-120

echo "== G. 验收快照 =="
echo "  MemAvail=$(awk '/MemAvailable/{printf "%.0fG", $2/1024/1024}' /proc/meminfo) loadavg=$(cut -d' ' -f1-3 /proc/loadavg)"
echo "  opencode_left=$(pgrep -xc opencode 2>/dev/null || echo 0) cline=$(pgrep -xc cline 2>/dev/null || echo 0)"
echo "  oomlog=$(ls -l "$OOMLOG" 2>/dev/null | awk '{print $5"B"}')"
echo "=== DONE 320 | $(date '+%F %T') ==="
```

> **回滚**：`bash -n` 失败已自动 `cp -a $BAK $H`；运行异常时手动还原同一备份。
> **验收判据**：① `after_start count=1`；② 再遇 OOM 时 `OOMLOG` 出现 `CLINE_KILLED rc=137`，loop 不再显示 exit 0；③ `MemAvail` 较 kill 前回升 ≈1.7G。

---
<!-- RUN_ID: 318 -->
## RUN_ID 318 — **kill opencode 孤儿 + 修 loop 3 处 bug + 重启 harness agent loop（2026-12-05 · 用户令）**
> **用户令**：「kill 孤儿 改三处 重启 harness agent loop」。
> **依据（RUN 316/317 探查）**：loop 实际用 `cline`（L147）；2 个 `opencode` 是孤儿（3259765 954MB / 3194364 768MB，跑 15h23m）；
> OOM killer 累计 `Killed_cnt=250`（cgroup `oom_kill 4`），`pt_data_worker`×5 各 52G 为主因。
> **不 push 真因**：`L148` 用 `$?` 取到的是 `env` 的返回码（OOM 杀的是 `timeout` 子进程 `cline`，`env` 仍返回 0）⇒ 永远 `exit 0` ⇒ `WAITING=1` 死循环。
>
> **一个 RUN 做完，不留空窗**：A kill → B 备份 → C 改三处 → D 语法校验 → E 重启 → F 验收。
> 🚫 不碰 pretrain 训练/GPU；不杀 `cline-checkpoint-off`（hub daemon）与 `opencode.exe serve`（他人）。

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
[ "$(hostname -I 2>/dev/null | grep -c '10.239.2.29')" -eq 0 ] && { echo "not-.29 skip"; exit 0; }
REPO=/nas_train/app.e0031982/code/super_intelligence_2035
RUN=$REPO/doc/BaiZe-ISEDA2027/run
H=$RUN/baize_harness_loop.sh
L=/tmp/baize_harness_loop.log
OOMLOG=/tmp/baize_harness_oom_events.log

echo "== A. kill 两个 opencode 孤儿 =="
for p in 3259765 3194364; do
  if ps -p $p >/dev/null 2>&1; then
    echo "  pid=$p etime=$(ps -o etime= -p $p|tr -d ' ') rss=$(ps -o rss= -p $p|awk '{printf "%.0fMB",$1/1024}')"
    kill -TERM $p 2>/dev/null; echo "    -> SIGTERM"
  else echo "  pid=$p already gone"; fi
done
sleep 5
for p in 3259765 3194364; do
  ps -p $p >/dev/null 2>&1 && { kill -9 $p 2>/dev/null; echo "  pid=$p -> SIGKILL"; } || echo "  pid=$p confirmed gone"
done
echo "  MemAvail_after=$(awk '/MemAvailable/{printf "%.0fG", $2/1024/1024}' /proc/meminfo)"

echo "== B. 备份 loop 脚本 =="
TS=$(date +%Y%m%d_%H%M%S); BAK="${H}.bak_${TS}"
cp -a "$H" "$BAK" && echo "  backup=$BAK ($(stat -c %s "$BAK")B)"
echo "  md5_before=$(md5sum "$H"|cut -d' ' -f1)"

echo "== C0. 改前 L143-153 留证 =="
sed -n '143,153p' "$H"



echo "== C. 改三处（python 精确替换，idempotent）=="
cat > /tmp/fix_loop_318.py <<'PYEOF'
import sys, io
p = sys.argv[1]
s = io.open(p, encoding='utf-8').read(); orig = s

old1 = '''          timeout -k 15 "$CLINE_TIMEOUT" "${taskline[@]}" cline -c "$CWD" --auto-approve true -m "$MODEL" -k "$CLINE_KEY" -P openai-compatible "$prompt" < /dev/null
        echo "[loop] $(date '+%F %T') cline returned (exit $?), checking git sync ..."'''
new1 = '''          timeout -k 15 "$CLINE_TIMEOUT" "${taskline[@]}" cline -c "$CWD" --auto-approve true -m "$MODEL" -k "$CLINE_KEY" -P openai-compatible "$prompt" < /dev/null
        rc=$?
        if [ "$rc" -eq 137 ] || [ "$rc" -eq 143 ]; then
          echo "[loop] $(date '+%F %T') CLINE_KILLED rc=$rc (OOM/SIGKILL) -- NOT success" | tee -a "$OOMLOG"
          echo "$(date '+%F %T') rc=$rc mem_avail=$(awk '/MemAvailable/{printf "%.0fG",$2/1024/1024}' /proc/meminfo) load=$(cut -d' ' -f1 /proc/loadavg)" >> "$OOMLOG"
          CLINE_KILLED=1
        else
          echo "[loop] $(date '+%F %T') cline returned (exit $rc), checking git sync ..."
          CLINE_KILLED=0
        fi'''
print("  C1 " + ("OK" if old1 in s else "MISS"))
s = s.replace(old1, new1, 1)

old2 = '''    git_sync_and_push
    if waiting_is_1; then'''
new2 = '''    git_sync_and_push
    if [ "${CLINE_KILLED:-0}" -eq 1 ]; then
        OOM_STREAK=$(( ${OOM_STREAK:-0} + 1 ))
        BACKOFF=$(( SLEEP_WAIT + OOM_STREAK * 60 )); [ "$BACKOFF" -gt 600 ] && BACKOFF=600
        echo "[loop] $(date '+%F %T') OOM streak=$OOM_STREAK -> backoff ${BACKOFF}s" | tee -a "$OOMLOG"
        sleep "$BACKOFF"
    elif waiting_is_1; then'''
print("  C2 " + ("OK" if old2 in s else "MISS"))
s = s.replace(old2, new2, 1)

old3 = '''        sleep "$SLEEP_BUSY"
    fi
done'''
new3 = '''        OOM_STREAK=0
        sleep "$SLEEP_BUSY"
    fi
done'''
print("  C3 " + ("OK" if old3 in s else "MISS"))
s = s.replace(old3, new3, 1)

if 'CLINE_KILLED=0; OOM_STREAK=0' not in s:
    s = s.replace('while true; do', 'CLINE_KILLED=0; OOM_STREAK=0\nwhile true; do', 1); print("  C4 OK(init)")
else: print("  C4 already")

if s != orig:
    io.open(p, 'w', encoding='utf-8').write(s); print("  WRITE done")
else:
    print("  WRITE none")
PYEOF
python3 /tmp/fix_loop_318.py "$H"

echo "  md5_after=$(md5sum "$H"|cut -d' ' -f1)"
echo "== C5. 改后复核 =="
grep -n 'CLINE_KILLED\|OOM_STREAK\|rc=\$?' "$H" | head -10 | cut -c1-110

<!-- RUN_ID: 317 -->

echo "== D. 语法校验（失败自动还原）=="
if bash -n "$H"; then
  echo "  bash -n OK"
else
  echo "  bash -n FAILED -> restore backup"; cp -a "$BAK" "$H"; echo "  restored, abort"; exit 1
fi

echo "== E. 重启 loop =="
echo "  before pids=[$(pgrep -f 'baize_harness_loop\.sh'|tr '\n' ' ')]"
pkill -TERM -f 'baize_harness_loop\.sh' 2>/dev/null; sleep 3
pkill -KILL -f 'baize_harness_loop\.sh' 2>/dev/null; sleep 1
echo "  after_stop count=$(pgrep -fc 'baize_harness_loop\.sh' 2>/dev/null || echo 0)"
cd "$RUN" || exit 1
setsid bash "$H" > /tmp/baize_harness_loop_boot.log 2>&1 < /dev/null &
sleep 8
echo "  after_start pids=[$(pgrep -f 'baize_harness_loop\.sh'|tr '\n' ' ')] count=$(pgrep -fc 'baize_harness_loop\.sh' 2>/dev/null || echo 0)"
echo "  boot_log tail 5:"; tail -5 /tmp/baize_harness_loop_boot.log 2>/dev/null | cut -c1-130

echo "== F. 验收快照 =="
echo "  MemAvail=$(awk '/MemAvailable/{printf "%.0fG", $2/1024/1024}' /proc/meminfo) loadavg=$(cut -d' ' -f1-3 /proc/loadavg)"
echo "  opencode_left=$(pgrep -xc opencode 2>/dev/null || echo 0) cline=$(pgrep -xc cline 2>/dev/null || echo 0)"
echo "  oomlog_size=$(ls -l "$OOMLOG" 2>/dev/null | awk '{print $5"B"}')"
echo "=== DONE 318 | $(date '+%F %T') ==="
```

> **回滚**：`bash -n` 失败已自动 `cp -a $BAK $H`；运行异常时手动 `cp -a <BAK> $H` 回原版。
> **验收判据（下一轮核查）**：① `after_start count=1` 单实例；② 再遇 OOM 时 `/tmp/baize_harness_oom_events.log` 出现 `CLINE_KILLED rc=137`，**loop 不再显示 exit 0**；③ `MemAvail` 较 kill 前回升 ≈1.7G。
> **三处修复对应**：C1 = `$?`→`rc=$?` + 137/143 判定；C2 = 被杀时强制退避、不沿用 WAITING；C3/C4 = streak 初始化与清零。

---

## RUN_ID 317 — **harness 深入探查：用 cline 还是 opencode / 被谁杀 / 为何不 push（只读 · 2026-12-05）**

> **用户令 2026-12-05**：继续探查 ①harness agent loop 目前用 cline 还是 opencode ②谁在杀它 ③**为何 agent loop 一直不 push 状态——这跟被杀无关**（用户判断正确：Killed 只影响当次进程，不解释"为什么 9 小时不提交"）。
> **本 RUN 严格只读**：不 kill、不启停、不改文件。

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
[ "$(hostname -I 2>/dev/null | grep -c '10.239.2.29')" -eq 0 ] && { echo "not-.29 skip"; exit 0; }
REPO=/nas_train/app.e0031982/code/super_intelligence_2035
RUN=$REPO/doc/BaiZe-ISEDA2027/run
L=/tmp/baize_harness_loop.log

echo "== A. loop 脚本的 agent 后端：cline 还是 opencode =="
H=$RUN/baize_harness_loop.sh
ls -l --time-style=+%F_%T "$H" 2>/dev/null | awk '{print "  loop.sh mtime="$6" size="$5}'
echo "  --- 第 150-175 行（Killed 报错处 line 160）---"
sed -n '150,175p' "$H" 2>/dev/null
echo "  --- 脚本内 cline/opencode 引用统计 ---"
echo "    cline=$(grep -c 'cline' "$H" 2>/dev/null)  opencode=$(grep -c 'opencode' "$H" 2>/dev/null)"
echo "  --- 实际调用行 ---"
grep -nE 'cline|opencode' "$H" 2>/dev/null | grep -vE '^\s*#' | head -12 | cut -c1-150

echo "== B. 进程级：当前真跑的是谁 =="
ps -eo pid,ppid,rss,etime,comm,args --sort=-rss 2>/dev/null | grep -E 'cline|opencode|bun' | grep -v grep | cut -c1-170 | head -10
echo "  cline_cnt=$(pgrep -xc cline 2>/dev/null || echo 0) opencode_cnt=$(pgrep -xc opencode 2>/dev/null || echo 0) bun_cnt=$(pgrep -xc bun 2>/dev/null || echo 0)"

echo "== C. 谁杀的：OOM / cgroup / 外部 SIGKILL =="
echo "  --- kernel OOM (dmesg) ---"
(dmesg -T 2>/dev/null || journalctl -k -n 2000 2>/dev/null) | grep -iE 'out of memory|oom.kill|killed process' | tail -12 | cut -c1-160
echo "  --- 该进程是否被 cgroup 限制（memory.events / oom_kill 计数）---"
for cg in /sys/fs/cgroup/memory.events /sys/fs/cgroup/user.slice/memory.events; do
  [ -r "$cg" ] && { echo "  $cg:"; grep -E 'oom|max' "$cg" | sed 's/^/    /'; }
done
echo "  --- 是否有外部 kill 者（kill 类脚本/sentinel/watchdog）---"
pgrep -af 'watchdog|autokill|auto_kill|oom_guard|sentin' 2>/dev/null | cut -c1-150 | head -8
echo "  --- loop 日志里所有 Killed/oom 行（全量计数+末 5 条）---"
echo "    Killed_cnt=$(grep -ac 'Killed' "$L" 2>/dev/null || echo 0)"
grep -an 'Killed\|OOM\|oom' "$L" 2>/dev/null | tail -5 | cut -c1-160
echo "  --- line 160 上下文（脚本里到底哪条命令被杀）---"
sed -n '156,164p' "$H" 2>/dev/null

echo "== D. 为何不 push：git/git-sync 环节 =="
echo "  --- loop 日志里 git 相关行 ---"
grep -anE 'git|push|pull|sync|commit' "$L" 2>/dev/null | tail -12 | cut -c1-160
echo "  --- 工作副本 git 状态（只读）---"
cd "$REPO" 2>/dev/null && {
  echo "    HEAD=$(git rev-parse --short HEAD) origin=$(git rev-parse --short origin/main 2>/dev/null)"
  echo "    ahead_behind=$(git rev-list --left-right --count origin/main...HEAD 2>/dev/null | tr '\t' '/')"
  echo "    未提交改动数=$(git status --porcelain 2>/dev/null | wc -l)"
  git status --porcelain 2>/dev/null | grep -E 'MEMORY_HARNESS|daily-memories-harness|harness/' | head -6 | sed 's/^/    /'
  echo "    --- 最后 3 个本地提交 ---"
  git --no-pager log -3 --pretty=format:'    %h %ad %s' --date=format:'%m-%d %H:%M' 2>/dev/null | cut -c1-130; echo
}
echo "  --- MEMORY_HARNESS 首行（WAITING）---"
head -3 "$RUN/MEMORY_HARNESS.md" 2>/dev/null | cut -c1-140

echo "== E. 内存全景（判断是否 OOM 根因）=="
free -g 2>/dev/null | sed 's/^/  /'
echo "  .29 MemAvail=$(awk '/MemAvailable/{printf "%.0fG", $2/1024/1024}' /proc/meminfo)"
echo "  loadavg=$(cut -d' ' -f1-3 /proc/loadavg)"
echo "  最大 RSS 5 进程:"
ps -eo pid,rss,comm --sort=-rss 2>/dev/null | head -6 | awk 'NR>1{printf "    %s %.1fG %s\n",$1,$2/1024/1024,$3}'
echo "=== DONE 317 | $(date '+%F %T') ==="
```

> 判读目标：
> - **A/B** ⇒ 确认后端是 cline 还是 opencode（22:20 令说 "loop 每次 wake 先 pre-flight 探 9090"，但 12-04 有 opencode 残留清理记录，需证实）
> - **C** ⇒ 区分 `OOM-killer`（dmesg 有 `Killed process`）/ `cgroup oom` / `外部 kill`（watchdog/sentinel/auto-kill）
> - **D** ⇒ **回答用户的第三个问题**：不 push 是 git 环节问题（ahead>0 未推 / 改动未 commit / 或 loop 根本没走 git 步骤），与 Killed 无因果

---

# OPS INBOX — 运维下发命令（外部运维编辑，中继只读）
<!-- RUN_ID: 316 -->
## RUN_ID 316 — **harness agent 状态探查（只读 · 2026-12-05 · 判断是否需要拉起）**

> **用户令 2026-12-05**：用 `.29` 的 ops 中继探查 harness agent 状态，**先只读**；若已死，下一 RUN 再拉起。
> **本 RUN 只读，不做任何 kill / 启动 / 修改**。目标：分清「arm0 还在跑」「arm0 死了」「agent loop 死了」三种情况。
> **背景**：harness 线最后一次提交 12-04 22:34，此后 23:00/23:40/00:00 三次必报心跳全缺（依 22:30「今晚必须开跑」令）。

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
[ "$(hostname -I 2>/dev/null | grep -c '10.239.2.29')" -eq 0 ] && { echo "not-.29 skip"; exit 0; }
REPO=/nas_train/app.e0031982/code/super_intelligence_2035
RUN=$REPO/doc/BaiZe-ISEDA2027/run
L=/tmp/baize_harness_loop.log

echo "== A. harness agent loop 是否活着 =="
echo "  loop_pids=[$(pgrep -af 'baize_harness_loop\.sh' 2>/dev/null | awk '{print $1}' | tr '\n' ' ')] count=$(pgrep -fc 'baize_harness_loop\.sh' 2>/dev/null || echo 0)"
echo "  sentinel_pids=[$(pgrep -af 'baize_harness_sentinel\.sh' 2>/dev/null | awk '{print $1}' | tr '\n' ' ')]"
echo "  cline=$(ps -eo comm= | grep -cx 'cline') bun=$(ps -eo comm= | grep -cx 'bun')"
ls -l --time-style=+%F_%T "$L" 2>/dev/null | awk '{print "  loop_log_mtime="$6" size="$5}' || echo "  loop_log: NOT FOUND"
echo "  health_jsonl: $(ls -l --time-style=+%F_%T /tmp/baize_harness_health.jsonl 2>/dev/null | awk '{print $6" "$5"B"}' || echo NOT_FOUND)"
echo "  --- loop log tail 8 ---"
tail -8 "$L" 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | cut -c1-140

echo "== B. arm0 (PID 3956856 起于 22:34) =="
ps -o pid,ppid,etime,stat,args -p 3956856 2>/dev/null || echo "  PID3956856 GONE"
echo "  所有 ablate 相关进程:"
pgrep -af 'ablate|run_single\.py|launch_ablation' 2>/dev/null | cut -c1-150 | head -8 || echo "  none"

echo "== C. 网关 gw_proxy 9100/9090 =="
echo "  9100_listen=$(ss -tln 2>/dev/null | grep -c ':9100')  9090_listen=$(ss -tln 2>/dev/null | grep -c ':9090')"
echo "  gw_procs=$(pgrep -fc 'gw_proxy\.py' 2>/dev/null || echo 0)"

echo "== D. arm0 产出证据（判定是否真跑过）=="
for f in $(timeout 30 find /nas_train/app.e0031982 -maxdepth 7 -name 'progress_ablate_0*' -newermt '-12 hours' 2>/dev/null | head -3); do
  echo "  $f | mtime=$(stat -c %y "$f" 2>/dev/null | cut -c1-19) size=$(stat -c %s "$f" 2>/dev/null)"
done
for d in $(timeout 30 find /nas_train/app.e0031982 -maxdepth 7 -type d -name 'predictions_*ablate_*' -newermt '-12 hours' 2>/dev/null | head -3); do
  echo "  pred=$d files=$(ls "$d"/*.json 2>/dev/null | wc -l) newest=$(ls -t "$d" 2>/dev/null | head -1)"
done
echo "  (空=12h 内无产出)"

echo "== E. 训练态旁证（避免误伤 pretrain）=="
echo "  gpu_util=[$(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader 2>/dev/null | tr '\n' ' ' | cut -c1-60)]"
echo "  loadavg=$(cut -d' ' -f1-3 /proc/loadavg 2>/dev/null)"
echo "=== DONE 316 | $(date '+%F %T') ==="
```

> 判读规则（下一 RUN 据此决定是否拉起）：
> - **A 段 loop count=0** ⇒ agent 死了，必须拉起（优先 `setsid bash run/baize_harness_loop.sh`，参照 12-04 22:20 令）
> - **A 活但 B 全无** ⇒ agent 活着、arm0 死了，需按 22:30 令清 stale 后重起 arm0
> - **B 活且有 D 产出** ⇒ 一切正常，只需补 23:00/00:00 缺失心跳

---

# OPS INBOX — 运维下发命令（外部运维编辑，中继只读）
<!-- RUN_ID: 315 -->
## RUN_ID 315 — **🟡 pretrain 吞吐 6h 实验窗 · 开工前备份与回滚就位（2026-12-05 · 用户令 · 三方协作）**

> **来源**：用户 2026-12-05 对话令。**完整细则**：`run/BAIZE_PRETRAIN_2B_TASK.md` 顶部「🟡 用户令 · 2026-12-05」。
> **性质**：本 RUN 只做 **P-1 备份 + 可回滚验证**，**不做任何性能实验**。备份没做完不许进 A0。

### 0. 一句话
把「代码 / 配置 / 环境 / 训练态 / 运行态」五类全量备份到
`/nas_train/app.e0031982/code/BaiZe-ISEDA2027/backups/throughput_20261205/`，
出清单 `run/reports/backup_manifest_20261205.md`，并**验证一条命令能回到当前态**。

### 1. 口径变更（用户拍板）
| 项 | 旧 | 新 |
|:--|:--|:--|
| 硬目标 | ≥600k / step ≤6.99s | **≥589k / step ≤7.12s** |
| 600k | 硬目标 | 降级，不再追 |
| 论文 | 需回填 §4 | **不再考虑论文**（纯工程提速） |
| 停训 | 需请示 | **已批准 6h 窗** |

### 2. 必须先回答的反常点（A0 首要问题，不是实验臂）
运维 2026-12-04 已做完四项：`.12` fabricmanager 重启（NVLS 生效 ×8 + 16 nvls channels）、
两机 `-rgc` 撤锁频、NCCL 4 参数（`train.sh` L186）、`BAIZE_CE_FUSION=1` + `BAIZE_ROPE_FUSION=1`。
**但 12 步实测 7.80s/538k vs 旧基线 7.73s —— 退化 0.9%。**
请核实 **这四项是否真的作用到了 worker 进程**（`ps eww <PID>` 看 NCCL_* 是否传入 / config dump 看 fusion / 日志看 `Using NVLS`）。
如果没生效，那「四项无效」的结论本身是假的 —— 这比多跑几个臂重要。

### 3. 备份清单（P-1，逐项打勾，缺一项不许进 A0）
| # | 类别 | 命令要点 |
|:--|:--|:--|
| ① | 代码 | `baize-llm` 的 `git rev-parse HEAD` + `git status --porcelain` + `git diff > code_worktree.patch`（**未提交改动必须留**） |
| ② | 配置 | `configs/common.env` `configs/s1.env` `configs/s2.env` `scripts/train.sh` `recipe.py` 原文件 cp |
| ③ | 环境 | 两机 `pip freeze`、`torch.__version__`、`TE.__version__`、`cudaRuntimeGetVersion()`、NCCL 版本；**TE 现有 patch 的 diff**（`quantization.py` + `linear.py:326` assertion patch） |
| ④ | 训练态 | 最新 ckpt 路径 + `du -sh` + `md5sum`（≥1 个最新 ckpt） |
| ⑤ | 运行态 | `nvidia-smi -q -d CLOCK,POWER` 快照、`loadavg`、master/worker PID、`ps eww` 环境变量快照 |

### 4. 回滚判据
- 每臂开始前在 `backup_manifest_20261205.md` 记一行「回滚点 = 本臂前状态」；
- **6h 结束必须能用一条命令回到 A0 基线态**（备份目录内配 `restore.sh`，本 RUN 只验证**命令可达**，不真跑）；
- 回滚脚本不许 `rm -rf` 任何非本线路径。

### 5. sudo 使用纪律
**账号已获 sudo。密码 = `Ly3960405$`**（用户 2026-12-05 明确指令「密码入库」，见 `BAIZE_PRETRAIN_2B_TASK.md`「三」）。
> 用户原话：「没有结果的安全没有任何意义」⇒ 优先保证你能拿到并用上，不要因为顾虑而放弃某项优化。
> 已知事实：origin 是 public 仓库，密码会进公开历史；用户已授权，不必再回头请示。
> 建议仍用 stdin 管道而非命令行明文：`echo "$PW" | sudo -S -p '' <cmd>`（避免进 `ps` / `~/.bash_history`）。

允许：`nvidia-smi` 读写（本机 0-7 全部）、`swapoff/swapon`、`systemctl status/restart nvidia-fabricmanager`、`sysctl vm.*`、`nice/renice`、`taskset`、`numactl`。
禁止：改 `/etc` 永久配置、kill 别线进程（harness 等）。
> 🔎 **本机无 GPU 预留**：`.29`/`.12` 16 卡全归训练（`DP=16, NODES=2 × NPROC=8`）；"GPU 0-3 不可动"是 `10.252.32.17`（posttrain/vision 机）的约束，**与本线无关**（2026-12-05 用户纠正）。
> ⚠️ `report §16.3`：NUMA 绑定未设置（NUMA0=GPU0-3/CPU 0-55,112-167；NUMA1=GPU4-7/CPU 56-111,168-223）—— 候选 #19，属可做项。

### 6. 输出（本 RUN 收口交付）
1. `backups/throughput_20261205/` 五类齐全 + 体积；
2. `run/reports/backup_manifest_20261205.md`（路径 / md5 / 时间 / 执行人 / 回滚点表）；
3. **四条书面回答**：① 备份完成情况 ② 对 A0-A4 的增删意见 ③ 你对 589k 的现实判断 ④ 首个结果 ETA；
4. MEMORY 顶部一行收口。

> ⚠️ **你有反对权**：备份不齐 / 你判断某臂注定无效 / 你认为 589k 也不现实 / 你有更优方案 —— **直接写出来，不必迁就我们的方案**。
> 用户明确要求：这一轮**商量着来**，不是单方面下命令。

---

# OPS INBOX — 运维下发命令（外部运维编辑，中继只读）
<!-- RUN_ID: 314 -->
## RUN_ID 314 — **harness 恢复后健康核查 + data 侧旁证（只读，无写操作）· 2026-12-04 22:2x**

> **目的**：311/313 修复后确认 ① loop/gw_proxy 是否仍活 ② cline 是否真的在跑（arm0 是否有非空 patch）③ 新令（22:20「自愈」）是否已开工（`baize_harness_sentinel.sh` 是否出现）④ 顺带看 `.29` 上有没有 S2/blend 相关进程（data 线已 6h+ 无提交）。
> **写操作：无**。不 kill、不启停、不改文件。

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
[ "$(hostname -I 2>/dev/null | grep -c '10.239.2.29')" -eq 0 ] && { echo "not-.29 skip"; exit 0; }
REPO=/nas_train/app.e0031982/code/super_intelligence_2035
RUN=$REPO/doc/BaiZe-ISEDA2027/run
L=/tmp/baize_harness_loop.log

echo "== A. loop / gateway =="
echo "  loop_pids=[$(pgrep -f 'baize_harness_loop\.sh' | tr '\n' ' ')] count=$(pgrep -fc 'baize_harness_loop\.sh' 2>/dev/null || echo 0)"
echo "  proxy9090_listen=$(ss -tln 2>/dev/null | grep -c ':9090') gw_procs=$(pgrep -fc 'gw_proxy\.py' 2>/dev/null || echo 0)"
echo "  cline=$(ps -eo comm= | grep -cx 'cline') bun=$(ps -eo comm= | grep -cx 'bun')"
ls -l --time-style=+%F_%T "$L" 2>/dev/null | awk '{print "  log_mtime="$6" size="$5}'
echo "  new_429=$(grep -ac '429' "$L" 2>/dev/null || echo 0) new_connrefused=$(grep -ac 'ConnectionRefused' "$L" 2>/dev/null || echo 0)"
echo "  --- log tail 6 ---"
tail -6 "$L" 2>/dev/null | cut -c1-150

echo "== B. 22:20 令开工迹象 =="
ls -l --time-style=+%F_%T "$RUN/baize_harness_sentinel.sh" 2>/dev/null | awk '{print "  sentinel: "$6" "$5" bytes"}' || echo "  sentinel: NOT FOUND"
ls -l --time-style=+%F_%T /tmp/baize_harness_health.jsonl 2>/dev/null | awk '{print "  health_jsonl: "$6" "$5" bytes"}' || echo "  health_jsonl: NOT FOUND"

echo "== C. arm0 进度证据 =="
for f in $(timeout 25 find /nas_train/app.e0031982 -maxdepth 7 -name 'progress_ablate_0*' -newermt '-3 hours' 2>/dev/null | head -3); do
  echo "  $f | mtime=$(stat -c %y "$f" 2>/dev/null | cut -c1-19) size=$(stat -c %s "$f" 2>/dev/null)"
done
PD=$(timeout 25 find /nas_train/app.e0031982 -maxdepth 7 -type d -name 'predictions_*ablate_0*' -newermt '-3 hours' 2>/dev/null | head -1)
[ -n "${PD:-}" ] && echo "  pred_dir=$PD files=$(ls "$PD"/*.json 2>/dev/null | wc -l)" || echo "  pred_dir: none(<3h)"

echo "== D. data 侧旁证（.29 本机）=="
echo "  blend_procs=[$(pgrep -af 'preblend|blend_s2|tokenize_mirror|build_tokenized' 2>/dev/null | awk '{print $1}' | head -4 | tr '\n' ' ')]"
echo "  py3_count=$(ps -eo comm= | grep -cx 'python3') gpu_util=[$(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader 2>/dev/null | tr '\n' ' ' | cut -c1-60)]"
ls -lt --time-style=+%F_%T /tmp/*.log 2>/dev/null | head -3 | awk '{print "  recent_log: "$6" "$7}'
echo "=== DONE 314 | $(date '+%F %T') ==="
```


<!-- RUN_ID: 313 -->
## RUN_ID 313 — **312 定因：`baseUrl=127.0.0.1:9090` 且 curl=000 ⇒ 本地 gw_proxy 已死。本 RUN：探明参数并拉起 9090 · 2026-12-04 22:1x**

> **312 结论**：providers.json `baseUrl=http://127.0.0.1:9090/v1`、`model=glm-5.2`；`curl_no_proxy=000`（ConnectionRefused）⇒ **loop 活着但 gw_proxy:9090 不在**，cline 每分钟空转。
> **本块动作**：① 探活代理/端口 ② 从**仍在运行的** gw_proxy 读 `GW_UPSTREAM`（避免猜）② 若 9090 未监听 ⇒ 用 loop 脚本内的 `CLINE_KEY`（运行时提取，**不写进本文件**）拉起 gw_proxy:9090 ③ 用一次真实 chat 请求验收 ④ sleep 75 s 看 loop 下一轮 cline 是否连上。
> **写操作仅限**：启动一个 `gw_proxy.py`（端口 9090）+ 其日志/usage 文件；不 kill 任何进程。

```text
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
[ "$(hostname -I 2>/dev/null | grep -c '10.239.2.29')" -eq 0 ] && { echo "not-.29 skip"; exit 0; }
GWPY=/nas_train/app.e0031982/harness_work/gw_proxy.py
LOOP=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_harness_loop.sh
L=/tmp/baize_harness_loop.log

echo "== A. 代理与端口 =="
echo "  gw_proxy_procs=[$(pgrep -af 'gw_proxy\.py' 2>/dev/null | awk '{print $1}' | tr '\n' ' ')]"
for p in $(pgrep -f 'gw_proxy\.py' 2>/dev/null); do
  pt=$(tr '\0' '\n' < /proc/"$p"/environ 2>/dev/null | sed -n 's/^GW_PROXY_PORT=//p' | head -1)
  up=$(tr '\0' '\n' < /proc/"$p"/environ 2>/dev/null | sed -n 's/^GW_UPSTREAM=//p' | head -1)
  echo "    pid=$p port=${pt:-?} upstream=${up:-?}"
done
echo "  listen=[$(ss -tln 2>/dev/null | awk '$4 ~ /:(9090|9091|9092|9093)$/ {print $4}' | tr '\n' ' ')]"
echo "  gwpy_exists=$([ -f "$GWPY" ] && echo yes || echo no) log_files=[$(ls /tmp/gw_proxy*.log 2>/dev/null | wc -l)]"

echo "== B. 9090 是否已活 =="
CODE=$(env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY curl -s -o /dev/null -w '%{http_code}' --max-time 5 http://127.0.0.1:9090/v1/models 2>/dev/null)
echo "  code_9090_models=$CODE"

if [ "$CODE" = "000" ]; then
  echo "== C. 拉起 gw_proxy:9090 =="
  UP=$(for p in $(pgrep -f 'gw_proxy\.py' 2>/dev/null); do tr '\0' '\n' < /proc/"$p"/environ 2>/dev/null | sed -n 's/^GW_UPSTREAM=//p' | head -1; done | head -1)
  [ -n "${UP:-}" ] || UP="http://agi-gateway.cxmt.com/cloud"
  KEY=$(grep -m1 '^CLINE_KEY=' "$LOOP" 2>/dev/null | cut -d'"' -f2)
  echo "  upstream=$UP key_len=${#KEY}"
  if [ -z "${KEY:-}" ]; then echo "  ABORT: CLINE_KEY not found"; else
    cd /nas_train/app.e0031982/harness_work || exit 9
    GW_API_KEY="$KEY" GW_UPSTREAM="$UP" GW_PROXY_PORT=9090 GW_PROXY_HOST=127.0.0.1 \
      GW_USAGE_LOG=/tmp/gw_proxy_usage_9090.jsonl \
      setsid python3 "$GWPY" > /tmp/gw_proxy_9090.log 2>&1 < /dev/null &
    sleep 4
    echo "  started_pids=[$(pgrep -f 'gw_proxy\.py' | tr '\n' ' ')]"
    echo "  proxy_log_tail=[$(tail -2 /tmp/gw_proxy_9090.log 2>/dev/null | tr '\n' '|' | cut -c1-120)]"
    BODY='{"model":"glm-5.2","messages":[{"role":"user","content":"reply with OK"}],"max_tokens":8}'
    HC=$(env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY curl -s -m 40 -o /tmp/gw9090_probe.json -w '%{http_code}' -X POST http://127.0.0.1:9090/v1/chat/completions -H 'Content-Type: application/json' -d "$BODY" 2>/dev/null)
    echo "  chat_http=$HC resp=[$(head -c 160 /tmp/gw9090_probe.json 2>/dev/null | tr '\n' ' ')]"
  fi
else
  echo "  gw_proxy 已在，无需启动"
fi

echo "== D. loop recheck (wait one wake) =="
sleep 75
echo "  loop_alive=$(pgrep -fc 'baize_harness_loop\.sh' 2>/dev/null || echo 0) log_size=$(stat -c %s "$L" 2>/dev/null)"
tail -4 "$L" 2>/dev/null | cut -c1-170
echo "=== DONE 313 | $(date '+%F %T') ==="
```


<!-- RUN_ID: 312 -->
## RUN_ID 312 — **311 后续取证：新 loop 首启 cline 报 `Cannot connect to API`（只读，不重启）· 2026-12-04 22:0x**

> **背景**：311 结果 = loop 已于 **16:12 被杀**（log tail `Terminated`，last wake 16:11:22），21:55 中继已重启（PID 1272628）；但新日志第 2 行 `error: Cannot connect to API: Unable…`（被截断），需取全量证据定位。
> **本块只取证**：① 新日志尾 12 行原文 ② cline 进程/存活 ③ `providers.json` 的 baseUrl/model（**apiKey 打码**）④ 登录 shell 的 proxy 变量 ⑤ 对 baseUrl 的 curl 状态码（剥代理 / 带代理各一次）+ DNS。
> **写操作：无**（不重启、不 kill、不改文件；若发现 loop 已再次死掉，只报告，留给下一 RUN）。

```text
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
[ "$(hostname -I 2>/dev/null | grep -c '10.239.2.29')" -eq 0 ] && { echo "not-.29 skip"; exit 0; }
L=/tmp/baize_harness_loop.log
echo "== A. loop/cline 现状 =="
echo "  loop_count=$(pgrep -fc 'baize_harness_loop\.sh' 2>/dev/null || echo 0) loop_pid=[$(pgrep -f 'baize_harness_loop\.sh' | tr '\n' ' ')]"
echo "  cline_etimes=[$(ps -eo comm=,etimes= | awk '$1=="cline"{printf "%ss ",$2}')]"
ls -l --time-style=+%F_%T "$L" 2>/dev/null | awk '{print "  log_mtime="$6" size="$5}'
echo "  429_new=$(grep -ac '429' "$L" 2>/dev/null || echo 0) forbidden_new=$(grep -ac 'Forbidden' "$L" 2>/dev/null || echo 0)"
echo "== B. 新日志尾 12 行 =="
tail -12 "$L" 2>/dev/null | cut -c1-190
echo "== C. cline provider 配置（key 打码）=="
P=$HOME/.cline/data/settings/providers.json
if [ -f "$P" ]; then
  sed -E 's/("apiKey"[[:space:]]*:[[:space:]]*")[^"]*/\1***/g; s/("key"[[:space:]]*:[[:space:]]*")[^"]*/\1***/g' "$P" | grep -E 'baseUrl|"model"|provider|"name"' | head -12 | cut -c1-190
else
  echo "  providers.json NOT FOUND"
fi
echo "== D. 登录 shell 的 proxy =="
bash -lc 'env | grep -iE "^(http|https|all|ftp)_proxy=" | sed "s/=.*/=<set>/"' 2>/dev/null | head -6
echo "== E. 网关连通性（剥代理 = 模拟 loop 内 cline 环境）=="
GW=$(sed -nE 's/.*"baseUrl"[[:space:]]*:[[:space:]]*"([^"]+)".*/\1/p' "$P" 2>/dev/null | head -1)
echo "  baseUrl=[${GW:-<none>}]"
if [ -n "${GW:-}" ]; then
  echo "  curl_no_proxy=$(env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY curl -s -o /dev/null -w '%{http_code}' --max-time 8 "$GW/models" 2>/dev/null)"
  echo "  curl_with_proxy=$(curl -s -o /dev/null -w '%{http_code}' --max-time 8 -x http://172.19.92.25:13128 "$GW/models" 2>/dev/null)"
  HOST=$(echo "$GW" | sed -E 's#https?://([^/:]+).*#\1#')
  echo "  dns=[$(getent hosts "$HOST" 2>/dev/null | head -1 | cut -c1-60)]"
fi
echo "=== DONE 312 | $(date '+%F %T') ==="
```


<!-- RUN_ID: 311 -->
## RUN_ID 311 — **检查 harness agent loop 是否存活；死则拉起 · 2026-12-04 21:5x（用户令）**

> **用户令**：「用 .29 的 ops 中继看一下 harness agent loop 是否在，死了就拉起来」。
> **背景**：harness 最后提交 15:42（`cba10a6`），此后 ~6h 零心跳、`MEMORY_HARNESS` 仍 `WAITING: 0`；21:30 已下发「晚间阶梯提并发」令（`39ad662b45`），**loop 若死则该令无人执行**。
> **写操作范围（只允许一种）**：仅当 `.29` 上**确实没有** `baize_harness_loop.sh` 进程时，用 `setsid` 拉起**一次**；**已存活则只报状态、不动**。不 kill 任何进程、不改文件、不做 git 操作。
> **输出纪律**：≤30 行，只打短字段。

```text
set -u
echo "[0] exec_host=$(hostname) date=$(date '+%F %T')"
[ "$(hostname -I 2>/dev/null | grep -c '10.239.2.29')" -eq 0 ] && { echo "not-.29 skip"; exit 0; }

REPO=/nas_train/app.e0031982/code/super_intelligence_2035
RUN=$REPO/doc/BaiZe-ISEDA2027/run
LOOP=$RUN/baize_harness_loop.sh
L=/tmp/baize_harness_loop.log

echo "== A. 现状（只读）=="
PIDS=$(pgrep -f 'baize_harness_loop\.sh' 2>/dev/null | tr '\n' ' ')
echo "  loop_pids=[$PIDS] count=$(pgrep -fc 'baize_harness_loop\.sh' 2>/dev/null || echo 0)"
for p in $PIDS; do
  echo "    pid=$p ppid=$(ps -o ppid= -p "$p" | tr -d ' ') etime=$(ps -o etime= -p "$p" | tr -d ' ') cwd=$(readlink /proc/"$p"/cwd 2>/dev/null)"
done
echo "  cline=$(ps -eo comm= | grep -cx 'cline') bun=$(ps -eo comm= | grep -cx 'bun')"
ls -l --time-style=+%F_%T "$L" 2>/dev/null | awk '{print "  log_mtime="$6" size="$5}'
echo "  last_wake=[$(grep -aE '\[loop\].*wake up' "$L" 2>/dev/null | tail -1 | cut -c1-70)]"
echo "  last_push=[$(grep -aE '\[push\]' "$L" 2>/dev/null | tail -1 | cut -c1-70)]"
echo "  log_tail=[$(tail -2 "$L" 2>/dev/null | tr '\n' '|' | cut -c1-100)]"
echo "  429_hits=$(grep -ac '429' "$L" 2>/dev/null || echo 0) forbidden=$(grep -ac 'error:.*Forbidden' "$L" 2>/dev/null || echo 0)"
echo "  load=$(cut -d' ' -f1 /proc/loadavg) memavail=$(awk '/MemAvailable/{printf "%dG",$2/1048576}' /proc/meminfo)"
echo "  home_free=$(df -h /home | awk 'NR==2{print $4}') nasdata_free=$(df -h /nasdata | awk 'NR==2{print $4}')"
echo "  repo_head=$(cd "$REPO" 2>/dev/null && git rev-parse --short HEAD 2>/dev/null) head_time=$(cd "$REPO" 2>/dev/null && git log -1 --format=%cd --date=format:%m-%d_%H:%M 2>/dev/null)"

echo "== B. 动作 =="
if [ -n "$PIDS" ]; then
  echo "  VERDICT=ALIVE -> no action"
else
  echo "  VERDICT=DEAD -> restart"
  bash -n "$LOOP" 2>/dev/null && echo "  bash -n OK" || { echo "  ABORT: bash -n FAIL"; echo "=== DONE 311 ==="; exit 9; }
  cd "$RUN" 2>/dev/null || { echo "  ABORT: cd fail"; exit 9; }
  mv -f "$L" "$L.old.$(date +%H%M%S)" 2>/dev/null
  setsid bash -lc "export PATH=/usr/local/bin:/usr/bin:/bin:\$PATH; exec bash $LOOP" > "$L" 2>&1 < /dev/null &
  sleep 25
  echo "  after_pids=[$(pgrep -f 'baize_harness_loop\.sh' 2>/dev/null | tr '\n' ' ')] count=$(pgrep -fc 'baize_harness_loop\.sh' 2>/dev/null || echo 0)"
  ls -l --time-style=+%F_%T "$L" 2>/dev/null | awk '{print "  log_mtime="$6" size="$5}'
  echo "  log_head2=[$(head -2 "$L" 2>/dev/null | tr '\n' '|' | cut -c1-100)]"
  echo "  cline_now=$(ps -eo comm= | grep -cx 'cline')"
fi
echo "=== DONE 311 | $(date '+%F %T') ==="
```


<!-- RUN_ID: 310 -->
## RUN_ID 310 — **A 方案 kill（第 4 次；改为「任意机 → ssh .29」执行，绕开 .29 relay 未消费）· 2026-11-30 19:5x**

> **用户已选 A**：只 kill 卡死的 cline 子进程 `3158838`，保留 loop `299357`。
> **为何重发**：309 下发后 `.12`(19:46:10)、`.17` 都已执行并 skip，但 `.29` 4 分钟未消费（其 relay 有 `Bus error` on `git fetch` 史）。
> **本 RUN 改法**：kill 逻辑写进 `/tmp/ops310_kill.sh`；**在 .29 上直接跑，否则从当前机 `ssh app.e0031982@10.239.2.29 'bash -s'` 跑**（RUN 291 已验证免密可用）。幂等：victim 已不存在则直接退出。
> **输出纪律**：只打布尔/短字段，总输出 < 40 行。**写操作仅限 `kill -9 3158838`**（最多执行一次生效）。

```text
set -u
echo "[0] exec_host=$(hostname) date=$(date '+%F %T')"
B=/tmp/ops310_kill.sh
cat > "$B" <<'EOS'
set -u
LOOPPID=299357; V=3158838; L=/tmp/baize_harness_loop.log; ok=1
echo "  on_host=$(hostname) date=$(date '+%F %T')"
echo "  relay_procs=$(pgrep -fc 'ops_relay\.sh' 2>/dev/null || echo 0)"
kill -0 $V 2>/dev/null || { echo "  victim 已不存在（可能已被前一轮 kill）"; exit 0; }
pp=$(ps -o ppid= -p $V | tr -d ' '); ets=$(ps -o etimes= -p $V | tr -d ' ')
cw=$(readlink /proc/$V/cwd | grep -c 'super_intelligence_2035')
hm=$(tr '\0' '\n' < /proc/$V/cmdline | grep -cx 'glm-5.2')
hc=$(tr '\0' ' ' < /proc/$V/cmdline | grep -c '^cline')
lc=$(tr '\0' ' ' < /proc/$LOOPPID/cmdline 2>/dev/null | grep -c 'baize_harness_loop.sh')
echo "  gate: ppid=$pp etimes=${ets}s cwd_ok=$cw model=$hm is_cline=$hc loop_ok=$lc"
[ "$pp" = "$LOOPPID" ] || ok=0
[ "${ets:-0}" -gt 36000 ] 2>/dev/null || ok=0
[ "$cw" -ge 1 ] || ok=0
[ "$hm" -ge 1 ] || ok=0
[ "$hc" -ge 1 ] || ok=0
[ "$lc" -ge 1 ] || ok=0
echo "  gate_all_pass=$ok"
[ "$ok" -eq 1 ] || { echo "  BLOCKED: 闸门未过，未 kill"; exit 0; }
kill -9 $V; echo "  kill_rc=$?"
sleep 6
kill -0 $V 2>/dev/null && echo "  victim_alive=1 FAIL" || echo "  victim_alive=0 OK"
kill -0 $LOOPPID 2>/dev/null && echo "  loop_alive=1 OK" || echo "  loop_alive=0 FAIL"
sleep 70
echo "  --- cline 进程 ---"
ps -eo pid,ppid,etimes,stat,comm | grep -w cline | grep -v grep | head -4
ls -l --time-style=+%F_%T "$L" 2>/dev/null | awk '{print "  log_mtime="$6" "$7" size="$5}'
echo "  --- 最后 2 条 wake ---"; grep -aE '\[loop\].*wake up' "$L" 2>/dev/null | tail -2 | cut -c1-70
echo "  --- 最后 2 条 push ---"; grep -aE '\[push\]' "$L" 2>/dev/null | tail -2 | cut -c1-70
EOS
if [ "$(hostname -I 2>/dev/null | grep -c '10.239.2.29')" -gt 0 ]; then
  echo "  (local .29)"; bash "$B" 2>&1 | cut -c1-180
else
  echo "  (remote -> .29 via ssh)"
  timeout 200 ssh -o BatchMode=yes -o ConnectTimeout=15 -o StrictHostKeyChecking=no app.e0031982@10.239.2.29 'bash -s' < "$B" 2>&1 | sed 's/^/  .29| /' | cut -c1-190
  echo "  ssh_rc=$?"
fi
echo "=== DONE 310 | $(date '+%F %T') ==="
```

<!-- RUN_ID: 309 -->
## RUN_ID 309 — **A 方案 kill（第 3 次；修正 cwd 闸门：该进程 cwd=仓库根不是 run 目录）· 2026-11-30 19:5x**

> **用户已选 A**：只 kill 卡死的 cline 子进程 `3158838`（etime 34.7h，`-m glm-5.2`，ppid=299357），保留 loop。
> **308 的 BLOCKED 原因**：闸门 `cwd_ok` 期望 `BaiZe-ISEDA2027/run`，实测 cwd=**仓库根** `/nas_train/app.e0031982/code/super_intelligence_2035` ⇒ 闸门拒绝（符合设计，未误杀）。本 RUN 改为接受 `super_intelligence_2035` 前缀。
> **输出纪律**：只打布尔/长度，单行 ≤120 字符，总输出 < 40 行（306 因打印 30KB 任务书被截断 → SIGPIPE 未执行 kill，已修）。
> **写操作仅限**：`kill -9 3158838`。不动 loop、不改文件、不 git 操作。

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
[ "$(hostname -I 2>/dev/null | grep -c '10.239.2.29')" -eq 0 ] && { echo "not-.29 skip"; exit 0; }
LOOPPID=299357; V=3158838; L=/tmp/baize_harness_loop.log; ok=1
kill -0 $V 2>/dev/null || { echo "victim 已不存在，无需 kill"; exit 0; }
pp=$(ps -o ppid= -p $V | tr -d ' '); ets=$(ps -o etimes= -p $V | tr -d ' ')
cw=$(readlink /proc/$V/cwd | grep -c 'super_intelligence_2035')
hm=$(tr '\0' '\n' < /proc/$V/cmdline | grep -cx 'glm-5.2')
hc=$(tr '\0' ' ' < /proc/$V/cmdline | grep -c '^cline')
lc=$(tr '\0' ' ' < /proc/$LOOPPID/cmdline | grep -c 'baize_harness_loop.sh')
echo "gate: ppid=$pp etimes=${ets}s cwd_ok=$cw model_flag=$hm cmd_is_cline=$hc loop_is_harness=$lc"
[ "$pp" = "$LOOPPID" ] || ok=0
[ "${ets:-0}" -gt 36000 ] 2>/dev/null || ok=0
[ "$cw" -ge 1 ] || ok=0
[ "$hm" -ge 1 ] || ok=0
[ "$hc" -ge 1 ] || ok=0
[ "$lc" -ge 1 ] || ok=0
echo "gate_all_pass=$ok"
[ "$ok" -eq 1 ] || { echo "BLOCKED: 闸门未过，未 kill"; exit 0; }
kill -9 $V; echo "kill_rc=$?"
sleep 6
kill -0 $V 2>/dev/null && echo "victim_alive=1 FAIL" || echo "victim_alive=0 OK"
kill -0 $LOOPPID 2>/dev/null && echo "loop_alive=1 OK" || echo "loop_alive=0 FAIL"
echo "== 等 75s 看是否起新一轮 =="
sleep 75
ps -eo pid,ppid,etimes,stat,comm | grep -w cline | grep -v grep | head -4
ls -l --time-style=+%F_%T "$L" 2>/dev/null | awk '{print "log_mtime="$6" "$7" size="$5}'
echo "-- 最后 2 条 wake --"; grep -aE '\[loop\].*wake up' "$L" 2>/dev/null | tail -2 | cut -c1-70
echo "-- 最后 2 条 push --"; grep -aE '\[push\]' "$L" 2>/dev/null | tail -2 | cut -c1-70
echo "=== DONE 309 | $(date '+%F %T') ==="
```

<!-- RUN_ID: 308 -->
## RUN_ID 308 — **重发 A 方案 kill（极简输出，修正 306 的输出爆炸）· 2026-11-30 19:4x**

> **用户已选 A**：只 kill 卡死的 cline 子进程，保留 loop。
> **306 失败原因（已定位）**：`echo "cmdline=$cmd"` 把 cline 的整份 prompt（`BAIZE_HARNESS_TASK.md` ~30KB）写进 stdout，relay 超 20000 字符即停止读取 → 脚本 SIGPIPE 在 kill 段之前退出（307 复核：`3158838` 仍活，etime 124862s）。
> **本 RUN 纪律**：**绝不打印命令行/文件内容**，只打印长度与布尔值；单行 ≤120 字符；总输出 < 40 行。
> **写操作仅限**：`kill -9 <victim>`；不动 loop、不改文件、不做 git 操作。

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
[ "$(hostname -I 2>/dev/null | grep -c '10.239.2.29')" -eq 0 ] && { echo "not-.29 skip"; echo "=== DONE 308 (skip) ==="; exit 0; }
LOOPPID=299357
V=3158838
L=/tmp/baize_harness_loop.log
ok=1
echo "== A. 闸门（只打布尔）=="
kill -0 $V 2>/dev/null && echo "  alive=1" || { echo "  alive=0"; ok=0; }
[ -r /proc/$V/cmdline ] && echo "  cmdline_readable=1" || { echo "  cmdline_readable=0"; ok=0; }
clen=$(tr '\0' '\n' < /proc/$V/cmdline 2>/dev/null | wc -c)
has_cline=$(tr '\0' ' ' < /proc/$V/cmdline 2>/dev/null | grep -c '^cline\| cline')
has_model=$(tr '\0' '\n' < /proc/$V/cmdline 2>/dev/null | grep -cx -- 'glm-5.2')
pp=$(ps -o ppid= -p $V 2>/dev/null | tr -d ' ')
ets=$(ps -o etimes= -p $V 2>/dev/null | tr -d ' ')
cw=$(readlink /proc/$V/cwd 2>/dev/null | grep -c 'BaiZe-ISEDA2027/run')
lc=$(tr '\0' ' ' < /proc/$LOOPPID/cmdline 2>/dev/null | grep -c 'baize_harness_loop.sh')
echo "  cmd_bytes=$clen has_cline=$has_cline has_model_flag=$has_model ppid_ok=$([ "$pp" = "$LOOPPID" ] && echo 1 || echo 0) etimes=${ets}s etimes_ok=$([ "${ets:-0}" -gt 36000 ] && echo 1 || echo 0) cwd_ok=$cw loop_is_harness=$lc"
[ "$has_cline" -ge 1 ] || ok=0
[ "$has_model" -ge 1 ] || ok=0
[ "$pp" = "$LOOPPID" ] || ok=0
[ "${ets:-0}" -gt 36000 ] 2>/dev/null || ok=0
[ "$cw" -ge 1 ] || ok=0
[ "$lc" -ge 1 ] || ok=0
echo "  gate_all_pass=$ok"
if [ "$ok" -ne 1 ]; then
  echo "  === BLOCKED: gate 未全过，未 kill ==="
  ps -eo pid,ppid,etimes,stat,comm | grep -w cline | grep -v grep
  echo "=== DONE 308 (BLOCKED) ==="
  exit 0
fi
echo "== B. kill -9 $V =="
kill -9 $V; echo "  kill_rc=$?"
sleep 6
kill -0 $V 2>/dev/null && echo "  victim_alive=1 ❌" || echo "  victim_alive=0 ✅"
kill -0 $LOOPPID 2>/dev/null && echo "  loop_alive=1 ✅" || echo "  loop_alive=0 ❌"
echo "== C. 等 75s 看 loop 是否起新一轮 =="
sleep 75
kill -0 $LOOPPID 2>/dev/null && echo "  loop_alive_after=1" || echo "  loop_alive_after=0"
echo "  --- 当前 cline 进程（pid/ppid/etimes/stat）---"
ps -eo pid,ppid,etimes,stat,comm | grep -w cline | grep -v grep | head -4
echo "  --- 日志 ---"
ls -l --time-style=+%F_%T "$L" 2>/dev/null | awk '{print "  mtime="$6" "$7" size="$5"}'
echo "  --- 最后 2 条 wake（应出现晚于 09:02:08 的新行）---"
grep -aE '\[loop\].*wake up' "$L" 2>/dev/null | tail -2 | cut -c1-70
echo "  --- 最后 2 条 push 头 ---"
grep -aE '\[push\]' "$L" 2>/dev/null | tail -2 | cut -c1-70
echo "=== DONE 308 | $(date '+%F %T') ==="
```

<!-- RUN_ID: 307 -->
## RUN_ID 307 — **复核 RUN 306 的 kill 是否生效（只读 · 极简输出 · 2026-11-30 19:4x）**

> **只读，不做任何写操作**。背景：306 的 `echo cmdline=$cmd` 把 cline 的整份 prompt（BAIZE_HARNESS_TASK.md）打进了 stdout，触发 relay「输出超长截断到 20000 字符」，导致 kill 段（C/D）看不见。
> **本 RUN 只要四个事实**：① 旧 cline PID 3158838 是否还在；② loop 299357 是否还活；③ 当前 cline 子进程 PID/etime（应为新 PID）；④ 日志里最后 2 条 wake 行 + 日志 mtime。**不打印任何命令行长文本。**

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
if [ "$(hostname -I 2>/dev/null | grep -c '10.239.2.29')" -eq 0 ]; then
  echo "  not-.29 -> skip"; echo "=== DONE 307 (skip) ==="; exit 0
fi
L=/tmp/baize_harness_loop.log
echo "== 1. 旧 victim 3158838 =="
if kill -0 3158838 2>/dev/null; then echo "  STILL_ALIVE etime=$(ps -o etimes= -p 3158838 | tr -d ' ')s"; else echo "  GONE ✅"; fi
echo "== 2. loop 299357 =="
if kill -0 299357 2>/dev/null; then echo "  ALIVE etime=$(ps -o etimes= -p 299357 | tr -d ' ')s stat=$(ps -o stat= -p 299357 | tr -d ' ')"; else echo "  DEAD ❌"; fi
echo "== 3. 当前 cline 进程（只打印 PID/ppid/etimes/stat，不打印 args）=="
ps -eo pid,ppid,etimes,stat,comm | grep -w cline | grep -v grep | head -5
echo "  cline_count=$(pgrep -x cline 2>/dev/null | wc -l)"
echo "== 4. 日志 =="
ls -l --time-style=+%F_%T "$L" 2>/dev/null | awk '{print "  "$6" "$7" "$5"B"}'
echo "  --- 最后 2 条 wake ---"
grep -aE '\[loop\].*wake up' "$L" 2>/dev/null | tail -2 | cut -c1-80
echo "  --- 最后 3 条 push 头 ---"
grep -aE '\[push\]' "$L" 2>/dev/null | tail -3 | cut -c1-80
echo "  --- 日志最后 3 行（压平）---"
tail -n 3 "$L" 2>/dev/null | tr -d '\033' | cut -c1-120
echo "  last_push_stamp=$(cat /tmp/baize_harness_last_push 2>/dev/null || echo none)"
echo "=== DONE 307 | $(date '+%F %T') ==="
```

<!-- RUN_ID: 306 -->
## RUN_ID 306 — **harness loop 解卡（A 方案：只 kill 卡死的 cline 子进程 3158838）· 2026-11-30 19:4x · 用户令「选 A」**

> **用户选择 = A（最小动作）**：只 kill 卡死的那一个 cline 子进程，**保留 loop 进程 299357**，让它自己进入下一轮；**不改名 `_run2` / 不跑 eval / 不起 r3**（这三步留给 harness agent 按 TASK 推进）。
> **写操作仅限**：`kill -9 <cline_pid>`。不动 loop、不删文件、**不做任何 git 操作**（`.29` 的 git 有 Bus error 史）。
> **安全闸（任一不过即 BLOCKED、不 kill）**：cmdline 含 `cline` + `glm-5.2`；ppid == 299357；etimes > 36000s；cwd 在 `BaiZe-ISEDA2027/run`；且 299357 确实是 `baize_harness_loop.sh`。
> **kill 后验证**：子进程消失 / loop 仍活 / 日志出现晚于 `2026-11-29 09:02:08` 的新 wake 行 / cline 计数回落。

```bash
set -u
echo "[0] exec_host=$(hostname) date=$(date '+%F %T') who=$(whoami)"
LOOPPID=299357
VICTIM=3158838
RUN=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
L=/tmp/baize_harness_loop.log

if [ "$(hostname -I 2>/dev/null | grep -c '10.239.2.29')" -eq 0 ]; then
  echo "  host=$(hostname) 不是 .29 → 本轮不 kill（避免重复/误杀），只记本机 relay 状态"
  echo "  relay_count=$(pgrep -fc 'ops_relay\.sh' 2>/dev/null || echo 0)"
  echo "=== DONE 306 (skip on non-.29) | $(date '+%F %T') ==="
  exit 0
fi

echo "== A. kill 前状态快照 =="
ps -o pid,ppid,etime,stat,pcpu,rss,args -p $LOOPPID 2>/dev/null | cut -c1-170
ps -o pid,ppid,etime,stat,pcpu,rss,args -p $VICTIM 2>/dev/null | cut -c1-200

echo "== B. 安全闸 =="
ok=1
if ! kill -0 $VICTIM 2>/dev/null; then echo "  [1] victim 已不存在 → 无需 kill"; ok=0; fi
cmd=$(tr '\0' ' ' < /proc/$VICTIM/cmdline 2>/dev/null || echo "")
ppid=$(ps -o ppid= -p $VICTIM 2>/dev/null | tr -d ' ')
ets=$(ps -o etimes= -p $VICTIM 2>/dev/null | tr -d ' ')
cwd=$(readlink /proc/$VICTIM/cwd 2>/dev/null || echo "")
lcmd=$(tr '\0' ' ' < /proc/$LOOPPID/cmdline 2>/dev/null || echo "")
echo "  cmdline=$cmd"
echo "  ppid=$ppid (期望 $LOOPPID)  etimes=${ets}s (期望 >36000)  cwd=$cwd"
echo "  loop_cmdline=$lcmd"
case "$cmd" in *cline*) echo "  [2] cmdline 含 cline OK";; *) echo "  [2] FAIL 不含 cline"; ok=0;; esac
case "$cmd" in *glm-5.2*) echo "  [3] cmdline 含 glm-5.2 OK";; *) echo "  [3] FAIL 模型不是 glm-5.2"; ok=0;; esac
case "$lcmd" in *baize_harness_loop.sh*) echo "  [4] $LOOPPID 确实是 harness loop OK";; *) echo "  [4] FAIL $LOOPPID 不是 harness loop"; ok=0;; esac
[ "$ppid" = "$LOOPPID" ] && echo "  [5] ppid 匹配 OK" || { echo "  [5] FAIL ppid=$ppid != $LOOPPID"; ok=0; }
[ "${ets:-0}" -gt 36000 ] 2>/dev/null && echo "  [6] etimes=${ets}s >10h OK" || { echo "  [6] FAIL etimes=${ets}s 太短"; ok=0; }
case "$cwd" in *BaiZe-ISEDA2027/run*) echo "  [7] cwd 在 run 目录 OK";; *) echo "  [7] FAIL cwd=$cwd"; ok=0;; esac
if [ "$ok" -ne 1 ]; then
  echo "  === BLOCKED：安全闸未全过，未做任何 kill ==="
  echo "  当前 cline 进程列表："; pgrep -af 'cline ' 2>/dev/null | cut -c1-160
  echo "=== DONE 306 (BLOCKED) | $(date '+%F %T') ==="
  exit 0
fi

echo "== C. 执行 kill -9 $VICTIM（只杀这一个，不碰 loop）=="
kill -9 $VICTIM 2>/dev/null; echo "  kill_rc=$?"
sleep 5
echo "  victim_alive=$(kill -0 $VICTIM 2>/dev/null && echo YES || echo NO)"
echo "  loop_alive=$(kill -0 $LOOPPID 2>/dev/null && echo YES || echo NO)"
echo "  cline_count_after_kill=$(pgrep -fc 'cline ' 2>/dev/null || echo 0)"

echo "== D. 观察 loop 是否进入下一轮（90s）=="
sleep 90
echo "  --- loop 进程 ---"
ps -o pid,ppid,etime,stat,args -p $LOOPPID 2>/dev/null | cut -c1-170
echo "  --- 当前 cline 进程（若已拉起新一轮，PID 应不同于 $VICTIM）---"
pgrep -af 'cline ' 2>/dev/null | cut -c1-170 | head -4
echo "  cline_count=$(pgrep -fc 'cline ' 2>/dev/null || echo 0)"
echo "  --- 日志 mtime 与尾部 ---"
ls -l --time-style=+%F_%T "$L" 2>/dev/null
tail -n 12 "$L" 2>/dev/null | cut -c1-180
echo "  --- 最近的 wake 行（期望出现晚于 2026-11-29 09:02:08）---"
grep -E '\[loop\].*wake up' "$L" 2>/dev/null | tail -3
echo "  --- 最近 push 记录 ---"
grep -E '\[push\]' "$L" 2>/dev/null | tail -3
if [ -f /tmp/baize_harness_last_push ]; then ts=$(cat /tmp/baize_harness_last_push); echo "  last_push=$(date -d @$ts '+%F %T' 2>/dev/null) age_min=$(( ($(date +%s)-ts)/60 ))"; fi
echo
echo "（只 kill 了卡死 cline；未动 loop / 未改名 / 未 eval / 未做 git 操作）"
echo "=== DONE 306 | $(date '+%F %T') ==="
```

<!-- RUN_ID: 305 -->
## RUN_ID 305 — **harness agent loop 静默诊断（只读 · 2026-11-30 19:2x · 用户令「请 .29 的 ops 中继看看 harness agent loop 怎么了」）**

> **只读**：不 kill / 不重启 / 不改配置 / 不删文件 / 不动别线进程（仅写一个 /tmp 临时脚本）。
> **背景**：harness 线最后一次提交 `cb1f10f001` @ **2026-11-29 08:58:50**，此后 ~34h 无提交、无心跳；`MEMORY_HARNESS.md` 顶部停在「run2 predict 808/4000 (20.2%) @ 08:52」；run2 eval / run3 / 3-run 汇总仍为占位（`harness_3run_summary.json` 的 `n_runs_for_std=1`）。
> **本 RUN 回答四问**：① `.29` 上 `baize_harness_loop.sh` 还活着吗（PID/ppid/etime/cwd）？② 若死/空转，死因是什么（命令缺失 / 负载门 / push 失败 / index.lock / NFS D-state / OOM）？③ run2 predict 还在跑吗（8 路 run2 predictions 计数、predict 进程、gw_proxy 9090-9092）？④ 共享仓库是否卡住导致 harness push 失效（HEAD / dirty / ahead-behind / index.lock）？
> **另**：每台机顺带自证 relay 存活与游标，用于判断是否只有 `.17` 的 relay 在干活。

```bash
set -u
echo "[0] exec_host=$(hostname) ip=$(hostname -I 2>/dev/null | tr ' ' '/') date=$(date '+%F %T') who=$(whoami)"
RUN=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
R=$RUN/ops
echo
echo "== A. 本机 relay 自证 + 游标 =="
ps -eo pid,ppid,etime,stat,args | grep -E '[o]ps_relay\.sh' | cut -c1-160
echo "  relay_count=$(pgrep -fc 'ops_relay\.sh' 2>/dev/null || echo 0)"
for f in /tmp/baize_ops_relay*.log; do [ -f "$f" ] && { echo "  --- $f [$(stat -c '%y %sB' "$f")]"; tail -n 5 "$f" | cut -c1-180; }; done
for f in .last_run_id .last_run_id.12 .last_run_id.17; do [ -f "$R/$f" ] && echo "  $f=$(cat "$R/$f") mtime=$(stat -c %y "$R/$f" | cut -c1-19)"; done
grep -o 'RUN_ID: [0-9]*' "$R/inbox.md" 2>/dev/null | head -2
grep -E '^## RUN_ID ' "$R/outbox.md" 2>/dev/null | head -3
test -w "$R/outbox.md" && echo "  outbox WRITABLE" || echo "  outbox NOT_WRITABLE"
echo
echo "== B. 共享树 harness 证据（三机同 NFS，任意机可跑）=="
echo "  --- loop 脚本 mtime / 语法 / 关键配置 ---"
ls -l --time-style=+%F_%T "$RUN/baize_harness_loop.sh" 2>/dev/null
bash -n "$RUN/baize_harness_loop.sh" 2>/dev/null && echo "  bash -n OK" || echo "  bash -n FAIL"
grep -n 'HARNESS_LOAD_MAX\|MODEL=\|cline ' "$RUN/baize_harness_loop.sh" 2>/dev/null | head -8 | cut -c1-170
echo "  --- MEMORY/TASK mtime + WAITING ---"
ls -l --time-style=+%F_%T "$RUN/MEMORY_HARNESS.md" "$RUN/BAIZE_HARNESS_TASK.md" 2>/dev/null
grep -n '^WAITING' "$RUN/MEMORY_HARNESS.md" 2>/dev/null | head -2
echo "  --- run1/run2/run3 predictions 计数（run1 期望 8x500 / run2 看断点）---"
S=$RUN/harness/swebench_verified_full
for d in predictions_doubao_pro_run1 predictions_doubao_pro_run2 predictions_doubao_pro_run3 predictions_doubao_pro; do
  if [ -d "$S/$d" ]; then
    echo "  [$d] total=$(ls -1 "$S/$d" 2>/dev/null | wc -l)"
    for h in cline-patched codex opencode claude-code hermes pi deepseek-harness zhulong; do
      echo "    $h=$(ls -1 "$S/$d" 2>/dev/null | grep -c -- "$h")"
    done
  else
    echo "  [$d] MISSING"
  fi
done
echo "  --- predict progress / 日志 / eval JSON ---"
ls -l --time-style=+%F_%T "$RUN"/harness/reports/progress_doubao_pro_*.json 2>/dev/null | head -12
for f in "$RUN"/harness/logs_doubao_pro/*_doubao_pro.log; do [ -f "$f" ] && echo "  $(stat -c '%y %sB' "$f") $(basename "$f")"; done
ls -l --time-style=+%F_%T "$S"/reports/eval_doubao_pro_*.json 2>/dev/null | head -12
ls -l --time-style=+%F_%T "$S"/eval_doubao_pro_*.json 2>/dev/null | head -12
echo "  --- 本线 48h 内改动 TOP10 ---"
find "$RUN" -maxdepth 2 -type f -mmin -2880 -printf '%TY-%Tm-%Td_%TH:%TM %p\n' 2>/dev/null | sort -r | head -10
echo
echo "== C. 共享仓库状态（判断 harness push 是否被卡）=="
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null && {
  git log -1 --format='  HEAD %h %ad %s' --date=iso
  echo "  dirty=$(git status --porcelain | wc -l) ahead_behind=$(git rev-list --left-right --count HEAD...origin/main 2>/dev/null)"
  ls -l --time-style=+%F_%T .git/index.lock .git/gc.log 2>/dev/null || echo "  no index.lock / gc.log"
  echo "  DSTATE_procs=$(ps -eo stat= | cut -c1 | grep -c D)"
}
echo
echo "== D. .29 专属探测（loop 进程 / 日志 / 资源 / run2 predict 活口）=="
BODY=/tmp/ops305_29body.sh
cat > "$BODY" <<'EOS'
set -u
R=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
L=/tmp/baize_harness_loop.log
echo "  host=$(hostname) date=$(date '+%F %T')"
pids=$(pgrep -f 'baize_harness_loop.sh' 2>/dev/null | tr '\n' ' ')
echo "  loop_pids=[$pids] count=$(pgrep -fc 'baize_harness_loop.sh' 2>/dev/null || echo 0)"
for p in $pids; do echo "    pid=$p ppid=$(ps -o ppid= -p $p 2>/dev/null | tr -d ' ') etime=$(ps -o etime= -p $p 2>/dev/null) stat=$(ps -o stat= -p $p 2>/dev/null) cwd=$(readlink /proc/$p/cwd 2>/dev/null)"; done
echo "  cline_procs=$(pgrep -fc 'cline ' 2>/dev/null || echo 0)"
pgrep -af 'cline ' 2>/dev/null | cut -c1-160 | head -5
ls -l --time-style=+%F_%T /tmp/baize_harness_loop.log* 2>/dev/null
echo "  --- loop log tail 30 ---"
tail -n 30 "$L" 2>/dev/null | cut -c1-190
echo "  --- 关键计数 ---"
for pat in 'wake up' 'invoking cline' 'cline returned' '无可用 LLM 候选' 'command not found' 'SKIP cline' 'push OK' 'push FAILED' 'rejected' 'load'; do echo "   [$pat]=$(grep -c -- "$pat" "$L" 2>/dev/null || echo 0)"; done
echo "  --- 最近 5 wake ---"; grep -E 'wake up' "$L" 2>/dev/null | tail -5 | cut -c1-150
echo "  --- 最近 6 push ---"; grep -E '\[push\]' "$L" 2>/dev/null | tail -6 | cut -c1-150
if [ -f /tmp/baize_harness_last_push ]; then ts=$(cat /tmp/baize_harness_last_push); echo "  last_push=$(date -d @$ts '+%F %T' 2>/dev/null) age_min=$(( ($(date +%s)-ts)/60 ))"; else echo "  no last_push stamp"; fi
echo "  --- 报错抽样（末 10 条）---"
grep -iE 'error|fail|fatal|not found|killed|oom|no space|permission' "$L" 2>/dev/null | tail -10 | cut -c1-180
echo "  --- 资源 ---"; cat /proc/loadavg; echo "  nproc=$(nproc)"; free -g | awk '/Mem:/{print "  mem_used="$3"G/"$2"G avail="$7"G"}'
df -h / /nas_train 2>/dev/null | tail -3
echo "  --- run2 predict 活口 ---"
pgrep -af 'run_verified_full|launch_doubao_7way|run_single' 2>/dev/null | cut -c1-160 | head -10
echo "  predict_proc_count=$(pgrep -fc 'run_verified_full|launch_doubao_7way' 2>/dev/null || echo 0)"
pgrep -af 'gw_proxy' 2>/dev/null | cut -c1-140 | head -5
for p in 9090 9091 9092; do timeout 5 bash -c "cat < /dev/null > /dev/tcp/127.0.0.1/$p" 2>/dev/null && echo "  gw_proxy:$p OPEN" || echo "  gw_proxy:$p CLOSED"; done
echo "  --- loop 自动拉起机制 ---"
crontab -l 2>/dev/null | grep -iE 'harness|ops_relay' | head -6
systemctl --user list-units --type=service 2>/dev/null | grep -i harness | head -4
echo "  === 29BODY DONE ==="
EOS
IP29=$(hostname -I 2>/dev/null | grep -c '10.239.2.29')
if [ "$IP29" -gt 0 ]; then
  echo "  (local on .29)"; bash "$BODY" 2>&1 | cut -c1-200
else
  timeout 150 ssh -o BatchMode=yes -o ConnectTimeout=15 -o StrictHostKeyChecking=no app.e0031982@10.239.2.29 'bash -s' < "$BODY" 2>&1 | sed 's/^/  .29| /' | cut -c1-210
  echo "  .29_ssh_rc=$?"
fi
echo
echo "（只读：未 kill / 未重启 / 未改配置；仅写 /tmp/ops305_29body.sh）"
echo "=== DONE 305 | $(date '+%F %T') ==="
```

<!-- RUN_ID: 304 -->
## RUN_ID 304 — **中继自检：relay 是否活着 / 303 是否被吃掉（只读 · 1 秒 · 2026-11-29 07:2x）**

> 只读：不 kill / 不重启 / 不改任何文件。
> 目的：303（`.29`+`.12` 内存采样）下发 ~25 分钟后 outbox 仍无记录、三台游标未推进 ⇒ 先判定 relay 进程是否存活。
> **本 RUN 会先于 303 执行**（RUN_ID 大的在前）。若 304 都没回流 ⇒ relay 已死，需人工在 `.17` 重启。

```bash
echo "[0] host=$(hostname) date=$(date '+%F %T')"
echo "=== [1] relay 进程 ==="
ps -eo pid,ppid,etime,stat,args | grep -E '[o]ps_relay\.sh' | cut -c1-200
echo "relay_count=$(pgrep -fc 'ops_relay\.sh' 2>/dev/null || echo 0)"
echo "=== [2] relay 日志 ==="
ls -l --time-style=+%F_%T /tmp/baize_ops_relay_*.log 2>/dev/null
for f in /tmp/baize_ops_relay_*.log; do
  [ -f "$f" ] || continue
  echo "## $f"
  tail -n 8 "$f" | cut -c1-200
done
echo "=== [3] 游标文件 ==="
R=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/ops
for f in .last_run_id .last_run_id.12 .last_run_id.17; do
  [ -f "$R/$f" ] && echo "$f=$(cat "$R/$f")  mtime=$(stat -c %y "$R/$f" 2>/dev/null | cut -c1-19)"
done
echo "=== [4] inbox 顶部 RUN_ID ==="
grep -o 'RUN_ID: [0-9]*' "$R/inbox.md" 2>/dev/null | head -3
echo "=== [5] outbox 最近 3 条记录头 ==="
grep -E '^## RUN_ID ' "$R/outbox.md" 2>/dev/null | head -3
echo "=== [6] 目录可写性（中继必须能写 outbox）==="
test -w "$R/outbox.md" && echo "outbox.md WRITABLE" || echo "outbox.md NOT_WRITABLE"
echo "=== DONE 304 | $(date '+%F %T') ==="
```
<!-- RUN_ID: 303 -->
## RUN_ID 303 — **`.29` + `.12` 双节点内存快照 + 5s×60 粒度采样（只读 · 2026-11-29 07:2x）**

> 只读：不 kill / 不重启 / 不改训练 / 不改任何文件（只写 /tmp 下的采样文件）。
> 背景：S2 训练在两节点各 8 卡上运行，论文内存曲线需要**双节点**同口径数据；现有记录多为单点（只记 MemAvailable/Swap），AnonPages 的 5s 级 CSV 只抓到过一次（2026-11-28 晚）。本 RUN 在同一台机器上**同时**采集 `.29` 与 `.12`（ssh 免密），先落盘 CSV 再 tail，避免 ssh 超时导致无数据。

```bash
echo "[0] host=$(hostname) date=$(date '+%F %T')"
TS=$(date '+%Y%m%d_%H%M%S'); OUT=/tmp/mem_303_$TS.log
echo "OUT=$OUT" | tee -a $OUT
# 说明：粒度采样统一走下面 [3] 的 python 段（唯一实现 + 唯一表头，避免两套 CSV 列序冲突）

echo "=== [1] 双节点一次性全量快照（/proc/meminfo 关键项 + swap + vmstat + cgroup + 最高 RSS 进程）==="
for target in "29:ssh -o BatchMode=yes -o ConnectTimeout=5 10.239.2.29" "12:ssh -o BatchMode=yes -o ConnectTimeout=5 10.239.2.12"; do
  N=${target%%:*}; C=${target#*:}
  echo "----- node .$N -----" | tee -a $OUT
  $C "echo host=\$(hostname) date=\$(date '+%F %T') cpu_cores=\$(nproc)";
  $C "grep -E '^(MemTotal|MemFree|MemAvailable|AnonPages|Cached|Shmem|SReclaimable|Slab|SwapTotal|SwapFree|SwapCached|Committed_AS|Dirty|Writeback|PageTables|Mapped|Unevictable):' /proc/meminfo" | tee -a $OUT
  $C "echo '--- free -g ---'; free -g" | tee -a $OUT
  $C "echo '--- vmstat 1 5 ---'; vmstat 1 5" | tee -a $OUT
  $C "echo '--- swappiness/overcommit ---'; cat /proc/sys/vm/swappiness /proc/sys/vm/overcommit_memory 2>/dev/null" | tee -a $OUT
  $C "echo '--- cgroup v2 limits ---'; for f in /sys/fs/cgroup/memory.max /sys/fs/cgroup/memory.current /sys/fs/cgroup/memory.events /sys/fs/cgroup/memory.swap.max /sys/fs/cgroup/memory.swap.current; do [ -r \$f ] && echo \"\$f=\$(cat \$f 2>/dev/null)\"; done" | tee -a $OUT
  $C "echo '--- top10 RSS ---'; ps -eo pid,user,rss,pcpu,etime,comm --sort=-rss | head -11" | tee -a $OUT
  $C "echo '--- top RSS 明细(args) ---'; ps -eo pid,user,rss,args --sort=-rss | head -6 | cut -c1-180" | tee -a $OUT
  $C "echo '--- GPU ---'; nvidia-smi --query-gpu=index,utilization.gpu,memory.used,memory.total --format=csv,noheader 2>/dev/null" | tee -a $OUT
  $C "echo '--- 训练进程 ---'; ps -eo pid,etime,args | grep -E '[p]retrain_launcher|[t]orchrun' | cut -c1-160 | head -4" | tee -a $OUT
  $C "echo '--- dmesg OOM(最后5条) ---'; dmesg -T 2>/dev/null | grep -iE 'out of memory|oom-kill|killed process' | tail -5" | tee -a $OUT
done

echo "=== [2] 落盘既有 5s 监控 CSV（若存在）==="
for target in "29:ssh -o BatchMode=yes -o ConnectTimeout=5 10.239.2.29" "12:ssh -o BatchMode=yes -o ConnectTimeout=5 10.239.2.12"; do
  N=${target%%:*}; C=${target#*:}
  echo "----- node .$N -----" | tee -a $OUT
  $C "ls -l --time-style=+%F_%T /tmp/s2_mem_monitor* 2>/dev/null" | tee -a $OUT
  $C "for f in /tmp/s2_mem_monitor.csv /tmp/s2_mem_monitor_29.csv /tmp/s2_mem_monitor_12.csv; do [ -f \$f ] && { echo \"## \$f lines=\$(wc -l < \$f)\"; head -1 \$f; tail -5 \$f; }; done" | tee -a $OUT
done

echo "=== [3] 双节点 5s x 60 = 5 分钟粒度采样（单列 CSV，落 /tmp 不占仓库）==="
python3 - <<'PY' 2>&1 | tee -a $OUT
import subprocess, time, csv, os, datetime
NODES={'29':'ssh -o BatchMode=yes -o ConnectTimeout=5 10.239.2.29','12':'ssh -o BatchMode=yes -o ConnectTimeout=5 10.239.2.12'}
KEYS=['MemTotal','MemFree','MemAvailable','AnonPages','Cached','Shmem','SReclaimable','SwapTotal','SwapFree','Committed_AS','Dirty','Writeback']
awk=("awk '"+" ".join("/^%s:/{v[%d]=$2}"%(k,i) for i,k in enumerate(KEYS))+
     "END{for(i=0;i<%d;i++) printf \"%%.0f,\", v[i]; print \"\"}' /proc/meminfo"%len(KEYS))
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
paths={n:'/tmp/mem_303_%s_%s.csv'%(ts,n) for n in NODES}
for n in NODES:
    with open(paths[n],'w',newline='') as f:
        csv.writer(f).writerow(['ts','node']+[k+'_GB' for k in KEYS]+['r','b','si','so','cs','load1'])
print('csv:', paths)
VM="vmstat 1 2 | tail -1 | tr -s ' ' | cut -d' ' -f2- | cut -d' ' -f1,2,7,8,12"
def run(pre, cmd):
    # cmd 是「一条待整串传给远端 shell 的命令」；有 pre 时用双引号包一层，无 pre 时直接裸跑
    # 注意：外层不要再用单引号包整串（/bin/sh 会把 awk 程序里的 ( ) 当语法错误）
    sh = (pre + ' "' + cmd.replace('"', '\\"') + '"') if pre else cmd
    return subprocess.run(sh, shell=True, capture_output=True, text=True, timeout=15)
for i in range(60):
    for n,pre in NODES.items():
        t=datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S')
        try:
            mi=run(pre, awk).stdout.strip().strip(',').split(',')
            vm=run(pre, VM).stdout.split()
            la=run(pre, "cat /proc/loadavg | cut -d' ' -f1").stdout.strip()
            vals=[round(float(x)/1048576,1) for x in mi[:len(KEYS)]]
            with open(paths[n],'a',newline='') as f:
                csv.writer(f).writerow([t,n]+vals+vm[:5]+[la])
        except Exception as e:
            with open(paths[n],'a',newline='') as f:
                csv.writer(f).writerow([t,n,'ERR:'+type(e).__name__+':'+str(e)[:60]])
    time.sleep(5)
for n,p in paths.items():
    print('##',p,'lines=',sum(1 for _ in open(p)))
    for line in list(open(p))[-3:]: print(line.rstrip())
PY

echo "=== [4] 采样文件摘要（供人工/后续 fetch）==="
ls -l /tmp/mem_303_*.csv /tmp/mem_303_*.log 2>/dev/null
echo "=== DONE 303 | $(date '+%F %T') ==="
```
<!-- RUN_ID: 302 -->
## RUN_ID 302 — **S2 训练健康细查（只读 · 2026-11-28 12:0x）**

```bash
echo "[0] host=$(hostname) date=$(date '+%F %T')"
W=/tmp/baize_s1_baize2b_worker.log
ls -l --time-style=+%F_%T "$W" /tmp/baize_s1_baize2b_master.log 2>/dev/null
echo "--- worker tail 12 ---"
tail -n 12 "$W" 2>/dev/null | cut -c1-220
echo "--- 最近 5 条 iter ---"
grep -E 'iteration[ =]|iter[ =]' "$W" 2>/dev/null | tail -5 | cut -c1-220
echo "--- nan_hits=$(grep -ci 'nan' "$W" 2>/dev/null || echo 0)  skip_hits=$(grep -ci 'skip' "$W" 2>/dev/null || echo 0)  blend_switch_hits=$(grep -ci 'blend.hot.switch' "$W" 2>/dev/null || echo 0) ---"
echo "=== DONE 302 | $(date '+%F %T') ==="
```
<!-- RUN_ID: 301 -->
## RUN_ID 301 — **S2 是否已启动 + pretrain 是否读到 data 通报（只读 · 2026-11-28 12:0x）**

> 只读：不 kill / 不重启 / 不改文件。

```bash
echo "[0] exec_host=$(hostname) date=$(date '+%F %T')"
RUN=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
echo "== A. 训练进程 =="
ps -eo pid,etime,args | grep -E '[t]rain\.sh|[p]retrain_gpt|[t]orchrun' | cut -c1-150 | head -6
echo "== B. GPU =="
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -8
echo "== C. pretrain loop / cline =="
ps -eo pid,ppid,etime,pcpu,args | grep -E '[b]aize_pretrain_loop|[c]line.*cline_pretrain' | cut -c1-150
echo "== D. loop 日志 =="
ls -l --time-style=+%F_%T /tmp/baize_pretrain_loop.log 2>/dev/null
tail -n 8 /tmp/baize_pretrain_loop.log 2>/dev/null | cut -c1-200
echo "== E. MEMORY 顶部（是否已读到 data 通报）=="
head -n 3 "$RUN/MEMORY_PRETRAIN_2B.md" 2>/dev/null
ls -l --time-style=+%F_%T "$RUN/MEMORY_PRETRAIN_2B.md" 2>/dev/null
echo "== F. S2 启动日志 =="
ls -l --time-style=+%F_%T /tmp/baize_s2_launch.log 2>/dev/null
tail -n 8 /tmp/baize_s2_launch.log 2>/dev/null | cut -c1-200
echo "== G. ckpt =="
cat /nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/checkpoints/latest_checkpointed_iteration.txt 2>/dev/null
echo "（只读：未 kill / 未重启 / 未改任何文件）"
echo "=== DONE 301 | $(date '+%F %T') ==="
```
<!-- RUN_ID: 300 -->
## RUN_ID 300 — **pretrain 线为何没执行 S2（只读 · 2026-11-28 11:1x · 用户令「查看进展」）**

> 只读：不 kill / 不重启 / 不改文件。核实 pretrain agent 是否卡死、loop 是否还在唤醒。

```bash
echo "[0] exec_host=$(hostname) date=$(date '+%F %T')"
RUN=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
echo "== A. pretrain loop / cline 进程树 =="
ps -eo pid,ppid,stat,etime,pcpu,args | grep -E '[b]aize_pretrain_loop|[b]aize_s2_switch|[s]2_switch_executor' | cut -c1-170
P=$(pgrep -f 'cline.*cline_pretrain' | head -1)
echo "  pretrain_cline_pid=$P"
if [ -n "$P" ]; then
  echo "  ppid=$(ps -o ppid= -p $P) etime=$(ps -o etime= -p $P) stat=$(ps -o stat= -p $P) cpu=$(ps -o pcpu= -p $P) wchan=$(cat /proc/$P/wchan 2>/dev/null)"
  echo "  parent_chain:"; ps -o pid,ppid,args -p $(ps -o ppid= -p $P | tr -d ' ') 2>/dev/null | cut -c1-160
fi
echo
echo "== B. pretrain loop 日志（尾 30 行）=="
ls -l --time-style=+%F_%T /tmp/baize_pretrain_loop.log 2>/dev/null
tail -n 30 /tmp/baize_pretrain_loop.log 2>/dev/null | cut -c1-200
echo
echo "== C. 关键计数 =="
L=/tmp/baize_pretrain_loop.log
for pat in 'wake up' 'invoking cline' 'cline returned' '无可用 LLM 候选' 'llm_pick' 'S2' 'torchrun' 'E2BIG' 'Argument list too long'; do
  echo "  [$pat] = $(grep -c -- "$pat" "$L" 2>/dev/null || echo 0)"
done
echo
echo "== D. 最近 6 条非空日志 =="
grep -v '^$' "$L" 2>/dev/null | tail -6 | cut -c1-200
echo
echo "== E. 关键文件 mtime / WAITING =="
ls -l --time-style=+%F_%T "$RUN/MEMORY_PRETRAIN_2B.md" "$RUN/BAIZE_PRETRAIN_2B_TASK.md" 2>/dev/null
grep -n '^WAITING' "$RUN/MEMORY_PRETRAIN_2B.md" 2>/dev/null || echo '  WAITING 行缺失'
echo
echo "== F. S2 executor / launch 日志 =="
ls -l --time-style=+%F_%T /tmp/s2_switch_execution.log /tmp/baize_s2_launch.log /tmp/baize_s2_switch_train.log 2>/dev/null
tail -n 6 /tmp/s2_switch_execution.log 2>/dev/null | cut -c1-200
echo
echo "== G. GPU =="
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -8
echo "（只读：未 kill / 未重启 / 未改任何文件）"
echo "=== DONE 300 | $(date '+%F %T') ==="
```
<!-- RUN_ID: 299 -->
## RUN_ID 299 — **全线只读体检：pretrain S2 / harness / posttrain / zhulong（2026-11-28 11:1x · 用户令「查看进展」）**

> 只读：不 kill / 不重启 / 不改文件。重点核实 **S2 是否真的起来了**（data 已 4 轮报告「等 pretrain 启动 S2」）。

```bash
echo "[0] exec_host=$(hostname) date=$(date '+%F %T')"
RUN=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
GIT=/nas_train/app.e0031982/code/super_intelligence_2035
echo "== A. pretrain S2 =="
ps -eo pid,ppid,etime,args | grep -E '[t]rain\.sh|[p]retrain_gpt|[t]orchrun' | cut -c1-160 | head -8
ls -l --time-style=+%F_%T /tmp/baize_s2_launch.log /tmp/baize_s1_baize2b_worker.log 2>/dev/null
echo "  --- s2_launch tail ---"; tail -n 12 /tmp/baize_s2_launch.log 2>/dev/null | cut -c1-200
echo "  --- worker tail ---"; tail -n 4 /tmp/baize_s1_baize2b_worker.log 2>/dev/null | cut -c1-200
echo "  blend_hot_switch_hits=$(grep -c 'blend.hot.switch' /tmp/baize_s1_baize2b_worker.log 2>/dev/null || echo 0)"
echo "  latest_ckpt=$(cat /nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/checkpoints/latest_checkpointed_iteration.txt 2>/dev/null)"
nvidia-smi --query-gpu=index,utilization.gpu,memory.used,temperature.gpu --format=csv,noheader 2>/dev/null | head -8
echo
echo "== B. harness =="
ps -eo pid,ppid,etime,args | grep '[b]aize_harness_loop' | cut -c1-140
ps -eo pid,ppid,etime,args | grep '[c]line ' | grep 'glm-5.2' | cut -c1-160
tail -n 8 /tmp/baize_harness_loop.log 2>/dev/null | cut -c1-200
ls -l --time-style=+%F_%T "$RUN/MEMORY_HARNESS.md"
echo
echo "== C. posttrain A5 =="
curl -s -m 3 -o /dev/null -w "  8097=%{http_code}\n" http://127.0.0.1:8097/v1/models 2>/dev/null || echo "  8097 DOWN"
curl -s -m 3 -o /dev/null -w "  tunnel3333=%{http_code}\n" http://127.0.0.1:3333 2>/dev/null || echo "  tunnel3333 DOWN"
ps -eo pid,etime,args | grep -E '[5]run_eval|[r]un_cline_script|[b]aize_posttrain' | cut -c1-140 | head -6
echo
echo "== D. zhulong thermo =="
ps -eo pid,etime,args | grep -E '[r]un_batch.sh|[r]un_one.sh' | cut -c1-140 | head -5
echo
echo "== E. git =="
cd "$GIT" && git log -1 --format='  HEAD %h %ad %s' --date=iso
echo "  dirty=$(git status --porcelain | wc -l) ahead_behind=$(git rev-list --left-right --count HEAD...origin/main 2>/dev/null)"
echo "（只读：未 kill / 未重启 / 未改任何文件）"
echo "=== DONE 299 | $(date '+%F %T') ==="
```
<!-- RUN_ID: 298 -->
## RUN_ID 298 — **修复 harness agent loop：按 PID 重启 + 四证验收（2026-11-28 10:0x · 用户令）**

> **用户令**：「继续用 ops 中继修复 harness agent loop」
> **诊断依据**：RUN_ID 297 实测 = loop 进程活着但 4/4 唤醒都 `llm_pick: command not found` → 跳过 cline；脚本修复提交 `c7e07549ea` 在 09:15，但 loop 是 08:56 启动（bash 启动时已解析旧 while 体），且 RUN_ID 296 的重启块实际未执行（.last_run_id 已 296）。
> **写操作仅限**：kill 本线 loop / 重启 .29 loop / 删 stale `.git/index.lock` + `.git/gc.log`。**不清 208 个脏文件、不动别线进程**。
> **单实例**：只在 .29 起 loop；.12 保持停止，避免两个 agent 同时写同一份 MEMORY_HARNESS.md。

```bash
echo "[0] exec_host=$(hostname) date=$(date '+%F %T') who=$(whoami)"
RUN=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
LOOP=$RUN/baize_harness_loop.sh
GIT=/nas_train/app.e0031982/code/super_intelligence_2035
LOG=/tmp/baize_harness_loop.log
H=$(hostname)
echo
echo "== A. 前置：脚本版本 / 语法 =="
echo "  mtime=$(stat -c '%y' "$LOOP" 2>/dev/null)"
echo "  llm_pick_occurrences=$(grep -c 'llm_pick' "$LOOP" 2>/dev/null || echo 0)  (期望=1，仅注释)"
grep -n 'llm_pick' "$LOOP" 2>/dev/null | cut -c1-170
echo "  cline_call:"; grep -n 'cline -c' "$LOOP" 2>/dev/null | cut -c1-200
bash -n "$LOOP" && echo "  bash -n OK" || { echo "ABORT: 语法错误"; echo "=== DONE 298 (ABORT) ==="; exit 9; }
echo
echo "== B. 清 stale git 锁（仅当无活跃 git 且锁龄>300s）=="
cd "$GIT" || { echo "ABORT cd"; exit 9; }
if [ -f .git/index.lock ]; then
  age=$(( $(date +%s) - $(stat -c %Y .git/index.lock) ))
  echo "  index.lock age=${age}s size=$(stat -c %s .git/index.lock)"
  if [ "$age" -gt 300 ] && [ "$(pgrep -x git | wc -l)" -eq 0 ]; then
    rm -f .git/index.lock && echo "  removed stale index.lock"
  else
    echo "  KEEP (fresh lock or active git: $(pgrep -x git | tr '\n' ' '))"
  fi
else
  echo "  no index.lock"
fi
if [ -f .git/gc.log ]; then head -3 .git/gc.log; rm -f .git/gc.log; echo "  removed gc.log"; else echo "  no gc.log"; fi
echo
echo "== C. 停旧 loop（精确 PID + 兜底）=="
OLD=$(pgrep -f 'baize_harness_loop.sh' 2>/dev/null | tr '\n' ' ')
echo "  old_pids=[$OLD]"
for p in $OLD; do kill -9 "$p" 2>/dev/null && echo "  killed $p"; done
sleep 2
echo "  alive_after_kill=$(pgrep -fc 'baize_harness_loop.sh' 2>/dev/null || echo 0)"
echo
echo "== D. 单实例：只 .29 起 loop =="
if [ "$(hostname -I | grep -c '10.239.2.29')" -gt 0 ]; then
  echo "  host=.29 -> START"
  mv -f "$LOG" "$LOG.old.$(date +%H%M%S)" 2>/dev/null
  cd "$RUN" || exit 9
  setsid bash "$LOOP" > "$LOG" 2>&1 < /dev/null &
  NEWPID=$!
  echo "  launched PID=$NEWPID"
  sleep 20
  echo "  alive_20s=$(kill -0 "$NEWPID" 2>/dev/null && echo YES || echo NO)"
  echo "  loop_count=$(pgrep -fc 'baize_harness_loop.sh' 2>/dev/null || echo 0)"
  ps -eo pid,ppid,etime,args | grep -E '[b]aize_harness_loop' | cut -c1-150
else
  echo "  host=$H -> KEEP STOPPED (single-instance on .29)"
fi
echo
echo "== E. 90s 后四证 =="
sleep 70
echo "  --- 新日志头 20 行 ---"
head -n 20 "$LOG" 2>/dev/null | cut -c1-220
echo "  --- 判定（期望：1>=1 / 2=0 / 3=0 / 4>=1 / 5>=1）---"
echo "  proof1_loop_procs=$(pgrep -fc 'baize_harness_loop.sh' 2>/dev/null || echo 0)"
echo "  proof2_llm_pick_err=$(grep -c 'llm_pick: command not found' "$LOG" 2>/dev/null || echo 0)"
echo "  proof3_no_llm_skip=$(grep -c '无可用 LLM 候选' "$LOG" 2>/dev/null || echo 0)"
echo "  proof4_invoking=$(grep -c 'invoking cline' "$LOG" 2>/dev/null || echo 0)"
echo "  proof5_cline_procs=$(ps -eo args | grep '[c]line ' | grep -c 'glm-5.2' || echo 0)"
ps -eo pid,ppid,etime,args | grep '[c]line ' | grep 'glm-5.2' | cut -c1-170
echo
echo "== F. 日志尾部 =="
tail -n 15 "$LOG" 2>/dev/null | cut -c1-220
echo
echo "== G. git 状态（不清脏文件）=="
git -C "$GIT" log -1 --format='  HEAD %h %ad %s' --date=iso
echo "  dirty=$(git -C "$GIT" status --porcelain | wc -l)  ahead_behind=$(git -C "$GIT" rev-list --left-right --count HEAD...origin/main 2>/dev/null)"
git -C "$GIT" status --porcelain | awk '{print $2}' | cut -d/ -f1-3 | sort | uniq -c | sort -rn | head -8
echo
echo "（写操作仅限：kill 本线 loop / 重启 .29 loop / 删 stale lock+gc.log）"
echo "=== DONE 298 | $(date '+%F %T') ==="
```
<!-- RUN_ID: 297 -->
## RUN_ID 297 — **harness agent loop 健康体检（只读 · 2026-11-28 09:5x · 用户令）**

> **用户令**：「用 .29 的 ops 中继再看一下 harness agent loop 的健康情况」
> **性质**：只读体检（不 kill / 不重启 / 不改任何文件）。.29 与 .12 各自出一份本机结果。

```bash
echo "[0] exec_host=$(hostname) date=$(date '+%F %T') who=$(whoami)"
RUN=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
L=/tmp/baize_harness_loop.log
echo
echo "== A. loop 进程（pid / cwd / etime）=="
pids=$(pgrep -f 'baize_harness_loop.sh' 2>/dev/null | tr '\n' ' ')
echo "  loop_pids=[$pids] count=$(pgrep -fc 'baize_harness_loop.sh' 2>/dev/null || echo 0)"
for p in $pids; do
  echo "    pid=$p cwd=$(readlink /proc/$p/cwd) start=$(ps -o lstart= -p $p 2>/dev/null) etime=$(ps -o etime= -p $p 2>/dev/null) stat=$(ps -o stat= -p $p 2>/dev/null)"
done
echo
echo "== B. cline 子进程（有则在真干活）=="
pgrep -af 'cline' 2>/dev/null | cut -c1-180 | head -8
echo "  cline_count=$(pgrep -fc 'cline' 2>/dev/null || echo 0)"
echo
echo "== C. loop 日志（尾 30 行）=="
ls -l --time-style=+%F_%T /tmp/baize_harness_loop.log* 2>/dev/null
tail -n 30 "$L" 2>/dev/null | cut -c1-220
echo
echo "== D. 关键计数（判定空转）=="
for pat in 'wake up' 'invoking cline' 'cline returned' '无可用 LLM 候选' 'llm_pick: command not found' 'SKIP cline' 'push OK' 'push FAILED' 'WAITING=1' 'WAITING=0'; do
  echo "  [$pat] = $(grep -c -- "$pat" "$L" 2>/dev/null || echo 0)"
done
echo "  --- 最近 5 次 wake ---"
grep -E '\[loop\].*wake up' "$L" 2>/dev/null | tail -5
echo "  --- 最近 6 条 push ---"
grep -E '\[push\]' "$L" 2>/dev/null | tail -6
echo
echo "== E. 最近 push 时间 / WAITING / 关键文件 mtime =="
if [ -f /tmp/baize_harness_last_push ]; then
  ts=$(cat /tmp/baize_harness_last_push 2>/dev/null)
  echo "  last_push_epoch=$ts -> $(date -d @$ts '+%F %T' 2>/dev/null) age_min=$(( ( $(date +%s) - ts ) / 60 ))"
else
  echo "  /tmp/baize_harness_last_push 不存在"
fi
grep -n '^WAITING' "$RUN/MEMORY_HARNESS.md" 2>/dev/null || echo "  WAITING 行缺失"
ls -l --time-style=+%F_%T "$RUN/MEMORY_HARNESS.md" "$RUN/BAIZE_HARNESS_TASK.md" 2>/dev/null
echo
echo "== F. 负载（>HARNESS_LOAD_MAX=120 会 SKIP cline）=="
echo "  load=$(cat /proc/loadavg) nproc=$(nproc 2>/dev/null)"
echo
echo "== G. git 状态 =="
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || cd "$(git -C "$RUN" rev-parse --show-toplevel)"
git log -1 --format='  HEAD %h %ad %s' --date=iso
echo "  dirty=$(git status --porcelain | wc -l) ahead_behind=$(git rev-list --left-right --count HEAD...origin/main 2>/dev/null)"
echo
echo "== H. harness 进度证据 =="
H="$RUN/harness/swebench_verified_full"
ls -ld --time-style=+%F_%T "$H/predictions_doubao_pro" 2>/dev/null || echo "  predictions_doubao_pro MISSING"
if [ -d "$H/predictions_doubao_pro" ]; then ls -l --time-style=+%F_%T "$H/predictions_doubao_pro" | head -12; fi
for f in "$RUN"/harness/logs_doubao_pro/*.log; do [ -f "$f" ] && echo "  $(stat -c '%y %sB' "$f") $(basename "$f")"; done
echo "  --- opencode 日志尾部 ---"
tail -n 6 "$RUN/harness/logs_doubao_pro/opencode_doubao_pro.log" 2>/dev/null | cut -c1-200
echo "  --- 最新 harness 报告 ---"
ls -lt --time-style=+%F_%T "$RUN"/harness/reports/*.html 2>/dev/null | head -4
echo
echo "== I. 最近 24h 本线改动 top10 =="
find "$RUN" -maxdepth 2 -type f -mmin -1440 -printf '%TY-%Tm-%Td_%TH:%TM %p\n' 2>/dev/null | sort -r | head -10
echo
echo "（只读：未 kill / 未重启 / 未改任何文件）"
echo "=== DONE 297 | $(date '+%F %T') ==="
```
<!-- RUN_ID: 296 -->
## RUN_ID 296 — **重启 harness agent loop（llm_rotate 已移除 · 2026-11-28 09:2x 用户令）**

> **用户令**：「清理 baize_harness_loop.sh 中 llm_rotate.sh/llm_pick 相关代码，直接使用 cline 原来配的大模型。然后用 ops 中继重启 harness 的 agent loop」
> **已完成**：脚本已改（commit `7454560a89`），删除 `llm_rotate.sh` 加载与 `llm_pick` 分支，`cline -m $MODEL -k $CLINE_KEY` 直接用脚本内置 glm-5.2。
> **本块动作**：kill 旧 loop（空转那个）→ 启动新 loop → 验证 cline 真的被调用。

```bash
set -u
LOOP=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_harness_loop.sh
echo "[0] exec_host=$(hostname)  date=$(date '+%F %T')"
echo

echo "== A. 前置：确认脚本已是新版 =="
grep -c 'llm_pick' "$LOOP" 2>/dev/null | sed 's/^/  llm_pick_occurrences=/'
grep -n 'cline -c' "$LOOP" 2>/dev/null | cut -c1-200
echo "  (应看到 -m \"\$MODEL\" -k \"\$CLINE_KEY\"，且 llm_pick 只在注释里出现 1 次)"
echo

echo "== B. 语法校验 =="
bash -n "$LOOP" && echo "  bash -n OK" || { echo "ABORT: 语法错误"; echo "=== DONE 296 (ABORT) ==="; exit 9; }
echo

echo "== C. 停掉旧 loop（空转那个）=="
OLD=$(pgrep -f 'baize_harness_loop' 2>/dev/null | tr '\n' ' ')
echo "  old_pids=[$OLD]"
for p in $OLD; do
  echo "  kill $p"; kill "$p" 2>/dev/null; sleep 3
  kill -0 "$p" 2>/dev/null && { echo "  kill -9 $p"; kill -9 "$p" 2>/dev/null; }
done
sleep 3
echo "  after_kill_count=$(pgrep -fc 'baize_harness_loop' 2>/dev/null || echo 0)"
echo

echo "== D. 启动新 loop =="
cd /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run || { echo "ABORT cd"; exit 9; }
mv -f /tmp/baize_harness_loop.log /tmp/baize_harness_loop.log.old.$(date +%H%M%S) 2>/dev/null
setsid bash "$LOOP" > /tmp/baize_harness_loop.log 2>&1 < /dev/null &
NEWPID=$!
echo "  launched PID=$NEWPID"
sleep 20
echo

echo "== E. 启动后核验 =="
echo "  alive=$(kill -0 "$NEWPID" 2>/dev/null && echo YES || echo NO)"
echo "  loop_count=$(pgrep -fc 'baize_harness_loop' 2>/dev/null || echo 0)"
ps -eo pid,ppid,etime,args | grep -E '[b]aize_harness_loop' | cut -c1-150
echo

echo "== F. 日志（关键：应出现 invoking cline，且【不应】出现 llm_pick not found / 无可用 LLM 候选）=="
head -n 50 /tmp/baize_harness_loop.log 2>/dev/null | cut -c1-210
echo "  --- grep 判定 ---"
echo "  has_llm_pick_error=$(grep -c 'llm_pick: command not found' /tmp/baize_harness_loop.log 2>/dev/null || echo 0)"
echo "  has_skip_no_llm=$(grep -c '无可用 LLM 候选' /tmp/baize_harness_loop.log 2>/dev/null || echo 0)"
echo "  has_invoking=$(grep -c 'invoking cline' /tmp/baize_harness_loop.log 2>/dev/null || echo 0)"
echo

echo "== G. 等 90s 再看 cline 是否真跑起来 =="
sleep 90
echo "  loop_alive=$(kill -0 "$NEWPID" 2>/dev/null && echo YES || echo NO)"
echo "  cline_procs=$(pgrep -fc 'cline ' 2>/dev/null || echo 0)"
ps -eo pid,etime,rss,args | grep -E '[c]line ' | grep -i 'BaiZe' | cut -c1-170 | head -5
echo "  --- log tail ---"
tail -n 25 /tmp/baize_harness_loop.log 2>/dev/null | cut -c1-210
echo

echo "（仅重启 harness loop，未动别线、未改配置）"
echo "=== DONE 296 | $(date '+%F %T') ==="
```


> **用户令**：「你用 ops 中继排查一下 harness 的问题」；补充「harness 应该是在 .29 机器上」
> **已知**：RUN_ID 295 在 **`.12`** 上拉起 loop，日志报 `line 133: llm_pick: command not found`，
> 遂每轮「跳过 cline」、`WAITING=1`、sleep 900s ⇒ agent 从未运行 ⇒ **MEMORY 不更新**。
> **本块目标**：查清 `llm_rotate.sh`（`llm_pick` 定义处）到底在哪台机器、是否还存在，以及 loop 该在哪台跑。
> **只读**：不 kill / 不重启 / 不改文件。

```bash
set -u
RUN=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
echo "[0] exec_host=$(hostname)  ips=$(hostname -I 2>/dev/null)  date=$(date '+%F %T')"
echo

echo "== A. loop 脚本第 45-52 行（llm_rotate.sh 加载处）=="
sed -n '45,52p' "$RUN/baize_harness_loop.sh" 2>/dev/null
echo

echo "== B. llm_rotate.sh 是否存在 =="
ls -l "$RUN/llm_rotate.sh" 2>&1
echo "  exist_test: $([ -f "$RUN/llm_rotate.sh" ] && echo YES || echo NO)"
echo

echo "== C. 全机搜 llm_rotate*（本机）=="
timeout 60 find /nas_train/app.e0031982 -maxdepth 6 -name 'llm_rotate*' -not -path '*/.git/*' 2>/dev/null | head -10
echo "  --- /tmp ---"
ls -l /tmp/llm_* 2>/dev/null | head -5
echo "  --- PATH 中 ---"
command -v llm_pick 2>&1 || echo "  llm_pick 不在 PATH"
echo

echo "== D. 两节点对比（.29 / .12 互相 ssh）=="
for h in 10.239.2.29 10.239.2.12; do
  echo "--- $h ---"
  timeout 30 ssh -n -o BatchMode=yes -o ConnectTimeout=8 -o StrictHostKeyChecking=no app.e0031982@$h \
    "echo host=\$(hostname); echo -n 'llm_rotate='; [ -f $RUN/llm_rotate.sh ] && echo YES || echo NO; echo -n 'loop_procs='; pgrep -fc baize_harness_loop 2>/dev/null || echo 0" 2>&1 | sed 's/^/    /'
done
echo

echo "== E. 当前两节点 harness loop 进程 =="
for h in 10.239.2.29 10.239.2.12; do
  echo "--- $h ---"
  timeout 30 ssh -n -o BatchMode=yes -o ConnectTimeout=8 -o StrictHostKeyChecking=no app.e0031982@$h \
    "ps -eo pid,ppid,etime,args | grep -E '[b]aize_harness_loop' | cut -c1-150" 2>&1 | sed 's/^/    /'
done
echo

echo "== F. 本机 loop 日志（最近 30 行）=="
tail -n 30 /tmp/baize_harness_loop.log 2>/dev/null | cut -c1-190
echo

echo "== G. hit：loop 脚本对 llm_pick 的依赖与兜底 =="
grep -n 'llm_rotate\|llm_pick\|LLM_KEY\|CLINE_KEY' "$RUN/baize_harness_loop.sh" | cut -c1-170
echo

echo "（只读：未 kill / 未重启 / 未改文件）"
echo "=== DONE 296 | $(date '+%F %T') ==="
```

## RUN_ID 295 — **拉起已死的 harness loop（2026-11-28 09:0x · 用户令）**

> **用户令**：「启动一个已经死掉的 loop 有啥风险，已经不能更坏了」
> **依据**：RUN_ID 294 已确认 `baize_harness_loop` 进程数=0、日志文件不存在、`MEMORY_HARNESS.md` mtime 停在 11-27 16:41。
> **动作**：仅启动，不 kill 任何进程、不改任何配置、不动任何文件。
> **前置**：先复查确认仍为 0 个；若已有 1 个在跑则**不启动**（避免双实例）。

```bash
set -u
LOOP=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_harness_loop.sh
echo "[0] exec_host=$(hostname)  date=$(date '+%F %T')"
echo

echo "== A. 前置复查 =="
if [ ! -f "$LOOP" ]; then echo "ABORT: loop 脚本不存在 $LOOP"; echo "=== DONE 295 (ABORT) ==="; exit 9; fi
echo "  script: $(stat -c '%s B  %y' "$LOOP")"
N=$(pgrep -fc 'baize_harness_loop' 2>/dev/null || echo 0)
echo "  existing_loop_count=$N"
if [ "$N" -gt 0 ]; then
  echo "SKIP: 已有 loop 在跑，不重复启动"
  ps -eo pid,etime,args | grep -E '[b]aize_harness_loop' | cut -c1-160
  echo "=== DONE 295 (SKIPPED) ==="; exit 0
fi
echo "  确认无 loop → 可以启动"
echo

echo "== B. 启动 =="
cd /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run || { echo "ABORT cd"; exit 9; }
setsid bash "$LOOP" > /tmp/baize_harness_loop.log 2>&1 < /dev/null &
NEWPID=$!
echo "  launched PID=$NEWPID"
sleep 15
echo

echo "== C. 启动后核验 =="
echo "  PID $NEWPID alive=$(kill -0 "$NEWPID" 2>/dev/null && echo YES || echo NO)"
echo "  loop_count_now=$(pgrep -fc 'baize_harness_loop' 2>/dev/null || echo 0)"
ps -eo pid,ppid,etime,args | grep -E '[b]aize_harness_loop' | cut -c1-160
echo

echo "== D. 日志（前 40 行，确认真的在推进）=="
if [ -f /tmp/baize_harness_loop.log ]; then
  echo "  log size=$(stat -c '%s' /tmp/baize_harness_loop.log) B"
  head -n 40 /tmp/baize_harness_loop.log | cut -c1-200
else
  echo "  WARN 日志未生成"
fi
echo

echo "== E. 等 60s 再确认未秒退 =="
sleep 60
echo "  after60s_alive=$(kill -0 "$NEWPID" 2>/dev/null && echo YES || echo NO)"
echo "  after60s_count=$(pgrep -fc 'baize_harness_loop' 2>/dev/null || echo 0)"
tail -n 15 /tmp/baize_harness_loop.log 2>/dev/null | cut -c1-200
echo

echo "（只启动，未 kill / 未改配置 / 未动文件）"
echo "=== DONE 295 | $(date '+%F %T') ==="
```

## RUN_ID 294 — **检查 harness agent loop 是否还在（只读 · 2026-11-28 09:0x）**

> **用户令**：「安排 .29 的 ops 中继看看 harness agent loop 是否还在」
> **背景**：harness 最后提交 2026-11-27 16:41（约 16h 前），`MEMORY_HARNESS.md` = `WAITING: 1`。
> **只读**：不 kill / 不重启 / 不改配置。只查进程、日志、状态。

```bash
set -u
RUN=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
echo "[0] exec_host=$(hostname)  date=$(date '+%F %T')"
echo

echo "== A. harness loop 进程 =="
ps -eo pid,ppid,etime,stat,rss,args | grep -E '[b]aize_harness_loop' | cut -c1-180
echo "  loop_count=$(pgrep -fc 'baize_harness_loop' 2>/dev/null || echo 0)"
echo

echo "== B. harness 的 cline 进程（loop 派生的）=="
ps -eo pid,ppid,etime,stat,rss,args | grep -E '[c]line ' | grep -iE 'harness' | cut -c1-180
echo "  (空=当前没有 cline 在跑)"
echo

echo "== C. 所有 cline 进程（含别线，用于分辨）=="
ps -eo pid,ppid,etime,rss,args | grep -E '[c]line --data-dir' | cut -c1-200
echo

echo "== D. harness loop 日志尾部 =="
for f in /tmp/baize_harness_loop.log /tmp/baize_harness.log; do
  if [ -f "$f" ]; then
    echo "--- $f  [$(stat -c '%y  %s B' "$f")]"
    tail -n 20 "$f" | cut -c1-200
  fi
done
echo

echo "== E. harness 相关其他日志 =="
ls -lt /tmp/*harness* 2>/dev/null | head -8 | awk '{print $6, $7, $8, $9}'
echo

echo "== F. MEMORY_HARNESS 状态 =="
grep -nE '^WAITING' "$RUN/MEMORY_HARNESS.md" 2>/dev/null
echo "  mtime: $(stat -c '%y' "$RUN/MEMORY_HARNESS.md" 2>/dev/null)"
echo "  size:  $(stat -c '%s' "$RUN/MEMORY_HARNESS.md" 2>/dev/null) B"
echo

echo "== G. opencode / 7-way 评测进程（harness 的任务对象）=="
ps -eo pid,etime,args | grep -E '[o]pencode|[s]webench|predict|launch_doubao' | cut -c1-170 | head -12
echo "  (空=harness 的评测任务当前无进程)"
echo

echo "== H. gw_proxy（harness 依赖的 9090/9091/9092）=="
ss -ltnp 2>/dev/null | grep -E ':909[0-2]' | cut -c1-140 || echo "  ss 不可用"
ps -eo pid,etime,args | grep -E '[g]w_proxy' | cut -c1-140 | head -5
echo

echo "== I. harness 相关文件 mtime（判断是否在动）=="
R=/nas_train/app.e0031982/code/super_intelligence_2035
ls -l --time-style=+%F_%T "$R/doc/BaiZe-ISEDA2027/run/MEMORY_HARNESS.md" 2>/dev/null | awk '{print $6, $7}'
ls -lt --time-style=+%F_%T "$R/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full/" 2>/dev/null | head -5 | awk '{print $6, $7, $8}'
echo

echo "（只读：未 kill / 未重启 / 未改配置）"
echo "=== DONE 294 | $(date '+%F %T') ==="
```

## RUN_ID 293 — **🚀 执行 S2 切换（2026-11-28 09:4x · 用户令 · 16 卡已全空）**

> **背景**：RUN_ID 292 已停 S1（两节点进程=0，16 卡全 0MiB）。350k ckpt 完好（4.2G）。
> 用户令：「你来直接执行 S2 切换」。
> **本次直接启动**（不再走 s2_switch_executor.sh，因为它内含 rollback 逻辑）。
> **前置**：shim / S2 TSV / cursor / train.sh 四项必须存在，缺一即 abort 且**不启动 S1**。
> **启动后**：验证双节点 shim 生效 + 前若干 step 的 iter/loss/step/NaN。

```bash
set -u
LLM_HOME=/nas_train/app.e0031982/code/super_intelligence_2035/code/baize-llm
BI=/nas_train/app.e0031982/code/BaiZe-ISEDA2027
RUN=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
TRAIN_SH=$LLM_HOME/scripts/train.sh
S2_TSV=$LLM_HOME/configs/blend_s2_preblend.tsv
CURSOR=$RUN/data/blendswitch/cursor_offsets_350k.json
SHIM=$BI/blend_hot_switch_bridge_compat.py
CKPTDIR=$BI/nemo_experiments/baize2b/checkpoints

echo "[0] exec_host=$(hostname)  date=$(date '+%F %T')"
echo

echo "== A. 前置核验（缺一即 abort，绝不回退 S1）=="
FAIL=0
for f in "$TRAIN_SH" "$S2_TSV" "$CURSOR" "$SHIM"; do
  if [ -f "$f" ]; then echo "  OK   $(stat -c '%s B  %y' "$f")  $f"; else echo "  MISS $f"; FAIL=1; fi
done
CK=$(cat "$CKPTDIR/latest_checkpointed_iteration.txt" 2>/dev/null)
echo "  latest_ckpt=$CK"
[ -d "$CKPTDIR/iter_0${CK}" ] && echo "  OK   ckpt dir iter_0${CK}" || { echo "  MISS ckpt dir"; FAIL=1; }
echo "  shim_import=$(cd "$BI" && /nas_train/app.e0031982/miniforge3/envs/py310/bin/python -c 'from blend_hot_switch_bridge_compat import apply_blend_cursor_offset_shim; print("SHIM_OK")' 2>&1 | tail -1)"
echo

echo "== B. 确认 16 卡全空 =="
echo "-- .29 --"; nvidia-smi --query-gpu=index,memory.used --format=csv,noheader 2>/dev/null
echo "-- .12 --"
timeout 60 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=no app.e0031982@10.239.2.12 \
  "nvidia-smi --query-gpu=index,memory.used --format=csv,noheader" 2>&1 | sed 's/^/  .12| /'
echo "  残留进程 .29=$(ps -eo args= | grep -cE '[t]rain\.sh s1|[p]retrain_launcher|[t]orchrun')"
echo

if [ "$FAIL" != "0" ]; then
  echo "ABORT: 前置不全，未启动任何训练"
  echo "=== DONE 293 (ABORTED) | $(date '+%F %T') ==="
  exit 9
fi

echo "== C. 启动 S2（从 350k resume，S2 TSV + cursor offsets）=="
cd "$LLM_HOME" || { echo "ABORT cd failed"; exit 9; }
export BLEND_TSV="$S2_TSV"
export BLEND_CURSOR_OFFSETS_JSON="$CURSOR"
echo "  BLEND_TSV=$BLEND_TSV"
echo "  BLEND_CURSOR_OFFSETS_JSON=$BLEND_CURSOR_OFFSETS_JSON"
setsid bash "$TRAIN_SH" s1 > /tmp/baize_s2_launch.log 2>&1 < /dev/null &
NEWPID=$!
echo "  S2 launch PID=$NEWPID"
echo

echo "== D. 启动后 60s 存活检查 =="
sleep 60
if kill -0 "$NEWPID" 2>/dev/null; then echo "  PID $NEWPID ALIVE after 60s OK"; else echo "  PID $NEWPID DIED <60s"; fi
echo "  launcher .29=$(ps -eo args= | grep -cE '[p]retrain_launcher')"
timeout 60 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=no app.e0031982@10.239.2.12 \
  "echo .12_launcher=\$(ps -eo args= | grep -cE '[p]retrain_launcher')" 2>&1 | sed 's/^/  .12| /'
echo "-- launch log tail --"
tail -n 25 /tmp/baize_s2_launch.log 2>/dev/null | cut -c1-210
echo

echo "== E. GPU 占用（应看到两节点都在吃显存）=="
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader 2>/dev/null | head -8
echo

echo "== F. 等 240s 再看训练是否进入 step =="
sleep 240
echo "-- worker log --"
tail -n 6 /tmp/baize_s1_baize2b_worker.log 2>/dev/null | cut -c1-215
echo "-- shim 生效证据 (双节点) --"
echo "  .29: $(grep -ci 'blend.hot.switch' /tmp/baize_s1_baize2b_worker.log 2>/dev/null) 行"
grep -i 'blend.hot.switch' /tmp/baize_s1_baize2b_worker.log 2>/dev/null | tail -3 | cut -c1-200
timeout 60 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=no app.e0031982@10.239.2.12 \
  "echo '  .12: '\$(grep -ci 'blend.hot.switch' /tmp/baize_s1_baize2b_master.log 2>/dev/null) 行; grep -i 'blend.hot.switch' /tmp/baize_s1_baize2b_master.log 2>/dev/null | tail -3 | cut -c1-200" 2>&1 | sed 's/^/  .12| /'
echo

echo "== G. 健康判据 =="
IT=$(tail -20 /tmp/baize_s1_baize2b_worker.log 2>/dev/null | grep -oP 'iteration\s+\K\d+' | tail -1)
LS=$(tail -20 /tmp/baize_s1_baize2b_worker.log 2>/dev/null | grep -oP 'lm loss:\s+\K[\d.E+]+' | tail -1)
ST=$(tail -20 /tmp/baize_s1_baize2b_worker.log 2>/dev/null | grep -oP 'elapsed time per iteration \(ms\):\s+\K[\d.]+' | tail -1)
NN=$(tail -20 /tmp/baize_s1_baize2b_worker.log 2>/dev/null | grep -oP 'nan iterations:\s+\K\d+' | tail -1)
echo "  iter=$IT  loss=$LS  step_ms=$ST  nan=$NN"
echo "  (期望: iter>=350000 resume 起点, nan=0, step<=7400ms)"
echo "  S2_PID=$NEWPID"
echo
echo "（未启动 S1 · 未动别线 · 未改配置）"
echo "=== DONE 293 | $(date '+%F %T') ==="
```

## RUN_ID 292 — **🔴 立刻停止 S1 训练（2026-11-28 09:3x · 用户令）**

> **用户原话**：「让 pretrain 立刻把 S1 训练停下」
> **目标**：`.29` + `.12` 两节点的 S1 训练全部停下，**不要重启 S1**。
> **顺序**：先确认 ckpt 安全 → 记录停止前状态 → 停 daemon（避免 restart）→ 停训练 → 记录杀掉的 PID。
> **注意**：`.29` 与 `.12` 共享 NFS 工作副本，本命令**在任一中继执行**，会对另一节点做 bounded ssh。
> **不要动**：别的线进程、GPU0-3 上的 root 服务、文件。

```bash
set -u
R=/nas_train/app.e0031982/code/super_intelligence_2035
H=$(hostname)
echo "[0] exec_host=$H  date=$(date '+%F %T')"
echo

echo "== A. 停止前：真实训练进度与 ckpt 安全 =="
tail -n 3 /tmp/baize_s1_baize2b_worker.log 2>/dev/null | cut -c1-210
CK=$(cat /nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/checkpoints/latest_checkpointed_iteration.txt 2>/dev/null)
echo "latest_ckpt_iter=$CK"
ls -d /nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/checkpoints/iter_0${CK} 2>/dev/null && echo "ckpt_dir_exists=YES"
echo "ckpt_disk=$(du -sh /nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/checkpoints/iter_0${CK} 2>/dev/null | awk '{print $1}')"
echo "ckpt_mtime=$(stat -c '%y' /nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/checkpoints/latest_checkpointed_iteration.txt 2>/dev/null)"
echo

echo "== B. 停止前：训练进程清单（两节点）=="
echo "-- .29 --"
ps -eo pid,etime,args | grep -E '[t]rain\.sh s1|[p]retrain_launcher|[t]orchrun' | cut -c1-160
echo "-- .12 --"
timeout 60 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=no app.e0031982@10.239.2.12 \
  "ps -eo pid,etime,args | grep -E '[p]retrain_launcher|[t]orchrun' | cut -c1-160" 2>&1 | sed 's/^/  .12| /'
echo

echo "== C. 先杀 eval daemon（防止它把训练重新拉起）=="
for p in $(ps -eo pid,args= | grep 'baize_l1_autoqueue_continuous' | grep -v grep | awk '{print $1}'); do
  echo "  kill daemon PID=$p"; kill "$p" 2>/dev/null; sleep 2; kill -9 "$p" 2>/dev/null
done
pgrep -f 'llama-server' 2>/dev/null | xargs -r kill 2>/dev/null
echo "  daemon cleaned"
echo

echo "== D. 停 .29 训练 =="
for p in $(ps -eo pid,args= | grep -E 'train\.sh s1' | grep -v grep | awk '{print $1}'); do
  echo "  kill train.sh PID=$p"; kill "$p" 2>/dev/null
done
sleep 6
for p in $(ps -eo pid,args= | grep -E 'train\.sh s1' | grep -v grep | awk '{print $1}'); do
  echo "  kill -9 train.sh PID=$p"; kill -9 "$p" 2>/dev/null
done
sleep 4
for p in $(ps -eo pid,args= | grep -E '[p]retrain_launcher\.py|[t]orchrun' | grep -v grep | awk '{print $1}'); do
  echo "  kill -9 local PID=$p"; kill -9 "$p" 2>/dev/null
done
echo

echo "== E. 停 .12 训练 =="
timeout 90 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=no app.e0031982@10.239.2.12 '
  for p in $(ps -eo pid,args= | grep -E "[p]retrain_launcher|[t]orchrun" | awk "{print \$1}"); do
    echo "  .12 kill -9 PID=$p"; kill -9 "$p" 2>/dev/null
  done
  sleep 3
  echo "  .12 remaining=$(ps -eo args= | grep -cE "[p]retrain_launcher|[t]orchrun")"
' 2>&1 | sed 's/^/  .12| /'
echo

echo "== F. 停止后核验 =="
sleep 8
echo "-- .29 残留进程 --"
ps -eo pid,etime,args | grep -E '[t]rain\.sh s1|[p]retrain_launcher|[t]orchrun' | cut -c1-160 || echo "  (none)"
echo "  .29_still_running=$(ps -eo args= | grep -cE '[t]rain\.sh s1|[p]retrain_launcher|[t]orchrun')"
echo "-- .12 残留进程 --"
timeout 60 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=no app.e0031982@10.239.2.12 \
  "ps -eo args= | grep -cE '[p]retrain_launcher|[t]orchrun'" 2>&1 | sed 's/^/  .12_count=/'
echo
echo "-- GPU（确认已释放，给 S2 切换让路）--"
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader 2>/dev/null
echo "-- .12 --"
timeout 60 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=no app.e0031982@10.239.2.12 \
  "nvidia-smi --query-gpu=index,memory.used --format=csv,noheader" 2>&1 | sed 's/^/  .12| /'
echo

echo "== G. 确认没有 self-restart =="
sleep 10
echo "  .29_after10s=$(ps -eo args= | grep -cE '[t]rain\.sh s1|[p]retrain_launcher')"
echo "  (0 = 已停稳，未被自动拉起)"
echo
echo "（未重启 S1 · 未动别线 · 未改配置）"
echo "=== DONE 292 | $(date '+%F %T') ==="
```

## RUN_ID 291 — **pretrain / data 静默体检（只读 · 2026-11-24 22:4x）**

> 背景：pretrain 自 **19:17**、data 自 **19:57** 起无新提交（静默 2.5–3.2h，常态 10–20min/条），
> 怀疑 ① loop 已死 ② `git push` 失败（.12 的 github 需要代理 92.23）③ `.git/index` 损坏 / `index.lock` 残留 ④ NFS D-state。
> 另：`.29` 与 `.12` 共享同一 NFS 工作副本，**本令不设 TARGET（任一中继可执行）；命令可能落在任一台**；本块会打印 `exec_host` 并对另一台做 bounded ssh。
> **只读**：不 kill / 不重启 / 不改配置 / 不删文件。

```bash
set -u
echo "[0] exec_host=$(hostname)  date=$(date '+%F %T')"
echo
echo "== A. 本机基础 =="
uptime
free -g | awk '/Mem:/{print "mem_used="$3"G / "$2"G"}'
df -h /home /nas_train 2>/dev/null | tail -3
echo "DSTATE=$(ps -eo stat= | cut -c1 | grep -c D)"
echo
echo "== B. 进程（pretrain / data / relay / loop）=="
ps -eo pid,ppid,etime,stat,pcpu,rss,args | grep -E 'baize_|torchrun|pretrain_gpt|megatron|blend|data_loop|ops_relay|watch_.*_loop' | grep -v grep | cut -c1-170 | head -25
echo
echo "== C. GPU（若有）=="
nvidia-smi --query-gpu=index,utilization.gpu,memory.used,temperature.gpu --format=csv,noheader 2>/dev/null | head -8 || echo "  no nvidia-smi"
echo
echo "== D. 关键日志尾部（含 push 错误）=="
for f in /tmp/baize_pretrain_loop.log /tmp/baize_data_loop.log /tmp/baize_ops_relay.29.log /tmp/baize_ops_relay.12.log; do
  if [ -f "$f" ]; then
    echo "--- $f  [$(stat -c '%y  %s B' "$f")]"
    tail -n 6 "$f" | cut -c1-200
  fi
done
echo "-- 最近 push/git 错误 --"
grep -hE 'push FAILED|rejected|Network is unreachable|index\.lock|smaller than expected|fatal:' \
  /tmp/baize_pretrain_loop.log /tmp/baize_data_loop.log 2>/dev/null | tail -8 | cut -c1-200
echo
echo "== E. 共享仓状态 =="
R=/nas_train/app.e0031982/code/super_intelligence_2035
ls -l "$R/.git/index" "$R/.git/index.lock" 2>/dev/null
if [ -d "$R/.git/rebase-merge" ]; then echo "WARN rebase-merge 残留"; else echo "no rebase-merge"; fi
cd "$R" 2>/dev/null && {
  git log -1 --format='HEAD %h %ad %s' --date=iso
  echo "dirty=$(git status --porcelain | wc -l)  ahead_behind=$(git rev-list --left-right --count HEAD...origin/main 2>/dev/null)"
  git status -sb | head -3
}
echo "-- 本线关键文件 mtime --"
ls -l --time-style=+%F_%T "$R/doc/BaiZe-ISEDA2027/run/MEMORY_PRETRAIN_2B.md" \
                        "$R/doc/BaiZe-ISEDA2027/run/MEMORY_DATA.md" \
                        "$R/doc/BaiZe-ISEDA2027/run/reports/report_pretrain_llamacpp_scaling_zh.html" 2>/dev/null \
  | awk '{print $6, $7}'
echo
echo "== F. pretrain 训练实况 =="
H=$(hostname)
if echo "$H" | grep -q '29$'; then
  echo "  (local on .29)"
  tail -n 3 /tmp/baize_s1_baize2b_worker.log 2>/dev/null | cut -c1-200
  ps -eo pid,etime,args | grep -E '[t]rain\.sh|[p]retrain_gpt' | cut -c1-140 | head -5
else
  timeout 60 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=no app.e0031982@10.239.2.29 \
    "tail -n 3 /tmp/baize_s1_baize2b_worker.log 2>/dev/null | cut -c1-200; ps -eo pid,etime,args | grep -E '[t]rain\.sh|[p]retrain_gpt' | cut -c1-140 | head -5" 2>&1 \
    | sed 's/^/  .29| /' | head -12
  echo "  .29_ssh_rc=$?"
fi
echo
echo "== G. data 线实况 =="
if echo "$H" | grep -q '12$' && ! echo "$H" | grep -q 's0pgpuap12'; then
  echo "  (local on .12)"
  tail -n 6 /tmp/baize_data_loop.log 2>/dev/null | cut -c1-200
  ps -eo pid,etime,args | grep -E '[d]ata_loop|[b]lend' | cut -c1-140 | head -5
else
  timeout 60 ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=no app.e0031982@10.239.2.12 \
    "tail -n 6 /tmp/baize_data_loop.log 2>/dev/null | cut -c1-200; ps -eo pid,etime,args | grep -E '[d]ata_loop|[b]lend' | cut -c1-140 | head -5" 2>&1 \
    | sed 's/^/  .12| /' | head -12
  echo "  .12_ssh_rc=$?"
fi
echo
echo "== H. github 连通性（.12 需要代理 92.23）=="
timeout 15 curl -sS -o /dev/null -w "github=%{http_code}\n" https://github.com 2>&1 | tail -1
echo
echo "（只读：未 kill / 未重启 / 未改配置）"
echo "=== DONE 291 | $(date '+%F %T') ==="
```
