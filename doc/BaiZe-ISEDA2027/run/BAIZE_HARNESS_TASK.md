# BAIZE_HARNESS_TASK.md

### 🔴 用户令 · 2026-12-16 21:0x（**2nd re-land · 已被 auto-commit 删两次：20:55 `9abd933182`、22:33 `6c255f8ecc`**）· **TB 6×89 zhulong-none 是配置错误：应可用 cline 默认命令工具 `run_commands` → 排查并修复 TB 评测脚本 + 重跑**

> ⚠️ **本条 20:47 首发（`58bd67c314`），20:55:07 被 `harness auto-commit`（`9abd933182`）删 19 行；22:24 re-land（`8e0add1191`），22:33:42 又被 `harness auto-commit`（`6c255f8ecc`）删 21 行。** 根因 = **harness 的 auto-commit 用的是没有 pull 的旧工作副本**（且 20:11 后 harness/vision/posttrain 的 wake 循环都没再提交）。⇒ 读本条前先 `git fetch origin && git checkout origin/main -- doc/BaiZe-ISEDA2027/run/BAIZE_HARNESS_TASK.md MEMORY_HARNESS.md`；**auto-commit 脚本不许覆盖 `BAIZE_HARNESS_TASK.md`（修一下 auto-commit：commit 前 fetch+reset，或只 add MEMORY/daily）**。
>
> **用户原话**：「TB 6×89（doubao）结果不对 zhulong none 应该是policy不生效，可以使用cline默认的命令执行工具 run_commands，怎么会没有工具呢？可见是配置错误。要求harness去排查修复评测脚本。」
>
> **依据（你 12-15 的 RCA `manifests/tb_zhulong_none_rca_20261215.json` 已证）**：
> - **arm4 cline-patched**：`run_commands` 调 921 次正常 → **cline 默认命令执行工具就是 `run_commands`**；
> - **arm0/arm1（zhulong-none）**：`run_approved_command`×97/90 全被拒「unavailable tool」；可用工具仅 {read_files, search_codebase, editor, ask_question, spawn_agent, team_*}；你此前归因 = `eda_platform` fork 的 `ToolPresets.act` 设 `enableBash=false`（fork commit 04ab4771, 2026-11-06），命令工具只由 yolo 预设或 policy 插件提供。
> - **但这与臂定义不符**：**zhulong-none = 只让 policy 引擎不生效，其余应是 cline 默认工具集（含 `run_commands`）** —— 「没有命令工具」不是 none 臂应有形态，是 **TB 评测脚本/配置错误**。⇒ 当前 4.5%/5.6% 不能当结论。
>
> **要求（逐条做、用证据回话）**：
> 1. **重新排查 TB 评测链**：为什么 TB 的 zhulong-none 拿不到默认命令工具，而同容器的 arm4 cline-patched 能拿到 `run_commands`？逐项核：`terminalbench/agents/zhulong.py` 的 CLI 参数（`-c cwd --data-dir /tmp/zhulong_tb_data -P openai-compatible -m … --auto-approve true --compaction basic --thinking … --json …`）+ 只跑了 `auth` 写 provider，**是否缺 default data-dir 设置/全局状态**（对照 SWE-bench `run_single.py: run_zhulong` 的 data-dir seeding：globalState/settings/providers/models）；`eda_platform` fork 的 `ToolPresets.act`（enableBash=false）与 cline 官方默认的差异；harbor overlay 挂的是哪个 fork 版本；`--auto-approve true` 与工具审批的关系。
> 2. **修复（目标：zhulong-none 拿到 cline 默认工具集，含 `run_commands`）**：改 TB 评测脚本/适配器/预设（如 fork act 预设 `enableBash→true`，或让 TB 的 zhulong 走与 cline 相同的默认工具配置）。🚫 不能靠 `--yolo` 改语义糊弄；🚫 不能把 policy 插件工具 `run_approved_command` 当成 none 臂的替代——none 臂本来就**不该**带 policy 插件。
> 3. **先 canary 验证再重跑**：修复后先跑 1 个 TB 任务，确认 trace 里 **`run_commands` 被实际调用且执行成功**（不是 unavailable tool）；再重跑 **TB 6×89 全 6 臂**（至少 none 臂 arm0/arm1 必须重跑），按双分母（pass/89 与 pass/(89−infra)）重出 `reports/report_terminalbench_6x89_1214_doubao_tb6x89_zh.html`。
> 4. **影响与隔离**：SWE-bench 1213/1214 的 none 臂（arm0/arm1）也是同 bug 得出的（58%/62.8% editor-only）→ 同样标「待重跑」，修后重跑。⚠️ 若改 fork 会污染正在跑的 1213 resume：在隔离副本/分支（或 TB 专用 overlay）里改，现跑臂照旧收口后再翻；**别动正在写的 run_tag 目录**。
> 5. **记录**：改了哪些文件（路径+commit+开关）、canary 证据（trace 里 `run_commands` 行）、6 臂重跑进度与新旧数字对比、报告更新 → 写进 `MEMORY_HARNESS.md` 顶部 + `daily-memories-harness/2026-12-16.md`。

---


> ## 🔴 用户令 · 2026-12-16 08:2x — **本机 ops 中继：若不在 → 拉起来**（详见 `MEMORY_HARNESS.md` 顶部）
> 做法见 `MEMORY_HARNESS.md` 顶部一行 · **WAITING: 0**

### 🔴 运维指令（2026-12-15 · **最新·最高优先**）· **TB 2.1 `zhulong-none` 4.5%/5.6% 低分可疑 → 必须先 RCA 确认是否真能力失败**

> 来源：用户质疑「TB 6×89 的 zhulong-none 分数太低不正常，failure 是否确定是能力不足而非 infra/429？」运维已做初步核查（下方），**结论 = 不能认定是能力失败**，要求 harness 逐题排查确认。

**一、已核实的部分（不要再重复这些）**
1. **429 可排除**：TB 6×89 的 92 个 infra 异常 = `AgentTimeoutError(900s)=51` + `VerifierTimeoutError=21` + `RuntimeError=20`（arm0-5 分布 19/18/8/11/16/20），**无任何 429/quota/rate-limit**；TB 用 doubao key，`adaptive current=3 clean, 429total=0`。429 风暴在 1213 组 deepseek 与其他 SWE-bench 组，与 TB 无关。
2. **`cap_fail` 的判据很弱**（`count_tb_progress.py`）：`exception_info is None` 且 `verifier_result.reward == 0.0`。它只证明「判分 0 分且未抛异常」，**不能证明「模型能力不行」** —— agent 没干有效活 / CLI 静默失败 / auth 未生效 / 工具没调起 都会落在 cap_fail。
3. **跨 benchmark 对照显示异常**（同一 6 臂、同一模型 doubao-seed-2.0-pro-cloud）：
   - SWE-bench Verified 500（`reports/ablation_6way_doubao_pro_500_1211_doubao6x500_summary.json`）：`zhulong-none-low` **58.0%**、`zhulong-none-medium` **62.8%**，与 `zhulong-policy`（61.0% / 63.4%）、`cline-patched` 65.2% 基本同档。
   - TB 2.1 89（`reports/report_terminalbench_6x89_1214_doubao_tb6x89_zh.html`）：`none-low` **4.5%**、`none-medium` **5.6%**，policy 19.1% / 23.6%，cline-patched 25.8%，qiming 25.8%。none 掉 53–57pp（其余臂掉 21–42pp）。
   - McNemar：`none-low vs policy-low b=14 c=1 p=0.0010`；`none-medium vs policy-medium b=16 c=0 p<0.0001`（policy 对、none 错 14–16 题，反向 0–1 题）。
   - 注意 `policy` 臂（`zhulong_policy.py`）= agent-policy-engine **fail-closed 限制插件**（tool 白名单 + 仅允许 WORKDIR 下 `.sh` 的 bash-runner），**是加限制不是加能力** —— 受限臂反而高 4–5 倍，方向上更像 none 臂在 TB 容器里被某个配置/环境差异绊住。
4. **报告口径问题**：`eval_terminalbench_6x89.sh` 里 `exc` 仍写入 `matrix=0`、分母固定 89 ⇒ 报告写的 4.5%/5.6% 是 `4/89`、`5/89`（含 infra），但 tldr 文案写「infra 单列不计入 Pass@1」，**文案与实现不一致**。按非 infra 分母：4/70=5.7%、5/71=7.0%、17/81=21.0%、21/78=26.9%、23/73=31.5%、23/69=33.3%。

**二、要求 harness 排查（逐题、拿证据，不要猜）**
1. **抽查 arm0/arm1 的 cap_fail（arm0=66 / arm1=66）**：逐题读 `result.json` + trial log / agent stdout+stderr（`terminalbench/jobs_arm*_1214_doubao_tb6x89/<full_round>/<task>/`），统计「有 `run_result` 事件 / 有 tool calls / stdout 为空 / 无模型调用 / auth 或 CLI 报错」的分布。若成批出现「0 工具调用 / 静默失败 / rc=0 无动作」⇒ 判 **harness 问题**（修后重跑），不得计入能力。
2. **同题对照**：取 McNemar 里「none 错、policy 对」的那 14–16 题，对比两侧 agent log（tool 调用数、耗时、token、报错、是否真在容器里执行过命令）。
3. **查 `verifier_result is None` 的题**：eval 脚本把它们记 0 但不入异常表（`count_tb_progress.py` 归 infra）；确认这部分是不是被错记成 cap_fail。
4. **对照 TB 适配器 vs SWE-bench 两条 none 路径的差异**（看到的风险点，需逐条验证）：
   - SWE-bench `run_single.py: run_zhulong` 会 `_seed_cline_data_dir(data_dir)` 并重写 `globalState.json` / `settings/providers.json` / `settings/models.json` 指向 per-arm gw_proxy（持久 data_dir 已有 settings）；
   - TB `terminalbench/agents/zhulong.py` 用容器内 **`/tmp/zhulong_tb_data` 全新 data-dir**，只跑一次 `zhulong auth -p openai-compatible -k … -m … -b <per-arm gw_proxy>`，之后直接 `bun run … --data-dir …`，**无播种、无 settings 校验**；
   - policy 臂额外设 `CLINE_DIR=/opt/cline_policy_home` + `CLINE_REQUIRED_PLUGINS=agent-policy-engine` + `CLINE_AGENT_POLICY_PATH`（`zhulong_policy.py` L131-135）—— 该挂载目录除插件外是否还带 settings/skills/配置 = 潜在混淆变量；
   - 需查：`zhulong auth` 写的配置是否被 CLI 实际读到（provider 名 `openai-compatible` 与 providers.json 是否一致）；`/tmp/zhulong_tb_data` 是否跨 trial 隔离/可写；`--thinking low/medium` 是否真生效。
5. **修 `eval_terminalbench_6x89.sh` 口径**：同时输出 `pass/89` 与 `pass/(89−infra)`，文案与实现对齐；重出报告。
6. **定 92 道 `AgentTimeoutError(900s)` 的超时口径**（能力 vs infra）—— 在 RCA 结论里一并给出。
7. **回写**：排查结论（修/不修、改了什么、是否重跑）写进 `daily-memories-harness/<date>.md` + `MEMORY_HARNESS.md` 心跳。

**三、判据与处置**
- 结论必须带**逐题证据**（日志路径 / 命令输出 / 统计数字），不能只给推断；
- **RCA 结论出来前**，报告里 `zhulong-none-low` / `zhulong-none-medium` 的 TB 数字标 **`suspect / pending RCA`**，**不得**用于「有/无 policy 的消融结论」或「模型能力」结论；
- 若查实为 harness 问题 ⇒ 修复后重跑再出数；若查实确为（对比 policy 臂同一题的 agent 行为）能力差异 ⇒ 在报告里写明判定依据。

**WAITING: 0（立即执行——先做本 RCA，再继续 1213/4 组常规巡检）**。

---

### 🔴 用户令（2026-12-15 · **最新**）· **deepseek-v4-pro 换新 key，恢复 1213 组**

> **用户原话**：「key 不对的话应该修改：... -k 02_...e13f4f37-836a-48a5-b149-044c8aa0785e ... -m deepseek-v4-pro-cloud」

**情况说明（运维已定位 + 已修）**：
1. 之前 1213 组的 deepseek-v4-pro 用错了 key（`...3dd97aea...`，那是 doubao 的 key，被 `cline auth` 覆盖到 deepseek 条目上），导致空 body 403、卡了 >20h。
2. **已修正**：
   - `~/.cline/data/settings/providers.json` 里 deepseek 的 apiKey 已改为 `...e13f4f37-836a-48a5-b149-044c8aa0785e`（实测 HTTP 200，模型 `deepseek-v4-pro-260813`）。
   - `~/.cline/data/settings/model_keys.json` 已新增 `deepseek-v4-pro-cloud` 条目（同 key）。

**要求 harness**：
1. 确认 deepseek-v4-pro 新 key 已生效（`python3 -c` 读 model_keys.json / providers.json 核对，再 curl 探 HTTP 200）。
2. **恢复 1213 组**：arm0-4 之前因 quota 403 已退出、剩 ~70-90 题（arm5 qiming 已收口 500）。用新 key 重跑这些 pending 题（checkpoint resume 补跑，不重跑已完成的）。
3. 1213 组用新 key 后，429 自适应回退重新按 run_tag=1213 的状态跑（之前 current 停在 1，换 key 后可适当恢复）。
4. 完成后照常 eval → gen_report（4 部分精简 + 有效口径）。

**WAITING: 0（立即执行）**。先验证新 key 200，再补跑 1213 pending，其余 5 组（TB/qwen/kimi/glm/flash）不受影响继续。

---

### 🔴 用户令（2026-12-14 · **次新**）· **修复 TB 组完成数计数 bug（141 是虚高，实际只有 27 task）**

> **用户原话**：「把发现的问题传达给 harness，请他想办法解决」

**问题描述（运维已定位）**：
1. TB doubao 6×89 的「有效数」报了 arm2=141，但 TB 全量只有 89 题——明显虚高。
2. **根因（三层）**：
   - TB 每个 arm 有 **3 个 job 目录**（canary 第 1 轮 11-40、canary 第 2 轮 12-07、全量 13-44），计数时把 3 轮的产物**重复叠加**了。
   - 每个 task 目录里还有多个 json（`result.json`/`log.json`/`config.json` 等），被当成 case 数。
   - 全量那轮（13-44）arm2 实际只跑了 **27 个 task**（89 还没跑完）。

**要求（harness 想办法解决，自主定实现，但要满足判据）**：
1. **TB 完成数 = 去重后的 task id 数**（即 `*__*` 目录数，按 task name 去重），不是 `jobs_arm*/*/*.json` 文件数。
2. **跨轮去重**：canary 的 2 轮（11-40、12-07）和全量轮（13-44）里同一个 task 只算 1 次。判断「有效」的标准 = 该 task 在全量轮（最新 job 目录）里有 `result.json` 且 reward 通过（非 infra）。
3. 这与「有效口径」指令（只报非 infra 空 patch 的有效数）对齐：TB 的「有效数」也应该是「去重后的、通过判分的 task 数」，上限恒为 89，🚫 不许超过 89。
4. 顺带检查 SWE-bench 各组是否也有同类「跨轮/多文件重复计数」问题，若有同样修正（去重键 = arm × case_id）。

**判据（做完自查）**：任何一组的「有效完成数」**绝不能超过该组总题数**（SWE-bench=500、TB=89）。超过即计数 bug，必须修。

**WAITING: 0（立即执行）**。

---

### 🔴 用户令（2026-12-14 · **次新**）· **汇报完成 Case 数口径：只报「有效」Case（已完成且非 infra 空 patch）**

> **用户原话**：「以后汇报各评测完成 Case 数时，只报已完成、且明确非 infra 导致空 patch 的 Case 数吧」

**要求（常驻口径，所有评测汇报适用）**：

1. **汇报各臂/各组的完成 Case 数时，只报「有效完成数」** = 该 case 已产出**非空 patch**，且**不是 infra 导致的空 patch**（即排除了 429/quota 污染、超时、网络/沙箱故障导致的空 patch）。

2. **🚫 不再把「total 文件数」当完成数汇报**——之前 `total/real` 里 total 会混入 429 污染的伪 patch（文件存在但 patch 是空壳），容易虚高。汇报口径统一为 real（= 非空 patch 且非 infra）。

3. **判定标准**：
   - `model_patch` 非空 ⇒ 有效
   - `model_patch` 为空 且 `total_tokens>0` ⇒ **能力失败**（模型真没解出，算完成但不是有效）
   - `model_patch` 为空 且 `total_tokens=0`（或 `_rate_limited`/`_quota_blocked` 标记）⇒ **infra 失败**（不算有效，需重跑）

4. **MEMORY 心跳 / 进度快照 / 报告**里的完成数，一律用「有效完成数」，若要同时给 total 供调试，必须明确标注「其中有效 X / 能力失败 Y / infra Z」，不能让 total 单独冒充进度。

5. 这条与「429 自适应回退」机制配套：infra 空 patch 会进重跑队列，最终收口时有效数应趋近总题数（500/89）。

**WAITING: 0（立即执行）**。从下一轮心跳起生效。

---

### 🔴 用户令（2026-12-14 · **次新**）· **SWE-bench 其余 4 组正式放行（不要停在等确认）**

> **用户原话**：「SWE-bench 其余4组放行」

**要求（明确放行，🚫 不要再停在"等用户拍板"，直接放）**：
1. **qwen3.8-27b / kimi-k2.6-cloud / glm-5.2 / deepseek-v4-flash 这 4 组 SWE-bench 6×500 立即启动**，端口段 + run_tag 按 `experiment_registry.json`（9110-9115 / 9120-9125 / 9130-9135 / 9140-9145）。
2. 每组先 canary（1 题）验 gw_proxy 路由 + 模型身份核验，通过后**直接放 500 全量**，不再等用户逐组确认。
3. 429 自适应回退每组独立启用（per-run_tag 状态，已落地）。
4. 每组启动后在 MEMORY 记一行（run_tag / 端口段 / 起始并发 / canary 结果 / 放量时间）。
5. 与 TB 89 全量、deepseek-v4-pro(1213) 并行跑，端口段已隔离互不冲突。

**WAITING: 0（立即执行，本轮就启动，别拖到"下轮再说"）**。

---

### 🔴 用户令（2026-12-14 · **次新**）· **放 TB 89 全量 + 启动 SWE-bench 其余 4 组**

> **用户原话**：「1. 放 TB 89 全量。2. SWE-bench 其它几个模型实验呢？」

**要求**：

**1. TerminalBench 6×89 放全量**：
- canary 已干净，**立即放 89 题全量**（run_tag `1214_doubao_tb6x89`，端口 9150-9155，模型 doubao-seed-2.0-pro-cloud）。
- 用 `launch_terminalbench_6x89_any_model.sh` 放全量，eval 收口后出中文 HTML 报告（复用精简模板：核心结论 + 主表 + 归档）。

**2. SWE-bench 其余 4 组立即启动**（之前因等分批拍板 + TB 阻塞一直未启）：
- 用通用脚本 `launch_swebench_6x500_any_model.sh` 逐组启动，端口段 + run_tag 按 `experiment_registry.json`：
  | 模型 | 端口段 | run_tag |
  |:--|:--|:--|
  | qwen3.8-27b | 9110-9115 | 1214_qwen3827b6x500 |
  | kimi-k2.6-cloud | 9120-9125 | 1214_kimik266x500 |
  | glm-5.2 | 9130-9135 | 1214_glm526x500 |
  | deepseek-v4-flash | 9140-9145 | 1214_deepseekv4flash6x500 |
- 每组先 canary（1 题）验证 gw_proxy 路由 + 模型身份核验（model id 正确），通过后放 500 全量。
- **429 自适应回退**（已落地的机制）每组独立启用：按 run_tag 分状态，429 降并发/暂停、clean 爬坡找饱和点、infra 空 patch 标记重跑。

**3. 并发 / 资源**：
- 内存充裕（单组 ~6GB，全开 ~30GB，可用 437GB），**可并行启动，不必分批**。
- 端口段已隔离（9110-9155 各 6 端口），互不冲突。
- 当前 deepseek-v4-pro（1213，9100-9105）仍在跑，不要停、不要占它端口。

**4. 顺序建议**：TB 89 全量先放（canary 已过，最快收口），然后 4 组 SWE-bench 依次 canary + 放量。qwen/kimi/glm 是全新 key 无历史 429 包袱，可先启；deepseek-v4-flash 历史 429 最重，放最后或单独观察。

**WAITING: 0（立即执行）**。每启动一组，在 MEMORY 记一行（run_tag / 端口段 / 起始并发 / canary 结果 / 放量时间），供巡检。

---

### 🔴 用户令（2026-12-14 · **次新**）· **报告精简规范：消融报告只保留 4 部分，删除冗余表格**

> **用户原话**：「给 harness 明确指令」（针对 6way 报告表格被反复加回、覆盖的问题）

**要求（常驻，适用于所有 SWE-bench 消融报告，含 6way/10way 及后续任意模型复跑）**：

1. **消融报告（如 `report_harness_*way_*.html`）只保留以下 4 部分，其余表格一律删除：**
   - ① 标题 + meta 摘要行（生成时间/模型/run_tag/N/清单 sha256/臂构成）
   - ② Policy 配置动态校验（防再犯机制①，单行 selfcheck，非表格）
   - ③ 核心结论（每条同时给出评分差 + token 用量对比，如「medium 评分低 3.6pp、token 增 73.1%」）
   - ④ 主表（各臂 Pass@1 + Token 成本）+ 归档信息

2. **🚫 必须删除的冗余表格/章节**（这些信息仍保留在 summary JSON 里，不丢失，只是不进人读 HTML）：
   - 模型身份核验表
   - McNemar 配对检验（关键对比）表
   - McNemar 全量两两对比表
   - 空 patch 扫描表
   - 口径风险披露
   - eval 超时单列表
   - 429 / quota-blocked 单列表
   - Token 去重自检表

3. **核心结论措辞规范**：每条结论必须同时写「评分差（pp）+ token 用量差（省/增 %）」，不能只给评分或只给 token。token 更少说「省 X%」，更多说「增 X%」，不说「差」。

4. **🚫 不要再把这套完整表格加回报告**。之前 `gen_report_6way_doubao_pro_500.py` 的简化改动被 harness 的 commit `499730f0e3` 覆盖回滚了，导致表格又出现。以后**报告脚本只做数据口径修正（如 qiming pred_dir 路径修复），不做「恢复冗余表格」这类反向改动**；若你认为某个被删表格是必要的，先在 MEMORY 记一行理由，不要直接加回。

5. **适用范围**：本条是常驻规范，后续 deepseek/glm/kimi/qwen/TerminalBench 的报告生成脚本一律遵循（脚本可复用 `gen_report_6way_doubao_pro_500.py` 的精简模板）。

**WAITING: 0（立即执行）**。本轮先把 `gen_report_6way_doubao_pro_500.py` 与 `gen_report_10way_doubao_pro_100.py` 都对齐到上面 4 部分精简结构，并 commit+push（用 `git add -- <明确路径>`，只加本线文件）。

---

> 📦 用户令（2026-12-14 · TerminalBench 三阻塞已拍板：TB=89 题 / 6 臂同构 / 立即写脚本）· ✅ 已交付（TB 全量已收口并出报告）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-15」节（原文未改）

---

### 🔴 用户令（2026-12-14 · **次新**）· **设计并落地 429 自适应回退机制：降到最优并发、标记 infra 空 patch 重跑**

> **用户原话**（三段合并）：
> 1. 「在白天所有的 key 都可能 429，这就需要 harness 设计一个回退机制：遇到 429 就降低并发甚至暂停一段时间，并且标记这个 case 是 infra 导致的空 patch 需要重跑。」
> 2. 「同时，如果 429 一段时间不出现，就加大并发，直到找到一个最后的并发配置。」
> 3. 「直到找到一个最优（而非最后）的并发配置。总归目标是这组实验尽快成功完结。」

**需求（硬性）**：

**A. 429 回退（降 + 暂停）**：
1. 遇到 429 ⇒ **立即降并发**（减半，最低 1）；若降完仍持续 429，**暂停一段时间**（如 5-10 分钟冷却，期间不升、甚至降到 0 等重试）。
2. 回退要**按模型组独立**——不同模型 key 的 429 是独立的（deepseek 系列最重、doubao 最轻），不能用一个全局状态互相污染。每组（run_tag）一个独立的并发状态文件。

**B. 标记 infra 空 patch 需重跑**：
3. 429 / quota 导致的空 patch，必须标记为 `infra`（非能力），并进**重跑队列**。现有 `_rate_limited` / `_quota_blocked` 标记 + `scan_empty_patches` 已有雏形，但要确保：429 命中的 case 在报告里单列为 infra、且被重跑，🚫 不当成能力失败。

**C. 429 消失 → 加大并发，直到找到【最优】并发**：
4. 连续一段时间无 429（clean 窗口）⇒ **逐步 +1 爬坡**。
5. **「最优」而非「最后」**：不能简单地在「429 就降、不 429 就升」之间震荡停在某个值。要有**主动探测**：稳定在当前并发一段时间后，试探 +1；若 clean 则保持并继续爬，若立刻 429 则**回落并把这个点记为「本时段饱和点」**，锁住不再盲目试探，直到时段/条件变化。目标是找到「再加就 429、减了浪费吞吐」的临界稳定点。
6. 时段自适应：白天（工作时段）key 被同事抢、429 多，上限要保守；夜间/周末可激进。沿用 `adaptive_concurrency.py` 的 work/off 时段框架，但要把「全局单状态」改成「按 run_tag 分状态」。

**D. 目标**：每组实验**尽快成功完结**——不是"省 token"，是"吞吐最大且不翻车"。判据：一组 500 题在最优并发下的墙钟时间最短，且 infra 空 patch（429 污染）占比可控、能全部重跑补齐。

**E. 防伪 / 防误伤**：
- 🚫 不把 429 污染的空 patch 当能力失败写进 Pass@1 结论；必须 infra 单列 + 重跑。
- 🚫 状态文件、429 计数、并发调整历史都要落盘（manifests/ 或 NFS），可追溯，不许"凭感觉"调并发。
- ✅ 允许实现方式自主（爬山探测 / 二分 / 探针），但要能证明「找到的是最优，不是震荡后的偶然值」——即给出「在当前并发下 clean 持续 X 分钟、+1 立刻 429、-1 浪费」的观测记录。

**WAITING: 0（立即执行）**。先设计策略（写进 MEMORY），再改脚本落地，用当前 deepseek-v4-pro 组（1213 正在跑、429 最重）作为验证对象。

---

### 🔴 用户令（2026-12-14 · **次新**）· **并发多组评测框架（已搭好，harness 按注册表看护/启动）**

> **用户原话**：「好的 搭建并发多组评测框架」

**框架已由运维搭好，harness 按以下机制使用（不要另起炉灶）**：

**1. key 存储（已就绪）**：
- `~/.cline/data/settings/model_keys.json`（非 repo，权限 600），含 5 个模型的 key + upstream：
  doubao-seed-2.0-pro-cloud / deepseek-v4-flash / glm-5.2 / kimi-k2.6-cloud / qwen3.8-27b。
- 🚫 key 绝不入 git / 任务书 / MEMORY / 报告。launch 脚本自动从这里按模型名读 key。

**2. 通用 launch 脚本（已就绪）**：
- `run/harness/launch_swebench_6x500_any_model.sh <MODEL> [PORT_BASE] [RUN_TAG]`
- 一套脚本跑「任意模型 × SWE-bench 500 × 6 臂」，参数化端口段 + run_tag + trace 隔离。
- 子命令：`status` / `stop` / `preflight`（后接 PORT_BASE RUN_TAG）。
- 6 臂配置固定：arm0/1 zhulong 无policy low/medium、arm2/3 zhulong-policy low/medium、arm4 cline-patched medium、arm5 qiming。

**3. 端口段规划（多组并发隔离，见 experiment_registry.json）**：
- 9100-9105：deepseek-v4-pro（1213 在跑，跑完释放）
- 9110-9115：qwen3.8-27b
- 9120-9125：kimi-k2.6-cloud
- 9130-9135：glm-5.2
- 9140-9145：deepseek-v4-flash（429 最严重，放最后/错峰）
- 9150-9155：doubao（TerminalBench 2.1）
- 注册表：`run/harness/experiment_registry.json`（单一事实源）。

**4. 待启动的 5 组实验（用户 2026-12-14 已给 key，全部验证 HTTP 200）**：
1. SWE-bench 6×500 + deepseek-v4-flash（端口 9140，run_tag 1214_deepseekv4flash6x500）
2. SWE-bench 6×500 + glm-5.2（端口 9130，1214_glm526x500）
3. SWE-bench 6×500 + kimi-k2.6-cloud（端口 9120，1214_kimik266x500）
4. SWE-bench 6×500 + qwen3.8-27b（端口 9110，1214_qwen3827b6x500）
5. TerminalBench2.1 6×82 + doubao-pro（端口 9150，1214_doubao_tb6x82）—— 评测集不同，需单独 launcher/eval 流程。

**5. 内存约束**：可用内存 441G 偏紧。不建议 5 组同时全开，分 2 批错峰（每批 2-3 组）。deepseek 系列 429 最重，放最后。

**harness 本轮动作**：
1. 先读 `experiment_registry.json` + `launch_swebench_6x500_any_model.sh`，确认理解框架。
2. 当前 deepseek-v4-pro（1213）仍在跑，**不要停它**（等它收口）。
3. TerminalBench 那组需要你先评估现有 `terminalbench/` 目录的评测流程，确认 6×82 怎么接（它不走 SWE-bench 的 run_verified_full.py）。
4. 给用户一个「分批启动建议」+ TerminalBench 组的启动方案，等用户拍板后再实际启动（本轮先不要擅自启动，避免内存/端口冲突）。

**WAITING: 0（立即执行）**。

---

### 🔴🔴 用户令（2026-12-13 · **次高优先 · 立即执行**）· **换模型复跑：SWE-bench Verified 6×500 → DeepSeek-V4-Pro-Cloud**

> **用户原话**：「harness：1.确保前一个实验的数据已经妥善保存。2.开启新实验，仍然是 SWE-bench Verified 6×500，但模型换成 DeepSeek-V4-Pro-Cloud.」

#### 一、先做数据保全核验（未通过不得启动新实验）

```bash
cd /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness
python3 verify_preserve_1211_doubao6x500.py --write
```

- 判据：输出 `VERDICT=PRESERVED`（缺项会逐条列出 predictions / eval json / summary / HTML / tar.gz / archive manifest / qiming sessions）
- 期望值（MEMORY wake1877 记录）：trace 包 `traces_1211_doubao6x500.tar.gz` ≈133.7MB、sha256 前缀 `f3a52662`；summary json ≈1.10MB；中文 HTML ≈19.7KB
- 缺项 ⇒ **就地补齐**（重跑 `archive_traces_by_runtag.py` / 重跑 `gen_report`），并保证 `run/harness/reports/preservation_1211_doubao6x500.json` 落地且 `verdict=PRESERVED`
- 🚫 **禁止删除/覆盖** `predictions_ablate_*_1211_doubao6x500`、`eval_ablate_*_1211_doubao6x500_*.json`、trace 包；新实验一律用新 `run_tag`
- MEMORY 记一行：「1211_doubao6x500 保全核验 PRESERVED + tar sha256」

#### 二、启动新实验（协议不变，唯一自变量 = 模型）

| 项 | 值 |
|:--|:--|
| 数据集 | SWE-bench Verified **500 题**（`swebench_verified_full/verified_500_ids.txt`） |
| 臂数 | **6 臂**（zhulong policy×thinking 4 + cline-patched + qiming），与 1211 轮完全一致 |
| 模型 | **`deepseek-v4-pro-cloud`**（唯一变量；网关 `http://agi-gateway.cxmt.com/cloud`） |
| run_tag | **`1213_deepseek6x500`**（日期令） |
| 新脚本 | `canary_deepseek_6x500.sh` / `launch_deepseek_6x500.sh` / `eval_deepseek_6x500.sh`（与 doubao 版逐字同构，仅模型/run_tag/key 读取不同） |

**2.0 key 就位（🚫 不入库）**
- 优先读 `~/.cline/data/settings/providers.json` 中 model=`deepseek-v4-pro-cloud`（或任一 `deepseek*`）provider 的 `apiKey`；没有则 `export DEEPSEEK_API_KEY=...`
- 三份脚本会自动读；读不到直接 ABORT。日志/报告/MEMORY 只允许出现「key 长度=N」，🚫 不写 key 明文

**2.1 canary（每臂 1 题，必须过；不过不得放量）**
```bash
bash canary_deepseek_6x500.sh
bash canary_deepseek_6x500.sh status
```
判据（缺一即停）：
1. 6 臂各产出 1 条 prediction（arm5 → `predictions_ablate_arm5_1213_deepseek6x500/`）
2. **身份核验**：arm0-4 的 trace/meta `modelInfo.id` == `deepseek-v4-pro-cloud`；arm5 meta model == `qiming-deepseek-v4-pro-cloud`
3. 🚫 任一臂回退到 doubao / glm / 其他 cloud model ⇒ **整批作废**，先修 providers.json / globalState / gw_proxy
4. policy 臂 audit 有 deny；无 policy 臂 audit=0（沿用旧 canary 判据）

**2.2 preflight + 全量起跑**
```bash
bash launch_deepseek_6x500.sh preflight
bash launch_deepseek_6x500.sh            # 6 臂 × 500
bash launch_deepseek_6x500.sh status
```
- 产物 `run/harness/reports/config_hash_1213_deepseek6x500.json`，其中 `model` 必须是 `deepseek-v4-pro-cloud`、`run_tag` 必须是 `1213_deepseek6x500`；不符视为未绑定，不得出分
- 429：六臂全 0 才可考虑放大并发；出现 429 先记录并观察，不得隐瞒

**2.3 eval + 报告**
```bash
bash eval_deepseek_6x500.sh
```
全 6 份 eval json 齐后自动生成（脚本已按 deepseek 口径参数化）：
- `run/reports/report_harness_6way_deepseek_v4_pro_500_1213_deepseek6x500_zh.html`
- `run/harness/reports/ablation_6way_deepseek_v4_pro_500_1213_deepseek6x500_summary.json`

报告必须沿用 §六 三段披露（分段并发 / eval 超时单列 / 429-quota 单列），并**新增「模型身份核验」节**：每臂抽 ≥3 条 trace 显示 `modelInfo.id=deepseek-v4-pro-cloud`。

#### 三、交付与纪律

- 收口时给：6 臂 Pass@1 / token、timeout 与 quota 单列、trace 归档路径 + sha256 + 大小、报告路径
- 与 1211 doubao 轮只作**跨模型对照**，🚫 不得说成同口径提升；负结果照写
- key 缺失 / 网关不通 / 持续 429 / 模型回退 ⇒ 记 `infra`（铁律2）+ `BLOCKED: <具体项>`，🚫 不伪造分数、🚫 私自降级成本地模型
- 旧实验目录全程只读；新实验全部落 `*_1213_deepseek6x500`

---

> 📦 用户令（2026-12-12 · 方案 A：把 arm2/3/4 的并发回收给 arm0/1/5）· ✅ 已交付 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-15」节（原文未改）

---

### 🔴 用户令（2026-12-11 · 次新）· **run_tag 以后必须带日期（如 1211_doubao6x500）**

> **用户原话**：「告诉 harness，以后 run_rag 带上日期，比如 1211_doubao6x500」

**要求**：
1. **run_tag 命名规范（常驻，后续所有评测）**：必须带日期前缀，格式 `MMDD_<实验名>`，例如 `1211_doubao6x500`（12月11日 + doubao6x500）。🚫 不再用无日期的 `doubao10x500` 这种裸名字。
2. **本次 6 臂重启的 run_tag 定为 `1211_doubao6x500`**（承接「10 臂→6 臂重启」令，把原建议的 `doubao6x500` 改为 `1211_doubao6x500`）。
3. 所有派生命名（predictions 目录 `predictions_ablate_<arm>_1211_doubao6x500`、trace 目录、归档 tar、报告文件名、eval JSON、config hash manifest 等）都要带上这个日期前缀，保持可回溯、不同日期的同名实验不冲突。

**WAITING: 0（立即执行）**。与「10 臂→6 臂重启」合并执行。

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
