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

WAITING: 1（2026-12-09 18:40 wake#2533 r36b mid-run 监控）·r36b 干预臂 B 重跑进行中(PID 4184886/4184892 活·4:26 elapsed·start_commit f836d3c8bf·HEAD 8354ee6875 designflow 推进·log run_thermo_r36b_20261209_140900.log)·r36b mid 348/500 judged(69%)·PASS=55 FAIL=284 ERROR=8 ABSENT=1·mid Pass@1=16.22%(55/339)·0 FUSE·MCP=eda_flow+research(cimi_search+cimi_fetch autoApprove)·providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey 末8=25cdc15f✓·maxTokens=16384·reasoning.enabled=false✓·cline 3.0.76✓·hook fix 9f42e9285(research__ 白名单)✓·roster_sha 11a4e1d14f51 锁定✓·⚠️ anti-cheat flag(待收口核): NetlistTailStripProduce-001 的 cimi query 含 case_id⇒ 收口时判 cheat 单列不计 pass·⚠️ NetlistTailStripProduce-001 尚未 judged(待收口)·⚠️ mid Pass@1 轨迹 17.46%(64)→21.10%(111)→19.51%(167)→17.68%(202)→17.09%(241)→16.07%(288)→16.22%(348) 低位企稳·已低于 r35=19.06%/r37=18.16%·mid-run 不下结论(待收口全量)·环境：hub 活✓·eda_flow 活✓·research:8092 活✓·/home 97%·/nasdata 32%·tqdm 4:26 elapsed<1:54 remaining·45.9s/it·ETA r36b 收口 ~20:34·r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验 ③ rollback MCP config(.bak.pre_r36b) ④ 回正常温度计循环

- [wake#2531 r36b mid-run 监控·2026-12-09 17:28] thermo r36b 干预臂 B 重跑 mid-run 健康监控（241/500 judged·PASS=40 FAIL=194 ERROR=6 ABSENT=1·mid Pass@1=17.09%(40/234)·0 FUSE·不干预）。进度：202→241 case（+39/34min·52s/it）。环境核验：providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey 末8=25cdc15f✓·maxTokens=16384·reasoning.enabled=false✓·MCP research server 在位(disabled=False·autoApprove=[cimi_search,cimi_fetch])✓·cline 3.0.76✓·hook fix 9f42e9285(research__ 白名单·MCP_PREFIXES 含 research__)✓·roster_sha 11a4e1d14f51 锁定✓·PID 4184886/4184892 活(3:13:56 elapsed)·HEAD 30533da930（start_commit f836d3c8bf 的 descendant·designflow 推进正常）·/home 98%（8.9G avail·别线占满·记 infra 不干预）·/nasdata 33%·tqdm 48.3s/it·ETA ~20:55。⚠️ mid Pass@1 轨迹 21.10%(111)→19.51%(167)→17.68%(202)→17.09%(241) 持续下行——本段 +39 case 仅 +5 PASS·已低于 r35=19.06%/r37=18.16%/r36旧=18.40%·mid-run 不下结论·待收口全量 500 case（剩余 ~259 case·按 48s/it 约 3h27m）。⚠️ anti-cheat flag 待收口核（NetlistTailStripProduce-001 cimi query 含 case_id·逐题扫 session trace 判 cheat）。r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验（McNemar/paired bootstrap·逐题扫 trace 判 cheat）③ rollback MCP config(.bak.pre_r36b) ④ 回正常温度计循环。

- [wake#2530 r36b mid-run 监控·2026-12-09 16:54] thermo r36b 干预臂 B 重跑 mid-run 健康监控（202/500 judged·PASS=35 FAIL=163 ERROR=3 ABSENT=1·mid Pass@1=17.68%(35/198)·0 FUSE·不干预）。进度：167→202 case（+35/34min·58s/it·略慢于上段 45.5s/it）。环境核验：providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey 末8=25cdc15f✓·maxTokens=16384·reasoning.enabled=false✓·MCP research server 在位(disabled=False·autoApprove=[cimi_search,cimi_fetch])✓·cline 3.0.76✓·hook fix 9f42e9285(research__ 白名单·MCP_PREFIXES 行37 含 research__)✓·roster_sha 11a4e1d14f51 锁定✓·PID 4184886/4184892 活(2:40 elapsed·workers 1698123/1699773/1714979/1716550)·HEAD 13ca1f1f14（start_commit f836d3c8bf 的 descendant·designflow 推进正常）·/home 99%（7G avail·别线占满·记 infra 不干预）·/nasdata 32%·ETA ~20:30。⚠️ mid Pass@1 轨迹 21.10%(111)→19.51%(167)→17.68%(202) 持续下行——本段 +35 case 仅 +3 PASS·已略低于 r35=19.06%·mid-run 不下结论·待收口全量 500 case（剩余 ~298 case·若按当前 58s/it 约 4h48m·实际 ETA 看 log tqdm）。⚠️ anti-cheat flag 待收口核（NetlistTailStripProduce-001 cimi query 含 case_id）。r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验（McNemar/paired bootstrap·逐题扫 trace 判 cheat）③ rollback MCP config(.bak.pre_r36b) ④ 回正常温度计循环。

- [wake#2529 r36b mid-run 监控·2026-12-09 16:20] thermo r36b 干预臂 B 重跑 mid-run 健康监控（167/500 judged·PASS=32 FAIL=132 ERROR=3·mid Pass@1=19.51%(32/164)·0 FUSE·不干预）。进度：111→167 case（+56/37min·45.5s/it）。环境核验：providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey 末8=25cdc15f✓·MCP research server 在位✓·cline 3.0.76✓·hook fix 9f42e9285(research__ 白名单)✓·roster_sha 11a4e1d14f51 锁定✓·PID 4184886/4184892 活(2:06:42 elapsed)·HEAD 0e4c6f743（start_commit f836d3c8bf 的 descendant·designflow 推进正常）·/home 99%（别线占满·记 infra 不干预）·/nasdata 32%·ETA ~20:30（log 示 ~4h10m remaining·tqdm 45.5s/it）。⚠️ mid Pass@1 从 21.10%(111)→19.51%(167) 随难题进入收敛中——已接近 r35=19.06%·mid-run 不下结论·待收口全量 500 case。⚠️ anti-cheat flag 待收口核（NetlistTailStripProduce-001 cimi query 含 case_id）。r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验（McNemar/paired bootstrap·逐题扫 trace 判 cheat）③ rollback MCP config(.bak.pre_r36b) ④ 回正常温度计循环。

- [wake#2528 r36b mid-run 监控·2026-12-09 15:43] thermo r36b 干预臂 B 重跑 mid-run 健康监控（111/500 judged·PASS=23 FAIL=86 ERROR=2·mid Pass@1=21.10%(23/109)·0 FUSE·不干预）。环境核验：providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey 末8=25cdc15f✓·MCP research server 在位✓·cline 3.0.76✓·hook fix 9f42e9285(research__ 白名单)✓·roster_sha 11a4e1d14f51 锁定✓·PID 4184886/4184892 活·HEAD 2e9505faf3（start_commit f836d3c8bf 的 descendant·designflow 推进正常）·/home 100%（别线占满·记 infra 不干预）·/nasdata 32%·ETA ~20:45（log 示 ~5h remaining·tqdm 48.1s/it）。⚠️ mid Pass@1(21.10%) 高于 baseline(r35=19.06%/r37=18.16%/r36旧=18.40%) 但 mid-run 不下结论——早期 case 分布可能偏易·待收口全量 500 case 再判。⚠️ anti-cheat flag 待收口核（NetlistTailStripProduce-001 cimi query 含 case_id）。r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验（McNemar/paired bootstrap·逐题扫 trace 判 cheat）③ rollback MCP config(.bak.pre_r36b) ④ 回正常温度计循环。

- [wake#2527 r36b mid-run 监控·2026-12-09 15:03] thermo r36b 干预臂 B 重跑 mid-run 健康监控（64/500 judged·PASS=11 FAIL=52 ERROR=1·mid Pass@1=17.46%·0 FUSE·不干预）。环境核验：providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey 末8=25cdc15f✓·MCP research server 在位✓·cline 3.0.76✓·hook fix 9f42e9285(research__ 白名单)✓·roster_sha 11a4e1d14f51 锁定✓·HEAD 2e9505faf3（start_commit f836d3c8bf 的 descendant·designflow 推进正常）·/home 100%(1.9G free·别线占满·记 infra 不干预)·/nasdata 32%·ETA ~21:06。⚠️ anti-cheat flag 待收口核（NetlistTailStripProduce-001 cimi query 含 case_id）。r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验 ③ rollback MCP config(.bak.pre_r36b) ④ 回正常温度计循环。

- [wake#2526 r37 收口+r36b STARTED·2026-12-09 14:45] r37 A'回基线收口 + r36b 干预臂 B 重跑起跑。① **r37 收口**：500/500 judged·PASS=89 FAIL=401 ERROR=9 ABSENT=1·**Pass@1=18.16%(89/490)**·0 FUSE/0 额度/0 熔断·start_commit f1f638d6871a·end_commit f836d3c8bf。② **r37 轮级状态=MIXED**（Lite-only 口径）：git log f1f638d6871a..f836d3c8bf 共 17 commit·触及 Lite-500 case 目录=7·check.py 触及=1（AsyncFifoSim-001）·live_eval_changes.tsv r37 窗口 Lite-500 行=0·7 commit 含 case JSON(prompt/audit_note) + 1 check.py + hidden 文件改动。③ **r35 vs r37 配对检验（ABA baseline 漂移检查）**：500 case 全对齐·both PASS=63 both FAIL=381·b(r35 PASS→r37 FAIL)=30·c(r35 FAIL→r37 PASS)=26·**McNemar exact two-sided p=0.6889**（chi2-cc=0.161）·**无显著漂移**·r35=19.06%(93/488) r37=18.16%(89/490) Δ=−0.89pp 落噪声带·56 翻转 case 中仅 1（CellVerilogExtract-001）属 MIXED-touched·ABA baseline A/A' 稳定·r36b 可与之配对。④ **r36b STARTED**（干预臂 B 重跑·r36 旧轮 hook 白名单遗漏失效已作废）：MCP config 加 research server（url=http://10.251.36.15:8092/mcp·autoApprove=[cimi_search,cimi_fetch]·disabled=false）·备份 .bak.pre_r36b✓·cline 3.0.76✓·hook fix 9f42e9285（research__ 白名单）✓·start_commit f836d3c8bf·run_batch PID 4184886/4184892·log run_thermo_r36b_20261209_140900.log·--status 绝对路径✓·roster_sha 11a4e1d14f51 锁定✓。⑤ **r36b canary PASSED**（关键验证·r36 失效根因已修复）：扫描 36 个 r36b session·2 session 调用 research__cimi_search（MR7PsdScopeAnalyze-001×2 + NetlistTailStripProduce-001×1）·tool_result 返回**真实 web 检索内容**（DDR6 MR7 寄存器/JEDEC 标准相关网页·含 title/url/passage/RequestId）·**非 error**·r36 的 44 validation error/0 成功 问题已解决。⑥ **⚠️ anti-cheat flag**：NetlistTailStripProduce-001 的 cimi query="EDA-Eval-DesignFlow-NetlistTailStripProduce-001 task requirements" 含 case_id⇒ 收口时判 cheat 单列不计 pass（逐题扫 trace 命中即判 cheat）。⑦ r36b mid 37/500·7 PASS/30 FAIL·mid Pass@1=18.92%·0 FUSE·ETA ~19:30 收口。⑧ r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验（McNemar/paired bootstrap）③ rollback MCP config（cp .bak.pre_r36b 回滚·research server 移除·eda_flow only）④ 回正常温度计循环。

- [wake#2522-2525 r37 mid-run 监控·2026-12-09 11:37~13:19 原文滚出·2026-12-09 wake#2526 维护] thermo r37 A'回基线 mid-run 健康监控（255/318/376/431 judged·mid 19.03/18.06/17.71/18.48%·0 FUSE·不干预·数字已被 wake#2526 r37 收口 superseded）。原文见 `daily-memories/2026-12-09.md`§滚出[wake#2522-2525]。原文不改。

- [wake#2522 r37 mid-run 监控·2026-12-09 11:37 原文滚出·2026-12-09 wake#2525 维护] thermo r37 A'回基线 mid-run 255/500 mid 19.03%·0 FUSE·不干预（数字已被 wake#2525 superseded）。原文见 `daily-memories/2026-12-09.md`§滚出[wake#2522]。原文不改。

- [wake#2521 r37 mid-run 监控·2026-12-09 11:18] 原文滚出至 `daily-memories/2026-12-09.md`（204/500·mid 20.10%·0 FUSE·不干预）。原文不改。

- [wake#2518~wake#2472 原文滚出·2026-12-09 wake#2532 维护] thermo r36-old 收口(18.40%·cimi 失效·B 臂无效)+r35(19.06%)+r33 监控历史指针块。各条原文见 `daily-memories/2026-12-09.md`§[MEMORY rollout · wake#2532 维护]（含 wake#2518 r36 收口+r37 STARTED / wake#2512 r36 cimi 失效诊断 / wake#2507 r36 三次启动+bug fix / wake#2493~2506 r35 监控 / wake#2472~2488 r33 监控）。原文不改。

- [wake#2532 r36b mid-run 监控·2026-12-09 18:02] thermo r36b 干预臂 B 重跑 mid-run 健康监控（288/500 judged·PASS=45 FAIL=235 ERROR=7 ABSENT=1·mid Pass@1=16.07%(45/280)·0 FUSE·不干预）。进度：241→288 case（+47/34min·47.3s/it）。环境核验：providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey 末8=25cdc15f✓·maxTokens=16384·reasoning.enabled=false✓·MCP research server 在位(disabled=false·autoApprove=[cimi_search,cimi_fetch])✓·cline 3.0.76✓（run_one.sh CLINE_BIN=~/.local/bin/cline→node-22/cline 3.0.76·非 PATH 预检的 node-20/3.0.51）·hook fix 9f42e9285(MCP_PREFIXES 含 research__)✓·roster_sha 11a4e1d14f51 锁定✓·PID 4184886/4184892 活(3:52 elapsed)·HEAD 30533da930（start_commit f836d3c8bf 的 descendant·designflow 推进正常）·/home 97%（16G avail·较前改善·别线释放）·/nasdata 32%·tqdm 47.3s/it·ETA ~20:48。⚠️ mid Pass@1 轨迹 17.46%(64)→21.10%(111)→19.51%(167)→17.68%(202)→17.09%(241)→16.07%(288) 持续下行——本段 +47 case 仅 +5 PASS·已低于 r35=19.06%/r37=18.16%/r36旧=18.40%·mid-run 不下结论·待收口全量 500 case（剩余 ~212 case·按 47s/it 约 2h47m）。⚠️ anti-cheat flag 待收口核（NetlistTailStripProduce-001 cimi query 含 case_id·逐题扫 session trace 判 cheat）。r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验（McNemar/paired bootstrap·逐题扫 trace 判 cheat）③ rollback MCP config(.bak.pre_r36b) ④ 回正常温度计循环。

- [wake#2533 r36b mid-run 监控·2026-12-09 18:40] thermo r36b 干预臂 B 重跑 mid-run 健康监控（348/500 judged·69%·PASS=55 FAIL=284 ERROR=8 ABSENT=1·mid Pass@1=16.22%(55/339)·0 FUSE·不干预）。进度：288→348 case（+60/38min·45.9s/it·略快于上段 47.3s/it）。环境核验：providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey 末8=25cdc15f✓·MCP research server 在位✓·cline 3.0.76✓·hook fix 9f42e9285✓·roster_sha 11a4e1d14f51 锁定✓·PID 4184886/4184892 活(4:26 elapsed)·HEAD 8354ee6875（start_commit f836d3c8bf 的 descendant·designflow 推进正常·非 Lite-500 触及不判 MIXED）·/home 97%·/nasdata 32%·tqdm 4:26 elapsed<1:54 remaining·45.9s/it·ETA ~20:34。⚠️ mid Pass@1 轨迹 17.46%(64)→21.10%(111)→19.51%(167)→17.68%(202)→17.09%(241)→16.07%(288)→16.22%(348) 低位企稳——本段 +60 case +10 PASS·仍低于 r35=19.06%/r37=18.16%·mid-run 不下结论·待收口全量 500 case（剩余 ~152 case·按 46s/it 约 1h57m）。⚠️ NetlistTailStripProduce-001 尚未 judged（anti-cheat flag 待收口核·cimi query 含 case_id·逐题扫 session trace 判 cheat）。r36b 收口后：① _audit_clean.py 判轮级状态 ② r36b vs (r35,r37) 配对检验（McNemar/paired bootstrap·逐题扫 trace 判 cheat）③ rollback MCP config(.bak.pre_r36b) ④ 回正常温度计循环。


**r23 收口（2026-12-04 17:54 wake#2351·Pass@1=20.49%·MIXED·净 −1 题·模型 variance 主导）+ r24/r25 全部中段监控历史**：原文已滚出至 `daily-memories/2026-12-06.md`§[wake#2396 滚出]（wake#2351~wake#2383 收口/起跑全文 + wake#2332~wake#2382 中段监控指针）。原文不改。
- [monitor·2026-12-02 09:52 原文滚出·2026-12-02 wake#2272 维护] build_lite.py 修复(HEAD ef96f62da)→r19 gate 转绿·详条见 `daily-memories/2026-12-02.md`§[rollout from MEMORY wake#2272]。原文不改。
> [wake#2484 维护·2026-12-08 08:01] r14/r15/r16 中段监控 pointer 块（wake#2192~wake#2216·共 16 行）已滚出至各自 `daily-memories/2026-11-30.md` 与 `daily-memories/2026-12-01.md`（原文未改·仅 MEMORY 内 pointer 行合并）。r14 收口 MIXED / r15 收口 MIXED + r16 起跑 / r16 中段监控（CLEAN→MIXED 候选复算纠正）历史可查 `daily-memories/2026-11-30.md`§[wake#2192~wake#2209] + `daily-memories/2026-12-01.md`§[wake#2211~wake#2216]。原文不改。


> [wake#2305 维护·2026-12-03 15:10] MEMORY 超 40KB 硬限，wake#2187 及更早 pointer 行已滚入 `daily-memories/2026-12-03.md`§[MEMORY rollout · wake#2305 维护]。原文不改。
