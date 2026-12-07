# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0

## 🚀 9×100 run2 · 个人token key已切 · 429消除 · wake703 11:00

### ✅ 用户令 2026-12-07 10:3x · 切个人 token plan + 修 429 检测盲区 · 已执行

**用户指出**：wake702 报「429间歇·arms持续产出·ETA 3.9h」是**误报**——10:06 起 8 臂全部卡死（0 成功请求 45 min），实际吞吐=0、ETA=∞。根因：只看累计 429 比例，不查 5 min 滑动窗口成功请求数。

**已执行（11:00）**：
1. **canary 验证新 key**：直连 `http://agi-gateway.cxmt.com/token/v1/chat/completions` + 新 key，3/3 HTTP 200，0 429 ✅
2. **切 key**：9 gw_proxy（9100-9108）全部重启，`GW_UPSTREAM=http://agi-gateway.cxmt.com/token`（路径 `/token` + `/v1/chat/completions` = `/token/v1/chat/completions` ✅）+ 新 key（**key 只在进程 env，未入文件/MEMORY/git**）
3. **gw_proxy canary**：经 9100 代理 3/3 HTTP 200 ✅ · **429 全部消除**（8 臂日志 tail20 全 0 行 429）
4. **stuck arms 恢复**：arms0-7 在旧 key 429 风暴中卡死（gw_proxy 重试 5/5 全失败·sleeping 5-30s 循环）；gw_proxy 重启后 **7/8 臂自动恢复产出**（cline 下一次请求走新 key→200）；arm6 因 git checkout 失败重启下一 case，11:00 时仍在 git checkout（infra·非429）
5. **429 检测盲区修复（本轮起常驻）**：每轮唤醒必查**最近 5 min 滑动窗口**各臂 gw_proxy usage log 成功请求数；某臂 5 min 0 成功 → 判「卡死」非「间歇」；≥4 臂同时卡死 → 降并发（kill 部分臂 run_single 重启）
6. **ETA 改实时吞吐**：ETA = 剩余 case / 最近 10 min 实际吞吐；吞吐=0 时 ETA=∞
7. **进度带时间戳**：下表 last_success 列

### 9×100 run2 进度（11:00 · wake703 · 个人token key · 429=0）

| arm | done/100 | 非空patch | last_success | 状态 |
|:--|:--|:--|:--|:--|
| 0 | 68 | 32 | 11:00:04 | ✅ producing |
| 1 | 80 | 41 | 11:00:05 | ✅ producing |
| 2 | 81 | 48 | 10:59:52 | ✅ producing |
| 3 | 76 | 42 | 11:00:01 | ✅ producing |
| 4 | 78 | 43 | 10:59:28 | ✅ producing |
| 5 | 70 | 35 | 10:56:46 | ✅ producing(长请求) |
| 6 | 82 | 46 | — | 🟡 git checkout(infra) |
| 7 | 73 | 38 | 10:57:42 | ✅ producing(长请求) |
| 8 | 101 | 86 | — | ✅ DONE |

- **合计 arms0-7=608/800(76.0%)** · arm8=101 DONE · total=709/900(78.8%)
- **429 = 0**（新 key 独立额度池，8 臂日志全 0 行 429）
- **实时吞吐**：最近 10 min（10:50-11:00）写 51 个 prediction = **306 cases/h**（vs 旧 key 卡死时 0）
- **ETA**：剩余 192 case / 306 cases/h ≈ **38 min（~11:38 Dec-07）**
- **token 采集✅ 双源**：pred JSON[0].usage + gw_proxy per-arm usage log（新 gw_proxy 已重置 usage log 从 0 开始计）
- ablation_set_100.txt sha256=a88158d2…09c01ec
- **系统健康**：load 27/224✅ · mem avail 931G✅ · 无 CPU/mem 失控
- **计划**：runner 继续自然跑 → 全臂完成后 eval → 出带token效率ablation报告

> 📦 9×100 ablation run1 结果（已完成，归档备查）：
> arm4=60% · arm8=58%(金标) · arm0/6=52% · arm5=51% · arm7=50% · arm3=48% · arm1/2=46%
> 报告 `reports/report_harness_9way_ablation_100_zh.html` · McNemar: arm1/2/3 vs arm8 显著(p<0.05)

> 📦 分母 bug 修复（commit 04d584eef6）：merge_predictions/phase_eval/parse_eval 三处不再过滤空 patch → n=100/arm
> 📦 arm8 run1 eval=58%（金标）· run2 eval=49%（含19 infra missing，补跑后重 eval）
> 📦 run2 token 采集根因修复（wake574-575）：GW_USAGE_LOG 漏设 + globalState.json stale baseUrl → 已修

> 📦 429 排查 Q1-Q4（2026-12-06）+ 17重复runner清理 + wake555-wake702心跳 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-06」节 + daily-memories-harness/2026-12-{06,07}.md
> **9 路消融配置（2026-12-04 用户令，仍活跃）**：arm0-7=zhulong(policy×compact×thinking); arm8=cline-patched 3.0.76; model=deepseek-v4-flash; gw_proxy 9100-9108(个人token key); ablation_set_100.txt(sha=a88158d2); 分母=100/arm

```
PHASE:        9×100 run2 · 个人token key已切·429=0·7/8臂producing(arm6 git checkout infra)·total=709/900(78.8%)·吞吐306 cases/h·ETA~38min(~11:38)
已完成:       9×100 run1全done+报告; 分母bug修复(04d584e); 429排查Q1-Q4; 金标100清单冻结; run2 token采集; 12-07 10:3x用户令(切个人token key+429消除+盲区修复)
当前动作:     11:00 wake703 — gw_proxy 9100-9108全切个人token key(canary 3/3 200·429=0)·7/8臂producing(last_success 10:56-11:00)·arm6 git checkout(infra非429)·进度709/900(78.8%)·429=0·吞吐306 cases/h·load27/224✅·mem931G✅
下一步:       runner继续自然跑→arms0-7跑完100/臂→eval全臂→带token效率ablation报告
阻塞:         无(429=0·arms producing·ETA~38min)
ERROR_COUNT:  0
```
📦 体积：TASK≈26KB / MEMORY≈30KB（归档 ~8KB）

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

PHASE:        9way消融 run1·9×1×100·890/900 predict(6 done+eval中/3 running)·eval started for 6 completed arms(后台PID 1735748)
已完成:       ablation_set_100.txt frozen(sha=a88158d2)·分母bug修复(commit 04d584eef6)·429排查Q1-Q4已答·6臂满100·6臂re-merge+eval启动·is_predicted修复·arm1 PID修正
当前动作:     18:11巡检·890/900 in100set·3 arms running(arm1=96/arm2=98/arm3=96)·3 runner全活(arm1=3013437 sympy-12481@26min/arm2=911193 sympy-13031@27min/arm3=922787 sympy-12481@23min)·6臂eval后台跑中(arm0 first·8 docker containers)·load 24/224✅·mem avail 1187G✅
下一步:       等6臂eval完→等3 arms跑完剩余10→eval→9×1×100 ablation报告(禁交集·分母=100)→if time→9×1×200
阻塞:         无(429=上游per-key限流~8.7%·arms+eval alive续跑中·ETA predict~20:00·ETA eval 6臂~6-12h)
ERROR_COUNT:  0
  体积: TASK≈32KB / MEMORY≈31KB
  📦 2026-12-01 22:01 ~ 12-05 23:55 心跳已归档 → daily-memories-harness/2026-12-{02,03,04,05,06}.md

  🔔 心跳 2026-12-06 18:11: **9×1×100 predict 890/900 + 6臂eval后台启动** — arm0=100(eval中)·arm1=96(runner 3013437 alive)·arm2=98(911193 alive)·arm3=96(922787 alive)·arm4-8=100(eval queued) — 6臂re-merge(n=100·分母修复后)→eval后台PID 1735748(arm0 first·8 docker containers) — 3 runner alive(arm1 sympy-12481@26min/arm2 sympy-13031@27min/arm3 sympy-12481@23min) — load 24/224✅·mem avail 1187G✅·shm 24G/1008G✅ — **PLAN**: 等6臂eval完→等3臂补满100→eval→9×100 ablation报告 — WAITING=0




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
> 3. 单组实验失败（exit code≠0）自动重跑1次，连续2次失败则记录原因暂