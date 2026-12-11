# BAIZE_HARNESS_TASK.md
### 🔴 用户令（2026-12-11 · **最新**）· **run_tag 以后必须带日期（如 1211_doubao6x500）**

> **用户原话**：「告诉 harness，以后 run_rag 带上日期，比如 1211_doubao6x500」

**要求**：
1. **run_tag 命名规范（常驻，后续所有评测）**：必须带日期前缀，格式 `MMDD_<实验名>`，例如 `1211_doubao6x500`（12月11日 + doubao6x500）。🚫 不再用无日期的 `doubao10x500` 这种裸名字。
2. **本次 6 臂重启的 run_tag 定为 `1211_doubao6x500`**（承接「10 臂→6 臂重启」令，把原建议的 `doubao6x500` 改为 `1211_doubao6x500`）。
3. 所有派生命名（predictions 目录 `predictions_ablate_<arm>_1211_doubao6x500`、trace 目录、归档 tar、报告文件名、eval JSON、config hash manifest 等）都要带上这个日期前缀，保持可回溯、不同日期的同名实验不冲突。

**WAITING: 0（立即执行）**。与「10 臂→6 臂重启」合并执行。

### 🔴 用户令（2026-12-11 22:35）· **抽查 trace 验证 policy 与 thinking level 配置正确（针对本次 6 臂 run_tag=1211_doubao6x500）**

> **用户原话**：「安排 harness 抽查 trace验证 policy 与 thinking level配置正确」

**本次 6 臂配置（核验矩阵，取自本文件 10 臂→6 臂令）**：
`arm0` zhulong/**无 policy**/**low** · `arm1` zhulong/**无 policy**/**medium** · `arm2` zhulong/**policy**/**low** · `arm3` zhulong/**policy**/**medium** · `arm4` cline/**无 policy**/**medium** · `arm5` qiming/**N/A**。

**要求（只读，🚫 不打断 predict；全部从落盘 trace 反证，🚫 不看脚本/配置声明）**：

1. **抽样**：每臂 **≥3 个不同 case**（取已完成的最新 session），6 臂全覆盖；每个样本记 `case_id` + trace 绝对路径。
2. **policy（双证据，缺一即 FAIL）**：
   - **arm2/3（应开）**：trace 里模型实际调用 `run_approved_command`（policy 注册工具），**不得出现裸 `run_commands`**；且 `/tmp/zhulong_policy_*/policy_audit.ndjson` 中**该 session**有 `plugin.ready` + `run_commands` 的 `deny` 记录。按 run_tag/sessionId 过滤，**排除 Dec5–10 历史残留**。
   - **arm0/1/4/5（应关）**：trace 用原生 `run_commands` 等；audit 中该 run_tag 记录 = **0**。
3. **thinking**：low=`arm0/2`，medium=`arm1/3/4`。看请求参数 `reasoning_effort`/thinking 字段（trace 若记录）+ 每臂 3 个 case 的 reasoning 字符数（报中位数）。**medium 与 low 无差异 ⇒ FAIL（配置没生效）**。
4. **可证伪 / 反向对照（必做）**：同一套 grep/解析同时打「应开」与「应关」臂——必须能在无 policy 臂上看到 `run_approved_command=0` 且 audit 命中 0。做不到 ⇒ 判**方法无效**，换方法重做，不得用"看起来像"交差。
5. **arm5(qiming)**：查其 `transcript.json`/`meta.json` 是否记录 thinking 配置；有则核验，**没有就写 `BLOCKED(未记录)`**，🚫 猜。
6. **判据**：每臂每项 `OK`/`FAIL` + **证据三件套**（文件绝对路径 + 字段/工具名 + 值或计数）。任一 FAIL 必须定位是**脚本 bug / runtime 漂移 / 配置错**，如实写，不粉饰。
7. **落盘**：`MEMORY_HARNESS.md` 顶部 HEALTH + 新节「trace 核验（6 臂 · 1211_doubao6x500）」；`ops/outbox.md` 追加一行结论；中文 HTML 简报 `run/reports/report_harness_trace_verify_6arm_zh.html`（单文件自包含、无 CDN，四问：怎么核 / 是否扎实 / 结果 / 严谨性自评与盲区）。
8. **工具**：ops 已下发 `RUN_ID 364`（只读清点）→ **其 stdout 在 outbox 被 relay 截断到 20000 字符**（`/tmp/cline_policy_*` 数百个文件挤掉 [4]–[8]），**完整清单在 `.29:/tmp/harness_trace_verify_1211_doubao6x500.txt`**；另下发 `RUN_ID 365`（只输出摘要 + 审计过滤口径自证）。直接读这两处做底稿，🚫 不要把全量列表再灌进 outbox。
9. **审计过滤口径（重要）**：RUN 364 实测 `/tmp/cline_policy_*/policy_audit.ndjson` **tag_hits 全为 0**（审计行可能不含 run_tag）。若 `zhulong_policy` 同样不含 run_tag ⇒ 改用「sessionId 前缀 / 目录 mtime 落在本次起跑窗口（16:2x 之后）」过滤，并在报告里**写明用的是什么过滤规则**；🚫 不得因为"没有 tag"就把 audit 结论记成"无策略"。

**WAITING: 0（立即执行）**。核验结果若发现配置错位，**先如实报，再由用户决定是否重跑**；🚫 自行改判据或删样本。

---


### 🔴 用户令（2026-12-11 22:15）· **给 6×500 的 ETA（按臂 + 总收口 + 假设）**

> **用户原话**：「安排 harness 给个ETA」

**要求（下一次 wake 先做这条，再做巡检）**：

1. **每臂**给：`done/500`、最近采样窗口（≥5 min）的 `delta/分钟`、由窗口速率外推的 `剩余分钟 + 墙钟 ETA`。
2. **同时**给「全程均速」外推（锚点 = predict 进程 `etimes`，即启动至今），与第 1 条并列。
3. **总收口 ETA = 最慢臂的 ETA**（6 臂并行 ⇒ 🚫 不是 1265/3000 的线性外推），并写明是哪一臂在卡。
4. **收口之后的 eval + 报告 + trace 归档** 另给一段估计：写清 eval 是容器判题还是离线判分；若是容器判题，给历史单臂耗时。
5. **假设与风险**：并发数、429/额度、任务难度是否后置、是否含 eval。窗口速率与全程速率不一致时**两个都报、取保守值**。
6. **落盘**：结论写进 `MEMORY_HARNESS.md` 顶部 HEALTH + 新节「ETA」；本文件回填一行结果；outbox 追加一行结论。

**判据**：ETA 必须带「采样窗口 + 速率 + 剩余数」三件套，🚫 不许只甩一个时间点。ops relay 已下发 `RUN_ID 363`（只读 300 s 采样，直接出每臂/总收口两法 ETA），优先用它产出的数字，不必另写探测。

**🚫 不打断 predict、不改任何配置、不 kill 进程**。WAITING: 0（立即执行）。

> ✅ **回填（wake1479 2026-12-11 22:33）**：总收口 = 最慢臂 **arm1**（zhulong none medium，98/500）。全程均速法 ≈1105min（12-12 16:57 前后）、窗口法保守 ≈2010min（12-13 08:02 前后）；次慢 arm5(qiming)≈16.5h、arm0≈9.8h，arm2/3/4≈2.5h 内收口。eval=容器判题(docker run_evaluation --max_workers 8)，历史单臂100题≈10min⇒500题≈50min/臂、6臂≈3–5h。完整表格+假设见 `MEMORY_HARNESS.md` 顶部「## ETA」节。

---


---

### 🔴 用户令（2026-12-11 · **次新**）· **修改设定：10 臂 → 6 臂，重启评测**

> **用户原话**：「今天如此，修改设定 10臂->6臂，重启评测」+ 给了 6 臂新配置表。

**新 6 臂配置（替代原 10 臂，去掉 compaction 维度）**：

| # | harness | LLM | policy | thinking |
|:--|:--|:--|:--|:--|
| 0 | zhulong | doubao-pro | 无 | low |
| 1 | zhulong | doubao-pro | 无 | medium |
| 2 | zhulong | doubao-pro | **有** | low |
| 3 | zhulong | doubao-pro | **有** | medium |
| 4 | cline（=cline-patched） | doubao-pro | 无 | medium |
| 5 | qiming | doubao-pro | 无 | N/A |

**改动要点（承接上一条核验结论）**：
1. **臂数 10→6**：去掉 compaction 维度（basic/agentic）——核验已证该维度在 SWE-bench 500 上**触发条件从不满足、无观测效应、不该作有效自变量**。故 zhulong 从「policy×compaction×thinking=8 臂」缩为「policy×thinking=4 臂」。
2. **消融变量只剩**：policy（无/有）× thinking（low/medium）2×2，+ cline 基线 + qiming 基线 = 6 臂。
3. **题集不变**：完整 SWE-bench Verified 500 题（`verified_500_ids.txt`）。
4. **模型不变**：doubao-seed-2.0-pro-cloud（key 已配置，🚫 不入库）。
5. **policy 修复沿用**：arm2/3（有 policy）补 `CLINE_REQUIRED_PLUGINS=agent-policy-engine`；arm0/1/4/5（无 policy）不设。
6. **trace 隔离 + 归档信息节沿用**：新 run_tag 建议 `doubao6x500`，trace 落 `/nas_inference/app.e0031982/harness_traces/`（按 run_tag 隔离），报告带【归档信息】节。

**实施**：
- 停掉当前 10×500 predict（`launch_doubao_10x500.sh stop`），旧产物归档（保留只读）。
- 复制 500 版脚本 → 6 臂版（`launch_doubao_6x500.sh` / `gen_report_6way_doubao_pro_500.py` 等），改 CONFIGS 为上面 6 行、`RUN_TAG=doubao6x500`、`N_ARMS=6`、`DENOM=500`。
- canary（每臂 1 题）验证 policy 臂 audit 有 deny / 无 policy 臂 0 audit，通过后放 500 全量。
- 报告：核心结论（policy × thinking 均值对比 + cline/qiming 对比）+ 主表 + 归档信息节。

**WAITING: 0（立即执行）**。顺序：停 10×500 → 改脚本 → commit+push → canary → 放 6×500 全量。

---

### 🔴 用户令（2026-12-11 · **次新**）· **出「trace 核验」中文 HTML 报告：怎么核验的 / 是否扎实 / 结果如何 / 是否足够严谨**

> **用户原话**：「让 harness 出个报告：怎么核验的、是否扎实、结果如何、是否足够严谨。中文HTML」

**要求**：产出中文 HTML 报告（单文件自包含、无外链/CDN，落 `run/reports/`），回答四个问题，每个问题都要有证据支撑、不许空谈：

1. **怎么核验的**：
   - policy 修复核验：抽了哪些 arm 的哪些 case、看的哪个 trace 文件（`*.messages.json`）、audit 文件（`/tmp/*policy*/policy_audit.ndjson`）怎么过滤的（尤其 arm8 如何排除 Dec5-10 历史残留）。
   - thinking low/medium 核验：抽了哪些 arm/case，看的哪个字段（`reasoning_effort` / thinking 参数 / reasoning 输出），怎么判定「生效」。
   - compaction basic/agentic 核验：怎么对比子 agent 会话（`agent_*.messages.json`）数量差异。

2. **是否扎实**：
   - 每项抽了几个 case（样本量）、是否覆盖了所有要验的臂、有没有漏掉某个 arm 或某个维度。
   - 判据是否可证伪（即：如果配置错了，这个核验方法一定能发现，而不是「看起来像」）。
   - 有没有用「反向样本」验证（例如：故意找一个该配置不该生效的臂，确认它确实没生效）。

3. **结果如何**：
   - policy 修复：arm4-7 / arm8 / arm0-3 各 OK 还是 FAIL（逐臂），贴关键证据（工具名 + deny/allow 计数 + trace 文件路径）。
   - thinking：low vs medium 是否真生效，结论 + 证据。
   - compaction：basic vs agentic 是否真生效，结论 + 证据。

4. **是否足够严谨**：
   - 自评这套核验的薄弱点：样本量是否够、有没有无法从 trace 反证的盲区、有没有仍依赖「配置声明」而非「实际行为」的地方。
   - 若发现某处不够严谨，**如实写出来**，并给出「若要更严谨，下一步该补什么」。
   - 🚫 不许自我吹嘘「已验证充分」；要把可能漏检的边界讲清楚。

**WAITING: 0（立即执行）**。核验数据已存在（上一条令的抽样核验已闭环），本令是「把核验过程与结论写成严谨的中文 HTML 报告」，🚫 不打断 predict。

---

### 🔴 用户令（2026-12-11 · **次新**）· **抽样核验 trace：policy 修复 + thinking/compaction 配置是否真生效**

> **用户原话**：「安排 harness 找到 trace，抽样核验 'policy 引擎错配问题' 是否真的修复了，其它配置比如 low/medium、agentic/basic 是否真的生效。让他细致的核对，不要再犯低级错误，让我丢脸。」

**背景（为什么必须做）**：上次 policy 配置错误（arm4-7 想开 policy 却只设了 `CLINE_AGENT_POLICY_PATH` 而没设 `CLINE_REQUIRED_PLUGINS`，plugin 从未加载）导致 9 臂 policy 维度标签全反、结论作废。这次必须**从落盘 trace 抽样核验**，不能只看「配置声明」或「audit 计数」，要看「实际行为」。

**核验方法（从 trace 反证，不是看脚本/配置）**：

**A. policy 修复核验（arm4-7 应开，arm0-3/8 应关）**：
1. 从 `/nas_inference/app.e0031982/harness_traces/cline_data_ablate_<arm>_doubao10x500/<harness>__<iid>/sessions/*.messages.json` 抽 3-5 个 case。
2. **arm4-7（policy 臂）**：trace 里模型调用的工具应是 `run_approved_command`（policy 引擎注册的白名单工具），**绝不能出现裸 `run_commands`**；且 `/tmp/zhulong_policy_*/policy_audit.ndjson` 里该 session 有 `plugin.ready` + `run_commands` 的 deny 记录。两者都要有，缺一即 FAIL。
3. **arm8（cline-patched，应无 policy）**：trace 里正常用 `run_commands`/`execute_command` 等原生工具（不被 policy 拦），且 `/tmp/cline_policy_*/policy_audit.ndjson` 里 **无** 该 session 记录（按 `ablate_8_doubao10x500` 的 sessionId 过滤，忽略 Dec5-10 历史残留）。
4. **arm0-3（zhulong 无 policy）**：同样不产生 policy audit、trace 里正常用原生工具。

**B. thinking low/medium 核验（arm0/2/4/6=low，arm1/3/5/7=medium）**：
1. 抽 low 臂 vs medium 臂各 1-2 个 case 的 trace。
2. 看模型请求里 `reasoning_effort` / `thinking` 字段、或 trace 里的 reasoning 内容长度/是否出现。判据：medium 臂应比 low 臂有更明确的 thinking 参数或更长的 reasoning 输出。**若两边 trace 看不出任何 thinking 差异 = 配置没生效 = FAIL**。
3. 也可从 provider 请求体里 `reasoning` 相关字段核对（若 trace 记录了请求参数）。

**C. compaction basic/agentic 核验（arm0/1/4/5=basic，arm2/3/6/7=agentic）**：
1. 抽 basic 臂 vs agentic 臂各 1-2 个 case。
2. agentic 臂的 trace 应出现**子 agent 会话**（`agent_*.messages.json`，代表 spawn subagent/compaction 行为），basic 臂通常无或极少子 agent。判据：agentic 臂的子 agent 文件数应 > basic 臂。**若 basic/agentic 两边子 agent 数无差异 = 配置没生效 = FAIL**。

**D. 交付判据**：
- 每项给 `OK` / `FAIL`，附**证据三件套**：trace 文件路径 + 具体字段/行号 + 一句结论。
- 任一 FAIL：定位是脚本 bug 还是 runtime 漂移，**如实报，不粉饰**，并提出修复 + 是否需重跑。
- 输出核验报告（可追加到 MEMORY 或单独 HTML），数字全部可追到落盘 trace 文件。

**WAITING: 0（立即执行）**。只读抽样核验，🚫 不打断正在跑的 predict。

---

### 🔴 用户令（2026-12-11 · **次新**）· **trace 必须隔离可回溯 + 报告带归档信息节 → 改脚本提交推送后重跑**

> **用户原话**：「每个实验都有【归档信息】节，给出打包的 trace 供深入分析。为了给出这个报告，trace 必须隔离能够回溯。安排 harness 按此修改脚本，提交&推送，然后重跑。」

**需求（硬性）**：
1. **trace 按 run_tag 隔离**：每次实验（如 `doubao10x100` / `doubao10x500`）的 trace 必须落在**独立目录**，互不混杂、可单独回溯分析。判据：给定一个 run_tag，能唯一确定它的全部 trace 目录，且不含其它 run_tag 的 trace。
2. **当前隔离状态（要修）**：
   - cline/zhulong（arm0-8）：`DATA_DIRS = .../harness_traces/cline_data{WORKDIR_TAG}` 已带 run_tag，✅ 基本隔离。
   - **qiming（arm9）：`QIMING_HOME_ROOT = .../harness_traces/qiming_arm9_sessions` 不带 run_tag**，❌ 下次跑其它实验会跟本次 10×500 混在同一个 `qiming_arm9_sessions/<iid>/` 下，无法隔离。**必须改成按 run_tag 隔离**（如 `qiming_arm9_sessions_{RUN_TAG}/` 或 `qiming_arm9_sessions/<run_tag>/<iid>/`）。
3. **报告【归档信息】节**：每个实验的报告都要有归档信息节，给出「打包的 trace」路径 + 大小 + SHA256 + 覆盖范围（run_tag / 臂 / case 数），供深入分析。打包脚本需按 run_tag 收集对应 trace 目录。
4. **改动范围**：改 `run_qiming_predict.py`（qiming 按 run_tag 隔离）+ 500 版 launch 传 `QIMING_HOME_ROOT`/`DATA_DIRS` 带 run_tag；加一个按 run_tag 打包 trace 的归档脚本。
5. **提交&推送**：改完 `git add -- 明确路径` + commit + push，提交信息前缀 `harness`。
6. **重跑**：改完脚本后，把 10×500 predict **停掉重跑**（用户明示「现在还早」）。重跑前先清理已产出的、不带隔离的旧 trace/predictions（避免新旧混杂），或明确归档隔离旧产物。

**WAITING: 0（立即执行）**。顺序：改脚本 → commit+push → 清旧产物 → 重跑 10×500。

---

### 🔴 用户令（2026-12-11 · **次新**）· **检查 trace，确保 policy 引擎配置正确**

> **用户原话**：「让 harness 检查一下 trace，确保 policy 引擎的配置正确」

**要求（就着 10×500 正在跑的 predict 产物查，不打断运行）**：

1. **arm4-7（zhulong-policy，应开 policy）**：逐臂确认 `/tmp/zhulong_policy_*/policy_audit.ndjson` 有内容，且含 `plugin.ready` + `run_commands` 的 deny 记录（raw shell 被拦）、`run_approved_command` 的 allow/deny。给出每臂：audit 文件数 / `plugin.ready` 数 / `run_commands` attempt·deny·allow / `run_approved_command` deny·allow。**任一臂 audit 为空 = policy 没加载 = FAIL。**

2. **arm8（cline-patched，应无 policy）**：确认 `/tmp/cline_policy_*/policy_audit.ndjson` 里**没有** `ablate_8_doubao10x500` 相关的 session（应为 0 或不存在）。非 0 = arm8 又误带 policy = FAIL。

3. **arm0-3（zhulong，应无 policy）**：确认这些臂不产生 `zhulong_policy` / `cline_policy` audit（应无）。

4. **trace 侧对照**：到 `/nas_inference/app.e0031982/harness_traces/cline_data_ablate_<arm>_doubao10x500/<harness>__<iid>/sessions/*.messages.json` 抽查，确认 policy 臂的 trace 里确实出现了 `run_approved_command` 工具调用（而非裸 `run_commands`），arm8/arm0-3 的 trace 里是正常工具调用。用 trace 反证 policy 配置，而不只看 audit 计数。

5. **给结论**：每臂 `OK` / `FAIL`（附证据：audit 路径 + 计数 + trace 文件）。FAIL 的立即定位是脚本 bug 还是 runtime 漂移，报告不夸大。

6. **防再犯**：把「policy 臂 audit 非空、arm8 audit 为空」的检查接进 500 版 launch 的 preflight（若 100 版已有 preflight，确认 500 版同样启用）。

**WAITING: 0（立即执行）**。只读检查 + 必要修复，🚫 不打断 predict 主流程。

---

### 🔴 用户令（2026-12-11 · **次新**）· **验证 qiming 及其它配置的 trace 是否正常落 /nas_inference 盘**

> **用户原话**：「让 harness 验证一下 qiming 和其它配置的 trace 是否正常保存在 /nas_inference 盘了」

**要求（canary 已起，就着 canary 的产物验证，不用另跑）**：

1. **qiming（arm9）**：确认 `/nas_inference/app.e0031982/harness_traces/qiming_arm9_sessions/<case>/sessions/<id>/` 下四个文件齐全——`transcript.json`、`meta.json`、`session.log`、`outputs/`（若有长输出）。贴出 canary 题（astropy__astropy-12907）实际落盘的文件列表 + 各文件大小。

2. **cline / zhulong（arm0-8）**：确认 `cline_data` 落盘路径 `/nas_inference/app.e0031982/harness_traces/cline_data<WORKDIR_TAG>/<harness>__<iid>/sessions/` 下 `*.messages.json` + `*.json` 是否真的产生。**当前 cline_data 目录是空的**——必须查清是 (a) canary 还没跑完所以还没写，还是 (b) 脚本没把 session data 真正写到 NFS（比如仍写到 `/dev/shm` 的旧路径、或 `--data-dir` 仍指向 `cline_harness_data`）。

3. **对照检查**：逐臂确认进程命令行里的 `--data-dir` / `CLINE_DATA_DIR` / `QIMING_HOME` 到底指向哪。若 cline/zhulong 仍用 `--data-dir /nas_train/app.e0031982/harness_work/cline_harness_data`（旧共享目录）而非 NFS 路径，那就是**还没迁对**，必须修。

4. **判据（给结论）**：每臂一个 `OK（NFS 已落盘，路径+文件数）` 或 `FAIL（原因：路径/文件）`。qiming 已确认 OK；重点确认 cline/zhulong 8 臂 + cline-patched 是否 OK。

5. **修复**：若 cline/zhulong 的 session 仍落 `/dev/shm` 或旧共享目录，改 `run_verified_full.py` / `run_single.py` 的 data_dir 指向 NFS，并重跑 canary 验证。

**WAITING: 0（立即执行）**。只验证 + 修复，不打断正在跑的 canary 之外的东西。

---

### 🔴 用户令（2026-12-11 · **次新**）· **启动 10×500（完整 SWE-bench Verified 500 题）**

> **用户原话**：「启动10x500，也就是其它跟10x100一样，只不过这次用完整的SWE-bench Verified 评测集。」

**要求（其它一切与 10×100 完全一致，只换题集规模）**：
1. **题集**：完整 SWE-bench Verified **500 题**，清单用 `swebench_verified_full/verified_500_ids.txt`（500 行）；instance 数据已在 `enriched_500.json` + `instances/`（500 个）。
2. **10 臂配置不变**（与 10×100 同）：arm0-7 = zhulong（policy × compaction × thinking 2^3=8）、arm8 = cline-patched、arm9 = Qiming。
3. **模型不变**：`doubao-seed-2.0-pro-cloud`（key 已 `cline auth` 配置，🚫 不入库）。
4. **policy 修复沿用**：arm4-7 补 `CLINE_REQUIRED_PLUGINS=agent-policy-engine`，arm8 无 policy env（已有 `launch_doubao_10x100.sh` 的 preflight 逻辑，改题集后同样适用）。
5. **并发激进**：doubao 额度充裕，predict workers=8 起步，429 才降并发。
6. **trace 落 NFS**（承接上一条令）：trace/session 一律落 `/nas_inference/app.e0031982/`，🚫 不放 /dev/shm。

**实施方式（建议，可自主）**：
- 复制 `launch_doubao_10x100.sh` → `launch_doubao_10x500.sh`，改 `IDS_FILE="$VF_DIR/verified_500_ids.txt"`、`RUN_TAG="doubao10x500"`。
- 报告脚本同理：`gen_report_10way_doubao_pro_100.py` → `gen_report_10way_doubao_pro_500.py`，改 `DENOM=500`、`RUN_TAG="doubao10x500"`、`IDS_FILE`。
- 每臂必带 n / resolved / Pass@1 / ERROR / ABSENT / 空patch(infra) / input·output·total token；报告含核心结论 + 主表 + 归档信息。
- eval 照旧（workers=8，本地容器跑测试，不需 key）。

**WAITING: 0（立即执行）**。先跑 canary（每臂 1 题）确认 policy/agent 正常，再放 500 全量。

---

### 🔴 用户令（2026-12-11 · **次新**）· **trace 落盘迁出 /dev/shm，放 NFS 持久盘**

> **用户原话**：「告诉 harness 以后不要把 trace 放在 /dev/shm，可以放在 /nas_inference/app.e0031982 下」

**要求**：
1. **所有 harness 评测的 trace / session / 中间产物，一律落 NFS 持久盘 `/nas_inference/app.e0031982/`（建议建 `harness_traces/` 子目录），🚫 不再放 `/dev/shm`。**
2. 已知涉及 `/dev/shm` 落盘的脚本（至少这几处，逐条改）：
   - `run_qiming_predict.py:29-30`：`QIMING_WORKDIRS`、`QIMING_HOME_ROOT`（qiming 的 transcript/meta/log 都在 `QIMING_HOME_ROOT` 下，**必须迁出**——本次 10×100 的 qiming trace 已因此丢 99/100）。
   - `run_verified_full.py:39,63`：`WORKDIRS`、`DATA_DIRS`（cline/zhulong 的 session data 在 `DATA_DIRS` 下）。
   - `run_pilot_batch.py:25`、`run_serial_kimi.py:18` 等历史脚本若复用，同样处理。
3. **迁出后必须验证**：跑完一个 case，确认 `transcript.json` / `session.log` / `meta.json`（qiming）或 `*.messages.json`（cline/zhulong）确实落在 `/nas_inference/app.e0031982/...` 下、且 workdir 里无残留。
4. **workdir 本身（git clone/checkout 的临时工作副本）可继续放 /dev/shm**（tmpfs 快、避免 NFS git 问题），但**凡是要留档的 trace/session/报告证据必须落到 NFS**。
5. 加一条「每 case 跑完即把 trace 复制到 NFS」的兜底步骤（或让 harness 直接写 NFS），避免再发生「跑完被 /dev/shm 回收」的事故。
6. 磁盘预算：`/nas_inference` 28T 可用，无需为省空间而删 trace。

**WAITING: 0（立即执行）**。

---

### 🔴 用户令（2026-12-10 22:0x · **次新**）· **报 ETA + 报「正确性验证」的证据**

> **用户原话**：「给harness下发指令让它报EDA，报正确性验证的证据」（EDA 按 ETA 理解）

**A. ETA（必须实测）**：10×100 每臂完成数/总数、最近 30min 两次计数+时间戳+命令、剩余数、ETA（点估计+乐观/悲观）；再给 eval+报告、CONFIRM 轮 ETA。无实测写 `TODO(BLOCKED)`。

**B. 证据（结论标编号）**：
1. arm4-7 当前 audit：每臂文件数 / `plugin.ready` / `run_commands` attempt·deny·allow / `run_approved_command` deny·allow + 统计命令。
2. arm8：修复后 audit 数（应 0）+ `run_commands` allow 样本；非 0 直接报 BUG。
3. 源码 [E18]：zhulong 有 `run_commands` + `RAW_SHELL_TOOLS` 硬编码 deny 的文件/行号。
4. case 级负例：去掉 `CLINE_REQUIRED_PLUGINS` 跑 N case 必须 ABORT/DENY，贴原始输出；未做标 `TODO(BLOCKED)`。
5. 版本一致性：`run_single.py` 19:09 改过 ⇒ 列出 arm8 在 19:09 前/后的 case 数与行为差异（`git log --since` + per-case 时间）。
6. config hash：harness+policy_env+compact+thinking+model+清单 sha；没有标 `TODO(BLOCKED)`。

**C. 闸门**：B1–B6 全绿 + case 负例 ABORT + 每臂 100 才可写 `VERIFIED`；否则顶部保持 `PARTIAL — PILOT/CONFIG-DRIFT`。落盘 `run/harness/policy_evidence_10x100.json` + RCA 证据表 + MEMORY。🚫 不打断 predict，只读。

---


### 🔴 用户追问（2026-12-10 19:1x · **最高优先**）· **「真真切切已修复」做过充分的验证了吗？**

> **用户原话**：「好的 追加补充令 『真真切切已修复』 做过充分的验证了吗」

**当前答复只能是 PARTIAL，不能是 VERIFIED**：配置已改、加载已观测、脚本级负例已过；以下 4 条未闭合，逐条补：

1. **arm5 反例（最高优先）**：报告称「zhulong 没有 `run_commands` tool」，与同事「arm5 能看到 `run_commands` 成功执行」**直接冲突**。补：① zhulong CLI 源码 `grep -n "run_commands"`（`/nas_train/app.e0031982/harness/eda_platform/apps/cli/src/index.ts`）原文；② tool 注册表 / 工具名清单；③ 同事所指那条 arm5 trace 的文件 + 行号原文。若那条 trace 实为错标签，给出真实来源与错标原因。
2. **`run_commands` 进 preflight 断言**：现脚本只对 `run_approved_command` 0 deny 打 WARN。改为：policy 臂出现 `run_commands` allow>0 → **ABORT**；若该 tool 确不存在，输出 `N/A` 并附源码依据。
3. **case 级负例**：predict 收口后补 1 条真实负例（起 1 臂、N case、故意去掉 `CLINE_REQUIRED_PLUGINS`），贴 ABORT 原文。未补前报告顶部标 `PARTIAL — 缺 case 级负例`。
4. **防再犯机制落地**：§6 中仍为 TODO 的条目（报告动态 policy 列 / preflight 接 `launch` / config hash 绑定 / env 快照）逐条给实现 commit 或 `TODO(BLOCKED: 原因)`；已完成的 arm8 显式 `None` pop（`8ed4fee064`）复核后写 sha。

**判据（全绿才可写「充分验证 / VERIFIED」）**：
- [ ] arm5 有 trace + 源码双证据，或改判为「标签错误」并给真实来源；
- [ ] `run_commands` 已进 preflight ABORT 条件；
- [ ] case 级负例 1 条 ABORT 原文；
- [ ] 4 条机制有 commit 或 BLOCKED 说明；
- [ ] 报告顶部 `PARTIAL` → `VERIFIED` 只在以上全绿后改。
🚫 不打断 10×100 predict；1/2/4 先做，3 等 predict 收口。

---


### 🔴 用户令（2026-12-10 18:5x · **最新·最高优先**）· **周会事故复盘：交一份「能被同事当场复核」的中文 HTML 报告 + 防再犯机制**

> **用户原话（一字不改）**：「安排 harness 写个中文HTML报告，详细的阐述policy BUG的根因，修复，验证的全过程，要能够令人信服的说明，为什么他认为这个BUG真真切切的，已经修复了。今天周会上我拿着有严重问题的报告给大家讲，结果被同事在trace中挑出policy的问题：arm8应该没有policy，但trace里看到已生效；arm5应该有policy，但可以成功执行run_commands, 这种极其丢脸的事情。到底该如何避免？」

**事故定性（不许淡化、不许甩给「旧数据」一句话了事）**：周会报告的问题是「**报告宣称的配置 ≠ trace 里实际发生的配置**」。两条反例必须各自给出 `trace 文件路径 + 行号/record id + tool 名 + decision/allow-deny 字段原文`：
- **反例 1（arm8）**：宣称无 policy，trace 里却能看到 policy 生效（audit / deny / policy 相关提示）。
- **反例 2（arm5）**：宣称有 policy，trace 里 `run_commands` 却成功执行。
若确属修复前数据，必须用**修复后同 case 的 trace** 做前后对照，证明反例已消失；🚫 不许只写「那是旧数据」而不给对照。

#### 0. 运维预核事实（harness **必须逐条复核**并补 `git blame` 行号；本章不是结论，是待验证线索）
1. `03077a5f8a`（12-04，新增 zhulong-policy）只设 `CLINE_AGENT_POLICY_PATH`，**没有** `CLINE_REQUIRED_PLUGINS` ⇒ arm4-7 的 policy 引擎从未加载（可解释 arm5 反例）。
2. `d1796bc448`（12-05，Fix #3）把 `CLINE_AGENT_POLICY_PATH` 加进 `run_cline_patched()` ⇒ arm8 对照臂在修复前确实带 policy（可解释 arm8 反例）。
3. **真正的修复**（arm8 移除该变量 + arm4-7 补 `CLINE_REQUIRED_PLUGINS`）实际落在 **`97860acb36`（12-10 17:33）**，而该提交信息是 `data R21000: heartbeat ... no changes`，且同提交卷入了 research/vision 等别线文件 ⇒ **修复的 provenance 被污染**；`c0f1675f22`（17:48「policy engine fix」）只加了 `CLINE_DIR`，**不含**这两处关键改动。请核实并如实写进报告。
4. `run/harness/reports/ablation_9way_200_run3_summary.json` 的 `generated=2026-12-10 09:53` **早于**修复 17:33 ⇒ 周会报告的数字与修复后的配置**不同源**。
5. `run_harness._run()` 以 `dict(os.environ)` 为基底（`run_harness.py:107`）⇒ 任何父进程导出的 `CLINE_AGENT_POLICY_PATH` / `CLINE_REQUIRED_PLUGINS` 都会漏进子进程；arm8 仅「不写」不等于「没有」，必须**显式 pop**（`_run` 支持 `value=None`）。
6. policy 模板 `doc/ZhuLong_DAC2027/policy/agent-policy-template.json` 的 `allowedTools` **只列 `run_approved_command`，未列 `run_commands`** ⇒ 需核对被侧 harness 实际 tool 名与 policy hook 是否同一套；名字不一致 = policy 名义开启、实际不拦（arm5 反例的直接解释之一）。
7. `gen_report_10way_doubao_pro_100.py:367` / `:443` **硬编码**「Policy 引擎修复…」文案，与证据无绑定 ⇒ 报告天然不可信。

#### A. 根因（四条轴，缺一条 = 没查完）
1. **加载开关**：policy 是 plugin，`CLINE_REQUIRED_PLUGINS=agent-policy-engine` 才触发加载；只有路径不加载。
2. **环境继承/残留**：子进程 env 用 `os.environ` 做基底 + 只覆盖少数键 ⇒ 策略变量跨臂泄漏；必须改为「显式白名单 + 对策略变量显式 `None` 删除」。
3. **策略覆盖面**：`run_approved_command` 被拦 ≠ `run_commands` 被拦；必须查 plugin 源码的 hook 列表与被侧 CLI 的真实 tool 名，给出「哪个 tool 名在哪个文件第几行被拦/未拦」。
4. **验证判据错误**：把「env 存在 / policy 文件落盘 / 一条 `plugin.ready`」当「已生效」；未查 allow 侧；未做负例；未逐臂。**把这个「假验证」本身写进报告**。

#### B. 修复（可核验）
- 文件 + 函数 + 行号 + commit sha（含 `97860acb36` provenance 问题如何补救：另提一个语义正确的 commit 说明，不改历史）。
- arm4-7：两个变量在**每条启动路径**都设置（`run_single.py` / `run_verified_full.py` / `run_qiming_predict.py` / `launch_doubao_10x100.sh` / `night_mode_switch.sh` / `eval_doubao_10x100.sh`）。
- arm8：两个变量**显式 pop**，并在起跑时断言 `not in child_env`，把断言结果随 case 落盘。
- policy 模板与真实 tool 名对齐：`run_commands` 要么受控 allow、要么明确 deny，**不允许「不在 allowlist 但引擎不 hook」的黑洞**。
- 起跑前打印 **env 白名单快照**（只打变量名 + 是否为空，🚫 不打 key 值）。

#### C. 验证（必须让「没修复」会失败）
1. **正例**：arm4-7 每臂 ≥3 case，`plugin.ready` 次数 ≥ case 数，且 `run_commands` deny > 0（贴原文）。
2. **反例**：arm8 每臂 ≥3 case，audit=0，且 `run_commands` allow > 0（贴一条 allow 原文）。
3. **负例自检**：去掉 `CLINE_REQUIRED_PLUGINS` 或把 policy 路径指向不存在文件 ⇒ preflight **必须 abort**，贴 abort 原文。没负例 = 验证无效。
4. **双时点对照**：修复前 trace（复现 arm5/arm8 反例）vs 修复后 trace（反例消失），同 case / 同模型 / 同清单。
5. **5 分钟复核清单**：报告附 3 条命令，任何同事照跑即可复现同一结论。

#### D. 报告验收（`reports/report_harness_policy_config_rca_zh.html`，面向非本线读者）
必须含 6 节，缺一节判「未交付」：
1. 事故与影响（周会两条反例原文定位；哪些已发结论作废）；
2. 根因（四条轴，每条给代码行 + trace 证据）；
3. 修复（改动点 + commit + 前后 diff 摘要 + provenance 说明）；
4. 验证（正例/反例/负例/双时点 + 原始输出，**必须含失败输出**）；
5. 逐臂 10 行表（宣称配置 / 修复前实际 / 修复后实际 / 证据编号）；
6. **如何避免（用户直接提问）**：逐条可执行 ——
   ① **证据驱动报告**：结论由证据 JSON 生成，缺字段自动标 `INVALID`，禁止硬编码「已修复」文案；
   ② **子进程 env 显式白名单**：禁止 `dict(os.environ)` 透传策略类变量；
   ③ **以 trace 的 tool+decision 为唯一事实源**，不以 env/文件存在为据；
   ④ **起臂 preflight 自动 abort**（带 policy 臂 N case 内无 `plugin.ready` 即 abort；无 policy 臂出现 audit 即 abort）；
   ⑤ **config hash 绑定**：predictions 目录带 config hash，eval 与报告校验一致，否则拒绝出分；
   ⑥ **周会前 24h 红队复核**：随机抽 2 臂 × 2 case，人工在 trace 里找反例，找到即撤回报告。
- 报告内每个结论后标 `[E1]…[En]` 指向证据小节；🚫 无证据编号的「已修复/已验证」一律删除。
- 🚫 不打断正在跑的 10×100 predict；RCA 并行做，做完立即落盘 + commit。
- 🚫 不删旧预测/旧报告；旧报告顶部加 `INVALID — policy 标签口径作废` 水印。

**交付判据（自检打勾）**：[ ] 两条周会反例均有 trace 定位；[ ] 四条轴均有结论；[ ] 负例 FAIL 原文进报告；[ ] 10 行逐臂表完整；[ ] 6 条避免机制逐条可执行；[ ] `reports/` 0 外链 0 CDN；[ ] MEMORY 一行心跳 + 一行口径作废；[ ] provenance 问题（`97860acb36` / `c0f1675f22`）有明确说明。

> 以下 18:xx 令的 Q0–Q5 继续有效（本令新增事故反例、预核事实与报告验收标准，不替代其证据要求）。

---


### 🔴 用户令（2026-12-10 18:xx · 最新最高优先）· **policy 配置错配 BUG：交 RCA（根因 / 修复 / 验证）+ 历史数据处置**

> **用户原话**：「policy 配置混乱的严重低级 BUG，找到根因了么，修复了么，验证了吗」/「你可以通过修改任务书的方式询问 harness agent」。
>
> **执行方式**：**不打断**正在跑的 10×100 doubao predict（predict 优先跑完）；RCA 与 predict 并行做，做完立刻落盘。本令**只问三件事**，但每件都要给**证据三件套**（口径 / 落盘文件+行号 / 复现命令）——🚫「已修复」「已验证」这四个字本身不算结论。

#### 🔴 Q0（最高优先，先答这一条，再答 Q1-Q5）
> **用户追问原话**：「凭什么他认为他已经修复了 policy 配置混乱的问题呢？他做了什么样的验证 smoke test，确保现在这个低级严重错误已经修复了呢？」

**背景事实（本线自己写的 MEMORY_HARNESS wake1196 里，关于"验证"的全部内容只有这一句）**：
> 「Step2 policy fix: ✅ Done + verified. — arm4-7 (zhulong-policy): `policy_audit.ndjson` has `plugin.ready` + `deny` on `run_approved_command`; arm8 (cline-patched): No audit files, no policy enforcement.」

这句话**只是"加载级观测"，不是 smoke test**：没有命令、没有原始输出、没有跑几个 case、没有覆盖几个臂、没有负例。用户质疑的正是这一点。请按下面 6 项逐条回答，缺一条就写 `TODO(BLOCKED: 原因)`，🚫 不许用"已验证/已充分测试"这类词替代证据。

**A. 你做的 smoke test 到底是哪一个（可复现的最小验证单元）**
- 脚本/命令路径 + 完整命令行 + 起止时间（跑了几分钟、几个臂、每臂几个 case）。
- 🚫 不接受"我看了日志里有 plugin.ready"这种复述；必须给**命令 → 原始输出**的配对（贴原文，不要改写）。

**B. 判据是什么，事前写还是事后找的**
- 明确 PASS 条件（例：arm4-7 每臂 audit 中 `plugin.ready` 次数 == 该臂 smoke case 数 且 deny 命中率 > 0；arm8 audit 文件数 == 0）。
- 若判据是事后补的，**直接写"判据事后补"**，不许伪装成预注册。

**C. 负例对照做了没有（没负例 = 这次验证本身无效）**
- 故意让 policy 失效（去掉 `CLINE_REQUIRED_PLUGINS`，或把 policy 路径指向不存在的文件），同一 smoke test **必须 FAIL**。
- 给出 FAIL 的原始输出。若没做，写 `TODO(BLOCKED: 未做负例)` —— 并说明"验证有效性未自证"。

**D. 覆盖面（逐臂，不接受抽样代表）**
- 10 个臂逐行列：宣称有无 policy / smoke 中 `plugin.ready` 次数 / deny 次数 / allow 次数 / 判定。
- 🎯 不接受"抽查 arm4 一个 case 就代表 arm4-7 四臂通过"。

**E. 时点（这条决定 10×100 的数据能不能用）**
- smoke test 的 PASS 时间 vs `10×100 doubao-pro predict` 的起跑时间。
- predict 是否存在**早于 smoke PASS** 起跑的 case？若有，列出 arm 与 case 数量，并说明处置（这些 case 作废重跑 / 或全部重跑）。

**F. 一句话结论（只许二选一）**
- ①「有 smoke test，证据见 A-F 落盘路径：…，结论：修复已被验证」；或
- ②「目前只有加载级观测，**尚不构成验证**，缺 A/C/D/E，需补」。
- 🚫 不许出现"应该没问题""基本确认""逻辑上肯定生效"。

**落盘**：A-F 的全部原始输出贴进 `run/harness/policy_fix_smoketest_evidence.md`（机器证据，不进 `reports/`），并把同一内容摘要进人读 `reports/report_harness_policy_config_rca_zh.html`。

#### Q1 根因（追到引入点，不要只复述现象）
- 本文件旧令已写两处嫌疑：① `run_zhulong_policy()` 只设 `CLINE_AGENT_POLICY_PATH`、**缺 `CLINE_REQUIRED_PLUGINS=agent-policy-engine`** ⇒ arm4-7 的 policy 引擎从未加载；② arm8 误设 `CLINE_AGENT_POLICY_PATH`，且该 cline 二进制已内置 policy 引擎 ⇒ **本该无 policy 的对照臂实际带 policy**。
- 必须补齐三件：
  1. 这两处**各自由哪个 commit / 哪一行引入**：`git log -S "CLINE_AGENT_POLICY_PATH" --oneline` + `git blame`，给出 sha + 文件 + 行号；
  2. **为什么历次验证没拦住**：此前判定"policy 已开"用的是哪条判据？是否只查了 env 存在（或写盘 policy 文件存在），而**没有查 `plugin.ready`**？把这个"假验证"本身也写进报告；
  3. **影响面全表**：arm 号 → 报告里宣称的配置 → 实际生效配置（逐臂 10 行，含 arm9）。

#### Q2 修复（可核验的改动点）
- 文件 + 函数 + 行号 + commit sha。
- `CLINE_REQUIRED_PLUGINS=agent-policy-engine` 是否已进 **arm4-7 的每一条启动路径**：`run_single.py` / `run_verified_full.py` / `run_qiming_predict.py` / `launch_doubao_10x100.sh` / `night_mode_switch.sh` / `eval_doubao_10x100.sh` —— **逐个点名核**（"只在其中一处加"= 未修完）。
- arm8 的 policy env 是否**彻底移除**（含 wrapper 脚本、plugin 默认值兜底路径）。

#### Q3 验证（最容易糊弄，按下面判据做，不做"单 case 抽样"）
- **覆盖率判据**：arm4-7 每个臂给出 `policy_audit.ndjson` 统计 = case 数 / `plugin.ready` 出现次数 / `run_approved_command` 被 **deny** 次数 / 被 allow 次数。🎯 **每臂 `plugin.ready` 次数 ≥ 该臂已完成 case 数**（"有 1 条就算通过"**不算验证**）。
- **反证**：arm8 同口径统计 = 无 audit 文件，且其 `run_approved_command` 不被 deny（贴 1 条 allow 样本）。
- **负例自检**：故意把 policy 路径写错的臂，preflight 必须 **abort**（证明这套验证不是"永真"）。
- 复现命令原文贴进报告（含路径与过滤条件）。

#### Q4 历史数据处置（用户真正关心的：这个低级 bug 污染了哪些已发结论）
- **本线待自证的关键时序**：`run/harness/reports/ablation_9way_200_run3_summary.json` 的 `generated = 2026-12-10 09:53`；而本文件旧令的 Step1「kill 所有在跑任务」发生在 12-10 **16:35 之后**（MEMORY wake1193 16:35 时 9×200 / Qiming 仍在跑）⇒ **run3 数据早于本次修复**。
- 请据此明确判定并落盘：
  - **作废清单**：至少覆盖 ①「Policy 引擎稳定提升 Pass@1 约 +5pp」②「policy 四对配对全显著（arm0vs4 / arm1vs5 / arm2vs6 / arm3vs7）」③「arm6 63.0% 显著优于 arm8 42.5%」这三条；凡基于 arm4-7/arm8 标签推出的 policy 结论一律作废。
  - **仍可保留清单**（修正标签后仍成立的）：需逐条说明理由（例：harness 形态差异、compaction/thinking 效应须在"同 policy 状态"下重算后才可引用）。
  - **报告处置**：`reports/report_harness_9way_200_run3_zh.html`、`reports/report_harness_9way_ablation_100_2run_zh.html` 顶部**加 INVALID / 待重跑水印**（🚫 不删原文、不删数据），MEMORY 记一行「policy 标签口径作废」。
- 重跑需求：10×100 doubao predict 完成后，**deepseek-v4-flash 的 9 臂是否也需在修好的配置下补一轮**？给判定与 ETA（不允许"等用户批准"，直接按"论文/报告要用就以修好后数据为准"执行）。

#### Q5 护栏（防复发，必做）
- 起臂前 preflight 自动断言（建议落 `run/harness/preflight_policy_check.sh`）：
  - 宣称带 policy 的臂：起跑后 **N 个 case 内必须见到 `plugin.ready`**，否则**立即 abort 该臂并报 infra**；
  - 宣称无 policy 的臂：一旦出现 audit 文件即 abort。
- 把该断言接进 `launch_*.sh` / `eval_doubao_10x100.sh`，并在报告里给出"接在哪一行、失败示例输出"。

#### 交付物
- 人读：`reports/report_harness_policy_config_rca_zh.html`（遵守本文件 §3 报告约定：只放人读 HTML，0 外链 / 0 CDN；机器产物不进 `reports/`）。
- 机器证据：逐臂 audit 统计 JSON → `run/harness/`（🚫 不进 `reports/`）。
- `MEMORY_HARNESS.md` 顶部一行心跳 + 一行「历史 policy 口径作废」记录。

#### 防伪 / 防误伤
- 🚫 不许把「env 里能看到 `CLINE_AGENT_POLICY_PATH`」当作"policy 已生效"的证据；**唯一证据 = `plugin.ready` + deny 计数**。
- 🚫 不许用单个 case 的 audit 代表整臂；🚫 不许只贴一行 `plugin.ready` 就宣称"全臂验证通过"。
- 🚫 不删旧 prediction / 旧报告；作废只加**水印 + MEMORY 记录**。
- 🚫 三问任一取不到证据 ⇒ 写 `TODO(BLOCKED: 具体原因)`，**不许估、不许猜、不许"应该没问题"**。
- ✅ 负结果照写：若历史数据全废，就写「全部作废、以修好后重跑为准」，不粉饰、不折中。

---

### 🔴 用户令（2026-12-10 · 已执行）· **停手头工作 → 修复 policy 引擎配置 → 用 doubao-seed-2.0-pro-cloud 重跑 10×100**

> **用户原话**：「1. 安排 harness 停掉手头工作。2. 修复低级且严重的 policy 引擎配置问题，充分测试和验证。3. 用 doubao-seed-2.0-pro-cloud 这个 apikey 重跑 10x100 评测（要求带评分+tok）。」

**WAITING: 0（立即执行；三步硬顺序，不许抢跑）**

#### 第 1 步：停掉手头工作
1. kill 所有在跑的 predict / eval / qiming / watcher 进程（9×200、9×100、Qiming 等旧任务全部停）。
2. 旧 predict / eval 目录**只读保留，🚫 不删任何已有 prediction 文件**。

#### 第 2 步：修复 policy 引擎配置（充分测试 + 验证）
- **根因**：policy 引擎是 plugin，加载开关 = `CLINE_REQUIRED_PLUGINS=agent-policy-engine`；`CLINE_AGENT_POLICY_PATH` 只告诉 plugin「policy 文件在哪」，本身**不触发** plugin 加载。
- **arm4-7（zhulong-policy，本应开 policy）**：`run_zhulong_policy()` 只设 `CLINE_AGENT_POLICY_PATH`、缺 `CLINE_REQUIRED_PLUGINS` ⇒ policy 引擎从未加载 ⇒ 实际无 policy。修复：补 `CLINE_REQUIRED_PLUGINS=agent-policy-engine`。
- **arm8（cline-patched，本应无 policy 对照）**：Fix #3 误设 `CLINE_AGENT_POLICY_PATH` 且当天 cline 二进制集成了 policy 引擎 ⇒ 实际有 policy。修复：移除 arm8 的 policy env。
- **验证判据（必做）**：修复后 arm4-7 每个 case 的 `/tmp/zhulong_policy_*/policy_audit.ndjson` 有 `plugin.ready` + `run_commands` 被 deny；arm8 无 audit、`run_commands` 不被 deny。

#### 第 3 步：用 doubao-seed-2.0-pro-cloud 重跑 10×100（评分 + token）
- 模型 `doubao-seed-2.0-pro-cloud`，key 已 `cline auth` 配置到 `~/.cline/data/settings/providers.json`（🚫 不入库 / 不写明文）。
- 10 臂同清单、分母=100，唯一自变量 = harness（arm0-8 + arm9）。
- 每臂必带 n / resolved / Pass@1 / ERROR / ABSENT / 空patch(infra) / input·output·total token。
- 产出中文 HTML 报告，含 McNemar 配对检验（显著/不显著如实写）。

#### 并发策略（doubao key · 激进）
- **doubao 的 token 额度一向充裕（公司同事不爱用），且本项目需尽快出一版结果 ⇒ 并发从宽，不要因"省额度"而压低并发。**
- predict 建议 **workers=8 起步**，可依据 429 情况上调；🚫 不要沿用旧的「白天 1 臂 / 夜间 7 臂」分时段收敛策略。
- 唯一硬约束仍是 **429 检测常驻**：每轮查最近 5min 滑动窗口成功请求数，出现 429 风暴（≥4 臂同时 0 成功）才降并发，其余情况保持激进并行。
- token 预算：doubao 额度充裕，**不必按 80% 阈值提前停**；只在实际撞到 429/额度上限时才收敛。

#### 防伪 / 防误伤
- 🚫 不删已有 prediction；旧任务产物只读保留。
- 🚫 数字追到落盘文件；取不到标 TODO/BLOCKED，不估。
- 🚫 API Key 不入库 / 不写 MEMORY / 日志 / 报告。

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

