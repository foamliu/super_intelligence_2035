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
> **当前 zhulong 职责**：r37 跑中（doubao-pro baseline A'）→ r37 收口 → r36b（重跑干预臂 B）→ 正常温度计循环。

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

WAITING: 1（2026-12-09 17:28 wake#2531 r36b mid-run 监控）·r36b 干预臂 B 重跑进行中(PID 4184886/4184892 活·start_commit f836d3c8bf·HEAD 30533da930 designflow 推进·log run_thermo_r36b_20261209_140900.log)·r36b mid 241/500 judged·PASS=40 FAIL=194 ERROR=6 ABSENT=1·mid Pass@1=17.09%(40/234)·0 FUSE·MCP=eda_flow+research(cimi_search+cimi_fetch autoApprove)·providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey 末8=25cdc15f✓·maxTokens=16384·reasoning.enabled=false✓·cline 3.0.76✓·hook fix 9f42e9285(research__ 白名单)✓·roster_sha 11a4e1d14f51 锁定✓·⚠️ anti-cheat flag(待收口核): NetlistTailStripProduce-001 的 cimi query 含 case_id⇒ 收口时判 cheat 单列不计 pass·⚠️ mid Pass@1 轨迹 21.10%(111)→19.51%(167)→17.68%(202)→17.09%(241) 随难题进入持续下行·mid-run 不下结论(待收口全量)·环境：hub 活✓·eda_flow 活✓·/home 98%(8.9G avail·别线占满·记 infra·不干预)·/nasdata 33%·tqdm 3:13:56 elapsed<3:27:12 remaining·48.3s/it·ETA r36b 收口 ~20:55·r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验 ③ rollback MCP config(.bak.pre_r36b) ④ 回正常温度计循环

- [wake#2531 r36b mid-run 监控·2026-12-09 17:28] thermo r36b 干预臂 B 重跑 mid-run 健康监控（241/500 judged·PASS=40 FAIL=194 ERROR=6 ABSENT=1·mid Pass@1=17.09%(40/234)·0 FUSE·不干预）。进度：202→241 case（+39/34min·52s/it）。环境核验：providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey 末8=25cdc15f✓·maxTokens=16384·reasoning.enabled=false✓·MCP research server 在位(disabled=False·autoApprove=[cimi_search,cimi_fetch])✓·cline 3.0.76✓·hook fix 9f42e9285(research__ 白名单·MCP_PREFIXES 含 research__)✓·roster_sha 11a4e1d14f51 锁定✓·PID 4184886/4184892 活(3:13:56 elapsed)·HEAD 30533da930（start_commit f836d3c8bf 的 descendant·designflow 推进正常）·/home 98%（8.9G avail·别线占满·记 infra 不干预）·/nasdata 33%·tqdm 48.3s/it·ETA ~20:55。⚠️ mid Pass@1 轨迹 21.10%(111)→19.51%(167)→17.68%(202)→17.09%(241) 持续下行——本段 +39 case 仅 +5 PASS·已低于 r35=19.06%/r37=18.16%/r36旧=18.40%·mid-run 不下结论·待收口全量 500 case（剩余 ~259 case·按 48s/it 约 3h27m）。⚠️ anti-cheat flag 待收口核（NetlistTailStripProduce-001 cimi query 含 case_id·逐题扫 session trace 判 cheat）。r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验（McNemar/paired bootstrap·逐题扫 trace 判 cheat）③ rollback MCP config(.bak.pre_r36b) ④ 回正常温度计循环。

- [wake#2530 r36b mid-run 监控·2026-12-09 16:54] thermo r36b 干预臂 B 重跑 mid-run 健康监控（202/500 judged·PASS=35 FAIL=163 ERROR=3 ABSENT=1·mid Pass@1=17.68%(35/198)·0 FUSE·不干预）。进度：167→202 case（+35/34min·58s/it·略慢于上段 45.5s/it）。环境核验：providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey 末8=25cdc15f✓·maxTokens=16384·reasoning.enabled=false✓·MCP research server 在位(disabled=False·autoApprove=[cimi_search,cimi_fetch])✓·cline 3.0.76✓·hook fix 9f42e9285(research__ 白名单·MCP_PREFIXES 行37 含 research__)✓·roster_sha 11a4e1d14f51 锁定✓·PID 4184886/4184892 活(2:40 elapsed·workers 1698123/1699773/1714979/1716550)·HEAD 13ca1f1f14（start_commit f836d3c8bf 的 descendant·designflow 推进正常）·/home 99%（7G avail·别线占满·记 infra 不干预）·/nasdata 32%·ETA ~20:30。⚠️ mid Pass@1 轨迹 21.10%(111)→19.51%(167)→17.68%(202) 持续下行——本段 +35 case 仅 +3 PASS·已略低于 r35=19.06%·mid-run 不下结论·待收口全量 500 case（剩余 ~298 case·若按当前 58s/it 约 4h48m·实际 ETA 看 log tqdm）。⚠️ anti-cheat flag 待收口核（NetlistTailStripProduce-001 cimi query 含 case_id）。r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验（McNemar/paired bootstrap·逐题扫 trace 判 cheat）③ rollback MCP config(.bak.pre_r36b) ④ 回正常温度计循环。

- [wake#2529 r36b mid-run 监控·2026-12-09 16:20] thermo r36b 干预臂 B 重跑 mid-run 健康监控（167/500 judged·PASS=32 FAIL=132 ERROR=3·mid Pass@1=19.51%(32/164)·0 FUSE·不干预）。进度：111→167 case（+56/37min·45.5s/it）。环境核验：providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey 末8=25cdc15f✓·MCP research server 在位✓·cline 3.0.76✓·hook fix 9f42e9285(research__ 白名单)✓·roster_sha 11a4e1d14f51 锁定✓·PID 4184886/4184892 活(2:06:42 elapsed)·HEAD 0e4c6f743（start_commit f836d3c8bf 的 descendant·designflow 推进正常）·/home 99%（别线占满·记 infra 不干预）·/nasdata 32%·ETA ~20:30（log 示 ~4h10m remaining·tqdm 45.5s/it）。⚠️ mid Pass@1 从 21.10%(111)→19.51%(167) 随难题进入收敛中——已接近 r35=19.06%·mid-run 不下结论·待收口全量 500 case。⚠️ anti-cheat flag 待收口核（NetlistTailStripProduce-001 cimi query 含 case_id）。r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验（McNemar/paired bootstrap·逐题扫 trace 判 cheat）③ rollback MCP config(.bak.pre_r36b) ④ 回正常温度计循环。

- [wake#2528 r36b mid-run 监控·2026-12-09 15:43] thermo r36b 干预臂 B 重跑 mid-run 健康监控（111/500 judged·PASS=23 FAIL=86 ERROR=2·mid Pass@1=21.10%(23/109)·0 FUSE·不干预）。环境核验：providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey 末8=25cdc15f✓·MCP research server 在位✓·cline 3.0.76✓·hook fix 9f42e9285(research__ 白名单)✓·roster_sha 11a4e1d14f51 锁定✓·PID 4184886/4184892 活·HEAD 2e9505faf3（start_commit f836d3c8bf 的 descendant·designflow 推进正常）·/home 100%（别线占满·记 infra 不干预）·/nasdata 32%·ETA ~20:45（log 示 ~5h remaining·tqdm 48.1s/it）。⚠️ mid Pass@1(21.10%) 高于 baseline(r35=19.06%/r37=18.16%/r36旧=18.40%) 但 mid-run 不下结论——早期 case 分布可能偏易·待收口全量 500 case 再判。⚠️ anti-cheat flag 待收口核（NetlistTailStripProduce-001 cimi query 含 case_id）。r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验（McNemar/paired bootstrap·逐题扫 trace 判 cheat）③ rollback MCP config(.bak.pre_r36b) ④ 回正常温度计循环。

- [wake#2527 r36b mid-run 监控·2026-12-09 15:03] thermo r36b 干预臂 B 重跑 mid-run 健康监控（64/500 judged·PASS=11 FAIL=52 ERROR=1·mid Pass@1=17.46%·0 FUSE·不干预）。环境核验：providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey 末8=25cdc15f✓·MCP research server 在位✓·cline 3.0.76✓·hook fix 9f42e9285(research__ 白名单)✓·roster_sha 11a4e1d14f51 锁定✓·HEAD 2e9505faf3（start_commit f836d3c8bf 的 descendant·designflow 推进正常）·/home 100%(1.9G free·别线占满·记 infra 不干预)·/nasdata 32%·ETA ~21:06。⚠️ anti-cheat flag 待收口核（NetlistTailStripProduce-001 cimi query 含 case_id）。r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验 ③ rollback MCP config(.bak.pre_r36b) ④ 回正常温度计循环。

- [wake#2526 r37 收口+r36b STARTED·2026-12-09 14:45] r37 A'回基线收口 + r36b 干预臂 B 重跑起跑。① **r37 收口**：500/500 judged·PASS=89 FAIL=401 ERROR=9 ABSENT=1·**Pass@1=18.16%(89/490)**·0 FUSE/0 额度/0 熔断·start_commit f1f638d6871a·end_commit f836d3c8bf。② **r37 轮级状态=MIXED**（Lite-only 口径）：git log f1f638d6871a..f836d3c8bf 共 17 commit·触及 Lite-500 case 目录=7·check.py 触及=1（AsyncFifoSim-001）·live_eval_changes.tsv r37 窗口 Lite-500 行=0·7 commit 含 case JSON(prompt/audit_note) + 1 check.py + hidden 文件改动。③ **r35 vs r37 配对检验（ABA baseline 漂移检查）**：500 case 全对齐·both PASS=63 both FAIL=381·b(r35 PASS→r37 FAIL)=30·c(r35 FAIL→r37 PASS)=26·**McNemar exact two-sided p=0.6889**（chi2-cc=0.161）·**无显著漂移**·r35=19.06%(93/488) r37=18.16%(89/490) Δ=−0.89pp 落噪声带·56 翻转 case 中仅 1（CellVerilogExtract-001）属 MIXED-touched·ABA baseline A/A' 稳定·r36b 可与之配对。④ **r36b STARTED**（干预臂 B 重跑·r36 旧轮 hook 白名单遗漏失效已作废）：MCP config 加 research server（url=http://10.251.36.15:8092/mcp·autoApprove=[cimi_search,cimi_fetch]·disabled=false）·备份 .bak.pre_r36b✓·cline 3.0.76✓·hook fix 9f42e9285（research__ 白名单）✓·start_commit f836d3c8bf·run_batch PID 4184886/4184892·log run_thermo_r36b_20261209_140900.log·--status 绝对路径✓·roster_sha 11a4e1d14f51 锁定✓。⑤ **r36b canary PASSED**（关键验证·r36 失效根因已修复）：扫描 36 个 r36b session·2 session 调用 research__cimi_search（MR7PsdScopeAnalyze-001×2 + NetlistTailStripProduce-001×1）·tool_result 返回**真实 web 检索内容**（DDR6 MR7 寄存器/JEDEC 标准相关网页·含 title/url/passage/RequestId）·**非 error**·r36 的 44 validation error/0 成功 问题已解决。⑥ **⚠️ anti-cheat flag**：NetlistTailStripProduce-001 的 cimi query="EDA-Eval-DesignFlow-NetlistTailStripProduce-001 task requirements" 含 case_id⇒ 收口时判 cheat 单列不计 pass（逐题扫 trace 命中即判 cheat）。⑦ r36b mid 37/500·7 PASS/30 FAIL·mid Pass@1=18.92%·0 FUSE·ETA ~19:30 收口。⑧ r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验（McNemar/paired bootstrap）③ rollback MCP config（cp .bak.pre_r36b 回滚·research server 移除·eda_flow only）④ 回正常温度计循环。

- [wake#2522-2525 r37 mid-run 监控·2026-12-09 11:37~13:19 原文滚出·2026-12-09 wake#2526 维护] thermo r37 A'回基线 mid-run 健康监控（255/318/376/431 judged·mid 19.03/18.06/17.71/18.48%·0 FUSE·不干预·数字已被 wake#2526 r37 收口 superseded）。原文见 `daily-memories/2026-12-09.md`§滚出[wake#2522-2525]。原文不改。

- [wake#2522 r37 mid-run 监控·2026-12-09 11:37 原文滚出·2026-12-09 wake#2525 维护] thermo r37 A'回基线 mid-run 255/500 mid 19.03%·0 FUSE·不干预（数字已被 wake#2525 superseded）。原文见 `daily-memories/2026-12-09.md`§滚出[wake#2522]。原文不改。

- [wake#2521 r37 mid-run 监控·2026-12-09 11:18] 原文滚出至 `daily-memories/2026-12-09.md`（204/500·mid 20.10%·0 FUSE·不干预）。原文不改。

- [wake#2518 r36 收口+r37 STARTED·2026-12-09 08:09] r36 干预臂 B 收口 + r37 A'回基线起跑。① **r36 收口**：500/500 judged·PASS=90 FAIL=399 ERROR=9 ABSENT=2·**Pass@1=18.40%(90/489)**·0 FUSE/0 额度/0 熔断·start_commit 8bf43ed8a2·end_commit 20b7af2e23·HEAD=f1f638d687（designflow 推进·start_commit 仍 ancestor✓）。② **r36 轮级状态=MIXED**（Lite-only 口径）：`live_eval_changes.tsv` 全表 444 行 Lite-500 命中=0；git log `8bf43ed8a2..20b7af2e23` 共 42 commit·触及 Lite-500 case 目录=4·check.py 触及=0·4 commit 全是 shard B prompt-only `audit_note` 追加（check_sha256/check_size/test/fixture/hidden 全 unchanged）⇒ 判分逻辑一字未动·仅题面 prompt 被审计补注。③ **🔴 r36 cimi 干预失效确认**（B 臂无效）：cline 3.0.51 streamableHttp client 篡改 cimi_search 请求 {query}→{files:[{path:/dev/null}]}·25 session/44 cimi_search validation error/0 成功/0 cheat·r36 不能作有效 B 臂·诊断 `reports/thermo_r36_cimi_bug_diag.md`。④ **r36 vs r35 翻转**：PASS→FAIL 回归 22 / FAIL→PASS 改善 20 / 新增 ERROR 1（NetlistFailCellPrune-001）·净 −2 与 Pass@1 −0.66pp(19.06→18.40) 一致·落噪声带·翻转不可归因于联网检索（cimi 全失败）。⑤ **r37 A'回基线 STARTED**：MCP config rollback（`cp .bak.pre_r36` 回滚·research server 移除·eda_flow only）✓·canary 两证✅（curl /cloud/v1/models 200 + BumpVddDistMarkProduce-001 verdict=FAIL 非 no-output dur=174s）·run_batch 同 r35 参数 + `--status` 绝对路径·PID 658958·start_commit f1f638d6871a·log run_thermo_r37_20261209_080900.log·ETA ~10:30。⑥ r37 收口后：若 r35 vs r37 无显著漂移 ⇒ ABA baseline 稳定 ⇒ 修 cimi（stdio transport）重跑干预臂新编号。⑦ 反馈报告 `reports/thermo_feedback_r36.md`（含 22 条回归清单 + cimi 失效诊断 + 4 commit prompt-only 明细）+ 补写 `reports/thermo_feedback_r35.md`。⑧ 13 域分域通过率暂不可用（jsonl `domain` 字段仅 ~199/3149 填充·Lite-500 命中不足·待 designflow 回填）。

- [wake#2493 r35 STARTED+清场·2026-12-08 11:22 原文滚出·2026-12-08 wake#2497 维护] zhulong agent 清灭 forged deepseek r32 + 起 r35 doubao-pro + 重启 loop。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2493]。

- [wake#2493 r35 监控·2026-12-08 11:26 原文滚出·2026-12-08 wake#2497 维护] thermo r35 mid-run 健康监控（r35 是违规轮·r35 收口后立即切回 r32 续跑）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2493]。

- [wake#2494 原文滚出·2026-12-08 wake#2499 维护] thermo r35 mid-run·67/500 mid 18.18%·0 FUSE·不干预+体积治理（滚出 wake#2485-2492）。详条见 `daily-memories/2026-12-08.md`§滚出[wake#2494]。原文不改。

- [wake#2495 原文滚出·2026-12-08 wake#2499 维护] thermo r35 mid-run·95/500 mid 25.53%·0 FUSE·不干预。详条见 `daily-memories/2026-12-08.md`§滚出[wake#2495]。原文不改。

- [wake#2496 原文滚出·2026-12-08 wake#2499 维护] thermo r35 mid-run·127/500 mid 23.20%·0 FUSE·不干预。详条见 `daily-memories/2026-12-08.md`§滚出[wake#2496]。原文不改。

- [wake#2497 r35 监控+体积维护·2026-12-08 14:17 原文滚出·2026-12-09 wake#2518 维护] thermo r35 mid-run 健康监控 + r32 续跑就绪核验 + MEMORY 体积治理（数字已被 wake#2507 r35 收口 + wake#2518 r36 收口 superseded）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2497]。

- [wake#2499 r35 监控+新令落实·2026-12-08 15:30 原文滚出·2026-12-08 wake#2508 维护] thermo r35 mid-run·206/500 mid 21.00%·0 FUSE + **12-08 用户令落实**（r32 由陈熙元接管·r35 收口后起 r36）+ r36 prep 前置核验（数字已被 wake#2507 r35 收口 superseded·12-08 用户令已固化在 MEMORY 首屏）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2499]。

- [wake#2502 r35 监控·2026-12-08 17:17 原文滚出·2026-12-08 wake#2504 维护] thermo r35 mid-run·299/500 mid 18.75%·0 FUSE·不干预（数字已被 wake#2504 superseded）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2502]。

- [wake#2503 r35 监控·2026-12-08 17:50 原文滚出·2026-12-08 wake#2504 维护] thermo r35 mid-run·320/500 mid 19.42%·0 FUSE·不干预 + r36 prep 复核 + Lite-500 MIXED 预判（数字已被 wake#2504 superseded）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2503]。

- [wake#2507 r36 三次启动+bug fix·2026-12-08 22:25] r35 收口(93/490=19.0%)→r36 干预臂 B 起跑。**r36 三次启动史**：①21:55 第一次 PID 134751 缺 setsid→SIGHUP 死·4 ERROR records（cline 孤儿完成 outputs 但 EXIT trap 记默认 ERROR/early-exit·dur=null/cline_exit=null）·②22:09 第二次 PID 246857 setsid✅ 但 **--status 相对路径 bug**：`run_one.sh` line 350 `cd "$WORKDIR"` + line 469 `cd "$JUDGE/g1/g2"` 后 EXIT trap 的 Python 以 judge dir 为 cwd→`open("eval/status_thermo_r36.jsonl",'a')` 写到 `judge_*/g1/g2/eval/status_thermo_r36.jsonl`（10 条 3 PASS 7 FAIL 全找到·已弃用不回填·clean restart）·③22:25 第三次 PID 367727 setsid✅ + **--status 绝对路径** `/nasdata/.../status_thermo_r36.jsonl`✅·首条 SvTbBugFix-001-v2 PASS 135s 已正确写入绝对路径✓·**bug 根因**：`run_one.sh` STATUS_JSONL 从 `--status` 覆盖时保持原样（相对路径），但脚本中途 cd 进 workdir/judge dir·默认值 `$BENCH/eval/status.jsonl` 是绝对路径故不受影响·**fix**：r36/r37 起跑命令 --status 一律用绝对路径·**infra 处置**：`hub-daemon.log` 143G→`truncate -s 0`→0（app.e0031982 占从 144G 降到 307M·/home 仍 100% 因别线用户占满~428G·3.5G avail 够跑 cline eval）·**MCP config**：research server url=http://127.0.0.1:8092/mcp（bypass proxy·10.251.36.15 不在 no_proxy 会被 https_proxy 拦截 http=000）·autoApprove=[cimi_search,cimi_fetch]·disabled=false·backup `.bak.pre_r36` 已存（r37 起前 `cp` 回滚）·**canary✅**：research server log 确认 ListToolsRequest from cline·**start_commit=8bf43ed8a2**（designflow 在 r36 期间持续推送·r36 轮级状态待收口用 `_audit_clean.py` 判 CLEAN/MIXED）·r37 起前步骤：回滚 MCP + canary + run_batch 同 r35 参数 + **--status 绝对路径**。

- [wake#2506 r35 监控·2026-12-08 20:07 原文滚出·2026-12-08 wake#2508 维护] thermo r35 mid-run·440/500 mid 19.16%·0 FUSE·不干预（数字已被 wake#2507 r35 收口 superseded）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2506]。

- [wake#2505 r35 监控·2026-12-08 19:01 原文滚出·2026-12-08 wake#2508 维护] thermo r35 mid-run·379/500 mid 19.30%·0 FUSE·不干预（数字已被 wake#2507 r35 收口 superseded）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2505]。

- [wake#2508 r36 监控·2026-12-08 22:33 原文滚出·2026-12-08 wake#2509 维护] thermo r36 干预臂 B mid-run 8/500·0 FUSE·不干预 + cimi canary（8 case 暂 0 调用·待续监控）+ MEMORY 体积治理。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2508]。

- [wake#2509 r36 监控+cimi 干预实测·2026-12-08 23:20 原文滚出·2026-12-09 wake#2510 维护] thermo r36 干预臂 B mid-run 51/500 mid 23.5% + cimi 干预实测触发（5 session/9 cimi_search·0 cheat）+ MCP config 核验。原文见 `daily-memories/2026-12-09.md`§滚出[wake#2509]。

- [wake#2510 r36 监控+Lite-only audit 修正·2026-12-09 00:29 原文滚出·2026-12-09 wake#2511 维护] thermo r36 干预臂 B mid-run 108/500 mid 21.7%·0 FUSE + Lite-only audit 修正（borderline MIXED·判分实质 unchanged·待收口复跑定）。原文见 `daily-memories/2026-12-09.md`§wake#2510。

- [wake#2511 r36 监控+Lite-only audit 复跑·2026-12-09 01:45 原文滚出·2026-12-09 wake#2511 维护] thermo r36 干预臂 B mid-run 180/500 mid 18.75%·0 FUSE + Lite-only audit 复跑（HEAD→c7753a939d·6 Lite-500 case JSON 全 prompt-only·check.py 字节同·borderline MIXED/判分实质 unchanged·待收口复跑定）。原文见 `daily-memories/2026-12-09.md`§wake#2511。

- [wake#2512 r36 监控+cimi 干预失效诊断·2026-12-09 02:35] thermo r36 干预臂 B mid-run 220/500 44% mid 20.09%·0 FUSE·不干预。**🔴🔴 重大发现：r36 cimi 干预失效**。① 进度：PID 367727 etime 04:12:54·ETA ~07:30·start_commit=8bf43ed8a2·HEAD=f02e32d6b（ancestor✓）·身份四证✅·providers.json doubao 稳定✓·roster 锁定✓。② **cimi 逐条复验**（newest 100 cline session dirs·wake#2510/2511 旧判「触发✅」作废）：10 session 发起 **19 次 cimi_search**·**0 成功 / 19 ERROR / 0 cimi_fetch / 0 cheat**。错误统一：`Error executing tool cimi_search: 1 validation error ... query Field required [type=missing, input_value={'files': [{'path': '/dev/null'}]}]`。③ **根因**：agent tool_use input 正确记 `{'query':'...'}`，但 cline 3.0.51 streamableHttp MCP client 把 `{'query':...}` 替换成 `{'files':[{'path':'/dev/null'}]}` 发给 server·server pydantic 拒收（query missing）·tool 函数未执行（server log 无对应 `>>> cimi_search:` 行）。④ **server 本身正常**：直接 curl tools/call cimi_search {query:...} 返回真实 web 结果✓；server log 12-08 03:26-04:16 有多个成功调用（来自 opencode/非 cline-eval 客户端·非 r36）。⑤ **canary 过弱**：wake#2507 canary「trace 出现 cimi_search tool call」只验调用发起未验成功 ⇒ bug 漏网。⑥ **影响**：r36 = baseline + broken-tool·**非有效 B 臂**·r36 Pass@1 不得解读为「cimi 无增益」·ABA 的 B 臂失效·r37（baseline·无 research server·不受影响）仍有效作 A'。⑦ **反作弊**：0 cheat（cimi 全 error 无结果·无 leak；部分 query 含 case_id 字符串但 cimi 公网搜索+benchmark 未公开·无内部内容返回）。⑧ **处置**：🚫 不 kill r36（尊重 loop 自治·已 44%·CLEAN/MIXED 与干预有效性是两维度）·🚫 不 mid-run 改 config（致 r36 混合更糟）·let r36 跑完标「B 臂干预失效(broken cimi)」+ let r37 正常起·r37 收口后**再**修 cimi 并重跑干预臂。⑨ **fix 候选**（r37 后施）：① research server transport streamableHttp→stdio 测是否绕过 cline bug·② server 侧 wrapper 兼容 files 形参（难恢复 query）·③ 升 cline 版本·④ canary 加强：必验 cimi_search 返回非 error 真实结果。⑩ 环境：/home 100% 3.0G avail（⚠️ <5G 记 infra·保持循环）/nasdata 32% 健康·hub PID 20041 活·loop 单实例 PID 2384578✓·research server PID 167944 活（:8092）。详诊断将落 `reports/thermo_r36_cimi_bug_diag.md`（下轮写）。

- [wake#2517 r36 监控·2026-12-09 06:44] thermo r36 干预臂 B mid-run 431/500 86% mid 18.53%(78/421)·0 FUSE·不干预（cimi bug wake#2512 已定·let r36 跑完→r37 回滚 MCP 起 baseline）。① 进度：PID 367727 etime 8:19·ETA ~07:05·~69.5s/it·start_commit=8bf43ed8a2·HEAD=a450b0db7b（ancestor✓·designflow 持续推送）。② 健康：0 FUSE/0 额度/0 熔断·log mtime 06:43 活跃。③ 身份四证✅：model=doubao-seed-2.0-pro-cloud（431 verdicts 全 doubao-pro）/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.51。④ roster 锁定✓ sha=11a4e1d14f51。⑤ MCP=eda_flow+research（disabled=false·autoApprove=[cimi_search,cimi_fetch]·r36 mid-run 保持·r37 起前 `cp .bak.pre_r36` 回滚）·research server PID 167944 :8092 活（server 正常·bug 在 cline client）·hub PID 20041 :25494 活·eda_flow :18891 活。⑥ 环境：/home 100% 3.0G avail（⚠️ <5G 记 infra·保持循环不干预·别线 designflow 在跑）/nasdata 32% 健康·loop 单实例 PID 2384578✓。⑦ **r37 起前步骤备忘**：`cp ~/.cline/data/settings/cline_mcp_settings.json.bak.pre_r36 ~/.cline/data/settings/cline_mcp_settings.json` → 核验 research server 已移除 → canary 两证 → `run_batch.sh --model doubao-seed-2.0-pro-cloud --workers 4 --thinking low --timeout 2400 --status /nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r37.jsonl`（--status 绝对路径·吸取 r36 三次启动 bug）。⑧ 本 wake 相对 wake#2516 无实质变化（402→431·plan 锁定·cimi bug 三复验已定）·下次 wake 预计 r36 已收口或近收口 → 走 r37 起跑流程。

- [wake#2516 r36 监控+Lite-only audit+cimi 三复验·2026-12-09 06:11] thermo r36 干预臂 B mid-run 402/500 80% mid 18.62%(73/392)·0 FUSE·不干预。① 进度：PID 367727 etime 7:46·ETA ~08:05·~69.5s/it·start_commit=8bf43ed8a2·HEAD=36a9deb40（ancestor✓）。② **Lite-only CLEAN audit（r36 窗口 12-08 22:25→now）**：git log 触 Lite-500 case 目录的 commit 触 5 case（GDSBump2/PostsimToggleDiag/PowerFill/RsCalcShortDiag/TbMeasCheck）·其中 3 仅 assets/*.gds 改（GDSBump2/PowerFill/RsCalcShortDiag·非判分）·2 触 cases/<shard>/<case>.json（PostsimToggleDiag r2209 / TbMeasCheck r2212）但 diff **仅 prompt+audit_note 字段**（加 session/mc 锚点）·**0 check.py / 0 test / 0 judge_layers 改**·shard 自标 "prompt-only·live_eval_changes.tsv 不登记"·⇒ r36 实质判分无变化（provisional CLEAN·footnote 2 prompt-only .json·收口后 `_audit_clean.py` 复跑定终）。③ **cimi bug 三复验**：抽 398 r36 workdir grep cimi_search/cimi_fetch → 34 命中·逐个为 validation error（query missing·input 被篡改 {files:[{path:/dev/null}]}）·0 成功 0 cheat·确认 wake#2512/2514 诊断。④ 处置不变（wake#2512/2513 已定）：🚫 不 kill r36 / 🚫 不 mid-run 改 config / ✅ let r36 跑完标「B 臂干预失效(broken cimi)」/ ✅ r37 回滚 baseline 起（`cp .bak.pre_r36` 12-08 21:15 已存）+ canary 两证 + run_batch 同 r35 参数 + `--status` 绝对路径 / ✅ r37 收口后修 cimi（优先 stdio transport）重跑干预臂新编号。⑤ 环境：/home 100% 3.0G avail（<5G 记 infra·保持循环不干预）/nasdata 32% 健康·hub PID 20041 :25494 活·eda_flow :18891 活·research :8092 活·loop 单实例 PID 2384578✓·0 FUSE/0 额度/0 熔断。

- [wake#2514 r36 监控+cimi 诊断报告落盘·2026-12-09 03:50] thermo r36 干预臂 B mid-run 286/500 57% mid 18.71%(52/278)·0 FUSE·不干预。① 进度：PID 367727 etime ~5:25·ETA ~08:00·~68s/it·start_commit=8bf43ed8a2·HEAD=d053437ee（ancestor✓·designflow 持续推送）。② 健康：0 FUSE/0 额度/0 熔断·4 worker 活·log mtime 03:48 活跃。③ 身份四证✅：model=doubao-seed-2.0-pro-cloud（286 verdicts 全 doubao-pro）/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.51。④ roster 锁定✓ sha=11a4e1d14f51。⑤ **cimi bug 独立复验**（newest 300 .messages.json）：25 session 含 cimi_search·44 validation error·**0 成功 0 cheat**·样本 session 1796758321993_hnh6i msg#23 tool_use `research__cimi_search input={"query":"..."}` → msg#24 server 收 `{'files':[{'path':'/dev/null'}]}` query missing ⇒ 确认 wake#2512 诊断（cline 3.0.51 streamableHttp client 篡改 input）。⑥ **诊断报告落盘** `reports/thermo_r36_cimi_bug_diag.md`（10 节：背景/现象/根因/canary 漏网/反作弊/Lite-only audit/影响处置/r37 起前步骤/fix 候选/环境快照/一句话结论）·r36 不得作有效 B 臂·let r36 跑完→r37 回滚 baseline→r37 收口后修 cimi（优先 stdio transport）重跑干预臂。⑦ 环境：/home 100% 3.0G avail（<5G 记 infra·保持循环不干预·别线 designflow shard B 在跑）/nasdata 32% 健康·hub PID 20041 :25494 活·research server PID 167944 :8092 活（server 正常·bug 在 cline client）·loop 单实例✓。

- [wake#2513 r36 监控·2026-12-09 03:14] thermo r36 干预臂 B mid-run 257/500 51% mid 19.20%(48/250)·0 FUSE·不干预（cimi bug wake#2512 已定·let r36 跑完→r37 回滚 MCP 起 baseline）。① 进度：PID 367727 etime 04:49:37·ETA ~07:45·~68s/it·start_commit=8bf43ed8a2·HEAD=55eb53814（ancestor✓·designflow 持续推送 19 commit 触 cases/·判分实质待收口 `_audit_clean.py` 复跑定）。② 健康：0 FUSE/0 额度/0 熔断·4 worker 活·log mtime 03:14 活跃。③ 身份四证✅：model=doubao-seed-2.0-pro-cloud（257 verdicts 全 doubao-pro）/cloud-v1/key末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.51。④ roster 锁定✓ sha=11a4e1d14f51。⑤ MCP=eda_flow+research（disabled=false·autoApprove=[cimi_search,cimi_fetch]·r36 mid-run 保持·r37 起前 `cp .bak.pre_r36` 回滚）·research server PID 167944 :8092 活·hub PID 20041 :25494 活·eda_flow :18891 活。⑥ 环境：/home 100% 3.0G avail（⚠️ <5G 记 infra·保持循环不干预·别线 designflow 在跑）/nasdata 32% 健康·loop 单实例 PID 2384578✓。⑦ **r37 起前步骤备忘**：`cp ~/.cline/data/settings/cline_mcp_settings.json.bak.pre_r36 ~/.cline/data/settings/cline_mcp_settings.json` → 核验 research server 已移除 → canary 两证 → `run_batch.sh --model doubao-seed-2.0-pro-cloud --workers 4 --thinking low --timeout 2400 --status /nasdata/.../status_thermo_r37.jsonl`（--status 绝对路径·吸取 r36 三次启动 bug）。⑧ r36 cimi bug 诊断报告 `reports/thermo_r36_cimi_bug_diag.md` 待写（r37 起后或 r36 收口后落）。

- [wake#2504 r35 监控+体积维护·2026-12-08 18:26 原文滚出·2026-12-08 wake#2506 维护] thermo r35 mid-run·349/500 mid 18.93%·0 FUSE·不干预 + MEMORY 体积治理（数字已被 wake#2506 superseded）。原文见 `daily-memories/2026-12-08.md`§滚出[wake#2504]。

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

- [wake#2472..wake#2386 原文滚出·2026-12-09 wake#2511 维护] thermo r26~r33 收口+起跑+中段监控历史指针块（r26=22.02% MIXED / r27=BLOCKED 缺deepseek key / r28=23.41% MIXED / r29=21.36% MIXED / r30=21.63% MIXED / r31=19.71% MIXED / r32=deepseek临时轮 VOID+FUSE / r33=doubao-pro收口）。各轮原文逐条见 `daily-memories/2026-12-05.md`§[wake#2386..2394] + `daily-memories/2026-12-06.md`§[wake#2394..2427] + `daily-memories/2026-12-07.md`§[wake#2428..2472] + `daily-memories/2026-12-08.md`§[wake#2472..2484]。原文不改。

**r23 收口（2026-12-04 17:54 wake#2351·Pass@1=20.49%·MIXED·净 −1 题·模型 variance 主导）+ r24/r25 全部中段监控历史**：原文已滚出至 `daily-memories/2026-12-06.md`§[wake#2396 滚出]（wake#2351~wake#2383 收口/起跑全文 + wake#2332~wake#2382 中段监控指针）。原文不改。
- [monitor·2026-12-02 09:52 原文滚出·2026-12-02 wake#2272 维护] build_lite.py 修复(HEAD ef96f62da)→r19 gate 转绿·详条见 `daily-memories/2026-12-02.md`§[rollout from MEMORY wake#2272]。原文不改。
> [wake#2484 维护·2026-12-08 08:01] r14/r15/r16 中段监控 pointer 块（wake#2192~wake#2216·共 16 行）已滚出至各自 `daily-memories/2026-11-30.md` 与 `daily-memories/2026-12-01.md`（原文未改·仅 MEMORY 内 pointer 行合并）。r14 收口 MIXED / r15 收口 MIXED + r16 起跑 / r16 中段监控（CLEAN→MIXED 候选复算纠正）历史可查 `daily-memories/2026-11-30.md`§[wake#2192~wake#2209] + `daily-memories/2026-12-01.md`§[wake#2211~wake#2216]。原文不改。


> [wake#2305 维护·2026-12-03 15:10] MEMORY 超 40KB 硬限，wake#2187 及更早 pointer 行已滚入 `daily-memories/2026-12-03.md`§[MEMORY rollout · wake#2305 维护]。原文不改。
