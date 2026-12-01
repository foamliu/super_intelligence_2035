# BAIZE_VISION_TASK.md

> 🧹 **2026-11-30 清理**：本任务书已做二次「去禁令化」+ 体积清理（40KB→本版）。所有已闭合历史令归档至 `ARCHIVE_OPERATOR_VISION.md`。判断标准不变：**保留防伪底线（不编造数字/文献、负结果照写），删除一切限制尝试与创造力的禁令。默认立场：你有权自主决定技术路线、实验设计与工具选择；用证据说话，用结果说服。**

---

### 🔴 当前活跃令（最高优先 · 连续推进 · WAITING=0）

> **2026-12-01 10:5x · 结构化方案调研：波形图 VQA 评测集生成方法比较（插队最高优先，阶段 1 暂停等此报告）**

> **用户原话**：「vision 在阶段 1 是否参考了前沿论文的做法。有没有提出几个不同方案，列出优劣，进行比较。也就是对于技术决策，有没有采用结构化的决策方法？——给 vision 下达用户令，进行结构化的方案调研，列表比较各种方案的优劣，提出建议和理由。生成中文 HTML 报告。」

> **背景**：计划书（`report_vision_waveform_vqa_plan_zh.html`）做了文献调研和方法对比表，但实际 gen.py 直接选了纯 matplotlib 合成方案，没有解释为什么放弃 TD-Interpreter 的 Verilog→VCD→PNG 路线，也没有比较其他渲染方案。本令要求补上这个结构化技术决策环节。

> **本令任务**：
>
> 交付一份**中文 HTML 报告**（`reports/report_waveform_gen_methodology_comparison_zh.html`），对**波形图 VQA 评测集的生成方法**做结构化方案比较。
>
> **要求**：
>
> 1. **列出至少 4 种波形图生成方案**（包括但不限于）：
>    - 方案 A：Verilog → iverilog 仿真 → VCD → GTKWave/vcd2image → PNG（TD-Interpreter 路线）
>    - 方案 B：纯 Python 合成（matplotlib/PIL 直接画方波/信号，GT 从参数计算）
>    - 方案 C：WaveDrom JSON → SVG → PNG（标准时序图描述语言）
>    - 方案 D：真实 EDA trace（FSDB/VCD 从 36.15 采样）→ GTKWave → PNG
>    - 如有其他可行方案（如 analog 波形合成、示波器截图模拟等），也可列出
>
> 2. **每个方案列出以下维度**（用表格）：
>    - 波形真实度（与真实 EDA 波形的接近程度）
>    - GT 可控性（标准答案是否可直接从生成参数计算）
>    - 工具链复杂度（依赖什么工具/环境）
>    - 可规模化（能生成多少题、多快）
>    - 题型覆盖（能覆盖 L1 读数 / L2 测量 / L3 推理 的哪些层次）
>    - 合成→真实 gap 风险
>    - 反作弊难度
>    - 本线已有基础（P4/P5/WaveView 是否已有相关管线）
>
> 3. **给出推荐方案 + 理由**：
>    - 推荐单一方案还是组合方案？
>    - 为什么？基于什么证据/权衡？
>    - 如果推荐组合，各方案分别覆盖什么部分？
>
> 4. **与当前 gen.py 的对照**：
>    - 当前 gen.py 用的是哪个方案？
>    - 如果与推荐方案不同，是否需要修改 gen.py？
>
> **格式要求**：
> - 中文、单文件 HTML、0 外链、0 script、内联 CSS、每节有表格、末尾附证据索引
> - ✅ 善用 `cimi_search`（research MCP :8092）做 web search，引用真实文献/工具
> - ✅ 落盘路径：`run/reports/report_waveform_gen_methodology_comparison_zh.html`
>
> **纪律**：🚫 不碰 GPU0-3 / 不 kill 别线 / 🔴 预注册判据不变

> **2026-11-30 13:3x · 三阶段实战：自建波形图 VQA 评测集 → Qwen3.5-2B 基线 → 提升效果**

> **用户原话**：「计划书看了。执行吧：1.先制作评测集（参考 TD-Interpreter 等前沿论文的方法）；2.基于 Qwen3.5-2B 评测获得极限；3.按照 vision 的计划提升效果。」

> **背景**：计划书（`reports/report_vision_waveform_vqa_plan_zh.html`）已交付并通过验收。TD-Interpreter（arXiv:2507.16844, TU Wien, 2025）构建了 310 题时序图 VQA 评测集但**不开源**——我们只能自建。计划书中的路线图 P0-P3 作为执行参考，但**不限定**——你有权根据实际情况自主调整技术路线，用证据说话。

> **三阶段（按序执行，每阶段交付后继续下一阶段，不 standby）**：
>
> ---
> **阶段 1：制作波形图 VQA 评测集**
>
> 参考 TD-Interpreter 的方法论（合成数据流水线：Verilog→VCD→WaveDrom PNG→QA 对）+ 计划书 §2 的设计，**自建**一个波形图 VQA 评测集。
>
> 要求：
> - 题量：**≥100 题**（规模可逐步扩大，先 100 再扩到 300+）
> - 格式：每题 = PNG 波形图 + 文本问题 + 标准答案（JSONL）
> - 题型分布：L1 识别（信号值/边沿/周期）+ L2 测量（频率/duty cycle/延迟）+ L3 推理（状态转移/协议行为/时序违例）
> - 数据来源（可混合）：
>   - **合成波形**：用 Python（PIL/matplotlib/wavedrom 风格）渲染 VCD→PNG，参考 TD-Interpreter 的 Verilog→VCD→PNG 流水线
>   - **已有 WaveView 真题**（225 行 JSONL，来自 designflow 真实 EDA trace）——可作为真实波形补充
>   - 如有条件，可从 36.15 真实 EDA trace 采样
> - 判分：**确定性判分**（数值容差 / 字符串匹配 / 结构化断言 / 多步 rubric），写 `check.py`。L3 推理题可用结构化 rubric（分步给分），**不要求一律简单字符串匹配**——关键是判分脚本确定性可复跑，不依赖 LLM 主观打分。
> - **反作弊设计**：答案不写在 PNG 元数据里；禁止 OCR/PIL 直接从 PNG 像素提取答案文本。**但允许模型在 agent 模式下用工具分析波形数据**（如读取 VCD/CSV 源文件、调用波形分析工具）——这是合法的 tool-augmented 能力，不是作弊；作弊特指「绕过看图直接从图片文件里提取预设答案」。训练集与评测集互斥（报告重叠率）。
> - 交付物（**这些是本令明确点名的交付物，约定3「默认不新开文件」不限制本令**）：
>   - `vision/waveform_vqa_bench/bench.jsonl`（评测集本体）
>   - `vision/waveform_vqa_bench/assets/`（波形 PNG）
>   - `vision/waveform_vqa_bench/check.py`（判分脚本，每题 ≥1 断言）
>   - `vision/waveform_vqa_bench/gen.py`（合成数据生成器，可复跑）
>   - `reports/report_waveform_vqa_bench_construction_zh.html`（构建报告：题量/分布/样例/反作弊/判分口径）
>
> ---
> **阶段 2：Qwen3.5-2B 基线评测**
>
> 用 Qwen3.5-2B（现有 :30001 VQA 服务）在阶段 1 的评测集上评测，获得基线分数。
>
> 要求：
> - **≥3 run**，报 mean ± std
> - Pass@1
> - 报告 cheat_rate（应为 0）
> - 逐题画像（哪些题 pass/fail、按 L1/L2/L3 分层统计）
> - 交付物：
>   - `vision/waveform_vqa_bench/baseline_qwen35_2b_run{1..3}_pertask.json`
>   - `vision/waveform_vqa_bench/baseline_qwen35_2b_3run_summary.json`
>   - 报告追加到 `report_waveform_vqa_bench_construction_zh.html`（新增「基线评测」节）
>
> ---
> **阶段 3：提升效果（按计划书路线图）**
>
> 按计划书 §3.4 路线图（P0→P3）提升 Qwen3.5-2B 在评测集上的分数。
>
> - **P0**：扩大合成 SFT（5K+）+ Prompt CoT 基线
> - **P1**：混合真实波形 SFT + RFT2 加强
> - **P2**：GRPO 破饱和 / DPO / 增大 rank / 渲染多样化
> - **P3**：Tool-augmented VQA + 全评测集终评
>
> 每步：
> - **预注册**：正式对比实验（A/B 臂）先写 MEMORY 再跑。**探索性迭代不需预注册**——快速试错、调参、看效果，等确认有潜力后再做正式预注册对比。
> - 用**同一评测集 + 同一 check.py + 同参数**重测
> - **配对检验**（McNemar / paired bootstrap），报 mean ± std
> - **cheat_rate = 0** 才能当主结果
> - **负结果照写**
> - 交付物：每步 `pertask.json` + `summary.json` + 报告追加节
>
> ---
>
> **纪律（不变）**：
> - 🚫 不碰 GPU0-3 / 不 kill 别线
> - ✅ 可用 GPU6-7（vision 线自有）
> - ✅ 可用 research MCP :8092（cimi_search / cimi_fetch / vqa / text_to_image）
> - ✅ 可用 web search 调研文献与方法
> - 🔴 反作弊 / 负结果照写 / 不编造文献
> - 🔴 git 纪律：worktree 隔离提交，只 add vision 白名单
> - **WAITING=0**：没有异步阻塞就连续推进。阶段 1 做完直接进阶段 2，不 standby。MEMORY 顶部 `WAITING:` 设 0 让 loop 快速唤醒。

> **2026-11-30 10:4x · 深度调研计划书** — ✅ 已交付（`reports/report_vision_waveform_vqa_plan_zh.html`，33416B，5 节 12 表 13 卡片，含路线图 P0-P3 + 诚实评估 + 30 条证据索引）。**作为本次三阶段令的执行参考。**

> **2026-11-28 21:3x · 把 .17 的 ops 中继启动起来** — ✅ 已交付（wake#1761-1764，PID 1659083，state=.last_run_id.17）。standby 监控中，详见 MEMORY_VISION.md。

> **2026-11-24 14:3x · 合成波形数据调研 + SFT/RL 路线探索（P4/P5）** — ✅ 全闭合。P4 调研报告已交付；P5 SFT +18.75pp p=0.0118 显著、GRPO tie p=1.0 照写、cheat=0。详见 MEMORY_VISION.md。**作为本令的实验基础。**

---

### 🧭 工作约定（常驻）

1. **每轮收尾**：体积自检 → `MEMORY` 写一行心跳 → 当日日报一行 → `git add <本线文件>`（**不用 `-A`**）→ `commit + push`（worktree 隔离，见 `vision/vision_line_commit.sh`）→ `git status -sb` 干净。
2. **体积**：本任务书与 `MEMORY` 各自 **≤32KB**（40KB 硬上限）；超了把已闭合段落搬进 `ARCHIVE_*.md` 留 1 行指针。
3. **报告与文件**：默认不新开文件——维护本线既定报告（原地覆盖）；**但当活跃令明确点名了交付物路径时，按令创建**（令优先于本约定）。产物落 `reports/` 或令指定的目录。
4. **边界**：默认只写本线文件。但**你有权自主 SSH 到用户放行的远程机器**（如 36.15）读取、检索、复制数据。跨线需**修改**别线文件时先在 MEMORY 记一行；**只读操作不受此限**。
5. **数字与证据**：结论要能追到落盘文件（路径/行号/命令输出）；取不到就标 `TODO/BLOCKED`，不要估。
6. **反作弊**：RL 与评测均报 `cheat rate`；`cheat rate > 0` 的结果不当主结果。反作弊针对「绕过看图直接从图片文件提取预设答案」，**不限制**模型在 agent 模式下用工具分析波形数据源（VCD/CSV）。
7. **负结果照写**：不显著就写「不显著」，不写「趋势向好」。
8. **不编造文献**：引用必须可核验（标题+年份+会议/arXiv）；不确定的标「二手·未核」。
9. **git 纪律**：共享 .17 工作副本，提交一律进 detached worktree（`vision_line_commit.sh`），只 add vision 白名单；🚫 `reset --hard` / `clean -xfd` / 删别线 stash。

### 📌 论文观察日报（research 线 · 常驻输入参考）

> 索引：`doc/personal-watch/run/research/daily/index.html`｜最新一期：`doc/personal-watch/run/research/daily/<日期>.html`
> 每期含「对各线的可执行建议」节。每次唤醒 `git pull` 后先看最新一期；有相关条目 → 纳入本轮计划并注明来源；无则忽略。
> 定位：仅作输入参考、不构成新指令；与本任务书冲突时以本任务书为准。

### 📚 历史最佳实践（参考，非约束）

> R2-R14 视觉编码器训练时代的最佳实践（BP-1 目标函数 / BP-2 超参 / BP-3 评测协议）。当前 vision 线已转向波形 RL + MLLM，这些 BP 不再是默认约束，但作为历史参考保留。详见 `ARCHIVE_OPERATOR_VISION.md` §BP。

### 📦 已归档的历史令

> 以下令已全部闭合，原文归档至 `ARCHIVE_OPERATOR_VISION.md`，不再读进上下文：
> - 2026-11-24 GRPO 改进+真题复测（P1 负结果/P2 done/P3 done）
> - 2026-11-20 工作总报告 / posttrain loop 排障
> - 2026-11-19 22:1x 共享仓库排障（worktree 协议已固化到工作约定第 9 条）
> - 2026-11-19 20:0x SFT 产物重生成（P5 已闭合）
> - 2026-11-19 11:12 GPU 分配
> - 2026-11-17 WaveView 子集构建（全队列 V0/V1/V2 p=0.008）
> - 2026-11-15/14/13/07/06/05 及更早全部已闭合令
> - R2-R14 全部实验轮次
> - 需要细节时读 `ARCHIVE_OPERATOR_VISION.md`（3218 行）或对应 `EXPERIMENTS_VISION*.md`
