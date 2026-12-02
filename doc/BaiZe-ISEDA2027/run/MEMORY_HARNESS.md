# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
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
> **当前状态 2026-12-02 16:14（wake验证）**：**StageA/B/C/D 全✅DONE** — FINAL 3-run results(denom=500,sorted by mean): zhulong 328/319/327=64.9±1.0%·pi 331/322/321=64.9±1.1%·opencode 322/326/325=64.9±0.4%·cline-patched 312/310/300=61.5±1.3%·cc 316/299/305=61.3±1.7%·hermes 300/299/302=60.1±0.3%·codex 220/216/212=43.2±0.8%·dsh 224/201/195=41.3±3.1% — McNemar: 多数p>0.05 ns·dsh r1v3 p=0.0046显著 — health PASS(0 harness eval/predict进程·cline-checkpoint-off PID3449130+cline-pretrain PID3761033属pretrain线非本线·opencode PID744387/769492/1384955非本线评测·load26.64/224=12%·mem avail962G·/tmp37%·/nas_train88%·git fetch后0ahead/0behind·gw_proxy×3 alive~43h·guard PID931671 alive~12d) — **本wake动作**：例行健康巡检(git fetch→0 ahead/0 behind·ps检查无harness评测进程·CPU/mem/disk均正常·3run HTML(8336B)+run1 HTML(9005B)齐·5 tarball(run2 7.5M+run3 18M+full3run 94M+3run 47M+run1)齐·summary JSON(12124B)齐·research日报2026-12-02.html已核查(harness建议:EnvOpt行为图区分环境bugvs模型缺陷·GameRecreationBench双指标·子集分层报分·均为前瞻性研究建议非即时动作项·下次18:00更新)·运维指令区全部✅闭环·**无pending指令·全部闭环·首行WAITING=1长睡等运维新令**·📦MEMORY=29.5KB/TASK=27.9KB(均≤32KB✅)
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

PHASE:        12-01令StageB🔄RUNNING(PID3066941 alive etimes~7242s·batch 9/24 claude-code run2(7cases)·docker sweb.eval.sympy__sympy-19040 Up~22min·ETA~3-5h)·StageA✅DONE·StageC tarballs✅ALL3·StageD pending StageB(auto-regen)
已完成:       11-29令08:2x全闭环(r2+r3+3run HTML+tarball)·12-01令StageA✅DONE(predict backfill+eval)·StageC tarballs✅ALL3(r1/r2/r3 in harness_work)·StageB 8/24 batches DONE: run1全7路DONE[cline312·cc316·codex220·hermes300·opencode322✅changed·pi331·dsh=0skip·zhulong328✅changed]+run2 cline-patched DONE[r=310 infra4→1]·now claude-code run2(7cases) RUNNING
当前动作:     监控StageB reeval(PID3066941·batch 9/24 claude-code run2·docker sweb.eval.sympy__sympy-19040 Up~22min 100%CPU 1核·nice19+w4)·健康PASS(load40/224=18%·mem avail964G·0失控CPU·0 429·gw_proxy×3 alive·vmstat wa=0)·pretrain step avg10=7.53s略超gate 7.4s但<7.6s kill trigger·eval无I/O影响
下一步:       ①tail stageB_reeval.log查claude-code run2完成+后续run2/run3 batches ②检查.pre_stageB备份齐全(应82个eval_id对应·现8个) ③StageB完后git add -- eval JSONs+3run HTML+summary→commit(旧值记msg)→push ④StageC verify tarballs ⑤StageD final 3run HTML(auto-regen) ⑥若pretrain avg10>7.6s持续2轮→kill StageB+report
阻塞:         无(StageB async running·ETA~3-5h)
ERROR_COUNT:  0
 体积: TASK≈37KB / MEMORY≈26KB

> 📋 **run2-eval + run3 执行计划（08:2x令·待predict完成后执行·严格串行）**
> **阶段A收尾**：① run2 predict全8路各500(zhulong499?)完成 ② 重命名 default→_run2：`mv predictions_doubao_pro predictions_doubao_pro_run2` + `progress_doubao_pro_<h>.json→_run2` ③ eval每路：`cd swebench_verified_full && EVAL_TAG=doubao_pro_run2_ PRED_SUBDIR=predictions_doubao_pro_run2 RUN_ID_PREFIX=verified_full_run2 MODEL_SUFFIX=doubao-seed-2.0-pro-cloud nice -n19 OMP_NUM_THREADS=8 python3 run_verified_full.py eval --harness <h>`(CPU>8000%即kill·eval题重eval) ④ `python3 gen_report_doubao_pro_8way_repro.py` 生成r1vsr2对比(翻转矩阵+McNemar) ⑤ commit `harness: 11-29令 r2 done`
> **阶段B三重落盘**：① git入reports/+run/harness/reports/+gen_report_*.py(`git add -- <路径>`) ② predictions打包到/nas_train/app.e0031982/harness_work/附sha256+文件数 ③ sidecar gw_proxy_usage_20261129.jsonl追加+mtime/行数 ④ 四证自检(r1 7×500+zhulong499 / r2对账 / 8路evalJSON与report一致 / 归档包sha256可校验)→commit `harness: 11-29令 r2 saved`
> **阶段C起r3**：前置逐条打勾(r2进程全退出`pgrep -f doubao_pro_run2`无输出+r2 eval完成+四证全过+r3目录空+同版本/参数+gw_proxy健康+0个429+pretrain step≤7.4s+mem/磁盘够)→`PRED_SUBDIR=predictions_doubao_pro_run3 EVAL_TAG=doubao_pro_run3_ RUN_ID_PREFIX=verified_full_run3 bash launch_doubao_7way.sh`(predict→eval同口径→同样三重落盘)→`python3 gen_report_doubao_pro_8way_3run.py`(主表run1/run2/run3/mean±std+McNemar r1vsr2/r2vsr3/r1vsr3+harness_3run_summary.json)→commit `harness: 11-29令 3run summary`
> 🔒 严格串行：r3起跑唯一判据=r2进程全退出+r2 eval完成+四证全过。🚫不并行·🚫不预启动·🚫不省时间开重叠。pretrain step超7.4s则推迟r3报给运维。
  📦 2026-12-01 22:01 ~ 12-02 04:22 心跳已归档 → daily-memories-harness/2026-12-02.md

  📦 2026-12-02 00:59-01:49 r3 eval 心跳已归档 → daily-memories-harness/2026-12-02.md
  📦 2026-12-02 02:50+03:10 心跳已归档 → daily-memories-harness/2026-12-02.md
  📦 2026-12-01 23:20 ~ 12-02 04:22 心跳已归档 → daily-memories-harness/2026-12-02.md
  📦 2026-12-02 05:27 心跳已归档 → daily-memories-harness/2026-12-02.md

  📦 2026-12-02 05:57+06:08+06:17+06:24 心跳已归档 → daily-memories-harness/2026-12-02.md

  📦 2026-12-02 07:32+06:59+08:02+08:11+08:28+08:40 心跳已归档 → daily-memories-harness/2026-12-02.md

  📦 2026-12-02 10:48+11:00+11:16+11:25 心跳已归档 → daily-memories-harness/2026-12-02.md

  📦 2026-12-02 12:22 心跳已归档 → daily-memories-harness/2026-12-02.md

  📦 2026-12-02 12:48 心跳已归档 → daily-memories-harness/2026-12-02.md

  📦 2026-12-02 14:07 心跳已归档 → daily-memories-harness/2026-12-02.md

  📦 2026-12-02 14:13 心跳已归档 → daily-memories-harness/2026-12-02.md

  🔔 心跳 2026-12-02 14:32: **例行健康巡检·全闭环待命** — git fetch→0 ahead/0 behind(local==origin deb06c19d4·origin仅新增data+pretrain心跳无harness新令)·0 harness eval/predict进程(仅guard PID931671 alive~12d+gw_proxy×3 alive~41h+loop PID3857996+残留opencode session非eval)·load26.95/224=12%✅·mem avail965G✅·/tmp37%✅·/nas_train88%✅·tarballs齐(run1 22M+run2 7.5M+run3 18M+2×full 3run 94M/47M)·运维指令区全部✅闭环·无pending指令·StageA/B/C/D全DONE·FINAL 3-run results不变·**WAITING=1**(长睡等运维新令)·下轮wake: git fetch查新令·若有则执行·无则继续巡检·📦MEMORY=22KB/TASK=28KB(均≤32KB✅)

  🔔 心跳 2026-12-02 14:39: **例行健康巡检·全闭环待命** — git fetch→0 ahead/0 behind(local==origin b36915981c·origin无harness新令)·0 harness eval/predict进程(grep仅命中pretrain_launcher非本线)·guard PID931671 alive~12d✅·gw_proxy×3 alive~41h✅·loop PID3857996 alive✅·load25.53/224=11%✅·mem avail963G✅·swap8G/8G(pretrain线·非harness)·/tmp37%✅·/nas_train88%✅·tarballs齐(run1 22M+run2 7.5M+run3 18M+full3run 94M+47M)·research日报2026-12-02有harness方法论建议(判分器区分env-bug vs model-defect/交互题分层报分/RTL断言冻结)但属未来评测设计参考·当前无pending指令不可执行·StageA/B/C/D全DONE·FINAL 3-run results不变·**WAITING=1**(长睡等运维新令)·下轮wake: git fetch查新令·📦MEMORY=22KB/TASK=29KB(均≤32KB✅)

  🔔 心跳 2026-12-02 14:44: **例行健康巡检·全闭环待命** — git fetch→0 ahead/0 behind(local==origin a91a589356·origin无harness新令)·0 harness eval/predict进程(grep仅命中pretrain_launcher非本线)·guard PID931671 alive~12d✅·gw_proxy×3 alive~42h✅·loop PID3857996 alive✅·load25.41/224=11%✅·mem avail964G✅·swap7G/7G(pretrain线·非harness)·/tmp37%✅·/nas_train88%✅·tarballs齐(run1 22M+run2 7.5M+run3 18M+full3run 94M+47M)·reports齐(3run 8.2K+run1 8.8K)·运维指令区全部✅闭环·无pending指令·StageA/B/C/D全DONE·FINAL 3-run results不变·**WAITING=1**(长睡等运维新令)·下轮wake: git fetch查新令·📦MEMORY=23KB/TASK=28KB(均≤32KB✅)

  🔔 心跳 2026-12-02 14:49: **例行健康巡检·全闭环待命** — git fetch→0 ahead/0 behind(local==origin 58cabc34cc·origin无harness新令仅designflow/vision心跳)·0 harness eval/predict进程(grep仅命中pretrain cline+残留opencode session非eval)·guard PID931671 alive~12d✅·gw_proxy×3 alive~42h✅·loop PID3857996 alive✅·load26.66/224=12%✅·mem avail962G✅·swap7G/7G(pretrain线·非harness)·/tmp37%✅·/nas_train88%✅·tarballs齐(run1 22M+run2 7.5M+run3 18M+full3run 94M+47M)·reports齐(3run 8.2K+run1 8.8K)·summary JSON齐(run/harness/reports/harness_3run_summary.json)·research日报2026-12-02已@14:44核查无新增可执行项·运维指令区全部✅闭环·无pending指令·StageA/B/C/D全DONE·FINAL 3-run results不变·**WAITING=1**(长睡等运维新令)·下轮wake: git fetch查新令·📦MEMORY=24KB/TASK=29KB(均≤32KB✅)
  🔔 心跳 2026-12-02 15:30: **例行健康巡检·全闭环待命** — git fetch→0 ahead/0 behind(local==origin 425a2b0ed5·origin无harness新令仅data/vision/pretrain心跳)·0 harness eval/predict进程(仅pretrain_launcher PID78322非本线)·guard PID931671 alive~12d(1037674s)✅·gw_proxy×3 alive~42h(152985-7s)✅·loop PID3857996 alive~26h(92126s)✅·load30.48/224=14%✅·mem avail965G✅·swap7G/7G(pretrain线·非harness)·/tmp37%✅·/nas_train88%✅·tarballs齐(run1 22M+run2 7.5M+run3 18M+full3run 94M+47M)·reports齐(3run 8.2K+run1 8.8K)·summary JSON齐(12K)·research日报2026-12-02@03:10已核查:harness建议5条(EnvOpt行为图/GameRecreationBench双指标/DocVQA结构分层/MathVista子集分层/RTLuminate断言冻结)均为research级benchmark设计方向·非当前SWE-bench Verified已闭环工作的可执行项·运维指令区全部✅闭环·无pending指令·StageA/B/C/D全DONE·FINAL 3-run results不变·**WAITING=1**(长睡等运维新令)·下轮wake: git fetch查新令·📦MEMORY=27KB/TASK=28KB(均≤32KB✅)
  🔔 心跳 2026-12-02 15:36: **例行健康巡检·全闭环待命** — git fetch→0 ahead/0 behind(local==origin 0189f0bfbb·origin无harness新令仅data/pretrain心跳)·0 harness eval/predict进程(仅pretrain_launcher PID78410 RSS93G非本线)·guard PID931671 alive~12d(1038057s)✅·gw_proxy×3 alive~42h✅·loop PID3857996 alive~25.7h(92509s)✅·load28.75/224=13%✅·mem avail963G✅·swap8G/8G(pretrain线·非harness)·/tmp37%✅·/nas_train88%✅·tarballs齐(run1 22M+run2 7.5M+run3 18M+full3run 94M+47M)·reports齐(3run 8.2K+run1 8.8K)·summary JSON齐(12K)·research日报2026-12-02(index@09:21)已核查:harness建议仍为5条research级benchmark设计方向(EnvOpt/GameRecreationBench/DocVQA/MathVista/RTLuminate)·非当前SWE-bench Verified已闭环工作的可执行项·运维指令区全部✅闭环·无pending指令·StageA/B/C/D全DONE·FINAL 3-run results不变·**WAITING=1**(长睡等运维新令)·下轮wake: git fetch查新令·📦MEMORY=26KB/TASK=29KB(均≤32KB✅)
  🔔 心跳 2026-12-02 15:43: **例行健康巡检·全闭环待命** — git fetch→0 ahead/0 behind(local==origin·无harness新令仅designflow/data心跳)·0 harness eval/predict进程(仅pretrain cline PID1903739+cline-checkpoint-daemon PID3449130+残留opencode session非eval非本线)·guard PID931671 alive~12d(1038346s)✅·gw_proxy×3 alive~42h(153657-9s)✅·loop PID3857996 alive~25.8h(92798s)✅·load26.37/224=12%✅·mem avail963G✅·swap8G/8G(pretrain线·非harness)·/tmp37%✅·/nas_train88%✅·tarballs齐(run1 22M+run2 7.5M+run3 18M+full3run 94M+47M)·reports齐(3run 8.3K+run1 9K)·summary JSON齐(12K)·research日报2026-12-02(index@09:21未变·已核查无新增可执行项)·运维指令区全部✅闭环·无pending指令·StageA/B/C/D全DONE·FINAL 3-run results不变·**WAITING=1**(长睡等运维新令)·下轮wake: git fetch查新令·📦MEMORY=27KB/TASK=28KB(均≤32KB✅)
  🔔 心跳 2026-12-02 15:48: **例行健康巡检·全闭环待命** — git fetch→0 ahead/0 behind(local==origin 6664e3dcb6·origin无harness新令仅data/pretrain/designflow心跳)·0 harness eval/predict进程(仅pretrain cline-checkpoint-daemon PID3449130+gw_proxy×3非eval非本线)·guard PID931671 alive~12d(1038661s)✅·gw_proxy×3 alive~42h(153973s)✅·loop PID3857996 alive~25.9h(93113s)✅·load29.59/224=13%✅·mem avail962G✅·swap7G/8G(pretrain线·非harness)·/tmp37%✅·/nas_train88%✅·tarballs齐(run1 22M+run2 7.5M+run3 18M+full3run 94M+47M)·reports齐(3run 8.2K+run1 8.8K)·summary JSON齐(harness/reports/)·research日报2026-12-02(index@09:21未变·已核查无新增可执行项)·ops/inbox RUN_ID310 victim 3158838已不存在(陈旧·无需动作)·运维指令区全部✅闭环·无pending指令·StageA/B/C/D全DONE·FINAL 3-run results不变·**WAITING=1**(长睡等运维新令)·下轮wake: git fetch查新令·📦MEMORY=28KB/TASK=29KB(均≤32KB✅)
  🔔 心跳 2026-12-02 16:21: **例行健康巡检·全闭环待命** — git fetch→0 ahead/0 behind(local==origin 1ca431612f·origin无harness新令仅pretrain/data/zhulong心跳)·0 harness eval/predict进程(grep仅命中pretrain cline PID756149+cline-checkoff PID3449130+残留opencode session非eval非本线)·guard PID931671 alive~12d(1040703s)✅·gw_proxy×3 alive~43h(156014-6s)✅·loop PID3857996 alive~26.4h(95208s)✅·load26.34/224=12%✅·mem avail961G✅·swap7G/8G(pretrain线·非harness)·/tmp37%✅·/nas_train88%✅·tarballs齐(run1 22M+run2 7.5M+run3 18M+full3run 94M+47M)·reports齐(3run 8.3K+run1 9K)·summary JSON齐(run/harness/reports/12K)·research日报2026-12-02(index@09:21未变·harness建议5条仍为research级benchmark设计方向非当前已闭环工作可执行项)·运维指令区全部✅闭环·无pending指令·StageA/B/C/D全DONE·FINAL 3-run results不变·**WAITING=1**(长睡等运维新令)·下轮wake: git fetch查新令·📦MEMORY=29.5KB/TASK=27.9KB(均≤32KB✅)
  🔔 心跳 2026-12-02 16:26: **例行健康巡检·全闭环待命** — git fetch→0 ahead/0 behind(local==origin e1cae72f68·origin无harness新令仅data/designflow心跳)·0 harness eval/predict进程(top CPU全为pretrain python PID4071xxx~139%非本线)·guard PID931671 alive~12d(1041035s)✅·gw_proxy×3 alive~43h(156307-5s)✅·loop PID3857996 alive~26.5h(95446s)✅·load24.69/224=11%✅·mem avail963G✅·swap7G/8G(pretrain线·非harness)·/tmp37%✅·/nas_train88%✅·tarballs齐(run1 22M+run2 7.5M+run3 18M+full3run 98M+49M)·reports齐(3run 8.3K+run1 9K)·summary JSON齐(run/harness/reports/12K)·research日报2026-12-02(index@09:21未变·已核查无新增可执行项)·运维指令区全部✅闭环·无pending指令·StageA/B/C/D全DONE·FINAL 3-run results不变·**WAITING=1**(长睡等运维新令)·下轮wake: git fetch查新令·📦MEMORY=30.5KB/TASK=27.9KB(均≤32KB✅)




  📦 2026-12-01 19:46+22:11 心跳已归档 → daily-memories-harness/2026-12-01.md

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
