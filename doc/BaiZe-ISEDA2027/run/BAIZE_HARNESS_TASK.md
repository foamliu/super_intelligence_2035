# BAIZE_HARNESS_TASK.md

### 🔴 用户令（Cline 代录）· 2026-12-05 20:1x · **缩范围优先级：9×1×100 → 9×1×200 → 9×1×500**

> 先保 **9×1×100**（=900 runs）**跑完并出报告**；有余量再上 **9×1×200**；最后才尝试 **9×1×500**。逐级推进，429/ETA 不允许就停在当前级；每级完成即出 ablation 报告并记 MEMORY。

### 🔴 用户令 · 2026-12-04 22:30（Cline 代用户下发）· **「今晚必须开跑」硬时间盒（00:00，非 22:50）**

> **权威全文 = `MEMORY_HARNESS.md` 顶部 22:30 条**。摘要：**12-05 00:00 前 arm0 必须真的在跑**（≥1 臂写 `predictions_*ablate_*` + 完成 ≥10 实例且 **patch 非空 ≥6** + 0 FUSE + 有日志）；**自愈 / sentinel / 并发档全部让路**，先用现成通路（优先共享 `9090`）；00:00 未开跑 ⇒ 停基建、写 `BLOCKED` + 缩范围方案，🚫 无声拖到早上；开跑后才补 sentinel（≤30 min）再按 21:30 阶梯升并发。


### 🔴 用户令 · 2026-12-04 22:20（Cline 代用户下发）· **harness 自己接管 gw_proxy / loop 的自愈（不许再靠 ops 中继）**

> **依据（用户原话）**：「『gw_proxy 无守护』的隐患，可否交代 harness 想办法」。
> **今晚事故链（实测）**：loop **16:12 被 SIGTERM** → 无人拉起 → 静默 6h；21:55 中继拉起 loop → 22:00 发现 **gw_proxy:9090 不在**（cline 每 60s `Cannot connect to API (ConnectionRefused)`）→ 中继手拉 gw_proxy 才恢复。**根因 = 没有守护** ⇒ 本线自己解决；ops 中继只作最后兜底。
>
> **优先级**：**P0，但 ≤30 min 落地**（不阻塞 9 路消融主线：先做最小可用，再迭代）。
>
> **交付三件（缺一不可）**
> 1. **gw_proxy 自愈**：`baize_harness_loop.sh` 每次 wake（60s 一轮）先做 pre-flight：
>    - `ss -tln | grep -q ':9090'`（或 `curl /v1/models`）不通 ⇒ 用**脚本内已有** `CLINE_KEY` + `GW_UPSTREAM=http://agi-gateway.cxmt.com/cloud` 启动 `gw_proxy.py`（`GW_PROXY_PORT=9090`、`GW_USAGE_LOG=/tmp/gw_proxy_usage_9090.jsonl`、日志 `/tmp/gw_proxy_9090.log`），**≤5s 后再探一次**；成功写一行 health，失败写 `BLOCKED`。
>    - **不 kill 在飞 cline**；**不打印 / 不落盘 API key**。
> 2. **loop 自愈**：新增 `run/baize_harness_sentinel.sh`（60s 轮询，`flock` 单实例 + pidfile）：
>    - `pgrep -fc 'baize_harness_loop\.sh'` = **0** ⇒ `setsid bash -lc` 拉起（沿用 21:55 生效的启动方式）；
>    - = **1** ⇒ 什么都不做；**≥2 ⇒ 只保留 `etimes` 最大者**（判据同 `run/AGENTS.md` §3.5(1)，🚫 不要两个都杀）；
>    - 每轮把 `{ts, loop_pid, loop_count, proxy_9090, cline_pid}` 写 `/tmp/baize_harness_health.jsonl`（单行 JSON）；
>    - **若环境允许**，加 `crontab` 兜底：`@reboot` + `*/5 * * * *`（flock 幂等，防重入）；**手动恢复命令整理成 5 行 runbook 贴 MEMORY 顶部**。
> 3. **连续失败熔断**：连续 **3 次** wake 出现 `Cannot connect to API` ⇒ **强制重启一次** gw_proxy，并把 `gw_proxy_9090.log` 尾 20 行落到 MEMORY；**连续 2 次熔断仍不通 ⇒ 停止重启**（防风暴），写 `BLOCKED: gateway down` 等人处理。
>
> **验收（必须实测，🚫 不许"应该可以"）**
> - **A**：`kill -9 $(pgrep -f gw_proxy.py)` → **≤90 s** 内 9090 恢复监听 + chat 探针 200 + health 行有记录；
> - **B**：`kill -9 $(pgrep -f baize_harness_loop.sh)` → **≤5 min** 内 loop 恢复，且 `pgrep -fc` **恒为 1**（不出现双实例）；
> - **C**：30 min 浸泡：health.jsonl 每轮一行、`loop_count` 恒 1、无重复 cline；
> - 三项证据（时间戳 / PID / 探针码）写进 `MEMORY_HARNESS.md`。
>
> **边界**：不碰别线进程；不改预测语义 / 判分；sentinel 必须幂等；`WAITING` 纪律照旧；**自愈做完立刻回去跑 T-A（9 臂 × 1 轮）**。


### 🔴 用户令 · 2026-12-04 21:30（Cline 代用户下发）· **进入晚间空闲窗：阶梯提并发，把 9 路消融跑起来**

> **依据（用户口述）**：「现在已经 9:30 PM，下班时间，可以尝试提高并发数了」。本条**覆盖**此前"等 API 空闲再跑"的被动等待。
> **窗口**：21:30 → 2026-12-05 08:00（夜间高配额窗 ≈10.5 h）；08:00 后按实测 429 率决定维持 / 降档。
> **不变项**：9 臂 × 3 轮 × SWE-bench Verified 500（deepseek-v4-flash），周一 12-07 交付；per-arm 隔离（`EVAL_TAG` / `PRED_SUBDIR` / `WORKDIR_TAG` / `GW_USAGE_LOG`）必须两两不同。
>
> **第 0 步（≤15 min · 闸门，未过不许升档）**：先证伪"arm0 全是 429 残留"
> - 取 arm0 最近 **5** 个实例统计 **patch 非空率**：**≥3/5 = 健康**方可升档。
> - **<3/5** ⇒ 先诊断（`rc` / gw_proxy 日志 / 429 冷却是否未过 / workdir 是否被污染），🚫 不许在坏样本上加并发。
>
> **第 1 步：并发阶梯（唯一自变量 = 并发，其它一律不动）**
> | 档 | 并发 | 观察期 | 保留条件（**同时满足**） | 不满足时 |
> |:--|:--:|:--:|:--|:--|
> | L1 | 1 | — | 已有基线：429 delta=0/20s | — |
> | L2 | 2 | 15 min | 429/min ≤ 1，且 patch 非空率 ≥60% | 保持 / 回落 |
> | L3 | 3 | 15 min | 429 占请求 <3% | 保持 |
> | L4 | 4 | 20 min | 429 <3%，且聚合吞吐 ≥2.5×L1 | 保持 |
> | L5 | 6 | 20 min | 429 <5%，且聚合吞吐 ≥4×L1 | 停在此档 |
> | L6 | 8 | 20 min | 仅当 L5 期间 429=0 才试 | 风暴即回 L4 |
> - **回退规则**：任一档 10 min 窗内 429 占请求 **>5% 且仍在上升** ⇒ 立即**降一档并锁定 30 min**；连续两次回退 ⇒ 该档即夜间稳态，不再上探。
> - **升档方式**：先让在飞实例自然收尾（🚫 不 kill 在飞），再**错峰 20 s** 启新臂；**必须**用 `launch_ablation_9way.sh` 带 per-arm 参数，🚫 再手写并发命令（15:15 / 15:25 两次风暴均因手写）。
> - **per-arm gw_proxy（9100-9108）**：若 L3 仍 429，立刻改"每臂独立代理 + 独立 usage 账本"，并**记录 429 率是否变化**——用于判定限流是 **per-key** 还是 **per-gateway**（这是本令要回答的关键 infra 问题）。
>
> **第 2 步：跑什么（先保底、再增量）**
> - **T-A 保底（今晚必须启动）**：9 臂 **× 1 轮**（4500 实例），各臂 `_ablate_<arm>_r1`。
> - **T-B 增量**：T-A 跑通且夜间窗剩余 ≥4 h ⇒ 追加 run2；run3 仅在 08:00 前 ETA 可承受时启动。
> - **T-C 判定**：每 2 h 用**实测吞吐**重算 ETA；若"9×3 周一前完成"不可达，**当晚**即出缩范围方案（9×1 / 500→200 分层子集 / 减臂），写 MEMORY 并上报。🚫 拖到周日夜才说做不完。
>
> **第 3 步：记录（副产物同等重要）**
> - 每 30 min 一行心跳：`档位 | 完成/总量 | 429 次数与占比 | 非空率 | 聚合吞吐(实例/h) | ETA | health(load/mem/磁盘)`。
> - 收口产出 **「并发-吞吐-429」容量曲线**：`reports/report_harness_9way_concurrency_capacity_zh.html`（中文、0 外链、0 script），含各档实测点、拐点判定、周一可行性结论。
>
> **红线**
> - `infra` 与能力严格分离：429 / 断连 / 空 patch 且 `rc≠0` 记 infra，不得计入能力结论。
> - 不改题、不改判分、不改 `run_single.py` 语义参数（隔离类 bug 除外）；隔离改动必须 commit 并写清影响面。
> - 不碰别线；nice19 / `OMP≤8`；磁盘或 `/dev/shm` 余量 <10% 先清理再启动。
> - **若 loop/进程已死（15:42 后零提交）⇒ 先拉起 loop，再做第 0 步。**


### ✅ 用户令 · 2026-12-03 21:5x（**predict 并发上限放到 8，怎么分由 harness 自行安排**）· 已闭环（21:44 决策=维持5不重启·21:49 复验通过）

> **✅ 闭环结论**：makespan 分析 → remaining=275·repo 直方图 sympy=72/django=54/sphinx=41/matplotlib=31/sklearn=29/xarray=19/pytest=17/pylint=7/requests=5·**max_repo=72(sympy) ≥ remaining/8=34.4 ⇒ REPO-BOUND**·makespan(W=5..8)=72 全等·**提并发 0 收益**·重启损失≈30min(5 在飞×6min)·sympy 分片可省~2h 但复杂/高风险(独立 clone+merge+竞态)·**按令选不重启(形态 c)**·high 225/500@33题/h·ETA~06:00·0 HTTP 429·无重启。回填见 `MEMORY_HARNESS.md` 21:42 状态行 + 21:49 心跳。
>
> **用户原话**：「并发可以到8 不一定全给high，由harness自己安排即可。」
>
> **现状**（21:31 实测）：high **212/500**、**34.3 题/h**（8 completions/840s）、**4.08×**、0 429、剩 288 题。
>
> **要求**：
> 1. **总量上限 8，分配权在你**：不必全给 high。可选形态举例——(a) high 提到 6–8；(b) high 6 + 对剩余最大的 repo 起 1–2 个独立分片；(c) **维持 5 不动**（算下来没收益时）。🚫 硬上限 = 全部 predict 并发合计 **≤8**；其余 4 臂 predict 已 DONE，🚫 不许再启动新臂。
> 2. **决策必须带计算，不许拍脑袋**：打印剩余 repo 直方图（同 21:03 `interleave` 口径），算 `makespan(W)=max(max_repo_remaining, ceil(remaining/W))`。**若 `max_repo ≥ remaining/8`**（很可能，sympy 仍是大头）⇒ 单纯提并发**不省时间**；此时**允许选择不重启**，并如实回报「8 并发无收益，维持 5，依据=直方图+makespan」。🚫 不许把"提到 8"写成"提速"。
> 3. **若要动 high**：按 `WORKDIR_TAG=_ablate_high_run1` 只停它（TERM→10s→KILL）+ 清同 tag 残留 `cline`；重启时 6 个 env 逐字不变（WORKDIR_TAG / PRED_SUBDIR / GW_PROXY_PORT / RUN_ID_PREFIX / EVAL_TAG / GW_USAGE_LOG），只改 `PREDICT_WORKERS` / `--workers`；补丁已在盘上不用重打。**重启会丢弃在飞题**（resume 会重跑，但那段 wall 白费）⇒ 先估「重启损失 ≈ 在飞题数×单题 wall」是否小于「改后收益」。🚫 不许 pkill 进程组 · 🚫 不许重跑 `launch_ablation_v3_fixed.sh` · 🚫 不许碰 9093/9094/9095/9097。
> 4. **大 repo 分片（可选，真能破墙的那一招）**：若直方图显示 max_repo 是硬底，可对该 repo 起独立进程——**独立 `WORKDIR_TAG`（独立 clone）+ 独立 `PRED_SUBDIR` + 独立 progress**，跑完手工 merge 进主 `predictions_zhulong.json` 再 eval。🚫 **严禁**两进程共享同一 `WORKDIR_TAG`/`PRED_SUBDIR`/`progress_*.json`（git 竞态 + progress 互相覆盖）。
> 5. **降档**：429 一出现立即降档（回 5 或补丁自适应下限），不许硬扛；单题 wall 中位劣化 >20% 同样降档。
> 6. **回填**：MEMORY 一行「分配方案=…（理由 · 直方图 · makespan 计算）· rate X→Y 题/h · ETA a→b · 429 n 次 · 是否重启及重启损失」；报告注明「high 于 21:5x 并发为 N，与前值不可直接混算」。

### ✅ 已闭环 · 用户令 2026-12-03 20:5x（high predict 并发 1→5）· 6/6 判据通过

> 21:03 切换（PID408268→PID1565236，`workers=5`，env 逐字复刻）→ 21:23 实测 **34.3 题/h = 4.08×**、**0 429**、no rollback；`interleave: 304 pending over 11 repos`、5 cline 落 5 个不同 repo。证据：`MEMORY_HARNESS.md` L187 心跳 + `OPS_ABLATION_HIGH_WORKERS5.md`。口径变更 3 条已登记（high=5/其余=1 · eval 仍串行 · **Pass@1 分母 `resolved/500`**）。细节按需回读。

---


### 🆕 用户令 · 2026-11-29 09:0x（改进 run1 报告：改名+配置注+token效率分析）· ✅ 已闭环（08:36）

> 📦 **✅ 已闭环（08:36 初版 + checkpoint 修正）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-29」节；**结论**：① DISPLAY 改 `cline-patched`（zhulong(无policy)不变）② 配置表3组(cline-patched/zhulong/opencode)·来源=run_single.py+launch_doubao_7way.sh+zhulong fork源码·**修正**zhulong checkpoint=CLI默认启用(非已关) ③ token效率分析:per-problem表+4结论(有数据支撑×2/无法判断×1/有数据支撑×1)·McNemar三组p>0.05均不显著·BLOCKED:无per-turn trace。生成器+HTML已push(commits b52b2b7456+093b695b28)·run2未中断·run1/run2原始产物未动。需要时再读。

---



### 🔴 用户令 · 2026-11-29 08:2x（**跑完 r2 → 妥善保存 → 启动 r3**）· ✅ 全闭环（r3 eval 8/8 DONE + 3run HTML + r3 tarball + git push 2 commits）

> 📦 **✅ 全闭环** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-02」节；**结论**：r1/r2/r3 三轮全完成·3-run 8-way HTML(report_harness_doubao_pro_8way_3run_zh.html)+harness_3run_summary.json已交付·McNemar多数p>0.05 ns·dsh r1v3 p=0.0046显著·三轮tarball落盘harness_work/。需要时再读。

---


### 🆕 用户令 · 2026-11-29 08:0x（run1 数据完整性核查 → 报 run1 单表）· ✅ 已闭环（07:46）

> 📦 **✅ 已闭环（07:46）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-29」节；**结论**：r1 INTACT（7×500+zhulong499·8路eval JSON resolved与11-27基线逐路精确相等·git侧备份commit44f693f090未改）·run1单表HTML(report_harness_doubao_pro_8way_run1_zh.html)+run1_usage_summary.json已交付·token取自prediction JSON usage字段·8路100%覆盖·0 BLOCKED。需要时再读。

---


### 🆕 用户令 · 2026-11-29（**doubao-pro 8-way 复现重跑 · SWE-bench Verified 500**）· ✅ 全闭环

> 📦 **✅ 全闭环** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-02」节；**结论**：8-way doubao-pro r1/r2/r3 三轮复现完成·run1基准保留·run2/run3后缀隔离·对比报告+3run HTML已交付。需要时再读。


### 🆕 用户令 · 2026-11-27（重启后执行：opencode v1.19.6 + 8-way doubao-pro 评测）· ✅ 已闭环（02:13 Nov29）

> 📦 **✅ 已闭环（02:13 Nov29）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-29」节；**结论**：全8路predict+eval DONE·Pass%(resolved/500):pi331=66.2%·zhulong325=65.0%·opencode321=64.2%·cc316=63.2%·cline312=62.4%·hermes300=60.0%·dsh224=44.8%·codex220=44.0%·HTML报告report_harness_doubao_pro_7way_swebench_tb_zh.html(commit44f693f090)·修复:opencode 0-patch(加回--dir)+parse_eval路径bug+gen_report 7→8路标签。需要时再读。



### 🆕 用户令 · 2026-11-25（A/B/C/D · doubao-pro 7way + agent-arena + dsh SDK + MM 停止）· ✅ 全部闭环

> 📦 **✅ 全部闭环** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-29」节；**结论**：A doubao-pro 7/7 predict+eval COMPLETE·B 33 scripts→agent-arena(commit a431e3c)·C dsh SDK持久化+130/500=26.0%·D MM已停数据保留。需要时再读。



### 🔴 用户令 · 2026-11-20 16:3x（**harness 解冻 · 恢复评测 · 覆盖 14:5x 冻结令**）· ✅ 已闭环 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-20」节；**结论**：Step 1 硬护栏已落地（docker eval mem128g/cpu16 · predict ulimit+nice19+OMP≤8 · guard PID931671 常开）· Step 2 分批恢复已执行。护栏定义已由 11-23 令纪律节沿用。需要时再读。

### 🔴 用户令 · 2026-11-20 14:5x（**OOM 事故后带护栏分批灰度重启**）· ✅ 已闭环（Phase 0 完成·16:3x 解冻令覆盖）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-20」节；护栏定义已由 16:3x 令 Step 1 落地。需要时再读。

### 🔴 用户令 · 2026-11-20 08:2x（**限制 CPU 占用·.29+.12 均摊**）· ✅ 已闭环（CPU 节流 LIVE·Phase 0 验收通过）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-20」节；结论：loop 受控(nice19/ionice3/OMP8/load闸120)·pretrain step 7.28s≤7.4s✅。需要时再读。

> 📦 §用户令·2026-11-19（SWE-bench Verified 报告重写）**✅ 已交付（R2758）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-24」节；**结论**：报告重写4840B·主表7路置顶·生成器162行·0script/0外链✅。需要时再读。

> 📦 §用户令·2026-11-19（SWE-bench Multimodal 2×3 评测）**✅ 已停（令D 2026-11-25）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-26」节；**结论**：MM已停·专心SWE-bench Verified·MM数据保留不删。需要时再读。

> 📦 §用户令·2026-11-18（下载 SWE-bench Multimodal 评测容器）**✅ 已交付（R2763）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-24」节；**结论**：MM容器580/580 COMPLETE·nice19/ionice=idle不抢.29 CPU✅。需要时再读。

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

> 📦 §运维令·2026-11-07 15:2x（TB4 换 TB-2.1 的时限与路径）**✅ 已交付（R1770）** → run/ARCHIVE_OPERATOR_HARNESS.md；**结论**：TB4 截止 2026-11-07 未达成「≥1题×≥1路reward非0」(661结果全reward=0=能力·R1743)→16:04 **切换 TB-2.1**→oracle 5/5 PASS✅(break-filter/bn-fit/log-summary/cancel-async/fix-git全reward=1)+7路全量启动(89题×7·/tmp·口径=TB-2.1/89题/7way不可比TB4)+报告 `reports/report_harness_tb21_7way_zh.html` 已交付(含oracle证据/7路矩阵/空patch归因/不可比性说明)。需要时再读。



> 📦 §运维令·2026-10-30 22:2x（把恒为 0 分的 harness 调试跑通）**✅ R988** → `run/ARCHIVE_OPERATOR_HARNESS.md`；hermes 根因=PYTHONPATH 中毒、deepseek 根因=网关 SSE 非标字段+超时 patch 丢弃，均已修复（verify5b 4/5、3/5）。

### 🧷 📛 命名与归档纪律（常驻）
## 🔧 运维指令区（OPERATOR NOTES）— 每次唤醒必须先读本区，自上而下找第一条「未完成」的指令执行

> 📦 §用户令·2026-11-19 08:2x（重新输出两份7way报告主表置顶）**✅ 已交付（R2751）** → run/ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-19」节；**结论**：两份中文HTML主表置顶✅·TB-2.1 7路opencode50.6/cline47.2/hermes46.1/pi39.3/cc33.7/codex28.1/deepseek12.4·SWE-bench Verified hermes88.8/opencode83.0/cc59.0/cline58.4/pi46.6/deepseek33.2/codex21.6。需要时再读。

> 📦 §用户令·2026-11-18 10:3x（ability桶拆两层）**✅ 已交付（R2664）** → run/ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-19」节；**结论**：layer-A真能力/layer-B infra嫌疑(6子桶)·93题layer-B: 66题infra+9题ability_lean+18题ambiguous·deepseek12.4%上界52.8%·hermes46.1%上界69.7%。需要时再读。

> 📦 §用户令·2026-11-17 14:5x（修复 codex 适配器假低分 + 重跑）**✅ 已交付（R2661）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-24」节；**结论**：codex.py fix①②③✅·89题重跑COMPLETE·codex 25/89=28.1%（从1.1%回升）。需要时再读。

---

> 📦 §用户令·2026-11-17 10:2x（纠正归因口径：未真跑题必须重跑）**✅ 已交付（R2661）** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-24」节；**结论**：撤回修正后Pass%·7路infra全重跑COMPLETE·真实Pass%=passed/89最终值·两报告改为「重跑完成」口径。需要时再读。

---

> 📦 §用户令·2026-11-17 08:5x（复核 7-way 失败 case：是否均为能力不足）**✅ 已交付（R2600）** → run/ARCHIVE_OPERATOR_HARNESS.md；**结论**：合并 original+rerun 后四桶归因——TB-2.1 修正后 Pass%: cline47.2→47.7%(inf1) · codex1.1→1.1%(inf2·86ability=真能力) · opencode48.3→54.4%(inf10) · cc33.7→34.1%(inf1) · pi39.3→47.3%(inf15) · hermes42.7→50.0%(inf13) · deepseek12.4→13.1%(inf5) · SWE-bench patch非空率98%+→失败为能力非infra · 新增 `audit_tb21_review_7way.py` + 两报告新增§失败归因复核 · 0 script/0外链✅。需要时再读。

---

> 📦 §用户令·2026-11-17 08:2x（交付 TB-2.1 + SWE-bench Verified 两份 7-way 中文 HTML 报告）**✅ 已交付（R2598·commit e09da6fd2）** → run/ARCHIVE_OPERATOR_HARNESS.md；**结论**：两份报告已交付(①`report_harness_glm53_7way_swebench_tb_zh.html`·SWE-bench Verified 500+TB-2.1 89×7路·13.1KB ②`report_harness_tb21_7way_zh.html`·TB-2.1 7路专项·10.6KB)·TB-2.1 7路=opencode48.3/cline47.2/hermes42.7/pi39.3/cc33.7/deepseek12.4/codex1.1·SWE-bench进行中/partial(cline249/332·codex91/144·opencode414/498·cc286/348·pi216/296·hermes435/480·deepseek141/175)·0 script/0外链✅·porcelain=0✅·combined生成器TB计数bug已修(task_name去重+扫rerun dir+PASS优先)。需要时再读。

---

> 📦 §用户令·2026-11-15 10:2x（并发放量 + 429 自适应回退）**✅ 已交付+验收4/4通过(R2512)+实跑验证(R2503-R2593)** → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-11-24」节；**结论**：`adaptive_concurrency.py`(work≤4/off≤10·429减半·20min无429+1) + rerun脚本`--n-concurrent auto` + launch封装✅·纪律4条·验收4/4通过·实跑0累计429✅。需要时再读。

> 📦 §用户令·2026-11-15 07:5x（重构 report_harness_tb21_7way_zh.html：只留两张表、分母统一为题集总数）**✅ 已交付（R2508）** → run/ARCHIVE_OPERATOR_HARNESS.md；**结论**：报告重构完成——表一(7路矩阵 Harness|Passed|题集总数|Pass%|墙钟|Token)+表二(失败分析 Failed|Infra|能力不足|其他·逐行守恒✅合计471=7×89−152)+表三(Infra修复台账)·分母统一89(grep eval=0)·成本列=未采集+补采方案(7路token/wall全null·宁缺勿编)·旧版详表归档 reports/archive/harness_tb21_7way/·生成器 gen_report_tb21_7way.py 重写(修count_route用task_name去重+跳job级result.json→evaluated=89)·cc rerun继续不中断。需要时再读。
> 📦 §用户令·2026-11-14 10:0x（hermes python3 not found 修复）**✅ 核心修复已交付 (R2464-R2500)·hermes rerun COMPLETE 38/89·qemu=BLOCKED(Py3.9<3.11)·mteb=infra BLOCKED** → ARCHIVE_OPERATOR_HARNESS.md；根因=a(容器无py3)·_ensure_python()+_ensure_pip()·setup_fail 4→0✅。需要时再读。
---

> 📦 §用户令·2026-11-14 09:3x（修复 claude-code ConnectionRefused → 重测 TB-2.1 89 题）**✅ 已交付（R2593）** → ARCHIVE_OPERATOR_HARNESS.md；**结论**：cc修复 COMPLETE 30/89=33.7%(R1+R2 merged·0ConnRefused✅HARD VERIFIED)·根因=容器内127.0.0.1指向容器自身·修复=overlay network_mode:host·冒烟=OK·4报告全REGEN(cc归因/7way/cline_special/glm53_7way)·7way:opencode48.3/cline47.2/hermes42.7/pi39.3/cc33.7/deepseek12.4/codex1.1。需要时再读。

---

> 📦 §用户令·2026-11-14 08:4x（解释cc Q0/S0/0p自相矛盾）**✅ 已交付（R2462）** → ARCHIVE；**结论**：cc 0/89=100%infra(88ConnRefused+1CLIbug·模型从未运行·tokens=0)·真正"模型跑过且答错"=0题·详见 `reports/report_harness_cc_tb21_attribution_zh.html`。需要时再读。

---

> 📦 §用户令·2026-11-14 08:2x（报告整改4条·用户判「不合格」）**✅ 已交付（R2462）** → ARCHIVE；**结论**：①kimi分母统一说明 ②TB4降附录 ③cc0p归因=100%infra+重跑 ④§1§2合并。需要时再读。

---

> 📦 §用户令·2026-11-14 08:0x（TB-2.1 七路额度诊断+重跑）**A+C ✅ DONE / B cc rerun 15/82 in progress**（opencode38→pi46→deepseek48 待跑·用 adaptive_concurrency auto·rerun_tb21_7way_quota.py 就绪）→ ARCHIVE_OPERATOR_HARNESS.md；7路审计:cline=Q0/S8·codex=Q0/S5·opencode=Q15/S23·cc=Q0/S0·pi=Q0/S45·hermes=Q39/S43·deepseek=Q0/S48·rerun_targets=227。需要时再读。
---

> 📦 §用户令·2026-11-13 18:2x（cline额度耗尽重跑）**✅ 已交付（R2460）** → ARCHIVE；**结论**：cline TB-2.1 quota_lost=65→0✅·cline=38/89=42.7%·8synthetic待5th-batch·已被11-14 08:0x七路令取代。需要时再读。

---

> 📦 §用户令·2026-11-13 15:5x（cline低分根因）**✅ 已交付（R2386）** → ARCHIVE；**结论**：cline 10/89=11.2%低分非能力·主因=网关额度耗尽(65/80=81%)·公平10/25=40%·值得rerun。需要时再读。

---

> 📦 §用户令·2026-11-12 16:3x（两基准ETA）**✅ 已交付（R2279）** → ARCHIVE；**结论**：TB-2.1已交付·SWE-bench Verified~15天(codex瓶颈@25/天)。需要时再读。

---

> 📦 §用户令·2026-11-07 10:10（cline专项加盯）**✅ C1-C5 已交付** → ARCHIVE；**结论**：C1-C5全done(332real/empty=0/74.7%/报告R2453)·代际审计见08:1x·TB4→TB-2.1见15:2x·deepseek已修(R988)·剩余TB-2.1 rerun由08:0x覆盖。需要时再读。

---



### ✅ §用户令·2026-11-07 08:1x（评测脚本代际审计）· ✅ 已交付（R1739）

> 📦 §用户令·2026-11-07 08:1x（评测脚本代际审计：Kimi→GLM-5.3-Flash · Lite/TB2→Verified/TB4）已归档 → run/ARCHIVE_OPERATOR_HARNESS.md；**结论**：代际矩阵报告已交付(17.8KB)·oracle=1.0×3(verifier正常)·TB4全0=429+合理失败(运维预判overlay根因=错误)·resume bug已修(size>50B→model_patch非空)·空patch 51.5%→6.9%。需要时再读。

---

> 📦 §用户令·2026-11-06 22:4x（glm53重测SWE-bench+TB×7路）**✅ SWE-bench 7路全交付 / TB→TB-2.1(由08:0x覆盖)** → ARCHIVE；**结论**：SWE-bench Verified 7路done(cline356/opencode401/pi333/codex291/cc273/deepseek212/hermes184)·TB4切换TB-2.1(✅R1770)·TB-2.1 rerun由08:0x覆盖·报告已交付。需要时再读。

> 📦 历史已闭合指针（原文见 ARCHIVE）：10-28 19:1x+20:0x（结果 JSON 不入库 → R584 `git rm --cached` 15 个；**③ 硬约束仍生效**）· 10-28 12:0x（TB 7way 整改）· 11-04 13:5x（修适配器 → cline **356/500=71.3%**）· 11-04 13:1x（cline 326 vs opencode 401）· 11-06 17:1x（差距 86% 为能力差，p=6.27e-08）。
### 🚀 运维令 · 2026-11-02 11:2x（**自检同时盯 CPU：本线评测进程 CPU 不许失控，容器内失控用 sudo/docker kill**）· 用户直令 · 最高优先

> 用户原话（2026-11-02 11:2x）：「让 harness 持续关注自己的评测进程，不光内存，CPU 也不能超过 80%。」

**① 背景（运维已核）**：11-02 harness **eval 阶段**失控——sklearn 一个 pytest 吃掉 **185 核**（`%cpu=18500%`），整机 load 顶到 234/224，抢 S1 训练 CPU。**两个新事实**：① 是 **CPU 失控**（n_jobs 失控拉起全 224 核）而非内存；② 跑在 **eval 容器内**（`containerd-shim-runc-v2` + `/opt/miniconda3/envs/testbed`）⇒ 普通 `kill -9` 杀不掉（EPERM），必须 `sudo kill -9` 或 `docker kill <容器id>`。

**② CPU 硬判据（每次唤醒自检，与内存并列，先于一切业务）**：
- `ps -eo pid=,ppid=,pcpu=,rss=,args=` 检查**本线**评测进程（predict 的 7 路 agent + eval 容器进程）CPU。
- **单进程 `%cpu` 持续 > 8000%（=80 核）→ 立即 kill**；或**整机 CPU busy 被本线评测顶到 >80%**（≈179/224 核，`top` 的 %Cpu 判断）→ 定位最高 CPU 的本线进程 kill。
- **杀法**：宿主机进程用 `kill -9`；**容器内进程（父链含 containerd-shim/runc 或路径含 `/opt/miniconda3/envs/testbed`）必须 `sudo -S kill -9` 或 `docker kill <id>`**（运维已留 sudo 密码）。

**③ 杀掉后果处理**：eval 题 → **该题重新 eval**（predict 结果不丢）；predict 题 → **重新 predict**；每次 kill 记录 `harness 内存/CPU:` 心跳 + 题目即时重跑。

**④ 纪律**：只清本线，🚫 不碰 S1 训练 / vision / data / zhulong；心跳写 `未完成指令：有` ⇒ `WAITING: 0`；commit `harness 内存:`。

### 🚀 运维令 · 2026-10-30 11:1x（**唤醒后首事：自检本线评测进程内存，失控先杀再重测**）· 用户直令 · 最高优先

> 用户原话（2026-10-30 11:1x）：「这些 agent 不是应该在容器中运行吗？内存过高可否限制？…harness 唤醒后先看看自己的评测是否占用过多内存，如果是，先杀掉，再想办法重测。」

**① 背景（运维已核）**：10-29 cline 路在 `.29` **宿主机**上跑 SWE-bench sympy 时失控——`list(partitions(200))` + `pytest test_fancysets.py` 吃掉 **~1.2TB** 内存，威胁 S1 训练（运维已 kill）。**predict 阶段跑在宿主机（非容器），不受内存限制**＝根因。

**② 硬要求（每次唤醒第一件事，先于一切业务）**：
- `ps -eo pid=,ppid=,rss=,args=` 检查**本线**评测相关进程（predict 的 cline/codex/opencode/pi/claude-code/hermes/deepseek 及其子 bash/python/pytest 子树）内存。
- 判据：任何**本线**进程（或同 bash 进程树）RSS 异常高（单进程 >50GB，或多棵进程树累计吃掉宿主机 available 的显著份额）→ **先 kill -9 整棵失控进程树**（含父 bash），再记录。
- 特别警惕缩放型失控 cmdline：`partitions(`、`list(...)`、无界 `pytest`（内存爆炸测试）等。

**③ kill 掉的是正在跑的预测子任务** → **该题重新 predict**（不丢题、不重复 eval）；并评估加内存护栏（cgroup / ulimit / 改评测触发方式）后再重测。

**④ 纪律**：只清本线，🚫 不碰 S1 训练 / vision / data / zhulong 进程；心跳写 `未完成指令：有` ⇒ `WAITING: 0`；commit `harness 内存:`。

**⑤ loop 已改（运维改好了，无需你动）**：`SLEEP_WAIT`/`PUSH_INTERVAL` 30→15min。

> 📦 §运维令·2026-10-28 07:1x（SWE-bench Verified 全量 500 题）**✅ 已完成** → ARCHIVE；7 路全量完成：**cline356 / opencode401 / pi333 / codex291 / claude-code273 / deepseek212 / hermes184**。
> 📄 **报告格式常驻规程（2026-10-24 用户令）**：**所有报告一律用中文 HTML**（单文件自包含、无外链/CDN），除非用户另行指定；🚫 不用 `.md` / `.pdf` / 纯文本顶替。
### 📦 历史已闭合指针 · 2026-10-17 ~ 10-24（原文见 `run/ARCHIVE_OPERATOR_HARNESS.md`）

> 均已闭合/交付（原文见 ARCHIVE）：10-24 16:3x（TB7并发+Verified镜像，**Verified=500 非 Lite**）· 10-24 09:2x（92.25 配 dockerd，TB 镜像齐）· 10-24 09:0x（7 并发）· 10-23 22:1x（npm -g，Gate 7/7 R466）· 10-23（落盘写报告 / 上下文压缩 7 路报告）· 10-19 23:1x（kill .12 双 loop + R457 hermes fix）· 10-18 10:2x（ops 中继已修）。

### 🧹 运维总则 · 2026-10-18（禁令作用域清理）
- **保留（全局有效）**：不伪造、不泄密、不杀健康训练、不覆盖他线产物、不绕过验证/实名/风控。
- **降级为局部**：旧块里的“等运维许可 / 不重启 / 暂停 / 不开跑 / 不碰 X”只在**该块任务**内有效；与最新用户令或最新任务块冲突时，**以最新块为准**。
- **已闭合旧块**不再作为禁令来源；唤醒时按各线体积规程归档到 `ARCHIVE_*`，不要让它继续占用 prompt。

### 📦 历史已闭合指针 · 2026-10-16 ~ 10-17（详情见 `daily-memories-harness/` 对应日期 + ARCHIVE）

> 全部已闭合/交付：10-17 20:0x（oracle **5/5**，中继已恢复）· 10-17（TB2 · 7×89 · kimi；**结论**：TB2=89 tasks、oracle 须 5/5、7 路不得替换/合并）· 10-16（补完 188 条 → glm53 **2100/2100**）· 10-16（`report_harness_glm53_7x300_zh.html` 已交付）。

### 🧭 运维规程 · 2026-10-06（【agent 归档 MEMORY + 任务书】 —— 由你自己滚，不再由运维代劳）· 常驻

> 用户裁定：「运维归档任务书不是长久之计」。`MEMORY_*.md` 一直是 agent 自滚（不经运维）⇒ 任务书同理。本轮起：MEMORY + 任务书，两样都由你自己滚。
> 判据：两者 均 ≤32KB；>40KB = 红线 ⇒ 必须先归档再提交（「收尾铁律」第 0 步已同步此判据）。
> 做法 = 只「搬迁」、不改内容：① 已闭合内容（已执行完/已作废的运维块、已完成轮次正文、较早巡检流水）原文搬入 `run/ARCHIVE_OPERATOR_HARNESS.md` / `run/ARCHIVE_HARNESS_SPEC_HISTORY.md`（无则新建）/ `daily-memories-harness/<日期>.md`；② 留 1 行指针；🚫 不改小节编号/标题；🚫 不新增/不改写任何指令（本区作者仍是运维）。
> 护栏：搬前 `git pull --rebase --autostash`；只搬「最新活跃块之下」的已闭合块（保留最上面 1–2 个未完成块）；冲突保留双方；提交用 `harness 归档: …` 前缀。
> 本轮动作：本任务书现 ≈32KB（已贴上限）⇒ 下次唤醒先归档到 ≤32KB，并把 `📦 体积：TASK=nKB / MEMORY=nKB（归档 nKB）` 抄进心跳。

### 🆕 运维口径 · 2026-10-05（你的 shell 被剥了代理 ⇒ 一切「外网不可达」先按本口径显式带 proxy 复测）

> 定位（2026-10-05，跨线）：三条 loop 启动 cline 时都执行 `env -u http_proxy -u https_proxy -u … cline …`（目的是给内网网关鉴权：不剥 → 网关 `error: Forbidden`，且 cline 仍 exit 0 → 静默空转）。⇒ 你（agent）会话里每条命令都继承了「无代理」env。
> ⇒ 因此 `pip` / `git fetch|push github` / `hf` 报 `Network is unreachable`（Errno 101）/ http `000` 是预期现象：🚫 不代表集群禁网、不代表镜像被墙、也不代表 key/repo/凭据问题——别把它写进结论。
> 🔧 正确用法（🚫 不要去改 loop 的剥代理，改了会让网关 403）：凡访问外网的那一条命令，自己显式带上代理（内网 hub / 网关 / `ssh 10.239.2.29|.12` 都不要带）：
> ```bash
> P=http://172.19.92.25:13128                          # `.29` 的代理（见 ~/.bashrc:140）；在 `.12` 上请用你自己 ~/.bashrc 里的那个值
> https_proxy=$P http_proxy=$P git fetch origin        # git 拉
> https_proxy=$P http_proxy=$P git push origin main    # git 推（本地已 ahead 的提交这样就上去了）
> python -m pip install --proxy $P --index-url https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com <pkg>
> ```
> ✅ 同机反证：`run/harness/r1_eval.py:144-148` 显式钉 proxy + 阿里云索引，pip 一直成功；relay 侧 git 同理（内网网关两种都 200）。
> 🚫 装包别动共享 py310 env（P-9.8 arm B 崩溃即「共享 env 被污染」所致；P-9.9 现在还在跑）→ 用 `--target` 或独立 venv，起服时补 `PYTHONPATH`。

> 📦 10-05「换冷门模型+严格串行」已归档 → 被 10-07 7-way 取代。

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

