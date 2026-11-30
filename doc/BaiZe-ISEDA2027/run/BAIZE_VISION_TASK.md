# BAIZE_VISION_TASK.md

> 🧹 **2026-11-30 清理**：本任务书已做二次「去禁令化」+ 体积清理（40KB→本版）。所有已闭合历史令归档至 `ARCHIVE_OPERATOR_VISION.md`。判断标准不变：**保留防伪底线（不编造数字/文献、负结果照写），删除一切限制尝试与创造力的禁令。默认立场：你有权自主决定技术路线、实验设计与工具选择；用证据说话，用结果说服。**

---

### 🔴 当前活跃令（待执行 / standby 监控）

> **2026-11-30 10:4x · 深度调研：提升 Qwen3.5-2B 波形图理解能力（最高优先）**

> **用户原话**：「安排 vision 解放思想、开动脑筋、善用 web search 工具、进行深度调研，力争显著提升 Qwen3.5-2B 理解波形图的能力。这个任务可以大体分成 2 部分：1）关于波形图的 VQA 评测集构建；2）通过各种方法，提升 Qwen3.5-2B 在这个评测集上的评分。请 vision 交付计划书（中文 HTML）。」

> **本令任务**：
>
> 交付一份**中文 HTML 计划书**（`reports/report_vision_waveform_vqa_plan_zh.html`），覆盖以下两部分：
>
> **第 1 部分：波形图 VQA 评测集构建**
> - 调研现有波形图/信号处理领域的 VQA benchmark（web search：电路仿真波形、FSDB/VCD waveform、oscilloscope screenshot 等）
> - 设计评测集的题型分布、难度分层、判分方式
> - 数据来源：已有 WaveView 子集（225 行）+ 合成波形（P4 已调研）+ 真实 EDA trace 波形
> - 评测集规格：题量、多模态格式（PNG 波形图 + 文本问题）、Pass@1 或其他指标
> - 反作弊设计
>
> **第 2 部分：提升 Qwen3.5-2B 波形图理解能力的方法**
> - 调研 SOTA 方法（web search：multimodal LLM for chart/plot understanding、waveform/signal VQA、visual instruction tuning 等）
> - 结合本线已有实验（P4 合成波形调研 + P5 SFT/GRPO 经验）设计训练方案
> - 候选方法（不限于）：visual instruction tuning / SFT on waveform-image pairs / RFT / GRPO / adapter / prompt engineering / tool-augmented VQA
> - 每种方法给出可行性分析（数据需求、计算成本、预期增益）
> - 实验路线图（先做什么后做什么，哪些可并行）
>
> **要求**：
> - ✅ 善用 `cimi_search`（research MCP :8092）做 web search，引用真实文献/项目（标题+URL+年份）
> - ✅ 结合本线已有实验数据和经验（P4/P5/WaveView 全队列 p=0.008）
> - ✅ 诚实评估：哪些方法有证据支持，哪些是推测
> - ✅ 格式：中文、单文件 HTML、0 外链、0 script、内联 CSS、关键数字卡片、每节有表格、末尾附证据索引
> - ✅ 落盘路径：`run/reports/report_vision_waveform_vqa_plan_zh.html`
>
> **纪律**：
> - 🚫 不碰 GPU0-3 / 不 kill 别线
> - ✅ 可用 GPU6-7（vision 线自有）
> - ✅ 可用 research MCP :8092（cimi_search / cimi_fetch / vqa / text_to_image）
> - ✅ 可用 web search 调研文献
> - 🔴 预注册判据不变（反作弊 / 负结果照写 / 不编造文献）

> **2026-11-28 21:3x · 把 .17 的 ops 中继启动起来** — ✅ 已交付（wake#1761-1764，PID 1659083，state=.last_run_id.17）。standby 监控中，详见 MEMORY_VISION.md。

> **2026-11-24 14:3x · 合成波形数据调研 + SFT/RL 路线探索（P4/P5）** — ✅ 全闭合。P4 调研报告已交付；P5 SFT +18.75pp p=0.0118 显著、GRPO tie p=1.0 照写、cheat=0。详见 MEMORY_VISION.md。**作为本令的实验基础。**

---

### 🧭 工作约定（常驻）

1. **每轮收尾**：体积自检 → `MEMORY` 写一行心跳 → 当日日报一行 → `git add <本线文件>`（**不用 `-A`**）→ `commit + push`（worktree 隔离，见 `vision/vision_line_commit.sh`）→ `git status -sb` 干净。
2. **体积**：本任务书与 `MEMORY` 各自 **≤32KB**（40KB 硬上限）；超了把已闭合段落搬进 `ARCHIVE_*.md` 留 1 行指针。
3. **报告**：默认不新开文件——维护本线既定报告（原地覆盖）；只有用户点名或里程碑才新增，产物落 `reports/`。
4. **边界**：默认只写本线文件。但**你有权自主 SSH 到用户放行的远程机器**（如 36.15）读取、检索、复制数据。跨线需**修改**别线文件时先在 MEMORY 记一行；**只读操作不受此限**。
5. **数字与证据**：结论要能追到落盘文件（路径/行号/命令输出）；取不到就标 `TODO/BLOCKED`，不要估。
6. **反作弊**：RL 与评测均报 `cheat rate`；`cheat rate > 0` 的结果不当主结果。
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

