# BAIZE_HARNESS_TASK.md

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

### 🔴 用户令（2026-12-14 · **次新**）· **TerminalBench 三阻塞已拍板，继续推进**

> **用户原话**（回应 harness 的 TB 三阻塞）：
> 1. 「terminal bench 2.1 的确是 89 个任务，是我记错了。」（即 82 → 89，n_cases=89）
> 2. 「6 臂跟前面 SWE-bench 保持一致。」（即 zhulong×4 + cline-patched + qiming，共 6 臂，与 6x500 消融同构）
> 3. 「没写就开始写嘛。」（TB launch/eval 脚本还没落地，直接写，别等）

**要求（更新 TB 方案）**：
1. **题量**：TerminalBench 2.1 = **89 个任务**（不是 82），n_cases=89。
2. **6 臂**：与 SWE-bench 6x500 完全一致 —— arm0/1 zhulong 无policy low/medium、arm2/3 zhulong-policy low/medium、arm4 cline-patched medium、arm5 qiming N/A。
3. **launch/eval 脚本**：立即写，不复用 SWE-bench 的 `run_verified_full.py`（那是 SWE-bench 专用）。TB 有自己的任务形态（task-name__随机后缀，数据在 `terminalbench/jobs_*/` + TB dataset 源 `/nas_train/app.e0031982/code/agent-arena/terminalbench`）。
4. **模型**：doubao-seed-2.0-pro-cloud（端口段 9150-9155，run_tag 1214_doubao_tb6x89）。
5. **框架沿用**：key 从 model_keys.json 读、trace 按 run_tag 隔离落 NFS、报告带归档信息节、429 自适应回退（承接上一条令）。
6. 更新 `experiment_registry.json` 里 TB 那组：n_cases 82→89、去掉 TODO、launcher 指向新的 TB 脚本。

**WAITING: 0（立即执行）**。写 TB launch/eval 脚本 → 更新 registry → 可先 canary（1 题）验证 TB 流程 → 报告可启动状态，等用户确认后放全量（或直接放，若 canary 干净）。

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

### 🔴🔴 用户令（2026-12-12 · **最高优先 · 已批准 · 立即执行**）· **把 arm2/3/4 的并发回收给 arm0/1/5（方案 A）**

> **用户原话**：「跟 harness 协商，既然 arm2/3/4 已经结束，又没有 429，可否扩大 arm0/1/5 并发数，把原属 arm2/3/4 的并发数适当分配给它们？」
> **随后确认**：「按方案 A 执行」→「通过任务书跟 harness agent 沟通协商，由 harness 执行」。

**批准参数（方案 A 定稿，不得自行调整数值）**

| arm | 当前剩余 | 原 workers | **新 workers（批准值）** |
|:--|--:|--:|--:|
| arm1（zhulong none medium · 最慢） | ~198 | 8 | **20** |
| arm0（zhulong none low） | ~125 | 8 | **14** |
| arm5（qiming） | ~28 | 3 | **6** |
| arm2/3/4 | 已收口（501/501/500） | — | 释放 24 名额 |

名义总并发：**48 → 约 69**。

---

#### 一、执行前必须先做的两件事（缺一不可）

**1. 确认 429 真的是 0（这是扩并发的前提，**不许**跳过）**
```bash
for i in 0 1 2 3 4 5; do
  echo "arm$i 429_lines=$(grep -c '429' /tmp/gw_proxy_arm${i}.log 2>/dev/null || echo 0)"
done
```
🚫 **不许**用 `grep '"429"' predictions_*.json` 判断 —— 成功请求不写 proxy 日志、只写 429；且 429 重试成功后在 predictions 里**看不到**（12-06 重试成功率 67.3%）。
⚠️ 前科：2026-12-06 报「0 429」实为查错日志（9090 而非 9100），真实首次 429 率 **8.7%**（详见 `daily-memories-harness/2026-12-08.md` §429 矛盾排查）。
**判据**：六臂 `429_lines` 全为 0 ⇒ 放行。任一臂 >0 ⇒ **先查清再决定**，并在心跳里如实记录。

**2. 记录重启前进度快照**
```bash
for i in 0 1 5; do
  echo "arm$i done=$(ls /nas_train/app.e0031982/harness_work/swebench_verified_full/predictions_ablate_${i}_1211_doubao6x500/*__*__*.json 2>/dev/null | wc -l)"
done
```

#### 二、技术约束（已核实本仓源码，**这些决定了为什么只能这么做**）

| # | 约束 | 证据 | 后果 |
|:--|:--|:--|:--|
| 1 | `--workers` 是**进程启动参数**，无法热改 | `run_verified_full.py` L647-648、L568 | 必须**重启进程** |
| 2 | 无 `--shard-id`（仅 qiming 脚本有） | 参数表 L647-676 | 不能简单分片 |
| 3 | **repo 锁是 `threading.Lock`（进程内）** | L69 `_repo_locks`、L553 | 🚫 **跨进程无效** |
| 4 | 同 repo 共用 workdir | L555 `WORKDIRS/harness/repo` | 🚫 **同臂起第二进程会撞 git checkout，产出脏 patch** |
| 5 | 有 checkpoint resume | L348-353 `is_predicted()` | ✅ **重启安全，已完成题不重跑** |
| 6 | `AdaptiveConcurrency(cap=workers)` | L547、L558-564 | ✅ 单进程内自动防 429 |

> 🚫 **明确禁止**：为了「加快」而对同一 arm 起第二个 predict 进程 —— 会因约束 3+4 破坏 git workdir，且错误不报出来。**唯一批准做法 = 单进程重启并放大 `--workers`。**

#### 三、执行（逐臂，**一次一臂**，每臂后观察 10 分钟再下一臂）

**顺序建议：arm5（剩 28，最快收口）→ arm0（剩 125）→ arm1（剩 198）** —— 先把快收口的处理掉，再动最慢的。

⚠️ **必须复用原 `PRED_SUBDIR / WORKDIR_TAG / EVAL_TAG / RUN_ID_PREFIX`**，否则 checkpoint resume 认不到已完成的题，会从头重跑。

🔴 **arm5 与 arm0/1 是两套不同机制，脚本不同，不许混用**（已核实）：
- arm0/arm1：`run_verified_full.py`，有 `--workers`，**单进程重启放大 workers**；
- **arm5：`run_qiming_predict.py`，🚫 没有 `--workers` 参数**（launch 里的「workers=3」只是日志文案）；它的并发靠 **`--shard-id/--num-shards` 起多进程**。
  ⇒ arm5 扩并发 = **起 2 个 `/ 3 个分片进程**（`--num-shards 3`，shard 0/1/2），每个 shard 独立跑一部分题。

```bash
set -u
# ⚠️ 路径必须与 launch_doubao_6x500.sh 一致：HERE = 脚本所在目录（run/harness），VF_DIR = $HERE/swebench_verified_full
#    不确定时：find / -name launch_doubao_6x500.sh 2>/dev/null —— 它所在目录就是 HERE
HERE=/nas_train/app.e0031982/harness_work/run/harness   # ← 若与实际不同，按上面的 find 结果修正
VF_DIR="$HERE/swebench_verified_full"
LOGDIR="$HERE/logs_doubao_pro"
RUN_TAG=1211_doubao6x500
IDS=$VF_DIR/verified_500_ids.txt
DOUBAO_MODEL=doubao-seed-2.0-pro-cloud
DOUBAO_KEY=$(python3 -c "
import json,os,pathlib
p=pathlib.Path(os.path.expanduser('~/.cline/data/settings/providers.json'))
d=json.loads(p.read_text())
for s in d.get('providers',d if isinstance(d,list) else []):
    if s.get('model')=='$DOUBAO_MODEL': print(s.get('apiKey','')); break
")
[ -n "$DOUBAO_KEY" ] || { echo "ERROR: doubao key not found"; exit 1; }
[ -f "$VF_DIR/run_verified_full.py" ] || { echo "ERROR: VF_DIR 不对，找不到 run_verified_full.py -> $VF_DIR"; exit 1; }
[ -f "$HERE/run_qiming_predict.py" ] || { echo "ERROR: HERE 不对，找不到 run_qiming_predict.py -> $HERE"; exit 1; }
mkdir -p "$LOGDIR"
export HARNESS_MODEL="$DOUBAO_MODEL"
export PATH="$HOME/.bun/bin:$PATH"
cd "$HERE"

### ---------- A. arm5（qiming）：改成分片并发 ----------
echo "=== BOOST arm5 (qiming) -> 3 shards ==="
export GW_PROXY_PORT=9105                             # arm5 固定 9105
export GW_USAGE_LOG=/tmp/gw_proxy_usage_arm5.jsonl
# 注意：arm5 的 kill 用 launch 脚本自己的 pattern（run_qiming_predict.*arm5_<tag>）
pkill -f "run_qiming_predict.*arm5_${RUN_TAG}" || true
sleep 5
export QIMING_HOME_ROOT="/nas_inference/app.e0031982/harness_traces/qiming_arm5_sessions_${RUN_TAG}"
for sh in 0 1 2; do
  nice -n 19 setsid python3 "$HERE/run_qiming_predict.py" \
    --ids-file "$IDS" \
    --out-dir "$VF_DIR/predictions_ablate_arm5_${RUN_TAG}" \
    --timeout 1800 \
    --shard-id "$sh" --num-shards 3 \
    --run-tag "$RUN_TAG" \
    > "$LOGDIR/boost_arm5_shard${sh}_$(date +%H%M).log" 2>&1 &
  echo "  arm5 shard$sh PID=$!"
done
sleep 600      # 观察 10min

### ---------- B. arm0 / arm1（zhulong）：单进程放大 workers ----------
boost_one() {   # $1=arm id  $2=new workers  $3=thinking(low|medium)
  id=$1; w=$2; th=$3
  echo "=== BOOST arm$id (zhulong) -> workers=$w thinking=$th ==="
  pkill -f "predictions_ablate_${id}_${RUN_TAG}" || true
  sleep 5
  export HARNESS_MODEL="$DOUBAO_MODEL"
  export ZHULONG_THINKING="$th"
  export CLINE_THINKING="$th"
  export GW_PROXY_PORT=$((9100 + id))
  export GW_USAGE_LOG="/tmp/gw_proxy_usage_arm${id}.jsonl"
  export PRED_SUBDIR="predictions_ablate_${id}_${RUN_TAG}"
  export WORKDIR_TAG="_ablate_${id}_${RUN_TAG}"
  export EVAL_TAG="ablate_${id}_${RUN_TAG}_"
  export RUN_ID_PREFIX="verified_full_ablate_${id}_${RUN_TAG}"
  setsid python3 "$VF_DIR/run_verified_full.py" predict \
    --harness zhulong --workers "$w" --ids-file "$IDS" \
    > "$LOGDIR/boost_arm${id}_$(date +%H%M).log" 2>&1 &
  echo "  PID=$! -> watch: tail -f $LOGDIR/boost_arm${id}_*.log"
}

boost_one 0 14 low      # arm0 = zhulong none low
sleep 600
boost_one 1 20 medium   # arm1 = zhulong none medium
```

#### 四、验收判据（每臂重启后 10 分钟内必须看到）

1. 日志出现 `resume: loaded N existing results`，且 **N ≈ 该臂已完成数** ⇒ 证明没有从头跑；
2. `grep -c 429 /tmp/gw_proxy_arm<id>.log` **仍为 0**；
3. 单题平均墙钟**未明显恶化**（若变慢 ⇒ 上游限流已开始，立即回滚）；
4. `done` 计数在增长（`progress_ablate_<id>_<tag>_<hn>.json`）。

#### 五、回滚（任一判据不过）

```bash
pkill -f "predictions_ablate_<id>_1211_doubao6x500"
# 用原 workers 重启（arm0/1 用 8，arm5 用 3），其余环境变量同上
```
checkpoint 会接着已完成的题继续，不会重跑。

#### 六、必须写进报告的口径风险（🚫 不许隐瞒）

| 项 | 影响 |
|:--|:--|
| **Pass@1（主指标）** | ✅ **不受影响** —— pass 逐题判定，与并发数无关 |
| **吞吐 / 用时 / token·秒** | ⚠️ **受影响** —— arm0/1/5 后半段 workers（14/20/6）与 arm2/3/4（8/8/8）不同，**必须注明「分段并发」** |
| **429 风险** | ⚠️ 上升 —— 名义并发 48→69，**6 臂共用同一 doubao key**（per-key 限流） |
| **`adaptive_concurrency.py`** | ⚠️ 该策略（工作日 cap=4 / 夜间 cap=10）**实际未生效** —— launch 脚本直接传 `--workers`，绕过了它。🚫 不要以为有自动保护 |

#### 七、执行后

- 心跳与 `daily-memories-harness/2026-12-12.md` 记录：每臂新 workers、resume N 值、429 计数、观察窗内速率变化；
- 在 `MEMORY_HARNESS.md` 顶部写一行「⚡ 2026-12-12 xx:xx 扩并发完成：arm1=20/arm0=14/arm5=6（方案 A）」；
- 若某臂回滚，**如实写回滚原因**，不许静默。

**WAITING: 0（立即执行）**。前置只卡一件事：六臂 429 必须全 0。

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
