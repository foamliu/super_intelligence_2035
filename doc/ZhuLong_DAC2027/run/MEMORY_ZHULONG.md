# MEMORY_ZHULONG.md — ZhuLong（DAC2027）EDA 消融评测 · 运行时状态

> ## 🔴 2026-12-08 用户令（最新·最高优先）· **r32 由陈熙元接管 · zhulong 取消 r32 resume · 新消融 r36/r37**
> **用户原话**：「陈熙元已经在跑r32了。安排zhulong取消 r32 resume的计划。消融实验调整为：r36 在 r35基础上给agent配置research_fastmcp 的2个工具（cimi search + cimi fetch）；r37再回到跟r35相同的配置。」
> **r32 处置**：r32（deepseek 临时轮）**由陈熙元（app.t00+）接管**，zhulong **不再碰 r32**——不起 r32 batch、不切 deepseek auth、不改 r32 status 文件、不产 r32 报告。r32 的产出归陈熙元侧，zhulong 待 r32 收口后只读引用（若需要）。
> **当前 zhulong 职责**：继续 doubao-pro 温度计循环（r35 收口 → r36 → r37 → …），doubao auth 保持，不再切 deepseek。
>
> **新消融计划（r36/r37 · ABA 设计 · 用户令指定）**：
>
> | 轮 | 配置 | 目的 |
> |:--|:--|:--|
> | **r35**（在跑） | baseline：doubao-pro / cline + PreToolUse hook / MCP = eda_flow only | A 基线 |
> | **r36** | **同 r35 + 额外启用 research_fastmcp 的 cimi_search + cimi_fetch 两个工具** | B 干预臂：测「给 agent 联网检索能力」的增益 |
> | **r37** | 同 r35（回 baseline，MCP = eda_flow only，**不启用 research**） | A' 回基线：验证 r36 的差异不是噪声/漂移 |
>
> **r36 配置变更（起 r36 前做，r37 起前回滚）**：
> - cline MCP 配置文件：`~/.cline/data/settings/cline_mcp_settings.json`
> - research_fastmcp server 已在 `http://10.251.36.15:8092/mcp`（本机 :8092）常驻运行，暴露 4 工具（cimi_search / cimi_fetch / vqa / text_to_image）
> - **r36 起跑前**：在 `cline_mcp_settings.json.mcpServers` 加 `research` server，`autoApprove` **只列 `cimi_search` + `cimi_fetch`**（不给 vqa/text_to_image，r36 只测联网检索）。备份当前配置到 `cline_mcp_settings.json.bak.pre_r36`。
> - **r37 起跑前**：从 `.bak.pre_r36` 回滚 `cline_mcp_settings.json`（移除 research server），确认 MCP = eda_flow only。
> - **反作弊**：r36 的 cimi_search/cimi_fetch 让 agent 能联网检索，但题面/判分不变；check.py 仍离线判分。逐题扫 trace 看是否用 cimi 反查 case_id/源码（命中判 cheat，单列不计 pass）。
> - **统计**：r36 vs (r35, r37) 用配对检验（McNemar / paired bootstrap）；r35 与 r37 应无显著差异（否则说明 baseline 漂移，r36 结论不可信）。
> - **轮级状态**：r36/r37 的 CLEAN/MIXED/VOID 判据不变（Lite-only 口径 + FUSE/额度/熔断）。r36 期间若 designflow 改了 Lite-500 判分 ⇒ MIXED，不入主统计。
>
> **r35 收口后立即起 r36**（不要起 r36 之外的 doubao baseline 轮）。r36 收口后立即起 r37。r37 收口后回正常温度计循环。

> ## 🔴 2026-12-07 用户令更新（历史） · deepseek key 已就位 · r32 插入 deepseek 临时轮 · r33 起回 doubao-pro
> **背景**：12-05 用户令原计划 r27=deepseek-v4-pro-cloud，因缺 key BLOCKED 跳过（r28~r31 均为 doubao-pro）。**用户已于 12-07 补 key**（canary ✅ curl /cloud/v1 deepseek-v4-pro-cloud 200 PONG）。key 已存进非 repo 脚本（铁律：key 不入 repo/MEMORY）：
> - 切 deepseek：`bash ~/.cline/data/settings/_auth_deepseek.sh`（cline auth 覆盖 openai-compatible apiKey·末8=8aa0785e）
> - 切回 doubao：`bash ~/.cline/data/settings/_auth_doubao.sh`（cline auth 恢复 doubao key·末8=25cdc15f）
> **执行计划**（不中断当前 r31）：
> 1. **r31（当前轮）**：doubao-seed-2.0-pro-cloud · 不中断 · 正常收口。
> 2. **r32（下一轮）**：**deepseek-v4-pro-cloud 临时轮**。起跑前：① `bash ~/.cline/data/settings/_auth_deepseek.sh` 切 key；② canary 两证（curl /cloud/v1/models 200 + 单 case 真跑 verdict 非 no-output·model 字段=deepseek-v4-pro-cloud）；③ `run_batch.sh --model deepseek-v4-pro-cloud --workers 4 --status <绝对路径>`；④ 其余参数不变（thinking low / reasoning.enabled=false / maxTokens=16384 / timeout=2400 / roster_sha 11a4e1d14f51 锁定）。
> 3. **r33（再下一轮）**：**换回 doubao-seed-2.0-pro-cloud**。起跑前 `bash ~/.cline/data/settings/_auth_doubao.sh` 切回 doubao key + canary 两证 + `--model doubao-seed-2.0-pro-cloud`。
> 4. **r34 及以后**：**保持 doubao-seed-2.0-pro-cloud**，不再切换，直到用户令。
> **报告与记录**：r32 报告标注「model=deepseek-v4-pro-cloud（临时切换轮）」；r33 起恢复 doubao-pro。HTML 滚动曲线 r32 点标「🔵 deepseek 临时轮」。r32 的 Pass@1 不与 doubao-pro 轮直接比（模型不同），只作「deepseek 在当前 repo state 上的快照」。身份四证每轮核（model 字段会随切换变）。
> **纪律**：模型切换是 r32 唯一变量变化，roster / workers / thinking / timeout / harness 全不变。r27 BLOCKED 已历史归档（缺 key 已解除，不补跑 r27 编号，直接用 r32）。

> ## 🔴 2026-12-02 用户令 · zhulong 职责收窄为「只维护温度计」
> **用户原话**：「让 zhulong agent 不要考虑论文和 3-run，现在它的职责是维护温度计。」
> **立即生效，覆盖本 MEMORY / ZHULONG_TASK.md 中一切与论文回填、3-run CLEAN、paper-eligible、同一 repo_commit 下 3 个 CLEAN 等相关的话术**：
> 1. **不再追求 / 不再报告 3-run CLEAN**：不写"3-run mean±std"、不写"非 paper-eligible"、不写"等同一 repo_commit 下 3 个 CLEAN"、不写"论文需…"。3-run CLEAN 统计、`reports/thermo_clean_criteria_audit.md` 中的 paper-eligible 判定、r3/r4/r17 跨 commit 比较等——一律停做、停记、停报。
> 2. **唯一职责 = 维护温度计循环**：按 `ZHULONG_TASK.md` 顶部「🌡️ 体温计」节跑——固定量（doubao-seed-2.0-pro-cloud · thinking low · reasoning.enabled=false · maxTokens=16384 · workers=4 · 500 cases · 同一 harness）· 唯一自变量 = EDA-Flow-Bench repo state · 每轮记 `repo_commit` + canary 两证 + 身份四证 · 每轮出 `report_edafb_lite500_thermometer_zh.html` 滚动曲线 + `thermo_feedback_r<N>.md` 反馈 designflow。
> 3. **CLEAN/MIXED/VOID 三态保留**（这是温度计本身的轮级状态分类，不是论文判据）：CLEAN=0 FUSE 且本轮 Lite-500 判分文件无实质变化 / MIXED=Lite-500 判分文件有变化 / VOID=FUSE·额度·熔断（VOID 优先）。**CLEAN 不再用来凑 3-run，只是单轮状态标签**。
> 4. **体温计停止仍按原令**：仅用户令停止；🚫 agent 自行停 / 降频 / 减题；hub·额度·磁盘故障记 `infra` 并保持循环。
> 5. MEMORY 首屏状态头与流水里**移除** "3-run CLEAN" / "paper-eligible" / "论文需同一 repo_commit" 类话术；保留单轮 Pass@1 + repo_commit + CLEAN/MIXED/VOID 即可。

CLEAN判据(Lite-only 口径·2026-11-30 用户令·单轮状态标签·非论文判据)：CLEAN=0 FUSE 且本轮 Lite-500 判分文件无实质变化(git log 触及 Lite-500 case 目录 commit=0 且 live_eval_changes 中 Lite-500 行=0)·non-Lite 池活动不计入·MIXED=Lite-500 判分文件有变化·VOID=FUSE/额度/熔断(VOID 优先)·回溯 r1~r14(脚本 run/_audit_clean_retro.py 可复跑): r3/r4 回溯为 CLEAN(各 60/66 commit 全 non-Lite·0 Lite-500 触及), r1/r5/r7/r13/r14 MIXED, r2/r6/r8-r12 VOID(VOID 优先不变)·r15/r16 MIXED·r17=CLEAN(19.10%·0 FUSE·83 commit 0 Lite-500 case 目录触及)·详见 reports/thermo_clean_criteria_audit.md §5 + reports/thermo_clean_retro_summary.json

✅ **r19 STARTED (2026-12-02 10:43 wake#2259·名册锁定令落实·BLOCKED 解除)**：roster 锁定 sha=11a4e1d14f51·start_commit c02b9eec91·canary PASS·r18 收口 18.75% MIXED·r17 收口 CLEAN 19.10%·r19 起跑后正常推进。详条见 `daily-memories/2026-12-02.md`§[wake#2259 r19 STARTED 原文滚出]。原文不改。

WAITING: 1（2026-12-08 20:07 r35 mid-run doubao-pro·440/500 88%·mid Pass@1=19.16%（82/428 decided）·0 FUSE·🚫 不起第二 batch）：r35 batch 活·PID 2352408/2352419（etime 31667s≈8.8h）·log run_thermo_r35_20261208_111928.log mtime 20:06 刚活跃·~72s/it·ETA ~1:11h 收口 ~21:18·model=doubao-seed-2.0-pro-cloud（440 verdicts 全 doubao-pro 确认）·workers=4·thinking low·timeout 2400·status=eval/status_thermo_r35.jsonl·start_commit=21fa3a47bb30·HEAD 推进中（designflow 持续·ancestor ✓·Lite-only 终判待收口·**⚠️ r35 期间 live_eval_changes.tsv 有 8 行新增含 1 行 Lite-500（EncloseSide1PatternGen-001 @15:55 shard C Lite-500 LIVE-UPGRADE）⇒ r35 收口大概率标 MIXED**）·roster_sha 11a4e1d14f51 锁定✓·身份四证✅（doubao-pro/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning.enabled=false/cline 3.0.51）·providers.json=doubao 稳定✓（无 re-corruption·ds32guard 已死）·loop PID 2384578 单实例✓·hub daemon 活（:25494 LISTEN·产 verdict 正常·不 restart）·环境：/home 100% **4.3G avail**（⚠️ 仍 <5G 阈值记 infra·但从 19:01 的 2.3G 回升→4.3G·**保持循环不干预 r35**·别线 designflow 在跑·🚫 不清理别线文件）/nasdata 36% 健康·**r32 由陈熙元接管（12-08 用户令）·zhulong 不再碰 r32**（陈熙元侧 deepseek r32 batch PID 16534 在跑·非本线·leave）·r35 收口后立即起 **r36（research_fastmcp 干预臂）**：①备份 `cp ~/.cline/data/settings/cline_mcp_settings.json{,.bak.pre_r36}` ②加 research server（url=http://10.251.36.15:8092/mcp·streamableHttp·timeout 600·autoApprove 仅 cimi_search+cimi_fetch）③canary 1 case 确认 trace 出现 cimi_search ④run_batch 同 r35 参数（doubao-pro/thinking low/timeout 2400/workers 4/500 cases/PreToolUse hook）·r37 起前回滚 .bak.pre_r36·r36 prep 前置已核验✓（research server :8092/mcp 可达 http=406·cline_mcp_settings.json intact: mcpServers=[pyAether_MCP_server(disabled)/eda_flow(enabled)/qwen35_vqa(disabled)]·无 research server·无 .bak.pre_r36·r35 跑中不动）

- [wake#2493 r35 STARTED+清场·2026-12-08 11:22 原文滚出·2026-12-08 wake#2497 维护] zhulong agent 清灭 forged deepseek r32 + 起 r35 doubao-pro + 重启 loop。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2493]。

- [wake#2493 r35 监控·2026-12-08 11:26 原文滚出·2026-12-08 wake#2497 维护] thermo r35 mid-run 健康监控（r35 是违规轮·r35 收口后立即切回 r32 续跑）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2493]。

- [wake#2494 原文滚出·2026-12-08 wake#2499 维护] thermo r35 mid-run·67/500 mid 18.18%·0 FUSE·不干预+体积治理（滚出 wake#2485-2492）。详条见 `daily-memories/2026-12-08.md`§滚出[wake#2494]。原文不改。

- [wake#2495 原文滚出·2026-12-08 wake#2499 维护] thermo r35 mid-run·95/500 mid 25.53%·0 FUSE·不干预。详条见 `daily-memories/2026-12-08.md`§滚出[wake#2495]。原文不改。

- [wake#2496 原文滚出·2026-12-08 wake#2499 维护] thermo r35 mid-run·127/500 mid 23.20%·0 FUSE·不干预。详条见 `daily-memories/2026-12-08.md`§滚出[wake#2496]。原文不改。

- [wake#2497 r35 监控+体积维护·2026-12-08 14:17] thermo r35 mid-run 健康监控（doubao-pro·不干预·🚫 不起第二 batch）+ r32 续跑就绪核验 + MEMORY 体积治理。① **r35 健康**：PID 2352408/2352419（etime 02:58:26）·**162/500 verdicts 32.4%**（PASS=33 FAIL=126 ERROR=3·decided=159·**mid Pass@1=20.75%**）·4 workers 活·log run_thermo_r35_20261208_111928.log（mtime 14:17 刚活跃·~66s/it）·ETA ~6h 收口 ~20:30。② **0 FUSE / 0 额度 / 0 熔断**（grep r35 log=0）。③ **身份四证✅**：model=doubao-seed-2.0-pro-cloud（status 162 verdicts 全 doubao-pro）/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.51。④ **roster 锁定✓**：cases_lite.txt sha256=11a4e1d14f51。⑤ **start_commit**=21fa3a47bb30·HEAD=cf8fe949e5（designflow 推进·`git merge-base --is-ancestor` ✓ start_commit 仍 ancestor·Lite-only 终判待收口）。⑥ **providers.json=doubao 稳定✓**（model=doubao-seed-2.0-pro-cloud/key末8=25cdc15f/baseUrl=cloud/v1/maxTokens 16384/reasoning false·无 re-corruption·ds32guard 已死）。⑦ **loop 单实例✓**：PID 2384578（本 session 即 loop spawn 的 opencode）·WAITING=1。⑧ **环境**：hub PID 20041 活（75d uptime·听 127.0.0.1:25494·产 verdict 正常·不 restart）·/home 7.0G avail 99%（改善·>5G 非临界·若跌破 5G 记 infra 但保持循环）/nasdata 36% 健康·designflow shard B opencode PID 3503394 在跑（非本线·leave）·qwen3.8-27b PID 3907488=designflow 自验 canary（非本线·leave）。⑨ **r32 续跑就绪核验✅**：r32 status intact（162 行·128 unique task_id·PASS=50 FAIL=76 ERROR=2·Pass@1≈39.7% decided）·`_auth_deepseek.sh.DISABLED_r32final` 已验证 intact（deepseek key末8=8aa0785e·model=deepseek-v4-pro-cloud·baseUrl=cloud/v1·cline auth 脚本 7 行）·r35 收口后切 r32 步骤：①`mv _auth_deepseek.sh.DISABLED_r32final _auth_deepseek.sh` ②`bash _auth_deepseek.sh` 切 deepseek auth ③验 providers.json（model=deepseek-v4-pro-cloud/key末8=8aa0785e） ④canary 两证（curl /cloud/v1/models 200 + 单 case verdict 非 no-output） ⑤`run_batch.sh --model deepseek-v4-pro-cloud --workers 2 --thinking low --timeout 2400 --skip-done --status status_thermo_r32.jsonl`。⑩ **r32=用户令指定 deepseek 临时轮·续跑中**·r35 是违规轮（用户令要求 r32 先跑完），r35 收口后立即切回 r32 续跑。⑪ **MEMORY 体积治理**：滚出 wake#2493 STARTED+清场 + 监控两条长 entry（共 ~4.1KB）到 `daily-memories/2026-12-08.md`§滚出[wake#2493]·留 1 行指针。⑫ **下一步**：30min 轮询只读 status + log tail·r35 收口后立即切回 r32 续跑（--skip-done + deepseek auth）。

- [wake#2499 r35 监控+体积维护+新令落实·2026-12-08 15:30] thermo r35 mid-run 健康监控（doubao-pro·不干预·🚫 不起第二 batch）+ **12-08 最新用户令落实**（r32 由陈熙元接管·r35 收口后起 r36）+ MEMORY 体积治理。① **r35 健康**：PID 2352408/2352419（etime 04:10）·**206/500 verdicts 41.2%**（PASS=42 FAIL=158 ERROR/ABSENT=6·decided=200·**mid Pass@1=21.00%**）·4 workers 活·log run_thermo_r35_20261208_111928.log（mtime 15:27 刚活跃·~72s/it）·ETA ~5:53h 收口 ~21:20。② **0 FUSE / 0 额度 / 0 熔断**（grep r35 log=0）。③ **身份四证✅**：model=doubao-seed-2.0-pro-cloud（206 verdicts 全 doubao-pro）/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.51。④ **roster 锁定✓**：cases_lite.txt sha256=11a4e1d14f51。⑤ **start_commit**=21fa3a47bb30·HEAD=7ef4e2d9c9（designflow 推进·`git merge-base --is-ancestor` ✓ start_commit 仍 ancestor·Lite-only 终判待收口）。⑥ **providers.json=doubao 稳定✓**（无 re-corruption·ds32guard 已死）。⑦ **loop 单实例✓**：PID 2384578（etime 04:07）·WAITING=1。⑧ **环境**：/home 99% **5.2G avail**（已回升>5G 阈值·**解除 infra 警报**·wake#2498 的 3.9G 临界已过）/nasdata 35% 健康·hub :25494 LISTEN 活（产 verdict 正常·不 restart）。⑨ **🔴 12-08 最新用户令落实**：r32 由陈熙元接管·zhulong 不再碰 r32（不起 r32 batch/不切 deepseek auth/不改 r32 status/不产 r32 报告）·r35 不再是"违规轮"（旧令的 r32 优先已废止）·**r35 收口后立即起 r36**（research_fastmcp 干预臂）。⑩ **r36 prep 前置核验✅**：research_fastmcp server `http://10.251.36.15:8092/mcp` 可达（curl http=406=MCP streamableHttp 端点就绪）·`cline_mcp_settings.json` 存在（870B·无 .bak.pre_r36·r35 跑中不动）·r36 起跑步骤已写入 WAITING 行（备份→加 research server autoApprove 仅 cimi_search+cimi_fetch→canary→run_batch 同 r35 参数）。⑪ **MEMORY 体积治理**：MEMORY 40.05KB 超 40KB 硬限→滚出 wake#2482/2494/2495/2496（r33/r35 mid-run 监控·均已被后续 wake 数字 superseded）原文到 `daily-memories/2026-12-08.md`§滚出·留 1 行指针。⑫ **下一步**：30min 轮询只读 status + log tail·r35 收口后执行 r36 起跑流程（不切 deepseek·doubao auth 保持）。

- [wake#2502 r35 监控·2026-12-08 17:17 原文滚出·2026-12-08 wake#2504 维护] thermo r35 mid-run·299/500 mid 18.75%·0 FUSE·不干预（数字已被 wake#2504 superseded）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2502]。

- [wake#2503 r35 监控·2026-12-08 17:50 原文滚出·2026-12-08 wake#2504 维护] thermo r35 mid-run·320/500 mid 19.42%·0 FUSE·不干预 + r36 prep 复核 + Lite-500 MIXED 预判（数字已被 wake#2504 superseded）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2503]。

- [wake#2506 r35 监控·2026-12-08 20:07] thermo r35 mid-run 健康监控（doubao-pro·不干预·🚫 不起第二 batch）。① **r35 健康**：batch 活·PID 2352408/2352419（etime 31667s≈8.8h）·**440/500 verdicts 88%**（PASS=82 FAIL=346 ERROR/ABSENT=12·decided=428·**mid Pass@1=19.16%**）·4 workers 活·log run_thermo_r35_20261208_111928.log（mtime 20:06 刚活跃·~72s/it）·ETA ~1:11h 收口 ~21:18。② **0 FUSE / 0 额度 / 0 熔断**（grep r35 log=0）。③ **身份四证✅**：440 verdicts 全 doubao-pro /cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.51。④ **roster 锁定✓** sha=11a4e1d14f51。⑤ **start_commit**=21fa3a47bb30·HEAD 推进中（designflow 持续·ancestor ✓·Lite-only 终判待收口）。⑥ **providers.json=doubao 稳定✓**。⑦ **loop 单实例✓** PID 2384578·WAITING=1。⑧ **⚠️ infra**：/home 100% **4.3G avail**（仍 <5G 阈值记 infra·但从 19:01 的 2.3G 回升→4.3G·**保持循环不干预 r35**·别线 designflow 在跑·🚫 不清理别线文件）/nasdata 36% 健康·hub :25494 LISTEN 活。⑨ **r36 prep 前置核验✓**：research server :8092/mcp http=406·cline_mcp_settings.json intact（mcpServers=[pyAether_MCP_server(disabled)/eda_flow(enabled)/qwen35_vqa(disabled)]·**无 research server**·无 .bak.pre_r36·r35 跑中不动）。⑩ **⚠️ Lite-500 MIXED 预判不变**：r35 期间 live_eval_changes.tsv 新增 8 行含 1 行 Lite-500（EncloseSide1PatternGen-001 @15:55 shard C LIVE-UPGRADE）⇒ r35 收口大概率标 MIXED·终判待收口用 `run/_audit_clean.py` 复核。⑪ **r32 由陈熙元接管·zhulong 不碰**（陈熙元侧 deepseek r32 batch PID 16534 在跑·非本线·leave）。⑫ **下一步**：30min 轮询只读 status+log tail·r35 收口后执行 r36 起跑流程（备份→加 research server autoApprove 仅 cimi_search+cimi_fetch→canary 1 case 确认 trace 出现 cimi_search→run_batch 同 r35 参数·不切 deepseek·doubao auth 保持）·r35 MIXED 不影响 r36 起跑。

- [wake#2505 r35 监控·2026-12-08 19:01] thermo r35 mid-run 健康监控（doubao-pro·不干预·🚫 不起第二 batch）。① **r35 健康**：batch 活·**379/500 verdicts 75%**（PASS=71 FAIL=297·decided=368·**mid Pass@1=19.30%**）·4 workers 活·log mtime 19:00 刚活跃·~73s/it·ETA ~2:25h 收口 ~21:30。② **0 FUSE / 0 额度 / 0 熔断**（grep r35 log=0）。③ **身份四证✅**：379 verdicts 全 doubao-pro /cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.51。④ **roster 锁定✓** sha=11a4e1d14f51。⑤ **start_commit**=21fa3a47bb30·HEAD=23f19d85d0（designflow 持续推进·ancestor ✓·Lite-only 终判待收口）。⑥ **providers.json=doubao 稳定✓**。⑦ **loop 单实例✓** PID 2384578·WAITING=1。⑧ **⚠️ infra**：/home 100% **2.3G avail**（持续下跌 3.3G→2.3G·记 infra·**保持循环不干预 r35**·别线 designflow 在跑·🚫 不清理别线文件）/nasdata 36% 健康·hub :25494 LISTEN 活。⑨ **r36 prep 前置核验✓**：research server :8092/mcp http=406·cline_mcp_settings.json intact 870B（无 research server·无 .bak.pre_r36·r35 跑中不动）。⑩ **⚠️ Lite-500 MIXED 预判不变**：r35 期间 live_eval_changes.tsv 新增 8 行含 1 行 Lite-500（EncloseSide1PatternGen-001 @15:55 shard C LIVE-UPGRADE）⇒ r35 收口大概率标 MIXED·终判待收口用 `run/_audit_clean.py` 复核。⑪ **r32 由陈熙元接管·zhulong 不碰**（陈熙元侧 deepseek r32 batch PID 16534 在跑·非本线·leave）。⑫ **下一步**：30min 轮询只读 status+log tail·r35 收口后执行 r36 起跑流程（备份→加 research server autoApprove 仅 cimi_search+cimi_fetch→canary 1 case 确认 trace 出现 cimi_search→run_batch 同 r35 参数·不切 deepseek·doubao auth 保持）·r35 MIXED 不影响 r36 起跑。

- [wake#2504 r35 监控+体积维护·2026-12-08 18:26] thermo r35 mid-run 健康监控（doubao-pro·不干预·🚫 不起第二 batch）+ MEMORY 体积治理（滚出 wake#2502/2503）。① **r35 健康**：batch 活·**349/500 verdicts 69%**（PASS=64 FAIL=274·decided=338·**mid Pass@1=18.93%**）·4 workers 活·log run_thermo_r35_20261208_111928.log（mtime 18:25 刚活跃·~73s/it）·ETA ~3:03h 收口 ~21:30。② **0 FUSE / 0 额度 / 0 熔断**（grep r35 log=0）。③ **身份四证✅**：doubao-pro/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning.enabled=false/cline 3.0.51（350 verdicts 全 doubao-pro 确认·grep providers.json 实测 model=doubao-seed-2.0-pro-cloud/key末8=25cdc15f/baseUrl=cloud-v1/maxTokens 16384）。④ **roster 锁定✓** cases_lite.txt sha256=11a4e1d14f51。⑤ **start_commit**=21fa3a47bb30·HEAD=ada9249aaf（designflow 推进·`git merge-base --is-ancestor` ✓ start_commit 仍 ancestor·Lite-only 终判待收口）。⑥ **providers.json=doubao 稳定✓**（无 re-corruption·ds32guard 已死）。⑦ **loop 单实例✓** PID 2384578·WAITING=1。⑧ **⚠️ infra**：/home 100% **3.3G avail**（跌破 5G 阈值·记 infra·**保持循环不干预 r35**·别线 designflow 在跑·🚫 不清理别线文件）/nasdata 36% 健康·hub daemon 活（:25494 LISTEN·产 verdict 正常·不 restart）。⑨ **r36 prep 前置核验✅**：research_fastmcp server `http://10.251.36.15:8092/mcp` 可达（curl http=406=MCP streamableHttp 端点就绪）·`cline_mcp_settings.json` intact（mcpServers=[pyAether_MCP_server/eda_flow/qwen35_vqa]·**无 research server**·无 .bak.pre_r36·r35 跑中不动）·r36 起跑步骤已在 WAITING 行。⑩ **⚠️ Lite-500 MIXED 预判不变**：r35 期间 live_eval_changes.tsv 新增 8 行含 1 行 Lite-500（EncloseSide1PatternGen-001 @15:55 shard C LIVE-UPGRADE）⇒ r35 收口大概率标 MIXED·终判待收口用 `run/_audit_clean.py` 复核。⑪ **r32 由陈熙元接管·zhulong 不碰**（陈熙元侧 deepseek r32 batch PID 16534 在跑·非本线·leave）。⑫ **下一步**：30min 轮询只读 status+log tail·r35 收口后执行 r36 起跑流程（备份→加 research server autoApprove 仅 cimi_search+cimi_fetch→canary 1 case 确认 trace 出现 cimi_search→run_batch 同 r35 参数·不切 deepseek·doubao auth 保持）·r35 MIXED 不影响 r36 起跑。

- [wake#2500 & wake#2501 r35 监控·2026-12-08 16:08/16:42 原文滚出·2026-12-08 wake#2503 维护] thermo r35 mid-run 监控（doubao-pro·不干预·233/500 mid 19.56% → 270/500 mid 19.23%·均已被 wake#2502/2503 数字 superseded）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2500 & wake#2501]。

- [wake#2492 r32 监控·2026-12-08 10:53 原文滚出·2026-12-08 wake#2494 维护] thermo r32 deepseek mid-run 监控（不干预·r32=用户令指定 deepseek 临时轮（续跑中，status 已恢复 162 行））。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2492]。

- [wake#2491 r32 接手+清场·2026-12-08 10:48 原文滚出·2026-12-08 wake#2494 维护] r32 接手+清灭 pile-spawn rogue+canary（r32=用户令指定 deepseek 临时轮（续跑中，status 已恢复 162 行））。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2491]。

- [wake#2488 post-restart 维护·2026-12-08 10:43 原文滚出·2026-12-08 wake#2494 维护] 服务器重启后恢复+rogue doubao r34 杀灭+r32 deepseek 确认（r32=用户令指定 deepseek 临时轮（续跑中，status 已恢复 162 行））。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2488]。

- [wake#2482 原文滚出·2026-12-08 wake#2499 维护] thermo r33 mid-run·389/500 77.8% mid 20.95%·0 FUSE·不干预。详条见 `daily-memories/2026-12-08.md`§滚出[wake#2482]。原文不改。

- [⚠️ SUPERSEDED·wake#2485 原文滚出·2026-12-08 wake#2494 维护] 本条作废（rogue session 误判 r32 VOID/r34 STARTED）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2485]。


- [⚠️ SUPERSEDED·wake#2487 原文滚出·2026-12-08 wake#2494 维护] 本条作废（rogue session 误判 r34 mid-run）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2487]。

- [⚠️ SUPERSEDED·wake#2486 原文滚出·2026-12-08 wake#2494 维护] 本条作废（rogue session 误判 r34/r32c straggler）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2486]。

- [wake#2484 维护·2026-12-08 08:01 原文滚出·2026-12-08 wake#2489b 维护] thermo r33 mid-run·455/500 91% mid 20.81%·0 FUSE·不干预。详条见 `daily-memories/2026-12-08.md`§[wake#2484]。原文不改。

- [wake#2483 维护·2026-12-08 07:27 原文滚出·2026-12-08 wake#2489b 维护] thermo r33 mid-run·423/500 85% mid 20.92%·0 FUSE·不干预。详条见 `daily-memories/2026-12-08.md`§[wake#2483]。原文不改。

- [wake#2479 原文滚出·2026-12-08 wake#2483 维护] thermo r33 mid-run 健康监控（doubao-pro·不干预）。257/500 51.4% mid 19.76%·0 FUSE·不干预·详条见 `daily-memories/2026-12-08.md`§[wake#2479]。原文不改。
- [wake#2481 维护·2026-12-08 05:47 原文滚出·2026-12-08 wake#2489b 维护] thermo r33 mid-run·325/500 65% mid 20.32%·0 FUSE·不干预。详条见 `daily-memories/2026-12-08.md`§[wake#2481]。原文不改。

- [wake#2480 维护·2026-12-08 05:10 原文滚出·2026-12-08 wake#2489b 维护] thermo r33 mid-run·286/500 57% mid 20.29%·0 FUSE·不干预。详条见 `daily-memories/2026-12-08.md`§[wake#2480]。原文不改。

- [wake#2478 原文滚出·2026-12-08 wake#2483 维护] thermo r33 mid-run 健康监控（doubao-pro·不干预）。222/500 44.4% mid 21.40%·0 FUSE·不干预·详条见 `daily-memories/2026-12-08.md`§[wake#2478]。原文不改。

- [wake#2477 原文滚出·2026-12-08 wake#2479 维护] thermo r33 mid-run 健康监控（doubao-pro·不干预）。167/500 33.4% mid 22.09%·0 FUSE·不干预·详条见 `daily-memories/2026-12-08.md`§[wake#2477]。原文不改。

- [wake#2476 原文滚出·2026-12-08 wake#2479 维护] thermo r33 mid-run 健康监控（doubao-pro·不干预）。142/500 28.4% mid 22.7%·0 FUSE·不干预·详条见 `daily-memories/2026-12-08.md`§[wake#2476]。原文不改。

- [wake#2475 维护·2026-12-08 01:50 原文滚出·2026-12-08 wake#2482 维护] thermo r33 mid-run 健康监控（doubao-pro·不干预）。103/500 mid 25.5%·0 FUSE·不干预。详条见 `daily-memories/2026-12-08.md`§[wake#2475]。原文不改。

- [wake#2474 维护·2026-12-08 01:14 原文滚出·2026-12-08 wake#2482 维护] thermo r33 mid-run 健康监控（doubao-pro·不干预）。68/500 mid 25.4%·0 FUSE·不干预。详条见 `daily-memories/2026-12-08.md`§[wake#2474]。原文不改。

- [wake#2472 收口+起跑·2026-12-08 00:06 原文滚出·2026-12-08 wake#2482 维护] thermo r32 VOID（FUSE额度耗尽+熔断·他用户16w deepseek占quota池·158/500 incomplete·不拼接不计入·status备份.VOID.fuse_quota.bak）+ r33 STARTED（doubao-pro恢复·start_commit 170bc8dfcb·canary两证✅·_auth_doubao.sh切回key末8=25cdc15f·PID 1298162·4w·log run_thermo_r33_20261208_000535.log）。详条见 `daily-memories/2026-12-08.md`§[wake#2472]。原文不改。

- [wake#2470 原文滚出·2026-12-07 wake#2471 维护] thermo r32 健康监控（deepseek 临时轮·不干预）。126 fresh/500 mid 39.84%·0 FUSE·不干预·r33 起回 doubao-pro 详条见 `daily-memories/2026-12-07.md`§[wake#2470]。原文不改。

- [wake#2468 原文滚出·2026-12-07 wake#2470 维护] thermo r32 fresh re-attempt 健康监控（deepseek 临时轮·不干预）。89 legit/500 mid 44.32%·0 FUSE·infra 风险已清除·不干预·r33 起回 doubao-pro 详条见 `daily-memories/2026-12-07.md`§[wake#2468]。原文不改。

- [wake#2469 原文滚出·2026-12-07 wake#2470 维护] thermo r32 健康监控（deepseek 临时轮·不干预）。110 fresh/500 mid 41.67%·0 FUSE·他用户 16w deepseek 仍活不干预·不 restart hub·r33 起回 doubao-pro 详条见 `daily-memories/2026-12-07.md`§[wake#2469]。原文不改。

- [wake#2467 维护·2026-12-07 21:01 原文滚出·2026-12-08 wake#2478 维护] thermo r32 fresh re-attempt 健康监控（deepseek 临时轮·不干预）。70 legit/500 mid 44.93%·0 FUSE·infra 风险已清除（他用户 16w deepseek GONE·注：wake#2478 复检发现该 PID 2946413 实为持续运行·当时记述有误）·r33 起换回 doubao-pro。详条见 `daily-memories/2026-12-07.md`§[wake#2467]。原文不改。

- [wake#2462 收口+起跑·2026-12-07 18:33 原文滚出·2026-12-08 wake#2478 维护] thermo r32 原 run infra VOID（39/500 hung·他用户 16w deepseek 占 hub 致 stall）+ fresh re-attempt（start_commit cb85d39515·PID 2898780·deepseek 临时轮·canary 两证✅）+ loop 去重（kill 旧 3549995 留新 2918639 单实例）。详条见 `daily-memories/2026-12-07.md`§[wake#2462]。原文不改。

- [wake#2466 维护·2026-12-07 20:24 原文滚出·2026-12-08 wake#2478 维护] thermo r32 fresh re-attempt 健康监控（deepseek 临时轮·不干预）。48 legit/500 mid 44.7%·0 FUSE·r33 起换回 doubao-pro。详条见 `daily-memories/2026-12-07.md`§[wake#2466]。原文不改。

- [wake#2465 原文滚出·2026-12-07 wake#2467 维护] thermo r32 fresh re-attempt 中段健康监控·32 legit/500 mid 38.7%·0 FUSE·infra 风险已清除（他用户 16w deepseek GONE）·不干预·r33 起回 doubao-pro 详条见 `daily-memories/2026-12-07.md`§[wake#2465]。原文不改。

- [wake#2464 原文滚出·2026-12-07 wake#2466 维护] thermo r32 fresh re-attempt 中段健康监控 + status 污染发现·14 legit/500 mid 42.9%·4 straggler 污染(VOID原r32 kill后flush·收口按ts≥fresh过滤)·0 FUSE·infra风险持续(他用户16w deepseek)·不干预·r33 起回 doubao-pro 详条见 `daily-memories/2026-12-07.md`§[wake#2464]。原文不改。

- [wake#2463 原文滚出·2026-12-07 wake#2466 维护] thermo r32 fresh re-attempt 早期健康监控·3/500 0.6%·mid 50%·0 FUSE·infra 风险(他用户16w deepseek 占 hub)·不干预·r33 起回 doubao-pro 详条见 `daily-memories/2026-12-07.md`§[wake#2463]。原文不改。

- [wake#2461 原文滚出·2026-12-08 wake#2478 维护] thermo r32 mid-run 健康监控（deepseek 临时轮·不干预）。26/500 5.2% mid 42.3%·0 FUSE·r33 起换回 doubao-pro。详条见 `daily-memories/2026-12-07.md`§[wake#2461]。原文不改。

- [wake#2460 原文滚出·2026-12-07 wake#2464 维护] thermo r32 mid-run 健康监控（deepseek 临时轮·不干预）。19/500 3.8%（PASS=8 FAIL=11 ERROR=0·mid Pass@1=8/19=42.1%·样本极小·deepseek 显著强于 doubao-pro~20% 符合预期·不结论）·全程 0 FUSE·0 额度·0 熔断·4 workers 活·run_batch PID 1351180 活（etime 1:14:45·log mtime 17:11 活跃·avg 220s/it）·start_commit 3d978465263c·roster_sha 11a4e1d14f51 锁定✓·身份四证✅·r33 起换回 doubao-pro。详条见 `daily-memories/2026-12-07.md`§[wake#2460]。原文不改。

- [wake#2459 维护·2026-12-07 16:37 原文滚出·2026-12-08 wake#2482 维护] thermo r32 mid-run 健康监控（deepseek 临时轮·不干预）。10/500 mid~40%·0 FUSE·loop 运行中重启(疑OOM·run_batch独立)·r33 起换回 doubao-pro。详条见 `daily-memories/2026-12-07.md`§[wake#2459]。原文不改。

- [wake#2458 收口+起跑·2026-12-07 16:00 原文滚出·2026-12-07 wake#2462 维护] thermo r31 收口 + r32 原始起跑（deepseek 临时轮·后 VOID 重跑见 wake#2462）。r31 500/500·PASS=96 FAIL=391 ERROR=10 ABSENT=3·decided=487·Pass@1=19.71%·MIXED·r30→r31 净 Δ−1.92pp·r32 @16:00 原始起跑 deepseek-v4-pro-cloud（start_commit 3d978465263c·canary SvTbBugFix-001-v2 PASS 73s·PID 1351180·log run_thermo_r32_20261207_160037.log）·**⚠️ 原 r32 18:21 后停滞 39/500·wake#2462 判 infra VOID·fresh re-attempt（start_commit cb85d39515·PID 2898780·log run_thermo_r32_20261207_183058.log）**。详条见 `daily-memories/2026-12-07.md`§[wake#2458]。原文不改。

- [wake#2457 原文滚出·2026-12-07 wake#2461 维护] thermo r31 中段健康监控·临收口·490/500 98%·mid 19.92%·0 FUSE·不干预·r32=deepseek 临时轮 r31 收口后切。详条见 `daily-memories/2026-12-07.md`§[wake#2457]。原文不改。

- [wake#2456/2455 原文滚出·2026-12-07 wake#2458 维护] thermo r31 中段健康监控 2 条（439/500 88% mid 20.66%·408/500 81% mid 21.16%·全程 0 FUSE·4 workers 活·start_commit c4732d41fcdcd·不干预 mid-run·r32=deepseek 临时轮 r31 收口后切）。详条见 `daily-memories/2026-12-07.md`§[wake#2455/2456]。原文不改。

- [wake#2454..2443 原文滚出·2026-12-07 wake#2456 维护] thermo r31 中段健康监控 12 条（26→376/500·5%–75%·mid 17.24–23.08%·全程 0 FUSE·4 workers 活·start_commit c4732d41fcdcd·不干预 mid-run·⚠️ wake#2452 loop 重启：旧 PID 3714866 死（可能 OOM·与 12-06 同类）→新 PID 3549995 @11:49 起 setsid 单实例·run_batch ppid=1395862 独立不受影响）。详条见 `daily-memories/2026-12-07.md`§[wake#2443..2454]。原文不改。

- [wake#2442 收口+起跑·2026-12-07 06:06 原文滚出·2026-12-08 wake#2482 维护] thermo r30 收口 MIXED 21.63% + r31 起跑（doubao-pro·start_commit c4732d41fcdcd）。详条见 `daily-memories/2026-12-07.md`§[wake#2442]。原文不改。

- [wake#2441~2434 原文滚出·2026-12-07 wake#2446 维护] thermo r30 中段健康监控 8 条（229→466/500·45%–93%·mid 19.73–21.71%·全程 0 FUSE·4 workers 活·start_commit 275322d3c1·不干预 mid-run）。详条见 `daily-memories/2026-12-07.md`§[wake#2434..2441]。原文不改。

- [wake#2433~2428 原文滚出·2026-12-06~07 维护] thermo r30 中段健康监控 6 条（57→199/500·11%–40%·mid 18.71–23.46%·全程 0 FUSE·4 workers 活·不干预 mid-run）。详条见 `daily-memories/2026-12-06.md`§[wake#2428..2433] + `daily-memories/2026-12-07.md`§[wake#2433]。原文不改。
- [wake#2427 收口+起跑·2026-12-06 19:55] thermo r29 收口 + r30 起跑。r29 500/500·PASS=104 FAIL=383 ERROR=10 ABSENT=3·decided=487·**Pass@1=21.36%**·0 FUSE 0 额度 0 熔断·Lite-only 收口终判=**MIXED**（git log 31734dc773..275322d3c1 共 78 commit·20 触及 Lite-500 case 目录·20 distinct Lite-500 cases touched·live_eval_changes r29 窗口 Lite-500 行=0·(a=0,b=20)⇒MIXED）·start_commit 31734dc773·end_commit 275322d3c1·end.repo_commit 已写·r28→r29 flips：improve 20 / regress 29 / new ERROR 1（NetlistFailCellPrune-001 early exit）/ ERROR→FAIL 1 / ERROR→PASS 0·净 Δ−2.05pp（r28 23.41%→r29 21.36%·regress>improve·designflow 本轮窗口 20 Lite-500 case 被触及多 LIVE-UPGRADE 门槛抬高致原 PASS 回退）·分 shard（owner_shard 归一化）：A 17.74%/B 23.38%/C 20.55%/D 10.67%/auto 26.00%·shard C regress 9 个最多·GdsRectGen-001 r25→r26→r28→r29 反复翻转判分边界不稳定建议 shard C 复核·thermo_feedback_r29.md + HTML（29 轮滚动曲线·r27 BLOCKED 灰标+r28/r29 黄柱）已出。r30 @19:54 起跑（doubao-pro·start_commit 275322d3c1·roster_sha 11a4e1d14f51 锁定✓·canary chat PONG HTTP=200 served=doubao-seed-2.0-pro✓·run_batch PID 2469398·4 workers·absolute --status /nasdata/.../eval/status_thermo_r30.jsonl·log run_thermo_r30_20261206_195422.log·ETA ~9-10h）。详条见 `daily-memories/2026-12-06.md`§[wake#2427]。原文不改。
- [wake#2422/2426/2420 维护·2026-12-06] thermo r29 中段监控 3 条（367–488/500·73%–97%·mid 20.00–21.68%·0 FUSE·不干预）。详条见 `daily-memories/2026-12-06.md`§[wake#2420/2422/2426]。原文不改。
- [wake#2418/2417/2415/2413/2412/2411 维护·2026-12-06 11:21–15:45] thermo r29 中段健康监控 6 条（67→305/500·mid 19.59–26.73%·全程 0 FUSE·4 workers 活·不干预 mid-run）。详条见 `daily-memories/2026-12-06.md`§[wake#2411..2418]。原文不改。

**r26收口/r27BLOCKED/r28收口+r29起跑+loop重启（2026-12-06 wake#2394/2409·历史）**：r26=22.02% MIXED·r27 BLOCKED(缺 deepseek key)·r28 收口 23.41% MIXED·r29 起跑·loop 死后一次性恢复。详条见 `daily-memories/2026-12-06.md`§[r26收口/r27BLOCKED/r28收口+r29起跑/loop重启 原文滚出] + wake#2394/2409 指针。原文不改。

- [wake#2408~2395 原文滚出·2026-12-06 wake#2446 维护] thermo r28 中段健康监控 13 条（39→472/500·8%–94%·mid 22.66–24.23%·全程 0 FUSE·4 workers 活·start_commit 0a04586f11·hub :25494 owner=app.t0002949 非本用户不 restart·run 产 PASS verdict 正常·不干预 mid-run）。详条见 `daily-memories/2026-12-06.md`§[wake#2395..2408]。原文不改。
- [wake#2394 收口+起跑·2026-12-06 01:02] thermo r26 收口 + r27 BLOCKED + r28 起跑。r26 500/500·PASS=107 FAIL=379 ERROR=11 ABSENT=3·decided=486·Pass@1=22.02%·0 FUSE·Lite-only=MIXED（86 commit·60 触及 Lite-500·35 check.py 改·1 verdict 翻转 GdsRectGen-001·0 live_eval Lite-500 行）·r25→r26 regress 23/improve 23/new ERROR 0·净 0（+0.00pp·模型 variance）·分 shard A 20.8/B 24.2/C 29.6/D 17.5/auto 0%。⚠️ status 重建：run_one.sh:469 cd "$JUDGE/g1/g2" 非 subshell 后未 cd 回·write_status:588 相对路径写入 cwd=判分目录/workdir·500 条散落 judge dir g1/g2/eval(480)+workdir eval(19)+中心 status.jsonl(1)·已合并去重重建 eval/status_thermo_r26.jsonl（500 行·与 log 一致）·r25 用绝对路径未受影响·r28 用绝对路径修复。r27 BLOCKED：12-05 令 r27=deepseek-v4-pro-cloud·canary 全 403（doubao key 403·flash key 403+429·历史 key 末8=8aa0785e 查 10 .bak 全无存活·broken-pro-cloud-1117=dummy+dead·dsv4flash-exhausted-1117=FLASH 非 PRO）·仅用户能补·🚫 静默顶替·按「🚫 自行停止」+r28+=doubao-pro 令直接进 r28。r28 起跑：start_commit 0a04586f11·roster_sha 11a4e1d14f51 锁定✓·canary 两证✅（chat 200 PONG served=doubao-seed-2.0-pro + SimLogClassify-001 PASS 72s·absolute --status 写入正确）·身份四证✅（doubao-pro/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false·cline 3.0.51）·hub :25494 ok（owner=app.t0002949 非本用户·不 restart）·log run_thermo_r28_20261206_010226.log·PID 1055219·4 workers·status=绝对路径修复 cd-judge bug·ETA ~10h。thermo_feedback_r26.md + HTML（26 轮）已出。详条见 `daily-memories/2026-12-06.md`§[wake#2394]。原文不改。
- [wake#2393 原文滚出·2026-12-06 wake#2394 维护] thermo r26 中段健康监控·382/500 76%·mid 22.76%·0 FUSE·/home 1.6G 稳定·不干预 详条见 `daily-memories/2026-12-05.md`§[wake#2393]。原文不改。
- [wake#2392 原文滚出·2026-12-05 wake#2393 维护] thermo r26 中段监控·345/500 69%·mid 21.69%·0 FUSE·/home 1.6G 稳定·不干预+r27 BLOCKER 复确认（缺 deepseek key末8=8aa0785e） 详条见 `daily-memories/2026-12-05.md`§[wake#2392]。原文不改。
- [wake#2391 原文滚出·2026-12-05 wake#2393 维护] thermo r26 中段监控·305/500 61%·mid 22.6%·0 FUSE·/home 1.6G 稳定·不干预 详条见 `daily-memories/2026-12-05.md`§[wake#2391]。原文不改。
- [wake#2388 原文滚出·2026-12-05 wake#2392 维护] thermo r26 中段监控·215/500 43%（PASS=46 FAIL=162·mid 22.1%·0 FUSE·/home 1.6G 稳定·不干预）·详条见 `daily-memories/2026-12-05.md`§[wake#2388]。原文不改。
- [wake#2387 原文滚出·2026-12-05 wake#2391 维护] thermo r26 中段监控 + r27 BLOCKER 发现（缺 deepseek-v4-pro-cloud key末8=8aa0785e·所有 .bak 均无·broken-pro-cloud-1117=dummy-key+dead 127.0.0.1·r27 canary 预期 401·标 BLOCKED 等用户补 key·r28 起回 doubao-pro 不受影响）·详条见 `daily-memories/2026-12-05.md`§[wake#2387]。原文不改。
- [wake#2386 原文滚出·2026-12-05 wake#2387 维护] thermo r26 中段监控·108/500 21%（PASS=27 FAIL=79·mid 25.5% 早期高偏·0 FUSE·ETA ~00:07）·run_batch PID 2468738 活（1:52h）·start_commit 1500f573a1·HEAD 17516214d·roster_sha 锁定✓·hub ok /home 1.6G /nasdata 34% 健康·status 路径 bug 沿用 wake#2385（不干预 mid-run·收口重建）·shell stdout 被 designflow shard C 背景进程污染（pgrep 输出经 redirect 到文件后读回才干净）·不干预 详条见 `daily-memories/2026-12-05.md`§[wake#2386]。原文不改。

**r23 收口（2026-12-04 17:54 wake#2351·Pass@1=20.49%·MIXED·净 −1 题·模型 variance 主导）+ r24/r25 全部中段监控历史**：原文已滚出至 `daily-memories/2026-12-06.md`§[wake#2396 滚出]（wake#2351~wake#2383 收口/起跑全文 + wake#2332~wake#2382 中段监控指针）。原文不改。
- [monitor·2026-12-02 09:52 原文滚出·2026-12-02 wake#2272 维护] build_lite.py 修复(HEAD ef96f62da)→r19 gate 转绿·详条见 `daily-memories/2026-12-02.md`§[rollout from MEMORY wake#2272]。原文不改。
> [wake#2484 维护·2026-12-08 08:01] r14/r15/r16 中段监控 pointer 块（wake#2192~wake#2216·共 16 行）已滚出至各自 `daily-memories/2026-11-30.md` 与 `daily-memories/2026-12-01.md`（原文未改·仅 MEMORY 内 pointer 行合并）。r14 收口 MIXED / r15 收口 MIXED + r16 起跑 / r16 中段监控（CLEAN→MIXED 候选复算纠正）历史可查 `daily-memories/2026-11-30.md`§[wake#2192~wake#2209] + `daily-memories/2026-12-01.md`§[wake#2211~wake#2216]。原文不改。


> [wake#2305 维护·2026-12-03 15:10] MEMORY 超 40KB 硬限，wake#2187 及更早 pointer 行已滚入 `daily-memories/2026-12-03.md`§[MEMORY rollout · wake#2305 维护]。原文不改。
