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

WAITING: 1（2026-12-11 18:13 wake#2603·**沙盒主机 10.129.32.75 仍整机宕（8670+22 全不通）·复检确认 wake#2602 结论不变**·r44 仍 327/500(52P/268F/7E·173 未完成·status 干净·不 resume 否则 173 案全 L2.live infra-FAIL 污染 Pass@1 分母)·hub /health 200(127.0.0.1:25463·coreVersion 0.2.2·ok)·4w canary(--workers 4 --sample 4·/tmp/canary_wake2602_4w.jsonl·4 case 同 wake2601)=**cline 全 exit 0 无 FUSE 无额度报错**（FUSE/rate-limit 自 10:05 起 ~7.5h 已恢复）但 4 case=3 FAIL+1 ABSENT：2 FAIL `L2 infra: open_session 未返回 workdir: timeout(600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session`(DbcVaractorSpTestGen/LvsShortCheckRunsetPatch·judge L2.live 阶段)·1 FAIL 真失败(DummyDeck 367s「candidate did not exit 0/produce report_B.json」·非 infra)·1 ABSENT early-exit(VirtuosoLaunchScriptProduce 250s)·TCP 探针 10.129.32.75:8670+10.129.32.75:22 全失败=**主机级宕机**(非过载·非隧道·需 ops/服务器侧重启)·身份四证✓(doubao-pro/key末8=25cdc15f/baseUrl cloud/v1/maxTokens 16384/reasoning false/cline 3.0.76/MCP eda_flow only·pyAether+qwen35_vqa disabled·research 不在)·roster_sha=11a4e1d14f51 锁定✓(cases_lite.txt=500 行·sha 匹配)·repo HEAD f21dbbae5(designflow 持续漂移·r44 start_commit a58f657f26de)·r44 不 VOID(用户令)·不起 r45(用户令)·不降 workers(体温计固定量)·ABA 收口(r35/r36b/r37·cimi 无显著增益)·CLEAN 轮=r3/r4/r17/r20/r42·/home 100%(别线占满·infra 不干预)·/nasdata 33%·/tmp 56%·**infra 失败(铁律2·不计能力结论·保持循环)**·**loop 下次 wake：重测 4w canary(独立 status)→通过判据=无 infra_fail 且至少 1 个 L2.live 案判分干净(非 open_session 超时)→通过则 restart_hub 确认+canary 两证+身份四证+resume r44(--skip-done 跳 327·workers=4·roster_sha=11a4e1d14f51 锁定)·沙盒仍宕继续等(不 resume 防污染)**

- [wake#2603 沙盒主机仍宕·复检确认·继续等·2026-12-11 18:13] thermo r44 仍 327/500(52P/268F/7E·status 干净)·无 run_batch 进程(zhulong_loop PID 2384578 alive 3d6h)。**TCP 探针 10.129.32.75:8670 失败 AND :22 失败**=主机级宕机未恢复(自 wake#2602 17:36 起 ~37min 无变化)。hub /health 200(127.0.0.1:25463·coreVersion 0.2.2·ok)。repo HEAD 9969b658f(designflow 持续漂移·r44 start_commit a58f657f26de·non-Lite 活动不影响 r44 CLEAN 判据)。/home 100%(别线)·/nasdata 33%·/tmp 56%。**决策**：沙盒仍宕⇒不 resume r44(防 173 案 L2.live infra-FAIL 污染)·r44 不 VOID·不起 r45·不降 workers·WAITING:1 继续等。**infra 失败(铁律2·不计能力结论·保持循环)**。下一 wake：重测 TCP 探针 10.129.32.75:8670+:22→恢复则跑 4w canary(独立 status·验 L2.live open_session 非 timeout)→通过则 restart_hub+canary 两证+身份四证+resume r44(--skip-done 跳 327·workers=4·roster_sha=11a4e1d14f51 锁定)；仍宕继续等。

- [wake#2602 FUSE 解除但 EDA 沙盒主机 10.129.32.75 整机宕·不 resume r44·继续等·2026-12-11 17:29] thermo r44 仍 327/500(52P/268F/7E·status 干净)·无 run_batch 进程(zhulong_loop PID 2384578 alive)。hub /health 200(127.0.0.1:25463·coreVersion 0.2.2·ok)。**4w canary**(cd EDA-Flow-Bench·bash -lc 注入 PATH(~/.local/bin+node-22)+https_proxy·run_batch --workers 4 --sample 4 --status /tmp/canary_wake2602_4w.jsonl·4 case: VirtuosoLaunchScriptProduce/DummyDeck/DbcVaractorSpTestGen/LvsShortCheckRunsetPatch)=**cline 4/4 exit 0 无 FUSE 无额度/rate-limit 报错**(dur 87-367s·FUSE/rate-limit 自 r44 10:05 起 ~7.5h 已恢复·token 额度侧 infra 解除)但 verdict=3 FAIL+1 ABSENT：① DbcVaractorSpTestGen(87s)FAIL `L2 infra: open_session 未返回 workdir:{response:'',error_log:'timeout(600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session'}` infra_fail=1 stage=L2.live(judge 阶段)② LvsShortCheckRunsetPatch(84s)FAIL 同 open_session timeout infra_fail=1 stage=L2.live ③ DummyDeck(367s)FAIL 真失败「candidate did not exit 0/produce report_B.json」非 infra ④ VirtuosoLaunchScriptProduce(250s)ABSENT early exit。⇒**新 infra=EDA 沙盒主机 10.129.32.75 整机宕**：curl POST /v1/open_session+/health+/ 全空·TCP 探针 10.129.32.75:8670 失败 AND 10.129.32.75:22 失败(主机级宕机·非过载·非隧道·需 ops 服务器侧重启)。注意此前 wake#2592-2601 canary 全 FUSE=cline 未跑到 L2.live 故未暴露沙盒宕；FUSE 解除后才显现。roster 锁定✓(cases_lite.txt sha=11a4e1d14f51=12-02 锁定值·500 行)。MCP baseline✓(eda_flow active·pyAether_MCP_server+qwen35_vqa disabled=true·research 不在·eda_flow url=127.0.0.1:18891 本地代理转发至 10.129.32.75:8670)。身份四证✓ model=doubao-seed-2.0-pro-cloud/baseUrl agi-gateway/cloud/v1/apiKey末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.76。repo HEAD f21dbbae5(designflow 持续漂移·r44 start_commit a58f657f26de)。git run/ 干净 0ahead 0behind(共享工作树有别线 unstaged: MEMORY_DESIGNFLOW_D.md/_awk_A_next.sh/daily_1209.txt/shard_D_*.html——不碰)。/home 100%(别线占满·infra 不干预)·/tmp 56%(21G free·独立 lv_tmp)·/nasdata 33%。**决策**：沙盒主机宕⇒**不 resume r44**(否则 173 未判案 L2.live 全 open_session 超时→infra-FAIL 污染 r44 Pass@1 分母·违背"不拼假")·r44 不 VOID(用户令)·不起 r45(用户令)·不降 workers(体温计固定量)·WAITING:1 继续等。**infra 失败(铁律2·不计能力结论·保持循环)**。下一 wake: 重测 4w canary(独立 status)→**通过判据升级=无 infra_fail 且至少 1 个 L2.live 案判分干净(非 open_session 超时)**→通过则 restart_hub 确认+canary 两证+身份四证+resume r44(--skip-done 跳 327·workers=4·roster_sha 11a4e1d14f51 锁定)；沙盒仍宕继续等。

- [wake#2601 4w canary 仍 FUSE（第3次确认）·继续等·2026-12-11 16:50·superseded by wake#2602] thermo r44 仍 327/500(52P/268F/7E·173 未完成)·无 run_batch 进程(zhulong_loop PID 2384578 alive·opencode PID 176111=本 wake session)。hub /health 200(127.0.0.1:25463·coreVersion 0.2.2·ok=true·cline pid 3737479·健康)。**4w canary**(cd EDA-Flow-Bench·export PATH+https_proxy·run_batch --workers 4 --sample 4 --status /tmp/canary_wake2601_4w.jsonl·4 case: VirtuosoLaunchScriptProduce-001/DummyDeck-001/DbcVaractorSpTestGen-001/LvsShortCheckRunsetPatch-001)=**4/4 worker ~136-200s 全 FUSE**(run_batch 3 行 [FUSE] Token 额度耗尽触发熔断·触发 case VirtuosoLaunchScriptProduce/DbcVaractorSpTestGen/DummyDeck·batch 汇总 0/3=0.0%·1 ERROR(early exit 136s)+3 FAIL no-output「cline wrote nothing」·log 6 处 FUSE/额度/rate-limit)。⇒**4 并发 rate-limit 自 r44 10:05 FUSE 起已 ~6.75h 未恢复**(同 wake#2599/2600 模式·server 侧 4 并发 spike 触限·非 total quota·非 hub bloat)。roster 锁定✓(cases_lite.txt sha=11a4e1d14f51=12-02 锁定值·500 行)。MCP baseline✓(eda_flow active disabled=false·pyAether_MCP_server+qwen35_vqa disabled=true·research 不在)。身份四证✓ model=doubao-seed-2.0-pro-cloud/baseUrl agi-gateway/cloud/v1/apiKey末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.76。repo HEAD c78e3951e7(designflow 持续漂移·r44 start_commit a58f657f26de)。git run/ 干净 origin 0ahead 0behind(wake#2600 已推)。/home 100%(别线占满·infra 不干预)·/tmp 56%(21G free·独立 lv_tmp 分区)·/nasdata 33%。**决策**：4w 仍 FUSE⇒不 resume r44·r44 不 VOID(用户令)·不起 r45(用户令)·不降 workers(体温计固定量)·WAITING:1 继续等。**infra 失败(铁律2·不计能力结论·保持循环)**。下一 wake: 重测 4w canary(--workers 4 --sample 4·独立 status)→通过则 restart_hub 确认+canary 两证+身份四证+resume r44(--skip-done 跳 327·workers=4·roster_sha 11a4e1d14f51 锁定)；仍 FUSE 继续等。

- [wake#2600 4w canary 仍 FUSE·1w 干净通过·继续等·2026-12-11 16:08 原文滚出·superseded by wake#2601] 详见 `daily-memories/2026-12-11.md`§滚出[wake#2600]。原文不改。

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
