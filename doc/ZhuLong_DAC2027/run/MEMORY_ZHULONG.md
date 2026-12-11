# MEMORY_ZHULONG.md — ZhuLong（DAC2027）EDA 消融评测 · 运行时状态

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

WAITING: 1（2026-12-11 12:37 wake#2595 额度仍全面耗尽·等恢复续跑 r44·用户令「跑一半不断点续跑，不 VOID」）·wake#2595 chat canary 仍 HTTP 429「额度已用完请等待31秒」(距 wake#2594 11:56 约 41min·无恢复·趋势持续耗尽·infra 失败 铁律2)·hub /health 200(port 25463·coreVersion 0.0.71·PID 3838918 RSS~37GB bloat·不 restart)·repo HEAD b077ced803(继续漂移)·r44 仍 327/500(52P/268F/7E)·173 未完成·roster 锁被 ops@11:15 打破(500→504·sha c15657d3·详见 wake#2594 条)·r44 不 VOID(用户令)·不起 r45(用户令 r44 收口后再起)·不降 workers(体温计固定量)·非连续3轮VOID(r41V→r42C→r43M→r44 未结)·r43=MIXED 17.31%·r42=CLEAN 17.35%·ABA 收口(r35/r36b/r37)·CLEAN 轮=r3/r4/r17/r20/r42·/home 99%(别线占满·infra 不干预)·/nasdata 33%·无新 ops relay(RUN_ID 146 stale)·下一 wake: 重测 chat canary→若恢复(200 PONG) → 按 wake#2594 假定决策执行：接受 ops 504 为新基线→canary 两证+身份四证+resume r44(--skip-done 跳 327·workers=4·r44 标 MIXED roster 过渡·不入统计)→r45 起在 504 上跑·锁定 sha 更新为 c15657d3；**若用户后续否定此假定则回滚**；仍 429 继续等

- [wake#2595 额度仍全面耗尽·继续等·2026-12-11 12:37] thermo r44 仍 327/500(52P/268F/7E·173 未完成)·无 run_batch 进程。按 wake#2594 计划重测 chat canary：curl /cloud/v1/chat/completions doubao-pro "reply PONG" 仍 **HTTP 429**「当前请求额度已用完，请等待31秒后重试」(距 wake#2594 11:56 约 41min·无恢复迹象·趋势持续耗尽)。未再跑 1w/3w agentic canary（chat 层已 429·agentic 必 FUSE·省一次熔断）。hub /health 200(port 25463·coreVersion 0.0.71·PID 3838918 RSS~37GB 13d20h bloat·不 restart：bloat 非阻塞·quota 才是阻塞)。repo HEAD b077ced803(r44 start_commit a58f657f26de·designflow 持续漂移)。MCP baseline(eda_flow only·research 不在·key 末8=25cdc15f=doubao✓)✓。roster_sha 当前=c15657d3(504·ops@11:15 打破锁·详见 wake#2594 条·待用户裁定)。cline 3.0.76✓。/home 99%(别线占满·infra 不干预)·/nasdata 33%。无新 ops relay(RUN_ID 146 stale 自 11-17)。**决策**：r44 不 VOID(用户令「不 VOID」)·不起 r45(用户令 r44 收口后再起)·不降 workers(体温计固定量)·WAITING:1 继续等额度恢复。**infra 失败(铁律2·不计能力结论·保持循环)**。下一 wake: 重测 chat canary→恢复(200 PONG)则按 wake#2594 假定决策 resume r44；仍 429 继续等。

- [wake#2593 r44 resume FUSE 再失败+额度探测·2026-12-11 11:15] thermo r44 原跑 FUSE@10:05(323/500·52P/264F/7E)后，wake#2592(11:06)按用户令「跑一半不断点续跑，不 VOID」起 resume(PID 1176396·`run_batch --skip-done` 跳已判·177 未完成 case 续跑)。**wake#2593 接手发现 resume 已 FUSE 4 次并退出**（PID 1176396 不存在·resume log `run_thermo_r44_resume_20261211_105500.log` 含 4 行 `[FUSE] Token 额度耗尽`·status 327/500·+4 case·52P/268F/7E·173 未完成）。**额度探测**：① chat canary PONG✅（gateway up）；② 单case canary(`--workers 1 --sample 1`)PASSED（VirtuosoLaunchScriptProduce-001·84s·cline_exit=0·verdict=ABSENT early exit·0 quota err·对比 wake#2592 同 case 39s FUSE ⇒ 1 并发已恢复）；③ 3-case canary(`--workers 3 --sample 3`)FUSE（"Token 额度耗尽,触发熔断"·触发 case=DummyDeck-001·1/3 case rc=1）⇒ **额度 borderline：1 并发 OK / 3 并发熔断 / 体温计 workers=4 必 FUSE**。hub /health ok(127.0.0.1:25463·coreVersion 0.0.71·⚠️ cline pid 3838918 RSS~35GB 13d19h uptime 严重 bloat·续跑前必 restart_hub)。repo HEAD 32cbb7a3d(designflow 漂移·r44 start_commit a58f657f26de)。roster_sha 11a4e1d14f51 锁定✓。MCP baseline(eda_flow only·research 不在)✓。/home 99%(别线占满·infra 不干预)·/nasdata 33%。无新 ops(RUN_ID 146 stale)。**决策**：不起 r45（用户令 r44 收口后再起 r45）·不 VOID r44（用户令「不 VOID」）·不降 workers（体温计固定量）·WAITING:1 等额度恢复至 4-worker 可承载·下一 wake 3-worker canary 验无 FUSE → 通过则 restart_hub+canary 两证+身份四证+resume r44(--skip-done 跳 327 已判·跑剩余 173·workers=4)；仍 FUSE 继续等。

- [wake#2594 额度全面耗尽+roster 锁被 ops 打破·2026-12-11 11:56] thermo r44 仍 327/500(52P/268F/7E·173 未完成)·无 run_batch 进程。按 wake#2593 计划跑 3-worker canary 验额度。**① 3w canary(`--workers 3 --sample 3`)**：即 FUSE(15s 全 3 case·cline_exit=1·cline wrote nothing·SimLogClassify-001/TspcTimingBisecTbGen-001/SvTbBugFix-001-v2·3 行 `[FUSE] Token 额度耗尽,触发熔断`)。**② chat canary**(curl /cloud/v1/chat/completions doubao-pro "reply PONG")：**HTTP 429**"当前请求额度已用完，请等待26秒后重试"(t=0.014s)。**③ 1w canary(`--workers 1 --sample 1`)**：FUSE(15s·TspcTimingBisecTbGen-001·cline wrote nothing·cline_exit=1)。⇒ **额度从 wake#2593 borderline(1w OK/3w FUSE)恶化为全面耗尽(chat 429/1w FUSE)·趋势恶化非恢复·infra 失败(铁律2·不计能力结论)**。hub /health 200(port 25463·coreVersion 0.0.71·PID 3838918 RSS~37GB 13d20h bloat·无 restart 脚本·wake#2546 起实践不 restart：kill 风险 stall 且 r38 500/500 跑通+canary 69s 正常·bloat 非阻塞·quota 才是阻塞)。repo HEAD 1e4f5f350d(r44 start_commit a58f657f26de·designflow 漂移)。MCP baseline(eda_flow only·research 不在)✓。/home 99%(别线占满·infra 不干预)·/nasdata 33%。⚠️ **roster 锁被 ops 打破(重要发现)**：`cases_lite.txt` 于 11:15:15 被 **ops(paul.liu@cxmt.com)** commit `458a6f15c` 修改——「修复 Lite 名册跨 shard 同名冲突·删 2 prompt 相同 D 版本(ErcSetupGen-001/PortTextPinPlan-001)·重命名 2 prompt 不同 D 版本(SiOutDiag-D001/SubcktExtract-D001)·SubcktExtract-001 B 版本 check.py 从 test 字段恢复·补 2 non-Lite 高质量 case·Lite 名册 500→504·审查通过 0 冲突/0 缺失/0 L0/0 裸L2」。**锁完整性核实**：parent commit(458a6f15c^)的 cases_lite.txt content sha = **11a4e1d14f519f8915e8f5620a452dfae46172272bfae58482626ca664fa0cde**（= 12-02 锁定值精确匹配·500 行）⇒ **锁 12-02→11:15 完整持有 9 天·ops 是唯一打破者·无用户令可见(ops relay RUN_ID 仍 146 stale 自 11-17)**。当前 content sha=c15657d3·git blob=580ca12c·504 行。**r44 可 resume 性核实**：327 已判 case 中**不含** 4 改动 case(ErcSetupGen-001/PortTextPinPlan-001/SiOutDiag-D001/SubcktExtract-D001/SubcktExtract-001 均无命中)⇒ --skip-done 可干净跳过 327·仅 roster 规模 500→504 变化会使 r44 成 MIXED(roster 过渡轮)。**冲突**：12-02 用户令「roster 锁定·仅用户令显式触发重建·agent 不自决」+ 11-26 用户令「固定 500 cases」vs ops 单方面改 504；用户「不 VOID r44·resume」令给定时(额度 FUSE 语境)roster 仍 500·11:15 roster 改是其后新事实。**决策**：① 额度全面耗尽 ⇒ WAITING:1 继续等(不 resume·不起 r45·不 VOID r44·不降 workers·infra 铁律2)；② roster 锁打破是用户级协议冲突(改体温计固定量 500→504)·非 agent 可自决·**本 wake 非交互环境无法用 question 工具问用户 ⇒ 采「合理假定」并明示**：**假定接受 ops 504 为新基线**（依据：ops=运维正当权威·12-02 锁本意是阻止 agent 自重建非阻止运维修缺陷·审查通过·327 已判在 504 仍有效·回滚会与仓库 cases_lite.txt 分叉更差）⇒ 额度恢复后用 --skip-done 续 r44(标 MIXED roster 过渡·不入统计)·r45 起在 504 上跑·锁定 sha 更新为 c15657d3；**若用户否定此假定则回滚**（已在 WAITING 行 + 此条明示，用户可随时纠正）；③ 下一 wake 重测 canary(chat+1w)→恢复则按假定执行。

- [wake#2585 r43 收口(MIXED)+r44 起跑·2026-12-11 06:31] thermo r43 正常温度计循环收口（500/500 judged·PASS=85 FAIL=406 ERROR=9 ABSENT=0·decided=491·**Pass@1=17.31%**·0 FUSE/额度/熔断·起跑 12-11 01:18 → 收口 06:13 约 4h55m·start_commit 302df3817·end_commit f56fe577d16b）。**轮级状态=MIXED**（Lite-only 口径·`_audit_clean.py` 可复跑）：窗口 302df3817..f56fe577d16b 共 21 commit·**8 个触及 Lite-500 判分文件**（4 改 check.py）·designflow forge-fix 活跃：RailCollapseCheck-001(L2.live→L1·16→8 断言)/RedhawkGenInputs-001(L2.live→L1·17→10)/PortCatch-001/AetherCellInstPatternBuild-001/RandStimVecFix-001/PkgVarPassDutTb-001-v2·live_eval_changes.tsv 窗口内 Lite-500 行=0（git 实质改了 ⇒ 以 git 证据判 MIXED）·0 FUSE ⇒ 非 VOID·MIXED。r42 为上一完整轮且 CLEAN ⇒ 配对 r42 vs r43：common=500·bothP=64·bothF=384·b(r42P→r43F)=21·c(r42F→r43P)=21·n=42·**McNemar exact p=1.0000**（完美对称·无漂移·Δ=−0.04pp 落噪声带）·new ERROR=0。分 shard Pass@1：A 17.71%(6 ERROR)/B 20.83%(2 ERROR)/C 22.63%(1 ERROR)/D 11.43%(0 ERROR)/auto 0%(33 case 无 shard 前缀 Produce 类)·9 ERROR 全 early exit·6/9 在 A shard。翻转：regressions 21 / recoveries 21（b/c 完美对称·RandStimVecFix-001 由 FAIL 转 PASS 符合 forge-fix 预期）。⚠️ PortClsFix-001/PkgVarPassDutTb-001-v2 在窗口内被 designflow 改 check.py·early exit 疑似判分改动时序碰撞·建议 A shard 复核。反馈报告 `reports/thermo_feedback_r43.md`。HTML `reports/report_edafb_lite500_thermometer_zh.html` 重生成(44 rounds·5 CLEAN：r3/r4/r17/r20/r42·`_gen_thermo_report.py` ROUND_META + `thermo_clean_retro_summary.json` 加 r43 MIXED)。**r44 起跑**（温度计不停·仅用户令停）：canary 两证✅（chat /cloud/v1/chat/completions HTTP 200 回 PONG+reasoning_content·额度正常·单 case 真跑 verdict=FAIL 非 no-output·cline_exit=0·dur=31s·0 FUSE）·身份四证✅ model=doubao-seed-2.0-pro-cloud/baseUrl agi-gateway/cloud/v1/apiKey末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.76·hub /health=200 coreVersion 0.0.71(port 25463)·eda_flow :18891 活·MCP baseline(eda_flow active·pyAether_MCP_server+qwen35_vqa disabled·research 不在)✓·roster_sha 11a4e1d14f51 锁定✓·start_commit a58f657f26de·repo_commit 文件已写·PID 3008059·log run_thermo_r44_20261211_063040.log·status status_thermo_r44.jsonl(absolute path✓)·workers 4·setsid nohup 起(防 shell 销毁拆进程组)·ETA ~11:00。环境：hub 活·eda_flow 活·/home 99%(别线占满·记 infra 不干预·r44 batch 仅 ~2-3M)·/nasdata 33%。MEMORY 滚出 wake#2576/2582/2583/2584 至 daily-memories/2026-12-11.md。下一 wake 续查 r44 进度·若收口→_audit_clean+thermo_feedback_r44.md+更新 HTML+起 r45。

- [wake#2586 r44 mid-run 监控·2026-12-11 07:06 原文滚出·superseded by wake#2592 FUSE] r44 mid-run 58/500·0 FUSE·不干预。原文见 `daily-memories/2026-12-11.md`§滚出[wake#2586]。原文不改。

- [wake#2592 r44=VOID(额度耗尽熔断)·2026-12-11 10:33] thermo r44 起跑 06:30(start_commit a58f657f26de·roster_sha 11a4e1d14f51 锁定✓·4 workers·doubao-pro·thinking low·timeout 2400·eda_flow only)·运行至 323/500 judged(52 PASS/264 FAIL/7 ERROR/0 ABSENT·mid Pass@1=52/316=16.46% decided 早偏勿解读)时于 **10:05 触发 FUSE**：log 4 行 `[run_batch][FUSE] Token 额度耗尽, 触发熔断! 停止剩余 worker`(触发 case: VirtuosoLaunchScriptProduce-001/FineSimModelScopeFix-001/PFMergeAudit-001/DRQAPlan2Skill-001)·run_batch 进程退出·batch 汇总 500 cases 4 workers 但仅 323 judged。**轮级状态=VOID**（额度耗尽/熔断·VOID 优先·不拼接·不计入·323 partial 结果不入统计）。**额度恢复探测**：① chat canary(curl /cloud/v1/chat/completions doubao-pro "reply PONG")10:24 返回 PONG✅（raw endpoint 有容量）；② 单 case canary(run_batch --workers 1 --sample 1)10:25 **FUSE 即时熔断**(36s cline_exit=1·VirtuosoLaunchScriptProduce-001·stderr「当前请求额度已用完,请等待46秒后重试」)；③ 等 90s 后重跑单 case canary 10:28·cline_exit=1 dur=39s·run_batch 未标 FUSE(单 case)但 **stderr 仍见「额度已用完,请等待44秒后重试」**·cline 产出空⇒ agentic pipeline 仍未恢复（同 wake#2565 模式：chat 通但 agentic 熔断）。hub /health=200 coreVersion 0.0.71 port 25463·MCP baseline(eda_flow active·research 不在)✓。**非连续 3 轮 VOID**(r41 VOID→r42 CLEAN→r43 MIXED→r44 VOID)⇒ 未触 infra 升级阈值·保持循环等额度恢复。/home 99%(别线占满·infra 不干预)·/nasdata 32%。**下一 wake**：单 case canary(非 chat·查 stderr 无「额度已用完」)→ 通过则起 r45(canary 两证+身份四证+start_commit+roster_sha 锁定+setsid nohup)·仍熔断则继续 WAITING:1 等。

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

- [wake#2556 ... 原文滚出·2026-12-10 wake#2564 维护] wake#2556 HTML 滚动曲线补 r34~r39+r36b。数字已被收口轮 superseded。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2556]。原文不改。

- [wake#2557 r40 mid-run 监控·2026-12-10 12:38 原文滚出·2026-12-10 wake#2559 维护] thermo r40 mid-run（175/500·mid 17.34%·0 FUSE·不干预·数字已被 wake#2558/2559 superseded）。research 日报 2026-12-10 zhulong 建议（TUE/PDD/RAC/流程合规率/BIST 覆盖率新诊断轴）已于本条审阅·2026-12-02 用户令已收窄职责为「只维护温度计」·未 actioned·除非用户令不自行扩。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2557]。原文不改。

- [wake#2554 r39 mid-run 监控·2026-12-10 09:37] thermo r39 正常温度计循环 mid-run 健康监控（468/500 judged·93%·PASS=78 FAIL=380 ERROR=9 ABSENT=1·mid Pass@1=17.03%(78/458)·0 FUSE·不干预·数字已被 wake#2555 superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2554]。原文不改。

- [wake#2553 ... 原文滚出·2026-12-10 wake#2564 维护] wake#2553 r39 mid-run 监控。数字已被收口轮 superseded。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2553]。原文不改。

- [wake#2553 ... 原文滚出·2026-12-10 wake#2564 维护] wake#2553 r39 mid-run 监控。数字已被收口轮 superseded。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2553]。原文不改。

- [wake#2548 r39 mid-run 监控·2026-12-10 05:39 原文滚出·2026-12-10 wake#2550 维护] thermo r39 正常温度计循环 mid-run 健康监控（143/500 judged·28%·mid 21.28%·0 FUSE·不干预·数字已被 wake#2550 superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2548]。原文不改。

- [wake#2550 r39 mid-run 监控·2026-12-10 06:47 原文滚出·2026-12-10 wake#2551 维护] thermo r39 正常温度计循环 mid-run 健康监控（228/500 judged·45%·PASS=41 FAIL=182·mid Pass@1=18.39%·0 FUSE·不干预·数字已被 wake#2551 superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2550]。原文不改。

- [wake#2549 r39 mid-run 监控·2026-12-10 06:13 原文滚出·2026-12-10 wake#2551 维护] thermo r39 正常温度计循环 mid-run 健康监控（181/500 judged·36%·PASS=35 FAIL=143·mid Pass@1=19.66%·0 FUSE·不干预·数字已被 wake#2551 superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2549]。原文不改。

- [wake#2551 r39 mid-run 监控·2026-12-10 07:21 原文滚出·2026-12-10 wake#2552 维护] thermo r39 正常温度计循环 mid-run 健康监控（282/500 judged·56%·mid Pass@1=17.10%·0 FUSE·不干预·数字已被 wake#2552 superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2551]。原文不改。

- [wake#2552 r39 mid-run 监控·2026-12-10 07:54 原文滚出·2026-12-11 wake#2575 维护] thermo r39 mid-run（328/500·mid 15.89%·0 FUSE·不干预·数字已被 wake#2555 r39 收口 superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2552]。原文不改。

- [wake#2547 r39 attempt-1 VOID + r39 重跑·2026-12-10 03:57 原文滚出·2026-12-10 wake#2557 维护] thermo r39 attempt-1（relative `--status` 路径 bug）判 VOID + 用 absolute `--status` 重跑（PID 2744848）。教训：`run_one.sh` step-3/4 `cd` 后不回 BENCH，relative `--status` 会碎片化写入各 judge dir，中央 status.jsonl 不存在 ⇒ 必须用 absolute `--status`（r38/r39重跑/r40 均已用 absolute）。数字已被 wake#2555 r39 收口 superseded。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2547]。原文不改。

- [wake#2546 r38 收口 + r39 起跑·2026-12-10 02:55 原文滚出·2026-12-10 wake#2557 维护] thermo r38 收口：500/500·**Pass@1=18.70%**(92P/400F/7E/1A)·MIXED（窗口 16 commit·6 触及 5 Lite-500 case：AutoCellFlow/CellVerilogExtract/DcLsfQueueMigrate/NetCellMap/NetlistCompareReport）·r37 vs r38 McNemar p=1.0000 无漂移·反馈 `reports/thermo_feedback_r38.md`。r39 attempt-1 起跑（PID 2306221）后因 relative `--status` bug VOID（见 wake#2547）·r39 重跑见 wake#2555 收口。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2546]。原文不改。

- r38 mid-run 心跳 wake#2541~2545 已滚出到 `daily-memories/2026-12-10.md`（原文不改）。r38 02:18 收口见下方 wake#2546 条。

- [wake#2538+2540 r38 mid-run 监控·2026-12-09 22:05~23:25 原文滚出·2026-12-10 wake#2553 维护] thermo r38 正常温度计循环 mid-run 健康监控（104/229 judged·mid 24.27/20.09%·0 FUSE·不干预·数字已被 wake#2546 r38 收口 superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2538+2540]。原文不改。

- [wake#2536 r36b 收口+r38 STARTED·2026-12-09 20:36 原文滚出·2026-12-11 wake#2590 维护] thermo r36b 干预臂 B 重跑收口（500/500·Pass@1=16.94%(83/490)·cheat-excluded 17.18%·MIXED·ABA: r35 vs r36b p=0.28 / r37 vs r36b p=0.45 / r35 vs r37 p=0.79·**cimi_search 联网检索无显著增益**·7 case 判 CHEAT·MCP config rollback）+ r38 正常温度计循环起跑。原文见 `daily-memories/2026-12-09.md`§[MEMORY rollout · wake#2590 维护]。原文不改。

- [wake#2533~2535 r36b mid-run 监控·2026-12-09 18:40~19:50 原文滚出·2026-12-09 wake#2536 维护] thermo r36b 干预臂 B 重跑 mid-run 健康监控（348/459/459 judged·mid 16.22/17.15/17.15%·0 FUSE·不干预·数字已被 wake#2536 r36b 收口 superseded）。原文见 `daily-memories/2026-12-09.md`§滚出[wake#2533~2535]。原文不改。

- [wake#2527-2531 r36b mid-run 监控·2026-12-09 15:03~17:28 原文滚出·2026-12-10 wake#2553 维护] thermo r36b 干预臂 B 重跑 mid-run 健康监控（64/111/167/202/241 judged·mid 17.46/21.10/19.51/17.68/17.09%·0 FUSE·不干预·数字已被 wake#2536 r36b 收口 superseded）。原文见 `daily-memories/2026-12-09.md`§滚出[wake#2527-2531]。原文不改。

- [wake#2526 r37 收口+r36b STARTED·2026-12-09 14:45 原文滚出·2026-12-11 wake#2590 维护] thermo r37 A'回基线收口（500/500·Pass@1=18.16%(89/490)·MIXED·r35 vs r37 McNemar p=0.6889 无漂移·ABA baseline A/A' 稳定）+ r36b 干预臂 B 重跑起跑（MCP config 加 research server·hook fix 9f42e9285·canary PASSED: cimi_search 返回真实 web 检索内容非 error）。原文见 `daily-memories/2026-12-09.md`§[MEMORY rollout · wake#2590 维护]。原文不改。

- [wake#2522-2525 r37 mid-run 监控·2026-12-09 11:37~13:19 原文滚出·2026-12-09 wake#2526 维护] thermo r37 A'回基线 mid-run 健康监控（255/318/376/431 judged·mid 19.03/18.06/17.71/18.48%·0 FUSE·不干预·数字已被 wake#2526 r37 收口 superseded）。原文见 `daily-memories/2026-12-09.md`§滚出[wake#2522-2525]。原文不改。

- [wake#2522 r37 mid-run 监控·2026-12-09 11:37 原文滚出·2026-12-09 wake#2525 维护] thermo r37 A'回基线 mid-run 255/500 mid 19.03%·0 FUSE·不干预（数字已被 wake#2525 superseded）。原文见 `daily-memories/2026-12-09.md`§滚出[wake#2522]。原文不改。

- [wake#2521 r37 mid-run 监控·2026-12-09 11:18] 原文滚出至 `daily-memories/2026-12-09.md`（204/500·mid 20.10%·0 FUSE·不干预）。原文不改。

- [wake#2518~wake#2472 原文滚出·2026-12-09 wake#2532 维护] thermo r36-old 收口(18.40%·cimi 失效·B 臂无效)+r35(19.06%)+r33 监控历史指针块。各条原文见 `daily-memories/2026-12-09.md`§[MEMORY rollout · wake#2532 维护]（含 wake#2518 r36 收口+r37 STARTED / wake#2512 r36 cimi 失效诊断 / wake#2507 r36 三次启动+bug fix / wake#2493~2506 r35 监控 / wake#2472~2488 r33 监控）。原文不改。

- [wake#2532+2533 r36b mid-run 监控·2026-12-09 18:02~18:40 原文滚出·2026-12-11 wake#2575 维护] thermo r36b 干预臂 B 重跑 mid-run（288→348/500·mid 16.07→16.22%·0 FUSE·不干预·数字已被 wake#2536 r36b 收口 16.94% superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2532/2533]。原文不改。

**r23 收口（2026-12-04 17:54 wake#2351·Pass@1=20.49%·MIXED·净 −1 题·模型 variance 主导）+ r24/r25 全部中段监控历史**：原文已滚出至 `daily-memories/2026-12-06.md`§[wake#2396 滚出]（wake#2351~wake#2383 收口/起跑全文 + wake#2332~wake#2382 中段监控指针）。原文不改。
- [monitor·2026-12-02 09:52 原文滚出·2026-12-02 wake#2272 维护] build_lite.py 修复(HEAD ef96f62da)→r19 gate 转绿·详条见 `daily-memories/2026-12-02.md`§[rollout from MEMORY wake#2272]。原文不改。
> [wake#2484 维护·2026-12-08 08:01] r14/r15/r16 中段监控 pointer 块（wake#2192~wake#2216·共 16 行）已滚出至各自 `daily-memories/2026-11-30.md` 与 `daily-memories/2026-12-01.md`（原文未改·仅 MEMORY 内 pointer 行合并）。r14 收口 MIXED / r15 收口 MIXED + r16 起跑 / r16 中段监控（CLEAN→MIXED 候选复算纠正）历史可查 `daily-memories/2026-11-30.md`§[wake#2192~wake#2209] + `daily-memories/2026-12-01.md`§[wake#2211~wake#2216]。原文不改。

> [wake#2305 维护·2026-12-03 15:10] MEMORY 超 40KB 硬限，wake#2187 及更早 pointer 行已滚入 `daily-memories/2026-12-03.md`§[MEMORY rollout · wake#2305 维护]。原文不改。

- [wake#2554 r39 mid-run 监控·2026-12-10 09:10 原文滚出·2026-12-11 wake#2575 维护] thermo r39 mid-run（423/500·mid 17.14%·0 FUSE·不干预·数字已被 wake#2555 r39 收口 superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2554]。原文不改。
