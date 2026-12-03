# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
> 🔴 **用户令 · 2026-12-02 22:3x（运维代录）— 消融评测链路有 bug：先修，再重启 5 组并发评测**
>
> **一、已确证的问题（带证据行号，先复核再动手）**
> 1. **五臂 eval 结果目录完全相同**：`swebench_verified_full/run_verified_full.py:476` `run_id=f"{RUN_ID_PREFIX}_{harness}"`、`:494` `model=f"{disp(harness)}-{MODEL_SUFFIX}"`；而 `launch_zhulong_thinking_ablation.sh:57` 的 `RUN_ID_PREFIX` 默认 `verified_full`，五臂一模一样 ⇒ 五臂读写同一个 `logs/evaluation/verified_full_zhulong/zhulong-doubao-.../<iid>/report.json`；SWE-bench 对已存在 report 是复用语义，`parse_eval:500` 还有 `glob(f"*/{iid}/report.json")` 兜底会捞到别臂/别模型结果。**（12-01 已踩过同类坑，见本文件 L198）**
> 2. **workdir 共用 + 代理反复重启，正在污染 none 臂**：`launch_...:55` `WORKDIR_TAG` 默认 `_doubao_pro`（仅新 3 组手动传了独立 tag，none/low 共用）；`run_verified_full.py:69` `_repo_locks` 是**进程内**锁，跨臂无效；`run_single.py:178/233` 每实例 `git reset --hard`；`launch_...:154-181` 每启动一个臂就 pkill+重启 9090/9091/9092，`:186` 清空共享 usage 账本 ⇒ 在飞请求断连；`predict_one:277` 只在 `wall<10s` 才重试，其余记 `no-patch`，且 `:381` 把空 patch 算成能力失败。**旁证**：同一 `--thinking none` 在 8 路横评是 500 pred / 325 resolved，消融 none 却只有 38% 非空 ⇒ 不是能力问题。
> 3. **自变量可能根本没变**：gw_proxy L154-161 被改为强制 `thinking{type:enabled}`（脚本不在仓库，无法审计）；若为无条件注入，五臂在 API 层完全一样（low/med/high/xhigh 非空率 96/100/96/100% 几乎无差异，符合该特征）。另 `ZHULONG_THINKING` 未显式 export，`run_single.py:137` 读不到就全部落到 default `none`。
>
> **二、要求（逐条完成并在 MEMORY 回填实测证据，禁止用现有产物凑结论）**
> - **A. 五臂彻底隔离**：每臂独立 `WORKDIR_TAG=_ablate_<arm>_r<N>`、`RUN_ID_PREFIX=verified_full_zhulong_thinking_<arm>_run<N>`、`GW_USAGE_LOG=/tmp/gw_proxy_usage_<arm>_r<N>.jsonl`；`ZHULONG_THINKING` 显式 `export`。改完先在同一台机打印五臂的 `run_id / PRED_SUBDIR / WORKDIRS / usage` 五项，确认两两不同。
> - **B. gw_proxy 不再被反复重启**：端口已存在则复用，不 kill/restart；并审计 thinking 是否为「透传客户端参数」。用 `thinking:{"type":"disabled"}` 与不传两次请求对比 `reasoning_content` 与输出 token，贴实测结果。
> - **C. 失败分类**：`_record_result` 中「空 patch 且 rc≠0」记 `infra`，不得记能力失败。
> - **D. 全部 5 组清空旧产物重跑**：现 `none 323/500` 数据作废；其余臂也可能混入 race/断连产物，同样清空。删除各自 `predictions_zhulong_thinking_*`、`progress_*` 后重启。
> - **E. 并发规格对齐刚结束的 8-way 3-run**：**5 臂同时跑；每臂 `PREDICT_WORKERS=1`；eval 每臂 `EVAL_MAX_WORKERS=8` + `OMP_NUM_THREADS=8`，跨臂串行**；全程 `nice -n19`；pretrain step avg10>7.5s 时降速、>7.6s 连续 2 轮暂停（沿用现行纪律）。
> - **F. 全量前先跑 3 题 canary × 5 臂**：必须证明 ①`--thinking` 真的改变上游行为（reasoning/output token 或单题耗时随等级单调）；②patch 非空；③五臂 eval JSON 落在五个不同目录。canary 证据写进 MEMORY 后再放开 500 题。
> - **G. eval 逐臂独立 run_id**；最终报告注明「旧 none 数据作废 + 本轮口径（workdir/代理/并发）」。
> - **H. 先修后跑**：任何一条不满足（尤其是 thinking 未真正生效 / workdir 仍共用）不得启动全量。
>

> 🆕 **用户令 · 2026-12-01 — r3 eval 后：补齐 r2 predict → infra 重跑 → 存档 → 3-run HTML 报告** · ✅ 全闭环（StageA/B/C/D 全完成·StageB 82 infra cases re-evaled @13:06·3run HTML+summary regenerated @13:08·本wake commit summary JSON+push）
>
> **执行顺序（严格串行，r3 eval 完成后启动）**：
>
> **阶段A：补齐 r2 predict**
> 1. r2 之前有 12 题 quota_blocked/infra 失败未跑完（各路 1-7 题不等）。统计 `predictions_doubao_pro_run2/` 各 harness 缺失的 case_id。
> 2. 用 `launch_doubao_7way.sh` 同参数（doubao-pro / nice19 / OMP8）对缺失 case 逐路补跑 predict。
> 3. 补跑完成后重新 merge + eval r2，更新 `eval_doubao_pro_*_run2.json`。
> 4. 存档：将更新后的 r2 eval JSON 妥善保存，**切勿覆盖或遗失** r2 原始 eval 结果（如有更新，旧值记入 commit message 供追溯）。
>
> **阶段B：infra 失败 case 排查与重跑（r1+r2+r3 全三轮）**
> 1. 逐路逐轮检查 eval 结果中 rc≠0 的 case（之前 r2 有 4 路 docker 404 失败）。
> 2. 区分 `infra` 失败（docker/gw_proxy/quota/timeout）vs `能力` 失败（patch 不对/未解决）。
> 3. 仅对 infra 失败的 case 重跑 eval（不重跑 predict，除非 predict 也因 infra 缺失）。
> 4. 重跑后更新对应 eval JSON，旧值记入 commit message。
>
> **阶段C：存档**
> 1. 三轮 eval JSON 统一命名为 `eval_doubao_pro_{harness}_run{N}.json`（已有命名保持不变）。
> 2. predictions 目录命名为 `predictions_doubao_pro_run{N}/`（已有命名保持不变）。
> 3. 确认 r1/r2/r3 三轮的 predictions + eval JSON + progress JSON + eval log dirs 全部齐全且未被覆盖。
> 4. tarball 落盘到 `/nas_train/app.e0031982/harness_work/`（附 sha256 + 文件数清单）。
>
> **阶段D：生成 8-way 横评 3-run 中文 HTML 报告**
> 1. 用 `gen_report_doubao_pro_8way_3run.py` 生成最终报告，输出到 `doc/BaiZe-ISEDA2027/reports/`。
> 2. 报告内容：8 路 × 3 轮主表（run1/run2/run3 Pass@1 + mean±std）、McNemar 配对检验（r1vsr2 / r2vsr3 / r1vsr3）、token 汇总。
> 3. 报告为中文、自包含 HTML（0 外链 0 script）。
> 4. 生成 `harness_3run_summary.json` 供复核。
> 5. commit + push：`harness: 3-run 8-way 横评完成（r2 补齐 + infra 重跑 + 存档 + HTML 报告）`
>
> **纪律**：
> - 严格串行：阶段A→B→C→D，不并行。
> - r1/r2/r3 原始产物任何时候不得删除/覆盖；更新 eval JSON 时旧值记 commit message。
> - nice19 + OMP≤8 + pretrain step≤7.4s 监控。
> - 报告中各 harness 显示版本号（cline-patched 3.0.76 / opencode v1.19.6 / cc 2.1.332 / pi 1.6.1 / hermes git.e0dcc39 / codex 0.172.0 / dsh 0.2.2rc2 / zhulong 无policy）。

> ✅ **用户令 · 2026-11-29 08:2x — 跑完 r2 → 妥善保存 → 启动 r3** · ✅ 全闭环（r3 eval 8/8 DONE + 3run HTML + r3 tarball + git push 2 commits 00ff819a7f+402b23a1d4）
>
> **当前状态 2026-12-04 06:37（wake监控）**：**消融full run RUNNING·4臂predict DONE+4臂eval DONE+high 481/500 @workers=5·health PASS** — **high 并发=5 持续健康**：PID1565236 alive(workers=5·ppid=1·etimes≈34444s~9.6h·active run_single@sympy-21612·PID1436017 etimes≈174s~3min·bun PID1436020 pcpu=3.7%·正常~6.5min/题)·新completion since 06:32(480→481·sympy-21930 done·现跑sympy-21612)·19 remaining·ETA≈08:34(sympy=18瓶颈·仅1 worker可跑sympy因repo interleave·18×6.5min÷1≈117min) — **repo直方图(remaining=19·instance_id口径·strip zhulong__prefix)**: sympy=18·sphinx-doc=1·max_repo=18(sympy)≥remaining/8=2.4⇒REPO-BOUND·makespan(W=5..8)=18全等(提并发0收益·与21:5x+06:32闭环一致) — **429**: 0 real HTTP 429✅(grep '429 Too Many Requests|status_code.*429|error.*429'=0行·usage log 16832行·grep -c 429命中254行均为completion_tokens:429或prompt_tokens含429的字段值非HTTP错误) — **eval(4臂DONE·verified intact·JSON在swebench_verified_full/reports/)**: none 323/494(65.4%)·low 310/495(62.6%)·medium 327/495(66.1%)·xhigh 307/489(62.8%)·high canary 3/3(待predict完watcher触发full eval)·⚠️low results.json待重新汇总 — **infra全活**: watcher PID3065099✅(etimes≈60096s~16.7h·sleep 90·静默polling high predict·每90s一次·已触发none/low/medium/xhigh eval全DONE)·guard PID931671✅(etimes≈1178513s~13.6d)·gw_proxy PID445107+445108 alive(etimes≈131197s~36h)·load 22.30/224·mem 793G/2015G(avail 973G)✅·0 docker容器 — **CPU/内存自检PASS**: 无本线进程pcpu>8000%(本线max pcpu=3.7% bun worker PID1436020)·无本线进程RSS>50GB(本线max RSS≈0.20GB bun worker)·load低无CPU争抢 — **用户令21:5x(并发≤8)已闭环**: repo-bound→维持5不重启 — 下轮wake: ①high predict继续监控(19 remaining·ETA~08:34·sympy=18瓶颈·仅1 worker因repo interleave) ②watcher触发high eval(predict完成后~1h) ③全5臂eval后thinking单调性审计+消融报告+low results.json重新汇总(口径变更3条: high并发=5其余4臂=1·eval逐臂串行OMP8·Pass@1分母resolved/500+no_patch/quota/infra单列)·**WAITING=1**(high predict@5·短睡监控)·📦MEMORY≈30.5KB(≤32KB✅)·📦TASK≈32.3KB(≤32KB⚠️贴上限)

> 📦 06:37/06:32/06:10/05:57/05:49/05:34/05:29/05:18/04:50/04:38/04:33/04:24/04:17/04:01/03:53/03:47/03:38/03:29/03:17/03:04/02:52/02:22/02:14/01:52/01:37/01:29/01:23/00:24/23:53/23:32/23:11/23:02/22:56/22:36/22:32/22:10/21:42/21:38/21:29/21:18/20:40/20:30/20:25/18:46/18:37/18:13/17:49/17:42/17:33/17:27/16:50/16:21/16:06/15:55/15:31/14:13/12:31/11:20/10:42/10:37/10:12/09:37/09:22/08:46/08:31/08:25/07:10/05:52/05:01/03:43/03:33/03:15/03:00/02:34/02:25/02:20/03:07/02:02/00:13 心跳已归档 → daily-memories-harness/2026-12-03.md + 2026-12-04.md
>
> 📦 2026-12-02 23:11 canary全PASS→full run启动（详情见 ARCHIVE）
>
> ---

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

> 🔄 **用户令 · 2026-11-29 08:2x — 跑完 r2 → 妥善保存 → 启动 r3（三轮串行）** · ⏳ 进行中（r3 predict RUNNING 3948/4000=98.7%@16:04·zhulong475/500剩25·ETA predict~17:00-18:00·watcher PID3246655 alive·pipeline全链路已验证✅）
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
> 7. ⏳ r3 predict RUNNING（3391/4000=84.8%@10:58·逐路:cc482/cline-patched459/codex401/dsh386/hermes417/opencode427/pi427/zhulong375·8路worker全活·nice19/OMP8·rate~3.5/min·ETA~14:00(剩609题·~3h)·watcher PID3246655 alive(watch_r3_then_eval.sh·poll90s·auto→eval_run3_background.sh)·load26/224=11.6%·mem avail971G·gw_proxy×3健康·pretrain step~6.93s<7.4s gate✅·**pipeline全链路验证PASS**:eval_run3_background.sh(swebench_verified_full/版)用EVAL_TAG=doubao_pro_+PRED_SUBDIR=predictions_doubao_pro_run3→run_verified_full.py读PRED_SUBDIR env(line33-35✅)→eval创建eval_doubao_pro_{h}.json→rename为eval_doubao_pro_{h}_run3.json(line44-53✅)→gen_report_doubao_pro_8way_3run.py读eval_doubao_pro_{h}_run3.json(line60✅)→PhaseB tarball+sha256→harness_work+sidecar+git fetch/merge/push·无pre-existing unsuffixed eval JSON干扰✅·少量429已被proxy重试吸收(进度健康无阻塞·infra非能力)）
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

PHASE:        消融 full run RUNNING·4臂predict+eval全DONE(none323/low310/medium327/xhigh307)·high predict 473/500@workers=5·watcher待high predict完→auto触发high eval
已完成:       11-29令全闭环·12-01令StageA-D全DONE·消融bug修复+canary 5×3 PASS·4臂predict全完成·4臂eval全DONE(none323/low310/medium327/xhigh307)·21:5x令决策=维持5不重启(makespan REPO-BOUND)
当前动作:     监控high predict 473/500 RUNNING@workers=5(PID1565236·32375s≈9.0h)·4臂eval DONE·watcher PID3065099 alive 58105s≈16.1h待high predict完→auto触发high eval
下一步:       ①high predict 27 remaining@~24题/h→ETA~07:10(repo-bound: sympy=23/django=3/sphinx-doc=1·makespan(W=2..8)=23全等) ②high eval(watcher auto) ③全5臂eval后infra re-eval+thinking单调性审计+消融对比报告+low results.json重新汇总
阻塞:         无
ERROR_COUNT:  0
 体积: TASK≈32.3KB(贴上限·下轮归档) / MEMORY≈28.9KB

> 📋 **run2-eval + run3 执行计划（08:2x令·待predict完成后执行·严格串行）**
> **阶段A收尾**：① run2 predict全8路各500(zhulong499?)完成 ② 重命名 default→_run2：`mv predictions_doubao_pro predictions_doubao_pro_run2` + `progress_doubao_pro_<h>.json→_run2` ③ eval每路：`cd swebench_verified_full && EVAL_TAG=doubao_pro_run2_ PRED_SUBDIR=predictions_doubao_pro_run2 RUN_ID_PREFIX=verified_full_run2 MODEL_SUFFIX=doubao-seed-2.0-pro-cloud nice -n19 OMP_NUM_THREADS=8 python3 run_verified_full.py eval --harness <h>`(CPU>8000%即kill·eval题重eval) ④ `python3 gen_report_doubao_pro_8way_repro.py` 生成r1vsr2对比(翻转矩阵+McNemar) ⑤ commit `harness: 11-29令 r2 done`
> **阶段B三重落盘**：① git入reports/+run/harness/reports/+gen_report_*.py(`git add -- <路径>`) ② predictions打包到/nas_train/app.e0031982/harness_work/附sha256+文件数 ③ sidecar gw_proxy_usage_20261129.jsonl追加+mtime/行数 ④ 四证自检(r1 7×500+zhulong499 / r2对账 / 8路evalJSON与report一致 / 归档包sha256可校验)→commit `harness: 11-29令 r2 saved`
> **阶段C起r3**：前置逐条打勾(r2进程全退出`pgrep -f doubao_pro_run2`无输出+r2 eval完成+四证全过+r3目录空+同版本/参数+gw_proxy健康+0个429+pretrain step≤7.4s+mem/磁盘够)→`PRED_SUBDIR=predictions_doubao_pro_run3 EVAL_TAG=doubao_pro_run3_ RUN_ID_PREFIX=verified_full_run3 bash launch_doubao_7way.sh`(predict→eval同口径→同样三重落盘)→`python3 gen_report_doubao_pro_8way_3run.py`(主表run1/run2/run3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json)→commit `harness: 11-29令 3run summary`
> 🔒 严格串行：r3起跑唯一判据=r2进程全退出+r2 eval完成+四证全过。🚫不并行·🚫不预启动·🚫不省时间开重叠。pretrain step超7.4s则推迟r3报给运维。
  📦 2026-12-01 22:01 ~ 12-03 10:37 心跳已归档 → daily-memories-harness/2026-12-{02,03}.md
  📦 12:03/12:10/12:16 心跳已归档 → daily-memories-harness/2026-12-03.md
  📦 12:23~14:48 心跳已归档 → daily-memories-harness/2026-12-03.md
  📦 15:10/15:20/15:22心跳已归档 → daily-memories-harness/2026-12-03.md
  📦 15:46/16:03/16:12/16:48/16:57/17:15/17:25心跳已归档 → daily-memories-harness/2026-12-03.md
  📦 17:55/18:01/18:20/18:29/18:37/18:55/19:27 心跳已归档 → daily-memories-harness/2026-12-03.md
  📦 19:33/19:46心跳已归档 → daily-memories-harness/2026-12-03.md
  📦 20:05 心跳已归档 → daily-memories-harness/2026-12-03.md

  📦 21:10/21:18/21:49/22:00/22:18/22:42/23:40/23:44心跳已归档 → daily-memories-harness/2026-12-03.md
  📦 00:12/00:17/00:32/00:42/00:49/00:56/01:16/01:59/02:43/03:12心跳已归档 → daily-memories-harness/2026-12-04.md

  📦 03:24心跳已归档 → daily-memories-harness/2026-12-04.md
  📦 04:09心跳已归档 → daily-memories-harness/2026-12-04.md

  📦 05:08/05:12/05:18心跳已归档 → daily-memories-harness/2026-12-04.md
  📦 05:42心跳已归档 → daily-memories-harness/2026-12-04.md

  🔔 心跳 2026-12-04 06:44: **例行监控·high predict接近完成(REPO-BOUND·sympy=17大头·2 repo剩余·load低无gate压力)** — high predict **482/500**(PID1565236 alive 34963s≈9.7h·workers=5·active: sympy-21847@125s·repo锁限并发·4 worker idle)·18 remaining·rate≈13.8题/h(473@06:05→482@06:44=9in39min·sympy主导速率下降)·repo histogram: sympy=17/sphinx-doc=1·max_repo=17≥remaining/8=2.2⇒REPO-BOUND(makespan(W=2..8)=17全等)·ETA~08:05(18/13.8≈1.3h·sympy=17 serial瓶颈) — 4臂predict基本DONE(none498/low501/medium501/xhigh499)·4臂eval全DONE(none=323/494·low=310/495·medium=327/495·xhigh=307/489)·infra cases待high eval后统一re-eval — watcher PID3065099 alive 60661s≈16.9h(待high predict完→auto触发high eval·poll90s) — **HTTP 429=0**(usage log 16854行·grep '429'命中254条均为token计数子串如prompt_tokens:30429·实际status_code==429=0·全部含prompt/completion/total_tokens=成功调用)·无降档·无回滚 — health: load22.46/224≈10%✅·mem avail968G✅·gw_proxy PIDs445107+445108 alive(131608s≈36.6h)✅·guard PID931671 alive(1178890s≈13.6d)✅·0 docker容器 — CPU/内存自检PASS(harness workers pcpu 0-0.3%·max RSS<40MB·无>8000%/>50GB·cline-checkpoint daemon 31.4%/603MB为共享infra非本线eval) — 21:5x令已闭环·12-02 22:3x消融令进行中(high predict running·4臂eval done)·无新未完成指令 — **WAITING=1**(high predict@5 running·短睡监控)·📦MEMORY≈30.0KB·TASK≈31.6KB

  🔔 心跳 2026-12-04 06:05: **例行监控·high predict继续推进(REPO-BOUND·sympy=23大头·3 repo剩余·load低无gate压力)** — high predict **473/500**(PID1565236 alive 32375s≈9.0h·workers=5·active: sympy-20590@67s+django-17087@72s·repo锁限并发·2-3 worker idle)·27 remaining·rate≈24题/h(465@05:42→473@06:05=8in23min·sympy主导)·repo histogram: sympy=23/django=3/sphinx-doc=1·max_repo=23≥remaining/8=3.4⇒REPO-BOUND(makespan(W=2..8)=23全等)·ETA~07:10(27/24≈1.1h·sympy=23 serial瓶颈) — 4臂predict基本DONE(none498/low501/medium501/xhigh499)·4臂eval全DONE(none=323/494·low=310/495·medium=327/495·xhigh=307/489)·infra cases待high eval后统一re-eval — watcher PID3065099 alive 58105s≈16.1h(待high predict完→auto触发high eval·poll90s) — **HTTP 429=0**(usage log 16542行·全部含prompt/completion/total_tokens=成功调用·0条429)·无降档·无回滚 — health: load23.70/224≈10.6%✅·mem avail976G✅·gw_proxy PIDs445107+445108 alive(129143s≈35.9h)✅·guard PID931671 alive(1176425s≈13.6d)✅·0 docker容器 — CPU/内存自检PASS(harness workers pcpu 4.9-6.8%·max RSS<220MB·无>8000%/>50GB·cline-checkpoint daemon为共享infra非本线eval) — 21:5x令已闭环·12-02 22:3x消融令进行中(high predict running·4臂eval done)·无新未完成指令 — **WAITING=1**(high predict@5 running·短睡监控)·📦MEMORY≈29.2KB·TASK≈32.3KB

  🔔 心跳 2026-12-04 05:42: **例行监控·high predict继续推进(REPO-BOUND·sympy=27大头·3 repo剩余·load低无gate压力)** — high predict **465/500**(PID1565236 alive 31025s≈8.6h·workers=5·active: sympy-19783@536s+django-16938@140s·repo锁限并发·2-3 worker idle)·35 remaining·rate≈22题/h(456@05:18→465@05:42=9in24min·sympy主导)·repo histogram: sympy=27/django=7/sphinx-doc=1·max_repo=27≥remaining/8=4.4⇒REPO-BOUND(makespan(W=2..8)=27全等)·ETA~07:30(35/22≈1.6h·sympy=27 serial瓶颈) — 4臂predict基本DONE(none498/low501/medium501/xhigh499)·4臂eval全DONE(none=323/494·low=310/495·medium=327/495·xhigh=307/489)·infra cases待high eval后统一re-eval — watcher PID3065099 alive 56740s≈15.8h(待high predict完→auto触发high eval·poll90s) — **HTTP 429=0**(usage log 16297行·real status_code==429 check=0·所有条目含prompt/completion/total_tokens=成功调用)·无降档·无回滚 — health: load22.53/224≈10%✅·mem avail981G✅·gw_proxy PIDs445107+445108 alive(127778s≈35.5h)✅·guard PID931671 alive(1175060s≈13.6d)✅·0 docker容器 — CPU/内存自检PASS(harness workers pcpu 0-3.4%·max RSS<0.3GB·无>8000%/>50GB·cline-checkpoint daemon 7.7%/0.5GB为共享infra非本线eval) — 21:5x令已闭环·12-02 22:3x消融令进行中(high predict running·4臂eval done)·无新未完成指令 — **WAITING=1**(high predict@5 running·短睡监控)·📦MEMORY≈28.9KB·TASK≈32.3KB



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

> 📌 **自动监控规则（harness agent自动执行）**：
> 1. 每小时巡检一次5组消融实验进度，记录各组完成率、剩余时间、有无错误
> 2. 实时监控pretrain step avg10 ≤7.4s，超过则自动降低实验进程nice值至19，连续2轮超7.6s则暂停所有实验
> 3. 单组实验失败（exit code≠0）自动重跑1次，连续2次失败则记录原因暂停
> 4. 每组完成后自动触发eval，同步更新结果到summary文件
> 5. 全部15轮实验完成后自动生成消融对比报告（Pass@1曲线+token效率+显著性检验）

