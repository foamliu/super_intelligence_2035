# OPS INBOX — 运维下发命令（外部运维编辑，中继只读）

<!-- RUN_ID: 384 | TARGET: 12 -->## RUN_ID 384 — 只读：从 .12 ssh 到 .29 看 harness loop / relay 是否还活着（RUN 383 TARGET:29 未被消费）

> **背景**：01-01 18:27 投递的 RUN 383（TARGET 29）到 18:32 仍未被执行（`ops/.last_run_id.29` 仍 =375）⇒ `.29` 的 ops relay 疑似也不在了（同时 `MEMORY_HARNESS.md` 心跳自 16:20 起停）。`.12` relay 正常（16:57 跑过 RUN 382）。
> ⚠️ **本 RUN 只读**：只做 ssh 快照 + 打印，**不 kill、不重启、不改任何脚本**。（若确认 .29 的 harness loop / relay 都不在，会在下一条 RUN 里按 AGENTS 约定重启。）

```bash
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || true
echo "== now =="; hostname; date '+%F %T'; awk '{print "load1="$1}' /proc/loadavg
echo "== .12 relay =="; pgrep -af "[o]ps_relay_v2.sh" | sed -n '1,2p'
echo "== .12 loops =="; pgrep -af "[b]aize_pretrain_loop.sh" | sed -n '1,1p'; pgrep -af "[b]aize_data_loop.sh" | sed -n '1,1p'
echo "== master.log =="; stat -c '%y' /tmp/baize_s1_baize2b_master.log 2>/dev/null; tail -2 /tmp/baize_s1_baize2b_master.log 2>/dev/null | sed -n '1,2p'
echo "== .29 via ssh =="
SNAP=/tmp/x29_snap_$(date +%m%d_%H%M).txt
ssh -n -o StrictHostKeyChecking=no -o ConnectTimeout=8 -o BatchMode=yes 10.239.2.29 'hostname; date "+%F %T"; uptime; echo "--harness-loop--"; pgrep -af "[b]aize_harness_loop.sh" | sed -n "1,3p"; echo "--harness-relay--"; pgrep -af "[o]ps_relay_v2.sh" | sed -n "1,3p"; echo "--opencode--"; pgrep -af "[o]pencode run" | sed -n "1,3p"; echo "--log--"; ls -l --time-style=+%m-%d_%H:%M /tmp/baize_harness_loop.log 2>/dev/null; tail -8 /tmp/baize_harness_loop.log 2>/dev/null | sed "s/[[:cntrl:]]//g"' > "$SNAP" 2>&1
echo "ssh_rc=$?"
sed -n '1,60p' "$SNAP" | sed 's/[[:cntrl:]]//g'
```

---

<!-- RUN_ID: 383 | TARGET: 29 -->## RUN_ID 383 — 只读诊断：harness 心跳自 16:2x 停（疑似同 agi-gateway Token 额度 429）

> **现象（用户 01-01 18:2x 问进展）**：`MEMORY_HARNESS.md` 最后提交 **16:20**（auto-commit）/ 最后一次 wake 16:04；此后 ~2h 无新提交。同期 vision / posttrain（`.17`，模型 `cxmt/glm-5.2`）仍在提交（17:45 / 17:47）⇒ 不是网络/仓库问题。
> • `baize_harness_loop.sh:36` 用 **`agi/deepseek-v4-pro-cloud`**（同 agi-gateway 家族）；`.12` 的 pretrain/data 用 `agi-gateway/deepseek-v4-pro-cloud`，自 16:09 起报 `Too Many Requests: 本次Token额度已用完`（预计 ~19:30 恢复）⇒ harness 很可能同因。
> • 另有保护闸：`baize_harness_loop.sh:59` `HARNESS_LOAD_MAX=120` → load 超阈值会 `SKIP opencode`（16:2x harness 自报 loadavg 103 且在升）。
> • 另：17:47 已在 `BAIZE_HARNESS_TASK.md` 顶部下发新用户令「**Qiming 仓库已到 v0.3.0：适当时候拉最新代码**」，harness 唤醒时需能看到（现在它还没动）。
> ⚠️ **只读**：不 kill / 不重启 / 不改脚本。若确实是 429，**什么都不用做**（19:30 会自愈）。

```text
echo "== now =="; hostname; date '+%F %T'; awk '{print "load1="$1}' /proc/loadavg
echo "== harness loop =="; pgrep -af baize_harness_loop.sh | awk '{print substr($0,1,140)}' | sed -n '1,2p'; echo "loop_count=$(pgrep -fc baize_harness_loop.sh 2>/dev/null || true)"
echo "== opencode =="; pgrep -af 'opencode run' | awk '{print substr($0,1,120)}' | sed -n '1,3p'
echo "== log =="; ls -l --time-style=+%m-%d_%H:%M /tmp/baize_harness_loop.log 2>/dev/null | awk '{print $6,$7,$5,$NF}'; tail -12 /tmp/baize_harness_loop.log 2>/dev/null | sed 's/[[:cntrl:]]//g' | awk '{print substr($0,1,180)}'
echo "== 429 count =="; grep -ac 'Too Many Requests' /tmp/baize_harness_loop.log 2>/dev/null; grep -a 'Too Many Requests' /tmp/baize_harness_loop.log 2>/dev/null | tail -2 | awk '{print substr($0,1,180)}'
echo "== SKIP opencode =="; grep -a 'SKIP opencode' /tmp/baize_harness_loop.log 2>/dev/null | tail -3 | awk '{print substr($0,1,160)}'
echo "== last_push =="; cat /tmp/baize_harness_last_push 2>/dev/null | head -c 40; echo
echo "== relay =="; pgrep -af ops_relay_v2.sh | awk '{print substr($0,1,120)}' | sed -n '1,3p'; echo "relay_count=$(pgrep -fc ops_relay_v2.sh 2>/dev/null || true)"
echo "== git =="; cd ~/super_intelligence_2035 2>/dev/null || cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null; pwd; git log --oneline -2 | awk '{print substr($0,1,120)}'; grep -c 'Qiming' doc/BaiZe-ISEDA2027/run/BAIZE_HARNESS_TASK.md
```

---

<!-- RUN_ID: 382 | TARGET: 12 -->## RUN_ID 382 — 只读复查：pretrain / data 在 16:09 之后再次静默（疑似 API 额度 429 复发）

> **现象（用户 01-01 16:5x 问进展）**：pretrain 最后一次提交 16:09（心跳 16:07，ckpt 676000 已落盘）；data 最后一次提交 16:05（wake3320）。此后 ~45min 两条线 0 新提交，而 posttrain(16:52)/vision(16:53)/harness(16:20) 仍在提交。
> 14:3x 曾因 `Too Many Requests: 本次Token额度已用完`（429）静默 ~3.5h 后自愈；本轮确认是否同因复发。
> ⚠️ **只读**：不 kill / 不重启 / 不改脚本 / 不碰 torchrun 与 GPU。

```text
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || true
echo "== now =="; hostname; date '+%F %T'; awk '{print "load="$1}' /proc/loadavg
echo "== loops =="; pgrep -af baize_pretrain_loop.sh | awk '{print substr($0,1,120)}'; echo "pretrain_count=$(pgrep -fc baize_pretrain_loop.sh 2>/dev/null || true)"; pgrep -af baize_data_loop.sh | awk '{print substr($0,1,120)}'; echo "data_count=$(pgrep -fc baize_data_loop.sh 2>/dev/null || true)"
echo "== log mtime =="; ls -l --time-style=+%m-%d_%H:%M /tmp/baize_pretrain_loop.log /tmp/baize_data_loop.log 2>/dev/null | awk '{print $6,$7,$5,$NF}'
echo "== pretrain tail =="; tail -8 /tmp/baize_pretrain_loop.log 2>/dev/null | sed 's/[[:cntrl:]]//g' | awk '{print substr($0,1,180)}'
echo "== data tail =="; tail -8 /tmp/baize_data_loop.log 2>/dev/null | sed 's/[[:cntrl:]]//g' | awk '{print substr($0,1,180)}'
echo "== 429 lines =="; grep -ac 'Too Many Requests' /tmp/baize_pretrain_loop.log /tmp/baize_data_loop.log 2>/dev/null; grep -a 'Too Many Requests' /tmp/baize_pretrain_loop.log 2>/dev/null | tail -2 | awk '{print substr($0,1,180)}'
echo "== last_push =="; for f in /tmp/baize_pretrain_last_push /tmp/baize_data_last_push; do printf '%s = ' "$f"; cat "$f" 2>/dev/null | tr -d '\r' | head -c 40; echo; done
echo "== git =="; git log --oneline -1; git log -1 --format='%h %ad %s' --date=format:'%m-%d %H:%M' -- doc/BaiZe-ISEDA2027/run/MEMORY_PRETRAIN_2B.md doc/BaiZe-ISEDA2027/run/MEMORY_DATA.md | awk '{print substr($0,1,140)}'
echo "== master.log =="; stat -c '%y' /tmp/baize_s1_baize2b_master.log 2>/dev/null; tail -2 /tmp/baize_s1_baize2b_master.log 2>/dev/null | awk '{print substr($0,1,180)}'
echo "== train =="; pgrep -af torchrun | awk '{print substr($0,1,100)}' | sed -n '1,2p'; nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | sed -n '1,8p'
```

---

<!-- RUN_ID: 381 | TARGET: 12 -->## RUN_ID 381 — 🟠 只读诊断：pretrain / data 两条 agent loop 为何 01-01 11:07 之后不再提交心跳

> **现象（用户 01-01 12:3x 问）**：`MEMORY_PRETRAIN_2B.md` 最后提交 `3962976deb` @ 01-01 11:07（心跳 11:04）；`MEMORY_DATA.md` 最后提交 `37efdf8a2d` @ 01-01 11:05（wake3296）。此后 ~1h25m 两条线 0 新提交，而 posttrain / vision 仍在每几分钟提交（12:23 / 12:21）。
> 今早 10:00 已因 `LAST_PUSH 非数字` bug 重启过 pretrain loop（RUN 380）+ data loop，需确认是否**再次停摆**。
> ⚠️ **本 RUN 只读**：不要 kill / 重启任何进程，不要改脚本，不要碰 torchrun / 训练 / GPU。

> **要回答**：
> 1. `baize_pretrain_loop.sh` / `baize_data_loop.sh` 进程在不在（`pgrep -af`；真 loop 应 ppid=1）？
> 2. 两个 loop 日志的 mtime + 最后 10 行；有无 `unbound variable` / `syntax error` / `line N:` / `No such file` 报错？
> 3. `/tmp/baize_pretrain_last_push`、`/tmp/baize_data_last_push` 的内容（应为 epoch 数字）与 mtime？
> 4. `ops_relay` 还在不在（几个、ppid）？
> 5. 共享工作树 `git log --oneline -2`；两个 loop 脚本里 `LAST_PUSH 内容非数字` 修复是否在（`grep -c`）？
> 6. 训练侧是否仍活：`pgrep -af torchrun`（截断 120 字符）、GPU util / mem、`master.log` mtime。

```text
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || true
echo "== now =="; hostname; date '+%F %T'; awk '{print "load="$1}' /proc/loadavg
echo "== pretrain loop =="; pgrep -af baize_pretrain_loop.sh | awk '{print substr($0,1,140)}' | sed -n '1,3p'; echo "pretrain_loop_count=$(pgrep -fc baize_pretrain_loop.sh 2>/dev/null || true)"
echo "== data loop =="; pgrep -af baize_data_loop.sh | awk '{print substr($0,1,140)}' | sed -n '1,3p'; echo "data_loop_count=$(pgrep -fc baize_data_loop.sh 2>/dev/null || true)"
echo "== loop log mtime =="; ls -l --time-style=+%m-%d_%H:%M /tmp/baize_pretrain_loop.log /tmp/baize_data_loop.log 2>/dev/null | awk '{print $6,$7,$5,$NF}'
echo "== pretrain log tail =="; tail -10 /tmp/baize_pretrain_loop.log 2>/dev/null | sed 's/[[:cntrl:]]//g' | awk '{print substr($0,1,200)}'
echo "== data log tail =="; tail -10 /tmp/baize_data_loop.log 2>/dev/null | sed 's/[[:cntrl:]]//g' | awk '{print substr($0,1,200)}'
echo "== errors =="; grep -aE 'unbound variable|syntax error|line [0-9]+:|No such file' /tmp/baize_pretrain_loop.log /tmp/baize_data_loop.log 2>/dev/null | tail -6 | awk '{print substr($0,1,200)}'
echo "== last_push =="; for f in /tmp/baize_pretrain_last_push /tmp/baize_data_last_push; do printf '%s = ' "$f"; cat "$f" 2>/dev/null | tr -d '\r' | head -c 60; echo; ls -l --time-style=+%m-%d_%H:%M "$f" 2>/dev/null | awk '{print "  mtime="$6" "$7" size="$5}'; done
echo "== ops_relay =="; pgrep -af ops_relay | awk '{print substr($0,1,140)}' | sed -n '1,4p'; echo "relay_count=$(pgrep -fc ops_relay 2>/dev/null || true)"
echo "== worktree =="; git log --oneline -2; git log -1 --format='%h %ad %s' --date=format:'%m-%d %H:%M' -- doc/BaiZe-ISEDA2027/run/MEMORY_PRETRAIN_2B.md doc/BaiZe-ISEDA2027/run/MEMORY_DATA.md | awk '{print substr($0,1,160)}'
echo "== fix present =="; grep -c 'LAST_PUSH 内容非数字' doc/BaiZe-ISEDA2027/run/baize_pretrain_loop.sh doc/BaiZe-ISEDA2027/run/baize_data_loop.sh 2>/dev/null
echo "== training =="; pgrep -af torchrun | awk '{print substr($0,1,120)}' | sed -n '1,2p'; nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | sed -n '1,8p'
echo "== master.log =="; ls -lt --time-style=+%m-%d_%H:%M /nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/*/master.log 2>/dev/null | awk '{print $6,$7,$NF}' | sed -n '1,3p'
```

---

<!-- RUN_ID: 380 | TARGET: 12 -->## RUN_ID 380 — 🔴 **重启 pretrain loop**（LAST_PUSH 非数字 bug 已修（commit 2a68645731））

> **RUN378 已确认**：`loop_count=0`；`/tmp/baize_pretrain_last_push` = **`2026-12-30 19:34:03`**（日期串，不是 epoch）→ `baize_pretrain_loop.sh: line 60: 2026-12-30 19:34:03: syntax error in expression (error token is "19:34:03")` → `set -u` 下 loop 直接死（12-30 19:34）。
> **已修**（commit `2a68645731`，5 个 loop 都加了 LAST_PUSH 数字校验：非数字→按 0 处理并自愈回 epoch）。**要等重启 loop 才生效**。
>
> **本轮要做（只动 loop，🚫 不要碰 torchrun / 训练 / GPU）**：
> 1. 确认修复在工作树：`grep -c 'LAST_PUSH 内容非数字' doc/BaiZe-ISEDA2027/run/baize_pretrain_loop.sh` → 应 **≥1**（若 =0：`git -C <repo> fetch origin main && git -C <repo> checkout origin/main -- doc/BaiZe-ISEDA2027/run/baize_pretrain_loop.sh`）
> 2. **备份+清掉坏的 last_push**：`cp /tmp/baize_pretrain_last_push /tmp/baize_pretrain_last_push.bad_$(date +%m%d_%H%M) 2>/dev/null; rm -f /tmp/baize_pretrain_last_push`
> 3. **备份旧 log**：`cp /tmp/baize_pretrain_loop.log /tmp/baize_pretrain_loop.log.before_restart_$(date +%m%d_%H%M)`
> 4. **重启 loop**：
>    `setsid bash /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_pretrain_loop.sh > /tmp/baize_pretrain_loop.log 2>&1 < /dev/null &`
> 5. **验证**：`pgrep -af baize_pretrain_loop.sh`（应 1-2 个 ppid=1）；`tail -5 /tmp/baize_pretrain_loop.log`（应见 `[loop] ... wake up, invoking opencode`）
> 6. 顺手确认训练健康（只读）：`nvidia-smi --query-gpu=index,utilization.gpu --format=csv,noheader | head -8`；`pgrep -af torchrun | head -2`
>
> ⚠️ **只重启 loop**；`torchrun`/`pretrain_launcher` 一律不碰。

```text
echo "== now =="; hostname; date '+%F %T'
echo "== loop before =="; pgrep -af baize_pretrain_loop.sh | sed -n '1,2p'; echo "loop_count=$(pgrep -fc baize_pretrain_loop.sh 2>/dev/null || true)"
echo "== fix in worktree? =="; cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null && git log --oneline -1; grep -c 'LAST_PUSH 内容非数字' doc/BaiZe-ISEDA2027/run/baize_pretrain_loop.sh
echo "== last_push =="; cat /tmp/baize_pretrain_last_push 2>/dev/null | head -c 60; echo
echo "== backup+clean =="; cp /tmp/baize_pretrain_last_push /tmp/baize_pretrain_last_push.bad_$(date +%m%d_%H%M) 2>/dev/null; rm -f /tmp/baize_pretrain_last_push; cp /tmp/baize_pretrain_loop.log /tmp/baize_pretrain_loop.log.before_restart_$(date +%m%d_%H%M) 2>/dev/null; echo cleaned
echo "== restart =="; setsid bash /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_pretrain_loop.sh > /tmp/baize_pretrain_loop.log 2>&1 < /dev/null & sleep 3
echo "== after =="; pgrep -af baize_pretrain_loop.sh | sed -n '1,2p'; tail -5 /tmp/baize_pretrain_loop.log 2>/dev/null | sed 's/[[:cntrl:]]//g'
echo "== train side =="; pgrep -af torchrun | sed -n '1,2p'; nvidia-smi --query-gpu=index,utilization.gpu --format=csv,noheader 2>/dev/null | sed -n '1,8p'
```

---

<!-- RUN_ID: 379 | TARGET: 17 -->## RUN_ID 379 — 🔴 用户令：死因已找到（LAST_PUSH 非数字）→ **重启 posttrain loop**（已修 5 个 loop 的 LAST_PUSH 校验）

> **背景（harness+vision 已查明）**：
> - `baize_posttrain_loop.sh` 崩于 **12-31 00:06:22**，报错 `baize_posttrain_loop.sh: line 74: c26af52ed8: unbound variable` — **`c26af52ed8` 是一个 commit hash** ⇒ `/tmp/baize_posttrain_last_push` 被写成了非数字 → `$((now - last))` 算术崩 → `set -u` 直接退出。
> - （同款 bug 也杀了 pretrain：`/tmp/baize_pretrain_last_push` = `2026-12-30 19:34:03`（日期串）→ `line 60: syntax error in expression (error token is "19:34:03")` → 12-30 19:34 死）
> - **已修（2027-01-01 09:57 commit `2a68645731`）**：5 个 loop 的 `LAST_PUSH` 读取处都加了数字校验（非数字→按 0 处理并自愈回 epoch）。
>
> **本轮要做**：
> 1. **确认修复已在共享工作树**：`git -C /nas_train/.../super_intelligence_2035 log --oneline -3` 应含 `2a68645731`；`grep -n 'LAST_PUSH 内容非数字' doc/BaiZe-ISEDA2027/run/baize_posttrain_loop.sh` 应有命中。
> 2. **清掉那个坏掉的 LAST_PUSH 文件**（它还在，下次读还会崩在没有校验的旧版里；有校验也行，但清掉更干脆）：
>    `cp /tmp/baize_posttrain_last_push /tmp/baize_posttrain_last_push.bad_$(date +%m%d_%H%M); rm -f /tmp/baize_posttrain_last_push`
> 3. **重启 posttrain loop**（loop 已死，`loop_count=0`）：
>    ```bash
>    setsid bash /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_posttrain_loop.sh \
>      > /tmp/baize_posttrain_loop.log 2>&1 < /dev/null &
>    ```
>    ⚠️ 旧 log 先备份：`cp /tmp/baize_posttrain_loop.log /tmp/baize_posttrain_loop.log.before_restart_$(date +%m%d_%H%M)`
>    ⚠️ **只重启 loop，别碰 GPU/训练/其它进程**（GPU4-5 是 posttrain 的活，但 loop 只是编排，不占卡）
> 4. **验证**：`pgrep -af baize_posttrain_loop.sh`（应 1 个 ppid=1）；`tail -5 /tmp/baize_posttrain_loop.log`（应见 `[loop] ... wake up, invoking opencode`）
> 5. 顺手确认 .17 的 relay 是 tag=17（应该 `pgrep -af ops_relay_v2.sh` 能看到；`ls ops/.last_run_id.*` 别有 `.last_run_id.12` 被 .17 改写）

```text
echo "== now =="; hostname; hostname -I 2>/dev/null | head -1; date '+%F %T'
echo "== loop proc =="; pgrep -af baize_posttrain_loop.sh | sed -n '1,3p'; echo "loop_count=$(pgrep -fc baize_posttrain_loop.sh 2>/dev/null || true)"
echo "== fix present? =="; cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null && git log --oneline -3 | sed -n '1,3p'; grep -c 'LAST_PUSH 内容非数字' doc/BaiZe-ISEDA2027/run/baize_posttrain_loop.sh 2>/dev/null
echo "== last_push content (before clean) =="; cat /tmp/baize_posttrain_last_push 2>/dev/null | head -c 60; echo
echo "== backup+clean last_push =="; cp /tmp/baize_posttrain_last_push /tmp/baize_posttrain_last_push.bad_$(date +%m%d_%H%M) 2>/dev/null; rm -f /tmp/baize_posttrain_last_push; echo cleaned
echo "== backup log =="; cp /tmp/baize_posttrain_loop.log /tmp/baize_posttrain_loop.log.before_restart_$(date +%m%d_%H%M) 2>/dev/null; echo ok
echo "== restart =="; setsid bash /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_posttrain_loop.sh > /tmp/baize_posttrain_loop.log 2>&1 < /dev/null & sleep 3
echo "== after restart =="; pgrep -af baize_posttrain_loop.sh | sed -n '1,2p'; tail -5 /tmp/baize_posttrain_loop.log 2>/dev/null | sed 's/[[:cntrl:]]//g'
echo "== relay =="; pgrep -af ops_relay_v2.sh | sed -n '1,2p'; ls -l --time-style=+%m-%d_%H:%M doc/BaiZe-ISEDA2027/run/ops/.last_run_id.* 2>/dev/null | awk '{print $6,$7}'
```

---

<!-- RUN_ID: 378 | TARGET: 12 -->## RUN_ID 378 — 🔴 pretrain loop 已确认死（loop_count=0, log mtime 12-30 19:34）；请读取死因 + 重启

> **RUN 377 已确认（2027-01-01 09:54 由 .12 执行）**：
> - `loop_count=0` → **`baize_pretrain_loop.sh` 确实停了**
> - `/tmp/baize_pretrain_loop.log` mtime **12-30 19:34**（83MB）、`/tmp/baize_pretrain_last_push` 20 字节（12-30 19:34）
> - 训练侧（torchrun）仍在跑（harness 09:4x 已核，8 卡 100%）
>
> **本轮要做的**（上一条命令因带 `\r` 大量 cut 报错，没读到关键内容 → 这次用 sed/awk 不用 cut）：
> 1. **读 loop 死因** —— 看 `/tmp/baize_pretrain_loop.log` 的最后 30 行 + 找 `unbound variable` / `line N:` 报错；
> 2. 看 `/tmp/baize_pretrain_last_push` 的内容（数字？还是别的东西）；
> 3. **若确认 loop 已死**（loop_count=0 且 log 停在 12-30）⇒ **重启它**：
>    ```bash
>    setsid bash /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_pretrain_loop.sh \
>      > /tmp/baize_pretrain_loop.log 2>&1 < /dev/null &
>    ```
>    ⚠️ 备份旧 log（`cp /tmp/baize_pretrain_loop.log /tmp/baize_pretrain_loop.log.before_restart_$(date +%m%d_%H%M)`），别直接覆盖。
>    ⚠️ **只重启 loop，别碰 torchrun/训练**。
> 4. 重启后验证：`pgrep -af baize_pretrain_loop.sh`（应见 1 个 ppid=1）；`tail -5 /tmp/baize_pretrain_loop.log`（应见 `[loop] wake up, invoking opencode`）。
>
> ⚠️ 若 **`.12` 上 loop 脚本路径不是 `/nas_train/...`**（共享 NFS），先 `ls doc/BaiZe-ISEDA2027/run/baize_pretrain_loop.sh` 确认，用实际路径。

```text
echo "== now =="; hostname; date '+%F %T'
echo "== loop proc =="; pgrep -af baize_pretrain_loop.sh | sed -n '1,3p'; echo "loop_count=$(pgrep -fc baize_pretrain_loop.sh 2>/dev/null || true)"
echo "== loop log tail =="; tail -30 /tmp/baize_pretrain_loop.log 2>/dev/null | sed 's/[[:cntrl:]]//g' | sed -n '1,30p'
echo "== errors =="; grep -aE 'unbound variable|line [0-9]+:' /tmp/baize_pretrain_loop.log 2>/dev/null | tail -5 | sed 's/[[:cntrl:]]//g'
echo "== last_push =="; cat /tmp/baize_pretrain_last_push 2>/dev/null | tr -d '\r' | head -c 80; echo
echo "== loop script exists? =="; ls -l doc/BaiZe-ISEDA2027/run/baize_pretrain_loop.sh 2>/dev/null | awk '{print $5,$NF}'
echo "== torchrun alive =="; pgrep -af torchrun | sed -n '1,2p'
echo "== gpu0 =="; nvidia-smi --query-gpu=index,utilization.gpu --format=csv,noheader 2>/dev/null | sed -n '1,4p'
```

---

<!-- RUN_ID: 377 | TARGET: 12 -->## RUN_ID 377 — 🔴 用户令：诊断 .12 上 pretrain agent loop 是否停止（心跳停在 12-30 19:31）

> **用户令（2027-01-01）**：依次修 — ① pretrain agent loop ② .17 的 ops 中继（后缀改 .17）③ posttrain agent loop
> **已知**：harness 09:4x 在 .12 上看到 **torchrun 训练仍在跑**（16 卡 100% / 75GB）；但 `MEMORY_PRETRAIN_2B.md` 的最后一次提交是 **12-30 19:31**（13h 前），`/tmp/baize_pretrain_loop.log` 也要看 mtime ⇒ **loop 疑似已死，而训练还在跑**。
> ⚠️ 本 RUN **只读诊断**：不要动 torchrun / 训练进程 / GPU。
>
> **要回答（逐条）**：
> 1. `pgrep -af 'baize_pretrain_loop.sh'` → loop 进程在不在？`ps -o pid,ppid,etime,cmd -p <pid>`（真 loop 的 ppid=1）
> 2. `/tmp/baize_pretrain_loop.log` 的 **mtime** + `tail -20`（最后几行 / 最后有无报错）
> 3. **有无 unbound variable / set -u 报错**？（对比 posttrain：`line 74: c26af52ed8: unbound variable`）
> 4. `/tmp/baize_pretrain_last_push` 的**内容**（正常应是 epoch 秒数；若内容是 commit hash 就中了同款 bug）
> 5. `crontab -l`、`screen -ls`、`pgrep -af ops_relay`（别把别的当 loop）
> 6. 训练侧确认：`pgrep -af torchrun | head -3`；`nvidia-smi --query-gpu=index,utilization.gpu --format=csv,noheader | head -8`；`stat -c %y <master.log 路径>`（未变的时间）
>
> **不要**：kill 任何进程、重启 loop、改脚本（读齐全后再由 harness/运维定）。

```text
echo "== now =="; hostname; date '+%F %T'; cat /proc/loadavg
echo "== pretrain loop proc =="; pgrep -af 'baize_pretrain_loop.sh' | cut -c1-140; echo "loop_count=$(pgrep -fc baize_pretrain_loop.sh 2>/dev/null || true)"
echo "== loop log =="; ls -l --time-style=+%m-%d_%H:%M /tmp/baize_pretrain_loop.log 2>/dev/null | awk '{print $6,$7,$5}'; tail -20 /tmp/baize_pretrain_loop.log 2>/dev/null | cut -c1-180
echo "== unbound/variable errors? =="; grep -aE 'unbound variable|line [0-9]+:' /tmp/baize_pretrain_loop.log 2>/dev/null | tail -5 | cut -c1-180
echo "== last_push file =="; ls -l --time-style=+%m-%d_%H:%M /tmp/baize_pretrain_last_push 2>/dev/null | awk '{print $6,$7,$5}'; cat /tmp/baize_pretrain_last_push 2>/dev/null | cut -c1-60
echo "== crontab/screen =="; crontab -l 2>/dev/null | head -5; screen -ls 2>&1 | head -8
echo "== relay procs =="; pgrep -af ops_relay_v2.sh | cut -c1-120
echo "== train side =="; pgrep -af 'torchrun' | head -3 | cut -c1-140
echo "== gpu =="; nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -8
echo "== master.log mtime =="; ls -l --time-style=+%m-%d_%H:%M /nas_train/app.e0031982/*/master.log 2>/dev/null | tail -3 | cut -c1-120
echo "== MEMORY mtime =="; ls -l --time-style=+%m-%d_%H:%M doc/BaiZe-ISEDA2027/run/MEMORY_PRETRAIN_2B.md 2>/dev/null | awk '{print $6,$7,$5}'
```

---

<!-- RUN_ID: 376 | TARGET: 17 -->## RUN_ID 376 — 🔴 harness 代投：只读诊断 .17 上 posttrain loop 是否停止（pretrain/data 已由 harness 直接查清）

> **背景**：pretrain（✅运行中，16 卡 100%）/ data（❌已死→harness 已重启，PID 2281169）已由 harness 直接 ssh `.12` 查清。posttrain 在 `.17`（GPU4-5），harness 无法 ssh 到 `.17`，故投递本只读诊断到 `.17` relay。
>
> **要求**：只读诊断——不 kill / 不重启 / 不改文件，每行 `cut -c1-140` 限长（避免撑爆 20000 字符输出额度）。逐项回报：
> 1. `baize_posttrain_loop.sh` 进程在不在（在 → etime / stat；不在 → loop_count=0）；
> 2. `/tmp/baize_posttrain_loop.log` 最后几行（最后 wake / 结果时间，判断心跳是否停在 12-31 00:06）；
> 3. `nvidia-smi` GPU 全表（重点 GPU4-5 是否仍被 posttrain 占用）；
> 4. `MEMORY_POSTTRAIN.md` 的 mtime（心跳是否停在 12-31 00:06）。

```text
echo "== now =="; hostname; date '+%F %T'; cat /proc/loadavg
echo "== posttrain loop =="; pgrep -af 'baize_posttrain_loop' | cut -c1-140; echo "loop_count=$(pgrep -fc baize_posttrain_loop.sh 2>/dev/null || true)"
echo "== posttrain log =="; ls -l --time-style=+%m-%d_%H:%M /tmp/baize_posttrain_loop.log 2>/dev/null | awk '{print $6,$7,$5}'; tail -12 /tmp/baize_posttrain_loop.log 2>/dev/null | cut -c1-180
echo "== nvidia-smi =="; nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null
echo "== MEMORY_POSTTRAIN mtime =="; ls -l --time-style=+%m-%d_%H:%M doc/BaiZe-ISEDA2027/run/MEMORY_POSTTRAIN.md 2>/dev/null | awk '{print $6,$7,$5}'
echo "== opencode/cline procs =="; pgrep -af 'opencode|cline' 2>/dev/null | grep -vE 'pgrep|bash -c|grep' | head -6 | cut -c1-140
```

---

<!-- RUN_ID: 375 | TARGET: 29 -->## RUN_ID 375 — 🔴 用户令：核实 4 个 benchmark 的官方 agent timeout，按需重跑（TB4.0 官方 8h，我们跑的是 1800s）

> **用户原话**：「TB4.0 规定 agent 单题 timeout 是多少秒，现在设置 1800s 是否有依据？」→ 已核实：**无依据，是漏配**。完整令文已写入 `BAIZE_HARNESS_TASK.md` 顶部（2027-01-01 令），本轮唤醒会作为 prompt 读到。**本 inbox 只做一件事：只读核实 + 回报，不要动脚本、不要起重跑。**
>
> **已核实的结论（运维侧）**：
> 1. **TB4.0 官方 = flat 8h = 28800s / task**（tbench.ai 官方博客原话；EvalScope 文档；task.toml `[agent] timeout_sec=28800`；我们 12-30 canary 已撞见过 `atrx-vep-crispr` expert_time_estimate=7.0h / timeout_sec=28800）。
> 2. **我们实际生效 = 1800s**：`launch_terminalbench_4h_tb40.sh` 全文 grep 不到 `TB_AGENT_TIMEOUT` ⇒ 落到 `terminalbench/agents/_base.py:83` 的默认 `os.environ.get("TB_AGENT_TIMEOUT","1800")` ⇒ 4 个 adapter 全走 `self._timeout = opts.timeout or TB_AGENT_TIMEOUT`。
> 3. **ADB 线 12-31 已踩过并修**（`launch_terminalbench_4h_adb.sh:88` export TB_AGENT_TIMEOUT=14400）；**TB4.0 与 TB2.1 两条线没修**。
> 4. **后果**：report 里 timeout 列 kimi·qiming 47/63、kimi·cline 32/63、kimi·opencode 33/63、kimi·pi 24/63；glm 19–30/63。`eval_terminalbench_4h_tb40.sh:42-43` 还把 `1800` 硬编码进归类文案。
>
> **本 RUN 要做的（只读，全部用限长输出）**：
> 1. **读本地 4 个数据集的 task.toml，取 `[agent] timeout_sec` 的实际值分布**（min/中位/max + 计数）：
>    - `~/terminal-bench-4.0/*/task.toml`（TB4.0，66 题）
>    - `~/terminal-bench/*/task.toml`（TB2.1，89 题）
>    - `~/deep-swe/tasks/*/task.toml`（DeepSWE，113 题）
>    - ADB 数据集目录（脚本里 `TB_DIR` 的取值，50 题）
> 2. **确认 DeepSWE 的 pier 启动有没有覆盖 timeout**：`launch_deepswe_full.sh` / `launch_deepswe_full_direct.sh` 里 grep 不到 timeout 参数 ⇒ 请确认 `pier run` 默认是否采用 task.toml 的 `[agent] timeout_sec`（有没有类似 harbor 的默认 1800）。可查 `pier run --help` / pier 版本源码里的 queue/agent timeout 默认值。**如果 pier 也有 1800 默认，那 DeepSWE 16 组同样是错的** —— 这个判断很关键，请明确回答「是 / 否 / 不确定 + 证据」。
> 3. **复核 `TB_AGENT_TIMEOUT` 在线上进程里实际是什么值**：`tr '\0' '\n' < /proc/$(pgrep -f 'harbor.*jobs_arm0.*tb40' | head -1)/environ | grep -i TB_AGENT_TIMEOUT` —— 有/没有、值是多少（这正是判定「1800 生效」的现场证据）。
> 4. 回报写到 `run/ops/outbox.md`（照现有格式：=== 分隔 + 逐项结果）。
>
> **不要**：kill 任何进程、改任何脚本、起重跑（这一步只核实，改脚本/重跑由 harness 线在本轮唤醒里按令执行）。

```text
echo "== now =="; hostname; date '+%F %T'
echo "== [1] TB4.0 task.toml [agent] timeout_sec 分布 =="
for d in "$HOME/terminal-bench-4.0" "$HOME/terminal-bench" "$HOME/deep-swe/tasks"; do
  if [ -d "$d" ]; then
    n=$(ls -d "$d"/*/ 2>/dev/null | wc -l)
    echo "-- $d (n=$n) --"
    grep -h -A2 '^\[agent\]' "$d"/*/task.toml 2>/dev/null | grep -o 'timeout_sec[[:space:]]*=[[:space:]]*[0-9.]*' | sort | uniq -c | sort -rn | head -12
  else
    echo "-- $d MISSING --"
  fi
done
echo "== [2] TB_AGENT_TIMEOUT 在线上 harbor 进程 environ =="
pid=$(pgrep -f 'harbor.*jobs_arm0.*tb40' | head -1); echo "pid=${pid:-none}"
[ -n "$pid" ] && tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep -i 'TB_AGENT_TIMEOUT\|TB_MODEL' | cut -c1-80
echo "== [3] DeepSWE pier 是否覆盖 timeout =="
ls -l "$HOME/deep-swe" 2>/dev/null | head -8
grep -n 'timeout' doc/BaiZe-ISEDA2027/run/harness/launch_deepswe_full.sh doc/BaiZe-ISEDA2027/run/harness/launch_deepswe_full_direct.sh 2>/dev/null | head -8
pier run --help 2>&1 | grep -i -A2 'timeout' | cut -c1-140 | head -20
echo "== [4] ADB dataset TB_DIR =="
grep -n 'TB_DIR' doc/BaiZe-ISEDA2027/run/harness/launch_terminalbench_4h_adb.sh 2>/dev/null | head -4
echo "== [5] 各 launch 脚本 TB_AGENT_TIMEOUT 命中 =="
grep -n 'TB_AGENT_TIMEOUT' doc/BaiZe-ISEDA2027/run/harness/launch_terminalbench_4h_tb40.sh doc/BaiZe-ISEDA2027/run/harness/launch_terminalbench_4h_newround.sh doc/BaiZe-ISEDA2027/run/harness/launch_terminalbench_4h_adb.sh 2>/dev/null | cut -c1-160
echo "== [6] _base.py 默认值 =="
grep -n 'TB_AGENT_TIMEOUT' doc/BaiZe-ISEDA2027/run/harness/terminalbench/agents/_base.py | head -5
echo "== [7] eval 脚本硬编码 1800 =="
grep -n '1800' doc/BaiZe-ISEDA2027/run/harness/eval_terminalbench_4h_tb40.sh | head -6
```text

---

<!-- RUN_ID: 374 | TARGET: 29 -->## RUN_ID 374 — 只读续查 .29：RUN 373 输出被截断（opencode cmdline 太长），改限长取全量

> **用户原话**：「安排 .29 的 ops 中继看看」（续）
>
> **RUN 373 已拿到**：`whag0pgpuap29` 18:49:22 exit=0 → **loop 活着**（PID 2004951 `bash .../baize_harness_loop.sh`）+ **有 opencode 在跑**（PID 2375001 `timeout -k 15 2400 ... opencode run --auto -m agi/deepseek-v4-pro-cloud ...`，把整份 TASK 提示词带进了 cmdline）。但那段 cmdline 把 20000 字符输出额度吃光了，后面 10 项没打出来。
>
> **要求**：仍然**只读**（不 kill / 不重启 / 不改文件），且**每行都 `cut -c1-120` 限长**，不要 `pgrep -af`（改用 `pgrep -f` + `ps -o ...`）。
> 重点回答：① opencode 那个进程从几点开始、ete 多久（是否超过 40min 超时阈值 / 是否僵死）；② `/tmp/baize_harness_loop.log` 最后几行写的是什么（最后的唤醒/结果时间）；③ 10-way arm7/8/9 的 predict 落盘数（对照 17:00：arm7 ds212/kimi103/glm209/flash147 · arm8 121/103/172/152 · arm9 44/90/76/44）；④ 近 30 分钟有没有新 json 落盘；⑤ run_single.py 还有几个在跑；⑥ gw_proxy 9170-9181 是否 LISTEN。

```text
echo "== now ==" ; date '+%F %T'; cat /proc/loadavg
echo "== harness loop ==" ; pgrep -f baize_harness_loop.sh | head -3 | while read p; do ps -o pid=,etime=,stat=,comm= -p "$p"; done
echo "== log ==" ; ls -l --time-style=+%m-%d_%H:%M /tmp/baize_harness_loop.log 2>/dev/null | awk '{print $6,$7,$5}'; tail -n 12 /tmp/baize_harness_loop.log 2>/dev/null | cut -c1-200
echo "== opencode/timeout ==" ; pgrep -f 'opencode run' | head -4 | while read p; do ps -o pid=,ppid=,etime=,stat=,lstart= -p "$p" | cut -c1-120; done
echo "== ops relay ==" ; pgrep -f ops_relay_v2.sh | head -3 | while read p; do ps -o pid=,etime= -p "$p"; done
echo "== run_single ==" ; echo "count=$(pgrep -fc run_single.py 2>/dev/null || true)"
echo "== gw_proxy ports up ==" ; ss -ltn 2>/dev/null | grep -cE ':91(7[0-9]|8[01]) '
echo "== pred counts ==" ; VF=doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full; ls -d $VF/predictions_ablate_arm[789]_* 2>/dev/null | while read d; do echo "$(basename $d): $(ls $d/*.json 2>/dev/null | wc -l)"; done
echo "== 近30min json ==" ; find $VF -maxdepth 2 -name '*.json' -mmin -30 2>/dev/null | wc -l
echo "== logs_multi ==" ; ls -lt --time-style=+%m-%d_%H:%M doc/BaiZe-ISEDA2027/run/harness/logs_multi/*/ablate_arm*.log 2>/dev/null | head -6 | awk '{print $6,$7}'
echo "== git log -1 ==" ; timeout 40 git log -1 --format='%h %ad %s' --date=format:'%m-%d %H:%M' 2>/dev/null | cut -c1-110
```

---



<!-- RUN_ID: 373 | TARGET: 29 -->## RUN_ID 373 — 🔴 用户令：只读诊断 .29 上 harness loop 是否卡死（17:00 后 1h45m 无心跳）

> **用户原话**：「安排 .29 的 ops 中继看看」
>
> **背景**：harness 线最后一次 wake 提交是 **2026-12-27 17:00:43**（`bb7cb54cd1`），此前每 4–8 分钟一次；到 18:45 已 **1h45m 无任何提交**（同刻 pretrain / posttrain / data / research 均正常在写）。怀疑某轮 opencode 跑满 40min（`AGENT_TIMEOUT=2400`）被 timeout 杀后 loop 卡住/退出，或 10-way arm7/8/9 的 predict 进程也一起停了。另注意：outbox 里 `.29`（`whag0pgpuap29`）最后一条回执是 **12-11 23:30 的 RUN 366**，此后 367/368/370/372 只有 `.12` 的条目。
>
> **要求**：**只读诊断——不要 kill、不要重启、不要改任何文件**（含 outbox 以外的一切文件）。输出写进 outbox 即可，我看完再决定要不要拉起。
> 1. `baize_harness_loop.sh` 进程在不在（在 → 看 etime + `/tmp/baize_harness_loop.log` 尾巴，卡在哪一行）；
> 2. `ops_relay_v2.sh` 还在不在（几个实例、etime）；
> 3. `opencode run` 有没有在跑（几个、etime）；
> 4. 10-way 的 `run_single.py` 还有几个在跑；
> 5. arm7/8/9 的 predict 落盘数（对照 17:00 最后一次记录：**arm7 ds212/kimi103/glm209/flash147 · arm8 121/103/172/152 · arm9 44/90/76/44**，各/500）；
> 6. gw_proxy 端口 9170–9181 是否 LISTEN；
> 7. 近 30 分钟有没有新 `*.json` 落盘（判断 10-way 还在不在推进）；
> 8. 如 loop 已死：**只在 outbox 里写出你建议的拉起命令，不要执行**。

```text
echo "== 0. host/time =="; hostname; date '+%F %T'; cat /proc/loadavg
echo "== 1. harness loop =="; pgrep -af baize_harness_loop.sh | head -5; echo "loop_count=$(pgrep -fc baize_harness_loop.sh 2>/dev/null || true)"
echo "== 2. ops relay =="; pgrep -af ops_relay_v2.sh | head -5
echo "== 3. loop log tail =="; ls -l --time-style=+%m-%d_%H:%M /tmp/baize_harness_loop.log 2>/dev/null; tail -n 25 /tmp/baize_harness_loop.log 2>/dev/null
echo "== 4. opencode run =="; pgrep -af 'opencode run' | head -3 | cut -c1-160; echo "opencode_count=$(pgrep -fc 'opencode run' 2>/dev/null || true)"
echo "== 5. run_single.py =="; echo "run_single_count=$(pgrep -fc 'run_single.py' 2>/dev/null || true)"; pgrep -af 'run_single.py' | head -3 | cut -c1-160
echo "== 6. gw_proxy listen 9170-9181 =="; ss -ltn 2>/dev/null | grep -E ':91(7[0-9]|8[01]) ' | awk '{print $4}' | sort | tr '\n' ' '; echo
echo "== 7. pred counts arm7/8/9 =="; VF=doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full; ls -d $VF/predictions_ablate_arm[789]_* 2>/dev/null | while read d; do echo "$(basename $d): $(ls $d/*.json 2>/dev/null | wc -l)"; done
echo "== 8. pred counts arm6(qwen) =="; ls -d $VF/predictions_ablate_arm6_* 2>/dev/null | while read d; do echo "$(basename $d): $(ls $d/*.json 2>/dev/null | wc -l)"; done
echo "== 9. 近30min新落盘 json =="; find $VF -maxdepth 2 -name '*.json' -mmin -30 2>/dev/null | wc -l
echo "== 10. logs_multi 最近改动 =="; ls -lt --time-style=+%m-%d_%H:%M doc/BaiZe-ISEDA2027/run/harness/logs_multi/*/ablate_arm*.log 2>/dev/null | head -8
echo "== 11. git log -3 =="; timeout 40 git log -3 --format='%h %ad %s' --date=format:'%m-%d %H:%M' 2>/dev/null | cut -c1-140
```

---


<!-- RUN_ID: 372 -->## RUN_ID 372 — 📢 通知 posttrain & vision：新检查点 hf_iter_600000 已就绪

> **新检查点路径**：`/nas_data/app.e0031982/models/baize2b/hf_iter_600000`
>
> **对 vision**：当前 RUN_ID 371（换 benchmark 重评 480k vs 580k）完成后，如需进一步对比可用 600k 重跑 MLLM 三阶段训练+评测。请 vision 自行判断是否纳入计划。
>
> **对 posttrain**：当前三 SFT 接近完成，请 posttrain 自行判断是否在当前批次完成后切换到 600k 进行后续实验。
>
> 此条为只读通知，无需 relay 执行 bash。

```text
echo "通知 posttrain & vision: 新 ckpt /nas_data/app.e0031982/models/baize2b/hf_iter_600000 已就绪"
```

---

<!-- RUN_ID: 370 -->## RUN_ID 370 — 📢 用户令：vision 用新 ckpt hf_iter_580000 重跑 MLLM 三阶段训练+评测

> **用户原话**：「我刚传了 580k，让 vision 用 580k 吧」
>
> **新检查点路径**：`/nas_data/app.e0031982/models/baize2b/hf_iter_580000`
>
> **要求**：
> 1. vision 线用 `hf_iter_580000` 作为 LLM 基座，重跑 MLLM 三阶段训练（Stage 1 projector → Stage 1.5 LoRA → Stage 2 instruct）
> 2. 训练完成后用同一套评测协议重跑全部 benchmark（MMStar / TextVQA / MMBench / VQAv2 / WaveView）
> 3. 与 480k 结果对比（Stage 2: MMStar 34% / TextVQA 47% / MMBench 33% / VQAv2 67% / WaveView 4.17%）
> 4. 架构不变：SigLIP-so400m-patch14-384 (frozen) → MLP projector → NemotronHForCausalLM, LoRA r=64 α=128
> 5. 负结果照写
>
> **GPU**：GPU7（当前空闲）

```text
echo "用户令 RUN_ID 370: vision 用 hf_iter_580000 重跑 MLLM 三阶段训练+评测"
```

---

<!-- RUN_ID: 369 -->## RUN_ID 369 — 📢 通知 posttrain：新检查点 hf_iter_580000 已就绪，请自行判断是否切换

> **新检查点路径**：`/nas_data/app.e0031982/models/baize2b/hf_iter_580000`
>
> pretrain 训练已产出新 ckpt（iter 580000），可供 posttrain 作为 SFT/RL 的基座。
> 当前 posttrain 正在跑：GPU4 balanced_distill_combined (24.7%) / GPU5 code-SFT (7.7%) / GPU6 570k SFT (15.6%)。
> 请 posttrain 自行判断：是否在当前批次完成后切换到 580k 进行后续实验，或继续用 570k/480k。
>
> 此条为只读通知，无需 relay 执行 bash。

```text
echo "通知 posttrain: 新 ckpt /nas_data/app.e0031982/models/baize2b/hf_iter_580000 已就绪，请自行判断是否切换"
```

---

<!-- RUN_ID: 368 -->## RUN_ID 368 — 🔴 用户令：蒸馏必须用强模型，不许用 MiniCPM5-2B

> **用户原话**：「蒸馏也不应该蒸馏 MiniCPM5-2B 啊，也应该蒸馏最牛的大模型比如 GLM-5.2 或者 Deepseek-V4-Pro」
>
> **问题**：posttrain 当前蒸馏 pipeline（PID 1267693）用 MiniCPM5-2B 生成 CoT 来蒸馏给 BaiZe-2B。
> MiniCPM5-2B 与 BaiZe-2B 同为 2B 级别，从同级模型蒸馏没有意义——蒸馏的价值在于从更强模型获取高质量 CoT。
>
> **要求**：
> 1. 立即停止当前用 MiniCPM5-2B 的蒸馏 pipeline
> 2. 改用强模型（GLM-5.2 / DeepSeek-V4-Pro 等大模型）生成 CoT 蒸馏数据
> 3. 用强模型生成的数据对 BaiZe-2B 做 SFT
>
> **落盘**：蒸馏数据 + SFT ckpt + L2 评测结果

```text
echo "用户令 RUN_ID 368: 停止 MiniCPM5-2B 蒸馏，改用 GLM-5.2/DeepSeek-V4-Pro 等强模型生成 CoT 蒸馏数据"
```

---

<!-- RUN_ID: 367 -->## RUN_ID 367 — 📢 通知 posttrain：BaiZe-2B 新检查点已就绪 hf_iter_570000

> **新检查点路径**：`/nas_data/app.e0031982/models/baize2b/hf_iter_570000`
>
> pretrain 训练已产出新 ckpt（iter 570000），可供 posttrain 作为正式 SFT/RL 的基座。
> 当前 posttrain 仍在用 MiniCPM5-2B 做 L2 六集方法探索（best=ck19 30.3%，目标 58.5%）。
> 请 posttrain 在下轮唤醒评估是否切换到新 ckpt 进行后续实验。
>
> 此条为只读通知，无需 relay 执行 bash。

```text
echo "通知 posttrain: 新 ckpt /nas_data/app.e0031982/models/baize2b/hf_iter_570000 已就绪"
```

---

<!-- RUN_ID: 366 -->## RUN_ID 366 — 只读：posttrain(.17) 的沙盒链路四跳探测（隧道 → 36.15 → MCP；不是直连 .75）

> 用户指正 2026-12-11 22:55：posttrain 在 `.17`，经 **36.15 的 MCP** 访问沙盒，**从无 .17→.75 的 SSH/HTTP 直连**。
> 本 RUN 只读：不 kill、不重启、不改配置。若 MCP 需要 `initialize`/session，先看返回码与响应头，再由 posttrain agent 用 MCP 客户端做真实工具调用。

```bash
set -u
IS17=0
hostname -I 2>/dev/null | tr ' ' '\n' | grep -qx '10.252.32.17' && IS17=1
case "$(hostname)" in *p17*) IS17=1 ;; esac
[ "$IS17" -eq 1 ] || { echo "SKIP: posttrain lives on .17 (host=$(hostname))"; echo "=== DONE 366 | $(date '+%F %T') ==="; exit 0; }
echo "[host] $(hostname) $(date '+%F %T')"
echo "== [1] listeners =="
ss -tlnp 2>/dev/null | grep -E ':(3333|8664|8653|8669|18888|9003|8097)\b' | cut -c1-150 || echo "  none"
echo "== [2] tunnel procs =="
pgrep -af 'ssh .*3333|ssh .*-L' 2>/dev/null | cut -c1-170
echo "== [3] tunnel hop (expect hfeg0tedaap02 = 36.15) =="
timeout 10 ssh -o BatchMode=yes -o StrictHostKeyChecking=no -p 3333 app.e0031982@127.0.0.1 hostname 2>&1 | head -3
echo "== [4] tcp probes (127.0.0.1) =="
for p in 3333 8664 8653 8669 18888 9003 8097; do
  if timeout 3 bash -c "echo > /dev/tcp/127.0.0.1/$p" 2>/dev/null; then echo "  $p OPEN"; else echo "  $p closed"; fi
done
echo "== [5] MCP tools/list (common paths) =="
for u in http://127.0.0.1:18888/mcp http://127.0.0.1:18888/sse http://127.0.0.1:18888/; do
  code=$(curl -m 5 -sS -o /tmp/_mcp366.out -w '%{http_code}' -X POST "$u" \
    -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
    -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}' 2>/dev/null || echo ERR)
  echo "  POST $u -> $code"
  head -c 260 /tmp/_mcp366.out 2>/dev/null | tr '\n' ' '; echo
done
echo "== [6] run_eval path (:8664) =="
code=$(curl -m 5 -sS -o /dev/null -w '%{http_code}' http://127.0.0.1:8664/ 2>/dev/null || echo ERR)
echo "  GET :8664/ -> $code"
echo "== [7] recent eval/posttrain logs =="
ls -lt /tmp/*posttrain* /tmp/*eval* 2>/dev/null | head -5 | awk '{print $6,$7,$8,$9}'
echo "=== DONE 366 | $(date '+%F %T') ==="
```

---


<!-- RUN_ID: 365 -->## RUN_ID 365 — 只读：取 RUN 364 的完整清单（outbox 被截断）+ 审计过滤口径自证

> 背景：RUN 364 在 `.29` 已执行完，但 relay 把 stdout **截断到 20000 字符**（`/tmp/cline_policy_*` 数百个文件把 [4]–[8] 挤掉）。
> 完整清单已由脚本落盘：`/tmp/harness_trace_verify_1211_doubao6x500.txt`。本 RUN **只读**、只输出摘要，不重复全量列表。

```bash
set -u
h=$(hostname 2>/dev/null || echo '?')
case "$h" in
  *ap29*) ;;
  *) echo "SKIP: traces on .29 (host=$h)"; echo "=== DONE 365 | $(date '+%F %T') ==="; exit 0 ;;
esac
echo "[host] $h $(date '+%F %T')"
T=/nas_inference/app.e0031982/harness_traces
D=doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full
TAG=1211_doubao6x500
F=/tmp/harness_trace_verify_$TAG.txt
echo "== [A] inventory file =="
[ -f "$F" ] && { wc -l "$F"; } || echo "MISSING $F"
echo "== [B] audit dir census =="
echo "zhulong_policy_dirs=$(ls -d /tmp/zhulong_policy_* 2>/dev/null | wc -l) cline_policy_dirs=$(ls -d /tmp/cline_policy_* 2>/dev/null | wc -l)"
echo "== [C] zhulong_policy aggregate (lines/tag_hits/ready/deny) =="
for f in /tmp/zhulong_policy_*/policy_audit.ndjson; do
  [ -f "$f" ] || continue
  printf '%s %s %s %s %s\n' "$(wc -l < "$f")" "$(grep -c -- "$TAG" "$f" 2>/dev/null || true)" "$(grep -c 'plugin.ready' "$f" 2>/dev/null || true)" "$(grep -c '"decision":"deny"' "$f" 2>/dev/null || true)" "$f"
done | awk '{l+=$1;t+=$2;r+=$3;d+=$4;n++} END{printf "files=%d lines=%d tag_hits=%d plugin_ready=%d deny=%d\n",n,l,t,r,d}'
echo "== [D] zhulong_policy top5 by lines =="
for f in /tmp/zhulong_policy_*/policy_audit.ndjson; do
  [ -f "$f" ] || continue
  printf '%s %s %s\n' "$(wc -l < "$f")" "$(grep -c -- "$TAG" "$f" 2>/dev/null || true)" "$f"
done | sort -rn | head -5
echo "== [E] audit sample lines (key census) =="
for f in $(ls -t /tmp/zhulong_policy_*/policy_audit.ndjson 2>/dev/null | head -1) $(ls -t /tmp/cline_policy_*/policy_audit.ndjson 2>/dev/null | head -1); do
  [ -f "$f" ] || continue
  echo "-- $f (mtime $(date -r "$f" '+%F %T'))"
  head -2 "$f" | cut -c1-260
done
echo "== [F] per-arm token census on newest 2 traces =="
for arm in 0 1 2 3 4 5; do
  for d in "$T"/cline_data_ablate_${arm}_"$TAG" "$T"/cline_data_ablate_arm${arm}_"$TAG" "$T"/qiming_arm${arm}_sessions_"$TAG"; do
    [ -d "$d" ] || continue
    find "$d" -name '*.messages.json' -printf '%T@ %p\n' 2>/dev/null | sort -rn | head -2 | cut -d' ' -f2- > /tmp/_t365.txt
    while read -r f2; do
      [ -f "$f2" ] || continue
      printf 'arm%s case=%s rac=%s run_commands=%s re=%s th=%s\n' "$arm" "$(basename "$(dirname "$(dirname "$f2")")")" \
        "$(grep -o 'run_approved_command' "$f2" 2>/dev/null | wc -l)" \
        "$(grep -o 'run_commands' "$f2" 2>/dev/null | wc -l)" \
        "$(grep -o 'reasoning_effort' "$f2" 2>/dev/null | wc -l)" \
        "$(grep -o '"thinking"' "$f2" 2>/dev/null | wc -l)"
    done < /tmp/_t365.txt
  done
done
echo "== [G] sections [4]-[8] from inventory (head 60) =="
[ -f "$F" ] && sed -n '/== \[4\] per-arm newest 3/,$p' "$F" | head -60
echo "== [H] predictions counts =="
for d in "$D"/predictions_ablate_*_"$TAG" "$D"/qiming_arm*_sessions_"$TAG"; do
  [ -d "$d" ] || continue
  printf '%s=%s\n' "$(basename "$d")" "$(ls "$d"/*.json 2>/dev/null | wc -l)"
done
echo "=== DONE 365 | $(date '+%F %T') ==="
```

---


<!-- RUN_ID: 364 -->## RUN_ID 364 — 只读清点：6×500 的 trace / policy audit / 工具名计数（供 policy+thinking 抽查）

> 用户令 2026-12-11 22:35「抽查 trace 验证 policy 与 thinking level 配置」。从 `.29` 执行；**只读**：不 kill、不改配置、不打断 predict。
> 产出候选样本清单 `/tmp/harness_trace_verify_1211_doubao6x500.txt`，harness 据此做语义核验并出 HTML 简报。

```bash
set -u
h=$(hostname 2>/dev/null || echo '?')
case "$h" in
  *ap29*) ;;
  *) echo "SKIP: traces on .29 (host=$h)"; echo "=== DONE 364 | $(date '+%F %T') ==="; exit 0 ;;
esac
echo "[host] $h $(date '+%F %T')"
T=/nas_inference/app.e0031982/harness_traces
TAG=1211_doubao6x500
OUT=/tmp/harness_trace_verify_$TAG.txt
: > "$OUT"
echo "== [1] trace roots matching tag ==" | tee -a "$OUT"
ls -d "$T"/*"$TAG"* 2>/dev/null | sed 's/^/  /' | tee -a "$OUT"
echo "== [2] per-root counts (sessions dirs / messages.json) ==" | tee -a "$OUT"
for d in "$T"/*"$TAG"*; do
  [ -d "$d" ] || continue
  s=$(find "$d" -maxdepth 3 -type d -name sessions 2>/dev/null | wc -l)
  m=$(find "$d" -name '*.messages.json' 2>/dev/null | wc -l)
  printf '  %s sessions=%s messages=%s\n' "$(basename "$d")" "$s" "$m" | tee -a "$OUT"
done
echo "== [3] policy audit files (/tmp) =="
for f in /tmp/*policy*/policy_audit.ndjson; do
  [ -f "$f" ] || continue
  printf '  %s lines=%s tag_hits=%s plugin_ready=%s deny=%s\n' \
    "$f" "$(wc -l < "$f")" "$(grep -c -- "$TAG" "$f" 2>/dev/null || true)" \
    "$(grep -c 'plugin.ready' "$f" 2>/dev/null || true)" "$(grep -c '"decision":"deny"' "$f" 2>/dev/null || true)"
done
echo "== [4] per-arm newest 3 *.messages.json ==" | tee -a "$OUT"
for arm in 0 1 2 3 4 5; do
  found=0
  for d in "$T"/cline_data_ablate_${arm}_"$TAG" "$T"/cline_data_ablate_arm${arm}_"$TAG" "$T"/qiming_arm${arm}_sessions_"$TAG"; do
    [ -d "$d" ] || continue
    found=1
    echo "  -- $(basename "$d")" | tee -a "$OUT"
    find "$d" -name '*.messages.json' -printf '%T@ %p %s\n' 2>/dev/null | sort -rn | head -3 | \
      while read -r ts p sz; do echo "     size=$sz $p" | tee -a "$OUT"; done
  done
  [ "$found" = 0 ] && echo "  -- arm$arm: NO DIR MATCHING *$TAG*" | tee -a "$OUT"
done
echo "== [5] tool-name counts on newest 2 traces/arm ==" | tee -a "$OUT"
for arm in 0 1 2 3 4 5; do
  for d in "$T"/cline_data_ablate_${arm}_"$TAG" "$T"/cline_data_ablate_arm${arm}_"$TAG" "$T"/qiming_arm${arm}_sessions_"$TAG"; do
    [ -d "$d" ] || continue
    find "$d" -name '*.messages.json' -printf '%T@ %p\n' 2>/dev/null | sort -rn | head -2 | cut -d' ' -f2- > /tmp/_t364_files.txt
    while read -r f; do
      [ -f "$f" ] || continue
      rac=$(grep -o 'run_approved_command' "$f" 2>/dev/null | wc -l)
      rc=$(grep -o 'run_commands' "$f" 2>/dev/null | wc -l)
      re=$(grep -o 'reasoning_effort' "$f" 2>/dev/null | wc -l)
      th=$(grep -o '"thinking"' "$f" 2>/dev/null | wc -l)
      printf '  arm%s case=%s rac=%s run_commands=%s reasoning_effort=%s thinking=%s\n' \
        "$arm" "$(basename "$(dirname "$(dirname "$f")")")" "$rac" "$rc" "$re" "$th" | tee -a "$OUT"
    done < /tmp/_t364_files.txt
  done
done
echo "== [6] audit hits by arm (tag-filtered) ==" | tee -a "$OUT"
for f in /tmp/*policy*/policy_audit.ndjson; do
  [ -f "$f" ] || continue
  for arm in 0 1 2 3 4 5; do
    n=$(grep -cE "ablate[_-]${arm}[_-].*${TAG}" "$f" 2>/dev/null || true)
    [ "${n:-0}" != "0" ] && printf '  %s arm%s hits=%s\n' "$f" "$arm" "$n" | tee -a "$OUT"
  done
done
echo "== [7] qiming arm5 sample meta/transcript ==" | tee -a "$OUT"
d="$T/qiming_arm5_sessions_$TAG"
[ -d "$d" ] && find "$d" -maxdepth 4 \( -name 'meta.json' -o -name 'transcript.json' \) -printf '%T@ %p %s\n' 2>/dev/null | sort -rn | head -4 | cut -d' ' -f2- | sed 's/^/  /' | tee -a "$OUT"
echo "== [8] rows written: $(wc -l < "$OUT") → $OUT"
echo "=== DONE 364 | $(date '+%F %T') ==="
```

---


<!-- RUN_ID: 363 -->## RUN_ID 363 — 只读测 6×500 吞吐并直接算 ETA（每臂窗口法 + 全程均速法 + 总收口）

> 用户令 2026-12-11 22:15「安排 harness 给个 ETA」。从 `.29` 执行；**只读**：不 kill、不重启、不改配置、不打断 predict。
> 采样窗口 300 s。总收口 = **最慢臂**（6 臂并行，不是总计数线性外推）。结果由 relay 落 outbox，harness 下个 wake 抄进 MEMORY。

```bash
set -u
h=$(hostname 2>/dev/null || echo '?')
case "$h" in
  *ap29*) ;;
  *) echo "SKIP: 6x500 predict runs on .29 (host=$h)"; echo "=== DONE 363 | $(date '+%F %T') ==="; exit 0 ;;
esac
echo "[host] $h $(date '+%F %T')"
R=/nas_train/app.e0031982/code/super_intelligence_2035
[ -d "$R" ] || R=/nas_data/app.e0031982/code/super_intelligence_2035
cd "$R" 2>/dev/null || { echo NO_REPO; echo "=== DONE 363 | $(date '+%F %T') ==="; exit 0; }
D=doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full
TAG=1211_doubao6x500
cnt() {
  for d in "$D"/predictions_ablate_*_"$TAG" "$D"/qiming_arm*_sessions_"$TAG"; do
    [ -d "$d" ] || continue
    b=$(basename "$d")
    a=$(printf '%s' "$b" | sed -e 's/^predictions_ablate_//' -e 's/^qiming_arm//' -e "s/_sessions_$TAG\$//" -e "s/_$TAG\$//" -e 's/^arm//')
    n=$(ls "$d"/*.json 2>/dev/null | wc -l)
    printf '%s %s\n' "$a" "$n"
  done | awk '{ c[$1]++; if ($2+0 > m[$1]) m[$1]=$2+0 }
               END { for (k in c) { if (c[k]>1) printf "(warn: %d dirs for arm%s, using max)\n", c[k], k > "/dev/stderr"; print k, m[k] } }' \
       | sort -n -k1,1
}
echo "== [1] t0 $(date '+%F %T') =="
cnt | tee /tmp/eta363_t0.txt
echo "== [2] sleep 300s =="
sleep 300
echo "== [3] t1 $(date '+%F %T') =="
cnt | tee /tmp/eta363_t1.txt
echo "== [4] predict procs + elapsed anchor =="
pgrep -af 'run_verified_full\.py predict' 2>/dev/null | cut -c1-130
E=$(for p in $(pgrep -f 'run_verified_full\.py predict'); do ps -o etimes= -p "$p" 2>/dev/null; done | tr -d ' ' | sort -n | tail -1)
[ -z "${E:-}" ] && E=0
echo "elapsed_anchor_s=$E ($(awk -v e="$E" 'BEGIN{printf "%.1f", e/60}') min)"
echo "== [5] per-arm ETA (window 300s | all-time) =="
awk -v E="$E" '
NR==FNR { c0[$1]=$2; next }
{ a=$1; c1=$2; d=c1-c0[a]; rem=500-c1;
  w=(d>0)? rem*300/d : -1;
  al=(E>0 && c1>0)? rem*E/c1 : -1;
  printf "arm%s done=%d/500 delta=%d/300s win_rate=%.2f/min win_ETA_min=%d alltime_rate=%.2f/min alltime_ETA_min=%d\n", a, c1, d, d/5.0, w, (E>0? c1*60.0/E : 0), al
}' /tmp/eta363_t0.txt /tmp/eta363_t1.txt
echo "== [6] OVERALL (slowest arm governs) =="
awk -v E="$E" '
NR==FNR { c0[$1]=$2; next }
{ a=$1; c1=$2; d=c1-c0[a]; rem=500-c1;
  w=(d>0)? rem*300/d : 0;
  al=(E>0 && c1>0)? rem*E/c1 : 0;
  if (w>mw) {mw=w; mwa=a}
  if (al>ma) {ma=al; maa=a}
  tot+=c1 }
END { printf "total=%d/3000 slowest_win_arm=%s win_ETA_min=%d slowest_alltime_arm=%s alltime_ETA_min=%d\n", tot, mwa, mw, maa, ma }' /tmp/eta363_t0.txt /tmp/eta363_t1.txt | tee /tmp/eta363_overall.txt
MW=$(sed -n 's/.*win_ETA_min=\([0-9-]*\).*/\1/p' /tmp/eta363_overall.txt)
MA=$(sed -n 's/.*alltime_ETA_min=\([0-9-]*\).*/\1/p' /tmp/eta363_overall.txt)
[ "${MW:-0}" -gt 0 ] && echo "window_ETA_wallclock=$(date -d "+$MW minutes" '+%F %H:%M')"
[ "${MA:-0}" -gt 0 ] && echo "alltime_ETA_wallclock=$(date -d "+$MA minutes" '+%F %H:%M')"
echo "== [7] eval/report procs =="
pgrep -af 'eval_doubao_6x500|gen_report_6way' 2>/dev/null | cut -c1-140
echo "=== DONE 363 | $(date '+%F %T') ==="
```

---


<!-- RUN_ID: 362 -->## RUN_ID 362 — 只读测吞吐：10×100 当前计数 + 120s 增量（用于 ETA）

> 仅 .29；不改文件、不启停进程。

```bash
set -u
h=$(hostname 2>/dev/null || echo '?')
case "$h" in
  *ap29*) ;;
  *) echo "SKIP: predict runs on .29 (host=$h)"; echo "=== DONE 362 | $(date '+%F %T') ==="; exit 0 ;;
esac
echo "[host] $h $(date '+%F %T')"
R=/nas_train/app.e0031982/code/super_intelligence_2035
[ -d "$R" ] || R=/nas_data/app.e0031982/code/super_intelligence_2035
cd "$R" 2>/dev/null || { echo NO_REPO; exit 0; }
D=doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full
cnt() {
  for d in "$D"/predictions_ablate_*_doubao10x100; do
    [ -d "$d" ] || continue
    printf '%s=%s ' "$(basename "$d" | sed 's/predictions_ablate_//;s/_doubao10x100//')" "$(ls "$d"/*.json 2>/dev/null | wc -l)"
  done
  echo
}
echo "== [1] t0 counts =="; cnt
echo "== [2] live procs =="
echo "predict=$(pgrep -fc 'run_verified_full.py predict' 2>/dev/null || echo 0) run_single=$(pgrep -fc 'run_single.py' 2>/dev/null || echo 0)"
pgrep -af 'run_single.py' 2>/dev/null | sed -n '1,12p' | cut -c1-170
echo "== [3] 120s throughput =="
sleep 120
echo "== [4] t1 counts =="; cnt
echo "== [5] progress mtimes =="
ls -lt "$D"/reports/progress_ablate_*doubao10x100*.json 2>/dev/null | head -6 | awk '{print $6,$7,$8,$9}'
echo "== [6] eval/report =="
pgrep -af 'eval_doubao_10x100|gen_report_10way_doubao' 2>/dev/null | cut -c1-150
echo "=== DONE 362 | $(date '+%F %T') ==="
```

---

<!-- RUN_ID: 361 -->## RUN_ID 361 — 只读复核：deepseek loop 是否真正跑起来（loop/agent/日志/模型/提交）

> 承接 RUN 360（29 上 MODEL 已切 agi/deepseek-v4-pro-cloud）。不启停任何进程。

```text
set -u
h=$(hostname 2>/dev/null || echo '?')
case "$h" in
  *ap29*) ;;
  *) echo "SKIP: harness loop lives on .29 (host=$h)"; echo "=== DONE 361 | $(date '+%F %T') ==="; exit 0 ;;
esac
echo "[host] $h $(date '+%F %T')"
R=/nas_train/app.e0031982/code/super_intelligence_2035
[ -d "$R" ] || R=/nas_data/app.e0031982/code/super_intelligence_2035
cd "$R" 2>/dev/null || { echo NO_REPO; exit 0; }
echo "== [1] loop/agent =="
pgrep -af 'baize_harness_loop.sh' | cut -c1-160
pgrep -af 'opencode run --auto' | cut -c1-200 | head -5
echo "== [2] log tail =="
tail -45 /tmp/baize_harness_loop.log | cut -c1-200
echo "== [3] model evidence =="
echo "deepseek_mentions=$(grep -c 'deepseek-v4-pro-cloud' /tmp/baize_harness_loop.log 2>/dev/null || echo 0)"
grep -n 'build ·' /tmp/baize_harness_loop.log 2>/dev/null | tail -3 | cut -c1-160
grep -nE 'Too Many Requests|额度已用完|Error:' /tmp/baize_harness_loop.log 2>/dev/null | tail -5 | cut -c1-200
echo "== [4] memory/git =="
ls -l --time-style=+%F_%T doc/BaiZe-ISEDA2027/run/MEMORY_HARNESS.md | awk '{print $6,$7}'
sed -n '1,8p' doc/BaiZe-ISEDA2027/run/MEMORY_HARNESS.md | cut -c1-200
git log -3 --format='%h %ad %s' --date=format:'%H:%M'
echo "== [5] predict =="
echo "predict_procs=$(pgrep -fc 'run_verified_full.py predict' 2>/dev/null || echo 0) run_single=$(pgrep -fc 'run_single.py' 2>/dev/null || echo 0)"
for d in doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full/predictions_ablate_*_doubao10x100; do [ -d "$d" ] || continue; echo "  $(basename "$d")=$(ls "$d"/*.json 2>/dev/null | wc -l)"; done
echo "=== DONE 361 | $(date '+%F %T') ==="
```

---

<!-- RUN_ID: 360 -->## RUN_ID 360 — 仅 .29：把 harness loop 编排模型 glm-5.2 → agi/deepseek-v4-pro-cloud 并重启

> 依据 RUN_ID 359：`agi/deepseek-v4-pro-cloud` canary rc=0/PONG；`agi-gateway/...` rc=1 不可用。
> 安全：先备份 loop 脚本；只杀 harness loop + 其 opencode（按 BAIZE_HARNESS_TASK 匹配）；`.12` 直接 SKIP。

```text
set -u
h=$(hostname 2>/dev/null || echo '?')
case "$h" in
  *ap29*) ;;
  *) echo "SKIP: harness loop lives on .29 (host=$h)"; echo "=== DONE 360 | $(date '+%F %T') ==="; exit 0 ;;
esac
echo "[host] $h $(date '+%F %T')"
R=/nas_train/app.e0031982/code/super_intelligence_2035
[ -d "$R" ] || R=/nas_data/app.e0031982/code/super_intelligence_2035
cd "$R" 2>/dev/null || { echo NO_REPO; exit 0; }
F=doc/BaiZe-ISEDA2027/run/baize_harness_loop.sh
TS=$(date '+%Y%m%d_%H%M%S')
echo "== [1] backup + switch MODEL =="
cp -a "$F" "$F.bak.deepseek.$TS" && echo "backup=$F.bak.deepseek.$TS"
sed -i 's|^MODEL="agi/glm-5.2"|MODEL="agi/deepseek-v4-pro-cloud"|' "$F"
grep -n '^MODEL=' "$F"
echo "== [2] stop old loop/agent =="
pgrep -af 'baize_harness_loop.sh' | cut -c1-150
pkill -f 'opencode run --auto.*BAIZE_HARNESS_TASK' 2>/dev/null || true
pkill -f 'baize_harness_loop.sh' 2>/dev/null || true
sleep 3
pkill -KILL -f 'baize_harness_loop.sh' 2>/dev/null || true
pkill -KILL -f 'opencode run --auto.*BAIZE_HARNESS_TASK' 2>/dev/null || true
sleep 2
echo "remaining_loop=$(pgrep -fc 'baize_harness_loop.sh' 2>/dev/null || echo 0) remaining_agent=$(pgrep -fc 'opencode run --auto.*BAIZE_HARNESS_TASK' 2>/dev/null || echo 0)"
mv /tmp/baize_harness_loop.log /tmp/baize_harness_loop.glm.log 2>/dev/null || true
echo "== [3] start new loop =="
setsid bash "$F" > /tmp/baize_harness_loop.log 2>&1 < /dev/null &
NP=$!
echo "new_pid=$NP"
sleep 8
ps -p "$NP" -o pid,etimes,args | cut -c1-160
sleep 25
tail -14 /tmp/baize_harness_loop.log | cut -c1-190
echo "== [4] commit script change =="
git add -- "$F"
if git diff --cached --quiet; then
  echo "nothing to commit"
else
  git commit -m "ops: harness loop model -> agi/deepseek-v4-pro-cloud (glm-5.2 quota 429 workaround)" >/dev/null 2>&1 && echo committed || echo commit_failed
fi
for i in 1 2 3; do
  if git push origin main >/dev/null 2>&1; then echo "push_ok"; break; fi
  echo "push_retry_$i"
  sleep 3
  git pull --rebase --autostash origin main >/dev/null 2>&1 || git rebase --abort >/dev/null 2>&1 || true
done
echo "=== DONE 360 | $(date '+%F %T') ==="
```

---

<!-- RUN_ID: 359 -->## RUN_ID 359 — 只读预检：.29 opencode provider/模型 + deepseek canary（不打印 key、不改文件）

> 目的：确认能否把 harness 编排模型从 agi/glm-5.2 换成 deepseek-v4-pro-cloud。
> 🚫 只读：不重启 loop、不改配置、不 kill。

```text
set -u
echo "[host] $(hostname) $(date '+%F %T')"
CFG=$HOME/.config/opencode/opencode.json
echo "== [1] opencode config (REDACTED) =="
python3 - <<'PY'
import json, os
p = os.path.expanduser('~/.config/opencode/opencode.json')
try:
    d = json.load(open(p))
except Exception as e:
    print('ERR', e); raise SystemExit
def red(o):
    if isinstance(o, dict):
        return {k: ('***' if any(s in k.lower() for s in ('key','token','secret','password')) else red(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [red(x) for x in o]
    return o
print(json.dumps(red(d), indent=1)[:3500])
PY
echo "== [2] models =="
timeout 25 opencode models 2>&1 | head -30
echo "== [3] MODEL line =="
grep -n '^MODEL=' /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_harness_loop.sh 2>/dev/null
echo "== [4] canary =="
for M in agi/deepseek-v4-pro-cloud agi-gateway/deepseek-v4-pro-cloud; do
  echo "-- $M --"
  out=$(env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY timeout -k 5 75 nice -n 19 opencode run --auto -m "$M" "只回复 PONG" </dev/null 2>&1); rc=$?
  echo "rc=$rc"
  printf '%s\n' "$out" | tail -4 | cut -c1-180
done
echo "=== DONE 359 | $(date '+%F %T') ==="
```

---

<!-- RUN_ID: 358 -->## RUN_ID 358 — 只读探 harness 状态（loop / predict 进度 / eval / 推送；不启停任何进程）

> 目的：确认为何 19:21 后 harness 零提交；10×100 是否仍在推进。
> 🚫 只读：不 kill、不重启、不改配置、不删数据。

```text
set -u
echo "[host] $(hostname) $(date '+%F %T')"
R=/nas_train/app.e0031982/code/super_intelligence_2035
[ -d "$R" ] || R=/nas_data/app.e0031982/code/super_intelligence_2035
cd "$R" 2>/dev/null || { echo NO_REPO; exit 0; }
echo "== [1] repo =="
git log -1 --format='%h %ad %s' --date=iso
echo "unpushed=$(git rev-list --count origin/main..HEAD 2>/dev/null || echo '?')"
git status --porcelain 2>/dev/null | head -15
echo "== [2] harness procs =="
ps -eo pid,etimes,args | grep -E '[b]aize_harness_loop|[h]arness_loop\.sh' | cut -c1-170
echo "predict_procs=$(pgrep -fc 'run_verified_full.py predict' 2>/dev/null || echo 0) run_single_procs=$(pgrep -fc 'run_single.py' 2>/dev/null || echo 0)"
pgrep -af 'opencode run --auto' 2>/dev/null | grep -iE 'harness|swebench|verified' | cut -c1-150 | head -3
echo "== [3] harness logs =="
ls -lt /tmp/*harness* 2>/dev/null | head -6
tail -10 /tmp/baize_harness_loop.log 2>/dev/null | cut -c1-190
echo "== [4] 10x100 predictions =="
for d in doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full/predictions_ablate_*_doubao10x100; do
  [ -d "$d" ] || continue
  n=$(ls "$d"/*.json 2>/dev/null | wc -l)
  echo "  $(basename "$d") json=$n"
done
ls -lt doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full/reports/progress_ablate_*doubao10x100*.json 2>/dev/null | head -10 | awk '{print $6,$7,$8,$9}'
echo "== [5] eval/report =="
pgrep -af 'eval_doubao_10x100|gen_report_10way_doubao' 2>/dev/null | cut -c1-150
ls -lt doc/BaiZe-ISEDA2027/run/reports/*doubao*10way* doc/BaiZe-ISEDA2027/reports/*doubao*10way* 2>/dev/null | head -4 | awk '{print $6,$7,$8,$9}'
echo "== [6] MEMORY =="
ls -l --time-style=+%F_%T doc/BaiZe-ISEDA2027/run/MEMORY_HARNESS.md 2>/dev/null | awk '{print $6,$7}'
sed -n '1,10p' doc/BaiZe-ISEDA2027/run/MEMORY_HARNESS.md 2>/dev/null | cut -c1-200
echo "== [7] ops =="
for f in doc/BaiZe-ISEDA2027/run/ops/.last_run_id doc/BaiZe-ISEDA2027/run/ops/.last_run_id.12 doc/BaiZe-ISEDA2027/run/ops/.last_run_id.17; do echo "$f=$(cat "$f" 2>/dev/null)"; done
head -2 doc/BaiZe-ISEDA2027/run/ops/inbox.md | cut -c1-120
echo "== [8] system =="
uptime
df -h /nas_train /nas_data 2>/dev/null | tail -3
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -8
echo "=== DONE 358 | $(date '+%F %T') ==="
```

---

<!-- RUN_ID: 357 -->## RUN_ID 357 — 从 .12 ssh 探 .17 的 vision/posttrain loop 是否存活（只读，不动任何进程）

```text
set -u
H=$(hostname 2>/dev/null || echo '?')
echo "[0] host=$H date=$(date '+%F %T')"
echo "== [1] ssh probe 10.252.32.17 =="
if timeout 25 ssh -o BatchMode=yes -o ConnectTimeout=6 -o StrictHostKeyChecking=no 10.252.32.17 'hostname; echo "--loops--"; ps -eo pid,etimes,args | grep -E "[b]aize_(posttrain|vision)_loop\.sh" | cut -c1-120; echo "--opencode--"; pgrep -af "opencode run --auto" | cut -c1-90; echo "--vision-log--"; tail -4 /tmp/baize_vision_loop.log 2>/dev/null | cut -c1-140; echo "--posttrain-log--"; tail -4 /tmp/baize_posttrain_loop.log 2>/dev/null | cut -c1-140; echo "--gpu--"; nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -8; echo "--scripts--"; cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null && for f in doc/BaiZe-ISEDA2027/run/baize_posttrain_loop.sh doc/BaiZe-ISEDA2027/run/vision/vision_line_commit.sh; do echo "$f apply3=$(grep -c "apply -3" "$f" 2>/dev/null)"; done' 2>&1 | cut -c1-170; then
  echo "SSH_PROBE_OK"
else
  echo "SSH_PROBE_FAILED (BatchMode/无密钥/网络)"
fi
echo "=== DONE | $(date '+%F %T') ==="
```

<!-- RUN_ID: 356 -->## RUN_ID 356 — 清理误起的 loop 留下的 .bak.ops* 垃圾文件（并复核脚本仍是修复版）

```text
set -u
H=$(hostname 2>/dev/null || echo '?')
echo "[0] host=$H date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || { echo NO_GIT_ROOT; exit 0; }
REL=doc/BaiZe-ISEDA2027/run

echo "== [1] list junk =="
ls -l "$REL"/baize_posttrain_loop.sh.bak.ops* "$REL"/vision/vision_line_commit.sh.bak.ops* 2>/dev/null || echo "none"

echo "== [2] remove junk =="
rm -f "$REL"/baize_posttrain_loop.sh.bak.ops* "$REL"/vision/vision_line_commit.sh.bak.ops*
ls -l "$REL"/baize_posttrain_loop.sh.bak.ops* "$REL"/vision/vision_line_commit.sh.bak.ops* 2>/dev/null || echo "clean-none-left"

echo "== [3] verify scripts still fixed =="
for f in "$REL/baize_posttrain_loop.sh" "$REL/vision/vision_line_commit.sh"; do
  echo "$f apply3=$(grep -c 'apply -3' "$f")"
done

echo "== [4] stray loops (should be none) =="
ps -eo pid,etimes,args | grep -E '[b]aize_(posttrain|vision)_loop\.sh' | cut -c1-110 || echo "no-loop-proc"
echo "=== DONE | $(date '+%F %T') ==="
```

<!-- RUN_ID: 355 -->## RUN_ID 355 — 还原 vision 助手（已被 1c8ad25080 回写成旧版）+ 清 .29 的误起 loop

```text
set -u
H=$(hostname 2>/dev/null || echo '?')
echo "[0] host=$H date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || { echo NO_GIT_ROOT; exit 0; }
REL=doc/BaiZe-ISEDA2027/run

echo "== [1] restore auto-commit scripts from origin/main (verify BEFORE writing) =="
timeout 60 git fetch origin main >/dev/null 2>&1 || echo FETCH_FAILED
for f in "$REL/baize_posttrain_loop.sh" "$REL/vision/vision_line_commit.sh"; do
  if timeout 30 git show "origin/main:$f" > "$f.new" 2>/dev/null && grep -q 'apply -3' "$f.new"; then
    cp -a "$f" "$f.bak.ops355" 2>/dev/null
    mv "$f.new" "$f"
    echo "RESTORED $f apply3=$(grep -c 'apply -3' "$f")"
  else
    echo "SKIP_RESTORE $f (origin blob lacks apply-3 / fetch failed)"; rm -f "$f.new"
  fi
done

case "$H" in
  *ap12*|*ap29*)
    echo "== [2] host=$H : kill stray loops (started by 353) =="
    ps -eo pid,etimes,args | grep -E '[b]aize_(posttrain|vision)_loop\.sh' | cut -c1-120 || echo "none-before"
    pkill -f baize_vision_loop.sh 2>/dev/null; sleep 2; pkill -KILL -f baize_vision_loop.sh 2>/dev/null
    pkill -f baize_posttrain_loop.sh 2>/dev/null; sleep 2; pkill -KILL -f baize_posttrain_loop.sh 2>/dev/null
    sleep 2
    echo "-- after kill --"
    ps -eo pid,etimes,args | grep -E '[b]aize_(posttrain|vision)_loop\.sh' | cut -c1-120 || echo "clean-none"
    ;;
  *)
    echo "== [2] host=$H : diagnostics only (never kill/start here) =="
    ps -eo pid,etimes,args | grep -E '[b]aize_(posttrain|vision)_loop\.sh' | cut -c1-120 || echo "no loop proc"
    pgrep -af 'opencode run --auto' | cut -c1-100 || echo "no opencode"
    ;;
esac

echo "== [3] final content check =="
for f in "$REL/baize_posttrain_loop.sh" "$REL/vision/vision_line_commit.sh"; do
  echo "$f apply3=$(grep -c 'apply -3' "$f") sha256=$(sha256sum "$f" | cut -c1-16)"
done
echo "=== DONE | $(date '+%F %T') ==="
```

<!-- RUN_ID: 354 -->## RUN_ID 354 — 纠正 353 的机器误判：非 .17 主机杀掉误起的 loop；.17 只补起不重启

```text
set -u
H=$(hostname 2>/dev/null || echo '?')
echo "[0] host=$H date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || { echo NO_GIT_ROOT; exit 0; }
REL=doc/BaiZe-ISEDA2027/run

echo "== [1] restore auto-commit scripts from origin/main (verify content BEFORE writing) =="
timeout 60 git fetch origin main >/dev/null 2>&1 || echo FETCH_FAILED
for f in "$REL/baize_posttrain_loop.sh" "$REL/vision/vision_line_commit.sh"; do
  if timeout 30 git show "origin/main:$f" > "$f.new" 2>/dev/null && grep -q 'apply -3' "$f.new"; then
    cp -a "$f" "$f.bak.ops354" 2>/dev/null
    mv "$f.new" "$f"
    echo "RESTORED $f apply3=$(grep -c 'apply -3' "$f")"
  else
    echo "SKIP_RESTORE $f (blob lacks apply-3 / fetch failed)"; rm -f "$f.new"
  fi
done

case "$H" in
  *ap12*|*ap29*)
    echo "== [2] host=$H : kill stray loops wrongly started by RUN_ID 353 =="
    ps -eo pid,etimes,args | grep -E '[b]aize_(posttrain|vision)_loop\.sh' | cut -c1-120 || echo "none-before"
    pkill -f baize_vision_loop.sh 2>/dev/null; sleep 2; pkill -KILL -f baize_vision_loop.sh 2>/dev/null
    pkill -f baize_posttrain_loop.sh 2>/dev/null; sleep 2; pkill -KILL -f baize_posttrain_loop.sh 2>/dev/null
    sleep 2
    echo "-- after kill --"
    ps -eo pid,etimes,args | grep -E '[b]aize_(posttrain|vision)_loop\.sh' | cut -c1-120 || echo "clean-none"
    ;;
  *)
    echo "== [2] host=$H : diagnostics only (no kill, no start - avoids touching the real .17 loops) =="
    ps -eo pid,etimes,args | grep -E '[b]aize_(posttrain|vision)_loop\.sh' | cut -c1-120 || echo "no loop proc"
    pgrep -af 'opencode run --auto' | cut -c1-100 || echo "no opencode"
    ;;
esac

echo "== [3] script git state =="
git status --porcelain -- "$REL/baize_posttrain_loop.sh" "$REL/vision/vision_line_commit.sh" | head -5
echo "=== DONE | $(date '+%F %T') ==="
```

<!-- RUN_ID: 353 -->## RUN_ID 353 — 诊断并拉起 .17 的 vision / posttrain loop（用户令 21:1x；先刷新修好的 auto-commit 脚本）

```text
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || { echo "NO_GIT_ROOT"; exit 0; }
REL=doc/BaiZe-ISEDA2027/run

echo "== [1] refresh auto-commit scripts from origin/main =="
timeout 60 git fetch origin main >/dev/null 2>&1 || echo "FETCH_FAILED"
for f in "$REL/baize_posttrain_loop.sh" "$REL/vision/vision_line_commit.sh"; do
  cp -a "$f" "$f.bak.ops353" 2>/dev/null
  if timeout 30 git show "origin/main:$f" > "$f.new" 2>/dev/null && [ -s "$f.new" ]; then
    mv "$f.new" "$f"
    echo "REFRESHED $f sha256=$(sha256sum "$f" | cut -c1-16) apply3=$(grep -c 'apply -3' "$f")"
  else
    echo "REFRESH_FAILED $f (keep existing)"; rm -f "$f.new"
  fi
done

echo "== [2] current processes =="
ps -eo pid,etimes,args | grep -E '[b]aize_(posttrain|vision)_loop\.sh' | cut -c1-130 || echo "no loop proc"
echo "-- opencode --"
pgrep -af 'opencode run --auto' | cut -c1-110 || echo "no opencode"

echo "== [3] log tails =="
tail -3 /tmp/baize_vision_loop.log 2>/dev/null | cut -c1-150
tail -3 /tmp/baize_posttrain_loop.log 2>/dev/null | cut -c1-150

echo "== [4] ensure loop alive =="
ensure_loop() {
  name="$1"; pat="$2"; script="$3"; log="$4"
  if ps -eo args | grep -q "[b]$pat"; then
    echo "$name ALIVE pid=$(pgrep -f "$pat" | head -1) etimes=$(ps -o etimes= -p "$(pgrep -f "$pat" | head -1)" 2>/dev/null | tr -d ' ')"
    if pgrep -af 'opencode run --auto' >/dev/null 2>&1; then
      i=0
      while [ $i -lt 8 ] && pgrep -af 'opencode run --auto' >/dev/null 2>&1; do sleep 15; i=$((i+1)); done
    fi
    if pgrep -af 'opencode run --auto' >/dev/null 2>&1; then
      echo "$name DEFER: opencode still busy (>120s) -> leave alive, no restart this round"
      return
    fi
    echo "$name IDLE -> restart to load fixed script"
    pkill -f "$pat" 2>/dev/null; sleep 3; pkill -KILL -f "$pat" 2>/dev/null; sleep 1
  else
    echo "$name DEAD -> start"
  fi
  setsid bash "$script" > "$log" 2>&1 < /dev/null &
  sleep 8
  echo "$name after: $(ps -eo pid,etimes,args | grep "[b]$pat" | cut -c1-110)"
  tail -4 "$log" 2>/dev/null | cut -c1-150
  if tail -30 "$log" 2>/dev/null | grep -q 'No such file'; then echo "$name WARN: log has 'No such file' (PATH problem)"; fi
}
ensure_loop vision baize_vision_loop.sh "$PWD/$REL/baize_vision_loop.sh" /tmp/baize_vision_loop.log
ensure_loop posttrain baize_posttrain_loop.sh "$PWD/$REL/baize_posttrain_loop.sh" /tmp/baize_posttrain_loop.log

echo "== [5] script git state =="
git status --porcelain -- "$REL/baize_posttrain_loop.sh" "$REL/vision/vision_line_commit.sh" | head -5
echo "=== DONE | $(date '+%F %T') ==="
```

<!-- RUN_ID: 352 -->## RUN_ID 352 — 拉起 pretrain agent loop（用户令：只停训练，不停 loop）

```text
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || exit 0
echo "== existing pretrain loop =="
ps -eo pid,etimes,args | grep '[b]aize_pretrain_loop.sh' | cut -c1-140
if ps -eo args | grep -q '[b]aize_pretrain_loop.sh'; then
  echo "ALREADY_RUNNING"
else
  case "$(hostname)" in
    *ap12*)
      setsid bash doc/BaiZe-ISEDA2027/run/baize_pretrain_loop.sh > /tmp/baize_pretrain_loop.log 2>&1 < /dev/null &
      sleep 6
      echo "== after start =="
      ps -eo pid,etimes,args | grep '[b]aize_pretrain_loop.sh' | cut -c1-140
      tail -5 /tmp/baize_pretrain_loop.log 2>/dev/null | cut -c1-160
      ;;
    *) echo "SKIP: not ap12" ;;
  esac
fi
echo "== training procs (should be none) =="
pgrep -af 'train\.sh|torchrun|pretrain_launcher\.py' 2>/dev/null | head -5 | cut -c1-110 || echo none
echo "== gpu =="
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -8
echo "=== DONE | $(date '+%F %T') ==="
```


<!-- RUN_ID: 351 -->## RUN_ID 351 — 🛑 立即停训（用户令 19:2x）

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || exit 0
case "$(hostname)" in *ap12*) PEER=10.239.2.29;; *) PEER=10.239.2.12;; esac
echo "PEER=$PEER"
echo "== loaded iteration =="
grep -E 'loading distributed checkpoint' /tmp/baize_s1_baize2b_master.log 2>/dev/null | tail -2 | cut -c1-170
echo "== TERM local =="
pkill -TERM -f 'pretrain_launcher\.py' 2>/dev/null; pkill -TERM -f 'torchrun' 2>/dev/null; pkill -TERM -f 'train\.sh' 2>/dev/null; echo term_local
echo "== TERM peer =="
timeout 15 ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$PEER" 'pkill -TERM -f "pretrain_launcher.py"; pkill -TERM -f "torchrun"; pkill -TERM -f "train.sh"; echo term_peer' 2>&1 | head -3
sleep 15
pkill -KILL -f 'pretrain_launcher\.py' 2>/dev/null; pkill -KILL -f 'torchrun' 2>/dev/null; pkill -KILL -f 'train\.sh' 2>/dev/null
timeout 15 ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$PEER" 'pkill -KILL -f "pretrain_launcher.py"; pkill -KILL -f "torchrun"; pkill -KILL -f "train.sh"; echo kill_peer' 2>&1 | head -3
sleep 5
echo "== after local =="
pgrep -af 'train|torchrun|pretrain_launcher' 2>/dev/null | head -5 | cut -c1-110 || echo none
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -8
echo "== after peer =="
timeout 12 ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$PEER" 'pgrep -af "train|torchrun|pretrain_launcher" | head -4 | cut -c1-100; nvidia-smi --query-gpu=index,memory.used --format=csv,noheader | head -8' 2>&1 | head -12
echo "=== DONE | $(date '+%F %T') ==="
```


<!-- RUN_ID: 350 -->## RUN_ID 350 — 重启点确认：从 350k 还是 404k 起（只读 · .12 · 2026-12-06 19:2x）

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || exit 0
echo "== A. launch log (resume target) =="
grep -inE 'iter_0|checkpoint|resume|load' /tmp/baize_s1_baize2b_launch.log 2>/dev/null | head -12 | cut -c1-180
echo "== B. master log resume lines =="
grep -inE 'loading checkpoint|iter_0|resume|iteration +[0-9]+' /tmp/baize_s1_baize2b_master.log 2>/dev/null | head -10 | cut -c1-170
echo "== C. ckpt dirs =="
ls -dt /nas_train/app.e0031982/code/baize-llm/**/iter_0* 2>/dev/null | head -4
find /nas_train/app.e0031982/code/baize-llm -maxdepth 4 -type d -name 'iter_0350000' -o -maxdepth 4 -type d -name 'iter_0404000' 2>/dev/null | head -4
echo "== D. pointer files =="
find /nas_train/app.e0031982/code/baize-llm -maxdepth 4 -name 'latest_checkpointed_iteration.txt' 2>/dev/null | head -4 | while read x; do echo "$x -> $(cat "$x")"; done
echo "== E. launch log tail =="
tail -8 /tmp/baize_s1_baize2b_launch.log 2>/dev/null | cut -c1-170
echo "== F. build/index progress now =="
grep -c 'Build and save the GPTDataset train indices' /tmp/baize_s1_baize2b_master.log 2>/dev/null
tail -2 /tmp/baize_s1_baize2b_master.log 2>/dev/null | cut -c1-160
echo "=== DONE | $(date '+%F %T') ==="
```

<!-- RUN_ID: 348 -->## RUN_ID 348 — 审计脚本是否施加 offsets + 运行时是否真偏移（只读 · .12 · 2026-12-06 19:2x）

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || exit 0
echo "== A. blendswitch dir (full) =="
ls -l doc/BaiZe-ISEDA2027/run/data/blendswitch/ 2>/dev/null
echo "== B. audit script: offset handling =="
for f in doc/BaiZe-ISEDA2027/run/data/blendswitch/*overlap*.py doc/BaiZe-ISEDA2027/run/data/blendswitch/*audit*.py; do
  [ -f "$f" ] || continue
  echo "--- $f ($(wc -l < "$f") lines)"
  grep -nE 'cursor|offset|apply|shuffle|doc_id|hash' "$f" | head -18 | cut -c1-150
done
echo "== C. runtime worker log: cursor/offset =="
grep -inE 'cursor|offset|hot-switch|shim' /tmp/baize_s1_baize2b_worker.log 2>/dev/null | tail -10 | cut -c1-200
echo "== D. worker log current iteration =="
grep -oE 'iteration +[0-9]+/ *700000' /tmp/baize_s1_baize2b_worker.log 2>/dev/null | tail -2
echo "== E. master log tail =="
tail -4 /tmp/baize_s1_baize2b_master.log 2>/dev/null | cut -c1-170
echo "== F. index build progress =="
grep -cE 'Build and save the GPTDataset train indices' /tmp/baize_s1_baize2b_master.log 2>/dev/null || echo 0
grep -E 'total number of documents|indices' /tmp/baize_s1_baize2b_master.log 2>/dev/null | tail -4 | cut -c1-170
echo "== G. gpu =="
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -8
echo "=== DONE | $(date '+%F %T') ==="
```

<!-- RUN_ID: 347 -->## RUN_ID 347 — 26% 重叠归因（正确路径）：日志/offsets/审计逻辑（只读 · .12 · 2026-12-06 19:2x）

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || exit 0
echo "== A. logs by mtime =="
ls -lt /tmp/baize_s1*.log /tmp/baize_s1_baize2b_worker.log 2>/dev/null | head -5
echo "== B. newest log tail =="
f=$(ls -t /tmp/baize_s1*.log 2>/dev/null | head -1); echo "FILE=$f"
grep -oE 'iteration +[0-9]+/ *700000' "$f" 2>/dev/null | tail -3
tail -2 "$f" 2>/dev/null | cut -c1-170
echo "== C. shim/cursor evidence in log =="
grep -iE 'cursor|offset' "$f" 2>/dev/null | tail -8 | cut -c1-200
echo "== D. cursor json (correct path) =="
ls -l doc/BaiZe-ISEDA2027/run/data/blendswitch/ 2>/dev/null | head -8
head -c 800 doc/BaiZe-ISEDA2027/run/data/blendswitch/cursor_offsets_350k_9src.json 2>/dev/null; echo
echo "== E. audit script =="
ls -l doc/BaiZe-ISEDA2027/run/data/blendswitch/s2_overlap_audit.py 2>/dev/null
grep -nE 'def |doc_id|hash|dataset_sample_index|dataset_index|cursor|offset|shuffle|overlap' doc/BaiZe-ISEDA2027/run/data/blendswitch/s2_overlap_audit.py 2>/dev/null | head -30 | cut -c1-150
echo "== F. audit run log =="
ls -lt /tmp/*audit* /tmp/*r3* 2>/dev/null | head -4
echo "== G. ckpt =="
find /nas_train/app.e0031982/code/baize-llm -maxdepth 3 -name 'iter_0*' -type d 2>/dev/null | sort -t_ -k2 -n | tail -5
echo "== H. newest ckpt pointer anywhere =="
grep -rl '350000\|404000' --include='latest_checkpointed_iteration.txt' /nas_train/app.e0031982/code/baize-llm 2>/dev/null | head -3 | while read x; do echo "$x -> $(cat "$x")"; done
echo "=== DONE | $(date '+%F %T') ==="
```

<!-- RUN_ID: 346 -->## RUN_ID 346 — 重叠 26% 归因取证：offsets 是否生效 / 审计 doc_id 口径 / 训到哪（只读 · .12 · 2026-12-06 19:1x）

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || exit 0
echo "== A. current iteration =="
grep -E 'iteration +[0-9]+/ *700000' /tmp/baize_s1_baize2b_worker.log 2>/dev/null | tail -3 | cut -c1-150
echo "== B. ckpt pointers =="
find /nas_train/app.e0031982/code/baize-llm -maxdepth 3 -name 'latest_checkpointed_iteration.txt' 2>/dev/null | while read f; do echo "$f -> $(cat "$f" 2>/dev/null)"; done
ls -dt /nas_train/app.e0031982/code/baize-llm/*/iter_0* 2>/dev/null | head -5
echo "== C. blend-hot-switch lines =="
grep 'blend-hot-switch' /tmp/baize_s1_baize2b_worker.log 2>/dev/null | tail -6 | cut -c1-220
echo "== D. env of running trainer =="
p=$(pgrep -f 'pretrain_launcher.py' | head -1); echo "pid=$p"
[ -n "${p:-}" ] && tr '\0' '\n' < "/proc/$p/environ" 2>/dev/null | grep -E 'BLEND|CURSOR' | cut -c1-200
echo "== E. cursor json head =="
head -c 900 data/blendswitch/cursor_offsets_350k_9src.json 2>/dev/null; echo
echo "== F. audit script doc_id logic =="
grep -nE 'doc_id|hash|dataset_sample_index|dataset_index|offset|shuffle' data/blendswitch/s2_overlap_audit.py 2>/dev/null | head -25 | cut -c1-160
echo "== G. audit script size =="
ls -l data/blendswitch/s2_overlap_audit.py 2>/dev/null
echo "=== DONE | $(date '+%F %T') ==="
```

<!-- RUN_ID: 345 -->## RUN_ID 345 — 全量审计 r3 数字 + 新 S2 训练步数取证（只读 · .12 · 2026-12-06 19:1x）

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || exit 0
echo "== full_r3 summary =="
python3 -c "import json,glob;
for f in sorted(glob.glob('doc/BaiZe-ISEDA2027/run/reports/s2_overlap_audit_full_r3*.json')):
    d=json.load(open(f));
    print('---', f)
    def pick(x):
        ks=[k for k in x if any(t in k.lower() for t in ('source','overlap','checked','cover','total','pass','sample','hit'))]
        return {k:x[k] for k in ks if not isinstance(x[k],dict)}
    if isinstance(d,dict):
        print(pick(d))
        for k,v in d.items():
            if isinstance(v,dict):
                print(' ',k,pick(v))
    else: print(str(d)[:300])
" 2>&1 | head -60
echo "== training progress =="
grep -oE 'iteration[^,]{0,40}|iter [0-9]+|elapsed[=: ]+[0-9]+ms|loss[=: ]+[0-9.]+' /tmp/baize_s1_baize2b_worker.log 2>/dev/null | tail -6
echo "== blend-hot-switch count =="
grep -c 'blend-hot-switch' /tmp/baize_s1_baize2b_worker.log 2>/dev/null || echo 0
echo "== gpu now =="
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -8
echo "== ckpt pointer =="
find /nas_train/app.e0031982/code/baize-llm -maxdepth 3 -name 'latest_checkpointed_iteration.txt' 2>/dev/null | while read f; do echo "$f -> $(cat "$f")"; done | head -4
echo "== audit procs (both machines?) =="
ps -eo pid,pcpu,args 2>/dev/null | grep -E 's2_overlap_audit|full_r3' | grep -v grep | head -6 | cut -c1-130
timeout 12 ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no 10.239.2.29 'ps -eo pid,pcpu,args | grep -E "s2_overlap_audit|blendswitch" | grep -v grep | head -4 | cut -c1-120; nproc' 2>&1 | head -8
echo "== data loop tail =="
tail -3 /tmp/baize_data_loop.log 2>/dev/null | cut -c1-170
echo "=== DONE | $(date '+%F %T') ==="
```

<!-- RUN_ID: 344 -->## RUN_ID 344 — 新 S2 是否已起跑 / data P0 进度取证（只读 · 双机 · 2026-12-06 19:2x）

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || exit 0
case "$(hostname)" in *ap12*) PEER=10.239.2.29;; *) PEER=10.239.2.12;; esac
echo "== local training procs =="
pgrep -af 'train\.sh|torchrun|pretrain_launcher\.py' 2>/dev/null | head -8 | cut -c1-140 || echo none
echo "== local gpu =="
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -8
echo "== latest ckpt pointer =="
cat /nas_train/app.e0031982/code/baize-llm/*/latest_checkpointed_iteration.txt 2>/dev/null | head -2
find /nas_train/app.e0031982/code/baize-llm -maxdepth 3 -name 'latest_checkpointed_iteration.txt' -printf '%p: ' -exec cat {} \; 2>/dev/null | head -4
echo "== worker log tail =="
ls -lt /tmp/baize_s1_baize2b_worker.log 2>/dev/null
tail -3 /tmp/baize_s1_baize2b_worker.log 2>/dev/null | cut -c1-170
echo "== blend switch evidence =="
grep -c 'blend-hot-switch' /tmp/baize_s1_baize2b_worker.log 2>/dev/null || echo 0
echo "== data jobs / audit =="
pgrep -af 's2_overlap_audit|blendswitch|opencode' 2>/dev/null | head -8 | cut -c1-140 || echo none
echo "== s2 reports =="
ls -lt doc/BaiZe-ISEDA2027/run/reports/s2_* doc/BaiZe-ISEDA2027/run/reports/report_s2_zero_overlap_plan_zh.html 2>/dev/null | head -8
echo "== data loop tail =="
tail -4 /tmp/baize_data_loop.log 2>/dev/null | cut -c1-180
echo "== peer gpu =="
timeout 12 ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$PEER" 'nvidia-smi --query-gpu=index,memory.used --format=csv,noheader | head -8; pgrep -af "torchrun|pretrain_launcher.py" | head -3 | cut -c1-110' 2>&1 | head -12
echo "=== DONE | $(date '+%F %T') ==="
```

<!-- RUN_ID: 343 -->## RUN_ID 343 — 数据处理提速：空闲算力/当前并行度取证（只读 · .12 · 2026-12-06 19:0x）

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || exit 0
echo "== cores/mem/load =="
nproc
free -g | head -3
cat /proc/loadavg
echo "== top cpu procs =="
ps -eo pid,pcpu,pmem,etimes,args --sort=-pcpu 2>/dev/null | head -12 | cut -c1-160
echo "== data jobs =="
pgrep -af 'merge|tokeniz|blend|cursor|overlap|opencode' 2>/dev/null | head -15 | cut -c1-150 || echo none
echo "== data loop log =="
ls -l /tmp/baize_data_loop.log 2>/dev/null
tail -6 /tmp/baize_data_loop.log 2>/dev/null | cut -c1-200
echo "== gpu (should be idle) =="
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -8
echo "== io =="
vmstat 1 3 2>/dev/null | tail -2
df -h /nas_train 2>/dev/null | tail -1
echo "== data task book mtime =="
ls -l doc/BaiZe-ISEDA2027/run/BAIZE_DATA_TASK.md doc/BaiZe-ISEDA2027/run/MEMORY_DATA.md 2>/dev/null
echo "=== DONE | $(date '+%F %T') ==="
```

<!-- RUN_ID: 342 -->## RUN_ID 342 — 停训兜底（本机+对端双向幂等，仅停训练进程）· 2026-12-06 18:5x

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || exit 0
case "$(hostname)" in *ap12*) PEER=10.239.2.29;; *) PEER=10.239.2.12;; esac
echo "PEER=$PEER"
echo "== local procs =="
pgrep -af 'train\.sh|torchrun|pretrain_launcher\.py' 2>/dev/null | head -10 | cut -c1-130 || echo none
echo "== peer procs =="
timeout 12 ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$PEER" 'pgrep -af "train.sh|torchrun|pretrain_launcher.py" | head -10 | cut -c1-130' 2>&1 | head -12
echo "== TERM local =="
pkill -TERM -f 'pretrain_launcher\.py' 2>/dev/null; pkill -TERM -f 'torchrun' 2>/dev/null; pkill -TERM -f 'train\.sh' 2>/dev/null; echo term_local
echo "== TERM peer =="
timeout 15 ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$PEER" 'pkill -TERM -f "pretrain_launcher.py"; pkill -TERM -f torchrun; pkill -TERM -f "train.sh"; echo term_peer' 2>&1 | head -3
sleep 15
echo "== KILL local =="
pkill -KILL -f 'pretrain_launcher\.py' 2>/dev/null; pkill -KILL -f 'torchrun' 2>/dev/null; pkill -KILL -f 'train\.sh' 2>/dev/null; echo kill_local
echo "== KILL peer =="
timeout 15 ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$PEER" 'pkill -KILL -f "pretrain_launcher.py"; pkill -KILL -f torchrun; pkill -KILL -f "train.sh"; echo kill_peer' 2>&1 | head -3
sleep 5
echo "== local gpu =="
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -8
echo "== peer gpu/procs =="
timeout 12 ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$PEER" 'nvidia-smi --query-gpu=index,memory.used --format=csv,noheader | head -8; pgrep -af "train.sh|torchrun|pretrain_launcher.py" | head -5 | cut -c1-100' 2>&1 | head -14
echo "== loops =="
ps -eo pid,args | grep -E '[b]aize_(pretrain|data|harness|vision)_loop\.sh|[b]aize_ops_relay\.sh' | cut -c1-120
echo "=== DONE | $(date '+%F %T') ==="
```

<!-- RUN_ID: 341 -->## RUN_ID 341 — 用户令执行：停止 S2 训练（.12+.29 双侧 · 2026-12-06 18:4x）

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || exit 0
echo "== last worker log =="
tail -2 /tmp/baize_s1_baize2b_worker.log 2>/dev/null | cut -c1-160
echo "== before (local) =="
pgrep -af 'train\.sh|torchrun|pretrain_launcher\.py' 2>/dev/null | head -20 | cut -c1-140
echo "== TERM local =="
pkill -TERM -f 'pretrain_launcher\.py' 2>/dev/null; pkill -TERM -f 'torchrun' 2>/dev/null; pkill -TERM -f 'train\.sh' 2>/dev/null; echo term_sent
echo "== TERM peer .29 =="
timeout 15 ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no 10.239.2.29 "pkill -TERM -f 'pretrain_launcher.py'; pkill -TERM -f 'torchrun'; pkill -TERM -f 'train.sh'; echo peer_term_sent" 2>&1 | head -3
i=1
while [ "$i" -le 6 ]; do
  sleep 5
  n=$(pgrep -fc 'train\.sh|torchrun|pretrain_launcher\.py' 2>/dev/null || echo 0)
  echo "poll $i local_remaining=$n"
  [ "$n" -eq 0 ] && break
  i=$((i + 1))
done
echo "== KILL local (if any left) =="
pkill -KILL -f 'pretrain_launcher\.py' 2>/dev/null; pkill -KILL -f 'torchrun' 2>/dev/null; pkill -KILL -f 'train\.sh' 2>/dev/null
echo "== KILL peer .29 =="
timeout 15 ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no 10.239.2.29 "pkill -KILL -f 'pretrain_launcher.py'; pkill -KILL -f 'torchrun'; pkill -KILL -f 'train.sh'; echo peer_kill_sent" 2>&1 | head -3
sleep 5
echo "== after local procs =="
pgrep -af 'train\.sh|torchrun|pretrain_launcher\.py' 2>/dev/null | head -10 | cut -c1-120 || echo none
echo "== after local gpu =="
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -8
echo "== after peer .29 =="
timeout 15 ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no 10.239.2.29 "pgrep -af 'train.sh|torchrun|pretrain_launcher.py' | head -5 | cut -c1-100; nvidia-smi --query-gpu=index,memory.used --format=csv,noheader | head -8" 2>&1 | head -14
echo "== ckpt kept =="
ls -dt /nas_train/app.e0031982/code/baize-llm/ckpt*/iter_* 2>/dev/null | head -3
echo "=== DONE | $(date '+%F %T') ==="
```

<!-- RUN_ID: 340 -->## RUN_ID 340 — pretrain 停训 + data 重做零重叠 S2：状态取证与 data loop 拉起（.12 只读+受控启动 · 2026-12-06 18:3x）

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null || {
  cd /nas_data/app.e0031982/code/super_intelligence_2035 2>/dev/null || { echo "NO_REPO"; exit 0; }
}
echo "REPO=$PWD"
echo "== A. loops =="
ps -eo pid,ppid,etimes,args | grep -E '[b]aize_(data|pretrain|harness|vision)_loop\.sh|[b]aize_ops_relay\.sh' | cut -c1-180
echo "== B. data loop log =="
ls -l /tmp/baize_data_loop.log 2>/dev/null || echo "no data loop log"
tail -5 /tmp/baize_data_loop.log 2>/dev/null | cut -c1-200
echo "== C. local training procs =="
pgrep -af 'train\.sh|torchrun|baize2b' 2>/dev/null | head -20 | cut -c1-160 || echo none
echo "== D. local gpu =="
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null | head -8
echo "== E. peer .29 =="
timeout 12 ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=no 10.239.2.29 'pgrep -af "torchrun|train.sh" | head -5 | cut -c1-140; nvidia-smi --query-gpu=index,memory.used --format=csv,noheader | head -8' 2>&1 | head -20
echo "== F. math_new_combined =="
find /nas_train/app.e0031982/code -maxdepth 4 -type d -name 'math_new_combined' -printf '%p\n' 2>/dev/null | head -5
find /nas_train/app.e0031982/code -maxdepth 5 -name '.done' -path '*math_new_combined*' -printf '%p %TY-%Tm-%Td %TH:%TM\n' 2>/dev/null | head -5
echo "== G. disk =="
df -h /nas_train /nas_user 2>/dev/null | tail -3
echo "== H. task files =="
ls -l doc/Baize-ISEDA2027/run/BAIZE_DATA_TASK.md 2>/dev/null || ls -l doc/BaiZe-ISEDA2027/run/BAIZE_DATA_TASK.md doc/BaiZe-ISEDA2027/run/MEMORY_DATA.md doc/BaiZe-ISEDA2027/run/MEMORY_PRETRAIN_2B.md 2>/dev/null
echo "== I. restart data loop if absent =="
if ps -eo args | grep -q '[b]aize_data_loop\.sh'; then
  echo "data loop already running"
else
  case "$(hostname)" in
    *ap12*)
      echo "data loop absent -> starting"
      setsid bash "$PWD/doc/BaiZe-ISEDA2027/run/baize_data_loop.sh" > /tmp/baize_data_loop.log 2>&1 < /dev/null &
      sleep 4
      ps -eo pid,args | grep '[b]aize_data_loop\.sh' | cut -c1-140
      ;;
    *) echo "skip start: host=$(hostname) not ap12" ;;
  esac
fi
echo "=== DONE | $(date '+%F %T') ==="
```


<!-- RUN_ID: 339 -->## RUN_ID 339 — pretrain 不落盘根因取证（只读 · .12 · 2026-12-06）

```bash
set -u
case "$(hostname)" in *ap12*) ;; *) echo "SKIP: RUN 339 仅 .12"; exit 0;; esac
echo "[0] host=$(hostname) date=$(date '+%F %T')"
cd /nas_train/app.e0031982/code/super_intelligence_2035 || exit 0
echo "== A. run/reports 与顶层 reports 的未跟踪/改动 =="
git status --short -- doc/BaiZe-ISEDA2027/run/reports doc/BaiZe-ISEDA2027/reports 2>/dev/null | head -20
ls -lt doc/BaiZe-ISEDA2027/run/reports/*.html 2>/dev/null | head -5
echo "== B. MEMORY 状态 =="
ls -l doc/BaiZe-ISEDA2027/run/MEMORY_PRETRAIN_2B.md
timeout 10 git status --short -- doc/BaiZe-ISEDA2027/run/MEMORY_PRETRAIN_2B.md 2>/dev/null
echo "== C. 最后一次 agent 的工具痕迹 =="
tail -800 /tmp/baize_pretrain_loop.log | grep -nE '\$ |→ |\[✓\]|Write|Edit|MEMORY_PRETRAIN|overlap_measured|report_s1s2' | tail -20 | cut -c1-200
echo "== D. loop 最近返回/推送 =="
grep -E 'opencode returned|nothing of ours|ahead=|committed' /tmp/baize_pretrain_loop.log | tail -8 | cut -c1-160
echo "=== DONE 339 | $(date '+%F %T') ==="
```
## RUN_ID 338 — pretrain 实测结论取证（只读 · .12 · 2026-12-06）

```bash
set -u
case "$(hostname)" in *ap12*) ;; *) echo "SKIP: RUN 338 仅 .12"; exit 0;; esac
echo "[0] host=$(hostname) date=$(date '+%F %T')"
echo "== A. 最近一次 pretrain agent 结论（loop 日志）=="
tail -400 /tmp/baize_pretrain_loop.log | grep -nE '实测|overlap|重叠率|doc.?id|结论|%' | tail -25 | cut -c1-200
echo "== B. 训练当前 iter =="
tail -1 /tmp/baize_s1_baize2b_worker.log | cut -c1-180
echo "== C. data 报告 =="
ls -l /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/reports/report_s2_zero_overlap_plan_zh.html 2>/dev/null || echo "  report missing"
echo "=== DONE 338 | $(date '+%F %T') ==="
```
## RUN_ID 337 — data 答案进度 / pretrain 实测进度（只读 · .12 · 2026-12-06）

```bash
set -u
case "$(hostname)" in *ap12*) ;; *) echo "SKIP: RUN 337 仅 .12"; exit 0;; esac
echo "[0] host=$(hostname) date=$(date '+%F %T')"
echo "== A. data agent =="
ps -eo pid,etime,cmd | grep 'opencode run' | grep 'BAIZE_DATA_TASK' | grep -v grep | cut -c1-120 || echo "  data agent gone"
echo "== B. data 答案日志尾 =="
for f in $(ls -t /tmp/data_answer_*.log 2>/dev/null | head -1); do echo "-- $f $(stat -c %s "$f")B mtime=$(date -r "$f" '+%F %T') --"; tail -20 "$f" | cut -c1-190; done
echo "== C. pretrain agent =="
ps -eo pid,etime,cmd | grep 'opencode run' | grep 'BAIZE_PRETRAIN_2B_TASK' | grep -v grep | cut -c1-120 || echo "  pretrain agent gone"
echo "== D. pretrain loop 尾 =="
tail -8 /tmp/baize_pretrain_loop.log | cut -c1-190
echo "== E. 最新 MEMORY/git =="
cd /nas_train/app.e0031982/code/super_intelligence_2035 && git log -1 --format='%h %ad %s' --date=iso
echo "=== DONE 337 | $(date '+%F %T') ==="
```
## RUN_ID 336 — 重新拉起 data agent（只答方案 · 精确进程管理 · .12 · 2026-12-06）

```bash
set -u
case "$(hostname)" in *ap12*) ;; *) echo "SKIP: RUN 336 仅 .12"; exit 0;; esac
echo "[0] host=$(hostname) date=$(date '+%F %T')"
export PATH="$HOME/.npm-global/bin:$PATH"
cd /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run || exit 0
echo "== 确认无旧 data agent（只看 opencode）=="
ps -eo pid,cmd | grep 'opencode run' | grep 'BAIZE_DATA_TASK' | grep -v grep | cut -c1-120 || echo "  none"
PROMPT="$(cat BAIZE_DATA_TASK.md)"
CARD="

## 本轮任务卡（运维 2026-12-06）
- 只回答「重做零重叠 S2 数据」的方案问题；不要启动 merge / 分词 / 部署 / 改训练。
- 结果写入 MEMORY_DATA.md 顶部 + reports/report_s2_zero_overlap_plan_zh.html。
- 40 分钟内完成。
"
LOG="/tmp/data_answer_$(date +%H%M%S).log"
setsid env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY -u all_proxy -u ALL_PROXY -u ftp_proxy -u FTP_PROXY -u OPENAI_API_KEY -u OPENAI_API_URL -u API_TYPE timeout -k 15 2400 opencode run --auto -m agi-gateway/glm-5.2 "$PROMPT$CARD" < /dev/null > "$LOG" 2>&1 &
PID=$!
echo "  started pid=$PID log=$LOG"
sleep 3
ps -p "$PID" -o pid,etime,cmd --no-headers 2>/dev/null | cut -c1-140 || echo "  WARN: exited early"
echo "=== DONE 336 | $(date '+%F %T') ==="
```
## RUN_ID 335 — data agent 为何退出（只读 · .12 · 2026-12-06）

```bash
set -u
case "$(hostname)" in *ap12*) ;; *) echo "SKIP: RUN 335 仅 .12"; exit 0;; esac
echo "[0] host=$(hostname) date=$(date '+%F %T')"
echo "== A. data agent 进程 =="
pgrep -af 'BAIZE_DATA_TASK' | grep -v grep | cut -c1-160 | head -4 || echo "  none"
ps -p 3661809 -o pid,etime,stat,cmd --no-headers 2>/dev/null | cut -c1-160 || echo "  3661809 gone"
echo "== B. 答案日志 =="
ls -l /tmp/data_answer_*.log 2>/dev/null | tail -3
for f in $(ls -t /tmp/data_answer_*.log 2>/dev/null | head -1); do echo "-- $f --"; tail -25 "$f" | cut -c1-200; done
echo "== C. opencode 全部 =="
ps -eo pid,etime,cmd | grep -E 'opencode' | grep -v grep | cut -c1-150 | head -6
echo "== D. 系统负载 =="
uptime

echo "=== DONE 335 | $(date '+%F %T') ==="
```
## RUN_ID 369 — **timeout 1800s vs 2400s 口径确认 + `timeout-budget` 单列统计（只读 · harness 机 · 2026-12-12 用户令）**

> **用户令**（2026-12-12）：web search 确认 SWE-bench 时限 → 评估 2400>1800 影响范围 → **影响可控则保持 1800s 跑完**。
> **已完成核实（结论写进 `MEMORY_HARNESS.md` 🟡 注释块）**：官方 `run_evaluation.py` `--timeout` 默认 **1800**（评测阶段）；**2400 是 mini-SWE-agent 的 `tool_timeout_seconds`（单条命令），不是 SWE-bench 规定**。
> **结论：保持 1800s**（增益上限 3.6%、实际撞墙丢 patch ≤0.75%）。
> **本工单只需做统计（不读、不改任何配置）**：

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"
echo "== A. 各臂 wall>=1790 的题数（timeout-budget 候选）=="
python3 - <<'PY'
import json,glob,os,collections
for d in sorted(glob.glob('/nas_train/app.e0031982/harness_work/swebench_verified_full/predictions_ablate_*_1211_doubao6x500')):
    tot=0; near=0; near_empty=0; empty=0; ids_near=[]
    for fp in glob.glob(os.path.join(d,'*__*__*.json')):
        tot+=1
        try: x=json.load(open(fp))
        except Exception: continue
        w=float(x.get('wall_s') or 0); pl=len(x.get('model_patch') or '')
        if pl==0: empty+=1
        if w>=1790:
            near+=1
            if pl==0: near_empty+=1; ids_near.append(x.get('instance_id'))
    print(f"{os.path.basename(d)}: n={tot} wall>=1790={near} 其中空patch={near_empty} 总空patch={empty}")
    if ids_near: print("   近超时且空 patch 的 id:", ids_near[:12])
PY
echo "== B. 供报告使用的单行结论 =="
echo "  报告需新增一列 timeout-budget = wall>=1790 且 patch=0 的题；从能力结论中剥离（铁律2 infra≠能力）"
echo "=== DONE 369 | $(date '+%F %T') ==="
```

**输出**
```


## RUN_ID 368 — 🔴 **【用户已批准 · 立即执行 · 方案 A】** arm0/1/5 扩并发（arm2/3/4 已收口，并发回收）· harness 机 · 2026-12-12 用户令

> ✅ **状态：用户于 2026-12-12 08:3x 明确批准「按方案 A 执行」。harness 下次唤醒 → 先跑 367 确认 0 429 → 立即执行本节，不必再请示。**
> **用户令**（2026-12-12）：「跟 harness 协商，既然 arm2/3/4 已经结束，又没有 429，可否扩大 arm0/1/5 并发数，把原属 arm2/3/4 的并发数适当分配给它们？」
> **批准参数（方案 A 定稿）**：**arm1 → workers 20（208→198 剩题）、arm0 → 14（剩 125）、arm5 → 6（剩 28）**；名义总并发 48 → 约 69。
> **目的**：把已收口 3 臂释放出来的 24 个 worker 名额，重新分配给仍在跑的 arm0（剩 125）/ arm1（剩 198）/ arm5（剩 28），缩短收口时间。

### 一、技术约束评估（已核实，全部来自本仓源码）

| # | 事实 | 证据 | 对方案的影响 |
|:--|:--|:--|:--|
| 1 | `--workers` 是**进程启动参数**，运行中不可改 | `run_verified_full.py` L647-648 `ap.add_argument("--workers")`；L568 `ThreadPoolExecutor(max_workers=workers)` | ❌ **不能原地调大**；只能「重启进程」或「起第二进程」 |
| 2 | `run_verified_full.py` **没有 `--shard-id/--num-shards`** | L647-676 参数表（只有 `--workers / --ids-file / --offset / --max / --phase`） | 不能按 shard 切；只能靠 `--ids-file` 切题 |
| 3 | **repo 锁是 `threading.Lock`（进程内），跨进程无效** | L69 `_repo_locks: dict[str, threading.Lock]`；L553 `with _get_repo_lock(...)` | 🔴 **同 repo 双进程会撞 git workdir**（checkout/reset race） |
| 4 | 同 repo 共用一个 workdir | L555 `workdir = WORKDIRS / harness / repo` | 同上 → 双进程必须**按 repo 互斥**，否则互相破坏 |
| 5 | 有 checkpoint resume（跳过已有非空 patch） | L348-353 `is_predicted()`；L526-536 SKIP 逻辑 | ✅ 重启安全：已完成的题不会重跑 |
| 6 | 内建 `AdaptiveConcurrency`（cap=workers，429 自动降） | L547、L558-564 | ✅ 进程内天然有 429 保护；**但跨进程不共享** |
| 7 | 4/24 的 gate 脚本支持 `--shard-id`（仅 qiming） | `launch_doubao_6x500.sh` L314 传给 `run_qiming_predict.py` | arm5 可用 shard；arm0/1/4 不可 |

### 二、三条可选方案（按风险排序）

| 方案 | 做法 | 风险 | 是否推荐 |
|:--|:--|:--|:--|
| **A（推荐）重启放大 workers** | 停 arm0/1/5 现有 predict → 用 `--workers 14`（原 8 + 回收 24÷3≈8，实际取 14）重启 | 🟢 低：checkpoint resume 不重跑；单进程内锁有效；`AdaptiveConcurrency` 自动防 429 | ✅ **推荐** |
| **B 起第二进程按 repo 切** | 对 arm1 再起一个进程，`--ids-file` 只给「repo 与第一个进程不重叠」的题 | 🟠 中：需人工算 repo 分区；一旦重叠 ⇒ git workdir 互撞，结果脏 | ❌ 不推荐（易错） |
| **C 只放大 arm1（最慢）** | 只重启 arm1 `--workers 20`，arm0/5 维持 | 🟢 低 | ✅ 次推荐（改动面最小） |

### 三、执行令（方案 A，harness 下次唤醒执行）

**前置核对（必须全过才动手）**
1. 确认 **0 429**：查 `/tmp/gw_proxy_arm{0..5}.log`（RUN_ID 367 同一口径），不是 grep predictions。
2. 确认 `arm0` 剩 ~125 / `arm1` 剩 ~198 / `arm5` 剩 ~28（以实际为准）。
3. 记录当前进度快照：`predictions_ablate_{0,1,5}_1211_doubao6x500` 文件数。

**执行（逐臂，一次一臂，中间观察 10 min）**
```bash
cd /nas_train/app.e0031982/harness_work
# 以 arm1 为例（arm0/arm5 同理，只改 arm 号与 workers）
pkill -f "predictions_ablate_1_1211_doubao6x500" || true
sleep 5
# 关键：--workers 从 8 提到 20（回收 arm2/3/4 的 24 名额中给 arm1 的份额）
HARNESS_MODEL=doubao-seed-2.0-pro-cloud \
GW_PROXY_PORT=9101 \
PRED_SUBDIR=predictions_ablate_1_1211_doubao6x500 \
setsid python3 run_verified_full.py predict \
  --harness zhulong --workers 20 \
  --ids-file verified_500_ids.txt \
  > /tmp/arm1_boost_$(date +%H%M).log 2>&1 &
```
> ⚠️ 必须复用**同一** `PRED_SUBDIR / EVAL_TAG / RUN_ID_PREFIX`（否则 checkpoint 识别不到已完成的题）。

**验收判据**
- 重启后日志出现 `resume: loaded N existing results` 且 **N ≈ 已完成数**（证明没有从头再来）；
- 10 分钟内 429 计数仍为 0（看 `/tmp/gw_proxy_arm1.log`）；
- 单题平均墙钟**不恶化**（若明显变慢 ⇒ 上游限流开始，立即回调 workers）。

**回滚**
- 若出现任何 429 或空 patch 激增 ⇒ `pkill` 新进程，用原 `--workers 8` 重启（checkpoint 继续）。

### 四、必须记录的口径风险（写进报告，不许隐瞒）

1. **arms 之间不再等并发**：arm0/1/5 后半段 workers 与 arm2/3/4 不同 ⇒ 若「吞吐/时间」作指标必须注明分段。**Pass@1 不受影响**（pass 是逐题判定，与并发无关）。
2. **429 风险上升**：6 臂共用同一 doubao key（见 12-06 实测：per-key 限流，直连 0 并发也 429）。名义并发从 48 → 约 62，**必须实时盯 `/tmp/gw_proxy_arm*.log`**，一旦 429 立刻回退。
3. **时段上限**：`adaptive_concurrency.py` 工作日 `WORK_CAP=4`、非工作时段 `OFF_CAP=10`；**但 launch 脚本直接传 `--workers 8`，不走这个策略** ⇒ 该策略实际未生效，勿误以为有保护。

**输出**
```



## RUN_ID 367 — **harness 429 真伪复核（只读 · .29/harness 机 · 2026-12-12 用户令）**


> **用户令**（2026-12-12）：「安排 harness 复核一下 429 是否真的没在发生。」
> **背景**：harness 每轮巡检都写 `429=0`。但 **2026-12-06 已发生过同款误报**（09:08 报「0 429」实为查错日志 —— 查的是 `/tmp/gw_proxy_9090.log`，真 429 全在 `/tmp/gw_proxy_9100.log`，共 24,154 行；真实首次 429 率 **8.7%**）。详见 `daily-memories-harness/2026-12-08.md` §429 矛盾排查。
> **已知陷阱**：`gw_proxy_dual.py` 的 **成功请求不写日志、只有 429 才写**；且 429 会重试 5 次（12-06 实测重试成功率 67.3%）⇒ **用 predictions JSON 里 grep `"429"` 会漏掉全部「重试后才成功」的 429**。
> **目的**：给出本轮 `1211_doubao6x500` 的**真实 429 触发次数 + 会话占比 + 是否造成空 patch**。
> 执行方式：**只读**（不 kill / 不重启 proxy / 不动 predictions）。

```bash
set -u
echo "[0] host=$(hostname) date=$(date '+%F %T')"

echo "== A. 6 臂 proxy 存活 + 端口 =="
ss -tlnp 2>/dev/null | grep -E ':(910[0-5])\b' | cut -c1-140 || echo "  none"

echo "== B. 429 原始行计数（唯一真源：proxy 日志）=="
tot=0
for i in 0 1 2 3 4 5; do
  f=/tmp/gw_proxy_arm${i}.log
  n=$(grep -c '429' "$f" 2>/dev/null || echo 0)
  tot=$((tot+n))
  echo "  arm$i 429_lines=$n  ($f)"
done
echo "  TOTAL_429_LINES=$tot"

echo "== C. 429 类型拆分（首次 vs 重试）=="
for i in 0 1 2 3 4 5; do
  f=/tmp/gw_proxy_arm${i}.log
  [ -f "$f" ] || continue
  echo "  --- arm$i ---"
  grep -o '429 retry [0-9]/[0-9]*' "$f" 2>/dev/null | sort | uniq -c | sort -rn | head -8
  grep -c 'both keys 429' "$f" 2>/dev/null | sed 's/^/    both_keys_429_giveup=/'
done

echo "== D. 成功调用数（分母：usage jsonl）=="
for i in 0 1 2 3 4 5; do
  f=/tmp/gw_proxy_usage_arm${i}.jsonl
  n=$(wc -l < "$f" 2>/dev/null || echo 0)
  echo "  arm$i usage_calls=$n"
done

echo "== E. 空 patch / timeout 是否由 429 导致（分臂统计）=="
python3 - <<'PY'
import json,glob,collections,os
for arm_dir in sorted(glob.glob('/nas_train/app.e0031982/harness_work/swebench_verified_full/predictions_ablate_*_1211_doubao6x500')):
    files=glob.glob(os.path.join(arm_dir,'*__*__*.json'))
    empty=0; tot=0; wall_ge=0; cls=collections.Counter()
    for fp in files:
        tot+=1
        try: d=json.load(open(fp))
        except Exception: continue
        if not d.get('model_patch'): empty+=1
        if (d.get('wall_s') or 0) >= 1790: wall_ge+=1
        cls[d.get('classification') or 'none'] += 1
    print(f"{os.path.basename(arm_dir)}: n={tot} empty_patch={empty} wall>=1790={wall_ge} class={dict(cls)}")
PY

echo "== F. 结论模板 =="
echo "  若 B 的 TOTAL_429_LINES=0 且 D 的 usage_calls 正常增长 => 本轮确实 0 429（可写入 MEMORY 佐证）"
echo "  若 TOTAL_429_LINES>0 => 立刻在 MEMORY_HARNESS.md 纠正「429=0」为实测值，并算出 首429率=retry1/(usage+retry1)"
echo "=== DONE 367 | $(date '+%F %T') ==="
```

**输出**
```



```bash
set -u
case "$(hostname)" in *ap12*) ;; *) echo "SKIP: RUN 334 仅 .12 执行"; exit 0;; esac
echo "[0] host=$(hostname) date=$(date '+%F %T')"
echo "== A. 残余 merge / 数据作业 =="
ps -eo pid,etime,cmd | grep -E 's2_.*merge|merge.*\.sh|data_pipeline/.*\.py|preprocess_data_cm' | grep -v grep | cut -c1-200 | head -12
echo "== B. 停止（不动 opencode 答案进程）=="
pkill -f 's2_math_new_only_merge.sh' 2>/dev/null && echo "  killed math_only_merge" || echo "  no math_only_merge"
pkill -f 'data/blendswitch/.*merge' 2>/dev/null && echo "  killed blendswitch merge" || echo "  no blendswitch merge"
sleep 2
echo "== C. 停止后 =="
ps -eo pid,etime,cmd | grep -E 's2_.*merge|data_pipeline/.*\.py|preprocess_data_cm' | grep -v grep | cut -c1-180 | head -8 || echo "  none"
echo "== D. data agent 答案进程（应保留）=="
pgrep -af 'opencode run.*glm-5.2' | grep -i 'BAIZE_DATA_TASK' | cut -c1-150 | head -3 || echo "  no data agent"
echo "== E. pretrain =="
tail -1 /tmp/baize_s1_baize2b_worker.log 2>/dev/null | cut -c1-170
echo "=== DONE 334 | $(date '+%F %T') ==="
```
## RUN_ID 333 — 拉起 data agent 只答方案（.12 · 2026-12-06）

> 用户令：只回答零重叠方案，不做任何数据作业。单次 opencode（40min），不重启 loop。

```bash
set -u
case "$(hostname)" in *ap12*) ;; *) echo "SKIP: RUN 333 仅 .12 执行"; exit 0;; esac
echo "[0] host=$(hostname) date=$(date '+%F %T')"
export PATH="$HOME/.npm-global/bin:$PATH"
cd /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run || exit 0
echo "== 确认无旧 data loop/agent =="
pgrep -af 'baize_data_loop|BAIZE_DATA_TASK' | grep -v grep | cut -c1-140 || echo "  none"
PROMPT="$(cat BAIZE_DATA_TASK.md)"
CARD="

## 本轮任务卡（运维 2026-12-06）
- 只回答「重做零重叠 S2 数据」的方案问题；不要启动 merge / 分词 / 部署 / 改训练。
- 结果写入 MEMORY_DATA.md 顶部 + reports/report_s2_zero_overlap_plan_zh.html。
- 40 分钟内完成；跑完把 MEMORY 首行 WAITING 置 0。
"
LOG="/tmp/data_answer_$(date +%H%M%S).log"
setsid env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY -u all_proxy -u ALL_PROXY -u ftp_proxy -u FTP_PROXY -u OPENAI_API_KEY -u OPENAI_API_URL -u API_TYPE timeout -k 15 2400 opencode run --auto -m agi-gateway/glm-5.2 "$PROMPT$CARD" < /dev/null > "$LOG" 2>&1 &
PID=$!
echo "  started pid=$PID log=$LOG"
sleep 3
ps -p "$PID" -o pid,etime,cmd --no-headers 2>/dev/null | cut -c1-180 || echo "  WARN: pid exited early"
echo "=== DONE 333 | $(date '+%F %T') ==="
```
## RUN_ID 332 — 停止 data 剩余后台任务（D2 分词等 · 只停不删 · .12 · 2026-12-06）

```bash
set -u
case "$(hostname)" in *ap12*) ;; *) echo "SKIP: RUN 332 仅 .12 执行"; exit 0;; esac
echo "[0] host=$(hostname) date=$(date '+%F %T')"

echo "== A. 停止前 =="
pgrep -af 'tokenize|wholebooks|prolong|data_pipeline|gen_blend|s2_math|s2_code' | grep -v grep | cut -c1-200 | head -20 || echo "  none"
ps -p 991572,991685 -o pid,etime,cmd --no-headers 2>/dev/null | cut -c1-200 || true

echo "== B. 停止（只 kill，不删文件）=="
kill 991572 991685 2>/dev/null && echo "  killed 991572/991685" || echo "  pids not running"
pkill -f 'tokenize_.*parquet' 2>/dev/null && echo "  killed tokenize_parquet" || echo "  no tokenize_parquet"
pkill -f 'baize_data_loop.sh' 2>/dev/null && echo "  killed data_loop(leftover)" || echo "  no data_loop"
sleep 3

echo "== C. 停止后 =="
pgrep -af 'tokenize|wholebooks|prolong|data_pipeline|baize_data_loop' | grep -v grep | cut -c1-180 | head -10 || echo "  none"

echo "== D. 已产出文件（保留，仅列大小）=="
ls -lh /nas_user/app.e0031982/datasets/pre-blend-120/*/*.bin 2>/dev/null | tail -6 || true

echo "== E. pretrain 未受影响 =="
tail -1 /tmp/baize_s1_baize2b_worker.log 2>/dev/null | cut -c1-180

echo "=== DONE 332 | $(date '+%F %T') ==="
```
## RUN_ID 331 — 停止 data 线（用户令 · .12/.29 · 2026-12-06）

> 用户原话：「让data停下来啊。它做的都是垃圾，还做什么，浪费算力和磁盘。」
> 停止 data loop / data agent / 新起的 merge；**不碰 pretrain 训练进程**。

```bash
set -u
H=$(hostname)
case "$H" in *ap12*|*ap29*) ;; *) echo "SKIP: RUN 331 仅 .12/.29"; exit 0;; esac
echo "[0] host=$H date=$(date '+%F %T')"

echo "== A. 停止前：data 相关进程 =="
pgrep -af 'baize_data_loop|BAIZE_DATA_TASK|s2_math_new_merge|s2_code_crosssource_merge|s2_autokill' | grep -v grep | cut -c1-180 | head -20 || echo "  none"

echo "== B. 执行停止 =="
pkill -f 'baize_data_loop.sh' 2>/dev/null && echo "  killed data_loop" || echo "  no data_loop"
pkill -f 'BAIZE_DATA_TASK' 2>/dev/null && echo "  killed data_agent" || echo "  no data_agent"
pkill -f 's2_math_new_merge' 2>/dev/null && echo "  killed math_merge" || echo "  no math_merge"
pkill -f 's2_code_crosssource_merge' 2>/dev/null && echo "  killed code_merge" || echo "  no code_merge"
sleep 3

echo "== C. 停止后：data 相关进程（应为空）=="
pgrep -af 'baize_data_loop|BAIZE_DATA_TASK|s2_math_new_merge|s2_code_crosssource_merge' | grep -v grep | cut -c1-180 | head -10 || echo "  none"

echo "== D. pretrain 未受影响核验 =="
pgrep -c -f 'pretrain_launcher|torchrun' || echo 0
tail -1 /tmp/baize_s1_baize2b_worker.log 2>/dev/null | cut -c1-180

echo "=== DONE 331 | $(date '+%F %T') ==="
```
## RUN_ID 330 — S2 数据游标取证（只读 · .12/.29 · 2026-12-06）

> 关键问题：350k 切 S2 时 consumed_samples 是否被重置为 0。只读。

```bash
set -u
H=$(hostname)
case "$H" in *ap12*|*ap29*) ;; *) echo "SKIP: RUN 330 仅 .12/.29"; exit 0;; esac
echo "[0] host=$H date=$(date '+%F %T')"
for f in /tmp/baize_s1_baize2b_worker.log /tmp/baize_s1_baize2b_master.log; do
  [ -f "$f" ] || continue
  echo "== $f lines=$(wc -l < "$f") first_mtime=$(date -r "$f" '+%F %T') =="
  head -2 "$f" | cut -c1-180
  echo "-- iter 350001-350006 --"
  grep -E 'iteration +35000[0-6]' "$f" | head -6 | cut -c1-200
  echo "-- iter 403665-403670 --"
  grep -E 'iteration +40366[5-9]|iteration +403670' "$f" | tail -3 | cut -c1-200
done
echo "== cursor offsets 日志计数 =="
grep -c 'Applying cursor offsets' /tmp/baize_s1_baize2b_master.log /tmp/baize_s1_baize2b_worker.log 2>/dev/null || true
echo "== 启动/resume 日志 =="
for f in /tmp/baize_s1_baize2b.log /tmp/baize_s2_pure_launch.log /tmp/baize_s1_5src.log; do
  [ -f "$f" ] || continue
  echo "-- $f mtime=$(date -r "$f" '+%F %T') --"
  grep -nE 'consumed|current_iteration|resume|rerun_state_machine' "$f" 2>/dev/null | tail -8 | cut -c1-200
done
echo "== 历史日志/备份 =="
ls -lt /tmp/*350* /tmp/*s2* /tmp/*baize*.log 2>/dev/null | head -10
echo "=== DONE 330 | $(date '+%F %T') ==="
```
## RUN_ID 329 — pretrain loop 日志取证（只读 · .12 · 2026-12-06）

```bash
set -u
case "$(hostname)" in *ap12*) ;; *) echo "SKIP: RUN 329 仅 .12 执行"; exit 0;; esac
echo "[0] host=$(hostname) date=$(date '+%F %T')"
echo "== A. opencode 进程 =="
ps -eo pid,lstart,etime,cmd | grep -E 'opencode' | grep -v grep | cut -c1-200 | head -8
echo "== B. 最近 60 行 =="
tail -60 /tmp/baize_pretrain_loop.log | cut -c1-200
echo "== C. 近 300 行错误 =="
tail -300 /tmp/baize_pretrain_loop.log | grep -Ei 'error|429|timeout|failed|exception|panic' | tail -12 | cut -c1-200
echo "== D. 最近返回/推送 =="
grep -E 'opencode returned|nothing of ours|push OK|ahead=' /tmp/baize_pretrain_loop.log | tail -10 | cut -c1-200
echo "=== DONE 329 | $(date '+%F %T') ==="
```
## RUN_ID 328 — pretrain agent/loop 体检（只读 · .12 · 2026-12-06）

```bash
set -u
case "$(hostname)" in *ap12*) ;; *) echo "SKIP: RUN 328 仅 .12 执行"; exit 0;; esac
echo "[0] host=$(hostname) date=$(date '+%F %T')"

echo "== A. agent/loop 进程 =="
pgrep -af 'pretrain_loop|opencode|cline' | cut -c1-200 | head -12 || echo "  NONE"

echo "== B. loop 日志 =="
ls -l /tmp/baize_pretrain_loop.log /tmp/*pretrain*loop*.log 2>/dev/null | head -5
tail -25 /tmp/baize_pretrain_loop.log 2>/dev/null | cut -c1-220

echo "== C. git 锁/状态 =="
cd /nas_train/app.e0031982/code/super_intelligence_2035 || exit 0
ls -l .git/index.lock 2>/dev/null || echo "  no index.lock"
ls -d .git/rebase-* 2>/dev/null || echo "  no rebase in progress"
timeout 10 git status --short 2>&1 | head -6

echo "== D. 时间/负载 =="
date; uptime

echo "=== DONE 328 | $(date '+%F %T') ==="
```
## RUN_ID 327 — pretrain 存活体检（只读 · .12/.29 · 2026-12-06）

> 用户问：pretrain 1.5h 无推送，是否死掉；.12 的 ops 中继是否在。只读，不改任何服务。

```bash
set -u
H=$(hostname)
case "$H" in *ap12*|*ap29*) ;; *) echo "SKIP: RUN 327 仅 .12/.29 执行"; exit 0;; esac
echo "[0] host=$H date=$(date '+%F %T')"

echo "== A. relay 自身 =="
pgrep -af 'ops_relay' | cut -c1-160 || echo "  NO RELAY PROCESS"

echo "== B. pretrain 进程 =="
ps -eo pid,lstart,etime,cmd | grep -E 'pretrain_launcher|torchrun|train\.sh' | grep -v grep | cut -c1-220 | head -10

echo "== C. GPU =="
timeout 10 nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null || echo "  nvidia-smi NA"

echo "== D. 日志（按 mtime）=="
ls -lt /tmp/*baize* /tmp/*pretrain* 2>/dev/null | head -10
for f in $(ls -t /tmp/*worker*.log /tmp/*master*.log /tmp/*pretrain*.log 2>/dev/null | head -3); do
  echo "  -- $f mtime=$(date -r "$f" '+%F %T') --"
  tail -4 "$f" | cut -c1-200
done

echo "== E. 最近 iter/step =="
for f in $(ls -t /tmp/*worker*.log /tmp/*master*.log 2>/dev/null | head -2); do
  echo "  -- $f --"
  grep -E 'iteration|elapsed' "$f" 2>/dev/null | tail -2 | cut -c1-200
done

echo "== F. ckpt =="
ls -lt /nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/checkpoints 2>/dev/null | head -5

echo "== G. 系统 =="
uptime; free -g | head -2; df -h /home /nas_train 2>/dev/null | tail -2

echo "== H. git =="
cd /nas_train/app.e0031982/code/super_intelligence_2035 2>/dev/null && { git log -1 --format='%h %ad %s' --date=iso; git status --short | head -5; }

echo "=== DONE 327 | $(date '+%F %T') ==="
```

## RUN_ID 326 — **posttrain 隧道「端口漂移」普查（只读 · 仅 .17 执行 · 2026-12-06）**

> **用户令**：「我在 12/4-5 把 VDI 隧道关了、在 PC 上重启；PC 起隧道时 3333 可能被占，改用了 3334 等端口。让 posttrain 调研。」
> **目的**：一次性做全量端口/进程/sshd 日志/反向探测，判定「隧道 DOWN」是否为假阴性。
> 执行方式：只读（不 kill / 不重启 / 不改服务）。规范：`doc/BaiZe-ISEDA2027/run/INFRA_TUNNEL_PORTDRIFT_SPEC.md`

```bash
set -u
IS17=0; [ "$(hostname -I 2>/dev/null | grep -c '10.252.32.17')" -gt 0 ] && IS17=1
case "$(hostname)" in *p17*|*17*) IS17=1;; esac
echo "[0] host=$(hostname) is_.17=$IS17 date=$(date '+%F %T')"
if [ "$IS17" -ne 1 ]; then echo "SKIP: RUN 326 仅 .17 执行"; exit 0; fi

echo "== A. 全量监听端口（不过滤）=="
ss -tlnp 2>/dev/null | head -100

echo "== B. 33xx 监听与连接 =="
ss -tln 2>/dev/null | awk '{print $4}' | sed 's/.*://' | sort -n | uniq | awk '$1>=3000 && $1<4000{print "  LISTEN "$1}'
ss -tanp 2>/dev/null | grep -E ':333[0-9]|172\.19\.|10\.251\.36\.15' | cut -c1-190 | head -30

echo "== C. 本机 3300-3400 逐个探活 + 指纹 =="
for p in $(seq 3300 3400); do
  if timeout 1 bash -c "echo > /dev/tcp/127.0.0.1/$p" 2>/dev/null; then
    echo "  LOCAL $p OPEN"
    timeout 3 bash -c "exec 3<>/dev/tcp/127.0.0.1/$p; head -c 64 <&3" 2>/dev/null | tr -d '\000' | head -1 | sed 's/^/    banner: /'
    echo -n "    http: "; timeout 4 curl -m4 -sS -o /dev/null -w '%{http_code}\n' "http://127.0.0.1:$p/" 2>/dev/null || echo ERR
  fi
done

echo "== D. 隧道/转发进程（看 -L/-R 端口）=="
ps -eo pid,lstart,cmd 2>/dev/null | grep -Ei 'ssh |autossh|tunnel|socat|frpc|chisel|ngrok|relay' | grep -v grep | cut -c1-220 | head -20

echo "== E. sshd 自 12-04 的 forward 记录 =="
(journalctl -u sshd --since '2026-12-04 00:00' --no-pager 2>/dev/null || cat /var/log/secure /var/log/auth.log 2>/dev/null) | grep -Ei 'forward|listen|3333|3334|3335|Accepted|disconnect' | tail -40 | cut -c1-200

echo "== F. 反向探 PC 172.19.195.133 =="
ip route get 172.19.195.133 2>/dev/null
for p in 22 3333 3334 3335 3389 18096 8664; do
  if timeout 3 bash -c "echo > /dev/tcp/172.19.195.133/$p" 2>/dev/null; then echo "  PC:$p OPEN"; else echo "  PC:$p closed/filtered"; fi
done
for p in $(seq 3330 3340); do timeout 1 bash -c "echo > /dev/tcp/172.19.195.133/$p" 2>/dev/null && echo "  PC SCAN $p OPEN"; done

echo "== G. 反向探 .15 10.251.36.15 =="
for p in 22 3333 3334; do
  if timeout 3 bash -c "echo > /dev/tcp/10.251.36.15/$p" 2>/dev/null; then echo "  .15:$p OPEN"; else echo "  .15:$p closed/filtered"; fi
done

echo "== H. 既有隧道日志 =="
ls -lt /tmp/*tunnel* /tmp/*relay* 2>/dev/null | head -8
for f in /tmp/*tunnel*; do [ -f "$f" ] && { echo "  -- $f --"; tail -6 "$f" | cut -c1-180; }; done

echo "== I. 落盘快照（供 diff）=="
mkdir -p /tmp/tunnel_census && ss -tlnp > "/tmp/tunnel_census/ss_$(date +%Y%m%d_%H%M).txt" 2>/dev/null; ls -l /tmp/tunnel_census 2>/dev/null | tail -5

echo "=== DONE 326 | $(date '+%F %T') ==="
```

---
# OPS INBOX — 运维下发命令（外部运维编辑，中继只读）
<!-- RUN_ID: 325 -->
## RUN_ID 325 — **posttrain 隧道/沙盒/服务实测（只读 · 仅 .17 执行 · Cline 代跑 · 2026-12-05）**

> **用户令**：「posttrain 隧道我已经修好了，它这边实验还是不行吗」。
> **目的**：隧道刚由用户重启，posttrain 上次检测(21:15)在修复前。本 RUN 在 `.17` 实测：隧道 3333、沙盒映射端口、MCP/RAG/vLLM 端点、GPU、load，判断 eval 到底卡在哪。
> 🚫 只读：不 kill、不重启、不改任何服务。

```bash
set -u
IS17=0; [ "$(hostname -I 2>/dev/null | grep -c '10.252.32.17')" -gt 0 ] && IS17=1
case "$(hostname)" in *p17*) IS17=1;; esac
echo "[0] host=$(hostname) is_.17=$IS17 date=$(date '+%F %T')"
if [ "$IS17" -ne 1 ]; then echo "SKIP: RUN 325 仅 .17 执行"; exit 0; fi

echo "== A. 端口监听 =="
ss -tlnp 2>/dev/null | grep -E ':(3333|18096|8666|18888|9003|8096|8097|8099|8090)\b' | cut -c1-130
for p in 3333 18096 8666 18888 9003 8096 8097 8099; do
  if timeout 3 bash -c "echo > /dev/tcp/127.0.0.1/$p" 2>/dev/null; then echo "  port $p OPEN"; else echo "  port $p closed"; fi
done

echo "== B. HTTP 探针 =="
for u in http://127.0.0.1:18888/docs http://127.0.0.1:9003/ http://127.0.0.1:8096/v1/models http://127.0.0.1:8097/v1/models http://127.0.0.1:8099/v1/models; do
  code=$(curl -m5 -sS -o /dev/null -w '%{http_code}' "$u" 2>/dev/null || echo ERR)
  echo "  $u -> $code"
done

echo "== C. GPU / load =="
timeout 15 nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader 2>/dev/null || echo "  nvidia-smi NA"
uptime

echo "== D. 关键进程 =="
pgrep -af 'vllm|sglang' 2>/dev/null | cut -c1-140 | head -6
pgrep -af 'baize_posttrain_loop|eda_fastmcp|Octen|chroma' 2>/dev/null | cut -c1-140 | head -6

echo "== E. 日志尾 =="
ls -lt /tmp/*posttrain* /tmp/*vllm* /tmp/*tunnel* 2>/dev/null | head -8
tail -6 /tmp/baize_posttrain_loop.log 2>/dev/null | cut -c1-160

echo "== F. 判断提示 =="
echo "  3333 OPEN 且沙盒映射端口(18096/8666) OPEN ⇒ 隧道通；再看 18888/9003/8096/8097 模型与工具链"
echo "=== DONE 325 | $(date '+%F %T') ==="
```
