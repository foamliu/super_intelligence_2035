# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
> ⛔ **BLOCKED**: gateway down (9090 unreachable after 2 restarts) (2026-12-09 14:04:54)
```
PHASE:        9×200 run3 · predict RUNNING (arm4 119/200 + arm6 161/200 on dual-key proxy) · eval arm7 DONE · eval arm8 PENDING · 1704/1800 predict done (94.7%)
已完成:       9×100 run1+run2 · v3 report DEDUPE_PASS · run3 eval arm0-7 done (resolved: 45/43/88/42/68/56/89/?) · run3 predict 7 arms DONE (arm0-3,5,7,8=201/200)
当前动作:     wake1039: 用户询问已用硬证据回答 + is_predicted() 429-poison 修复已落盘 · arm4 RUNNING (PID 370617, run_single on django-10097) · arm6 RUNNING (PID 2925077, 161/200, run_single on django-13964) · eval arm8 待启动
下一步:       eval arm8 启动 → arm4+arm6 predict 续跑 → 完成后 eval arm4+arm6 → final 9×200 report
阻塞:         无 · :9090 已退役(勿测) · :9100 gw_proxy_dual HTTP 200 healthy · key2 OK
ERROR_COUNT:  0
```

## ✅ wake1039 14:0x · 用户询问硬证据回答 + is_predicted() 429-poison 修复 + arm4/arm6 双臂活跃 + eval arm7 DONE

- **用户询问回答（4 问，硬证据）**：
  1. **arm4 195→119 根因**：wake1019(~11:43) 删除 77 个 429 污染文件（空 `model_patch` + `usage.total_tokens=0`，cline 静默 rc=0 退出、从未调过 API）。根因 = `is_predicted()` (run_verified_full.py:327) 旧逻辑只检查 `rc/returncode/error/classification/timeout` key，429 文件这些 key 全不存在 → 误判「能力不足」→ resume 跳过不重跑 → agent 只能删文件强制 `is_predicted()=False`。
  2. **非空 patch 未被删（硬证据）**：实测 arm4 剩余 119 文件全部非空 patch（0 empty+zero_tok）；arm6 剩余 161 = 160 非空 + 1 真 ability_fail（有 token）。被删 100 个文件全部是空patch+零token，无 token 浪费。
  3. **今后规则已落实为代码**：patch `is_predicted()` 新增 429-poison 检测——空 patch + (无 usage 或 `total_tokens==0`) → `return False`（判 infra、rerun）。这样 resume 能正确识别 429 污染文件并自动重跑，**不再需要删文件**。patch 已落盘 `run_verified_full.py:343-348`，语法校验通过。
  4. **arm4 119→200 加速**：arm4 已 RUNNING（PID 370617，run_single PID 1003125 on django-10097，88s）。**但仅 arm4(81 pending)+arm6(39 pending) 有 pending，其余 7 臂 201/200 全部 DONE → 最多 2 臂并行，无法 3 臂**（无第三个有 pending 的臂）。
- **arm4**: PID 370617 (started ~7min ago, GW_PROXY_PORT=9100 dual-key). run_single PID 1003125 on django-10097 (88s, ACTIVE ✅). 119/200, 81 pending.
- **arm6**: PID 2925077 (~2.3h). 161/200, 39 pending. run_single PID 294573 on django-13964 (bun PID 294582, ACTIVE ✅).
- **eval arm7**: DONE — `reports/eval_ablate_7_run3_zhulong-policy.json` written @13:50. eval arm8 PENDING (201 predictions ready, no eval process running).
- **key1 (project)**: 429 window reset ~13:52, RECOVERED (HTTP 200). key2 (personal): OK via gw_proxy_dual PID 3566007 (:9100 HTTP 200).
- **:9090 已退役**——勿再测，否则反复生成误报 BLOCKED 行。:9100 gw_proxy_dual 才是真入口。
- **is_predicted() 修复说明**：当前运行中的 arm4/arm6 进程已加载旧代码到内存，patch 只影响下次重启。本次 run3 已无 429 污染文件残留（已删完），resume 对剩余 119+161 个非空文件行为不变（正确 skip）。

## ✅ wake1038 13:57 · arm4 STARTED (PID 370617) + arm6 RUNNING (160/200) · eval arm7 RUNNING · key1 RECOVERED · 2 arms parallel · 122 pending total

- **用户询问回答**: arm4 195→118 根因 = wake1019 (~11:43) 删除 77 个 429-affected 空patch文件（tokens=0=没调过API）。删除的是全部空patch，非空patch未被删。今后不许删除已有 prediction 文件，只补跑 pending。
- **arm4**: PID 370617 (started ~90s ago, GW_PROXY_PORT=9100 dual-key, git fetch in progress). 118/200, 82 pending. Resume机制会跳过已有118个文件。
- **arm6**: PID 2925077 (~2.1h elapsed). 160/200, 40 pending. Last pred django-13933 @13:42. Currently doing git fetch.
- **eval arm7**: PID 1543593 (running, 8 docker workers).
- **key1 (project)**: RECOVERED at ~13:55 (HTTP 200 confirmed). key2 (personal): OK via dual-key proxy PID 3566007.
- **watcher**: DEAD (PID 180243 not found). arm4 was started manually via serial_arm_runner.sh. Only 2 arms have pending → max 2 arms parallel (not 3 as user requested — all other arms at 200/200).
- **今后规则**: 不许删除已有 prediction 文件（包括空patch）。只补跑 pending case。resume 机制自动跳过已有文件。

## ✅ wake1037 13:42 · arm6 RUNNING (160/200, django-13933 active) · eval arm7 RUNNING (27min) · key1 429 ~13:50 · watcher armed · all healthy

- **arm6**: PID 2925077 (7175s/~2h elapsed). Last pred django-13925 @13:20 (patch=1531B). Currently on django-13933 (run_single PID 2763309, bun PID 2763316 2.0% CPU 744s — ACTIVE ✅). 40 pending. ETA ~35min.
- **eval arm7**: PID 1552159 (1632s/~27min, 78.7% CPU). 200 cases, 8 workers. swebench harness running.
- **key1 (project)**: 429 — gateway says "等待13分钟22秒" → resets ~13:50. Watcher PID 180243 polling every 30s.
- **key2 (personal)**: OK. gw_proxy :9100 PID 3566007 healthy.
- **arm4**: 119/200 (81 pending). Blocked on key1 429. Will auto-start when key1 recovers via watcher.
- **Day shift**: 3 arms max (personal 1 + project 2). Only arm4+arm6 have pending → max 2 arms when key1 recovers.
- **CPU/MEM**: arm6 bun 2.0% / 213MB. eval arm7 78.7% / ~500MB. All within limits.

## ✅ 用户询问回答 (13:18) · arm4 195→119 根因 = wake1019 删除 77 个 429-affected 空patch文件

- **根因**: wake1019 (~11:43) agent 删除 arm4 的 77 个 + arm6 的 23 个 prediction 文件。这些文件是 429 风暴期间 cline 静默退出产生的：空 `model_patch` + `usage.total_tokens=0`（没调过 API）。
- **为什么删而不是补 pending**: `is_predicted()` (run_verified_full.py:327) 检查 infra 错误只看 `rc/returncode/error/classification/timeout` key，429-affected JSON 里这些 key 全不存在 → 误判为「能力不足」→ 跳过不重跑。agent 删文件让 `is_predicted()` 返回 False。
- **非空 patch 未被删**: 已验证 arm4 剩余 118 文件全部非空 patch，arm6 剩余 159 文件中 158 非空 + 1 空patch(tokens=2.5M, 真实能力失败)。被删的 100 个文件全部是空patch+零token。
- **用户令**: 今后不许删除已有 prediction 文件。只补跑 pending case。resume 机制自动跳过已有文件。
- **当前**: arm4=119(81 pending, 等 key1 恢复), arm6=160(40 pending, RUNNING on key2)。watcher PID 180243 armed。只有 2 臂有 pending，无法 3 臂并行。

- **Stale BLOCKED cleared (again)**: "gateway down 9090 unreachable" was a false alarm again (:9090 decommissioned; :9100 gw_proxy_dual PID 3566007 HTTP 200 healthy on localhost, key2 returns valid response). Do NOT test :9090.
- **Predict progress**: arm0-3/5/7/8 = 201 files each (DONE, 200/200). arm4 = 119 (81 pending, blocked — key1 429). arm6 = 159 (41 pending, RUNNING on key2). Total 1685/1800 (93.6%).
- **arm6 health**: PID 2925077 (~93min elapsed). Last pred django-13837 @13:08 (5min ago, 5588B patch). Currently doing `git fetch --depth=1` for next case (PID 1212911, 341s, ACTIVE — git fetch can be slow). NOT stalled ✅. ~50s/case → 41 × 50s ≈ 34min → ETA ~13:47.
- **Eval progress**: arm0=45/200 ✅, arm1=43 ✅, arm2=88 ✅, arm3=42 ✅, arm4=68 ✅ (partial 119 patches, will re-eval after predict completes), arm5=56 ✅, arm6=89 ✅ (partial 159 patches, will re-eval). **arm7 RESTARTED** (PID 1543593, prev eval PID 3184511 died when opencode timed out; killed leftover docker container django-10999; restarted 200 cases 8 workers at 13:12). arm8 pending in eval chain.
- **Key status (13:10 watcher log)**: key1 (project) 429 (watcher polling every 30s, all showing 429). key2 (personal) OK (gw_proxy :9100 healthy, arm6 actively producing patches).
- **Watcher** (PID 180243, `wait_and_restart_arms.sh`, uptime ~2h): armed for arm4 (81 pending) when key1 recovers. Polling every 30s.
- **Day shift** (09:3x user order): personal key 1 arm + project key 2 arms = 3 arms max. Currently 1 arm (arm6 on key2). key1 429 → arm4 can't start. Only arm4+arm6 have pending; no 3rd arm needed (all others DONE). When key1 recovers ~13:52 → arm4 starts = 2 arms total.
- **5min sliding window**: arm6 git fetch ACTIVE (341s, PID 1212911) → NOT stalled ✅. Last pred @13:08 (within 5min window). eval arm7 docker workers starting up.
- **CPU/MEM**: arm6 git fetch 0.0% CPU / low RSS. eval arm7 22.7% CPU / 472MB RSS. All within limits (threshold: 8000% CPU / 50GB RSS).

- **Stale BLOCKED cleared**: "gateway down 9090 unreachable" false alarm removed from top (recurring false alarm — :9090 decommissioned, :9100 gw_proxy_dual PID 3566007 healthy, key2 returns valid response). Do NOT test :9090.
- **Predict progress**: arm0-3/5/7/8 = 201 files each (DONE, 200/200). arm4 = 119 (81 pending, blocked — key1 429). arm6 = 155 (45 pending, RUNNING on key2). Total 1674/1800 (93.0%).
- **arm6 health**: PID 2925077 (~75min elapsed). Last pred django-13809 @12:54:42 (1min ago). Currently on django-13810 (run_single PID 262523, bun PID 262773 33.7% CPU — ACTIVE ✅). ~50s/case → 45 × 50s ≈ 37min → ETA ~13:31.
- **Eval progress**: arm0=45/200 ✅, arm1=43 ✅, arm2=88 ✅, arm3=42 ✅, arm4=68 ✅ (partial 119 patches, will re-eval after predict completes), arm5=56 ✅, arm6=89 ✅ (partial 155 patches, will re-eval). arm7 RUNNING (PID 3184511, ~18min, 115/116 ~99% done, 1 docker container django-10999 active). arm8 pending in eval chain.
- **Key status (13:01 direct gateway test)**: key1 (project) 429 "等待57分钟36秒" → resets ~13:52. key2 (personal) OK (valid response, total_tokens=10).
- **Watcher** (PID 180243, `wait_and_restart_arms.sh`, uptime ~110min): armed for arm4 (81 pending) when key1 recovers. Polling every 30s.
- **Day shift** (09:3x user order): personal key 1 arm + project key 2 arms = 3 arms max. Currently 1 arm (arm6 on key2). key1 429 → arm4 can't start. Only arm4+arm6 have pending; no 3rd arm needed. When key1 recovers ~13:52 → arm4 starts = 2 arms total.
- **5min sliding window**: arm6 ACTIVE (django-13809 @12:54, django-13810 in progress bun 33.7% CPU) ✅. eval arm7 115/116 nearly done.
- **CPU/MEM**: arm6 run_single 1.1% CPU / 14MB RSS. bun 33.7% CPU / 202MB. eval PID 3184511 73.4% CPU / 1.6GB RSS. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1030 12:46 · arm6 RUNNING (152/200, git fetch active) · eval arm7 RUNNING (8 docker workers) · key1 429 ~13:52 · key2 OK · all healthy

- **Stale BLOCKED cleared (again)**: "gateway down 9090 unreachable" false alarm removed from top. :9090 is decommissioned; :9100 gw_proxy_dual PID 3566007 healthy (key2 returns valid response). Do NOT test :9090 — it keeps generating false BLOCKED lines.
- **Predict progress**: arm0-3/5/7/8 = 201 files each (DONE, 200/200). arm4 = 119 (81 pending, blocked — key1 429). arm6 = 152 (48 pending, RUNNING on key2). Total 1673/1800 (93.0%).
- **arm6 health**: PID 2925077 (3929s/~65min elapsed). Last pred django-13786 @12:45 (3190B patch). Currently doing `git fetch --depth=1` for next case (PID 3743462, 77s, ACTIVE). NOT stalled ✅. ~50s/case → 48 × 50s ≈ 40min → ETA ~13:25.
- **Eval progress**: arm0=45/200 ✅, arm1=43 ✅, arm2=88 ✅, arm3=42 ✅, arm4=68 ✅ (partial 119 patches, will re-eval after predict completes), arm5=56 ✅, arm6=89 ✅. arm7 RUNNING (8 docker workers: django containers up, ~5min elapsed). arm8 pending in eval chain.
- **Key status (12:45 direct gateway test)**: key1 (project) 429 "等待1小时7分钟36秒" → resets ~13:52. key2 (personal) OK (valid response, total_tokens=10).
- **Watcher** (PID 180243, `wait_and_restart_arms.sh`, uptime ~100min): armed for arm4 (81 pending) when key1 recovers. Polling every 30s.
- **Day shift** (09:3x user order): personal key 1 arm + project key 2 arms = 3 arms max. Currently 1 arm (arm6 on key2). key1 429 → arm4 can't start. Only arm4+arm6 have pending; no 3rd arm needed. When key1 recovers ~13:52 → arm4 starts = 2 arms total.
- **5min sliding window**: arm6 git fetch ACTIVE (77s) → NOT stalled ✅. eval arm7 docker workers running django cases.
- **CPU/MEM**: arm6 git fetch 0.3% CPU / 21MB RSS. eval docker workers running. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1029 12:40 · arm6 RUNNING (148/200, git fetch active) · eval arm7 RUNNING (8 workers, 3min) · key1 429 ~13:52 · key2 OK · all healthy

- **Stale BLOCKED cleared (again)**: "gateway down 9090 unreachable" false alarm removed. :9090 is decommissioned; :9100 gw_proxy_dual PID 3566007 healthy. Do NOT test :9090.
- **Predict progress**: arm0-3/5/7/8 = 201 files each (DONE, 200/200). arm4 = 119 (81 pending, blocked — key1 429). arm6 = 148 (52 pending, RUNNING on key2). Total 1669/1800 (92.7%).
- **arm6 health**: PID 2925077. Last pred django-11885 @12:35 (patch=7598B, wall=465.9s). Currently doing `git fetch --depth=1` for next case (PID 3012993, 304s/~5min, ACTIVE — git fetch can be slow). NOT stalled ✅.
- **Eval progress**: arm0=45/200 ✅, arm1=43 ✅, arm2=88 ✅, arm3=42 ✅, arm4=68 ✅ (partial 119 patches, will re-eval after predict completes), arm5=56 ✅, arm6=89 ✅. arm7 RUNNING (PID 3184511, 187s/~3min, 8 docker workers: astropy containers spinning up). arm8 pending in eval chain.
- **Key status (12:40 direct gateway test)**: key1 (project) 429 "等待1小时12分钟27秒" → resets ~13:52. key2 (personal) OK. gw_proxy :9100 returns success because it falls back to key2 when key1 429s — this is expected dual-key behavior, NOT key1 recovery.
- **Watcher** (PID 180243, `wait_and_restart_arms.sh`, uptime 5758s/~96min): armed for arm4 (81 pending) when key1 recovers. Polling every 30s. All polls showing 429 as expected.
- **Day shift** (09:3x user order): personal key 1 arm + project key 2 arms = 3 arms max. Currently 1 arm (arm6 on key2). key1 429 → arm4 can't start. Only arm4+arm6 have pending; no 3rd arm needed. When key1 recovers ~13:52 → arm4 starts = 2 arms total.
- **5min sliding window**: arm6 git fetch ACTIVE (304s) → NOT stalled ✅. eval arm7 docker workers starting up.
- **CPU/MEM**: arm6 git fetch 0.0% CPU / low RSS. eval arm7 3.8% CPU / 613MB. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1028 12:33 · arm6 RUNNING (147/200, django-11885 active 7min) · eval arm6 RUNNING (8 workers, 15min) · key1 429 ~13:50 · key2 OK · all healthy

- **Stale BLOCKED cleared (again)**: "gateway down 9090 unreachable" was a false alarm (:9090 = old proxy not in use; :9100 dual-key proxy PID 3566007 HTTP 200 healthy, key2 returns valid response). Removed from top. This false alarm keeps recurring — :9090 is decommissioned, do not test it.
- **Predict progress**: arm0-3/5/7/8 = 201 files each (DONE, 200/200). arm4 = 119 (81 pending, blocked — key1 429). arm6 = 147 (53 pending, RUNNING on key2). Total 1667/1800 (92.6%).
- **arm6 health**: PID 2925077. Currently on django-11885 (run_single PID 2392026, 408s/~7min, bun/cline PID 2392035 5.6% CPU — ACTIVE). Last completed prediction django-11880 @12:19 (2182B patch, 14min ago). ~50s/case → 53 × 50s ≈ 44min → ETA ~13:15.
- **Eval progress**: arm0 resolved=45/200 ✅, arm1=43 ✅, arm2=88 ✅, arm3=42 ✅, arm4=68 ✅ (partial 119 patches, will re-eval after predict completes), arm5=56 ✅. arm6 RUNNING (PID 1824368, 934s/~15min, 8 docker workers up: sympy/sphinx/psf-requests containers spinning up). arm7-8 pending in eval chain.
- **Key status (12:33 direct gateway test)**: key1 (project) 429 "等待1小时18分钟31秒" → resets ~13:50. key2 (personal) OK (valid response, total_tokens=10).
- **Watcher** (PID 180243, `wait_and_restart_arms.sh`, uptime 5428s/~90min): armed for arm4 (81 pending) when key1 recovers. Polling every 30s.
- **Day shift** (09:3x user order): personal key 1 arm + project key 2 arms = 3 arms max. Currently 1 arm (arm6 on key2). key1 429 → arm4 can't start. Only arm4+arm6 have pending; no 3rd arm needed (all others DONE). When key1 recovers ~13:50 → arm4 starts = 2 arms total.
- **5min sliding window**: arm6 actively running django-11885 (bun/cline 5.6% CPU, run_single 408s) → ACTIVE, not stalled ✅. eval docker workers spinning up containers.
- **CPU/MEM**: arm6 run_single/bun low CPU (5.6%). eval docker workers running. All within limits (threshold: 8000% CPU / 50GB RSS).

- **Stale BLOCKED cleared**: "gateway down 9090 unreachable" was a false alarm (:9090 old proxy not in use; :9100 dual-key proxy PID 3566007 HTTP 200 healthy). Removed from top.
- **Predict progress**: arm0-3/5/7/8 = 201 files each (DONE, 200/200). arm4 = 119 (81 pending, blocked — key1 429). arm6 = 147 (53 pending, RUNNING on key2). Total 1667/1800 (92.6%).
- **arm6 health**: PID 2925077 (48min elapsed). Last prediction django-11880 @12:19 (9min ago). Now actively on django-11885 (run_single PID 2392026, bun/cline PID 2392035 with 20+ threads ACTIVE). NOT stalled ✅. ~50s/case → 53 × 50s ≈ 44min → ETA ~13:12.
- **Eval progress**: arm0 resolved=45/200 ✅, arm1=43 ✅, arm2=88 ✅, arm3=42 ✅, arm4=68 ✅ (partial 119 patches, will re-eval after predict completes), arm5=56 ✅. arm6 RUNNING (PID 1824366, 8 docker workers actively spinning up containers: django-10097/11265/11276/11292/11299/11333/11400/11433, ~7min elapsed). arm7-8 pending in eval chain.
- **Key status (12:28 direct gateway test)**: key1 (project) 429 "等待1小时24分钟54秒" → resets ~13:53. key2 (personal) OK (chat completions returned valid response, total_tokens=10).
- **Watcher** (PID 180243, `wait_and_restart_arms.sh`, uptime 1h25m): armed for arm4 (81 pending) when key1 recovers. Polling every 30s.
- **Day shift** (09:3x user order): personal key 1 arm + project key 2 arms = 3 arms max. Currently 1 arm (arm6 on key2). key1 429 → arm4 can't start. Only arm4+arm6 have pending; no 3rd arm needed. When key1 recovers ~13:53 → arm4 starts = 2 arms total.
- **5min sliding window**: arm6 actively running django-11885 (bun/cline with 20+ threads, run_single 2392026) → ACTIVE, not stalled ✅. eval docker workers spinning up containers.
- **CPU/MEM**: arm6 run_single/bun low CPU. eval docker workers running. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1026 12:22 · arm6 RUNNING (147/200, git fetch) · eval arm6 RUNNING (8 workers) · arm5 eval DONE (56/200) · key1 429 ~13:52 · all healthy

- **Stale BLOCKED cleared**: "gateway down 9090 unreachable" was a false alarm again (:9090 old proxy not in use; :9100 dual-key proxy PID 3566007 HTTP 200 healthy).
- **Predict progress**: arm0-3/5/7/8 = 200/200 each (DONE). arm4 = 119/200 (81 pending, blocked — key1 429). arm6 = 147/200 (53 pending, RUNNING on key2). Total 1666/1800 (92.6%).
- **arm6 health**: last prediction django-11880 at 12:19 (2182B patch, 3min ago). Currently doing `git fetch --depth=1` for next case (PID 1748503, 193s elapsed). ~50s/case → 53 × 50s ≈ 44min → ETA ~13:06.
- **Eval progress**: arm0 resolved=45/200 ✅, arm1=43 ✅, arm2=88 ✅, arm3=42 ✅, arm4=68 ✅ (partial 119 patches, will re-eval after predict completes), **arm5=56 ✅ (NEW, just completed)**. arm6 RUNNING (PID 1824366, 8 docker workers, 140s elapsed). arm7-8 pending in eval chain.
- **Key status (12:22 direct gateway test)**: key1 (project) 429 "等待1小时30分钟" → resets ~13:52. key2 (personal) OK (gw_proxy :9100 healthy, arm6 actively producing patches).
- **Watcher** (PID 180243, `wait_and_restart_arms.sh`, uptime 4650s): armed for arm4 (81 pending) when key1 recovers. Polling every 30s.
- **Day shift** (09:3x user order): personal key 1 arm + project key 2 arms = 3 arms max. Currently 1 arm (arm6 on key2). key1 429 → arm4 can't start. Only arm4+arm6 have pending; no 3rd arm needed. When key1 recovers ~13:52 → arm4 starts = 2 arms total.
- **5min sliding window**: arm6 last pred 12:19 (3min ago), git fetch ACTIVE (193s, index-pack) → NOT stalled ✅. eval docker workers running arm6.
- **CPU/MEM**: arm6 git fetch 0.1% CPU / low RSS. eval docker workers running. All within limits (threshold: 8000% CPU / 50GB RSS).

- **Predict progress**: arm0-3/5/7/8 = 200/200 each (DONE). arm4 = 118/200 (82 pending, blocked — key1 429). arm6 = 145/200 (55 pending, RUNNING on key2). Total 1663/1800 (92.4%).
- **arm6 health**: git fetch for django_django completed (~10min, slow but normal). Now run_single on django-11880 (PID 1645502, 30s elapsed, ACTIVE). Last completed prediction django-11848 @12:05. ~50s/case → 55 × 50s ≈ 46min → ETA ~13:05.
- **Eval progress**: arm0 resolved=45/200 ✅, arm1=43 ✅, arm2=88 ✅, arm3=42 ✅, arm4=68/200 ✅ (partial 118 patches, will re-eval after predict completes). arm5 RUNNING (90 instances, 8 docker workers up since 12:09, containers spinning up). arm6-8 pending in eval chain.
- **Key status (12:17 direct gateway test)**: key1 (project) 429 "等待1小时35分钟" → resets ~13:51. key2 (personal) OK (valid response, total_tokens=10).
- **Watcher** (PID 180243, `wait_and_restart_arms.sh`, uptime 4360s): armed for arm4 (82 pending) when key1 recovers. Polling every 30s.
- **Day shift** (09:3x user order): personal key 1 arm + project key 2 arms = 3 arms max. Currently 1 arm (arm6 on key2). key1 429 → arm4 can't start. Only arm4+arm6 have pending; no 3rd arm needed. When key1 recovers ~13:51 → arm4 starts = 2 arms total.
- **5min sliding window**: arm6 run_single on django-11880 (30s in, ACTIVE) → NOT stalled ✅. eval docker workers spinning up.
- **CPU/MEM**: arm6 run_single 0.3% CPU / low RSS. eval docker workers starting. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1023 12:05 · arm6 running (django-11848, active) · eval arm4 RUNNING (6 workers) · key1 429 ~13:52 · all healthy

- **Stale BLOCKED cleared**: removed "gateway down 9090 unreachable" false alarm again (:9090 old proxy not in use; :9100 dual-key proxy PID 3566007 HTTP 200 healthy).
- **Predict progress**: arm0-3/5/7/8 = 201/200 each (DONE). arm4 = 119/200 (81 pending, not running — key1 429). arm6 = 145/200 (55 pending, RUNNING on key2). Total 1671/1800 (92.8%).
- **arm6 health**: currently on django-11848 (run_single PID 568830, 60s elapsed, cline/bun PID 568887 12.1% CPU — ACTIVE). Last completed prediction django-11820 at 11:56 (1705B). ~50s/case → 55 × 50s ≈ 46min → ETA ~12:51.
- **Eval progress**: arm0 resolved=45/200 ✅, arm1=43 ✅, arm2=88 ✅, arm3=42 ✅. arm4 RUNNING (118 instances, 6 docker workers up, PID 1089054, elapsed ~2865s). Eval JSONs in `reports/eval_ablate_{0-3}_run3_*.json`.
- **Key status (12:04 direct gateway test)**: key1 (project) 429 "等待1小时47分钟" → resets ~13:52. key2 (personal) OK (valid response).
- **Watcher** (PID 180243, uptime 3635s): armed for arm4 (81 pending) when key1 recovers. Polling every 30s.
- **Day shift** (09:3x user order): personal key 1 arm + project key 2 arms = 3 arms. Currently 1 arm (arm6 on key2). Only 2 arms have pending (arm4=81, arm6=55); 3rd not needed (all others DONE). When key1 recovers ~13:52 → arm4 starts = 2 arms total.
- **5min sliding window**: arm6 currently working django-11848 (60s in, cline/bun active 12% CPU) → ACTIVE, not stalled ✅.

## ✅ wake1022 12:01 · arm6 running (145/200, git fetch for next case) · eval arm4 RUNNING (7 workers) · key1 429 ~13:52 · all healthy

- **Stale BLOCKED cleared**: removed "gateway down 9090 unreachable" false alarm again (:9090 old proxy not in use; :9100 dual-key proxy healthy).
- **Predict progress**: arm0-3/5/7/8 = 200/200 each (DONE). arm4 = 119/200 (81 pending, not running — key1 429). arm6 = 145/200 (55 pending, RUNNING on key2). Total 1664/1800 (92.4%).
- **arm6 health**: last prediction django-11820 at 11:56 (1705B patch, 5min ago). Currently doing `git fetch --depth=1` for next case (PID 4177912, 274s elapsed — data flowing, NOT stalled). 0 empty/zero-tok patches. ~50s/case → 55 × 50s ≈ 46min → ETA ~12:47.
- **Eval progress**: arm0 resolved=45/200 ✅, arm1=43 ✅, arm2=88 ✅, arm3=42 ✅. arm4 RUNNING (118 instances, 7 docker workers up, PID 1089054). Eval JSONs in `reports/eval_ablate_{0-3}_run3_*.json`.
- **Key status (12:00 direct gateway test)**: key1 (project) 429 "等待1小时52分钟" → resets ~13:52 (confirmed via direct `http://agi-gateway.cxmt.com/v1`). key2 (personal) OK. Note: proxy :9100 routes to key2 when key1 429, so proxy test shows OK but key1 is genuinely still 429.
- **Watcher** (PID 180243): armed for arm4 (81 pending) when key1 recovers. Polling every 30s.
- **Day shift** (09:3x user order): personal key 1 arm + project key 2 arms = 3 arms. Currently 1 arm (arm6 on key2). Only 2 arms have pending (arm4=81, arm6=55); 3rd not needed (all others DONE). When key1 recovers ~13:52 → arm4 starts = 2 arms total.
- **5min sliding window**: arm6 last pred 11:56 (5min ago) but git fetch is ACTIVE (274s, index-pack receiving data) → NOT stalled, normal repo setup.
- **CPU/MEM**: arm6 python 0% / 30MB (waiting on git fetch). eval docker workers running. All within limits.

## ✅ wake1021 11:55 · arm6 running (last pred 11:53) · eval arm4 RUNNING · key2 OK · key1 429 ~13:52 · all healthy

- **Stale BLOCKED cleared**: top had "gateway down 9090 unreachable" — false alarm (old :9090 proxy not in use; :9100 dual-key proxy PID 3566007 HTTP 200 healthy).
- **Predict progress**: arm0-3/5/7/8 = 200/200 cases each (DONE). arm4 = 118/200 (82 pending, not running — key1 429). arm6 = 143/200 (57 pending, RUNNING on key2). Total 1661/1800 (92.3%).
- **arm6 health**: last prediction django-11815 at 11:53 (5458B patch, 1 min ago). Now working on django-11820 (run_single.py PID 4025392). 0 empty/zero-tok patches in arm6. ~50s/case → 57 cases × 50s ≈ 48min → ETA ~12:43.
- **Eval progress**: arm0 resolved=45/200 ✅, arm1 resolved=43/200 ✅, arm2 resolved=88/200 ✅, arm3 resolved=42/200 ✅, arm4 RUNNING (118 instances, 8 docker workers up since 11:53). Eval JSONs in `reports/eval_ablate_{0-3}_run3_*.json`.
- **Key status (11:55)**: key2 (personal) OK (direct test returned valid response). key1 (project) 429 "等待1小时57分钟" → resets ~13:52.
- **Watcher** (PID 180243): armed for arm4 (82 pending) when key1 recovers. Polling every 30s.
- **Day shift** (09:3x user order): personal key 1 arm + project key 2 arms = 3 arms. Currently 1 arm (arm6 on key2). key1 429 → arm4 can't start. When key1 recovers ~13:52 → arm4 starts on key1 = 2 arms total (only 2 arms have pending). No 3rd arm needed (all others DONE at 200/200).
- **5min sliding window**: arm6 last pred 11:53 (2min ago) → ACTIVE, not stalled ✅.
- **CPU/MEM**: arm6 python 0.1% / 15MB. eval docker workers spinning up. All within limits (threshold: 8000% CPU / 50GB RSS).
- **Post-run3 plan**: eval 9 arms (arm0-3 done, arm4 running, arm5-8 pending) → re-eval arm4+arm6 after predict completes → rerun empty patches → final 9×200 report.

## ✅ wake1020 11:50 · arm6 running (git fetch in progress) · eval arm3 RUNNING · key2 OK · key1 429 ~13:52 · watcher armed

- **Stale BLOCKED cleared**: top had "gateway down 9090 unreachable" — false alarm (old per-arm proxy not in use; :9100 dual-key proxy PID 3566007 HTTP 200 healthy).
- **Eval progress**: arm0 resolved=45/200 ✅, arm1 resolved=43/200 ✅, arm2 resolved=88/200 ✅, arm3 RUNNING (75 instances, 8 docker workers active, PID 1089054).
- **arm6 predict** (PID 2925077, key2/personal): 143/200 done (57 pending). Last prediction django-11790 at 11:42 (1.6KB patch). Currently doing `git fetch --depth=1` for next case (PID 3089863, ~8min elapsed, index-pack active = data flowing, not stalled).
- **Key status (11:50)**: key2 (personal) OK (direct test returned valid response). key1 (project) 429 "请等待2小时3分钟" → resets ~13:52.
- **Watcher** (PID 180243): armed for arm4 (82 pending) when key1 recovers. Polling every 30s. arm6_started=1 (won't re-start arm6).
- **Day shift** (09:3x user order): 1 arm running (arm6 on key2). When key1 recovers ~13:52 → +1 arm (arm4) = 2 arms. Only 2 arms have pending; 3rd not needed (all others DONE at 201/200).
- **Progress**: arm0-3/5/7/8 = 201/200 each (DONE). arm4 = 118/200 (82 pending). arm6 = 143/200 (57 pending). Total 1759/1800 (97.7%).
- **5min sliding window**: arm6 last pred 11:42 (8min ago) but git fetch is ACTIVE (index-pack receiving data) → NOT stalled, just slow repo setup.
- **CPU/MEM**: arm6 python 0% (waiting on git). eval docker workers running. All within limits (threshold: 8000% CPU / 50GB RSS).

## ✅ wake1019 11:43 · arm6 FIXED+restarted (59 pending) · eval arm2 RUNNING · arm4 prep'd (82 pending) · key2 OK · key1 429 ~14:00

- **Root cause found+fixed**: arm6 watcher-started predict at 11:29 immediately blocked all 36 pending cases → corrupted django workdir (`/dev/shm/.../zhulong-policy/django_django/.git` — `git checkout` failed "Could not read <sha>, internal error in revision walk"). Deleted workdir → arm6 re-cloned → first patch produced (1608B, wall=50.5s).
- **arm6 also had 23 empty-patch files (tokens=0 = 429 infra)**: `is_predicted()` saw no infra keys in prediction JSON (rc/classification absent) → treated as "ability issue" → skipped. Deleted all 23 (tokens=0 = no API call = 429, not ability). 1 file kept (django-11749, tokens=2.5M, true ability fail).
- **arm6 restarted** (PID 2925077, 59 pending = 36 missing + 23 deleted-empty, key2/personal, ~50s/case → ~50min ETA).
- **arm4 prep'd for key1 recovery (~14:00)**: deleted 77 empty-patch files (tokens=0), deleted progress file. 82 pending (63 django + 3 astropy + 5 pylint + 5 pytest + 5 scikit-learn + 1 sphinx). Django workdir already fixed by arm6 re-clone. Other workdirs checked: astropy/pylint OK, pytest/scikit-learn/sphinx missing .git (will auto-init+fetch).
- **Eval progress**: arm0 resolved=45/200 ✅, arm1 resolved=43/200 ✅, arm2 RUNNING (135 instances, started 11:32). PID 1089054.
- **Key status (11:43)**: key2 (personal) OK (recovered ~11:29). key1 (project) 429 "等待2小时23分钟" → resets ~14:00.
- **Watcher** (PID 180243): armed for arm4 when key1 recovers. arm6_started=1 (won't re-start arm6).
- **Day shift** (09:3x user order): currently 1 arm (arm6 on key2). When key1 recovers → +1 arm (arm4) = 2 arms. Only 2 arms have pending; 3rd not needed.
- **CPU/MEM**: arm6 python 0.2% / eval docker workers. All within limits.

> 📦 wake1014~1018 心跳 (10:45~11:22, run3 429 storms, both keys exhausted, eval launched, arm6 killed for empty-patch churning, watcher armed) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-09 wake1014~1018」节


> 📦 wake990~1013 心跳 (08:13~10:39, run3 94.6%→97.4%, 3-arm day shift, 429 storms, key transitions) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-09 wake990~1013」节

## ✅ wake952 03:17 · v3 report DELIVERED · user order 21:2x COMPLETE

- **v3 report**: `reports/report_harness_9way_ablation_run2_v3_zh.html` (DEDUPE_PASS 900/900, dup_dropped=0)
- **Final Pass@1** (9 arms × 100, sorted desc): arm8=63% arm6=62% arm5=60% arm4=59% arm0=58% arm7=58% arm1=54% arm3=53% arm2=51%
- **Token 口径**: 每 (arm,case) 取最后一次运行；跨 run 不累加

### 每轮唤醒必检

1. **5min 滑动窗口**：各臂 gw_proxy usage log（ts_epoch）成功请求数 → 0=卡死
2. **token 预算**：personal key 5h rolling < 80%；project key 5h rolling < 80%
3. **≥4 臂同时 5min=0** → 立即降并发
4. **项目级 key 429** → 立即 `bash night_mode_switch.sh stop` 回退 personal 1 臂
5. **ETA = 剩余 / 最近 10min 实际吞吐**；吞吐=0 → ETA=∞
6. **18:30**：nightmode 自动启动；**09:30**：nightmode 自动停止
7. **retry 规则**：只有 infra 失败（429/timeout/git-checkout）才 retry；空 patch + rc=0 = 能力问题，不许 retry
8. **arm 完成后立即启动下一个 pending 臂**（按 pending 数最少优先）

### 9×100 run2 结果（金标100 × 9臂，全部 n=100，含 token 采集）

| arm | 配置 | Pass@1 | run1 | Δ | 非空patch | Total Tok | tok/解题 | API calls | Token覆盖 |
|:--|:--|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| 8 | cline-patched/none/basic/medium | **55%** | 58% | -3pp | 85 | 218.5M | 4.0M | 4,654 | 91/100 |
| 6 | zhulong/policy/agentic/low | **51%** | 52% | -1pp | 83 | 197.3M | 3.9M | 8,004 | 77/100 |
| 5 | zhulong/policy/basic/medium | 41% | 51% | -10pp | 62 | 264.0M | 6.4M | 13,823 | 61/100 |
| 7 | zhulong/policy/agentic/medium | 41% | 50% | -9pp | 65 | 217.3M | 5.3M | 10,462 | 58/100 |
| 0 | zhulong/none/basic/low | 39% | 52% | -13pp | 63 | 167.4M | 4.3M | 7,817 | 38/100 |
| 4 | zhulong/policy/basic/low | 39% | 60% | -21pp | 65 | 173.7M | 4.5M | 6,890 | 46/100 |
| 1 | zhulong/none/basic/medium | 38% | 46% | -8pp | 61 | 147.7M | 3.9M | 7,467 | 52/100 |
| 2 | zhulong/none/agentic/low | 38% | 46% | -8pp | 64 | 181.4M | 4.8M | 7,580 | 53/100 |
| 3 | zhulong/none/agentic/medium | 36% | 48% | -12pp | 65 | 183.5M | 5.1M | 9,286 | 49/100 |

- **报告**：`reports/report_harness_9way_ablation_100_run2_zh.html`（14020B）· 生成器 `run/harness/gen_report_9way_ablation_run2.py`
- **关键发现**：
  1. arm8(cline-patched)=55% 最高，arm6(zhulong+policy+agentic+low)=51% 第二，两者无显著差异(p=0.45)
  2. arm6 token 效率最高（3.9M/解题，197.3M total），接近 arm1(3.9M/解题，147.7M total)
  3. 所有臂 run2 比 run1 下降（-3pp ~ -21pp），可能因 run2 用个人 key/deepseek-v4-flash + 429 影响 + 部分 case 复用 run1 无 usage
  4. policy 效应：arm2 vs arm6 p=0.0072 显著（policy+agentic+low 帮助大）
  5. compaction 效应：arm4 vs arm6 p=0.0266 显著（agentic 帮助 policy+low）
  6. thinking 效应：均不显著
- **sha256(ablation_set_100)** = a88158d2…09c01ec

> 📦 wake805 + 9×100 run1 结果 + 用户询问(分母/429) + 17-duplicate-runner cleanup + 旧心跳 + 旧用户令(11-25~11-29) + 关键路径速查 → daily-memories-harness/2026-12-08.md

## 关键路径速查

- **harness 源码**：`/nas_train/app.e0031982/harness/`
- **产物目录**：`doc/BaiZe-ISEDA2027/run/harness/`
- **ablation 预测目录**：`run/harness/swebench_verified_full/predictions_ablate_{0-8}_run{1,2,3}/`
- **ablation 清单**：`run/harness/swebench_verified_full/ablation_set_{100,200}.txt`
- **报告**：`reports/report_harness_9way_ablation_100_{,run2_}zh.html`
- **watcher**：`run/harness/auto_arm_watcher_run3.sh`
- **serial runner**：`run/harness/serial_arm_runner.sh`
- **9 路消融配置**：arm0-7=zhulong(policy×compact×thinking); arm8=cline-patched 3.0.76; model=deepseek-v4-flash
- **金标清单 sha256**：`a88158d237824dfbd2fb780eabefe0fdc4c2a29862eb9fa38872b2a3e09c01ec`
- **分母修复 commit**：04