# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- HEALTH: 2026-12-11 18:1x: wake1419 空闲巡检。6×500 predict(1211_doubao6x500) 健康运行 ~12min：done arm0-5=3/3/20/19/19/5(合计69/3000)、ERROR=0、429=0、gw_proxy×6 UP。无新令(HEAD==origin/main)。WAITING:1。 -->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1)、arm8 误带 policy(轴2)。run3/run1/run2 policy 结论作废已加 INVALID 水印。RCA: reports/report_harness_policy_config_rca_zh.html（B1-B5 VERIFIED；B6 追溯式 PARTIAL） -->
```
PHASE:        Phase 8 · 10臂→6臂 重启评测（run_tag=1211_doubao6x500 · 2026-12-11 用户令）
已完成:       停 10×500(终值~2389/5000 归档) · 新增 6x500 脚本(commit 1e1bee33a6) · run_tag 加日期前缀 1211_doubao6x500(commit 983e6cd38c) · 旧 doubao6x500 产物归档 · canary 复验 PASS · 放 6×500 全量
 当前动作:     wake1419 18:1x: 空闲巡检，6×500 predict 健康运行 ~12min（done arm0-5=3/3/20/19/19/5=69/3000，0 ERROR 0 429）。
 下一步:      巡检 predict 进度/429/ERROR；收口后 eval_doubao_6x500.sh + gen_report_6way + archive_traces_by_runtag.py 打包 trace。
 阻塞:         无
  ERROR_COUNT:  0
```

## wake1419 18:1x · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE，10×100 只读吞吐，已废弃）；任务书最新 = run_tag 带日期前缀（wake1418 已执行并重启）。git fetch 后 HEAD==origin/main（behind/ahead=0/0，无本线文件待提交改动）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~12min**：done/500：arm0-5 = **3/3/20/19/19/5**（合计 **69/3000**）。ERROR=0（`grep -rl '"status":"error"' predictions_ablate_*_1211_doubao6x500/`=0）。arm0-4 workers=8 + arm5 qiming=3 进程存活；gw_proxy×6 UP。arm0/1（无 policy 臂，含 spawn_agent 子 agent）进度慢于 arm2-4（policy 臂），与 10×500 历史一致（非 bug）。
- **429 巡检**：`grep -hci '429\|storm\|降并发' /tmp/launch_doubao_6x500_*.log` = 0 无降并发。
- 无待办。WAITING:1（predict 运行中）。

## wake1418 18:0x · 用户令（2026-12-11 最新）· run_tag 以后必须带日期（如 1211_doubao6x500）—— 已执行并重启

- **用户令**：「告诉 harness，以后 run_tag 带上日期，比如 1211_doubao6x500」+「所有派生命名（predictions 目录 / trace 目录 / 归档 tar / 报告文件名 / eval JSON / config hash manifest）都要带日期前缀」。
- **执行**：① 5 个 6x500 脚本 `RUN_TAG` 全改 `doubao6x500`→`1211_doubao6x500`（launch/canary/eval_doubao_6x500.sh + policy_config_hash_6x500.py + gen_report_6way_doubao_pro_500.py；gen_report 的 OUT_HTML/OUT_JSON 也加日期 `report_harness_6way_doubao_pro_500_1211_doubao6x500_zh.html` / `ablation_6way_..._1211_doubao6x500_summary.json`）。② `git rm` 旧 `reports/config_hash_doubao6x500.json`（已 track），commit+push = `983e6cd38c`（harness 前缀）。③ 旧 doubao6x500 predictions 移 `swebench_verified_full/archive_doubao6x500_no_date/`（只读归档，不删）。④ canary 6 臂每臂 1 题复验（policy 未变，仅 run_tag 变）→ arm2/3 audit 有 plugin.ready + run_approved_command deny、arm4 无 audit，判据满足。
- **⚠️ 事件**：旧 doubao6x500 predict 在 17:38 因 loop `timeout -k 15` 强杀 opencode（rc=143）而连带停止（gw_proxy 也停）。本轮重启改用 `setsid bash -lc` 全脱离包装，predict 已脱离 loop 的 timeout 进程组。
- **6×500 全量已起（1211_doubao6x500）**：gw_proxy 9100-9105×6 UP；arm0-4 workers=8 + arm5 qiming=3；qiming trace 落 `qiming_arm5_sessions_1211_doubao6x500`；config hash manifest 落 `reports/config_hash_1211_doubao6x500.json`。
- 下一步：巡检进度 → predict 收口后 eval_doubao_6x500.sh + gen_report_6way + archive。WAITING:1（predict 运行中）。

## wake1417 17:3x · 用户令（2026-12-11）· 修改设定 10臂→6臂 重启评测 —— 已执行并放全量

- **用户令**：「今天如此，修改设定 10臂->6臂，重启评测」+ 6 臂新配置表。臂数 10→6：去掉 compaction 维度（basic/agentic，核验已证本数据集 0 触发无观测效应）；zhulong 从 policy×compaction×thinking=8 缩为 policy×thinking=4。
- **新 6 臂**：arm0=zhulong/none/low · arm1=zhulong/none/medium · arm2=zhulong/policy/low · arm3=zhulong/policy/medium · arm4=cline-patched/none/medium · arm5=qiming。题集不变（Verified 500，`verified_500_ids.txt`）；模型不变 doubao-seed-2.0-pro-cloud。
- **执行顺序**：① `launch_doubao_10x500.sh stop` 停 10×500（终值 arm0-9=164/158/179/154/357/312/334/325/310/96 ≈ 2389/5000，只读归档，🚫 不删）。② 新增 6 臂脚本：`launch/canary/eval_doubao_6x500.sh` + `gen_report_6way_doubao_pro_500.py` + `policy_config_hash_6x500.py`；`archive_traces_by_runtag.py` 改 glob 自动发现 arm（`cline_data_ablate_*_<tag>` / `qiming_*_sessions_<tag>`，兼容 10 臂/6 臂）。③ commit+push = `1e1bee33a6`（harness 前缀，HEAD==origin/main）。④ canary 6 臂每臂 1 题（astropy-12907）→ preflight 全绿。⑤ 放 6×500 全量。
- **canary preflight 结果（policy 修复沿用生效）**：arm2/3（zhulong-policy）audit_files=1、plugin.ready=1、deny=1、run_commands_allow=0 ✅；arm4（cline-patched）0 audit ✅。即「policy 臂 audit 有 deny / 无 policy 臂 0 audit」判据满足。
- **6×500 全量已起**：gw_proxy 9100-9105×6 UP；arm0-4 workers=8 + arm5 qiming=3；RUN_TAG=doubao6x500；qiming trace 落 `qiming_arm5_sessions_doubao6x500`（按 run_tag+arm 隔离）；config hash manifest 已写 `reports/config_hash_doubao6x500.json`。
- 下一步：巡检进度 → predict 收口后 eval_doubao_6x500.sh + gen_report_6way + archive。WAITING:1（predict 运行中）。

## wake1416 17:0x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = trace 核验报告（wake1413 已交付）。git fetch 后 HEAD==origin/main（behind/ahead=0/0，无 harness 文件待提交改动；`git status -- reports/report_harness_trace_verify_rigor_zh.html` 干净 = 报告已提交）。无新令。
- **trace 核验报告复核属实**：`report_harness_trace_verify_rigor_zh.html`（22041B、四问「怎么核验/是否扎实/结果如何/是否严谨」全命中、`grep -cE 'https?://|cdn\.'`=0 外链/CDN、标题正确）。`git log -- reports/...rigor_zh.html` 显示已入库。交付完成。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **160/151/173/146/353/308/326/319/305/93**（合计 2334/5000；arm9 用 tagged `predictions_ablate_arm9_doubao10x500`=93，legacy untagged=59 已隔离不入计数）。ERROR=0（`grep -rl '"status":"error"'`=0）。29 run_single + qiming 进程存活。
- **429 巡检**：`grep -hci '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` = 0 无降并发。
- 无待办。WAITING:1（predict 运行中）。

## wake1415 16:5x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = trace 核验报告（wake1413 已交付、wake1414 独立复核属实）。git fetch 后 HEAD==origin/main。无新令。
- **trace 核验报告已交付并复核**：`reports/report_harness_trace_verify_rigor_zh.html`（221 行、0 外链/CDN、已 commit+push），四问全覆盖：policy OK（三重证据）/ thinking OK（行为双峰，缺字面 reasoning_effort 直读）/ compaction 配置已传但本数据集 0 触发（不可测，如实标注）。自评盲点（plugin.ready 未逐 case 1:1 回连、thinking 参数未直读、compaction 判据测错对象）已在 ④ 节如实写出。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **158/148/170/142/345/304/320/314/302/92**（合计 2296/5000）。ERROR=0。33 run_single + 4 run_qiming_predict 进程存活（本机 whag0pgpuap29=.29）。
- **429 巡检**：`grep -hci '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` = 0 无降并发。
- 无待办。WAITING:1（predict 运行中）。

## wake1414 16:5x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE，.29 只读吞吐测量，本机 .12 应 SKIP）；任务书最新 = trace 核验报告（wake1413 已交付）。git fetch 后 HEAD==origin/main，无本线文件待提交改动（`git status` 仅别线 pretrain 报告 M + 若干子模块 m，非本线）。无新令。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **157/146/167/139/341/301/318/313/301/91**（合计 ~2274/5000）。ERROR=0（`grep -rl '"status":"error"'`=0）。33 run_single + 4 run_qiming_predict 进程存活。
- **429 巡检**：`grep -hci '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` 求和 = 0 无降并发。
- 无待办。WAITING:1（predict 运行中）。

## wake1413 16:5x · 用户令（2026-12-11 最新）· 出「trace 核验」中文 HTML 报告（四问）—— 已交付

- 产出 `reports/report_harness_trace_verify_rigor_zh.html`（单文件自包含、0 外链/CDN），回答用户四问：怎么核验的 / 是否扎实 / 结果如何 / 是否足够严谨。数据全部追到 `run/harness/trace_verify_policy_think_compaction_10x500.json` + 逐题 trace/audit 落盘。
- **本轮新增补证**（为把「是否严谨」讲实）：
  1. arm8 无 policy 的强判据 = cline_policy audit 文件 **mtime 全部 ≤ 2026-12-07**（393 个历史残留），Dec11 新增 = 0；早前 `grep -rl "doubao10x500"=0` 是弱判据（sessionId 是数字时间戳不含 run_tag），已在报告 4.1 如实标注。
  2. arm4 session 元数据 `pluginRuntimeStatuses[0].state="enforcing"` + arm8 `.json` 无该字段（schema 不同：arm8 用 `session_id`/`enable_spawn`）—— 双源合证。
  3. thinking 生效 = 行为双峰（reasoningDurationMs + thinking 文本长度）成立，但**未读到字面 reasoning_effort 请求参数**——报告 4.2 标为盲点。
- **自评结论（如实，不吹）**：policy 严谨度足够（三重证据+真反向样本+负例）；thinking 基本成立但缺参数直读；compaction **本数据集上不可测**（触发 0 次），已明示「不作为有效自变量出结论，或换 enableSpawnAgent 变量」。
- predict 健康运行中：done≈2210/5000，ERROR=0，429=0。WAITING:1。

## wake1412 16:4x · 空闲巡检 + 独立复核 trace 核验证据（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE，.29 只读吞吐测量，本机 .12 应 SKIP）；任务书最新 = 抽样核验 trace（wake1403 已闭环）。无新令。
- **独立复核 trace 核验证据属实**（防低级错误，逐条抽验）：
  1. **policy**：`arm4 astropy-13033` trace 工具 = `run_approved_command`×2 + search/read/editor，**无裸 run_commands**；`arm8 astropy-13033` = `run_commands`×7 + submit_and_exit，**无 run_approved_command**；`arm0 astropy-12907` = spawn_agent + search/read/editor。与证据 JSON `trace_verify_policy_think_compaction_10x500.json` 一致。
  2. **thinking**：arm0(low) 8 主会话 thinking 块 avg_len=1018 vs arm1(medium)=1187，方向与全臂双峰（low 1731-1897ms vs medium 2441-3353ms）一致，配置真生效。
  3. **compaction**：源码 `compaction-mode.ts:35-40` 确认 basic=Truncation / agentic=LLM（上下文压缩策略，**非** subagent）；`main.ts` enableSpawnAgent 与 compaction 无关。子 agent 数不随 basic/agentic 变化（arm0/1 basic=895/902 vs arm2/3 agentic=935/798），结论「配置已传但无观测效应」成立、如实报告非粉饰。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **146/138/163/134/329/292/311/309/293/83**（合计 2198/5000）。ERROR=0（`grep -rl '"status":"error"' predictions_ablate_*_doubao10x500/`=0）。33 run_single + 4 run_qiming_predict + 11 gw_proxy 进程存活。
- **429 巡检**：`grep -hci '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` 求和 = 0 无降并发。
- 无待办。WAITING:1（predict 运行中）。

## wake1411 16:3x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE，.29 只读吞吐测量，本机 .12 应 SKIP）；任务书最新 = 抽样核验 trace（wake1403 已闭环）。git fetch 后 HEAD==origin/main（无 harness 文件改动；`?? code/baize-llm/scripts/harness/` 与 `m` 子模块为别线/intern 残留，非本线文件）。无新令。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **145/131/159/129/324/289/307/306/289/79**（合计 2161/5000）。ERROR=0（`grep -rl '"status":"error"' predictions_ablate_*_doubao10x500/`=0）。31 run_single + 4 run_qiming_predict + 11 gw_proxy 进程存活。
- **429 巡检**：`grep -hci '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` 求和 = 0 无降并发。
- 无待办。WAITING:1（predict 运行中）。

## wake1410 16:5x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE，.29 只读吞吐测量，本机非 .29 应 SKIP）；任务书最新 = 抽样核验 trace（wake1403 已闭环）。无新令。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **145/130/154/127/320/288/304/303/286/78**（合计 2135/5000）。ERROR=0（`grep -rl '"status":"error"'`=0）。32 run_single + 4 run_qiming_predict + 12 gw_proxy 进程存活。
- **429 巡检**：`grep -hci '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` 求和 = 0 无降并发。
- 无待办。WAITING:1（predict 运行中）。

## wake1409 16:3x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE，.29 只读吞吐测量）；任务书最新 = 抽样核验 trace（wake1403 已闭环）。git fetch 后 HEAD==origin/main。无新令。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **146/128/151/121/317/285/300/300/285/77**（合计 2110/5000）。ERROR=0（`grep -rl '"status":"error"'`=0）。33 run_single + 5 run_qiming_predict + 12 gw_proxy 进程存活。
- **429 巡检**：`grep -hci '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` 求和 = 0 无降并发。
- 无待办。WAITING:1（predict 运行中）。

## wake1408 16:18 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE，.29 只读吞吐测量）；任务书最新 = 抽样核验 trace（wake1403 已闭环）。git fetch 后 HEAD==origin/main。无新令。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **144/127/151/118/316/282/298/299/283/75**（合计 2093/5000）。ERROR=0（`grep -rl '"status":"error"'`=0）。33 run_single + 4 run_qiming_predict 进程存活。
- **429 巡检**：`grep -hci '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` 求和 = 0 无降并发。
- 无待办。WAITING:1（predict 运行中）。

## wake1407 16:15 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE，.29 只读吞吐测量）；任务书最新 = 抽样核验 trace（wake1403 已闭环）。git fetch 后 HEAD==origin/main（behind/ahead=0/0）。无新令。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **138/122/151/116/313/282/295/297/282/73**（合计 ~2069/5000）。ERROR=0（`grep -rl '"status":"error"'`=0）。32 run_single + 4 run_qiming_predict 进程存活。
- **429 巡检**：`grep -hci '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` 求和 = 0 无降并发。
- 无待办。WAITING:1（predict 运行中）。

## wake1406 16:11 · 空闲巡检 + 复核 trace 核验证据属实（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE，.29 只读吞吐测量）；任务书最新 = 抽样核验 trace（wake1403 已闭环）。无新令。
- **复核 trace 核验证据属实**（本轮抽查，防低级错误）：① arm8 `grep -rl 'ablate_8_doubao10x500' /tmp/cline_policy_*/policy_audit.ndjson` = **0**（无 policy 残留，与证据 JSON 一致）；② zhulong_policy 目录 4350 个，抽样 audit 首行 = `plugin.ready` + `decision:"allow"`（sessionId 1796976640275_*，Dec 11 08:10 新鲜），字段 `{timestamp,euid,egid,decision,action,reason,sessionId,userId}`（注意 action 字段不是 event）；③ 证据 `trace_verify_policy_think_compaction_10x500.json` 与报告落盘完整。三查（policy OK / thinking OK 双峰 / compaction 配置传但无效应）结论成立，未发现证据造伪。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **137/119/151/113/310/276/292/294/282/72**（合计 ~2046/5000）。ERROR=0。33 run_single + 3 run_qiming_predict 进程存活。
- **429 巡检**：求和 = 0 无降并发。
- 无待办。WAITING:1（predict 运行中）。

## wake1405 16:06 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE，.29 只读吞吐测量，本机 .12 已 SKIP）；任务书最新 = 抽样核验 trace（wake1403 已闭环）。git 无 harness 文件待提交改动。无新令。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **136/117/149/111/309/272/290/292/282/70**（合计 ~2028/5000）。`grep -rl '"status":"error"'` = 0 ERROR。33 run_single + 4 run_qiming_predict 进程存活。
- **429 巡检**：`grep -hc '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` 求和 = 0 无降并发。
- **trace 隔离复核**：qiming sessions 落 `qiming_arm9_sessions_doubao10x500/`（70 case = arm9 done）；cline/zhulong 落 `cline_data_ablate_<0-8>_doubao10x500/`（tagged）。隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1404 16:3x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE，且为 .29 只读吞吐测量，本机 .12 已 SKIP）；任务书最新 = 抽样核验 trace（wake1403 已闭环）。git 无 harness 文件待提交改动（`git status -- harness/` 仅 instance repo 子模块残留 m 状态，非本线文件）。无新令。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **134/116/144/110/304/267/286/287/278/68**（合计 ~1994/5000）。`grep -rl '"status":"error"'` = 0 ERROR。32 run_single + 4 run_qiming_predict 进程存活。
- **429 巡检**：`grep -hc '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` 求和 = 0 无降并发。
- **arm9 隔离复核**：qiming 500 预测落 `predictions_ablate_arm9_doubao10x500/`（68 文件，Dec 11 新鲜，与旧 untagged `predictions_ablate_arm9_qiming/` 59 文件 Dec 10 已隔离）；sessions 落 `qiming_arm9_sessions_doubao10x500/`（68 case）。隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1403 16:2x · 用户令（2026-12-11 最新）· 抽样核验 trace：policy+thinking/compaction 是否真生效 —— 已闭环

- **只读抽样核验（未打断 predict）**，证据落 `run/harness/trace_verify_policy_think_compaction_10x500.json` + 人读 `reports/report_harness_trace_verify_policy_think_compaction_zh.html`。
- **A. policy 修复 = OK**（trace+audit+session 元数据三重证据）：
  - arm4-7（zhulong-policy）：trace 工具 = `run_approved_command`(632/683/575/721) + `list_allowed_files`，**0 裸 run_commands/run_command**；audit plugin.ready=361/295/340/319（≥ done 数）、run_approved_command.deny=337/346/330/371（真在拦）；非白名单 `spawn_agent` 被显式 deny（"not in policy.allowedTools"）；session 元数据 `pluginRuntimeStatuses.state="enforcing"`。
  - arm8（cline-patched）：trace 原生 `run_commands`(1796)，0 run_approved_command；cline_policy audit 引用 doubao10x500 = **0**（393 个带 audit 目录全为历史 run1/run2 残留）。
  - arm0-3（zhulong）：原生 `run_commands`/`spawn_agent`，0 policy audit。
- **口径澄清（避免误判）**：任务书 A.1 说「policy 臂 audit 有 run_commands.deny」——实测是 N/A。policy 机制：系统提示引导模型直接用 run_approved_command + 源码 `RAW_SHELL_TOOLS={bash,execute_command,run_commands}`(index.ts:112) 在 PreToolUse 对裸 shell 直接 deny，模型从不尝试裸 run_commands ⇒ 无该 deny 记录。等价证据 = run_approved_command.deny + spawn_agent.deny。**MEMORY wake1337 写「zhulong 无 run_commands」不准确**——zhulong 裸 shell 就叫 run_commands(复数, input.commands)；trace 里 `run_command`(单数) 是模型幻觉调用不存在的工具、被 harness 拒绝（"unavailable tool"）。
- **B. thinking low/medium = OK**：reasoning 时长 ms（服务端 metrics.reasoningDurationMs）low 臂 1731/1865/1737/1731 vs medium 臂 3353/2785/2486/2441，thinking 文本长度 low 777/750/678/682 vs medium 1105/986/849/847——**两档无重叠，双峰成立**。命令行也逐臂确认 --thinking low/medium 正确。
- **C. compaction basic/agentic = 配置已传，无观测效应**：命令行逐臂确认 --compaction basic/agentic 正确；但子 agent 文件数 basic={895,902} vs agentic={935,798} **无方向性差异**（arm1 basic 902 > arm3 agentic 798）；policy 臂全 0（policy 拒 spawn_agent）。**根因**：① 本 harness 的 compaction=上下文压缩策略（basic=截断/agentic=LLM 摘要），**不是 spawn subagent**；subagent 由 enableSpawnAgent 控制（恒开）；② 触发阈值=0.9×window，实测单轮最大 inputTokens 51k-94k << 阈值，**9 臂 compaction 事件数=0（从未触发）**。
- **建议（如实）**：报告若要把 arm0/1/4/5 vs arm2/3/6/7 当「compaction 效应」分析，需标注该维度实测无效应、不作为有效自变量；或换真正影响子 agent 的变量（enableSpawnAgent）。非 bug、无需重跑。
- predict 健康运行中：done=135/117/142/109/301/263/282/284/274/68（合计 ~1975/5000），ERROR=0、429=0。WAITING:1（predict 运行中）。

## wake1402 15:35 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`，且是针对旧 10×100 的只读吞吐测量，不适用）；git fetch 后 HEAD==origin/main（behind/ahead=0/0，trace 隔离令的 804049e517 等已在远端）。无新令。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **122/109/133/102/290/249/262/276/260/60**（合计 1866/5000）。`grep -rl '"status":"error"'` = 0 ERROR。run_single 进程存活（arm4-7 policy、arm8 cline-patched、arm9 qiming）。
- **429 巡检**：`grep -hc '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` 求和 = 0 无降并发。
- **trace 隔离复核**（承接最新用户令）：qiming → `qiming_arm9_sessions_doubao10x500/`（61 case = arm9 done，`--run-tag doubao10x500` 生效）；无 untagged `qiming_arm9_sessions/` 残留 ✅。cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（tagged）。旧产物已归档 `legacy_pre_runtag_20261211_105845/`（trace + predictions 隔离，🚫 未删）。隔离成立、可回溯。
- **归档工具就绪**：`archive_traces_by_runtag.py`（打包 tar.gz + size + sha256 + per-arm case → `trace_archive_<tag>.json`）；`gen_report_10way_doubao_pro_500.py` 已含【归档信息】节（`render_archive_html`）。predict 收口后跑 archive + gen_report。
- 无待办。WAITING:1（predict 运行中）。

## wake1400 16:1x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE，且 362 是针对旧 10×100 的只读吞吐测量，不适用）；git fetch 后 HEAD==origin/main（behind=0，HEAD a942ed5792 为 data 线心跳，无 harness 文件改动）。无新令。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **117/104/126/100/282/237/251/265/248/58**（合计 ~1788/5000）。`grep -rl '"status":"error"'` = 0 ERROR。36 个 run_single.py 进程存活 + qiming predict（pid 3440493）存活。
- **429 巡检**：`grep -hci '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` 求和 = 0 无降并发。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（58 case = arm9 done）；无 untagged `qiming_arm9_sessions/` 残留 ✅。cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（tagged）。隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1401 15:3x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE，针对旧 10×100 只读吞吐测量，不适用）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）。git 无 harness 文件改动。无新令。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **119/105/128/100/284/241/256/269/254/59**（合计 ~1815/5000）。`grep -rl '"status":"error"'` = 0 ERROR。37 个 run_single.py 进程（arm3 有 3）+ 4 qiming 进程存活。
- **429 巡检**：`grep -hc '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` 求和 = 0 无降并发。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（59 case = arm9 done）；无 untagged `qiming_arm9_sessions/` 残留 ✅。cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（tagged）。隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1399 15:4x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE，且 362 是针对旧 10×100 的只读吞吐测量，10×100 已停/归档，不适用）；git fetch+`pull --ff-only` 已同步（b469b7b3c9 → e7111e62aa，只含 posttrain/designflow 别线心跳，无 harness 文件改动）。无新令。
- **10×500 predict 健康运行中**：done/500：arm0-9 = **115/104/121/100/282/233/245/263/245/215**（合计 ~1923/5000）。ERROR=0（`grep -rl '"status":"error"'` = 0）。
- **429 巡检**：`grep -hc 'adaptive.*429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` 求和 = 0 无新增降并发。
- **policy 复核**：arm4-7 `zhulong_policy_*/policy_audit.ndjson` 非空（arm4-7 各 1642，累计历史+本次）；arm8 `cline_policy_*doubao10x500*/policy_audit.ndjson` = 0（无 policy）。✅
- 无待办。WAITING:1（predict 运行中）。

## wake1398 15:17 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN（arm3 显示 idle 是 status 脚本显示 bug，实际 4 run_single + 4 bun procs 活）。done/500：arm0-9 = **114/101/120/98/281/229/238/260/239/56**（合计 ~1736/5000）。policy 列正确（arm4-7 pol=policy、arm8/arm0-3 pol=none）。ERROR=0、infra=1(arm0)+1(arm4)+1(arm7)+1(arm8)。
- **429 巡检**：`grep -i '429\|storm\|降并发' /tmp/launch_doubao_10x500_*.log` = 0（loop 日志里的 429 计数是 MEMORY 心跳回显，非真实降并发）。
- **policy 复核（当前 run）**：arm8 `cline_policy_*doubao10x500*/policy_audit.ndjson` = 0（历史 393 个 audit 是修复前 run1/run2 遗留，与本次无关）；arm4-7 policy_audit 非空（wake1337 已逐臂验证 plugin.ready==case 数）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（56 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/` 9 个 tagged 目录；untagged `cline_data/` 空。✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1397 15:4x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **111/99/116/97/279/223/229/254/229/54**（合计 ~1691/5000）。policy 列正确（arm4-7 pol=policy、arm8/arm0-3 pol=none）。infra=1(arm0)+1(arm4)+1(arm7)+1(arm8) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"'` = 0）。
- **429 巡检**：`grep -hc 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（54 case = arm9 done）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（arm0-8 entries=115/104/120/100/280/226/233/257/233）；无 untagged `qiming_arm9_sessions/` 残留，untagged `cline_data/` 空目录（0 文件，旧遗留无新写）；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

> 📦 wake1396~wake1379 心跳原文（18 条空闲巡检，10×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1379~1396」节



## wake1341 11:0x · 用户令（2026-12-11 最新）· trace 按 run_tag 隔离 → 改脚本提交推送后重跑（执行）

- **顺序执行完毕**：改脚本 → commit+push → 停 predict → 清旧产物 → 重跑 canary + 500 全量。
- **补修 canary**：`canary_doubao_10x500.sh` 的 arm9 qiming 启动原本缺 `--run-tag`（launch 版已带、canary 版漏了），已补 `--run-tag "$RUN_TAG"` → commit `9e9603c4eb` push。否则 canary 的 qiming trace 又会落无 tag 目录。
- **停 predict**：`launch_doubao_10x500.sh stop` 杀光 arm0-8 + 代理（qiming 早已停、7 预测）。0 残留进程、0 代理。
- **归档旧产物**（🚫 不删，mv 隔离）：
  - trace → `/nas_inference/app.e0031982/harness_traces/legacy_pre_runtag_20261211_105845/`（`qiming_arm9_sessions_noruntag` + `cline_data_ablate_{0..8}_doubao10x500`）。
  - predictions + progress → `swebench_verified_full/predictions_legacy_pre_runtag_20261211_105845/`。
  - 清空 doubao10x500 日志 + config_hash manifest。
- **重跑 canary**：qiming canary 落 `qiming_arm9_sessions_doubao10x500/astropy__astropy-12907/sessions/...`（transcript.json+meta.json+session.log 三件齐，52s）；policy 臂 4-7 audit 有 plugin.ready；arm8 cline_policy 0（无 policy）；legacy `qiming_arm9_sessions` 目录已不存在。✅ 隔离验证 OK。
- **放 500 全量**：`launch_doubao_10x500.sh`（11:07 起）10 臂全 RUN，API 探活 200，qiming cmdline 含 `--run-tag doubao10x500`。config hash manifest 已写。
- WAITING:1（predict 运行中）。

## wake1340 10:4x · 用户令（2026-12-11 最新）· trace 必须隔离可回溯 + 报告带归档信息节 → 改脚本提交推送后重跑

- **新令**：「每个实验都有【归档信息】节，给出打包的 trace 供深入分析。为了给出这个报告，trace 必须隔离能够回溯。安排 harness 按此修改脚本，提交&推送，然后重跑。」（顺序：改脚本 → commit+push → 清旧产物 → 重跑 10×500）
- **现状核验**：cline/zhulong（arm0-8）`DATA_DIRS=.../cline_data{WORKDIR_TAG}` 已带 run_tag（`cline_data_ablate_<id>_doubao10x500`）✅；**qiming（arm9）`QIMING_HOME_ROOT=.../qiming_arm9_sessions` 不带 run_tag ❌**（下次跑会与本次 10×500 混在同一个 `<iid>/` 下）。
- **改动（4 文件）**：
  1. `run_qiming_predict.py`：加 `--run-tag` 参数；`QIMING_HOME_ROOT` 默认 `qiming_arm9_sessions_{run_tag}`（有 run_tag 且未显式设 env 时）。
  2. `launch_doubao_10x500.sh`：arm9 启动传 `--run-tag "$RUN_TAG"`（→ `qiming_arm9_sessions_doubao10x500/`）。
  3. 新增 `archive_traces_by_runtag.py`：按 run_tag 打包 trace（tar.gz）+ size + sha256 + per-arm case 数 → manifest `trace_archive_<tag>.json`（落 `harness_traces/archive/`）。
  4. `gen_report_10way_doubao_pro_500.py`：加【归档信息】节（动态读 manifest，含打包 trace 路径/size/sha256/覆盖范围；qiming 路径改带 run_tag）。
- **已测**：`py_compile` 3 py 全过 + `bash -n` 过；`archive_traces_by_runtag.py --run-tag doubao10x500 --no-tar` 实测 total_cases=299、arm9(qiming)=9（走 legacy fallback 因 tagged 目录尚未存在）。
- **下一步**：commit+push → `launch_doubao_10x500.sh stop` → 清旧产物（legacy `qiming_arm9_sessions/` 无 tag + `predictions_ablate_*` + `cline_data_ablate_*` + `logs_doubao_pro` 旧日志）→ canary + 重跑 500。WAITING:0（执行中）。

## wake1339 10:35 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `fc7a86777a`（wake1337 policy trace check，已消费）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN；`ss -tln` 9100-9109 全 LISTEN（status 脚本 "DOWN" 仍是 grep 空串显示 bug）。
- **预测进度**：arm0=15、arm1=11、arm2=13、arm3=10、arm4=39、arm5=19、arm6=36、arm7=25、arm8=16、arm9(qiming)=7。arm3 最慢（10/500，zhulong agentic+medium 慢臂，正常），policy 臂 arm4/arm6 领先。
- trace 持续落 NFS（`/nas_inference/.../cline_data_ablate_*_doubao10x500/` + `qiming_arm9_sessions/`）。WAITING:1（predict 运行中）。

## wake1338 10:3x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362 已 DONE（无新令）；任务书最新 = 2026-12-11「检查 trace 确保 policy 引擎配置正确」令，已由 wake1337 闭合。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN；`ss -tln` 9100-9109 均 LISTEN（status 脚本 "DOWN" 是 grep 空串显示 bug）。
- **预测进度**（predictions_ablate_*_doubao10x500/*.json + predictions_ablate_arm9_*/qiming__*.json）：arm0=12、arm1=6、arm2=8、arm3=2、arm4=32、arm5=18、arm6=28、arm7=21、arm8=15、arm9(qiming)=6。arm3 最慢（2/500，zhulong agentic+medium 慢臂，正常）。
- trace 仍持续落 NFS（`/nas_inference/.../cline_data_ablate_*_doubao10x500/` + `qiming_arm9_sessions/`）。WAITING:1（predict 运行中）。

## wake1337 10:2x · 用户令（2026-12-11 最新）· 检查 trace 确保 policy 引擎配置正确 —— 10 臂全 OK

- **结论（trace + policy_audit.ndjson 双证据，不以 env/文件存在为据）**：10 臂全 OK，policy 配置正确。机器证据落 `run/harness/policy_trace_check_10x500.json`。
- **arm4-7（zhulong-policy，应开 policy）OK**：每臂 `/tmp/zhulong_policy_*/policy_audit.ndjson`（用 agent-policy.json 归属 arm，限定 `doubao10x500`）→ arm4=27 文件/plugin.ready=27/rac.allow=21·deny=18；arm5=14/14/21·14；arm6=24/24/19·18；arm7=20/20/22·20。**plugin.ready == case 数（policy 每 case 都加载）+ run_approved_command deny>0（policy 真在拦，deny 原因如 "filePath is not a regular file"）**。
- **关键口径**：zhulong harness **无 `run_commands` 工具**。裸 shell 工具名是 `run_command`/`run_shell_command`，policy 引擎把它**替换**为 `run_approved_command`（受控 allow/deny）。`run_commands` 是 **cline** harness 的工具名（仅 arm8 用）。所以「run_commands deny」对 zhulong 是 **N/A**，等价证据 = `run_approved_command` 的 deny 计数。
- **arm8（cline-patched，应无 policy）OK**：`/tmp/cline_policy_*/` 当前 run 的 14 个目录**只写 agent-policy.json、0 个 policy_audit.ndjson**（`run_cline_patched` 仍写模板但 `CLINE_AGENT_POLICY_PATH`/`CLINE_REQUIRED_PLUGINS` 已显式 `None` pop——`_run` 支持 value=None 删除，见 run_single.py:182-183 + run_harness.py:130-131）。**trace 里是裸 `run_commands`(x82) + `submit_and_exit`，无 `run_approved_command` ⇒ 确证无 policy**。历史 run1(202)/run2(191) audit 是修复前 arm8 误带 policy 的产物，与本次无关。
- **arm0-3（zhulong，应无 policy）OK**：无 zhulong_policy/cline_policy audit（0 文件引用 ablate_0~3_doubao10x500）；trace 裸 `run_command`/`run_shell_command`（各 1-3），`run_approved_command=0`。
- **trace 侧反证（全量扫 messages.json 工具名）**：arm4-7 有 `run_approved_command`(34-49)、裸 shell=0；arm8 裸 `run_commands`(82)、rac=0；arm0-3 裸 shell、rac=0。与 audit 完全互证。
- **防再犯（任务#6）已接好**：`launch_doubao_10x500.sh preflight`（L69-91）与 `eval_doubao_10x500.sh`（L79/82）均调用 `preflight_policy_check.sh`（policy 臂 audit 非空 + plugin.ready>=case 数 + run_commands allow>0→ABORT；无 policy 臂 audit 非空→ABORT）。本轮实测 `bash launch_doubao_10x500.sh preflight` = **ALL PASS**。
- **predict 运行中**（`launch_doubao_10x500.sh status`）：arm0-9 已完成 9/4/5/1/23/13/21/17/12/5 题；10 个 gw_proxy UP（status 脚本里 "DOWN" 是 grep 显示 bug，实际 `ss -tln` 均 UP）。WAITING:1（predict 运行中）。

## wake1336 10:1x · 用户令（2026-12-11 最新）· 验证 trace 是否落 /nas_inference 盘 —— 逐臂核验全 OK

- **结论（10 臂全 OK，无 FAIL，无需修复）**：
  - **qiming (arm9) OK**：canary 题 `astropy__astropy-12907` 落 `/nas_inference/app.e0031982/harness_traces/qiming_arm9_sessions/astropy__astropy-12907/sessions/20261211-095042-386a81/`，四件齐全：`transcript.json`(85902B)、`meta.json`(496B)、`session.log`(1198B)、`outputs/output-001.log`(76869B)。另有 django-11099/astropy-13033/astropy-13236 共 4 case 均三件齐（部分无 outputs 属正常）。
  - **cline/zhulong (arm0-8) OK**：每臂 `cline_data_ablate_<id>_doubao10x500/<harness>__<iid>/sessions/` 下 `*.messages.json`+`*.json` 均真实产生。计数（messages.json/dirs）：arm0 37/11、arm1 33/9、arm2 37/10、arm3 38/8、arm4 14/14、arm5 10/10、arm6 15/15、arm7 11/11、arm8(cline-patched) 10/10。
  - **旧 `cline_data/`（无 tag）为空 = 正常**：那是 wake1332 迁移播种残留目录，不是本次 10×500 的活跃路径；活跃路径带 `_ablate_*_doubao10x500` 后缀，均已有真实数据。
- **命令行核验**：全部运行中 bun 进程 `--data-dir` 均指向 `/nas_inference/.../cline_data_ablate_*_doubao10x500/`；git workdir 仍在 /dev/shm（按令第 4 条允许，可 re-clone）；🚫 无任何进程用旧 `/nas_train/.../cline_harness_data` 或把 trace 写 /dev/shm。
- **源码核验**：`run_verified_full.py:66-67` `DATA_DIRS` 默认 `/nas_inference/.../cline_data{WORKDIR_TAG}`；`run_qiming_predict.py:33` `QIMING_HOME_ROOT` 默认 `/nas_inference/.../qiming_arm9_sessions`，且已删 `shutil.rmtree`。均落 NFS。
- **10×500 predict 运行中**：arm9 qiming 已出 3 预测（astropy-12907/13033、predictions_qiming.json）；cline/zhulong 各臂持续产出。WAITING:1（predict 运行中）。

## wake1335 10:0x · 用户令（2026-12-11 最新）· 启动 10×500（完整 SWE-bench Verified 500 题）

- **新令**：「启动 10x500，其它跟 10x100 一样，只换题集 = 完整 SWE-bench Verified 500 题」。WAITING:0 立即执行，先 canary 再放全量。
- **新建 5 脚本（500 版）**：① `launch_doubao_10x500.sh`（`IDS_FILE=verified_500_ids.txt`、`RUN_TAG=doubao10x500`、config hash manifest=`config_hash_doubao10x500.json`、policy 臂沿用 arm4-7 `CLINE_REQUIRED_PLUGINS` / arm8 无 policy——run_single.py 内部已正确，无需改）；② `eval_doubao_10x500.sh`；③ `gen_report_10way_doubao_pro_500.py`（`DENOM=500`/`RUN_TAG=doubao10x500`/`IDS_FILE=verified_500_ids.txt`，输出 `report_harness_10way_doubao_pro_500_zh.html` + `ablation_10way_doubao_pro_500_summary.json`，归档信息段改 NFS 落盘说明）；④ `policy_config_hash_500.py`；⑤ `canary_doubao_10x500.sh`。
- **canary 结果（每臂 1 题 astropy__astropy-12907）**：✅ policy 臂 4-7 各 1 个 `policy_audit.ndjson`（`plugin.ready=1`、`deny=1`、`run_commands_allow=0`，均含 run_tag `doubao10x500`）；✅ arm8 `cline_policy` 0 audit（无 policy）；✅ arm1/2/4/5/6/7/8/9 出 patch/预测；arm0/arm3（zhulong 非 policy 臂，同二进制，慢）未等完成即 kill（会在全量里重跑，无损失）。
- **已放 500 全量 predict**：`launch_doubao_10x500.sh` 起 10 臂 workers=8（arm0-8 zhulong/zhulong-policy/cline + arm9 qiming workers=3），doubao-pro 探活 HTTP 200、10 代理 UP、config hash manifest 已写（`ids_sha=a6b0fd7c…`）。predict 异步运行中。
- **trace 落 NFS**（沿用上条令）：cline/zhulong session → `/nas_inference/app.e0031982/harness_traces/cline_data_ablate_<id>_doubao10x500/`；qiming → `.../qiming_arm9_sessions/`；git workdir 仍 /dev/shm。
- 下一步：predict 收口后 `bash eval_doubao_10x500.sh` → `gen_report_10way_doubao_pro_500.py`。WAITING:1（predi