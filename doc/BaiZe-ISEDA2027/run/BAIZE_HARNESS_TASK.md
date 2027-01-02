# BAIZE_HARNESS_TASK.md

> ## 🔴 用户令 · 2027-01-02（新增·08:xx）— **DeepSWE 的 infra failure 太多了：把 infra 失败的 case 重跑（resume）**
>
> **用户原话**：「DeepSWE 我看了，infra failure 很多，是否需要重跑 infra 问题的 case」→（我答：要重跑，只重跑 infra 那部分）→「好的 安排给 harness」
>
> ### 结论（已定，勿再讨论要不要重跑）
>
> **要重跑，但只重跑 infra 那部分；pass / ability_fail 不许重掷骰子。**
> 依据（`reports/report_harness_newround_deepswe_zh.html` + `harness/gen_report_deepswe_16arm.py` 的分类）：16 臂 × 113 题 = 1808 试次 = **pass 214 / ability_fail 553 / infra 1041（57.6%）**，
> infra 细分 = **quota 889（49.2%）** + timeout 71 + env(docker) 52 + conn 26 + verifier 3。
> - quota 占 49.2%，且**分布不对称**（ds-pro cline 81 / flash cline 74 vs kimi cline 11）⇒ 简单「剔除 infra 重算能力口径 27.9%」修不掉偏差，必须补数据。
> - 现在**不要起跑**：loadavg ~97、pretrain 占满 GPU0-7、TB4.0 16 臂 + ADB 6 臂在跑；quota 根因是网关 5h 滑动窗口（12-30 flash 429 到 12-31 13:32 才恢复），现在起=大概率再撞额度、白烧。
>
> ### 要做的事（按优先级）
>
> **① P0 = quota(889) + conn(26) + verifier(3) = 918 试次：额度可用时统一 resume**
> - 时机门（必须全部满足）：① **TB4.0 16 臂 + ADB 6 臂收口**  ② quota/429 探针恢复（先发一条 curl/1 题 canary 确认）  ③ loadavg 回落（勿抢跑）。任一不满足 ⇒ 继续等，写 MEMORY 等待理由。
> - 只补 `infra_*` 的 `{arm, task}`，**保住 214 pass + 553 ability_fail 原值**（per-trial resume，按分类结果过滤，不许整臂重跑）。
> - 按 arm 分批（先 quota 少的 kimi/glm 臂，再 quota 重的 ds-pro/flash 臂），单批跑完看 quota 命中率再决定要不要继续。
>
> **② P1 = env(52)：先修环境再 resume**
> - 全是 `RuntimeError: Docker compose command failed` ⇒ **重跑前必须先复验镜像/构建**（拉取/构建/端口/磁盘），否则 52 条照挂。
> - 复验不通的臂**不要 resume**，在报告里单列为「环境阻塞」。
>
> **③ P2 = timeout(71)：不是必须**
> - AgentTimeoutError 10800s 已是 3h 预算，重跑大概率仍超时 ⇒ 默认**不重跑**，报告里单列「超出预算」。（若要点名重跑：加预算或加并发，须在 MEMORY 写理由。）
>
> ### 两条硬约束（重跑前必须做，否则结论会错）
> 1. **per-trial resume**（不是 per-arm）：只对 classify() == `infra_*` 的 {arm, task} 重跑，不动 pass / ability_fail。
> 2. **重跑后必须用同一套 classify() 重出报告**：直接复跑 `harness/gen_report_deepswe_16arm.py`（幂等）+ `reports/report_harness_newround_deepswe_zh.html`，**新旧并排**：`首轮 raw 11.8% / 首轮能力口径 27.9%（n=767） / resume 后 raw ? / resume 后能力口径 ?`，🚫 不许悄悄覆盖旧数字。
> 3. 若某臂 resume 后 **quota 仍 >50%**：该臂 **不报 Pass@1**，只报「quota 受限，数据不可用」（比 n=28 的 28.6% 诚实）。
>
> ### 边界
> - 🚫 不重跑 pass / ability_fail；🚫 不在 TB4.0/ADB 收口前抢资源；🚫 不碰 pretrain/posttrain/vision 进程；🚫 不 reset/clean 共享工作树。
> - 迁移/落盘：`MEMORY_HARNESS.md` 顶部记一行（「DeepSWE infra resume：P0 918 试次排队等 gate；env 52 待复验；timeout 71 不重跑」）+ `daily-memories-harness/2027-01-02.md`。
>
> **WAITING: 0**（立即执行：先把 P0/P1/P2 的 resume 清单和 gate 落盘，等 gate 满足即起）。
>
> ---

> ## 🔴 用户令 · 2027-01-01（新增·12:5x）— **Qiming 代码仓库已演进到 v0.3.0：请在「适当的时候」拉取最新代码**
>
> **用户原话**：「Qiming 代码仓库演进到了 v0.3.0 安排harness 在适当的时候拉取最新代码」
>
> ### 已知（不用再查）
> - **Qiming 仓库位置**：`/nas_train/app.e0031982/code/Qiming`（候选 `/nas_train/app.e0031982/harness/Qiming`，判据 `packages/cli/src/index.ts` 存在 —— `run_qiming_predict.py:38-42` 就是这么定位的）。
> - **harness 对它的依赖**：`run_qiming_predict.py:271-276` → `~/.bun/bin/bun run <QIMING_REPO>/packages/cli/src/index.ts … --lang <zh|en>`；TB 侧是 `terminalbench/agents/` 的 Qiming 适配器（同样依赖 `--lang` / `QIMING_HOME` / `qiming.json`）。
> - **「适当的时候」= 不要在评测正在跑的时候拉**：每条 case 都会新起一个 qiming 进程，中途换代码会让**同一次 run 的前后题跑在不同版本**上，结果不可比。
>
> ### 要做的事
> 1. **先只读确认（随时可做，不影响任何 run）**：`cd /nas_train/app.e0031982/code/Qiming && git fetch --all --tags`；看 `git log -1 --format='%h %ad %s' --date=short`、`git tag --sort=-creatordate | head -5`、`cat package.json`（及 `packages/cli/package.json`）里 version 是否 **0.3.0**；`git status --porcelain`（脏 ⇒ 别动，记 MEMORY 阻塞）；`git rev-list --left-right --count origin/main...HEAD`。
> 2. **等收口点再拉**：等**当前在跑的 qiming 相关评测收口** —— 优先 TB4.0 8h 重跑 16 臂里 qiming 的 4 臂（或全部 16 臂）running→收口；其次 DeepSWE 16 组 / ADB 16 臂 / TB2.1 20 组里的 qiming 臂。若还要很久（>1 天）就先只记录、不拉，在 MEMORY「阻塞/等待」写明「等 X 收口后拉 Qiming v0.3.0」。拉之前 `pgrep -af 'index.ts'`、`pgrep -af qiming` 确认真没有活的 qiming 进程。
> 3. **拉**：`cd /nas_train/app.e0031982/code/Qiming && git pull --ff-only`（或 `git merge --ff-only origin/main`）。工作树不干净 ⇒ 停下写阻塞，🚫 不 reset / clean 别线改动。
> 4. **拉完必须验证契约没变**：`~/.bun/bin/bun run packages/cli/src/index.ts --help`（能起、`--lang` 仍在、参数名未改）；`git diff <old>..<new> --stat` 看 README/CHANGELOG 是否有 `QIMING_HOME` / `qiming.json` 格式变更；有 build/install 步骤按 README 做；**最小 canary**：1–2 题跑 `run_qiming_predict.py --lang en`，确认 patch 正常产出 + usage sidecar 有数。
> 5. **落盘**：`MEMORY_HARNESS.md` 顶部记一行「Qiming 已升 v0.3.0（commit X，YYYY-MM-DD；变化：…；`run_qiming_predict.py` / `QimingDriver` 是否需要改：是/否）」。若 v0.3.0 破坏了契约 ⇒ 写 MEMORY 阻塞并**只回滚 Qiming 仓库**到旧 commit（别动本仓库）。
>
> ### 边界
> - 🚫 别在评测进行中拉代码（同 run 混版本 = 结果作废）。
> - 🚫 别碰 pretrain / posttrain / vision 的任何进程；🚫 不 reset/clean 本仓库共享工作树。
>
> **WAITING: 0**（可先做第 1 步只读确认 + MEMORY 记「待收口后拉 v0.3.0」；收口窗口一到即执行 3–5 步）。
>
> **✅ 只读确认（2027-01-01 19:3x 已做，拉取仍阻塞）**：
> - `git fetch --all --tags` ✅ → 新 tag `v0.1.0/v0.2.0/v0.3.0`；**v0.3.0 = `857eb73`（2027-01-01）**。origin/main **force-update**（`08a3ec3...5ff3c24`）。本地 HEAD 仍 `08a3ec3`，`git status --porcelain` 干净，`rev-list --left-right --count origin/main...HEAD` = **65 10** ⇒ **无共同祖先，`git pull --ff-only` 必失败**。
> - ⚠️ **关键：本地 Qiming 是 harness 自建 fork**（10 本地 commit，根 `eb7948d`，中文优先、`--lang` 默认 **zh**@`packages/cli/src/index.ts:31`）；上游 v0.3.0 是**另一条血统**（65 commit，桌面/npm/ATIF，`--lang` 默认 **en**@`index.ts:42`）——**不是同库演进**。`run_qiming_predict.py:276` 显式传 `--lang`，故 SWE 线不立即受影响，但收口后需按令④验证 `QIMING_HOME`/`qiming.json`/`--json`/`--cwd` 契约。
> - 🚫 **此刻不拉**：`pgrep -af index.ts` 大量活进程（TB4.0 8h 重跑 freight-dispatch/embedding-drift/lake-temp + ADB sky130-ota/limiting-amp 等 qiming 臂）⇒ 同 run 混版本=作废。**收口后拉取需三方决策（保留 fork / rebase 10 commit 到 v0.3.0 / 全切上游丢中文默认），不可当 `git pull` 随手做。**

> ---


> 📦 用户令（2027-01-01 · ops 中继拉起 .29/.12 + 排查 pretrain/data/posttrain）· ✅ 已交付（relay .29 PID1372414 ppid=1 / .12 本就活 / pretrain·data 重启 / posttrain 归 vision / 揪出陈旧 v1 relay）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-02 11:0x」节。

> 📦 用户令（2027-01-01 · 超时口径 1800→官方值核实+重跑）· ✅ 已交付（TB4.0 28800 重跑16臂已起 / TB2.1 12000 / DeepSWE 10800✅ / ADB 14400✅；4 脚本已修 export TB_AGENT_TIMEOUT）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-02 11:0x」节。

> 📦 用户令（2026-12-31 · 补交 ETA）· ✅ 已交付（TB2.1/DeepSWE/TB4.0/ADB/4×4 报告逐线 ETA 落盘 MEMORY 顶部 ETA: 行，含 flash 429 两版）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-02 11:0x」节。

> ## 🔴 用户令 · 2026-12-30 — **新一轮评测：4 harness × 4 model × 4 benchmark = 64 组**
>
> **用户原话**：「开启新一轮评测：1.Harness=Qiming, Cline, OpenCode, Pi 2.Model=DeepSeek-V4-Pro, DeepSeek-V4-Flash, Kimi-K2.6, GLM-5.2 3.评测集=Terminal-Bench2.1, DeepSWE, Analog Design Bench, Terminal-Bench4.0 注意：1.trace善加归档，以便回溯排查问题。2.除了评分，还需记录token使用、API调用数等信息，以便分析。」
>
> **范围**：4 × 4 × 4 = **64 组配置**，全量铺开。
>
> **维度一 · Harness（4 个）**：
> | harness | driver | 说明 |
> |:--|:--|:--|
> | **Qiming** | `run_qiming_predict.py` / QimingDriver | qiming CLI（`--lang en`），复用现有管线 |
> | **Cline** | ClineDriver（`run_harness.py`） | cline CLI（`--thinking medium --compaction basic`），复用 cline-patched 管线 |
> | **OpenCode** | OpencodeDriver（`run_harness.py`） | opencode v1.19.6（`opencode run --dir <wd> --model <gw/模型> --auto`） |
> | **Pi** | PiDriver（`run_harness.py`） | Pi CLI（print mode `-p`） |
>
> **维度二 · Model（4 个）**：
> - DeepSeek-V4-Pro（gw_proxy model=`deepseek-v4-pro-cloud` 或 `deepseek-v4-pro-fp4`）
> - DeepSeek-V4-Flash（gw_proxy model=`deepseek-v4-flash`）
> - Kimi-K2.6（gw_proxy model=`kimi-k2.6-cloud`）
> - GLM-5.2（gw_proxy model=`glm-5.2`）
>
> **维度三 · 评测集（4 个）**：
> | 评测集 | 题量 | 框架 | 说明 |
> |:--|:--|:--|:--|
> | **Terminal-Bench 2.1** | 89 题 | harbor（`terminalbench/`） | 已有管线，复用 `launch_terminalbench_6x89_any_model.sh` |
> | **DeepSWE** | 待确认 | 待确认 | **需先确认评测集是否已在本地、题量、框架** |
> | **Analog Design Bench** | 待确认 | 待确认 | **需先确认评测集是否已在本地、题量、框架** |
> | **Terminal-Bench 4.0** | 待确认 | 待确认 | **需先确认评测集是否已在本地、题量、框架** |
>
> **附加要求**：
> 1. **Trace 归档**：每组配置的 trace 妥善归档到 `/nas_inference/app.e0031982/harness_traces/`（按 `<harness>_<model>_<benchmark>_<run_tag>/` 隔离），便于后续回溯排查问题。复用 `archive_traces_by_runtag.py`。
> 2. **全量指标记录**：每组配置除评分（Pass@1）外，**必须记录**：
>    - Token 使用（input_tokens / output_tokens / total_tokens）
>    - API 调用数（n_api_calls）
>    - 空 patch 分类（ability vs infra vs timeout）
>    - Wall time（每题 + 总计）
>    - gw_proxy usage log 路径（`GW_USAGE_LOG` sidecar JSONL）
>    - 这些指标写入 predict JSON + summary JSON + HTML 报告。
>
> **做法**：
> 1. **先确认评测集可用性**：DeepSWE / Analog Design Bench / Terminal-Bench 4.0 是否已在本地、题量多少、用什么框架（docker? harbor? swebench-style?）——确认后再动手。Terminal-Bench 2.1 已有管线可直接复用。
> 2. **每组配置**：`<harness> × <model> × <benchmark>` → predict → eval → 指标汇总。
> 3. **gw_proxy 端口分配**：每组配置一个独立 gw_proxy 端口（复用现有端口段或申请新段），确保 usage log 隔离。
> 4. **报告**：按 benchmark 出 4 份 HTML（每份含 4 harness × 4 model = 16 组对比），落 `run/reports/report_harness_newround_<benchmark>_zh.html` + summary JSON。
> 5. **数字带口径**（harness / model / benchmark / N / run_tag / timeout / gw_proxy_port）；**负结果照写**；infra/空patch 按同口径单列。
>
> **交付**：
> - 4 份 HTML 报告（每 benchmark 1 份，含 4×4 对比 + Pass@1 + token + API calls + 统计检验）
> - 4 份 summary JSON
> - Trace 归档到 NFS
> - `MEMORY_HARNESS.md` 顶部更新 + daily 记录
>
> **执行顺序**：
> 1. 先确认 4 个评测集的可用性（DeepSWE / ADB / TB4.0 可能需要拉取/准备）
> 2. TB 2.1 已有管线，可立即开始（4 harness × 4 model = 16 组）
> 3. 其余 3 个评测集按就绪顺序铺开
> 4. 每组先 canary 1 题验模型身份 + harness 可用性，再放全量
>
> **WAITING: 0（立即执行；先确认评测集再铺全量）**。

---

> 📦 用户令（2026-12-27 三令之一/二：10-way 扩 3 臂 arm7/8/9 + deepseek arm4 cline RCA + 防覆盖注记）· ✅ 已交付 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-01 11:1x」节。

> 📦 用户令（2026-12-27 三令之三：语言普适性 7-way 报告）· ✅ 已交付 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-01 11:1x」节。

> 📦 用户令（2026-12-23 · arm6 六路独立收口）· ✅ 已交付 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-01 11:1x」节。

> 📦 用户令（2026-12-22 · arm6 = qiming 英文 500×五组+TB）· ✅ 已交付 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-01 11:1x」节。

> 📦 用户令（2026-12-21 · qiming prompt 语言消融 zh vs en）· ✅ 已交付 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-01 11:1x」节。

> 📦 用户令（2026-12-21 · 排查 kimi/flash/glm 三组 arm5 qiming 低分根因）· ✅ 已交付（结论：三组 qiming 低分=结构性非 infra；kimi 0 / glm 0 / flash 3 infra）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-21」节。**常驻保留**：qiming 臂与 arm0-4 非同质，跨臂比较需谨慎。

> 📦 用户令（2026-12-20 · RSI-Infra-Bench 对照实验 Arm1/Arm2）· ✅ 已交付（6 臂矩阵 + ETA + GPU 硬阻塞 BLOCKED：需 H200≥130GiB）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-21」节。

> 📦 用户令（2026-12-20 · 看 qiming trace 给低分原因）· ✅ 已交付（报告 report_qiming_trace_rca_zh.html）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-21」节。**结论保留**：deepseek 1213 arm5 25.8%=infra（重跑后 80.4%）；glm/kimi/flash arm5=结构性 harness 劣势。

> 📦 用户令（2026-12-19 · TB 2.1 enableBash 重跑）· ✅ 已交付（首轮→重跑 arm0 4.5%→25.8% / arm1 5.6%→32.6% / arm4 25.8%→34.8%）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-21」节。

> 📦 用户令（2026-12-18 · 排查 1213 qiming 低分根因 + 修口径 + 重跑假 patch）· ✅ 已交付（1213 qiming 重跑后 25.8%→80.4%，全组最高；修口径「非空但 0-token ⇒ infra」已落地）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-21」节。**常驻保留**：`model_patch 非空 且 total_tokens=0 ⇒ 判 infra 失败`。

> 📦 用户令（2026-12-17 · 补 ETA）· ✅ 已交付 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-21」节。**常驻保留**：ETA 块由 eta_compute.py 持续刷新，证据 manifests/eta_t4_20261217.json。

> ## 🔴 用户令 · 2026-12-16 08:2x — **本机 ops 中继：若不在 → 拉起来**（详见 `MEMORY_HARNESS.md` 顶部）
> 做法见 `MEMORY_HARNESS.md` 顶部一行 · **WAITING: 0**

> 📦 运维指令（2026-12-15 · TB 2.1 zhulong-none RCA）· ✅ 已收口 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-18」节。**结论保留**：TB zhulong-none 低分 = harness 缺陷（TB 容器内 zhulong 无命令工具），非能力失败；enableBash 修复后重跑另计（依赖 SWE 收口）。

---

> 📦 用户令（2026-12-15 · deepseek-v4-pro 换新 key）· ✅ 已执行（key tail4=785e 生效，1213 组恢复并最终 Pass@1 61.4/63.6/62.8/62.4/60.4/80.4%）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-21」节。

---

> 📦 用户令（2026-12-14 ×7 条：TB 计数 bug / 有效 Case 数口径 / SWE-bench 4组放行 / TB 89全量+4组启动 / 报告精简规范 / 429 自适应回退 / 并发多组框架）· ✅ 全部已交付 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-30」节。
>    **常驻保留（必须照做）**：
>    ① 有效 Case 数口径：`model_patch` 非空⇒有效；空+`total_tokens>0`⇒能力失败；空+`total_tokens=0`（或 `_rate_limited`/`_quota_blocked`）⇒infra 失败需重跑；汇报只报「有效数」（有效 X / 能力失败 Y / infra Z）。
>    ② 消融报告只保留 4 部分（①标题meta ②policy selfcheck ③核心结论含 pp+token 差 ④主表+归档），🚫 不加回冗余表格（身份核验/McNemar/空patch扫描/风险披露等全进 summary JSON）。
>    ③ 429 自适应回退：按 run_tag 分状态，429 降并发/暂停、clean 爬坡找饱和点、infra 空 patch 标记重跑（`adaptive_concurrency.py` 已落地）。

> 📦 用户令（2026-12-14 · TerminalBench 三阻塞已拍板：TB=89 题 / 6 臂同构 / 立即写脚本）· ✅ 已交付（TB 全量已收口并出报告）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-15」节（原文未改）

> 📦 用户令（2026-12-13 · 换模型复跑 SWE-bench 6×500 → deepseek-v4-pro-cloud）· ✅ 已交付（1213 组收口 Pass@1 61.4/63.6/62.8/62.4/60.4/80.4%）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-30」节。
---

> 📦 用户令（2026-12-12 · 方案 A：把 arm2/3/4 的并发回收给 arm0/1/5）· ✅ 已交付 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-15」节（原文未改）

---

> 📦 用户令（2026-12-11 · run_tag 带日期 + 10臂→6臂重启）· ✅ 已交付 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-17」节。**常驻保留**：① run_tag 必须带日期前缀 `MMDD_<实验名>`；② 评测为 6 臂（zhulong policy×thinking 4 + cline-patched + qiming）。


> 📦 12-11 已交付令原文（trace 核验 22:35 / ETA 22:15 / trace 核验报告 / 抽样核验 trace / trace 隔离 / 检查 policy / 验证 qiming trace / 启动 10×500 / trace 迁 NFS）· ✅ 均已交付 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12（12-11 已交付令原文）」节。
> 📦 12-10 已交付令原文（报 ETA+正确性验证 / 「真真切切已修复」追问 / 周会事故复盘 / policy RCA / 修复 policy+重跑 10×100）· ✅ 均已交付 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12（12-10 已交付令原文）」节。
> 📦 2026-12-06 ~ 2026-12-05 用户令（冻结100清单 / 缩范围 / 929 question / 9×100数据保存）· ✅ 均已执行 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 23:2x」节。

> 📦 历史用户令（2026-11-29 ~ 2026-12-04）· 原文已归档 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-06」节。

> 📦 2026-11-18 ~ 11-20 用户令（harness 解冻 / OOM 灰度重启 / CPU 限制 / 报告重写 / MM 评测停 / MM 容器）· ✅ 均已闭环 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 23:2x」节。**护栏**：docker eval mem128g/cpu16 · predict ulimit+nice19+OMP≤8 · guard 常开。

> 🧹 **2026-11-15 用户令 · 本任务书已做「去禁令化」清理**：删除限制探索与创造力的禁令，保留全部**防伪底线**（不编造数字、infra≠能力、判据不放宽）。判断标准只有一条：**这条约束是为了「防止说谎」还是「防止尝试」？** 前者保留，后者删除。**默认立场：你有权自主决定排查路径、复现手段与修复方案。**

### 🧭 工作约定（常驻 · 中性表述，替代旧「收尾铁律／体积规程／归档纪律／报告纪律」四段）

1. **每轮收尾**：体积自检 → `MEMORY` 写一行心跳 → 当日日报一行 →
   `git add <本线文件>`（**不用 `-A`**，共享副本上别把别线在途改动卷进提交）→ `commit + push` →
   `git status -sb` 应干净、`git log -1` 时间戳 = 本轮。
2. **体积**：本任务书与 `MEMORY` 各自 **≤32KB**（40KB 为硬上限）；超了就把**已闭合**的段落原文搬进本线
   `ARCHIVE_*.md`、留 1 行指针。**尚未交付的运维令留在正文**，搬完当轮继续把它做完。
3. **报告**：默认不新开文件——维护本线既定的固定报告（原地覆盖）（本线现有：`reports/report_harness_glm53_7way_swebench_tb_zh.html`、`reports/report_harness_cline_special_zh.html`、`run/harness/gen_report_glm53_7way.py`、`run/harness/gen_cline_special.py`）；
   只有**用户点名**或**里程碑**才新增，文件名写里程碑；产物一律落 `reports/`。
   **🔴 `reports/` 只放人读 HTML（2026-11-14 用户令）**：机器逐轮中间产物（`*_<YYYYMMDD>_<HHMM>.json/.log/.txt` 快照、逐题证据、harbor 原始日志）**一律写 `run/harness/terminalbench/manifests/` 与 `traces/`，两处均已 .gitignore**。
   事故复盘：`tb21_cline_quota_rerun_<tag>.json` 曾逐轮写进 `reports/`，随自动提交累积 **27 个 × 1.3k 行**（首犯 `c63912b22` R2391 2026-11-13 19:13），2026-11-14 已 `git rm` 全清。
   提交前自查：`git status --porcelain` 里**不许出现** `reports/` 下的 .json/.log/.txt；`git check-ignore -v <file>` 应命中。
4. **边界**：只写本线文件与目录；跨线需要改动时先在自己的 MEMORY 里记一行，再交给对应线。
5. **数字与证据**：结论要能追到落盘文件（路径/行号/命令输出）；取不到就标 `TODO/BLOCKED`，不要估。

### 📌 常驻 · 论文观察日报（research 线产出 · 2026-11-07 用户令）

> 索引：`doc/personal-watch/run/research/daily/index.html`｜最新一期：`doc/personal-watch/run/research/daily/<日期>.html`
> 更新：每日 06:00 / 18:00（本地时区）。每期含「对各线的可执行建议」节，覆盖 pretrain / vision / harness / data / zhulong / designflow。
> 用法：每次唤醒 `git pull` 后先看索引最新一期；若「本线建议」有相关条目 -> 纳入本轮计划，并在心跳注明「来自 research 日报 <日期>」；无相关条目则忽略，不影响既有排期。
> 定位：仅作输入参考、不构成新指令；与本任务书冲突时以本任务书为准。

> 📦 §运维令·2026-11-07 15:2x / 10-30 22:2x / 11-19 08:2x / 11-18 10:3x / 11-12~17 / 11-07 08:1x / 11-06 22:4x · ✅ 均已交付 → ARCHIVE_OPERATOR_HARNESS.md 各对应节。

> 📦 历史已闭合指针（10-28 ~ 11-06）→ ARCHIVE。

### 🚀 常驻自检（CPU + 内存）· 源自 2026-11-02 / 10-30 用户令 · 最高优先
- 每次唤醒首事：`ps -eo pid=,ppid=,pcpu=,rss=,args=` 检查本线评测进程。
- **CPU**：单进程 `%cpu>8000%` → kill；整机 CPU busy>80% → kill 最高 CPU 本线进程。容器内用 `sudo kill -9` 或 `docker kill`。
- **内存**：单进程 RSS>50GB → kill -9 整棵失控进程树。特别警惕 `partitions(`、`list(...)`、无界 `pytest`。
- 杀掉后果：eval 题重新 eval，predict 题重新 predict。只清本线，🚫 不碰 S1/vision/data/zhulong。
- 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 23:2x」节。

### 🛡️ 常驻自检（policy 配置 · 周会红队复核）· 源自 2026-12-10 用户令 · 最高优先
- **出报告 / 周会前 24h**：随机抽 2 臂 × 2 case，人工在 trace（`/tmp/*_policy_*/policy_audit.ndjson` + predict log）里找反例。
- 检查项：①宣称有 policy 的臂 → audit 有 `plugin.ready` + `deny`？②宣称无 policy 的臂 → 无 audit 文件？③同一 case 的 trace 里 tool+decision 与报告一致？
- 找到反例 → 撤回报告，修复后重跑。判定「policy 已生效」唯一证据 = audit 中 `plugin.ready` + deny 计数（🚫 不以 env 存在为据）。
- 起臂/eval 前跑 `bash harness/launch_doubao_10x100.sh preflight`（或 `bash harness/preflight_policy_check.sh`），FAIL 即 ABORT。

> 📦 §运维令·2026-10-28（SWE-bench Verified 全量 500）· ✅ 已完成。
> 📄 **报告格式常驻规程**：所有报告一律用中文 HTML（单文件自包含、无外链/CDN）；🚫 不用 .md/.pdf/纯文本。

> 📦 历史已闭合指针（10-16 ~ 10-24）+ 运维总则（10-18 禁令清理）+ 运维规程（10-06 归档）+ 运维口径（10-05 代理）· ✅ 均已闭合 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 23:2x」节。**关键常驻**：① 外网命令须显式带 proxy（P=http://172.19.92.25:13128）；② 装包用 --target 或独立 venv，🚫 不动共享 py310 env。

## 📊 进度快照（每次唤醒必须更新，供远程巡检）

> 固定格式写在 `MEMORY_HARNESS.md` 最顶部，便于运维一条命令读到全局状态。

```
PHASE:        <当前阶段>
已完成:       <阶段清单>
当前动作:     <本次唤醒在做什么>
下一步:       <下次唤醒要做什么>
阻塞:         <无 / 具体阻塞 + 需要运维做什么>
ERROR_COUNT:  <n>
```

⚠️ `WAITING` 只写在 `MEMORY_HARNESS.md` 的顶部单独一行
（`baize_harness_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它来决定睡眠时长）。
绝不要在正文、快照或流水里再出现以 `WAITING:` 开头的行 —— 否则会误触发 30 分钟长睡。

运维巡检方式：外部运维 `git pull` 读 `MEMORY_HARNESS.md` 顶部 + `harness/` 下的报告即可，不需要登录服务器。

---

## 0. 任务概述

目的：横向理解「agent harness」这一类系统 —— 它们的工程实现差异，以及它们在真实软件工程任务上的能力差异。

| 线 | 内容 | 产出 |
|:--|:--|:--|
| H-B | 源码分析（从 cline 开始） | `harness/<name>_SOURCE_ANALYSIS.html`（自包含） |
| H-A | SWE-bench 横评（cline / opencode / deepseek harness 等） | `harness/SWEBENCH_COMPARE.html` + 结果表 |

代码位置：`/nas_train/app.e0031982/harness/`

> 📦 🔍 既有同类研究线（2026-10-02 勘察，已闭合）→ ARCHIVE_OPERATOR_HARNESS.md；`/nas_train/app.e0031982/harness/` 下 9 月线产物作纯输入复用，loop.sh 已停不重启。需要时再读。

---

## 1. H-A —— SWE-bench 横评

### 1.1 🔴 第 0 步（必做，先做）：可行性核查

在跑任何评测之前，逐条查清并报给运维：

| # | 查什么 | 怎么查 |
|:--|:--|:--|
| 1 | `harness/` 下有哪些 harness、各自版本 / 形态（CLI？插件？）| `ls -la` + 各自 `README` / `package.json` / `pyproject.toml` |
| 2 | 每个 harness 怎么启动、接什么模型（是否要 API key、能否接本地模型）| 读文档 + 试 `--help` |
| 3 | 模型可用性：本机能调哪些模型？（DeepSeek API？本地 vLLM？）| 实测一次最小调用 |
| 4 | SWE-bench 数据集：能否取到？取哪个子集？ | ⚠️ **现行口径 = SWE-bench Verified 500 题（不是 Lite 300）**；见 §用户令·2026-11-06 22:4x |
| 5 | 评测容器 / 沙箱：见下方「§1.1-bis 无 Docker 路线」 | `docker info`；不可用就按 §1.1-bis 改道 |
| 6 | 磁盘/时长预估：跑 N 条大概要多久、多少磁盘 | 按单条实测反推 |

🚫 第 0 步没通过之前，不许"假装跑了"或"用其他指标冒充 SWE-bench" —— 如实报告阻塞。

> 📦 §1.1-bis 无 Docker 路线 + 连通性测试 + sb-cli 合规 + 路线优先级 已归档 → run/ARCHIVE_OPERATOR_HARNESS.md；结论：R1 unshare 沙箱路线已选定并实现，2100 条评测已完成，pypi/内网镜像可用，docker 不可用。需要时再读。

### 1.2 评测设计（核查通过后）
