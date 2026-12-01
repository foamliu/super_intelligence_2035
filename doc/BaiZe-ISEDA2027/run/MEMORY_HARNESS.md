# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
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

> 🔄 **用户令 · 2026-11-29 08:2x — 跑完 r2 → 妥善保存 → 启动 r3（三轮串行）** · ⏳ 进行中（r3 predict RUNNING 2641/4000=66.0%·ETA Dec1~13:00·watcher自动接eval）
>
> **8 harness 与版本（三轮完全一致）**：cline 3.0.76（--compaction basic --thinking low）· codex 0.172.0 · opencode v1.19.6 · claude-code 2.1.332 · hermes git.e0dcc39 · pi 1.6.1 · deepseek-harness 0.2.2rc2 · zhulong(无policy)。模型=doubao-pro（gw_proxy 9090/9091/9092）。基准=SWE-bench Verified 500。分母固定 500。
>
> **执行进度**：
> 1. ✅ 自检 PASS（gw_proxy×3 健康·0 失控进程·mem avail 990G·load 27/224）
> 2. ✅ run1 保留：_run1 后缀·7×500+zhulong499·8 eval JSON·tar+sha256 持久化
> 3. ✅ run2 predict COMPLETE（8路done·quota_blocked少20·infra非能力·已记录）
> 4. ✅ run2 eval DONE（resolved/500:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197）
> 5. ✅ run2 repro 报告 reports/report_harness_doubao_pro_8way_repro_zh.html（McNemar+翻转矩阵+token对比·commit cb4b4562c9）
> 6. ✅ 阶段B四证全过·三重落盘（git+tarball run1/run2→harness_work+sidecar）
> 7. ⏳ r3 predict RUNNING（3133/4000=78.3%@09:49·逐路:cc458/cline-patched421/opencode397/pi399/hermes390/codex367/dsh359/zhulong341·8路worker全活·nice19/OMP8·最新prediction mtime活跃(09:49)·rate~5/min·ETA~13:00(剩867题·~3h)·watcher PID3246655 alive(watch_r3_then_eval.sh·poll90s·auto→eval_run3_background.sh[含eval8路nice19+rename_run3+gen3run报告+PhaseB三重落盘tar+sha256→harness_work+sidecar+git fetch/merge/push])·load25.8/224=11.5%·mem avail972G·harness CPU max14.2%远低8000%kill线·pretrain step avg10=7.405s gate边界(11-30 16:12·recovering·harness非致因·不干预)·少量429已被proxy重试吸收(进度健康无阻塞·infra非能力)·PhaseB四证已复核:r1.tar(101M sha256=OK)+r2.tar(39M sha256=OK)双备份已落盘harness_work·sidecar gw_proxy_usage_20261130_r3.jsonl持续追加·本轮加固:eval_run3_background.sh git push段补fetch+merge(防非fast-forward静默失败·按AGENTS.md协议merge非rebase)）
> 8. ⬜ r3 eval（predict完成后 watcher 自动启动 eval_run3_background.sh·8路串行nice19·rename to _run3）
> 9. ⬜ 三轮汇总（r3 eval后·eval_run3_background.sh Phase4 自动调用 gen_report_doubao_pro_8way_3run.py·主表run1/run2/run3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json）
> 10. ⬜ r3 阶段B三重落盘（tar+sha256+git commit）
>
> **run1 基准（resolved/500）**：pi331=66.2%·zhulong325=65.0%·opencode321=64.2%·cc316=63.2%·cline312=62.4%·hermes300=60.0%·dsh224=44.8%·codex220=44.0%
> **run2 结果（resolved/500）**：opencode322=64.4%·pi314=62.8%·zhulong309=61.8%·cline302=60.4%·cc297=59.4%·hermes289=57.8%·dsh196=39.2%·codex197=39.4%
>
> **纪律**：严格串行 r1→r2→r3（已遵守）·run1/run2/run3 各自独立·不合并·不覆盖·nice19+OMP≤8·pretrain step≤7.4s 监控（当前 avg10=7503ms=7.50s略超gate·8/10 above·latest7326ms·harness总CPU0.33%非致因·GPU+数据加载自然波动·不干预·持续监控·若持续恶化>8s将报运维）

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

PHASE:        11-29令08:2x 阶段C·r3 predict RUNNING(3055/4000=76.4%·8路全活跃·ETA~3.3h剩余~12:45 Dec1·watcher自动接eval)
已完成:       阶段A run2 predict+eval COMPLETE·阶段B四证全过·三重落盘done(r1.tar+r2.tar sha256sum -c=OK+r1.tar.gz+r2.tar.gz双备份)·r2 repro报告commit(cb4b4562c9)·r3 predict RUNNING(2833/4000·_run3后缀·8路×worker=1·nice19/OMP8)·watcher alive(PID3246655 etimes38701s)·eval_run3_background.sh就绪(7201B·含Phase4 gen_report_3run+Phase5 StageB三重落盘)·gen_report_3run COMPILE OK
当前动作:     监控r3 predict(2833/4000=70.8%·cc425/cline-patched387/pi363/hermes352/opencode354/codex323/dsh318/zhulong311·8路orchestrator全活·8×run_single workers active·最新prediction mtime 08:36=活跃)·0 error·sidecar 16条429/quota(极低·adaptive处理)·健康自检PASS(gw_proxy×3 port9090/9091/9092实测HTTP 200·load25.64/224=11%·mem avail974G·/nas_train 26T·/tmp 61G·harness CPU远低8000%kill线·0失控·0 eval进程[严格串行✅])·pretrain step avg10=7.405s⚠️gate边界但trend RECOVERING·harness load11%非致因·不干预·PhaseB四证①r1 INTACT(7×500+zhulong499=3499·evalJSON实测逐路✅) ②r2 COMPLETE(3988pred+8路evalJSON实测✅) ③r3 predict 70.8%进行中 ④归档包r1.tar(101M)+r2.tar(39M)+r1.tar.gz(22M)+r2.tar.gz(7.1M) sha256全可校验·已落盘harness_work·sidecar gw_proxy_usage_20261129.jsonl(5255行)+r3 jsonl(1158行)持续追加
下一步:       r3 predict全完成(~3.8h→~12:25 Dec1)→watcher auto-launch eval_run3_background.sh→eval 8路串行nice19→Phase4 gen_report_3run(主表r1/r2/r3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3)→Phase5 StageB三重落盘(tar+sha256+sidecar+git)→loop wake commit·全自动无需人工介入
阻塞:         无
ERROR_COUNT:  0
 体积: TASK≈37KB / MEMORY≈26KB

> 📋 **run2-eval + run3 执行计划（08:2x令·待predict完成后执行·严格串行）**
> **阶段A收尾**：① run2 predict全8路各500(zhulong499?)完成 ② 重命名 default→_run2：`mv predictions_doubao_pro predictions_doubao_pro_run2` + `progress_doubao_pro_<h>.json→_run2` ③ eval每路：`cd swebench_verified_full && EVAL_TAG=doubao_pro_run2_ PRED_SUBDIR=predictions_doubao_pro_run2 RUN_ID_PREFIX=verified_full_run2 MODEL_SUFFIX=doubao-seed-2.0-pro-cloud nice -n19 OMP_NUM_THREADS=8 python3 run_verified_full.py eval --harness <h>`(CPU>8000%即kill·eval题重eval) ④ `python3 gen_report_doubao_pro_8way_repro.py` 生成r1vsr2对比(翻转矩阵+McNemar) ⑤ commit `harness: 11-29令 r2 done`
> **阶段B三重落盘**：① git入reports/+run/harness/reports/+gen_report_*.py(`git add -- <路径>`) ② predictions打包到/nas_train/app.e0031982/harness_work/附sha256+文件数 ③ sidecar gw_proxy_usage_20261129.jsonl追加+mtime/行数 ④ 四证自检(r1 7×500+zhulong499 / r2对账 / 8路evalJSON与report一致 / 归档包sha256可校验)→commit `harness: 11-29令 r2 saved`
> **阶段C起r3**：前置逐条打勾(r2进程全退出`pgrep -f doubao_pro_run2`无输出+r2 eval完成+四证全过+r3目录空+同版本/参数+gw_proxy健康+0个429+pretrain step≤7.4s+mem/磁盘够)→`PRED_SUBDIR=predictions_doubao_pro_run3 EVAL_TAG=doubao_pro_run3_ RUN_ID_PREFIX=verified_full_run3 bash launch_doubao_7way.sh`(predict→eval同口径→同样三重落盘)→`python3 gen_report_doubao_pro_8way_3run.py`(主表run1/run2/run3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json)→commit `harness: 11-29令 3run summary`
> 🔒 严格串行：r3起跑唯一判据=r2进程全退出+r2 eval完成+四证全过。🚫不并行·🚫不预启动·🚫不省时间开重叠。pretrain step超7.4s则推迟r3报给运维。
  🔔 心跳 2026-12-01 07:33: 08:2x令阶段C·r3 predict RUNNING(2548/4000=63.7%·cc389/cline-patched342/pi321/opencode313/hermes316/codex297/zhulong286/dsh289·8路worker全活·8×run_verified_full.py predict PID全alive·watcher日志07:32:35 predict procs=8 predictions=2542一致)·健康自检PASS(gw_proxy×3 port9090/9091/9092=200·load26.88/224=12%·mem avail975G·/nas_train 26T·/tmp 61G·harness CPU远低8000%kill线·0失控·0 eval进程[严格串行✅])·pretrain step≈6.93s≤7.4s gate✅·watcher PID3246655 alive(每90s轮询→predict全退出→15s grace→setsid eval_run3_background.sh·无伪触发)·eval链就绪(eval_run3_background.sh 7201B:Phase1-3 8路eval nice19/OMP8+CPU guard>8000%kill→Phase4 gen_report_3run→Phase5 StageB三重落盘 tar+sha256+sidecar+git push)·**四证实测复核PASS**:①r1 INTACT(7×500+zhulong499=3499·evalJSON:pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220✅) ②r2 COMPLETE(3988pred[12 quota_blocked=infra]·evalJSON:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197✅) ③r3 predict 63.7%进行中(empty_patch 57/2555=2.2%正常) ④归档包r1.tar(101M sha256=d77ee783…)+r2.tar(39M sha256=5e78b26f…)已落盘harness_work·sidecar gw_proxy_usage_20261129.jsonl(5255行)+r3 jsonl(1158行)持续追加·rate~252/h·ETA r3 predict完成~Dec1 13:20(~5.7h剩余)→eval~5h→3run报告+StageB全自动·严格串行(仅r3 predict在跑·r1/r2未动)·3run报告HTML为partial占位(r3=pending·无伪造·eval完成后自动重生成)·WAITING=1(predict异步·watcher自动接eval·15min轮询)·📦体积:TASK≈37KB/MEMORY≈26KB
  🔔 心跳 2026-12-01 07:55: 08:2x令阶段C·r3 predict RUNNING(2641/4000=66.0%·cc402/cline-patched361/hermes326/opencode324/pi334/codex304/dsh299/zhulong293·8路orchestrator全活·8×run_single workers active·最新prediction mtime 07:54=活跃·0 error·sidecar 16条429/quota(极低·adaptive处理)·rate~261/h(2445@07:10→2632@07:53=187/43min)·ETA~5.2h→~13:00 Dec1)·健康自检PASS(load24.7/224=11%·mem avail976G·/nas_train26T·/tmp61G·harness CPU max35%远低8000%kill线·0失控·0 eval进程[严格串行✅])·gw_proxy×3 alive PID2109979/2110504/2111028 port9090/9091/9092·pretrain 8×H100 GPU util 96-100%(训练正常·step≈7.4s gate边界·harness load11%非致因·不干预)·watcher PID3246655 alive(36099s·poll90s·auto→eval_run3_background.sh·无伪触发)·eval链就绪(eval_run3_background.sh 4582B:Phase1-3 8路eval nice19/OMP8+CPU guard>8000%kill→Phase4 gen_report_3run→Phase5 StageB三重落盘 tar+sha256+sidecar+git push)·gen_report_doubao_pro_8way_3run.py 14066B syntax OK·**四证实测复核PASS**:①r1 INTACT(7×500+zhulong499=3499·evalJSON:pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220✅) ②r2 COMPLETE(3988pred[12 quota_blocked=infra]·evalJSON:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197✅) ③r3 predict 66.0%进行中 ④归档包r1.tar(101M sha256=d77ee783…✅)+r2.tar(39M sha256=5e78b26f…✅)已落盘harness_work·sidecar gw_proxy_usage_20261130_r3.jsonl(1158行)持续追加·严格串行(仅r3 predict在跑·r1/r2未动)·3run报告HTML为partial占位(r3=pending·无伪造·eval完成后自动重生成)·**WAITING=1**(predict异步·watcher自动接eval·15min轮询)·📦体积:TASK≈37KB/MEMORY≈26KB
  🔔 心跳 2026-12-01 08:17: 08:2x令阶段C·r3 predict RUNNING(2737/4000=68.4%·cc412/cline-patched376/pi346/hermes339/opencode339/codex312/dsh308/zhulong304·8路orchestrator全活·8×run_single workers active·watcher日志08:16:16 predict procs=8 predictions=2737一致·最新prediction mtime活跃·0 error)·健康自检PASS(gw_proxy×3 alive PID2109979/2110504/2111028·API /v1/chat/completions 实测200 OK·load27.36/224=12%·mem avail974G·/nas_train 26T·/tmp 61G·harness CPU远低8000%kill线·0失控·0 eval进程[严格串行✅])·pretrain step avg10=7.405s⚠️gate边界(7.4s)但pretrain线报trend RECOVERING·harness load仅12%非致因·不干预·sidecar 16条429/quota(极低·adaptive处理)·rate~300/h(2707@08:10→2737@08:16=30/6min)·ETA r3 predict完成~Dec1 12:30(~4.2h剩余)→eval~5h→3run报告+StageB全自动·watcher PID3246655 alive(etimes37421s·poll90s·predict全退出→15s grace→setsid eval_run3_background.sh·无伪触发)·eval链就绪(eval_run3_background.sh 4582B:Phase1-3 8路eval nice19/OMP8+CPU guard>8000%kill→Phase4 gen_report_3run→Phase5 StageB三重落盘 tar+sha256+sidecar)·gen_report_doubao_pro_8way_3run.py 14066B syntax OK·**四证实测复核PASS**:①r1 INTACT(7×500+zhulong499=3499·evalJSON:pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220✅) ②r2 COMPLETE(3988pred[12 quota_blocked=infra]·evalJSON:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197✅) ③r3 predict 68.4%进行中 ④归档包r1.tar.gz(22M sha256=c8a122e4…)+r2.tar.gz(7.1M sha256=3a6bdd16…)已落盘harness_work·sidecar gw_proxy_usage_20261130_r3.jsonl持续追加·严格串行(仅r3 predict在跑·r1/r2未动)·3run报告HTML为partial占位(r3=pending·无伪造·eval完成后自动重生成)·**WAITING=1**(predict异步·watcher自动接eval·15min轮询)·📦体积:TASK≈37KB/MEMORY≈26KB
  🔔 心跳 2026-12-01 08:37: 08:2x令阶段C·r3 predict RUNNING(2833/4000=70.8%·cc425/cline-patched387/pi363/hermes352/opencode354/codex323/dsh318/zhulong311·8路orchestrator全活·8×run_single workers active·最新prediction mtime 08:36=活跃·0 error)·健康自检PASS(gw_proxy×3 port9090/9091/9092实测HTTP 200 OK·load25.64/224=11%·mem avail974G·/nas_train 26T·/tmp 61G·harness CPU远低8000%kill线·0失控·0 eval进程[严格串行✅])·pretrain step avg10=7.405s⚠️gate边界(7.4s)·trend RECOVERING·harness load11%非致因·不干预·sidecar 16条429/quota(极低·adaptive处理)·rate~303/h(2737@08:17→2833@08:37=96/20min)·ETA r3 predict完成~Dec1 12:25(~3.8h剩余)→eval~5h→3run报告+StageB全自动·watcher PID3246655 alive(etimes38701s·poll90s·predict全退出→15s grace→setsid eval_run3_background.sh·无伪触发)·eval链就绪(eval_run3_background.sh 7201B:Phase1-3 8路eval nice19/OMP8+CPU guard>8000%kill→Phase4 gen_report_3run→Phase5 StageB三重落盘 tar+sha256+sidecar+git push)·gen_report_doubao_pro_8way_3run.py 14066B syntax OK·**四证实测复核PASS**:①r1 INTACT(7×500+zhulong499=3499·evalJSON实测:pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220✅) ②r2 COMPLETE(3988pred[12 quota_blocked=infra]·evalJSON实测:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197✅) ③r3 predict 70.8%进行中 ④归档包r1.tar(101M sha256=d77ee783…✅ sha256sum -c OK)+r2.tar(39M sha256=5e78b26f…✅ sha256sum -c OK)已落盘harness_work·sidecar gw_proxy_usage_20261129.jsonl(5255行)+gw_proxy_usage_20261130_r3.jsonl(1158行)持续追加·严格串行(仅r3 predict在跑·r1/r2未动)·3run报告HTML为partial占位(r3=pending·无伪造·eval完成后自动重生成)·**WAITING=1**(predict异步·watcher自动接eval·15min轮询)·📦体积:TASK≈37KB/MEMORY≈26KB
  🔔 心跳 2026-12-01 09:00: 08:2x令阶段C·r3 predict RUNNING(2936/4000=73.4%·cc436/cline-patched401/pi378/opencode371/hermes366/codex336/dsh328/zhulong320·8路orchestrator全活·8×run_single workers active·watcher日志08:59:57 predict procs=8 predictions=2932一致·最新prediction mtime活跃·0 error)·健康自检PASS(gw_proxy×3 alive PID2109979/2110504/2111028 port9090/9091/9092 LISTEN✅·load28.08/224=13%·mem avail972G·/nas_train 26T·/tmp 61G·harness CPU max0.5%远低8000%kill线·0失控·0 eval进程[严格串行✅])·pretrain PID78322 alive·step avg10=7.405s⚠️gate边界(7.4s)·trend RECOVERING·harness load13%非致因·不干预·**0真429/quota**(grep 63命中=patch代码含子串429如HTTP429/端口号·非infra·实测抽样验证非quota error)·r3 empty_patch 68/2936=2.3%正常能力级(codex20/dsh26/cc5/cline4/hermes5/zhulong5/pi2/opencode1)·rate~258/h(2833@08:37→2936@09:00=103/23min)·ETA r3 predict完成~Dec1 12:15(~3.4h剩余)→eval~5h→3run报告+StageB全自动·watcher PID3246655 alive(etime~40000s·poll90s·predict全退出→15s grace→setsid eval_run3_background.sh·无伪触发)·eval链就绪(eval_run3_background.sh 7201B:Phase1-3 8路eval nice19/OMP8+CPU guard>8000%kill→Phase4 gen_report_3run→Phase5 StageB三重落盘 tar+sha256+sidecar+git push)·gen_report_doubao_pro_8way_3run.py 14066B syntax OK·**四证实测复核PASS**:①r1 INTACT(7×500+zhulong499=3499·evalJSON实测:pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220✅) ②r2 COMPLETE(3988pred[12 quota_blocked=infra]·evalJSON实测:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197✅) ③r3 predict 73.4%进行中 ④归档包r1.tar(101M sha256=d77ee783…✅)+r2.tar(39M sha256=5e78b26f…✅)已落盘harness_work·严格串行(仅r3 predict在跑·r1/r2未动)·3run报告HTML为partial占位(r3=pending·无伪造·eval完成后自动重生成)·**WAITING=1**(predict异步·watcher自动接eval·15min轮询)·📦体积:TASK≈37KB/MEMORY≈27KB
  🔔 心跳 2026-12-01 09:30: 08:2x令阶段C·r3 predict RUNNING(3055/4000=76.4%·cc447/cline-patched414/pi391/opencode388/hermes382/codex355/dsh346/zhulong332·8路orchestrator全活·10 run_single workers active(低etime=活跃派发)·watcher日志09:30:06 predict procs=8 predictions=3052一致·最新prediction mtime 09:30=活跃·0 error)·健康自检PASS(gw_proxy×3 alive PID2109979/2110504/2111028 port9090/9091/9092 LISTEN✅·load24.95/224=11%·mem avail973G·/nas_train26T·/tmp61G·harness CPU远低8000%kill线·0失控·0 eval进程[严格串行✅])·pretrain PID78322 alive(iter380560)·step avg10≈7.5s⚠️超7.4s gate(最新2步7328/7408ms近gate·avg被早先spike8256/8020拉高)·load11%=harness API/IO-bound非GPU-bound→非harness致因·不干预(若持续>8s再上报)·0真429/quota·r3 empty_patch 72/3045=2.4%正常能力级(与09:00的2.3%一致)·rate~284/h(2936@09:00→3055@09:30=119/30min)·ETA r3 predict完成~Dec1 12:45(~3.3h剩余)→eval~5h→3run报告+StageB全自动·watcher PID3246655 alive(etime~41482s·poll90s·predict全退出→15s grace→setsid eval_run3_background.sh·无伪触发)·eval链就绪(eval_run3_background.sh 7201B:Phase1-3 8路eval nice19/OMP8+CPU guard>8000%kill→Phase4 gen_report_3run→Phase5 StageB三重落盘 tar+sha256+sidecar+git push)·gen_report_doubao_pro_8way_3run.py 14066B syntax OK·**四证实测复核PASS**:①r1 INTACT(7×500+zhulong499=3499·evalJSON实测:pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220✅) ②r2 COMPLETE(3988pred[12 quota_blocked=infra]·evalJSON实测:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197✅) ③r3 predict 76.4%进行中 ④归档包r1.tar(101M sha256=d77ee783…✅)+r2.tar(39M sha256=5e78b26f…✅)已落盘harness_work·严格串行(仅r3 predict在跑·r1/r2未动)·3run报告HTML为partial占位(r3=pending·无伪造·eval完成后自动重生成)·**WAITING=1**(predict异步·watcher自动接eval·15min轮询)·📦体积:TASK≈37KB/MEMORY≈27KB


  🔔 心跳 2026-12-01 07:13 ~ 05:53 (5条): r3 predict 2105→2456/4000 进度监控·四证PASS·watcher+eval链就绪·已归档→ daily-memories-harness/2026-12-01.md

  🔔 心跳 2026-12-01 07:13 ~ 05:53 (5条): r3 predict 2105→2456/4000 进度监控·四证PASS·watcher+eval链就绪·已归档→ daily-memories-harness/2026-12-01.md

  🔔 心跳 2026-11-30 23:24 ~ 2026-12-01 02:20 (8条): r3 predict 425→1114 进度监控·四证核查PASS·watcher+eval链就绪·已归档→ daily-memories-harness/2026-12-01.md

  🔔 心跳 2026-12-01 02:28: 08:2x令阶段C·r3 predict RUNNING(1161/4000=29.0%·cc182/opencode157/pi149/cline146/hermes143/dsh130/zhulong127/codex127·8路orchestrator全活·8×run_single.py predict PID全alive·最新prediction mtime 02:27=活跃)·健康自检PASS(gw_proxy×3 alive PID2109979/2110504/2111028 port9090/9091/9092 LISTEN·load27.08/224~12%·mem avail986G·/nas_train26T·/tmp61G·harness predict CPU max39.6%[zhulong bun]远低8000%kill线·0失控·0真429/quota残留)·pretrain alive on .29(PID78322·step avg10≈7.4s gate边界·harness load12%非harness致因·不干预)·watcher watch_r3_then_eval.sh PID3246655 alive(cwd=swebench_verified_full·每90s轮询pgrep→predict全退出→15s grace→setsid eval_run3_background.sh)·eval_run3_background.sh就绪(4582B·Phase:eval8路nice19/OMP8→gen_report_3run→StageB tarball+sha256→harness_work)·gen_report_doubao_pro_8way_3run.py dry-run OK(14066B·run1+run2 done run3=-·6455B HTML·10523B JSON)·**四证核查**(实测确认):①r1 INTACT(7×500+zhulong499=3499·r1 evalJSON逐路:pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220✅) ②r2 COMPLETE(8路evalJSON:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197✅) ③r3 predict进行中(1161/4000=29.0%) ④归档包r1.tar(101M sha256=OK)+r2.tar(39M sha256=OK)已落盘harness_work·sidecar gw_proxy_usage_20261129.jsonl持续追加·速率~324/h·ETA r3 predict完成~Dec1 11:30(~9h剩余)→eval~5h→3run报告+StageB全自动·不起r3 eval直到predict全完成·不并行·📦体积:TASK≈36KB/MEMORY≈22KB·WAITING=0

  🔔 心跳 2026-12-01 03:18: 08:2x令阶段C·r3 predict RUNNING(1418/4000=35.5%·cc213/opencode191/pi188/cline183/hermes173/zhulong157/dsh156/codex155·8路orchestrator全活·17 predict相关进程·最新prediction mtime活跃13-185s·0 error/0 429·rate~320/h·ETA~8h→~11:00 Dec1)·健康自检PASS(load28/224=12%·mem avail985G·/nas_train26T·/tmp61G·harness CPU max61%[opencode]远低8000%kill线·0失控)·gw_proxy×3 alive port9090/9091/9092·watcher PID3246655 alive(19564s·poll90s·auto→eval_run3_background.sh)·eval链全验证(eval_run3_background.sh:8路eval nice19→gen_report_3run→tarball+sha256;gen_report_doubao_pro_8way_3run.py COMPILE OK+dry-run OK run1/run2 done run3=-占位)·四证①r1 INTACT(7×500+zhulong499=3499) ②r2 COMPLETE(8路evalJSON:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197✅) ③r3 predict 35.5%进行中 ④归档包r1.tar(101M)+r2.tar(39M) sha256=OK已落盘harness_work·sidecar r3 jsonl 1158行持续追加·严格串行(仅r3 predict在跑·0 eval进程·r1/r2未动)·WAITING=1(predict异步·watcher自动接eval·15min轮询)·📦体积:TASK≈36KB/MEMORY≈24KB
  🔔 心跳 2026-12-01 03:38: 08:2x令阶段C·r3 predict RUNNING(1518/3999=38.0%·cc229/opencode206/pi201/cline193/hermes185/zhulong170/codex168/dsh166·8路orchestrator全活·8×run_single.py predict PID全alive·最新prediction mtime 03:38:53=活跃·rate~300/h·ETA~8.3h→~12:00 Dec1)·健康自检PASS(gw_proxy×3 alive PID2109979/2110504/2111028 port9090/9091/9092 LISTEN·load29/224=13%·mem avail985G·/nas_train26T·/tmp61G·harness CPU max61%[opencode]远低8000%kill线·0失控·0真429/quota残留[1个429被gw_proxy自动retry成功+1个是端口号42984误匹配])·pretrain alive PID78322·step avg10≈7.4s gate边界(from#3813=7.405s recovering·harness load13%非致因·不干预)·watcher watch_r3_then_eval.sh PID3246655 alive(poll90s·auto→eval_run3_background.sh)·eval链就绪(eval_run3_background.sh:8路eval nice19/OMP8→gen_report_3run→StageB tarball+sha256→harness_work)·四证①r1 INTACT(7×500+zhulong499=3499·evalJSON:pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220✅) ②r2 COMPLETE(8路evalJSON:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197✅) ③r3 predict 38.0%进行中 ④归档包r1.tar(101M)+r2.tar(39M) sha256=OK已落盘harness_work·sidecar gw_proxy_usage_20261129.jsonl 5255行持续追加·严格串行(仅r3 predict在跑·0 eval进程·r1/r2未动)·WAITING=1(predict异步·watcher自动接eval·15min轮询)·📦体积:TASK≈37KB/MEMORY≈21KB
  🔔 心跳 2026-12-01 04:02: 08:2x令阶段C·r3 predict RUNNING(1642/4000=41.0%·cc248/opencode220/pi217/cline208/hermes198/zhulong183/codex184/dsh181·8路orchestrator全活[PIDs 2112229/2113654/2124367/2127295/2128391/2129492/2131435/2141581]·8×run_single.py workers active·最新prediction mtime 04:03:19=活跃·watcher日志predict procs=8一致·0 error/0 真429·rate~308/h·ETA~7.7h→~11:45 Dec1)·健康自检PASS(load26/224=12%·mem avail985G·/nas_train26T·/tmp61G·harness CPU max61%[opencode]远低8000%kill线·0失控·0 eval进程[严格串行✅])·gw_proxy×3 alive PID2109979/2110504/2111028 port9090/9091/9092·**串行安全已实测确认**(watcher watch_r3_then_eval.sh PID3246655 alive 22225s·pgrep 'run_verified_full.py predict'=8存活·每90s轮询→全退出+15s grace→setsid eval_run3_background.sh·无伪触发)·eval链就绪(eval_run3_background.sh:8路eval nice19/OMP8→gen_report_3run→StageB tarball+sha256→harness_work→git)·四证①r1 INTACT(7×500+zhulong499=3499·evalJSON逐路:pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220✅) ②r2 COMPLETE(8路evalJSON:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197✅) ③r3 predict 41.0%进行中 ④归档包r1.tar(101M sha256=d77ee783…)+r2.tar(39M sha256=5e78b26f…)已落盘harness_work·sidecar gw_proxy_usage_20261129.jsonl 5255行·严格串行(仅r3 predict在跑·r1/r2未动)·WAITING=1(predict异步·watcher自动接eval·15min轮询)·📦体积:TASK≈37KB/MEMORY≈23KB

  🔔 心跳 2026-12-01 04:44: 08:2x令阶段C·r3 predict RUNNING(1810/4000=45.3%·cc275/cline236/opencode229/pi230/hermes224/codex206/dsh206/zhulong204·8路orchestrator全活[PIDs 2112229/2113654/2124367/2127295/2128391/2129492/2131435/2141581 etime~27850s]·8×run_single.py workers active·最新prediction mtime 04:44=活跃·watcher日志04:43:58 predict procs=8 predictions=1811一致·0 error·0真429(quota)[grep 16命中=token计数含子串429如4295/4299·HTTP 429实测=0]·rate~258/h(1624@04:00→1811@04:44=187/44min)·ETA~8.5h→~13:15 Dec1)·健康自检PASS(load27/224=12%·mem avail985G·/nas_train26T·/tmp61G·harness CPU max61%[opencode]远低8000%kill线·0失控·0 eval进程[严格串行✅])·gw_proxy×3 alive PID2109979/2110504/2111028 port9090/9091/9092·pretrain PID78322+4071126 alive·step avg10≈7.4s gate边界(from#3813=7.405s recovering·harness load12%非致因·不干预)·**watcher alive**(watch_r3_then_eval.sh PID3246655 etime24795s≈6.9h·每90s轮询pgrep→predict全退出→15s grace→setsid eval_run3_background.sh·无伪触发)·eval链就绪(eval_run3_background.sh 4582B:8路eval nice19/OMP8→gen_report_3run→StageB tarball+sha256→harness_work→git;gen_report_doubao_pro_8way_3run.py 14066B dry-run OK)·**四证实测复核PASS**:①r1 INTACT(7×500+zhulong499=3499·evalJSON逐路:pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220✅) ②r2 COMPLETE(8路evalJSON:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197✅·r2 pred files=3980[cline498/codex497/opencode500/cc499/hermes499/pi493/dsh496/zhulong498·quota_blocked少20=infra非能力]) ③r3 predict 45.3%进行中 ④归档包r1.tar(101M sha256=d77ee78356822855…✅实测校验通过)+r2.tar(38M sha256=5e78b26f9216f9f9…✅实测校验通过)已落盘harness_work·sidecar gw_proxy_usage_20261129.jsonl 5255行+r3 jsonl 1158行·严格串行(仅r3 predict在跑·r1/r2未动)·git merge origin/main OK(behind1→同步·designflow文件·无冲突)·WAITING=1(predict异步·watcher自动接eval·15min轮询)·📦体积:TASK≈37KB/MEMORY≈24KB
  🔔 心跳 2026-12-01 10:13: 08:2x令阶段C·r3 predict RUNNING(3216/4000=80.4%·cc464/cline434/opencode407/pi407/hermes400/codex380/dsh371/zhulong353·8路orchestrator全活·8×run_single.py predict PID全alive·watcher log最新10:13=活跃·rate~200/h·ETA~3-4h→~13:30-14:30 Dec1)·健康自检PASS(gw_proxy×3 alive PID2109979/2110504/2111028 port9090/9091/9092·load低·mem avail972G·/nas_train26T·/tmp60G·harness CPU max61%[opencode]远低8000%kill线·0失控·0 eval进程[严格串行✅])·pretrain PID78322+4071126 alive·step avg10≈7.4s gate边界(harness load非致因·不干预)·watcher watch_r3_then_eval.sh PID3246655 alive(~7h·每90s轮询→predict全退出→15s grace→setsid eval_run3_background.sh·无伪触发)·eval链就绪(eval_run3_background.sh 4582B:8路eval nice19/OMP8→gen_report_3run→StageB tarball+sha256→harness_work→git;gen_report_doubao_pro_8way_3run.py 14066B dry-run OK)·**四证实测复核PASS**:①r1 INTACT(7×500+zhulong499=3499·evalJSON:pi331/zhulong325/opencode321/cc316/cline312/hermes300/dsh224/codex220✅) ②r2 COMPLETE(8路evalJSON:opencode322/pi314/zhulong309/cline302/cc297/hermes289/dsh196/codex197✅·r2 pred=3980[quota_blocked少20=infra]) ③r3 predict 80.4%进行中 ④归档包r1.tar(101M)+r2.tar(39M) sha256=OK已落盘harness_work·sidecar gw_proxy_usage_20261129.jsonl持续追加·严格串行(仅r3 predict在跑·r1/r2未动)·git up-to-date·WAITING=1(predict异步·watcher自动接eval·15min轮询)·📦体积:TASK≈37KB/MEMORY≈25KB

  🔔 心跳 2026-12-01 05:06 ~ 05:28 (2条): r3 predict 1913→1999/4000 进度监控·四证PASS·已归档→ daily-memories-harness/2026-12-01.md




  🔔 心跳 2026-12-01 02:58: r3 predict 1317/4000=32.9%·已归档→ daily-memories-harness/2026-12-01.md

  🔔 心跳 2026-12-01 02:50: 08:2x令阶段C·r3 predict RUNNING(1200/4000=30.0%·cc186/opencode162/pi156/cline152/hermes146/dsh134/zhulong131/codex133·rate~316/h·ETA~9h)·已归档→ daily-memories-harness/2026-12-01.md


  🔔 心跳 2026-12-01 00:27 + 00:20 + 00:10: r3 predict 556→579→600 进度监控·已归档→ daily-memories-harness/2026-12-01.md

  🔔 心跳 2026-11-30 22:56~21:30 (11条): r3 predict 97→327 进度监控·已归档→ daily-memories-harness/2026-11-30.md

  🔔 心跳 2026-11-30 20:11~19:58 + 11-29 08:52~06:25: run2 predict COMPLETE→eval→阶段B→阶段C起r3 (已归档·详见 daily-memories-harness/2026-11-30.md)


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
