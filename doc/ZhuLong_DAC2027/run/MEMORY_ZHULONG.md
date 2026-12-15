# MEMORY_ZHULONG.md — ZhuLong（DAC2027）EDA 消融评测 · 运行时状态

> ## ✅ 2026-12-12 用户令（端口扫描 8650–8670）· **已闭合 + 已按 §10 归档**
> 用户原话：「安排 zhulong 扫描一下 .75 服务器 8650-8670 这21个端口」。
> **结论**：首扫 12-12 09:09 + 28 次冗余复扫均逐字一致 ⇒ **OPEN=[] / 22=closed / ping=100% loss ⇒ 判定=整机宕**（无端口漂移）。
> **归档**：扫描令【原文】已搬入 `ZHULONG_TASK_ARCHIVE.md` §「2026-12-12 端口扫描 8650–8670」；`ZHULONG_TASK.md` 顶部留 1 行指针。下一轮起 loop 回归常规 TCP 探针(8670+:22)复检，不再重跑全 21 端口扫描。
> `.75` 仍未恢复（自 wake#2602 12-11 17:29 起 ~32.5h）· r44 不 resume（防 173 案 L2.live infra-FAIL 污染）· 常规复检继续。

> ## 🔴 2026-12-09 用户令（最新·最高优先）· **r36 cimi 失效根因已定位并修复 · r37 收口后重跑 r36（新编号）**
> **用户原话**（2026-12-08）：「消融实验调整为：r36 在 r35基础上给agent配置research_fastmcp 的2个工具（cimi search + cimi fetch）；r37再回到跟r35相同的配置」+（2026-12-09）「升级 cline + canary 加强」。
>
> **r36 失效根因（2026-12-09 RCA 定位，详见 `reports/RCA_r36_cimi_search_failure_zh.html`）**：
> PreToolUse hook（`EDA-Flow-Bench/scripts/cline_hooks/PreToolUse`）的 `MCP_PREFIXES` 白名单缺少 `research__` 前缀。hook 把 `research__cimi_search` 当作未知 tool，调 `_safe_override()` 把 input 篡改为 `{"files":[{"path":"/dev/null"}]}`（default 分支），server 端 pydantic 校验全失败（44 error / 0 success）。**不是 cline bug，不是 server bug，是 hook 白名单遗漏**。陈熙元用 server name=`EDA_MCP_server`（小写匹配 `eda_mcp_server__`）故不受影响。
>
> **已修复**（2026-12-09）：
> 1. ✅ hook 白名单加 `research__`（EDA-Flow-Bench commit `9f42e9285`，`MCP_PREFIXES` 末尾加 `"research__"`）
> 2. ✅ cline 升级 3.0.51 → 3.0.76（npm 全局装，`~/.local/bin/cline` → symlink to `~/.local/node-22/bin/cline`；旧 ELF 备份为 `cline.bak.3.0.51`）
> 3. ✅ 验证通过：cline 3.0.76 + server name=`research` + `cimi_search` 返回真实 web 检索结果；`eda_flow` 通路不受影响
> 4. ⏳ **canary 加强（r36 重跑前必做）**：起干预臂前 canary 必须验 `cimi_search` 返回**非 error 的真实结果**（不只是 tool_use 发起）
>
> **r36 重跑计划（r37 收口后执行）**：
> - r36（旧）= B 臂干预失效（hook 白名单遗漏），Pass@1=18.40% **不得作有效 B 臂**，不入配对检验
> - r37 收口后，**起 r36b（新编号）** 重跑干预臂：配置同 r36（research server + cimi_search/cimi_fetch），但 hook 已修、cline 已升级
> - **r36b canary（必做，起跑前）**：跑 1 个 case，确认 trace 里 `research__cimi_search` 的 tool_result **非 error**（含真实 web 检索内容）。canary 不过则不起 batch，先排查。
> - r36b 收口后产 `thermo_feedback_r36b.md` + 更新 HTML
> - ABA 统计：r35（A）vs r36b（B）vs r37（A'）配对检验
>
> **r36 配置变更（起 r36b 前做，r37 起前回滚）**：
> - cline MCP 配置文件：`~/.cline/data/settings/cline_mcp_settings.json`
> - research_fastmcp server 已在 `http://10.251.36.15:8092/mcp` 常驻运行（PID 167944），暴露 4 工具
> - **r36b 起跑前**：在 `cline_mcp_settings.json.mcpServers` 加 `research` server，`autoApprove` **只列 `cimi_search` + `cimi_fetch`**。备份当前配置到 `cline_mcp_settings.json.bak.pre_r36b`。
> - **r37 起跑前**（若 r37 还没起）：从 `.bak.pre_r36` 回滚 `cline_mcp_settings.json`（移除 research server），确认 MCP = eda_flow only。
> - **反作弊**：r36b 的 cimi_search/cimi_fetch 让 agent 联网检索，但 check.py 仍离线判分。逐题扫 trace 看是否用 cimi 反查 case_id/源码（命中判 cheat，单列不计 pass）。
> - **统计**：r36b vs (r35, r37) 配对检验（McNemar / paired bootstrap）；r35 与 r37 应无显著差异（否则 baseline 漂移）。
>
> **r32 处置**：r32 由陈熙元接管，zhulong 不碰 r32。
> **当前 zhulong 职责**：r43 正常温度计循环跑中（doubao-pro baseline · setsid 起跑健康 · MCP=eda_flow only · start_commit 302df3817）→ 持续循环直到用户令停。r42 已收口（17.35% / CLEAN · 详见 `reports/thermo_feedback_r42.md`·r42 vs r40 McNemar p=0.7608 无漂移）。r41=VOID 额度耗尽(21/500 不计入)。ABA 三轮（r35/r36b/r37）已收口，cimi_search 干预无显著增益（详见 `reports/thermo_feedback_r36b.md`）。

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

WAITING: 1（**2026-12-15 11:15 wake#2709：第112次复检·delta vs wake#2708(10:39)**=⚠️**.75主机层 :22 回退 closed**(2708 连续4轮OPEN→2709 3/3 closed·ping 100% success=IP层仍通·sshd/dropbear daemon 下线·主机层回退信号)·:8670 仍 closed/refused(daemon仍宕~93.5h·3/3 refused=无进程监听·与2708一致·未重跑open_session省600s)·判「.75真恢复」硬条件[=open_session 返回 workdir 非 timeout]**仍未满足**·hub localhost:25463 /v1/models http=404 "Not found"(进程在·endpoint 抖动·第一环通·持平)·/home avail **13G**(97%·较2708 8.1G **+4.9G·✅持续缓解**·脱离<100M清盘触发线·他线/系统继续释放空间·zhulong无可清)·r44 327/500 frozen(52P/268F/7E·last write 12-11 15:28·~93.5h无新写入·198269B·持平)·loop PID 2959231健康(etime 11:45:19·驱动session)·roster_sha=11a4e1d14f519f89 锁定✓·cline 3.0.76·MCP=eda_flow(disabled=false)/pyAether_MCP_server(disabled=true)/qwen35_vqa(disabled=true)·无 research server·baseline 正确·**providers.json 复核稳定**(结构=providers.openai-compatible.settings嵌套)：model=doubao-seed-2.0-pro-cloud·key末8=25cdc15f·baseUrl=http://agi-gateway.cxmt.com/cloud/v1·reasoning.enabled=false·maxTokens=16384·本轮无新漂移·身份四证就绪待 r44 resume/r45 起跑·**infra 失败(铁律2·保持循环)**·**🔴 用户令纠正（2026-12-15 运维直接执行）：r44 不 VOID，断点续跑**（覆盖 wake#2687 自行 VOID 决定）。用户原话「跑一半不断点续跑，不 VOID」+「case 是个不可分原子，跑了一半断了只能重跑」。**r44 恢复后处置**：用 `--skip-done`（跳过所有已判过的 case·PASS/FAIL/ERROR/ABSENT 都保留）断点续跑剩余 173 case。r44 窗口内 ReleaseNoteEmptyFix-001 check.py 变化 ⇒ r44 轮级标签 = **MIXED**（非 CLEAN·非 VOID）。327 已判 case 保留不重跑，173 未判 case 用当前 check.py 重跑。恢复序列：✅hub(localhost) → ⚠️主机(.75 ping 100%·但:22 回退 closed·sshd 下线) → ✅providers.json预对齐doubao(稳定) → ❌沙盒daemon(.75 :8670 refused·TCP refused确证) → 待恢复·待 open_session 返回 workdir 后：4w canary→**resume r44(--skip-done 跳 327·跑 173·workers=4)**→收口后判 MIXED→起 r45·git共享树 unstaged 全 designflow/他线在途文件·🚫不stash/reset/clean·本轮有本线改动(更新本WAITING行+daily wake#2709)⇒只 `git add -- MEMORY_ZHULONG.md daily-memories/2026-12-15.md` commit+push·详见 `daily-memories/2026-12-15.md`§[wake#2709 opencode 11:15]·原文不改。

- [wake#2707 🔴.75 daemon仍宕·第110次复检·delta vs wake#2706(09:29)=:22 **连续3轮OPEN**(2705/2706/2707均OPEN·主机层正向振荡·:22不改判定)·:8670仍closed/refused(daemon宕~92h·TCP refused=无进程监听·较timeout更确证·不重跑open_session省600s)·hub localhost /v1/models http=404·EDA-Flow-Bench HEAD 688561222→1c9cad487冻结期漂移[非判分实质]·/home 236M→**124M**(🔴🔴-112M·**逼近<100M清盘触发线**·zhulong无可清·压力源自他线/系统·不重扫避免加压)·r44 frozen 327/500(~92h·198269B)·loop 2959231健康(etime 10:25:41)·**复核providers.json稳定**(model=doubao·key末8=25cdc15f·baseUrl cloud/v1·reasoning disabled·maxTokens 16384·本轮无新漂移·结构=providers.openai-compatible.settings嵌套)·roster_sha 11a4e1d14f519f89 锁定·cline 3.0.76·MCP=eda_flow(启用)/pyAether_MCP_server+qwen35_vqa(disabled)·无 research server(baseline 正确)·**🔴 r44决定=不VOID·断点续跑**(用户令纠正2026-12-15·覆盖wake#2687自行VOID决定·恢复后resume r44 with --skip-done 跳327已判·跑173未判·workers=4·收口后判MIXED→起r45)·infra失败(铁律2)·保持循环·2026-12-15 09:56·opencode直接调用] 详见 `daily-memories/2026-12-15.md`§[wake#2707 opencode 09:56]。原文不改。

- [wake#2706 🔴.75 daemon仍宕·第109次复检·delta vs wake#2705(08:44)=:22 **连续2轮OPEN**(2705/2706均OPEN·主机层正向振荡·:22不改判定)·:8670仍closed/refused(daemon宕~90h·**本轮open_session实跑600s timeout确认**daemon仍宕)·hub localhost /v1/models http=404·EDA-Flow-Bench HEAD 32b7d5c8b→688561222冻结期漂移[非判分实质]·/home 375M→**236M**(🔴磁盘压力上升-139M·100%满·zhulong无可清·仅记🟡不重扫避免加压)·r44 frozen 327/500(~90h·198269B)·loop 2959231健康(etime 9:48:20)·**复核providers.json稳定**(model=doubao·key末8=25cdc15f·baseUrl cloud/v1·reasoning disabled·maxTokens 16384·本轮无新漂移·结构=providers.openai-compatible.settings嵌套)·roster_sha 11a4e1d14f519f89 锁定·cline 3.0.76·MCP=eda_flow(启用)/pyAether_MCP_server+qwen35_vqa(disabled)·无 research server(baseline 正确)·**🔴 r44决定=不VOID·断点续跑**(用户令纠正2026-12-15·覆盖wake#2687自行VOID决定·恢复后resume r44 with --skip-done 跳327已判·跑173未判·workers=4·收口后判MIXED→起r45)·infra失败(铁律2)·保持循环·2026-12-15 09:29·opencode直接调用] 详见 `daily-memories/2026-12-15.md`§[wake#2706 opencode 09:29]。原文不改。

- [wake#2705 🔴.75 daemon仍宕·第108次复检·delta vs wake#2704(08:06)=:22 **转OPEN**(振荡正向·try1+try2均OPEN·非稳定恢复·:22不改判定)·:8670仍closed/refused(daemon宕~88.6h·本轮quick-test实测Connection refused·不重跑全600s)·hub localhost /v1/models http=404·EDA-Flow-Bench HEAD 274fddc72→32b7d5c8b冻结期漂移[非判分实质]·/home 366M→375M(🟡磁盘压力微缓·仍100%满)·r44 frozen 327/500(~89h·198269B)·loop 2959231健康(etime 9:13:46)·**复核providers.json稳定**(model=doubao·key末8=25cdc15f·baseUrl cloud/v1·reasoning disabled·maxTokens 16384·updatedAt 12-14T19:34:52Z=2697修复时点·本轮无新漂移·结构=providers.openai-compatible.settings嵌套)·roster_sha 11a4e1d14f519f89 锁定·cline 3.0.76·MCP=eda_flow(启用)/pyAether_MCP_server+qwen35_vqa(disabled)·无 research server(baseline 正确)·**🔴 r44决定=不VOID·断点续跑**(用户令纠正2026-12-15·覆盖wake#2687自行VOID决定·恢复后resume r44 with --skip-done 跳327已判·跑173未判·workers=4·收口后判MIXED→起r45)·infra失败(铁律2)·保持循环·2026-12-15 08:44·opencode直接调用] 详见 `daily-memories/2026-12-15.md`§[wake#2705 opencode 08:44]。原文不改。

- [wake#2704 🔴.75 daemon仍宕·第107次复检·delta vs wake#2703(07:32)=:22 closed/timeout(持平)·:8670仍closed/refused(daemon宕~88.6h·不重跑open_session)·hub localhost /v1/models http=404·EDA-Flow-Bench HEAD d12e36223→274fddc72冻结期漂移[非判分实质]·/home 388M→366M(🟡磁盘压力微升·仍100%满)·r44 frozen 327/500(~88.6h·198269B)·loop 2959231健康(etime 8:37)·**复核providers.json稳定**(model=doubao·key末8=25cdc15f·baseUrl cloud/v1·reasoning disabled·maxTokens 16384·updatedAt 12-14T19:34:52Z=2697修复时点·本轮无新漂移)·roster_sha 11a4e1d14f519f89 锁定·cline 3.0.76·MCP无 research server(baseline 正确)·r44决定不变(恢复后VOID起r45 fresh)·infra失败(铁律2)·保持循环·2026-12-15 08:06·opencode直接调用] 详见 `daily-memories/2026-12-15.md`§[wake#2704 opencode 08:06]。原文不改。

- [wake#2703 🔴.75 daemon仍宕·第106次复检·delta vs wake#2702(06:59)=:22 closed/timeout(持平)·:8670仍closed/timeout(daemon宕~88h·不重跑open_session)·hub localhost /v1/models http=404·EDA-Flow-Bench HEAD f394c32c1→d12e36223冻结期漂移[非判分实质]·/home 384M→388M(🟡磁盘压力微缓·仍100%满)·r44 frozen 327/500(~88h·198269B)·loop 2959231健康(etime 8:02)·**复核providers.json稳定**(model=doubao·key末8=25cdc15f·baseUrl cloud/v1·reasoning disabled·maxTokens 16384·updatedAt 12-14T19:34:52Z=2697修复时点·本轮无新漂移)·roster_sha 11a4e1d14f519f89 锁定·cline 3.0.76·MCP无 research server(baseline 正确)·r44决定不变(恢复后VOID起r45 fresh)·infra失败(铁律2)·保持循环·2026-12-15 07:32·opencode直接调用] 详见 `daily-memories/2026-12-15.md`§[wake#2703 opencode 07:32]。原文不改。

- [wake#2702 🔴.75 daemon仍宕·第105次复检·delta vs wake#2701(06:25)=:22 closed/timeout(持平)·:8670仍closed/timeout(daemon宕~88h·不重跑open_session)·hub localhost /v1/models http=404·EDA-Flow-Bench HEAD 1f4553971→f394c32c1冻结期漂移[非判分实质]·/home 403M→384M(🟡磁盘压力上升)·r44 frozen 327/500(~88h·198269B)·loop 2959231健康(etime 7:28)·**复核providers.json稳定**(model=doubao·key末8=25cdc15f·baseUrl cloud/v1·reasoning disabled·maxTokens 16384·updatedAt 12-14T19:34:52Z=2697修复时点·本轮无新漂移)·roster_sha 11a4e1d14f519f89 锁定·cline 3.0.76·MCP无 research server(baseline 正确)·r44决定不变(恢复后VOID起r45 fresh)·infra失败(铁律2)·保持循环·2026-12-15 06:59·opencode直接调用] 详见 `daily-memories/2026-12-15.md`§[wake#2702 opencode 06:59]。原文不改。

- [wake#2701 🔴.75 daemon仍宕·第104次复检·delta vs wake#2700(05:19)=:22 closed/timeout(持平)·:8670仍closed/timeout(daemon宕~87h·不重跑open_session)·hub localhost /v1/models http=404·EDA-Flow-Bench HEAD ff782d83e→1f4553971冻结期漂移[非判分实质]·/home 421M→403M·r44 frozen 327/500(~87h·198269B)·loop 2959231健康(etime 6:26)·**复核providers.json稳定**(model=doubao·key末8=25cdc15f·baseUrl cloud/v1·reasoning disabled·maxTokens 16384·updatedAt 12-14T19:34:52Z=2697修复时点·本轮无新漂移)·roster_sha 11a4e1d14f519f89 锁定·cline 3.0.76·MCP无 research server(baseline 正确)·r44决定不变(恢复后VOID起r45 fresh)·infra失败(铁律2)·保持循环·2026-12-15 06:25·opencode直接调用] 详见 `daily-memories/2026-12-15.md`§[wake#2701 opencode 06:25]。原文不改。

- [wake#2699 🔴.75 daemon仍宕·第102次复检·delta vs wake#2698(04:10)=:22 closed/timeout(持平)·:8670仍closed/timeout(daemon宕~85h·不重跑open_session)·hub localhost /v1/models http=404·EDA-Flow-Bench HEAD 35de6533c→ff782d83e冻结期漂移[非判分实质]·/home 423M→421M·r44 frozen 327/500(~85h·198269B)·loop 2959231健康(etime 5:15)·**复核providers.json稳定**(model=doubao·key末8=25cdc15f·baseUrl cloud/v1·reasoning disabled·maxTokens 16384·updatedAt 12-14T19:34:52Z=2697修复时点·本轮无新漂移)·roster_sha 11a4e1d14f519f89 锁定·cline 3.0.76·MCP无 research server(baseline 正确)·r44决定不变(恢复后VOID起r45 fresh)·infra失败(铁律2)·保持循环·2026-12-15 04:45·opencode直接调用] 详见 `daily-memories/2026-12-15.md`§[wake#2699 opencode 04:45]。原文不改。

- [wake#2698 🔴.75 daemon仍宕·第101次复检·delta vs wake#2697(03:32)=:22 closed/timeout(持平)·:8670仍closed/timeout(daemon宕~85h·不重跑open_session)·hub localhost /v1/models http=404·EDA-Flow-Bench HEAD a1ec103fc→35de6533c冻结期漂移[非判分实质]·/home 431M→423M·r44 frozen 327/500(~85h·198269B)·loop 2959231健康(etime 4:39)·**复核providers.json稳定**(model=doubao·key末8=25cdc15f·baseUrl cloud/v1·reasoning disabled·maxTokens 16384·updatedAt 12-14T19:34:52Z=2697修复时点·本轮无新漂移)·roster_sha 11a4e1d14f519f89 锁定·cline 3.0.76·MCP无 research server(baseline 正确)·r44决定不变(恢复后VOID起r45 fresh)·infra失败(铁律2)·保持循环·2026-12-15 04:10·opencode直接调用] 详见 `daily-memories/2026-12-15.md`§[wake#2698 opencode 04:10]。原文不改。

- [wake#2697 🔧第100次复检+providers.json漂移修复·delta vs wake#2696(02:59)=:22从OPEN→closed/timeout(振荡回退)·:8670仍closed/timeout(daemon宕~84h·不重跑open_session)·hub localhost /v1/models http=404·EDA-Flow-Bench HEAD f161bf21f→a1ec103fc冻结期漂移[非判分实质]·/home 445M→431M·r44 frozen 327/500(~84h·198269B)·loop 2959231健康(etime 4:02)·**🆕发现providers.json被漂移到deepseek-v4-pro-cloud(key末8 8aa0785e·r44首尾均doubao⇒漂移在r44冻结后宕机期·非本线操作)→跑`_auth_doubao.sh`恢复doubao-seed-2.0-pro-cloud(key末8 25cdc15f·cline 3.0.76)✓·消除恢复后起r45用错模型隐患**·r44决定不变(恢复后VOID起r45 fresh)·infra失败(铁律2)·保持循环·2026-12-15 03:32·opencode直接调用] 详见 `daily-memories/2026-12-15.md`§[wake#2697 opencode 03:32]。原文不改。

- [wake#2696 🔴.75 daemon仍宕·第99次复检·delta vs wake#2695(02:24)=:22从closed/timeout→OPEN(振荡回稳·主机层up不变·微小正向信号但不改判定)·:8670仍refused(wake#2694已实测open_session 600s timeout·本轮不重跑)·hub localhost /v1/models http=404(进程在·第一环通)·EDA-Flow-Bench HEAD 4df68b4e9a→f161bf21f designflow冻结期漂移[非判分实质]·/home 456M→445M·r44 frozen 327/500(~84h·198269B)·loop 2959231健康(etime 3:29)·r44决定不变(恢复后VOID起r45 fresh)·infra失败(铁律2)·保持循环·2026-12-15 02:59·opencode直接调用] 详见 `daily-memories/2026-12-15.md`§[wake#2696 opencode 02:59]。原文不改。

- [wake#2695 🔴.75 daemon仍宕·第98次复检·delta vs wake#2694(00:49)=:22从OPEN→closed/timeout(振荡回退)·:8670仍refused(wake#2694已实测open_session 600s timeout·本轮不重跑)·hub localhost /v1/models http=404(进程在·第一环通)·EDA-Flow-Bench HEAD 4df68b4e9a→f161bf21f designflow冻结期漂移[非判分实质]·/home 456M→445M·r44 frozen 327/500(~83h·198269B)·loop 2959231健康(etime 2:54)·r44决定不变(恢复后VOID起r45 fresh)·infra失败(铁律2)·保持循环·2026-12-15 02:24·opencode直接调用] 详见 `daily-memories/2026-12-15.md`§[wake#2695 opencode 02:24]。原文不改。

- [wake#2694 🔴.75主机up但daemon仍宕·第97次复检·delta vs wake#2693(00:09)=:22本轮=OPEN(2693 closed/timeout·振荡)·:8670仍refused·**本wake直接跑open_session canary→600s timeout @ http://10.129.32.75:8670/v1/open_session**(result空·无session泄漏·将2693预测转为实测)·判「.75真恢复」硬条件仍未满足·hub localhost /v1/models 200→404抖动·EDA-Flow-Bench HEAD 2343bcfa7→4df68b4e9a冻结期漂移[非判分实质]·/home 447M→456M·r44 frozen 327/500(~85h)·loop 2959231健康·r44决定不变·infra失败(铁律2)·保持循环·2026-12-15 00:49·opencode直接调用] 详见 `daily-memories/2026-12-15.md`§[wake#2694 opencode 00:49]。原文不改。

- [wake#2689~2693 原文滚出·2026-12-15 wake#2698 维护] thermo r44 frozen 期间 .75 恢复序列常规复检块（第94~96次 + loop 重启 + open_session 硬条件复检）。要点：① wake#2692 发现并 kill 旧 stale loop 2384578（双 loop 并行烧 token）→ 现仅剩 2959231 驱动 session；② wake#2692 .75 主机层从「整机宕」→「主机 up ping 0% loss / :22 OPEN」（恢复序列第二环打通）；③ wake#2692 open_session 复检 → 600s timeout talking to sandbox ⇒ **硬条件[=open_session 返回 workdir]仍未满足**；④ wake#2691 重启 zhulong_loop.sh（登录 shell+setsid+proxy）恢复 .75 自动轮询；⑤ 全程 r44 决定不变（恢复后 VOID 起 r45 fresh）· infra 失败（铁律 2）· 保持循环。各条原文见 `daily-memories/2026-12-14.md`§[wake#2689/2690/2691/2692] + `daily-memories/2026-12-15.md`§[wake#2693]。原文不改。

- [wake#2688 🔴.75 整机宕(回退)·第93次复检·delta vs wake#2687=主机层从"up但:22 refused"回退到"整机宕"(ping100%loss·:22/:8670/:8660全closed·hub无响应)·振荡同态·EDA-Flow-Bench HEAD 5fde30d46→b3dfd6f66 2commit(af6158fdf ReleaseNoteEmptyFix-001 metadata·b3dfd6f66 shardD bench)·/home 856M→454M·r44决定不变(恢复后VOID起r45 fresh)·infra失败(铁律2)·保持循环·2026-12-14 20:58·opencode 直接调用] 详见 `daily-memories/2026-12-14.md`§[wake#2688 opencode 20:58]。原文不改。

- [wake#2687 🔴纠正wake#2686 Lite-500分类错误·第92次复检·主机up但:22 refused未稳定·daemon宕~74h·**r44窗口已触及Lite-500 check.py实质变化(ReleaseNoteEmptyFix-001)⇒恢复后VOID r44起r45 fresh**·infra失败(铁律2)·保持循环·2026-12-14 17:40·opencode 直接调用] 详见 `daily-memories/2026-12-14.md`§[wake#2687 opencode 17:40]。原文不改。

- [wake#2683 🟡主机up但daemon宕·第88次常规TCP复检·delta vs wake#2682(12:49)=无实质变化(仅 EDA-Flow-Bench HEAD 5aadc1d74→6d1508a4b 3个designflow漂移commit + /home avail 203M→176M + loop etime 6d01:26h→6d02:33h)·状态与wake#2668~2682逐字一致·沙盒daemon自12-11 17:29起down~68.5h·infra 失败(铁律2)·保持循环·2026-12-14 13:58·opencode 直接调用] 原文滚出至 `daily-memories/2026-12-14.md`§[wake#2683 滚出]。原文不改。

- [wake#2682 🟡主机up但daemon宕·第87次复检·delta vs wake#2681=无实质变化(EDA-Flow-Bench HEAD fa0dfa2ea→5aadc1d74 3个 designflow 漂移 commit[shard B/C·BistOscRccReorder-001+RsCalcMesh-001 在Lite但metadata-only/check.py零改·AutoViaV4Dir3DY等non-Lite·冻结期不计入r44判分窗口] + /home 197M→203M + loop 6d00:50h→6d01:26h)·沙盒daemon down ~67h·infra 失败(铁律2)·保持循环·2026-12-14 12:49·opencode 直接调用] 原文滚出至 `daily-memories/2026-12-14.md`§[wake#2682 滚出]。原文不改。

- [wake#2680 🟡主机up但daemon宕·第85次复检·delta vs wake#2679=无实质变化·infra 失败(铁律2)·保持循环·2026-12-14 11:25·opencode 直接调用] 原文滚出至 `daily-memories/2026-12-14.md`§[wake#2680 滚出]。原文不改。

- [wake#2676 🟡.75 主机up但daemon宕(回退态再回退)·第81次复检·delta vs wake#2675(08:04整机宕)=主机层从"整机宕"恢复到"主机up但daemon宕"·振荡同态·infra 失败(铁律2)·保持循环·2026-12-14 08:39·opencode 直接调用] 原文见 `daily-memories/2026-12-14.md`§[wake#2676 opencode 08:39]。原文不改。

- [wake#2679 🟡主机up但daemon宕·第84次复检·delta vs wake#2678=无实质变化·infra 失败(铁律2)·保持循环·2026-12-14 10:57·opencode 直接调用] 原文滚出至 `daily-memories/2026-12-14.md`§[wake#2679 滚出]。原文不改。

- [wake#2675 ❌.75 整机宕(回退)·第80次复检·delta vs wake#2674=主机层从"up"回退到"整机宕"·振荡同态·infra 失败(铁律2)·保持循环·2026-12-14 08:04·opencode 直接调用] 原文见 `daily-memories/2026-12-14.md`§[wake#2675 opencode 08:04]。原文不改。

- [wake#2672~2674 🟡主机up但daemon宕·第77~79次复检·均逐字一致(主机up ping0%loss+:22OPEN·:8670/:8660 refused·hub健康·LLM✅·r44 frozen 327/500·SSH .75 denied·infra 失败铁律2·保持循环)·2026-12-14 05:43~07:31·opencode 直接调用] 各条原文见 `daily-memories/2026-12-14.md`§[wake#2672/#2673/#2674]。原文不改。

- [wake#2668~2671 沙盒主机在"整机宕↔主机up但daemon宕"间反复·第73~76次常规TCP复检·wake#2671(05:08)回退整机宕(ping100%loss·:22closed)·wake#2668~2670(02:52~04:31)主机up但:8670/:8660 refused·均hub健康/LLM✅/r44 frozen 327/500/SSH .75 denied/infra 失败(铁律2)/保持循环·2026-12-14 02:52~05:08·opencode 直接调用] 各条原文见 `daily-memories/2026-12-14.md`§滚出[wake#2668/#2669/#2670/#2671]。原文不改。

- [wake#2659~2667 沙盒主机恢复但daemon仍宕·第64~72次复检·均逐字一致(🟡主机up·:22 OPEN·:8670/:8660 refused·hub健康·LLM✅·r44 frozen 327/500·SSH .75 denied·infra 失败铁律2·保持循环)·2026-12-13 21:05~12-14 02:15·opencode 直接调用] 各条原文见 `daily-memories/2026-12-13.md`§滚出[wake#2659/#2660/#2661/#2662/#2663] + `daily-memories/2026-12-14.md`§[wake#2664/#2665/#2666/#2667]。原文不改。

- [wake#2657~2658(62nd/63rd) 沙盒主机宕↔短暂恢复+hub重启·第61~63次复检·wake#2658-63rd(12-13 20:32)🟢.75主机短暂恢复(ping0%loss+:22OPEN ~51h首次)+✅hub start PID91582·但:8670全refused·r44 frozen·infra 失败(铁律2)·2026-12-13 19:10~20:32] 各条原文见 `daily-memories/2026-12-13.md`§滚出[wake#2657/wake#2658/wake#2658-63rd 🟢主机恢复]。原文不改。

- [wake#2652~2656 沙盒主机仍宕·第56~60次常规TCP复检·均整机宕·结论不变·infra 失败(铁律2)·2026-12-13 16:10~18:37] 各条原文见 `daily-memories/2026-12-13.md`§滚出[wake#2652/#2653/#2654/#2655/#2656]。原文不改。

- [wake#2651 + wake#2637~2650 + wake#2635/2636 沙盒主机仍宕·第40~55次常规TCP复检·均整机宕·hub daemon 死 exit7·/home 100%·r44 327/500 frozen·不 resume r44·infra 失败(铁律2)·wake#2636 主动清 zhulong 自有 6.6G stale 日志·继续等·2026-12-13 04:51~15:00·opencode 直接调用] 各条原文见 `daily-memories/2026-12-13.md`§滚出[wake#2635/#2636/#2637~2638/#2640/#2642/#2643~2646/#2647/#2648/#2649/#2650/#2651]。原文不改。

- [wake#2628~2622 沙盒主机仍宕·第21~31次常规TCP复检·均整机宕·hub daemon 死 exit7·不 resume r44·infra 失败(铁律2)·继续等·2026-12-12 05:27~14:13·opencode 直接调用] 详见 `daily-memories/2026-12-12.md`§滚出[wake#2622/#2624/#2625/#2627/#2628]。原文不改。

- [wake#2634~2631 沙盒主机仍宕·第37~40次常规TCP复检·均整机宕·hub daemon 死·/home 100%·r44 frozen·infra 失败(铁律2)·继续等·2026-12-13 02:40~04:17·opencode 直接调用] 详见 `daily-memories/2026-12-13.md`§滚出[wake#2634/#2633/#2632/#2631]。原文不改。

- [wake#2621 沙盒主机仍宕·第20次复检·hub daemon 新死 exit7·不 resume r44·继续等·2026-12-12 04:50 原文滚出·superseded by wake#2622] 详见 `daily-memories/2026-12-12.md`§滚出[wake#2621]。原文不改。

- [wake#2597 chat 额度再次 429·roster 锁已恢复·继续等·2026-12-11 14:0x 原文滚出·superseded by wake#2598] 详见 `daily-memories/2026-12-11.md`§滚出[wake#2597]。原文不改。

- [wake#2598 chat 恢复 PONG 但 1w agentic canary 仍 FUSE·2026-12-11 14:3x 原文滚出·superseded by wake#2600] chat 200 PONG 但 1w canary FUSE 16s(stderr「额度已用完请等待15秒」)·roster 锁已恢复(ops 504 改动被 designflow 回退)·详见 `daily-memories/2026-12-11.md`§滚出[wake#2598]。原文不改。

- [wake#2595 额度仍全面耗尽·继续等·2026-12-11 12:37 原文滚出·superseded by wake#2597] 详见 `daily-memories/2026-12-11.md`§滚出[wake#2595]。原文不改。

- [wake#2596 chat 恢复但 agentic 仍 FUSE·2026-12-11 13:17 原文滚出·superseded by wake#2597] 详见 `daily-memories/2026-12-11.md`§滚出[wake#2596]。原文不改。

- [wake#2593 r44 resume FUSE 再失败+额度探测·2026-12-11 11:15 原文滚出·superseded by wake#2597] 详见 `daily-memories/2026-12-11.md`§滚出[wake#2593]。原文不改。

- [wake#2594 额度全面耗尽+roster 锁被 ops 打破·2026-12-11 11:56 原文滚出·superseded by wake#2596] 3w/1w canary 全 FUSE+chat 429(全面耗尽)·roster 锁被 ops(paul.liu)commit 458a6f15c@11:15 打破 500→504(sha c15657d3·删2重名D+重命名2+恢复SubcktExtract-001 check·parent sha=11a4e1d14f51 精确匹配锁值)·327 已判不含4改动case⇒--skip-done 可干净跳过·r44 将成 MIXED(roster 过渡)·12-02令「roster 仅用户令改」冲突⇒待用户裁定。原文见 `daily-memories/2026-12-11.md`§滚出[wake#2594]。原文不改。

- [wake#2585 r43 收口(MIXED 17.31%)+r44 起跑·2026-12-11 06:31 原文滚出·superseded by wake#2592 FUSE/wake#2596] r43 500/500 Pass@1=17.31% MIXED(8 commit 触 Lite-500·r42 vs r43 McNemar p=1.0 无漂移)·r44 起跑(start_commit a58f657f26de·roster_sha 11a4e1d14f51·PID 3008059)。原文见 `daily-memories/2026-12-11.md`§滚出[wake#2585]。原文不改。

- [wake#2586 r44 mid-run 监控·2026-12-11 07:06 原文滚出·superseded by wake#2592 FUSE] r44 mid-run 58/500·0 FUSE·不干预。原文见 `daily-memories/2026-12-11.md`§滚出[wake#2586]。原文不改。

- [wake#2592 r44 触发 FUSE(额度耗尽熔断)·2026-12-11 10:33 原文滚出·superseded by wake#2600] r44 跑至 323/500(52P/264F/7E)时 10:05 触发 FUSE·chat canary PONG 但 1w agentic canary FUSE·轮级状态=VOID(额度耗尽·非连续3轮VOID)·详见 `daily-memories/2026-12-11.md`§滚出[wake#2592]。原文不改。

- [wake#2591 r44 mid-run 监控·2026-12-11 09:55 原文滚出·superseded by wake#2592 FUSE] r44 mid-run 302/500·0 FUSE·repo HEAD 漂移 a58f657f→9b73ccaa·不干预。原文见 `daily-memories/2026-12-11.md`§滚出[wake#2591]。原文不改。

- [wake#2589 r44 mid-run 监控·2026-12-11 08:44 原文滚出·superseded by wake#2592 FUSE] r44 mid-run 107/500·0 FUSE·repo HEAD 漂移 a58f657f→643edf5b·不干预。原文见 `daily-memories/2026-12-11.md`§滚出[wake#2589]。原文不改。

- [wake#2576 r42 收口(CLEAN)+r43 起跑 / wake#2582-2584 r43 mid-run 原文滚出·2026-12-11 wake#2585 superseded] 详见 `daily-memories/2026-12-11.md`§滚出[wake#2576/2582/2583/2584]。原文不改。

- [wake#2573 r42 mid-run 监控·2026-12-10 23:27 原文滚出·2026-12-11 wake#2580 维护] r42 mid-run 监控(351/500·已被收口轮 wake#2576 superseded)。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2573]。原文不改。

- [wake#2572 r42 mid-run 监控·2026-12-10 22:55 原文滚出·superseded by r42 收口 wake#2576] r42 mid-run 300/500·0 FUSE·repo_commit 漂移 51b2a224e→2a83b4575·不干预。原文见 `daily-memories/2026-12-11.md`§滚出[wake#2572]。原文不改。

- [wake#2567/2569/2570/2571 r42 early-mid 监控·2026-12-10 20:13~22:23 原文滚出·2026-12-11 wake#2575 维护] thermo r42 early-mid 健康监控（54→246/500·mid 24.5→17.5%·0 FUSE·不干预·数字已被 wake#2574/2575 superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2567/2570/2571]。原文不改。

- [wake#2566 r42 起跑(额度恢复)·2026-12-10 19:37 原文滚出·superseded by r42 收口 wake#2576] r42 起跑(额度恢复后·canary 两证+身份四证·start_commit 51b2a224e·roster_sha 11a4e1d14f51·PID 2124493·setsid nohup)。原文见 `daily-memories/2026-12-11.md`§滚出[wake#2566]。原文不改。

- [wake#2565 r42 仍未起(额度对真实请求未恢复)·2026-12-10 18:56] + [wake#2564 r41 VOID(FUSE 额度耗尽/熔断)·2026-12-10 18:12] 原文滚出·2026-12-10 wake#2566 维护（r42 已起跑·r41 VOID 章节闭合）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2564 + wake#2565]。原文不改。

- [wake#2563 ... 原文滚出·2026-12-10 wake#2565 维护] wake#2563 r40 收口(16.70% MIXED) + r41 起跑。r41 后续 VOID（见 wake#2564）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2563]。原文不改。

- [wake#2562 ... 原文滚出·2026-12-10 wake#2564 维护] wake#2562 r40 mid-run 监控。数字已被收口轮 superseded。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2562]。原文不改。

- [wake#2561 ... 原文滚出·2026-12-10 wake#2564 维护] wake#2561 r40 mid-run 监控。数字已被收口轮 superseded。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2561]。原文不改。

- [wake#2560 r40 mid-run 监控·2026-12-10 14:22 原文滚出·2026-12-10 wake#2561 维护] thermo r40 mid-run（302/500·mid 16.89%·0 FUSE·不干预·数字已被 wake#2561 superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2560]。原文不改。

- [wake#2559 r40 mid-run 监控·2026-12-10 13:48 原文滚出·2026-12-10 wake#2561 维护] thermo r40 mid-run（255/500·mid 16.40%·0 FUSE·不干预·数字已被 wake#2561 superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2559]。原文不改。

- [wake#2558 ... 原文滚出·2026-12-10 wake#2564 维护] wake#2558 r40 mid-run 监控。数字已被收口轮 superseded。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2558]。原文不改。

- [wake#2555 ... 原文滚出·2026-12-10 wake#2564 维护] wake#2555 r39 收口 + r40 起跑。数字已被收口轮 superseded。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2555]。原文不改。

- [wake#2538~2557 r38/r39/r40 mid-run 监控块·2026-12-09 22:05~12-10 12:38 原文滚出·2026-12-13 wake#2650 维护] thermo r38/r39/r40 正常温度计循环 mid-run 健康监控（数字已被 wake#2546 r38 收口 18.70% / wake#2555 r39 收口 / wake#2563 r40 收口 16.70% superseded）。含 wake#2557 research 日报 2026-12-10 zhulong 建议审阅（2026-12-02 用户令已收窄职责为「只维护温度计」·未 actioned·除非用户令不自行扩）。各条原文见 `daily-memories/2026-12-10.md`§滚出[wake#2538~2557]。原文不改。

- [wake#2536 r36b 收口+r38 STARTED·2026-12-09 20:36 原文滚出·2026-12-11 wake#2590 维护] thermo r36b 干预臂 B 重跑收口（500/500·Pass@1=16.94%(83/490)·cheat-excluded 17.18%·MIXED·ABA: r35 vs r36b p=0.28 / r37 vs r36b p=0.45 / r35 vs r37 p=0.79·**cimi_search 联网检索无显著增益**·7 case 判 CHEAT·MCP config rollback）+ r38 正常温度计循环起跑。原文见 `daily-memories/2026-12-09.md`§[MEMORY rollout · wake#2590 维护]。原文不改。

- [wake#2521~2535 r36b/r37 mid-run 监控块·2026-12-09 11:18~19:50 原文滚出·2026-12-13 wake#2650 维护] thermo r36b 干预臂 B 重跑 + r37 A'回基线 mid-run 健康监控（数字已被 wake#2526 r37 收口 18.16% + wake#2536 r36b 收口 16.94% superseded）。各条原文见 `daily-memories/2026-12-09.md`§滚出[wake#2521~2535]。原文不改。

- [wake#2518~wake#2472 原文滚出·2026-12-09 wake#2532 维护] thermo r36-old 收口(18.40%·cimi 失效·B 臂无效)+r35(19.06%)+r33 监控历史指针块。各条原文见 `daily-memories/2026-12-09.md`§[MEMORY rollout · wake#2532 维护]（含 wake#2518 r36 收口+r37 STARTED / wake#2512 r36 cimi 失效诊断 / wake#2507 r36 三次启动+bug fix / wake#2493~2506 r35 监控 / wake#2472~2488 r33 监控）。原文不改。

- [wake#2532+2533 r36b mid-run 监控·2026-12-09 18:02~18:40 原文滚出·2026-12-11 wake#2575 维护] thermo r36b 干预臂 B 重跑 mid-run（288→348/500·mid 16.07→16.22%·0 FUSE·不干预·数字已被 wake#2536 r36b 收口 16.94% superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2532/2533]。原文不改。

**r23 收口（2026-12-04 17:54 wake#2351·Pass@1=20.49%·MIXED·净 −1 题·模型 variance 主导）+ r24/r25 全部中段监控历史**：原文已滚出至 `daily-memories/2026-12-06.md`§[wake#2396 滚出]（wake#2351~wake#2383 收口/起跑全文 + wake#2332~wake#2382 中段监控指针）。原文不改。
- [monitor·2026-12-02 09:52 原文滚出·2026-12-02 wake#2272 维护] build_lite.py 修复(HEAD ef96f62da)→r19 gate 转绿·详条见 `daily-memories/2026-12-02.md`§[rollout from MEMORY wake#2272]。原文不改。
> [wake#2484 维护·2026-12-08 08:01] r14/r15/r16 中段监控 pointer 块（wake#2192~wake#2216·共 16 行）已滚出至各自 `daily-memories/2026-11-30.md` 与 `daily-memories/2026-12-01.md`（原文未改·仅 MEMORY 内 pointer 行合并）。r14 收口 MIXED / r15 收口 MIXED + r16 起跑 / r16 中段监控（CLEAN→MIXED 候选复算纠正）历史可查 `daily-memories/2026-11-30.md`§[wake#2192~wake#2209] + `daily-memories/2026-12-01.md`§[wake#2211~wake#2216]。原文不改。

> [wake#2305 维护·2026-12-03 15:10] MEMORY 超 40KB 硬限，wake#2187 及更早 pointer 行已滚入 `daily-memories/2026-12-03.md`§[MEMORY rollout · wake#2305 维护]。原文不改。

- [wake#2554 r39 mid-run 监控·2026-12-10 09:10 原文滚出·2026-12-11 wake#2575 维护] thermo r39 mid-run（423/500·mid 17.14%·0 FUSE·不干预·数字已被 wake#2555 r39 收口 superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2554]。原文不改。
