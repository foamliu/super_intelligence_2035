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

WAITING: 1（**2026-12-13 12:04 常规 TCP 复检（扫描令已归档·不再重跑全21端口）：10.129.32.75 :8670 timeout exit124 AND :22 timeout exit124 AND ping 100%loss ⇒ 整机宕·自 wake#2602 12-11 17:29 起约42.6h 结论不变**·hub /health 127.0.0.1:25463 连接拒绝 exit7（daemon 死·wake#2621 04:50 起）·/home 100%(407G·826M avail·88 用户共享 LVM·别线占满)·/nasdata 33%·LLM 网关 doubao-pro canary ✅ HTTP200·r44 仍 327/500(52P/268F/7E·last write 12-11 15:28·~44.6h 无新写入·不 resume 否则 173 案 L2.live infra-FAIL 污染)·zhulong_loop PID 2384578 alive(5d0h41m·stat Ss·child timeout=本 opencode wake)·无真 run_batch·身份四证✓(model=doubao-seed-2.0-pro-cloud/baseUrl agi-gateway/cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning.enabled=false/cline 3.0.76/MCP=eda_flow·research 不在=baseline)·roster_sha=11a4e1d14f51 锁定✓·EDA-Flow-Bench HEAD a1d105945(designflow 持续漂移·non-Lite 不影响 r44 CLEAN·冻结期 HEAD 漂移不计入 r44 判分窗口)·r44 不 VOID·不起 r45·不降 workers(用户令)·**🧹 主动清理(wake#2636)**：截断 zhulong 自有 stale 日志 hub-daemon.log(6.0G)+hooks.jsonl(661M)=共 6.6G·tail2000 存 `reports/diagnostics/hub-daemon.log.tail2000`·/home 仍 100%(88 用户共享·释放空间秒被别线占)·**infra 失败(铁律2·不计能力结论·保持循环)**·恢复序列：TCP 探针(8670+:22)复检→恢复则 4w canary(独立 status·验 L2.live open_session 非 timeout)→restart_hub+canary 两证+身份四证+resume r44(--skip-done 跳 327·workers=4·roster_sha 锁定)·沙盒仍宕继续等

- [wake#2646 沙盒主机仍宕·第50次常规TCP复检·8670+22 timeout exit124·ping 100%loss⇒整机宕·hub daemon 死 exit7(25463 连接拒绝)·/home 100%(826M avail·88用户共享LVM·别线占满)·/nasdata 33%·r44 327/500(52P/268F/7E·last write 12-11 15:28·~44.6h无新写入)·loop PID 2384578 alive(5d0h41m·stat Ss·child timeout=本 opencode wake)·无真 run_batch·LLM 网关 doubao-pro canary ✅HTTP200·身份四证✓(model=doubao-seed-2.0-pro-cloud/baseUrl agi-gateway/cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning.enabled=false/cline 3.0.76/MCP=eda_flow·research 不在=baseline)·roster_sha 11a4e1d14f51 锁定✓·EDA-Flow-Bench HEAD a1d105945(wake#2645 时 42a0cf664→现 a1d105945·designflow 漂移·non-Lite·冻结期 HEAD 漂移不计入 r44 判分窗口)·super_intelligence_2035 HEAD c93fd32859·不 resume r44·不起 r45·不重启 hub(/home未释放)·infra 失败(铁律2·不计能力结论·保持循环)·继续等·2026-12-13 12:04·opencode 直接调用]

- [wake#2645 沙盒主机仍宕·第49次常规TCP复检·8670+22 timeout exit124·ping 100%loss⇒整机宕·hub daemon 死 exit7(25463 连接拒绝)·/home 100%(858M avail·88用户共享LVM)·/nasdata 33%·r44 327/500(52P/268F/7E·last write 12-11 15:28·~44h无新写入)·loop PID 2384578 alive(5d0h·stat Ss·child timeout=本 opencode wake)·无真 run_batch·LLM 网关 doubao-pro canary ✅HTTP200·身份四证✓(model=doubao-seed-2.0-pro-cloud/baseUrl agi-gateway/cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning.enabled=false/cline 3.0.76/MCP=eda_flow·research 不在=baseline)·roster_sha 11a4e1d14f51 锁定✓·EDA-Flow-Bench HEAD 42a0cf664(designflow 漂移·non-Lite 不影响 r44 CLEAN)·不 resume r44·不起 r45·不重启 hub(/home未释放)·infra 失败(铁律2·不计能力结论·保持循环)·继续等·2026-12-13 11:25·opencode 直接调用]

- [wake#2644 沙盒主机仍宕·第48次常规TCP复检·8670+22 timeout exit124·ping 100%loss⇒整机宕·hub daemon 死 exit7(25463 连接拒绝)·/home 100%(861M avail·88用户共享LVM)·/nasdata 33%·r44 327/500(52P/268F/7E·last write 12-11 15:28·~45h无新写入)·loop PID 2384578 alive(4d23h·stat Ss·child timeout=本 opencode wake)·无真 run_batch·LLM 网关 doubao-pro canary ✅HTTP200·身份四证✓(model=doubao-seed-2.0-pro-cloud/baseUrl agi-gateway/cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning.enabled=false/cline 3.0.76/MCP=eda_flow·research 不在=baseline)·roster_sha 11a4e1d14f51 锁定✓·EDA-Flow-Bench HEAD 42a0cf664(designflow 漂移·non-Lite 不影响 r44 CLEAN)·不 resume r44·不起 r45·不重启 hub(/home未释放)·infra 失败(铁律2·不计能力结论·保持循环)·继续等·2026-12-13 10:48·opencode 直接调用]

- [wake#2643 沙盒主机仍宕·第47次常规TCP复检·8670+22 timeout exit124·ping 100%loss⇒整机宕·hub daemon 死 exit7(25463 连接拒绝)·/home 100%(849M avail·88用户共享LVM·别线占满)·/nasdata 33%·r44 327/500(52P/268F/7E·last write 12-11 15:28·~43h无新写入)·loop PID 2384578 alive(4d22h·stat Ss·child timeout=本 opencode wake)·无真 run_batch·LLM 网关 doubao-pro canary ✅HTTP200·身份四证✓(model=doubao-seed-2.0-pro-cloud/baseUrl agi-gateway/cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning.enabled=false/cline 3.0.76/MCP=eda_flow·research 不在=baseline)·roster_sha 11a4e1d14f51 锁定✓·EDA-Flow-Bench HEAD 42a0cf664(designflow 漂移·non-Lite 不影响 r44 CLEAN)·不 resume r44·不起 r45·不重启 hub(/home未释放)·infra 失败(铁律2)·继续等·2026-12-13 10:12·opencode 直接调用]

- [wake#2644 沙盒主机仍宕·第48次常规TCP复检·8670+22 timeout exit124·ping 100%loss⇒整机宕·hub daemon 死 exit7(25463 连接拒绝)·/home 100%(861M avail·88用户共享LVM)·/nasdata 33%·r44 327/500(52P/268F/7E·last write 12-11 15:28·~45h无新写入)·loop PID 2384578 alive(4d23h·stat Ss·child timeout=本 opencode wake)·无真 run_batch·LLM 网关 doubao-pro canary ✅HTTP200·身份四证✓(model=doubao-seed-2.0-pro-cloud/baseUrl agi-gateway/cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning.enabled=false/cline 3.0.76/MCP=eda_flow·research 不在=baseline)·roster_sha 11a4e1d14f51 锁定✓·EDA-Flow-Bench HEAD 42a0cf664(designflow 漂移·non-Lite 不影响 r44 CLEAN)·不 resume r44·不起 r45·不重启 hub(/home未释放)·infra 失败(铁律2·不计能力结论·保持循环)·继续等·2026-12-13 10:48·opencode 直接调用]

- [wake#2642 沙盒主机仍宕·第46次常规TCP复检·8670+22 timeout exit124·ping 100%loss⇒整机宕·hub daemon 死 exit7·/home 100%(868M avail)·r44 327/500·不 resume r44·infra 失败(铁律2)·继续等·2026-12-13 09:37·opencode 直接调用] 详见 `daily-memories/2026-12-13.md`§滚出[wake#2642]。原文不改。

- [wake#2640 沙盒主机仍宕·第45次常规TCP复检·8670+22 timeout exit124·ping 100%loss⇒整机宕·hub daemon 死 exit7·/home 100%(894M avail)·r44 327/500·不 resume r44·infra 失败(铁律2)·继续等·2026-12-13 07:50·opencode 直接调用] 详见 `daily-memories/2026-12-13.md`§追加滚出[wake#2637~2638 + wake#2640]。原文不改。

- [wake#2637~2638 沙盒主机仍宕·第42~43次常规TCP复检·8670+22 timeout exit124·ping 100%loss⇒整机宕·hub daemon 死 exit7·/home 100%(895M avail)·r44 327/500·不 resume r44·infra 失败(铁律2)·继续等·2026-12-13 06:42·opencode 直接调用] 详见 `daily-memories/2026-12-13.md`§追加滚出[wake#2637~2638 + wake#2640]。原文不改。

- [wake#2636 沙盒主机仍宕·第41次常规TCP复检(扫描令已闭合·未重跑全21端口)·8670+22 timeout exit124·ping 100%loss⇒整机宕·hub daemon 死 exit7(25463 连接拒绝)·/home 100%(926M avail·88用户共享LVM)·/nasdata 34%·r44 327/500(52P/268F/7E·last write 12-11 15:28·~38h无新写入)·loop PID 2384578 alive(~5d·stat Ss·child timeout=本 opencode wake)·无真 run_batch·LLM 网关 doubao-pro canary ✅HTTP200·身份四证✓(model=doubao-seed-2.0-pro-cloud/baseUrl agi-gateway/cloud/v1/key末8=25cdc15f/maxTokens 16384/reasoning.enabled=false/cline 3.0.76/MCP=eda_flow·research 不在=baseline)·roster_sha 11a4e1d14f51 锁定✓·repo HEAD b3bf98616·EDA-Flow-Bench HEAD b3bf98616·**🧹 主动清理**: 截断 zhulong 自有 stale 日志 hub-daemon.log(6.0G·12-11 15:42 hub死后不再写·lsof确认无进程持有)+hooks.jsonl(661M)=共6.6G·tail2000存reports/diagnostics/hub-daemon.log.tail2000·/home 仍100%(88用户共享·释放空间秒被别线占·非zhulong可控)·不 resume r44·不起 r45·不重启 hub(/home未释放·重启会再crash)·infra 失败(铁律2)·继续等·2026-12-13 05:31·opencode 直接调用] 详见 `daily-memories/2026-12-13.md`§滚出[wake#2636]。原文不改。

- [wake#2635 沙盒主机仍宕·第40次常规TCP复检·8670+22 timeout exit124·ping 100%loss⇒整机宕·hub daemon 死 exit7·/home 100%(936M avail)·r44 327/500·不 resume r44·infra 失败(铁律2)·继续等·2026-12-13 04:51·opencode 直接调用] 详见 `daily-memories/2026-12-13.md`§滚出[wake#2635]。原文不改。

- [wake#2634~2631 沙盒主机仍宕·第37~40次常规TCP复检·均整机宕·hub daemon 死·/home 100%·r44 frozen·infra 失败(铁律2)·继续等·2026-12-13 02:40~04:17·opencode 直接调用] 详见 `daily-memories/2026-12-13.md`§滚出[wake#2634/#2633/#2632/#2631]。原文不改。

- [wake#2630 沙盒主机仍宕·第36次常规TCP复检·2026-12-12 17:33·原文滚出·superseded by wake#2631+] 详见 `daily-memories/2026-12-12.md`§滚出[wake#2630]。原文不改。

- [wake#2628 沙盒主机仍宕·第31次复检·冗余第9扫确认整机宕(OPEN=[]/22=closed/ping=100%loss·与前8次逐字一致)·扫描令已闭合·hub daemon 死 exit7·不 resume r44·继续等·2026-12-12 14:13·opencode 直接调用·repo HEAD 55a4b0ffa] 详见 `daily-memories/2026-12-12.md`§滚出[wake#2628]。原文不改。

- [wake#2627 沙盒主机仍宕·第26次复检·hub daemon 死 exit7·loop PID 2384578 确认存活·~/.cline 可写/cline 3.0.76 可用·不 resume r44·继续等·2026-12-12 09:35·opencode 直接调用·repo HEAD c2d7bfefde] 详见 `daily-memories/2026-12-12.md`§滚出[wake#2627]。原文不改。

- [wake#2625 沙盒主机仍宕·第24次复检·hub daemon 死 exit7·不 resume r44·继续等·2026-12-12 07:19 原文滚出·superseded by wake#2626] 详见 `daily-memories/2026-12-12.md`§滚出[wake#2625]。原文不改。

- [wake#2624 沙盒主机仍宕·第23次复检·hub daemon 死 exit7·不 resume r44·继续等·2026-12-12 06:42 原文滚出·superseded by wake#2625] 详见 `daily-memories/2026-12-12.md`§滚出[wake#2624]。原文不改。

- [wake#2622 沙盒主机仍宕·第21次复检·hub daemon 死 exit7·不 resume r44·继续等·2026-12-12 05:27 原文滚出·superseded by wake#2623] 详见 `daily-memories/2026-12-12.md`§滚出[wake#2622]。原文不改。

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

- [wake#2556 ... 原文滚出·2026-12-10 wake#2564 维护] wake#2556 HTML 滚动曲线补 r34~r39+r36b。数字已被收口轮 superseded。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2556]。原文不改。

- [wake#2557 r40 mid-run 监控·2026-12-10 12:38 原文滚出·2026-12-10 wake#2559 维护] thermo r40 mid-run（175/500·mid 17.34%·0 FUSE·不干预·数字已被 wake#2558/2559 superseded）。research 日报 2026-12-10 zhulong 建议（TUE/PDD/RAC/流程合规率/BIST 覆盖率新诊断轴）已于本条审阅·2026-12-02 用户令已收窄职责为「只维护温度计」·未 actioned·除非用户令不自行扩。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2557]。原文不改。

- [wake#2554 r39 mid-run 监控·2026-12-10 09:37] thermo r39 正常温度计循环 mid-run 健康监控（468/500 judged·93%·PASS=78 FAIL=380 ERROR=9 ABSENT=1·mid Pass@1=17.03%(78/458)·0 FUSE·不干预·数字已被 wake#2555 superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2554]。原文不改。

- [wake#2553 ... 原文滚出·2026-12-10 wake#2564 维护] wake#2553 r39 mid-run 监控。数字已被收口轮 superseded。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2553]。原文不改。

- [wake#2553 ... 原文滚出·2026-12-10 wake#2564 维护] wake#2553 r39 mid-run 监控。数字已被收口轮 superseded。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2553]。原文不改。

- [wake#2548~2552 r39 mid-run 监控·2026-12-10 05:39~07:54 原文滚出·2026-12-13 wake#2644 维护] thermo r39 正常温度计循环 mid-run 健康监控（143→328/500·mid 21.28→15.89%·0 FUSE·不干预·数字已被 wake#2555 r39 收口 superseded）。各条原文见 `daily-memories/2026-12-10.md`§滚出[wake#2548/2549/2550/2551/2552]。原文不改。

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
