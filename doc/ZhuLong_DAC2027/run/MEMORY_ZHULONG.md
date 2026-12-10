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
> **当前 zhulong 职责**：r41 正常温度计循环跑中（doubao-pro baseline · setsid 起跑健康 · MCP=eda_flow only · start_commit 4f2d265cc）→ 持续循环直到用户令停。r40 已收口（16.70% / MIXED · 详见 `reports/thermo_feedback_r40.md`·r39 vs r40 McNemar p=0.883 无漂移）。ABA 三轮（r35/r36b/r37）已收口，cimi_search 干预无显著增益（详见 `reports/thermo_feedback_r36b.md`）。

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

WAITING: 1（2026-12-10 23:58 wake#2574 r42 mid-run·健康推进）·r42 进度 401/500 judged(72 PASS/320 FAIL/8 ERROR/1 ABSENT·mid Pass@1=72/392=18.4% decided=392·早期偏置勿解读·0 FUSE)·log/status 23:56 刚更新(3 worker 起跑 23:53/56/57·verdict 持续产出)·run_one.sh 进程存活·repo_commit 漂移(起跑 51b2a224e → 现在 2a83b4575·收口时 _audit_clean 判 Lite-500 判分文件是否实质变化 → CLEAN/MIXED)·/home 99%(别线占满·infra 不干预)·/nasdata 33%·ETA ~1:04h·ABA 收口(r35=19.06%/r36b=16.94%/r37=18.16%)·r40=16.70% MIXED·下一 wake: 查 r42 进度·若收口→_audit_clean 判轮级状态+产 thermo_feedback_r42.md+更新 HTML+立即起 r43

- [wake#2574 r42 mid-run 监控·2026-12-10 23:58] thermo r42 mid-run(401/500 judged 80%·72 PASS/320 FAIL/8 ERROR/1 ABSENT·0 FUSE·mid Pass@1=72/392=18.4% decided 早期偏置勿解读·ETA ~1:04h)·log/status 23:56 刚更新(run_one.sh 3 worker 起跑 23:53/56/57·verdict 持续产出·[401/500] 80% 4:21:11 elapsed)·log grep FUSE/额度/熔断=0·/home 99%(别线占满·infra 不干预)·/nasdata 33%·**repo_commit 漂移**: 起跑 51b2a224e → 现在 2a83b4575(r42 收口时需 _audit_clean 判 Lite-500 判分文件是否实质变化 → CLEAN/MIXED)·不干预·下一 wake 继续查进度·若收口→_audit_clean+thermo_feedback_r42.md+更新 HTML+起 r43。

- [wake#2573 r42 mid-run 监控·2026-12-10 23:27] thermo r42 mid-run(351/500 judged 70%·55 PASS/287 FAIL/8 ERROR/1 ABSENT·0 FUSE·mid Pass@1=55/342=16.1% decided 早期偏置勿解读·ETA ~1:37h)·log/status 23:26 刚更新(worker 355 起跑·verdict 持续产出)·hub /health=200 healthy coreVersion 0.0.51 connected·log grep FUSE/额度/熔断=0·/home 99%(别线占满·infra 不干预)·/nasdata 33%·**repo_commit 漂移**: 起跑 51b2a224e → 现在 555ad84022(r42 收口时需 _audit_clean 判 Lite-500 判分文件是否实质变化 → CLEAN/MIXED)·不干预·下一 wake 继续查进度·若收口→_audit_clean+thermo_feedback_r42.md+更新 HTML+起 r43。

- [wake#2572 r42 mid-run 监控·2026-12-10 22:55] thermo r42 mid-run(300/500 judged·49 PASS/244 FAIL/0 ERROR·0 FUSE·mid Pass@1=49/293=16.7% decided 早期偏置勿解读·ETA ~2:10h)·run_batch.sh PID 2124609 存活(4 workers 并发健康·log 22:54 刚更新·verdict 持续产出)·log grep FUSE/额度/熔断=0·/home 99%(别线占满·infra 不干预)·/nasdata 33%·**repo_commit 漂移**: 起跑 51b2a224e → 现在 2a83b4575(r42 收口时需 _audit_clean 判 Lite-500 判分文件是否实质变化 → CLEAN/MIXED)·不干预·下一 wake 继续查进度·若收口→_audit_clean+thermo_feedback_r42.md+更新 HTML+起 r43。

- [wake#2571 r42 mid-run 监控·2026-12-10 22:23] thermo r42 mid-run(246/500 judged·42 PASS/198 FAIL/6 ERROR·0 FUSE·mid Pass@1=42/240=17.5% decided 早期偏置勿解读·ETA ~2:50h)·run_one.sh PID 3503180 存活(NetlistWaiter-001 跑中)·log/status 22:22 刚更新·hub 通路正常(verdict 持续产出·worker 250 起跑)·log grep FUSE/额度/熔断=0·/home 99%(别线占满·infra 不干预)·/nasdata 33%·**repo_commit 漂移**: 起跑 51b2a224e → 现在 338422c66(r42 收口时需 _audit_clean 判 Lite-500 判分文件是否实质变化 → CLEAN/MIXED)·不干预·下一 wake 继续查进度·若收口→_audit_clean+thermo_feedback_r42.md+更新 HTML+起 r43。

- [wake#2570 r42 mid-run 监控·2026-12-10 21:52] thermo r42 mid-run(198/500 judged·38 PASS/157 FAIL·0 FUSE·mid Pass@1≈19.5% decided=195 早期偏置勿解读·ETA ~3:22h)·run_one.sh PID 3266800 存活·25 cline workers 并发健康·hub 通路正常(log 21:51 刚更新·verdict 持续产出)·log grep FUSE/额度/熔断=0·/home 99%(别线占满·infra 不干预)·/nasdata 33%·**repo_commit 漂移**: 起跑 51b2a224e → 现在 ef206e99f(r42 收口时需 _audit_clean 判 Lite-500 判分文件是否实质变化 → CLEAN/MIXED)·不干预·下一 wake 继续查进度·若收口→_audit_clean+thermo_feedback_r42.md+更新 HTML+起 r43。

- [wake#2569 r42 mid-run 监控·2026-12-10 21:17] thermo r42 mid-run(160/500 judged·33 PASS/124 FAIL/3 ERROR·0 FUSE·mid Pass@1=21.0% decided=157 早期偏置勿解读)·batch PID 2124609 存活·cline workers 85 并发健康·hub 通路正常·repo_commit 漂移(起跑 51b2a224e → 现在 ef206e99f)·/home 99%(别线占满·infra 不干预)·/nasdata 33%·下一 wake 继续查进度·若收口→_audit_clean+thermo_feedback_r42.md+更新 HTML+起 r43。

- [wake#2567 r42 mid-run 监控·2026-12-10 20:13] thermo r42 mid-run(54/500 judged·13 PASS/40 FAIL·0 FUSE·mid Pass@1=13/53=24.5% 早期偏置勿解读·ETA ~4:50h)·batch PID 2124493 存活(36min·RSS 3MB wrapper)·cline workers 85 并发健康·hub 通路正常(verdict 持续产出)·/home 99%(4.8G·别线占满·infra 不干预)·/nasdata 32%·**repo_commit 漂移**: 起跑 51b2a224e → 现在 8157c5345(r42 收口时需 _audit_clean 判 Lite-500 判分文件是否实质变化 → CLEAN/MIXED)·不干预·下一 wake 继续查进度·若收口→_audit_clean+thermo_feedback_r42.md+更新 HTML+起 r43。

- [wake#2566 r42 起跑(额度恢复)·2026-12-10 19:37] thermo r41 VOID(wake#2564·FUSE 额度耗尽)后复检额度。**单 case 真跑 canary**(`run_batch.sh --workers 1 --sample 1`)：case=EDA-Eval-DesignFlow-VirtuosoLaunchScriptProduce-001·cline_exit=0·dur=78s·verdict=ABSENT(reason=early exit)·**无 FUSE/无"额度已用完"**·infra_fail=0。对比 wake#2565 同 case FUSE canary(cline exit=1 dur=15s "额度已用完")⇒ **额度已恢复**(78s 真实执行 vs 15s 即时熔断)。**3-case canary**(`--workers 3 --sample 3`)进一步确认：1 PASS(DbcVaratorSpTestGen-001·125s·L1+L2.live all PASS)+1 FAIL(DummyDeck-001·141s·L1.semantic)+1 ABSENT(VirtuosoLaunchScriptProduce-001·82s·early exit)·全 cline_exit=0·0 FUSE·真实 verdict 产出⇒ pipeline 端到端正常。**canary 两证✅**：① hub /health=200 coreVersion 0.0.51 connected；② 单 case 真跑 verdict 非 no-output(PASS/FAIL 均出)。**身份四证✓**：model=doubao-seed-2.0-pro-cloud(providers.json + status jsonl 双核)/baseUrl agi-gateway/cloud/v1/apiKey末8=25cdc15f/maxTokens=16384+reasoning.enabled=false。**r42 起跑**：`setsid nohup bash start_r42.sh < /dev/null & disown`(PID 2124493·踩 r41 教训用 setsid 进新 session 防 opencode shell 销毁拆进程组)·`run_batch.sh --workers 4 --status /nasdata/.../eval/status_thermo_r42.jsonl`(absolute 路径·踩 r39 教训)·start_commit=51b2a224e·roster_sha=11a4e1d14f51 锁定✓·log=run_thermo_r42_20261210_193707.log·500 cases/workers 4/doubao-pro/thinking low/timeout 2400/eda_flow only。r42 起跑后 75s 复检：2/500 judged(1 PASS SvTbBugFix-001-v2/1 FAIL FinesimMatrixrunAgent-001)·0 FUSE·run_batch 进程存活·ETA ~5-6h。env✓ model=doubao-seed-2.0-pro-cloud/cline 3.0.76/MCP baseline(eda_flow only·r36b 后 research server 已回滚)/roster_sha 11a4e1d14f51 锁定/EDA-Flow-Bench HEAD 51b2a224e。/home 99%(别线占满·infra 不干预)·/nasdata 33%。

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

- [wake#2552 r39 mid-run 监控·2026-12-10 07:54] thermo r39 正常温度计循环 mid-run 健康监控（328/500 judged·66%·PASS=51 FAIL=270 ERROR=7·mid Pass@1=15.89%(51/321)·0 FUSE·不干预）。进度：起跑 03:57 → 07:54 共 3h57m·328 case（43.4s/it）·ETA ~10:00（剩余 ~172 case·~2h05m）。环境核验：run_batch PID 2744848 活·4 worker 活（VirtuosoLaunchScriptProduce-001/XProbeHierGen-001/WvDiffManifestProduce-001/CalibreDrcRunsetConfigValidator-001）·status mtime=07:54 活·providers model=doubao-seed-2.0-pro-cloud✓·baseUrl agi-gateway/cloud/v1✓·apiKey末8=25cdc15f✓·maxTokens=16384·reasoning.enabled=false✓·MCP config baseline 态(research server 不在·eda_flow+pyAether_MCP_server+qwen35_vqa)✓·cline 3.0.76✓·roster_sha 11a4e1d14f51 锁定✓·start_commit 605f13aa1·HEAD 159014e09（designflow 推进正常·与 wake#2551 同 HEAD·本轮无新 designflow commit）·hub 活(port 25463·/health ok)·eda_flow :18891 活·/home 99%(5.8G avail·别线占满·记 infra 不干预)·/nasdata 32%。mid Pass@1 轨迹 21.28%(143)→19.66%(181)→18.39%(228)→17.10%(282)→15.89%(328) 持续回归·已落入 baseline 带（r35=19.06%/r37=18.16%/r38=18.70%）下沿·mid-run 不下结论·待收口全量 500 case 再判（收口通常回升·r38 mid 17% 收口 18.70%）。⚠️ MIXED 趋势不变（commit e5c767119 触及 Lite-500 case NetCellMap-001.json·收口终判以 _audit_clean.py 为准）。r39 收口后：① _audit_clean.py 判轮级状态（Lite-only 口径）② r39 vs r38 配对检验 ③ 产 thermo_feedback_r39.md ④ 更新 report_edafb_lite500_thermometer_zh.html 滚动曲线 ⑤ 立即起 r40 续跑（温度计不停·仅用户令停）。

- [wake#2547 r39 attempt-1 VOID + r39 重跑·2026-12-10 03:57 原文滚出·2026-12-10 wake#2557 维护] thermo r39 attempt-1（relative `--status` 路径 bug）判 VOID + 用 absolute `--status` 重跑（PID 2744848）。教训：`run_one.sh` step-3/4 `cd` 后不回 BENCH，relative `--status` 会碎片化写入各 judge dir，中央 status.jsonl 不存在 ⇒ 必须用 absolute `--status`（r38/r39重跑/r40 均已用 absolute）。数字已被 wake#2555 r39 收口 superseded。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2547]。原文不改。

- [wake#2546 r38 收口 + r39 起跑·2026-12-10 02:55 原文滚出·2026-12-10 wake#2557 维护] thermo r38 收口：500/500·**Pass@1=18.70%**(92P/400F/7E/1A)·MIXED（窗口 16 commit·6 触及 5 Lite-500 case：AutoCellFlow/CellVerilogExtract/DcLsfQueueMigrate/NetCellMap/NetlistCompareReport）·r37 vs r38 McNemar p=1.0000 无漂移·反馈 `reports/thermo_feedback_r38.md`。r39 attempt-1 起跑（PID 2306221）后因 relative `--status` bug VOID（见 wake#2547）·r39 重跑见 wake#2555 收口。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2546]。原文不改。

- r38 mid-run 心跳 wake#2541~2545 已滚出到 `daily-memories/2026-12-10.md`（原文不改）。r38 02:18 收口见下方 wake#2546 条。

- [wake#2538+2540 r38 mid-run 监控·2026-12-09 22:05~23:25 原文滚出·2026-12-10 wake#2553 维护] thermo r38 正常温度计循环 mid-run 健康监控（104/229 judged·mid 24.27/20.09%·0 FUSE·不干预·数字已被 wake#2546 r38 收口 superseded）。原文见 `daily-memories/2026-12-10.md`§滚出[wake#2538+2540]。原文不改。

- [wake#2536 r36b 收口+r38 STARTED·2026-12-09 20:36] thermo r36b 干预臂 B 重跑收口 + r38 正常温度计循环起跑。① **r36b 收口**：500/500 judged·PASS=83 FAIL=407 ERROR=9 ABSENT=1·**Pass@1=16.94%(83/490)** / cheat-excluded **17.18%(83/483)**·0 FUSE/0 额度/0 熔断·start_commit f836d3c8bf·end_commit 34b721f7e9·runtime ~6h。② **r36b 轮级状态=MIXED**（Lite-only 口径）：git log f836d3c8bf..34b721f7e9 共 20 commit·触及 Lite-500 case 目录=10（10 case：DlySigmaSweep/ClosureDeckBuilder/DeadLoopScan/DcUpfDiag/Lpddr5CovTermitFix/DCDirSwitch/CmlMp5SweepCurrentAnalysisQA/VlibDetConvert/AutoCellFlow/CellVerilogExtract）。③ **ABA 配对检验**（McNemar exact two-sided·cheat-excluded）：r35(19.06%) vs r36b(17.18%) n=481 b=32 c=23 χ²-cc=1.31 **p=0.28** · r37(18.16%) vs r36b(17.18%) n=483 b=25 c=19 χ²-cc=0.69 **p=0.45** · r35 vs r37 n=487 b=29 c=26 χ²-cc=0.11 **p=0.79**（baseline 无漂移·ABA 有效）。**结论：cimi_search 联网检索干预无显著增益**（r36b 略低 1~2pp 落噪声带·不解读为"联网有害"）。④ **反作弊**：扫 500 cline_session.jsonl·17 case 调 research__cimi_search（~50 次·0 cimi_fetch）·**7 case 判 CHEAT**（query 含 case_id/benchmark 前缀：NetlistTailStripProduce/LvsRepDiagnoseProduce/VlogLibTransSkillPkgProduce/TmPatternAutoGen/SchWireCorridorRouteProduce/WvSxSessionGenProduce/StdcellVariantSpecExtract·全 FAIL·排除不改 PASS 计数·仅缩分母 490→483）·其余 10 case 为合法 EDA 知识检索（DDR6 MR7/WaveView Tcl/pyAether/Calibre 等）。⑤ **r36b vs r35 翻转**：回归 33（PASS→nonPASS·含 NetlistFailCellPrune-001 新增 ERROR）·改善 23（nonPASS→PASS）·净 −10（部分翻转归因 MIXED 窗口判分变化·非全 cimi）。⑥ **MCP config rollback**：`cp .bak.pre_r36b` 回滚·research server 移除·当前=eda_flow+pyAether_MCP_server+qwen35_vqa（baseline 态）。⑦ **r38 STARTED**（正常温度计循环）：canary 两证✅（curl /cloud/v1/models 200 + BumpVddDistMarkProduce-001 verdict=FAIL 真判 dur=71s）·身份四证✅（model=doubao-seed-2.0-pro-cloud/baseUrl agi-gateway/cloud/v1/apiKey末8=25cdc15f/maxTokens 16384/reasoning false/cline 3.0.76）·run_batch PID 3711209·start_commit 099ec356bf·roster_sha 11a4e1d14f51 锁定✓·log run_thermo_r38_20261209_203542.log·--status 绝对路径✓·4 worker 活·首条 FinesimMatrixrunAgent-001 FAIL·ETA ~05:00。⑧ 反馈报告 `reports/thermo_feedback_r36b.md`（ABA 配对表+7 cheat 清单+33 回归+23 改善+分域通过率）。⑨ 分域通过率（shard 字段粗分·domain 待 designflow 回填）：A 18.8%/B 20.8%/C 19.9%/D 12.4%。环境：hub 活(PID 20041 :25494)·eda_flow :18891 活·/home 97%(13G avail·别线占满·记 infra 不干预)·/nasdata 32%。

- [wake#2533~2535 r36b mid-run 监控·2026-12-09 18:40~19:50 原文滚出·2026-12-09 wake#2536 维护] thermo r36b 干预臂 B 重跑 mid-run 健康监控（348/459/459 judged·mid 16.22/17.15/17.15%·0 FUSE·不干预·数字已被 wake#2536 r36b 收口 superseded）。原文见 `daily-memories/2026-12-09.md`§滚出[wake#2533~2535]。原文不改。

- [wake#2527-2531 r36b mid-run 监控·2026-12-09 15:03~17:28 原文滚出·2026-12-10 wake#2553 维护] thermo r36b 干预臂 B 重跑 mid-run 健康监控（64/111/167/202/241 judged·mid 17.46/21.10/19.51/17.68/17.09%·0 FUSE·不干预·数字已被 wake#2536 r36b 收口 superseded）。原文见 `daily-memories/2026-12-09.md`§滚出[wake#2527-2531]。原文不改。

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

- [wake#2554 r39 mid-run 监控·2026-12-10 09:10] thermo r39 正常温度计轮 mid-run 健康监控（423/500 judged·84%·PASS=71 FAIL=343 ERROR=9·mid Pass@1=17.14%(71/414)·0 FUSE·不干预）。环境核验：model=doubao-seed-2.0-pro-cloud✓·MCP=eda_flow only(research server 已回滚)✓·cline 3.0.76✓·roster_sha 11a4e1d14f51 锁定✓·PID 2744848 活·ETA ~55min。r38 已收口 18.70%/MIXED（`thermo_feedback_r38.md`）·HTML 已含 r38。ABA（r35/r36b/r37）已收口无显著增益。pgrep 有输出→不干预、不起 batch、不 kill，待 r39 自然收口后下一 wake 处理。
