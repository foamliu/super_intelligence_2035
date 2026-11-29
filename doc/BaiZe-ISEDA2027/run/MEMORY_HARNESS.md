# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
> ✅ **用户令 · 2026-11-29 09:0x — 改进 run1 报告：改名 + 补配置注 + 加 token 效率分析** · ✅ 全闭环（08:36 初版 + checkpoint 修正）
>
> 三项改动均已落地到生成器 `run/harness/gen_report_doubao_pro_8way_run1.py` + HTML `reports/report_harness_doubao_pro_8way_run1_zh.html`（9005B·0script/0外链✅）：
> 1. **改名**：DISPLAY 字典 `zhulong(cline-patched)` → `cline-patched`；`zhulong(无policy)` 保持不变。
> 2. **配置注**：cline-patched / zhulong(无policy) / opencode 三组配置表，来源 = `run_single.py` L106–142 + `launch_doubao_7way.sh` + zhulong fork 源码 `runtime/defaults.ts` / `main.ts` / `package.json`。**修正**：zhulong checkpoint 非"已关"，实为 CLI 默认启用（`CLI_DEFAULT_CHECKPOINT_CONFIG.enabled=true` @ defaults.ts:16，main.ts:1043 引用，run_single.py 未传 --checkpoint 覆盖）。
> 3. **token 效率分析**：3 路（cline-patched/zhulong/opencode）per-problem 表 + 4 条结论（有数据支撑×2 + 无法判断×1 + 有数据支撑×1）。McNemar 配对检验：cline-patched vs zhulong p=0.061、cline-patched vs opencode p=0.215、zhulong vs opencode p=0.635（三组均不显著）。分析脚本 `analyze_token_efficiency.py` 留存。
> 4. **边界**：run2 predict 未中断（本令只读数据）；run1/run2 原始产物未动。

> ✅ **用户令 · 2026-11-29 08:0x — run1 数据完整性核查 + run1 单表报告** · ✅ 全闭环（07:46）
>
> **第一步·r1 完整性核查 PASS（r1 INTACT，结论已先 push commit 0a9025281b）**：r1 完好，r2 启动未删除/覆盖 r1 任何产物。逐项硬证据：
> 1. **predictions_doubao_pro_run1/** 存在；逐路文件数（ls wc -l）：claude-code 500·cline-patched 500·codex 500·deepseek-harness 500·hermes 500·opencode 500·pi 500·zhulong 499（=7×500+499，与 11-27 基线「7路500+zhulong499」完全一致 ✅）
> 2. **8 路 eval JSON**（eval_doubao_pro_*_run1.json）resolved 条数 vs 11-27 基线逐路对账：pi 331=331✅·zhulong 325=325✅·opencode 321=321✅·cc 316=316✅·cline-patched 312=312✅·hermes 300=300✅·dsh 224=224✅·codex 220=220✅（全 8 路精确相等，0 路 🔴）
> 3. **8 路 progress_doubao_pro_*_run1.json** 全在（11-27~11-29 时间戳）；**8 个 eval log dir**（logs/evaluation/verified_full_*_run1）全在 ✅
> 4. **git 侧独立备份** reports/report_harness_doubao_pro_7way_swebench_tb_zh.html：磁盘 blob hash(d719068dd4…) = commit 44f693f090 的 blob hash（逐字节相同，未被改）✅；含 8 路 Pass% + token 列 ✅
> 5. 无任何 r1 缺失/覆盖 → 🔴 未触发，无需恢复。
>
> **第二步·run1 单表报告**：token 取自 prediction JSON 的 usage 字段，与 11-27 报告交叉核对 8 路全部精确一致。
> - `reports/report_harness_doubao_pro_8way_run1_zh.html`（3783B·单表10列·8路·0script/0外链✅）
> - `run/harness/reports/run1_usage_summary.json`（2116B·8路原始计数·便于复核）
> - `run/harness/gen_report_doubao_pro_8way_run1.py`（生成器·OUT_HTML 修正到 doc/reports）

> 📦 用户令 · 2026-11-29 07:3x — run1 单轮报告（Pass@1 + token）· 已闭环（07:36）→ 被 08:0x 令的「先核查后出表」纪律覆盖，报告在 08:0x 下重新核验
>
> **产出**：
> - `reports/report_harness_doubao_pro_8way_run1_zh.html`（3686B·单表·8路·0script/0外链✅）
> - `run/harness/reports/run1_usage_summary.json`（2116B·8路原始计数·便于复核）
> - `run/harness/gen_report_doubao_pro_8way_run1.py`（报告生成器·152行）
> - sidecar 持久化：`/tmp/gw_proxy_usage.jsonl` → `/nas_train/app.e0031982/harness_work/gw_proxy_usage_20261129.jsonl`（5238行·覆盖run2时段）
>
> **关键发现**：run1 prediction JSON **有** usage 字段（`input_tokens/output_tokens/total_tokens/n_api_calls`），8路全部 100% 覆盖（has_usage=files）。token 直接从 prediction JSON 提取，非 sidecar 摊派。
>
> **run1 单轮结果（Pass@1 = resolved/500，按 Pass@1 降序）**：
> | # | Harness | 版本 | Resolved | Pass@1 | Input tok | Output tok | Total tok | API calls | tok/解题 |
> |---|---|---|---|---|---|---|---|---|---|
> | 1 | pi | 1.6.1 | 331/500 | 66.2% | 689.1M | 13.1M | 702.2M | 42,080 | 2.1M |
> | 2 | zhulong(无policy) | 无policy | 325/500 | 65.0% | 352.1M | 6.4M | 358.5M | 19,735 | 1.1M |
> | 3 | opencode | v1.19.6 | 321/500 | 64.2% | 300.4M | 5.4M | 305.8M | 16,967 | 952.6K |
> | 4 | claude-code | 2.1.332 | 316/500 | 63.2% | 710.8M | 13.5M | 724.3M | 43,365 | 2.3M |
> | 5 | zhulong(cline-patched) | 3.0.76 | 312/500 | 62.4% | 671.8M | 12.8M | 684.6M | 41,087 | 2.2M |
> | 6 | hermes | git.e0dcc39 | 300/500 | 60.0% | 783.1M | 14.6M | 797.7M | 46,916 | 2.7M |
> | 7 | deepseek-harness | 0.2.2rc2 | 224/500 | 44.8% | 771.4M | 14.4M | 785.8M | 46,102 | 3.5M |
> | 8 | codex | 0.172.0 | 220/500 | 44.0% | 794.6M | 14.5M | 809.2M | 46,814 | 3.7M |
>
> **run3 判断（回答运维问题）**：**需要排 run3**。论文口径要求 ≥3 轮报 mean±std + 配对检验（McNemar / Wilcoxon signed-rank），2 轮只能报差值无法算 std。run3 前置：① run2 eval 完成 ② 同一 repo_commit + 同 8 harness/版本/参数 ③ gw_proxy 健康 ④ pretrain step ≤7.4s。连跑时长估算：predict ~12h（run2 实测 ~6题/min×4000题）+ eval ~2h = ~14h。**不要自行启动 run3，等运维确认。**

> 🔄 **用户令 · 2026-11-29 — doubao-pro 8-way 复现重跑（run1 vs run2 对比）** · ⏳ 进行中（run2 predict 已启动 06:23）
>
> **目标**：对 11-27 已闭环的 8-way doubao-pro 结果做可复现性核查——完全相同的 8 harness/版本/参数/gw_proxy/评测协议重跑一遍，产出 run1 vs run2 逐路 Pass% 对比+逐题翻转矩阵。
>
> **8 harness 与版本（与 11-27 完全一致）**：cline 3.0.76（--compaction basic --thinking low，checkpoint 已关）· codex 0.172.0（Responses API）· opencode v1.19.6 · claude-code 2.1.332 · hermes git.e0dcc39 · pi 1.6.1 · deepseek-harness 0.2.2rc2 · zhulong(无policy)。模型=doubao-pro（gw_proxy 9090/9091/9092）。基准=SWE-bench Verified 500。
>
> **执行进度**：
> 1. ✅ 自检 PASS（gw_proxy×3 健康·0 失控进程·mem avail 1015G·load 22/224·pretrain step 6.93s ≤7.4s）
> 2. ✅ run1 保留：predictions_doubao_pro→_run1·8 progress→_run1·8 eval JSON→_run1·8 eval log dirs→_run1
> 3. ⏳ run2 predict 已启动（06:23·PREDICT_WORKERS=8·nice19·OMP_NUM_THREADS=8·8路×8worker=64并发）
> 4. ⬜ run2 eval（predict 全 8 路完成后，与 run1 同口径 resolved/500）
> 5. ⬜ 对比报告 reports/report_harness_doubao_pro_8way_repro_zh.html（逐路Pass%对比+逐题翻转矩阵+复现性结论）
>
> **run1 基准（resolved/500）**：pi331=66.2%·zhulong325=65.0%·opencode321=64.2%·cc316=63.2%·cline312=62.4%·hermes300=60.0%·dsh224=44.8%·codex220=44.0%
>
> **纪律**：run1 结果是基准，任何情况下不得覆盖/删除；run2 写入独立默认 dir；对比报告同时读 run1+run2；nice19+OMP≤8；pretrain step≤7.4s 监控。

> ✅ **用户令 · 2026-11-27 — opencode 降级 v1.19.6 + 8-way doubao-pro 评测** · ✅ 已闭环（02:13 Nov29）→ run1 基准已保留为 _run1 后缀
>
> **背景**：harness agent 在执行令 F 期间失控——花大量时间 debug opencode v2.4 的 `tools.edit()` bug 而不执行降级指令（令 G/H）。运维已手动 kill harness loop + cline 进程，stash opencode 仓库改动，opencode 回到 v1.19.6。
>
> **你接手后**：
> 1. 确认 opencode 版本 = v1.19.6（`opencode --version`）
> 2. 确认其他 6 个 harness 版本：cline 3.0.76 · codex 0.172.0 · cc 2.1.332 · dsh 0.2.2rc2 · pi 1.6.1 · hermes git.e0dcc39
> 3. 确认 gw_proxy 3 进程在运行（9090/9091/9092，doubao-pro key）；如果不在，用 `launch_doubao_7way.sh` 重启
> 4. **删除所有旧 doubao-pro predictions**（`predictions_doubao_pro/` 下所有文件）——因为这是升级后的重测，旧数据作废
> 5. **删除所有旧 progress 文件**（`reports/progress_doubao_pro_*.json`）
> 6. 用 `launch_doubao_7way.sh` 启动 7-way predict（doubao-pro，500 题 × 7 路）
> 7. cline 降本组合：`--compaction basic --thinking low`，checkpoint 已在源码关闭
> 8. predict 完成后 eval + 生成报告（`gen_report_doubao_pro_7way.py`）
> 9. 报告中包含各 harness 升级后的版本号，cline 显示为 zhulong(cline-patched)
>
> **纪律**：
> - 一次只做一个任务
> - **不要修 opencode v2.4 的 bug**——已降级到 v1.19.6，直接用
> - 不要 debug harness 版本问题——版本已由运维固定
> - 不碰 MM、不碰其他线
> - codex 0.172.0 用 Responses API，gw_proxy 已有翻译层，config.toml 已设 `wire_api="responses"`

> ✅ **用户令 · 2026-11-26 (E) — 停止 cline 重跑** · ✅ 已闭环
> ✅ **用户令 · 2026-11-25 (D) — 停止 SWE-bench MM** · ✅ 已闭环
> ✅ **用户令 · 2026-11-25 (C) — dsh SDK 恢复** · ✅ 已闭环（持久化到 /nas_train/app.e0031982/harness_work/dsh_sdk）
> ✅ **用户令 · 2026-11-25 (B) — agent-arena 签入** · ✅ 已闭环（33 scripts committed）
> ✅ **用户令 · 2026-11-25 (A) — doubao-pro 7-way 重测** · ✅ 已闭环（上一轮 7/7 complete，结果保留对照）
> ✅ **令 F/G/H 已被 11-27 令取代**（升级后重测 + opencode 降级，合并为 11-27 令）

## 📊 进度快照

PHASE:        11-29令08:2x 跑完r2→保存→起r3·run2 predict RUNNING(8路×8worker·06:23启动·808/4000~20.2%·ETA~18:00)
已完成:       11-29令09:0x全闭环(run1 report v2:改名+配置注+token效率分析)·11-29令08:0x全闭环(r1完整性核查PASS+run1单表报告)·TASK归档缩体46.8KB→36.2KB(09:0x+08:0x+11-27+11-25→ARCHIVE·under40KB红线✅)·run1全保留(_run1后缀)·run2 predict后台继续·repro生成器就绪(待run2 eval填充)·3run汇总生成器gen_report_doubao_pro_8way_3run.py已写+测试通过·launch_doubao_7way.sh改env-overridable(r3可写_run3目录)
当前动作:     监控run2 predict(不碰运行中predict·不起r3·不并行)·eval/3run生成器已就绪待predict完成
下一步:       run2 predict全8路完成→重命名default→_run2→eval(EVAL_TAG=doubao_pro_run2_/PRED_SUBDIR=predictions_doubao_pro_run2/RUN_ID_PREFIX=verified_full_run2·nice19/OMP8/CPU护栏)→生成repro报告→阶段B三重落盘→阶段C起r3(_run3)→3run汇总
阻塞:         无
ERROR_COUNT:  0
 体积: TASK=36.2KB(归档4块后·仍超32KB软限·下次再缩) / MEMORY≈26KB

> 📋 **run2-eval + run3 执行计划（08:2x令·待predict完成后执行·严格串行）**
> **阶段A收尾**：① run2 predict全8路各500(zhulong499?)完成 ② 重命名 default→_run2：`mv predictions_doubao_pro predictions_doubao_pro_run2` + `progress_doubao_pro_<h>.json→_run2` ③ eval每路：`cd swebench_verified_full && EVAL_TAG=doubao_pro_run2_ PRED_SUBDIR=predictions_doubao_pro_run2 RUN_ID_PREFIX=verified_full_run2 MODEL_SUFFIX=doubao-seed-2.0-pro-cloud nice -n19 OMP_NUM_THREADS=8 python3 run_verified_full.py eval --harness <h>`(CPU>8000%即kill·eval题重eval) ④ `python3 gen_report_doubao_pro_8way_repro.py` 生成r1vsr2对比(翻转矩阵+McNemar) ⑤ commit `harness: 11-29令 r2 done`
> **阶段B三重落盘**：① git入reports/+run/harness/reports/+gen_report_*.py(`git add -- <路径>`) ② predictions打包到/nas_train/app.e0031982/harness_work/附sha256+文件数 ③ sidecar gw_proxy_usage_20261129.jsonl追加+mtime/行数 ④ 四证自检(r1 7×500+zhulong499 / r2对账 / 8路evalJSON与report一致 / 归档包sha256可校验)→commit `harness: 11-29令 r2 saved`
> **阶段C起r3**：前置逐条打勾(r2进程全退出`pgrep -f doubao_pro_run2`无输出+r2 eval完成+四证全过+r3目录空+同版本/参数+gw_proxy健康+0个429+pretrain step≤7.4s+mem/磁盘够)→`PRED_SUBDIR=predictions_doubao_pro_run3 EVAL_TAG=doubao_pro_run3_ RUN_ID_PREFIX=verified_full_run3 bash launch_doubao_7way.sh`(predict→eval同口径→同样三重落盘)→`python3 gen_report_doubao_pro_8way_3run.py`(主表run1/run2/run3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json)→commit `harness: 11-29令 3run summary`
> 🔒 严格串行：r3起跑唯一判据=r2进程全退出+r2 eval完成+四证全过。🚫不并行·🚫不预启动·🚫不省时间开重叠。pretrain step超7.4s则推迟r3报给运维。
  🔔 心跳 2026-11-29 08:13: 08:2x令执行中·自检PASS(gw_proxy×3健康PID3825139/3825169/3825803·port9090/9091/9092均HTTP200·mem avail1011G·load25.25/224~11%·0失控eval/predict进程·pretrain step6.93s≤7.4s✅余量薄·/nas_train23T可用·/tmp64G可用)·run2 predict RUNNING 619/4000~15.5%(cline82/codex80/opencode89/cc85/hermes68/pi82/dsh71/zhulong62·均/500·0infra·0timeout·8路predict进程全活API-bound cpu<1%)·run1基准intact(7×500+zhulong499·8evalJSON_run1全验)·eval/3run生成器+launch env-override(PRED_SUBDIR/EVAL_TAG/RUN_ID_PREFIX)已就绪·run2-eval+r3执行计划已写MEMORY(待predict完成→重命名default→_run2→eval→repro报告→阶段B三重落盘→阶段C起r3)·不起r3·不并行·待predict完成·WAITING=0

  🔔 心跳 2026-11-29 08:52: 08:2x令执行中(阶段A·run2 predict)·自检PASS(gw_proxy×3健康PID3825139/3825169/3825803·0失控进程·max harness CPU=opencode261%=2.6核远低8000%kill线·mem avail1010G·load27.6/224~12%·pretrain step6.93s≤7.4s✅)·run2 predict RUNNING 808/4000~20.2%(cline108/codex101/opencode110/pi106/cc114/hermes91/dsh90/zhulong79·均/500·0infra·8路predict进程全活API-bound)·run1基准intact·TASK归档缩体46.8KB→36.2KB(09:0x+08:0x+11-27+11-25→ARCHIVE「归档2026-11-29」节·under40KB红线✅)·09:0x+08:0x已在TASK标✅pointer·git 0ahead/0behind全同步·不起r3·不并行·待predict完成·WAITING=0
  🔔 心跳 2026-11-29 08:35: ✅ 09:0x令(run1 report v2)DONE·改名cline-patched(DISPLAY字典已改)·补配置信息表(thinking low/none·compaction basic·checkpoint已关·policy有/无·版本3.0.76/3.0.29/v1.19.6·来源run_single.py L106-142+run_harness.py L192-300)·token效率分析段(小表input/题output/题in:out calls/题 in/call out/call Pass@1+4结论:①token差异由API调用次数驱动非单次膨胀[有数据支撑]②in:out比一致52-55x[有数据支撑]③为何调用翻倍BLOCKED无per-turn trace[无法判断]④McNemar p=0.061/0.215/0.635均不显著[有数据支撑])·HTML 8873B·0外链0script✅·run2 predict未打断(8路全活RUNNING)·analyze_token_efficiency.py分析脚本已留·08:2x令(run2→r3)继续执行·WAITING=0
  🔔 心跳 2026-11-29 08:30: 08:2x令执行中(阶段A·run2 predict)·自检PASS(gw_proxy×3健康PID3825139/3825169/3825803·port9090/9091/9092均HTTP200·0失控进程·max harness CPU=dsh-sdk47.5%远低8000%kill线·mem avail1011G·load23.91/224~11%·pretrain step6.92s≤7.4s✅)·run2 predict RUNNING 670/4000~16.75%(cline90/codex86/opencode95/cc95/hermes74/pi88/dsh75/zhulong67·均/500·0errors·0个429/quota·8路predict进程全活API-bound)·run1基准intact(predictions_run1 500×7+499zhulong·8evalJSON_run1全验·8progress_run1全在)·生成器就绪(gen_report_doubao_pro_8way_repro.py 13540B+gen_report_doubao_pro_8way_3run.py 14067B+gen_report_doubao_pro_8way_run1.py 7580B·launch_doubao_7way.sh env-overridable供r3)·run2 eval JSON尚未生成(predict未完成)·run3 dir不存在(正确·未预启动)·串行纪律:不起r3·不并行·待run2 predict完成→eval→repro报告→阶段B三重落盘→四证→r3·ETA predict~18:30·WAITING=0

  🔔 心跳 2026-11-29 07:53: 08:2x令执行中·自检PASS(gw_proxy×3健康PID3825139/3825169/3825803·mem avail1010G·load23.35/224~10%·pretrain_launcher140%=1.4核非本线未触碰·/nas_train23T可用·/tmp64G可用)·run2 predict RUNNING 573/4000~14.3%(cline77/codex75/opencode82/pi76/cc78/hermes64/dsh65/zhulong56·均/500·0infra·9路predict进程全活·ETA~18:00)·run1基准intact(8evalJSON_run1全验)·本轮prep: gen_report_doubao_pro_8way_3run.py新写+测试通过(run1 token精确对账pi689.1M/codex794.6M·run2/run3占位pending)·gen_report_doubao_pro_8way_repro.py改robust(读_run2或默认)·launch_doubao_7way.sh改env-overridable(PRED_SUBDIR/EVAL_TAG/RUN_ID_PREFIX可覆盖·默认不变·供r3写_run3)·run2-eval+r3执行计划已写MEMORY·不起r3·不并行·待predict完成·WAITING=0
  🔔 心跳 2026-11-29 07:30: 唤醒核查PASS·run2 predict RUNNING 403/4000~10.1%(cline53/codex51/opencode56/pi54/cc57/hermes46/dsh45/zhulong39·均/500·0infra/0timeout·ETA~18:00)·gw_proxy×3健康(PID3825139/3825169/3825803)·8路predict进程全活(API-bound cpu<1%·rss~15-32MB)·mem avail1011G·load22.29/224~10%·0失控进程·0个429/quota日志·run1 eval基准全8路verified intact(cline312/500·codex220/497·opencode321/499·pi331/500·cc316/500·hermes300/497·dsh224/490·zhulong325/494)·pretrain step6.97s≤7.4s✅·repro报告生成器就绪(待run2 eval后填充)·repro run2 进度：全8路 predict RUNNING·WAITING=0
  🔔 心跳 2026-11-29 07:26: 唤醒核查PASS·run2 predict RUNNING 371/4000~9.3%(cline48/codex48/opencode52/pi50/cc52/hermes43/dsh42/zhulong36·均/500·0infra/0timeout·empty_patch=0/371·ETA~18:00)·gw_proxy×3健康(PID3825139/3825169/3825803)·8路predict进程全活(API-bound cpu<5%·rss~15-32MB)·mem avail1012G·load23.48/224~10.5%·0失控进程·0个429/quota日志·run1 eval基准全8路verified intact(cline312/codex220/opencode321/pi331/cc316/hermes300/dsh224/zhulong325)·repro报告生成器就绪(待run2 eval后填充)·repro run2 进度：全8路 predict RUNNING·WAITING=0
  🔔 心跳 2026-11-29 07:20: 唤醒核查PASS·run2 predict RUNNING 350/4000~8.8%(cline45/codex46/opencode48/pi46/cc50/hermes41/dsh40/zhulong34·均/500·0infra/0timeout·empty_patch=0/350·ETA~18:00)·gw_proxy×3健康(PID3825139/3825169/3825803)·8路predict进程全活(API-bound cpu<1%·rss~32MB·8路×8worker=64并发)·mem avail1012G·load23.6/224~11%·0失控进程·8文件含429/quota关键词均为瞬时重试成功(非真infra·patch均非空)·run1基准全8路predictions_run1 500/500×7+499zhulong完整·repro报告生成器就绪(待run2 eval后填充)·repro run2 进度：全8路 predict RUNNING·WAITING=0
  🔔 心跳 2026-11-29 07:16: 唤醒核查PASS·run2 predict RUNNING 325/4000~8.1%(cline42/codex42/opencode45/pi44/cc45/hermes37/dsh37/zhulong33·均/500·0infra/0timeout·codex quota=7/pi quota=2均瞬时重试成功·ETA~18:00)·gw_proxy×3健康(PID3825139/3825169/3825803)·8路predict进程全活(API-bound cpu<1%·rss~32MB)·mem avail1012G·load24/224~11%·0失控进程·run1基准全8路predictions_run1 500/500×7+499zhulong完整·pretrain load正常非本线未触碰·repro报告生成器就绪(待run2 eval后填充)·repro run2 进度：全8路 predict RUNNING·WAITING=0
  🔔 心跳 2026-11-29 07:11: 唤醒核查PASS·run2 predict RUNNING 298/4000~7.5%(cline38/codex38/opencode42/pi42/cc42/hermes34/dsh33/zhulong29·均/500·0errors·ETA~18:00)·gw_proxy×3健康(PID3825139/3825169/3825803·HTTP403=alive)·8路predict进程全活(API-bound cpu<2%·rss~32MB)·mem avail~1011G·load23.5/224~10.5%·0失控进程·run1基准全8路evalJSON已验证完整(pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220·predictions_run1 500×7+499zhulong)·pretrain line top CPU 140%=1.4核非本线未触碰·repro报告生成器就绪(待run2 eval后填充)·repro run2 进度：全8路 predict RUNNING·WAITING=0
  🔔 心跳 2026-11-29 07:05: 唤醒自检PASS(gw_proxy×3健康PID3825139/3825169/3825803·port9090/9091/9092均HTTP200·0失控eval/predict进程·8路predict进程全活CPU0-0.6%等待API I/O·rss32MB·mem avail1013G·load26/224~12%·pretrain step6.95s≤7.4s·0error/quota)·run2 predict进度:cline29/codex28/opencode34/pi33/cc33/hermes28/dsh20/zhulong20(均/500·0errors·共225/4000·219非空patch/6空patch正常·ETA~18:00)·repro报告生成器gen_report_doubao_pro_8way_repro.py就绪(待run2 eval后填充)·repro run2 进度：全8路 predict RUNNING·WAITING=0
  🔔 心跳 2026-11-29 06:53: 唤醒自检PASS(gw_proxy×3健康PID3825139/3825169/3825803·0失控eval/predict进程·mem avail1013G·load26/224~12%·8路predict进程全活API-bound cpu<1%·pretrain_launcher131%=1.3核非本线未触碰)·git fetch+sync origin(ahead0/behind0)·run2 predict RUNNING(8路x8worker·06:23启动·共155/4000·0errors)·run1基准全保留(8evalJSON_run1+8progress_run1+8evallogdirs_run1+predictions_run1 500/500×7+499zhulong)·repro报告生成器gen_report_doubao_pro_8way_repro.py就绪(读run1+run2 eval JSON·待run2 eval后填充)·ETA~19:00·repro run2 进度: cline16/codex18/opencode28/pi23/cc23/hermes19/dsh14/zhulong14(均/500)
  🔔 心跳 2026-11-29 06:45: 唤醒自检PASS(gw_proxy×3健康PID3825139/3825169/3825803·port9090/9091/9092均HTTP200·0失控eval/predict进程·8路predict进程全活CPU0-3%等待API I/O·mem avail1014G·load25.8/224~12%·pretrain step6.93s≤7.4s)·run2 predict进度:cline11/codex12/opencode17/pi14/cc14/hermes14/dsh12/zhulong11(均/500·0errors·ETA~19:00)·stale非后缀evalJSON已清除(8个)·repro报告生成器gen_report_doubao_pro_8way_repro.py已就绪(占位HTML已生成4692B·待run2 eval完成后重跑自动填充)·repro run2 进度：全8路 predict RUNNING
  🔔 心跳 2026-11-29 06:25: 11-29令执行中·自检PASS(gw_proxy×3健康·0失控进程·mem avail1015G·load22/224·pretrain step6.93s≤7.4s✅头寸薄)·run1已保留(predictions→_run1+8progress→_run1+8evalJSON→_run1+8evallogdirs→_run1)·run2 predict已启动(06:23·PREDICT_WORKERS=8·nice19·OMP8·8路全部pending=500·cline+cc已出首patch502B)·repro run2 进度：8路刚启动·WAITING=0
  🔔 心跳 2026-11-29 05:01: 唤醒自检PASS(gw_proxy×3健康PID3990243/3990275/3990288·0失控eval进程·0运行中predict/eval作业·mem avail1016G·load24.58/224~11%·2个opencode serve残留低CPU1.7%/0.2%未达8000%kill线·高CPU/RSS进程均为pretrain线未触碰)·git fetch+sync origin(ahead0/behind0·MEMORY/TASK/report无未提交改动)·报告确认存在(report_harness_doubao_pro_7way_swebench_tb_zh.html·7648B)·11-27令全闭环·待运维下一令·WAITING=1
  🔔 心跳 2026-11-29 04:43: 唤醒自检PASS(gw_proxy×3健康PID3990243/3990275/3990288·0失控eval进程·0运行中predict/eval作业·mem avail1021G·load23.31/224~10%·CPU~90%idle)·高CPU/RSS进程均为pretrain线(pt_data_worker~87G×8+pretrain python~21G×8,非本线,未触碰)·git fetch+sync origin(ahead0/behind0·MEMORY/TASK/report无未提交改动)·报告确认存在(report_harness_doubao_pro_7way_swebench_tb_zh.html·7648B)·11-27令全闭环·待运维下一令·WAITING=1
  🔔 心跳 2026-11-29 04:25: 唤醒自检PASS(gw_proxy×3健康PID3990243/3990275/3990288·0失控eval进程·0运行中predict/eval作业·mem avail1023G·load22.75/224~10%·CPU90.9%idle)·高CPU/RSS进程均为pretrain线(pt_data~87G×8+pretrain_launcher~21G×8,非本线,未触碰)·git fetch+sync origin(ahead0/behind0·MEMORY/TASK/report无未提交改动)·报告确认存在(report_harness_doubao_pro_7way_swebench_tb_zh.html·7648B)·11-27令全闭环·待运维下一令·WAITING=1
  🔔 心跳 2026-11-29 03:50: 唤醒自检PASS(gw_proxy×3健康PID3990243/3990275/3990288·0失控eval进程·mem avail1023G·load22.75/224~10%·CPU88.3%idle·pretrain_launcher140%=1.4核非本线)·git fetch+sync origin(ahead0/behind0·harness无未提交改动)·报告确认存在(report_harness_doubao_pro_7way_swebench_tb_zh.html·7648B)·11-27令全闭环·待运维下一令·WAITING=1
  🔔 心跳 2026-11-29 03:33: 唤醒自检PASS(gw_proxy×3健康PID3990243/3990275/3990288·0失控eval进程·mem avail1022G·load21/224~9%·CPU90%idle·pretrain_launcher140%=1.4核非本线)·git fetch+sync origin(ahead0/behind0·harness无未提交改动)·报告确认存在(report_harness_doubao_pro_7way_swebench_tb_zh.html·7648B)·11-27令全闭环·待运维下一令·WAITING=1
  🔔 心跳 2026-11-29 02:56: 唤醒自检PASS(gw_proxy×3健康PID3990243/3990275/3990288·0失控eval进程·mem avail1023G·load25/224~11%)·git fetch+sync origin(ahead0·MEMORY/TASK无未提交改动)·最终报告确认存在(doc/BaiZe-ISEDA2027/reports/report_harness_doubao_pro_7way_swebench_tb_zh.html·commit44f693f090)·全8路Pass%(resolved/500): pi331=66.2%·zhulong325=65.0%·opencode321=64.2%·cc316=63.2%·cline-patched312=62.4%·hermes300=60.0%·dsh224=44.8%·codex220=44.0%·待运维下一令·WAITING=1
  🔔 心跳 2026-11-29 02:33: 唤醒自检PASS(gw_proxy×3健康·0失控eval进程·mem avail1023G·load24/224~11%)·11-27令全8路eval+报告已闭环(commits已push)·待运维下一令·WAITING=1
  🔔 心跳 2026-11-29 01:14: 资源自检PASS·opencode eval DONE✅(01:07,resolved=321)·zhulong predict 499/500✅→eval RUNNING 120/494

  🔧 parse_eval路径bug(已修复): run_verified_full.py:43 EVAL_LOG_ROOT原为logs/run_evaluation,但swebench实际写入logs/evaluation。旧路径只有kimi/glm53模型目录,parse_eval的fallback glob `*/<iid>/report.json`误用旧模型结果→所有eval JSON结果错误。修复:EVAL_LOG_ROOT改为logs/evaluation。已重解析5路(cline/cc/codex/dsh/hermes),pi eval在跑(用旧代码),pi_reparse_watch(PID157685)待pi eval完成后自动重解析。opencode/zhulong eval-watcher将启动新Python进程,自动用修复后代码。
  🔧 opencode 0-patch根因(已修复): OpencodeDriver代码为v2.4.1编写(无--dir),但v1.19.6需要--dir<workdir>才能编辑目标repo文件。修复=加回--dir(commit f154c8ba50)。smoke test验证:astropy__astropy-12907产生502B patch。
  SWE-bench Verified Pass% (doubao-pro 上一轮v1.18.27, 保留对照): opencode323/500=64.6%·cline321/500=64.2%·hermes302/500=60.4%·cc297/500=59.4%·pi270/500=54.0%·codex218/500=43.6%·dsh130/500=26.0%
  SWE-bench Verified Pass% (doubao-pro 本轮v1.19.6, 全8路eval DONE, Pass%=resolved/500): pi331/500=66.2%·zhulong(no policy)325/500=65.0%·opencode321/500=64.2%·cc316/500=63.2%·cline-patched312/500=62.4%·hermes300/500=60.0%·dsh224/500=44.8%·codex220/500=44.0%
  ⚠️ 旧eval JSON值(已被覆盖,记录供对比): cline355/499·cc273/500·codex289/497·dsh200/490·hermes0/497——均为kimi旧结果被误用,非doubao-pro真实值

## 启动说明（首次唤醒）

1. **先读** `BAIZE_HARNESS_TASK.md` 全文。
2. **第一条命令**：`ls -la /nas_train/app.e0031982/harness/` —— 看清**有哪些 harness、各自什么形态**。
3. ⚠️ **不许猜**；**每条结论贴 `路径:行号` 原文**。

## 关键路径速查

- **harness 源码**：`/nas_train/app.e0031982/harness/`
- **产物目录**：`doc/BaiZe-ISEDA2027/run/harness/`
- **doubao-pro 启动脚本**：`run/harness/launch_doubao_7way.sh`
- **doubao-pro 预测目录**：`run/harness/swebench_verified_full/predictions_doubao_pro/`
- **报告生成器**：`run/harness/gen_report_doubao_pro_7way.py`
- **agent-arena 仓库**：`/nas_train/app.e0031982/code/agent-arena`（脚本权威源）
- **token sidecar**：`/tmp/gw_proxy_usage.jsonl`
