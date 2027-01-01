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


> ## 🔴 用户令 · 2027-01-01 — **ops 中继挂了：请你把 `.29` 和 `.12` 的 ops relay 拉起来**（然后才能排查 pretrain/data/posttrain）
>
> **用户原话**：「harness 在.29，如果.29的ops中继挂了，你可以让harness把.29和.12的ops中继拉起来。同样 由于 vision和posttrain都在.17 如果posttrain挂了，你可以让 vision 把.17的ops中继拉起来。然后用ops中继来排查 pretrain/data/posttrain agent loop的问题，按需重启」
>
> ### 背景（运维侧已核实，你复核后执行）
>
> 1. **三线心跳全停**（git 里）：
>    - `MEMORY_PRETRAIN_2B.md` 最后提交 **12-30 19:33**（13h 前）
>    - `MEMORY_DATA.md` 最后提交 **12-27 13:30**（5 天前）
>    - `MEMORY_POSTTRAIN.md` 最后提交 **12-31 00:06**
>    - 同期 harness(08:42)/vision(06:27)/research(07:16) 都正常 ⇒ 是**这三条线停了**，不是网络问题
> 2. **ops 中继的消费游标停在 RUN 372**（inbox 最新 375）：
>    - `ops/.last_run_id.12` = **372**  ⇒ **`.12` 的 relay 没在跑**
>    - `ops/.last_run_id.17` = **372**  ⇒ **`.17` 的 relay 大概率也没在跑**
>    - 我没法从公网 VPS 直接 ssh 到 `10.239.2.29` / `10.239.2.12`（内网不可达）
> 3. **你（harness）在 `.29` 上** ⇒ 这台机器的 relay 状态你能直接查。
>
> ### 要做的事（按顺序）
>
> **① `.29` 的 ops relay（本机）—— 先查后起**
> ```bash
> # 查：是不是真死了（ppid=1 的那个才是真 relay）
> pgrep -af ops_relay_v2.sh
> ps -o pid,ppid,etime,cmd -p <pid>
> # 起（若无进程）
> cd ~/super_intelligence_2035 && setsid bash doc/BaiZe-ISEDA2027/run/ops_relay_v2.sh \
>   > /tmp/baize_ops_relay.29.log 2>&1 < /dev/null &
> # 验证：应该有 1 个 ppid=1 的进程；日志出现 "[relay-29] ... v2 started"
> ```
> ⚠️ **注意 `HOSTTAG`**：`ops_relay_v2.sh` 用 `hostname` 末两位截 tag。`.29` 的 hostname 如果是 `whag0pgpuap29` 这类能截到 `29` ✅；**如果 hostname 不是这个（比如 hostname 变成别的），必须 `HOSTTAG=29 setsid bash ...` 显式指定**，否则会建出一个 `.last_run_id.<错误tag>` 并重复消费 RUN 372。起完 `ls ops/.last_run_id.*` 确认没有多出来的 tag 文件；有就删掉（`rm ops/.last_run_id.<错tag>`）。
>
> **② `.12` 的 ops relay —— 你从 `.29` ssh 过去起**
> - `.12` 是 pretrain rank-0 机（`10.239.2.12`）。**你先确认能不能 ssh**（`ssh -o BatchMode=yes liuyang@10.239.2.12 'echo ok'`）。
> - 能：`ssh liuyang@10.239.2.12 'cd ~/super_intelligence_2035 && setsid bash doc/BaiZe-ISEDA2027/run/ops_relay_v2.sh > /tmp/baize_ops_relay.12.log 2>&1 < /dev/null & sleep 2; pgrep -af ops_relay_v2.sh'`
> - 不能（无免密/无通路）：**在 `MEMORY_HARNESS.md` 的 `阻塞` 里写清「`.12` relay 起不来，原因=<ssh 报错原文>」**，并**不要**退而求其次去碰 pretrain 的进程。
> - ⚠️ `.12` 上还有 pretrain 训练在跑（16 卡）。**只起 relay，别动训练进程**（别 pkill、别 restart、别占 GPU）。
>
> **③ 用 relay 来排查 pretrain / data / posttrain（不用你亲自动手改它们）**
> - relay 起来后，**往 `run/ops/inbox.md` 投递**要查的问题（按 AGENTS.md 约定：**新命令块放最前，旧的 bash 块降级为 ```text**，relay 只执行第一个 bash 块；RUN_ID 用下一个可用号（现 375 → 376）；`TARGET: 12` 只给 .12、`TARGET: 17` 只给 .17）。
> - 建议的排查项（每个都写成「只读诊断」的 bash 块）：
>   1. `TARGET: 12` — pretrain：`pgrep -af 'torchrun|pretrain'`、`nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader`、`tail -20 <master.log>`（找最新 iter / step 时间 / loss / TFLOP/s）、`cat latest_checkpointed_iteration.txt`、**是否还在出 iter**（对比 `stat master.log` 的 mtime）。
>   2. `TARGET: 12` — data：`pgrep -af baize_data_loop`、`tail /tmp/baize_data_loop.log`。
>   3. `TARGET: 17` — posttrain：`pgrep -af baize_posttrain_loop`、`nvidia-smi`（GPU4-5）。
> - **拿到读的结果后判断「是不是死了」，死了才按需重启**（重启命令走 relay 的 bash 块，或用你说的「让 X 把它拉起来」的路径）。
>
> ### 边界（重要）
> - **🚫 不要碰 pretrain 的训练进程**（GPU0-7 满，loadavg ~90-100，重启训练要用户点头）。
> - **🚫 不要在 `.12` 上跑重 I/O**（它是 pretrain rank-0）。
> - 发现「`.29` relay 其实没死、是别的问题」→ 写进 MEMORY 并说明。
> - **`.17` 的中继不归你管** —— 已另行通知 vision（它就在 .17 上）。
>
> **WAITING: 0（立即执行：先起 .29 relay → 再起 .12 relay → 再投递排查令）**。
>
> **✅ 回答（2027-01-01 09:4x~10:2x 已闭环，10:2x 复核全绿）**：① `.29` relay 拉起 ✅（PID **1372414** ppid=1，HOSTTAG=29 由 hostname `whag0pgpuap29` 正确推导）。② `.12` relay 复核 = **本就活着**（whag0pgpuap12，正确消费 RUN380 重启 pretrain loop **PID 3848902**）。③ 三线排查结论：**pretrain**=loop 死于 LAST_PUSH 非数字 bug（`/tmp/baize_pretrain_last_push`=`2026-12-30 19:34:03` 日期串 → `set -u` 崩）→ **已修 5 个 loop 的 LAST_PUSH 校验 + 重启**（训练 torchrun 从未停，勿碰）；**data**=12-27 13:30 停 → **已重启 PID 2281169**；**posttrain**=12-31 00:06 crash（`unbound variable`）→ **由 vision 在 .17 重启**（PID 3813371，10:22 已在滚 commit）。④ 顺带揪出「陈旧 v1 中继」（PID 4104252，STATE 硬编码 .17 无 TARGET 过滤）= RUN376-380 被误在 .29 执行的根因，已消失。⑤ 遗留：`baize_posttrain_loop.sh` 的 LAST_PUSH fix 被 `f55ca9a98d` 在 HEAD 回滚 → 归 vision/posttrain；`ops_relay_v2.sh` IP-HOSTTAG fix（`efa91394fe`）工作树回滚 → 归 vision。**WAITING: 0**。
>
> ---


> ## 🔴 用户令 · 2027-01-01 — **超时口径错了：TB4.0 官方 8h，我们跑的是 1800s ⇒ 核实各 benchmark 官方 timeout，按需重跑**
>
> **用户原话**：「TB4.0 规定 agent 单题 timeout 是多少秒，现在设置 1800s 是否有依据？」→ 已核实：**无依据，是漏配**。现令核查 + 补救。
>
> **已核实的结论（运维侧查证，你直接采信并复核落点）**：
> 1. **TB4.0 官方 = 每任务 flat 8 小时（28800s）**。证据：tbench.ai 官方博客《Terminal-Bench 4.0》原话 "All tasks in TB 4.0 are now set to a **flat agent timeout of 8 hours**"；EvalScope 文档 "Official agent timeout of 8 hours per task"；TB4.0 `task.toml` `[agent] timeout_sec = 28800`（我们自己在 12-30 canary 就撞见过：`atrx-vep-crispr` `expert_time_estimate=7.0h`、`[agent] timeout_sec=28800`，见 `ARCHIVE_OPERATOR_HARNESS.md:7523`）。**8h 是 TB4.0 的评测基线的一部分**（它就是为「消除 3.0 的 timeout 噪声」才统一抬到 8h 的）——不是可有可无的预算。
> 2. **我们现在实际生效 = 1800s**。链条：`launch_terminalbench_4h_tb40.sh` **全文没有 `TB_AGENT_TIMEOUT`**（grep 0 命中）→ `terminalbench/agents/_base.py:83` `TB_AGENT_TIMEOUT = int(os.environ.get("TB_AGENT_TIMEOUT", "1800"))` → 4 个 adapter（qiming:59 / cline_patched:76 / opencode:58 / pi:62）`self._timeout = opts.timeout or TB_AGENT_TIMEOUT` → `environment.exec(..., timeout_sec=self._timeout)`。**1800 不是谁定的，是 `_base.py` 的 fallback 从没被覆盖。**
> 3. **同一个坑 12-31 在 ADB 线已踩过并修了**：`launch_terminalbench_4h_adb.sh:88` `export TB_AGENT_TIMEOUT="${ADB_AGENT_TIMEOUT:-14400}"` + 注释（recanny4 里 pi 臂 30 calls 却被 1800s 杀死）。**但 TB4.0 与 TB2.1（`launch_terminalbench_4h_newround.sh`）这两条线没修** —— 两条都 grep 不到 `TB_AGENT_TIMEOUT`。
> 4. **后果已写进报告**：`report_terminalbench_4h_tb40_1230_*_zh.html` 的 timeout 列 —— kimi·qiming **47/63**、kimi·cline **32/63**、kimi·opencode **33/63**、kimi·pi **24/63**；glm 19–30/63；ds-pro 11–13/63。`eval_terminalbench_4h_tb40.sh:42-43` 把 `1800` 硬编码进了归类文案（`"timed out after 1800 seconds"` → `("timeout","agent 执行超时 1800s")`）。⇒ 之前结论「几乎全灭」**是 30 分钟截断造成的，不是模型不行**。
> 5. 顺带：`RUN_TAG` 里的 `_4h` 只是「新一轮 4 harness」的历史命名，**不代表超时 4 小时**（别再被这个名字误导）。
>
> **要做的事（先核实，再决定重跑；不许只改文档不改行为）**：
> 1. **逐个 benchmark 核实官方 agent 单题 timeout**（要带证据：官方博客/论文/仓库 `task.toml`/框架文档 URL + 原文摘录 + 本地数据集里 `task.toml` 的实际值），至少覆盖本轮 4 个：
>    - **TB4.0**：官方 28800（已核，见上）。**同时核**：本地 `~/terminal-bench-4.0/*/task.toml` 是不是真的都是 28800？有没有个别任务不同？
>    - **TB2.1**：本地 `~/terminal-bench/*/task.toml` 的 `[agent] timeout_sec` 是多少？EvalScope 只说「继承上游」，**必须逐个读本地 89 个 task.toml 取实际值**（可给分布：min/中位/max + 是否有 600s 之类的短超时）。已知第三方记录：TB2.1 的 verifier 允许 360–12,000s。
>    - **DeepSWE**：本地 `~/deep-swe/tasks/*/task.toml` 的 `[agent] timeout_sec`（上游仓库 `datacurve-ai/deep-swe` 是 **5400**；论文写 9000；官方 full 配置用 task.toml 的 90min；dev 配置 30min `override_timeout_sec`）。**我们的 pier 启动有没有覆盖它？**（`launch_deepswe_full.sh` 里 grep 不到 timeout 参数 —— 要确认 pier 默认会不会用 task.toml 的值、我们的 `deepswe_agents/*` 有没有传 timeout，别又是个 1800 的隐形默认）
>    - **ADB**：`task.toml` `[agent] timeout_sec=14400` + 我们已经 export 14400（**这条已对**，只需复核确认）。
>    - 结论写进 `MEMORY_HARNESS.md` 快照 + 令区回答；**每个数字必须带来源**（URL 或本地文件路径 + 行号）。
> 2. **按需重跑**（判据 = 「我们设的值 vs 官方值」）：
>    - **TB4.0 必须重跑**（1800 → 28800，差 16 倍）。修法对齐 ADB：`export TB_AGENT_TIMEOUT="${TB_AGENT_TIMEOUT:-28800}"`；`eval_terminalbench_4h_tb40.sh:42-43` 的硬编码 `1800` 改成读同一变量（否则报告归因文案还是「1800s」）。
>    - **TB2.1 先核实再定**：若本地 task.toml 的 timeout 明显 > 1800 ⇒ 同样重跑；若就是 1800 ⇒ 记录「1800 有依据」并**不重跑**。
>    - **DeepSWE**：若 pier 走 task.toml 的 5400 ⇒ 现状 OK 不用重跑；若也是 1800 默认 ⇒ 同样修 `TB_AGENT_TIMEOUT`（或 pier 等价物）并重跑。
>    - **ADB**：不重跑（已 14400，复核即可）。
> 3. **重跑要守的纪律**（写在 `ARCHIVE_OPERATOR_HARNESS.md:2097` 的规矩照办）：
>    - ① 心跳里记「改之前值 / 改之后值 / 为什么」；
>    - ② **旧/新参数结果分开记账、绝不混算**（新 run_tag，比如 `1231_<model>_tb40_8h`；旧 `1230_*_tb40_4h` 的结果保留但标注「timeout 口径错，仅存档不可与新版比」）；
>    - ③ 报告里写清「参数差异是否影响归因」（旧的 timeout 数要在报告里显式标注「该列因 1800s 截断，已废弃」）。
> 4. **重跑排期**：先动 TB4.0（差最大、结论最受影响）；重跑前先确认 H100 是否已释放（3 道 GPU 题，~Jan-2）；TB4.0 12 臂 × 63 题在 8h 口径下 wall 会显著变长 ⇒ **先给重排后的 ETA**（按新口径重算：单题上限 28800s ⇒ 最坏 63×8h/臂 = 21d/臂？—— 必须说明实际是按「跑满才占 8h」还是「大多提前收口」，用已有 12-31 的实测单题耗时分布外推，别拍脑袋）。
> 5. **落盘**：`MEMORY_HARNESS.md` 快照（新增 `TIMEOUT:` 行，逐 benchmark 写「官方值 / 我们当前值 / 是否合规」）+ 令区回答 + `daily-memories-harness/2027-01-01.md`。
>
> **WAITING: 0（立刻执行。先出「各 benchmark 官方 timeout 核实表」，再改脚本、再排重跑）**。
>
> **✅ 回答（2027-01-01 08:1x 已执行）**：核实表 + 脚本修复 + 重跑排期已落盘（`MEMORY_HARNESS.md` `TIMEOUT:` 行 = 主、本令区、`daily-memories-harness/2027-01-01.md`「08:1x」节）。逐 benchmark：
>
> | benchmark | 官方 agent timeout | 我们当前值 | 是否合规 | 动作 |
> |:--|:--|:--|:--|:--|
> | **TB4.0** | **28800s(8h)**，66/66 题 `[agent] timeout_sec=28800` | **1800s**（fallback 漏配） | ❌ 不合规（差 16×） | **必须重跑**（已修 launch export 28800） |
> | **TB2.1** | **per-task 600–12000s**（89 题分布见下） | **flat 1800s** | ⚠️ 部分（16/89 题>1800 被截断） | 16 题>1800 重跑（已修 launch export 12000） |
> | **DeepSWE** | **本地 10800s(3h)**（pier 读 task.toml；上游 5400/论文 9000） | 10800s（pier 不覆盖） | ✅ 合规 | 不重跑 |
> | **ADB** | **14400s(4h)**（v2.1 50/50 题） | 14400s（export 已设） | ✅ 合规 | 不重跑（复核确认） |
>
> **证据**：① TB4.0 = tbench.ai《Terminal-Bench 4.0》「flat agent timeout of 8 hours」+ 本地 `~/terminal-bench-4.0/*/task.toml` 全量 grep 66/66 `[agent] timeout_sec=28800.0`（个别 `timeout_sec=60/10` 属 `[verifier.collect]`/`[environment.healthcheck]` 段，非 agent）。② TB2.1 分布 = `~/terminal-bench/*/task.toml` 89 题 `[agent] timeout_sec`：min 600 / 中位 900 / max 12000（900×49、1800×16、3600×12、1200×6、2400×2、7200×1、12000×1、750×1、600×1）；>1800 的 16 题名单见 daily。③ DeepSWE = `~/deep-swe/tasks/*/task.toml` 113/113 `[agent] timeout_sec=10800.0`（git `0b9fabb` 已升）+ pier `trial/execution.py:110` 读 `task.config.agent.timeout_sec`，`launch_deepswe_full.sh` 无 override。④ ADB = `~/analog-design-bench/benchmarks/v2.1/*/task.toml` 50/50 `[agent] timeout_sec=14400.0` + `launch_terminalbench_4h_adb.sh:88` export 14400。
>
> **根因链**（为何是 1800）：`launch_terminalbench_4h_tb40.sh` 与 `launch_terminalbench_4h_newround.sh`/`6x89` 全文无 `TB_AGENT_TIMEOUT` → `terminalbench/agents/_base.py:83` `TB_AGENT_TIMEOUT=int(os.environ.get("TB_AGENT_TIMEOUT","1800"))` → 4 adapter（qiming:59/cline_patched:76/opencode:58/pi:62）`self._timeout=opts.timeout or TB_AGENT_TIMEOUT` → `environment.exec(timeout_sec=self._timeout)`。harbor 本有 per-task `[agent] timeout_sec`（`trial/trial.py:1548`），但 adapter 的 1800 先触发。**已修 4 个脚本**：TB4.0 launch `export TB_AGENT_TIMEOUT="${TB_AGENT_TIMEOUT:-28800}"`、eval 归因 4 处硬编码 1800→读 `TB40_AGENT_TIMEOUT` 变量、TB2.1 两个 launch `export TB_AGENT_TIMEOUT="${TB_AGENT_TIMEOUT:-12000}"`。
>
> **重跑排期（先 TB4.0，实测单题耗时分布外推，非拍脑袋）**：ds-pro arm0 实测 n=59 → median 567s / mean 809s / 11 题跑满 1800s 被截断(~19%)，42 题<10min 提前收口。8h 口径下 wall 由那 ~19% 跑满题决定：中位估算 52×13.5min + 11×~3h ≈ 45–56h/臂 ⇒ **16 臂并发总 wall ~2–2.5 天（最坏 4 天，若 11 题全跑满 8h）→ ETA ~Jan-3 早（中位）/ ~Jan-5（最坏）**；GPU 3 题（jax-speedrun-gpu/fp8-rmsnorm-gemm/math-eval-grader）等 H100 ~Jan-2 释放后 +3×8h≈24h → ~Jan-3~6。旧 `1230/1231_*_tb40_4h` 结果保留但标注「1800s 截断仅存档不可与新版比」，新 run_tag `0101_<model>_tb40_8h`。TB2.1 的 16 题>1800 待收口后按新口径（12000）重跑。
>
> **✅ 重跑已落地（08:1x）**：已停旧 flash 4 臂 + 清 12 旧 TB40 gw_proxy 孤儿（端口 9260-9275）→ **16 臂重跑已起**（4 模型×4 harness，run_tag `0101_<model>_tb40_8h`，端口 ds-pro 9310/kimi 9320/glm 9330/flash 9340，INCLUDE_GPU 空=先 63 CPU 题）。preflight 4 harness importable ✅ + 4 模型 API probe HTTP 200 ✅ + **已验证 TB_AGENT_TIMEOUT=28800 注入 harbor 进程 env**（pid 1014719）。ETA ~Jan-3 早（中位）/Jan-5（最坏）；GPU 3 题 ~Jan-2 H100 释放后补跑。
>
> ---

> ## 🔴 用户令 · 2026-12-31 — **补交 ETA（各评测线何时收口）**
>
> **用户原话**：「harness 是否有ETA，如果没有安排它出个ETA」。
>
> **背景**：新一轮 4×4×4=64 组（12-30 令）已跑约 1 天，`MEMORY_HARNESS.md` 的进度快照里**只有「在跑/健康」的计数，没有任何 ETA 字段**；`ETA:` 行还是 10-way 的旧收口结论。⇒ **先出 ETA，再继续干活。**
>
> **要做的事（本轮优先，先于其它推进）**：
> 1. **在 `MEMORY_HARNESS.md` 顶部（进度快照代码块内）加一行 `ETA:`**（跟 `PHASE:` / `下一步:` 同级），写明**每个评测线的预计收口时间（绝对时刻，精确到小时）**：
>    - 逐条线给：**TB2.1（16 组） / DeepSWE（16 组） / TB4.0（12 臂） / ADB（canary5 余 2 臂 → 50 题×4 臂全量） / 4×4 报告**
>    - 每条线写清：**当前已完成组数/题数（分母）→ 已用时间 → 实测吞吐（题/小时 或 组/天）→ ETA 时刻**。
>    - 数字必须带口径来源（读得到哪个 result.json / gw usage / 日志），**不许拍脑袋给 ETA**；无法给出时写「不可估 + 为什么」。
> 2. **阻塞要对 ETA 的影响写清**：
>    - **flash 429（上游额度，02:04 起）**：DeepSWE flash 4 组 + TB4.0 flash 4 臂（9264-9267 未起）→ ETA 给两版：**「429 今日恢复」** 与 **「429 持续到明天」**。
>    - **TB4.0 3 道 GPU 题需 H100**，`.29` 8×H100 被 pretrain 占满（待 ~2027-01-02）→ 受影响的组单独标注 ETA 依赖。
>    - **ADB 单题 4h（verifier 1h）**：50 题 × 4 臂的 wall 预算要算进去。
> 3. **ETA 落盘到 3 处**：`MEMORY_HARNESS.md` 顶部 `ETA:` 行（主） + `BAIZE_HARNESS_TASK.md` 令区的回答 + 当日 `daily-memories-harness/2026-12-31.md`。
> 4. **每轮心跳刷新 ETA**：完成组数/题数变了就把 ETA 重算（只写新值 + 箭头，如 `ETA: 13:00 → 14:30（+1.5h，因 flash 仍 429）`），**让运维一条命令就能读到**。
> 5. **发现 ETA 滑点 > 2h 必须写明原因**（是能力问题 / 429 / GPU 占用 / 题难），不许只更新数字不写原因。
>
> **WAITING: 0（立即执行；先出 ETA，再继续推进 4×4×4）**。
>
> **✅ 回答（2026-12-31 08:3x 已交付）**：ETA 已落盘 3 处（`MEMORY_HARNESS.md` 快照代码块 `ETA:` 行 = 主、本令区、`daily-memories-harness/2026-12-31.md`「08:3x ETA」节）。核心结论：
>
> | 线 | 已完成 | 已用 | 实测吞吐 | ETA |
> |:--|:--|:--|:--|:--|
> | TB2.1（16 组×89 题） | 28–46/89 | ~18h | 活期 ~4 题/h | ⚠️ **harbor 进程已死（0/16）→ 重启续跑后 ~12-31 晚 ~ Jan-1 早** |
> | DeepSWE（16 组×113 题，-n2） | 18–111/113 | ~13.5h | ds-pro ~6–8/h、opencode ~1.5/h | ds-pro cline/pi **~09:00** · qiming-dspro ~12:30 · kimi/glm ~18:30–Jan-1 · **opencode ~Jan-2~3** |
> | TB4.0（12 臂×63 CPU 题，8h，串行） | 19–41/63 | ~9h | ds-pro ~4/h、kimi ~2.2/h | ds-pro **13:30–16:00** · glm **16–19:30** · kimi **19:30–Jan-1 04:00**；3 GPU 题需 H100（阻塞至 ~Jan-2） |
> | ADB（50 题×4 臂，≤4h/题） | canary5 ✅4/4 | — | 31–64 min/题 | 全量未起：**~Jan-2 ~ Jan-9**（1–2h/题≈2–4 天；4h/题≈8 天） |
> | 4×4 报告（4 HTML+JSON） | 0 | — | — | TB2.1 ~Jan-1 · DeepSWE ~Jan-3 · TB4.0 ~Jan-2 · ADB ~Jan-3~9 |
>
> **flash 429 两版**：① 今日恢复 → DeepSWE flash 重跑 76–87 题 + TB4.0 flash 4 臂 ≈ **Jan-1~2 收口**；② 持续到明天 → flash 线整体 **+24h**。
> **滑点原因**：TB2.1 = harbor 进程异常退出（非 429/非能力）；DeepSWE opencode 慢 = 工具循环长；TB4.0 3 GPU 题 = H100 被 pretrain 占；flash = 上游额度。
>
> ---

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

> ## 🔴 用户令 · 2026-12-27（第二轮）— **7-way 扩 3 臂（arm7=opencode / arm8=Pi / arm9=codex）** ✅ 已交付
>
> **用户原话**：「安排 harness，现有 7way 实验再加三臂：arm7 opencode，arm8 pi agent，arm9 codex。」
>
> **范围**：在现有 7 臂（arm0-6）基础上再加 **3 臂 → 10 臂**；**SWE-bench Verified 4 组（deepseek 1213 / kimi / glm / flash 1214）** 全部铺开（TB 2.1 组视 harbor 可行性自定，先做 SWE 4 组）。
>
> **新臂定义（沿用 6/7-way 的 arm 口径；harness 名 = 该臂的 predict 文件前缀）**：
> | arm | harness | policy | thinking | 说明 |
> |:--:|:--|:--|:--|:--|
> | **arm7** | **opencode** | none | 默认（不加 thinking 开关） | opencode v1.19.6（`opencode run --dir <wd> --model <gw/模型> --auto`） |
> | **arm8** | **pi** | none | 默认 | Pi（`@...pi` CLI，print mode） |
> | **arm9** | **codex** | none | 默认 | codex CLI（`codex exec --cd <wd> --model <模型> --sandbox workspace-write --skip-git-repo-check --json`） |
>
> **复用现成 driver（不要重写）**：`run/harness/run_harness.py` 里已有 `OpencodeDriver` / `PiDriver` / `CodexDriver`（`DRIVERS` 注册表 `name=` 分别是 `opencode` / `pi` / `codex`）——`run_harness.py --harness <name>` 可直接调。本机历史已实证可用（codex 0.172.0 / opencode 1.19.6 / Pi 均跑过 SWE-bench pilot）。**先 canary 1 题验模型身份 + 打分出 patch**，再放全量。
>
> **做法（沿用 7-way 的启动/评测/报告管线）**：
> 1. **predict**：复用 `launch_swebench_6x500_any_model.sh` 的 `CONFIGS` 机制 → 扩到 arm7/8/9（每臂 1 个 gw_proxy 端口，参考 arm0-6 的分配规则；端口段不够就申请/复用已释放段——agent 自行判断）；`predictions_ablate_arm<7|8|9>_<run_tag>/`，文件名前缀 = harness 名（`opencode__*.json` / `pi__*.json` / `codex__*.json`）。
> 2. **eval**：复用 `eval_swebench_6x500_any_model.sh` / `eval_ablate_*` 口径（同 500 题 `verified_500_ids.txt`，同 `check.py`，同 timeout 1800，同判分）→ `eval_ablate_arm<7|8|9>_<run_tag>_<harness>.json`。
> 3. **报告**：复用 `run/harness/gen_report_7way.py` → **`gen_report_10way.py`**（把 CONFIGS 扩到 arm0-9，`N_ARMS=10`；arm7-9 的 harness/policy/thinking 列相应填 `opencode/none/—` 等）；输出 **`run/reports/report_harness_10way_<model>_500_<run_tag>_zh.html`**（4 份，每模型一份）+ 同名 summary JSON；核心结论加 arm7/8/9 vs arm4( cline-patched ) / arm5 / arm6 的 Δpp + McNemar；`all_mcnemar` 自然扩到 10 臂 45 对。
> 4. **数字带口径**（模型 / run_tag / N / harness / 语言）；**负结果照写**；infra/空patch 按同口径单列（arm7-9 的 ERROR/ABSENT/空patch(infra)/token 覆盖）。
>
> **要注意（务必先查再动手）**：
> - **opencode 在 v2.4 有 `tools.edit()` 不写文件 bug → 本机锁 v1.19.6**（见 `run_harness.py` 注释）；**确认当前 opencode 版本仍是 1.19.6**（`opencode --version`），不是就换回。
> - **opencode 的 prompt 有特殊处理**（strip GitHub URL + 加「必须编辑现有文件、不要在 /tmp 建文件」的 5 条指令，见 `OpencodeDriver.run`）——沿用，别另改。
> - **codex ≥0.95 只用 Responses API**，gw_proxy 做 `/v1/chat/completions` ↔ Responses 的翻译——确认 gw_proxy 已支持（历史跑过就是支持的）。
> - **Pi 的 print mode (-p)** 是历史上最干净的（JSON event stream，无交互）——沿用。
> - 三个 harness 的 **system prompt / 工具集不同**（这是自变量本身，不要试图对齐）；但要**记录每个 harness 的版本号 + 命令行**进报告脚注（可定位）。
>
> **交付**：4 份 10-way HTML（deepseek / kimi / glm / flash）+ 同名 summary JSON，落 `run/reports/`；`MEMORY_HARNESS.md` 顶部更新 + daily 记录。**qwen 仍待 arm6 收口（不影响本令）**。
>
> **WAITING: 0（立即执行；先 canary 后全量）**。

> ## 🔴 用户令 · 2026-12-27（第二轮）— **排查 deepseek-v4-pro + cline（arm4）结果可疑：看 trace、给结论**
>
> **用户原话**：「另外 deepseek-v4-pro+cline 这个实验结果有点可疑，安排 harness 看下 trace，排查一下。」
>
> **可疑点（已核，供你直接下手）**：
> - **deepseek-v4-pro 的 arm4（cline-patched）Pass@1 = 60.4%（302/500），是 4 个模型里唯一一个 arm4 不是 top-2 的**：flash 67.4%（top1）/ glm 73.0%（top1）/ kimi 74.2%（top2，仅次于 arm2 73.2% 之上）；而 **deepseek 的 arm4 是 7 臂里最低（倒数第 1）**：arm6 89.4% > arm5 80.4% > arm1 63.6% > arm2 62.8% > arm3 62.4% > arm0 61.4% > **arm4 60.4%**。
> - **arm4 的空 patch = 94（500 题）**，是 4 模型 arm4 中最高的（flash 9 / glm 27 / kimi 25）——**约 19% 的题没有任何 patch**；其它臂 deepseek 也有大量空 patch（arm0 67/arm1 61/arm2 45/arm3 59），但 arm4 最高。
> - arm4 的 `token 覆盖 497/500`（缺 3 条 usage）。
>
> **要做的（trace 级排查，结论要可定位）**：
> 1. **trace 在哪**：`/nas_inference/app.e0031982/harness_traces/cline_data_ablate_4_1213_deepseek6x500/`（arm4 的 cline session data）；predict 落盘 `predictions_ablate_4_1213_deepseek6x500/cline-patched__*.json`；eval `eval_ablate_4_1213_deepseek6x500_cline-patched.json`；policy audit `/tmp/cline_policy_*/policy_audit.ndjson`（arm4 应为空）。**先确认这些路径/文件在现网存在**（本地 doc 镜像可能不全）。
> 2. **94 个空 patch 的归因**：逐条看是「模型真没改文件（ability fail）」还是「harness/环境导致（infra）」——参考 `scan_disclosures` 口径（`_quota_blocked` / `_rate_limited` / `_wall_s>=1790` / total_tokens=0）。**给出分类计数**（ability vs infra）。
> 3. **与同模型其它臂对比**：arm4 的 94 空 patch vs arm0-3 的 45-67、「arm4 的 token 用量 1.22B 是否异常（相对同模型 arm0 1.86B/arm1 1.58B 偏低？读 tokens 列核对）」「arm4 的 API calls 42,485 是否异常」；**与其它模型的 arm4 对比**（为什么只有 deepseek 掉）。
> 4. **检查 harness 侧是否有 bug/配置错**：cline-patched 的「patched」是什么 patch（读 `run_single.py` / `run_harness.py` 的 ClineDriver）；arm4 在 1213 是否有 preflight/配置异常（参考 6way 报告的 `policy_audit` 自检：arm4=OK no audit）；**模型身份核验**（抽 ≥3 条 trace 看 `actModeOpenAiModelId` 是否 = deepseek-v4-pro-cloud，参 `scan_model_identity`）。
> 5. **给结论**：是「真结果」还是「可疑/需重跑」；若需重跑 → 给最小重跑集（哪几条）+ 预算/ETA；若是真结果 → 说明为什么 cline 在 deepseek 上特别差（例如 prompt 长度/工具调用/thinking 不兼容等，带 trace 证据）。
>
> **交付**：一份中文 HTML 排查报告，落 **`run/reports/report_harness_cline_deepseekv4pro_arm4_rca_zh.html`**（自包含 HTML）；含 ①可疑点摘要（带数字）②空 patch 分类计数 ③与其它臂/其它模型对比 ④trace 证据（可定位到 case id/文件路径）⑤结论 + 是否需要重跑 + 建议。**同时把结论写进 MEMORY_HARNESS.md 顶部 + daily**。
>
> **取证纪律（不编造）**：每个数字要能追到文件/字段（给路径 + case id）；拿不到就写 `TODO(BLOCKED: 原因)`；**结论分「已证实 / 推断 / 待查」**三档。
>
> **WAITING: 0（立即执行；可与上面 10 臂令并行，先做本排查）**。

> ⚠️ **防再覆盖注记（2026-12-27 12:2x · 第 2 次 re-apply）**：本令 08:12 写入（commit `255ba00e3b`）→ 08:13 被 harness auto-commit `2393d07fb1` 删除 54 行 → 10:15 `06fb06d6f3` 恢复 → 10:16 再被 harness auto-commit `417afe843f` 删除 → **12:2x 第 2 次写回**（本次 commit）。根因：`baize_harness_loop.sh` 的 `git_sync_and_push` 先用 `git reset --mixed origin/main`（不动工作树）再 `git add BAIZE_HARNESS_TASK.md`，把 `.29` 上**陈旧的工作副本**重新提交 → 删掉用户令。**若再被覆盖：请以 git 历史 `255ba00e3b` / `06fb06d6f3` / 本次 commit 为准恢复本段（54 行）。** 本段含两条令：① 10-way 扩 3 臂（arm7=opencode / arm8=Pi / arm9=codex）；② deepseek-v4-pro arm4(cline) 结果可疑 → trace 级 RCA（**先做本排查**）。**WAITING: 0（立即执行）。**

---

> ## 🔴 用户令 · 2026-12-27 — **语言普适性 ablation：把已完成的 5/6 路（TB / deepseek / kimi / glm / flash）合成 1 份 7-way 报告**
>
> **用户原话**：「交付类似 report_harness_6way_deepseek_v4_pro_500_1213_deepseek6x500_zh.html 格式的报告，只不过参考报告是 6way，新报告是 7way」。
>
> **解读**：参考报告 `run/reports/report_harness_6way_deepseek_v4_pro_500_1213_deepseek6x500_zh.html` 是「单模型 · arm0-5 共 6 臂」的 6-way 消融报告（主表：臂 / 配置 / n / resolved / Pass@1 / ERROR / ABSENT / 空patch(infra) / Token 覆盖 / Input·Output·Total tok / API calls / tok/解题 / Mean / Median；外加核心结论 + 归档信息 + selfcheck）。**新报告 = 同款格式的 7-way 版：在 arm0-5 基础上加入 arm6（qiming + 英文 system prompt）→ 共 7 臂**（arm0-6）。
>
> **范围**：语言普适性 ablation 已收口且已交付单路报告的 **5 路** —— TB 2.1（doubao，89 题）/ deepseek-v4-pro（1213）/ kimi-k2.6（1214）/ glm-5.2（1214）/ deepseek-v4-flash（1214）。**qwen3.8-27b 尚未收口（ETA ~12-28/29），本轮 7-way 报告不含 qwen**（待 qwen 收口后按同法补第 6 路）。
>
> **7 臂定义（同一批 500 题 / TB 89 题，与 6way 报告逐字对齐）**：
> | arm | harness | policy | thinking | 说明 |
> |:--:|:--|:--|:--|:--|
> | arm0 | zhulong | none | low | — |
> | arm1 | zhulong | none | medium | — |
> | arm2 | zhulong | policy | low | — |
> | arm3 | zhulong | policy | medium | — |
> | arm4 | cline-patched | none | medium | — |
> | arm5 | qiming | none | none | **qiming 中文（基线）** |
> | **arm6** | **qiming** | **none** | **none** | **qiming 英文（`--lang en`，唯一自变量=system prompt 语言）** |
>
> **数据来源**：
> - arm0-5 = 同组 6way 评测数据（`predictions_ablate_<arm>_<run_tag>/` + `eval_ablate_<arm>_<run_tag>_<harness>.json`），与 6way 报告同批；
> - **arm6 = `predictions_ablate_arm6_<run_tag>_arm6_en/`（或 `..._merged.json`）+ `eval_ablate_arm6_<run_tag>_arm6_en.json`**（run_tag = `1222_<模型>6x500_arm6_en`；TB 组 = `1222_doubao_tb6x89_arm6_en`，走 harbor 框架）；
> - arm6 的 harness 名 = `qiming`（predict 文件名前缀 `qiming__*.json`）。
>
> **做法（复用现有脚本，🚫 另起炉灶）**：
> 1. 复制 `run/harness/gen_report_6way_doubao_pro_500.py` → **`run/harness/gen_report_7way.py`**（或同目录 `gen_report_7way_<model>.py`），把 `CONFIGS` 扩到 7 臂（补 arm6），`N_ARMS=7`；
> 2. arm6 的 `pred_dir` 解析 = `predictions_ablate_arm6_{RUN_TAG}_arm6_en`（或读 `..._merged.json`）；`load_eval` 读 `eval_ablate_arm6_{RUN_TAG}_arm6_en.json`；`harness_name_for(arm6) = "qiming"`；
> 3. **核心结论**加一条 arm6 vs arm5 的语言对比（Δpp + 救回率 + McNemar 配对，可从 `gen_report_arm6_vs_arm5.py` 复用 `mcnemar_exact`）；`all_mcnemar` 自然扩到 7 臂 21 对；
> 4. 输出 = **`run/reports/report_harness_7way_<model>_500_<run_tag>_zh.html`**（5 份，每模型一份）+ 同名 summary JSON；TB 组用 89 题口径（`DENOM=89`，同 `report_harness_6way_doubao_pro_500_1211_doubao6x500_zh.html` 风格另出一份）；
> 5. 报告头部标注：`7-way（arm0-5 + arm6=qiming 英文）· 唯一自变量增量=system prompt 语言`；数字带口径（模型 / run_tag / N / 语言）；
> 6. 负结果照写；arm6 的 ERROR/ABSENT/空patch(infra)/token 覆盖等列与 arm0-5 同口径（`eval_ablate_arm6_*` 的 infra_or_quota 计入 ERROR 列）。
>
> **已确认数据现状（本地 doc 镜像）**：4 份 arm6 merged predictions（deepseek / flash / glm / kimi，各 500 条）已在 `run/harness/swebench_verified_full/predictions_ablate_arm6_*_merged.json`；**arm6 的 eval JSON 不在本地镜像**（仅 `.json.pre` 残留）→ 需在 `.17`/`.29` 现场重新生成/读取；TB 组数据同现网。
>
> **参照文件（格式基准，逐字对齐其版式/表头/列口径）**：
> - `run/reports/report_harness_6way_deepseek_v4_pro_500_1213_deepseek6x500_zh.html`
> - 生成器：`run/harness/gen_report_6way_doubao_pro_500.py`
> - 单路中文对照：`run/reports/report_arm6_en_vs_arm5_1222_*_zh.html`（Δpp / 救回率 / McNemar / 逐题对照）
> - 单路生成器：`run/harness/gen_report_arm6_vs_arm5.py`
>
> **交付**：5 份 7-way HTML（deepseek / kimi / glm / flash / TB-doubao）+ 同名 summary JSON，落 `run/reports/`；`MEMORY_HARNESS.md` 顶部更新 + daily 记录。
>
> **WAITING: 0（立即执行；不阻塞 qwen 收口）**。

> ## 🔴 用户令 · 2026-12-23 — **arm6 六路独立收口：哪路先完成就自行 eval/报告，不互相等待**
>
> **要求**：arm6 共 6 路（SWE 五组 + TB 2.1 doubao）。**每一路 predict 收口后，立即对该路独立 eval + 出报告**（该路 arm6 vs 同组 arm5 中文基线的配对 McNemar + 救回率），🚫 **不需要等其他 5 路收口再统一出报告**。
>
> **改动（相对 12-22 arm6 用户令「收口后统一 eval + 六路报告」）**：
> 1. **收口判据 = 单路收口**（该路 total 到 500 或 89，且该路 infra 已 resume 补齐），不是六路全收口；
> 2. **单路 eval**：该路 arm6 predictions + 同组 arm5 中文基线，配对 McNemar（同 instance_id zh vs en）；
> 3. **单路报告**：单路中文 HTML（arm6 vs arm5 救回率 + McNemar + 逐题对照），落 `run/reports/`；
> 4. 六路各自的单路报告出完后，最后再合成一份六路总表（可选，🚫 不再阻塞单路交付）。
>
> **判据不变**（沿用 12-22 arm6 预注册）：救回率显著 + McNemar p<0.05 ⇒ 语言该组重要；仅 flash 显著 ⇒ flash 特有；多组显著 ⇒ 跨模型普适。TB 组同理（89 题，arm6 vs arm5 配对）。
>
> **收口顺序参考**（不必等）：TB → deepseek → kimi/glm/flash → qwen（最慢，~12-29）。
>
> **WAITING: 0（立即执行，从第一路收口起生效）**。

> ## 🔴 用户令 · 2026-12-22 — **新增 arm6 = qiming + 英文（500 题 × 五组）**
>
> **目的**：在 Phase 10 五组并发评测（arm0-5，arm5=qiming 中文）基础上，新增 arm6 = qiming + 英文 system prompt，检验「语言」在 qiming 臂上的**跨模型普适性**（是否仅 flash 单独成立，还是 glm/kimi/qwen/deepseek 各组都受语言影响）。
>
> **范围**：全部五组 —— deepseek-v4-pro（1213）/ kimi-k2.6（1214）/ glm-5.2（1214）/ deepseek-v4-flash（1214）/ qwen3.8-27b（1214）。
>
> **范围边界（2026-12-23 用户确认）**：arm6 = **5 路 SWE-bench 五组 + 1 路 TB 2.1 + doubao（89 题）**，共 6 路。TB 2.1 走 harbor 框架（`terminalbench.agents.qiming:QimingTB`，89 题），需先给 `QimingTB` 加 `--lang` 选项（复用 qiming CLI 的 `--lang zh|en`，与 SWE-bench `run_qiming_predict.py` 同源），再以 arm6 身份跑 `--lang en`。
>
> **设计（唯一自变量 = system prompt 语言，其余全冻结）**：
> 1. 每组 N=500（`verified_500_ids.txt`），与同组 arm0-5 完全对齐，即各组成 7×500；
> 2. arm6 = qiming harness + `--lang en`（逐字等价翻译，commit 08a3ec3，已核 zh/en 结构逐字一致、无加引导）；
> 3. 其余参数（model / timeout 1800 / maxTurns / check.py / 判分）与同组 arm5（qiming 中文）**逐字一致**；
> 4. arm6 每组 1 个 gw_proxy 端口（9160-9164）；trace 落 `qiming_arm6_sessions_<run_tag>`（NFS，按 run_tag 隔离，与 arm5 trace 不混）。
>
> **执行清单（六路）**：
> | 模型 | arm6 run_tag | 端口 | 原组 arm5 中文 tag |
> |:--|:--|:--|:--|
> | deepseek-v4-pro | `1222_deepseek6x500_arm6_en` | 9160 | 1213_deepseek6x500 |
> | qwen3.8-27b | `1222_qwen3827b6x500_arm6_en` | 9161 | 1214_qwen3827b6x500 |
> | kimi-k2.6-cloud | `1222_kimik266x500_arm6_en` | 9162 | 1214_kimik266x500 |
> | glm-5.2 | `1222_glm526x500_arm6_en` | 9163 | 1214_glm526x500 |
> | deepseek-v4-flash | `1222_deepseekv4flash6x500_arm6_en` | 9164 | 1214_deepseekv4flash6x500 |
> | **doubao（TB 2.1，89 题）** | `1222_doubao_tb6x89_arm6_en` | 9156 | 1219_doubao_tb6x89（arm5 qiming） |
>
> **预注册判据（先写死，跑完不改）**：
> - 每组 arm6 vs 同组 arm5 做 **McNemar 配对检验**（同批 500 题 zh vs en，配对题 = 同 instance_id）；
> - 某组「救回率」（arm5 fail → arm6 pass）显著且 McNemar p<0.05 ⇒ 语言在该组也是重要变量；
> - 仅 flash 显著、其余组不显著 ⇒ 语言是 flash 组特有变量（与 12-22 flash 消融救回率 70% 一致），普适性不成立；
> - 全部/多数组显著 ⇒ 语言是 qiming 臂跨模型的普适变量（结论升级）。
>
> **反作弊**：英文 prompt 逐字等价翻译（🚫 趁机改措辞/加引导）；同一批题 / 同 check.py / 同参数；数字带口径（模型 / run_tag / N / 语言）。
>
> **启动器**：SWE-bench 五组 = `run/harness/launch_qiming_arm6_en.sh`；TB 2.1 = `run/harness/launch_tb_arm6_en.sh`（harbor 框架，需先给 `terminalbench/agents/qiming.py` 加 `--lang` 支持）。均先 canary 1 题验 gw_proxy 路由 + 模型身份 + `--lang en` 生效，通过后放全量。
>
> **TB 2.1 已启动（2026-12-23 09:1x）**：`QimingTB` 已加 `--lang`（`QimingOptions.lang` + `__init__` 解析 + `run()` cmd 透传 `--lang {self._lang}`，默认 zh 兼容 arm5）；canary `adaptive-rejection-sampler` reward=1.0 通过（qiming CLI 命令行 `--lang en` + 英文 prompt 已核）；89 题全量已起（jobs_dir `terminalbench/jobs_arm6_1222_doubao_tb6x89_arm6_en`，端口 9156）。
>
> **交付**：五组 arm6 收口 + eval + 报告（7×500 矩阵 + arm6 vs arm5 逐组配对救回率 + McNemar）。
>
> **WAITING: 0（立即执行）**。

> ## 🔴 用户令 · 2026-12-21 — **qiming prompt 语言消融对照实验（zh vs en）**
>
> **目的**：验证「中文 system prompt 是否 glm/kimi/flash 在 qiming 臂低分的原因」。qiming 已新增 `--lang <zh|en>` 参数（commit `08a3ec3`，默认 zh，内容逐字等价翻译）。
>
> **假设**：若中文 prompt 是主因，英文 prompt 重跑同一批失败题 Pass@1 应显著回升；若不回升，主因是「极简无引导」（与语言无关）。
>
> **前置（先做）**：`run_qiming_predict.py` 加 `--lang` 透传（qiming CLI 的 `--lang zh|en`，默认 zh，环境变量或命令行参数均可）；改完 commit + push，并在 MEMORY 记一行。
>
> **设计（唯一自变量 = prompt 语言，其余全冻结）**：
> 1. **模型**：flash（qiming 41.0% vs arm0-4 64.5%，差异最大）。若显著再扩 glm/kimi。
> 2. **题集**：从 flash arm5 的 `rca_qiming_arm5_3group_20261221.json` 分类里抽 **50 题** = empty patch 25 + eval-error 坏 patch 25（这两类是 harness 抽取失败，最可能被语言改善）。
> 3. **英文重跑**：同一 50 题，`--lang en`，其余参数（model/timeout/max_turns/判分）与中文轮**完全一致**。串行 ~4-5 题/h ⇒ ~10-12h。
> 4. **负对照**：抽 flash arm5 中文下已 pass 的 10 题，也用 `--lang en` 重跑，确认英文不退化。
> 5. **配对比较**：中文 baseline（这 50 题全 fail=0%）vs 英文重跑救回率，McNemar。
>
> **判据（预注册，先写 MEMORY 再跑，跑完不许改）**：
> - 救回率 ≥20% 且 McNemar p<0.05 ⇒ 语言是重要变量；
> - 救回率 <10% ⇒ 语言非主因（主因=极简无引导）；
> - 10-20% ⇒ 次要变量，扩样本；
> - 负对照 10 题 ≥8/10 仍 pass（否则英文本身有损）。
>
> **反作弊**：英文 prompt 逐字等价翻译（🚫 趁机改措辞/加引导）；同一批题/同一 check.py/同参数；数字带口径（模型/题数/run 数/语言）。
>
> **交付**：`reports/report_qiming_lang_ablation_zh.html`（救回率 + McNemar + 逐题对照表）+ 回写 MEMORY/daily。
>
> **WAITING: 0（立即执行）**。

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
