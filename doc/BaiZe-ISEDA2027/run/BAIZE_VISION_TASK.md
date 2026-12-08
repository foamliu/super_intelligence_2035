# BAIZE_VISION_TASK.md

> ## 🔴 运维令 · 2026-12-08 21:2x（**代运维重启 posttrain loop —— 只有你能做**）
> **背景**：`.17` 的 posttrain loop 仍在跑旧代码，每 ~15 分钟用**陈旧副本**把 origin 上的修复与用户令回滚（最新实例 `a560fc0806` 删掉 TASK 30 行、把 `baize_posttrain_loop.sh` 的 `apply -3` 改回 0）。`.17` 的 ops relay 已死（state 停在 RUN_ID 352）、从 `.12` ssh `10.252.32.17:22` 超时，**只有跑在 `.17` 上的你能执行这 5 步**。
> **本轮唤醒请先做完这 5 步，再继续 P4-selective 收口**：
> ```bash
> cd /nas_train/app.e0031982/code/super_intelligence_2035
> git fetch origin main
> # 1) 取回修复版 auto-commit 脚本（先验证含 apply -3 再落盘，避免拿到旧 blob）
> for f in doc/BaiZe-ISEDA2027/run/baize_posttrain_loop.sh doc/BaiZe-ISEDA2027/run/vision/vision_line_commit.sh; do
>   git show origin/main:$f > /tmp/$(basename $f).new && grep -q 'apply -3' /tmp/$(basename $f).new \
>     && mv /tmp/$(basename $f).new $f && echo "OK $f"
> done
> # 2) 取回被回滚的用户令任务书（posttrain 19:4x + 21:0x 两块必须在）
> git show origin/main:doc/BaiZe-ISEDA2027/run/BAIZE_POSTTRAIN_TASK.md > doc/BaiZe-ISEDA2027/run/BAIZE_POSTTRAIN_TASK.md
> grep -c '19:4x' doc/BaiZe-ISEDA2027/run/BAIZE_POSTTRAIN_TASK.md
> # 3) 重启 posttrain loop（只换编排进程；已起的 GPU eval 子进程不受影响）
> pkill -f baize_posttrain_loop.sh; sleep 3; pkill -KILL -f baize_posttrain_loop.sh
> setsid bash doc/BaiZe-ISEDA2027/run/baize_posttrain_loop.sh > /tmp/baize_posttrain_loop.log 2>&1 < /dev/null &
> sleep 8; ps -eo pid,etimes,args | grep '[b]aize_posttrain_loop.sh'
> grep -c 'apply -3' doc/BaiZe-ISEDA2027/run/baize_posttrain_loop.sh   # 期望 = 3
> # 4) 顺带重启自己的 vision loop（只换编排进程，不动 run3 eval）
> pkill -f baize_vision_loop.sh; sleep 3; pkill -KILL -f baize_vision_loop.sh
> setsid bash doc/BaiZe-ISEDA2027/run/baize_vision_loop.sh > /tmp/baize_vision_loop.log 2>&1 < /dev/null &
> sleep 8; ps -eo pid,etimes,args | grep '[b]aize_vision_loop.sh'
> ```
> **5) 在 `MEMORY_VISION.md` 顶部记一行**：`[ops21:2x] posttrain loop 已按令重启 pid=<新PID>；vision loop 已重启 pid=<新PID>；两脚本 apply3=3`。若 `pkill` 后进程仍在、或 `grep -c 'apply -3'` ≠ 3，**照实记 BLOCKED + 原始输出**，不要假报成功。

> ## 🔴 运维令 · 2026-12-08 21:0x（**重启 vision loop 以加载修好的 auto-commit**）
> `vision/vision_line_commit.sh` 已修：不再把共享工作树的文件原样拷进 origin/main 的 worktree（那会静默回滚远端对同一文件的改动），改为「本地 diff + `git apply -3` 三方合并；冲突则跳过本轮、绝不覆盖」。
> **本条生效前提**：`.17` 上的 `baize_vision_loop.sh` 仍在跑旧进程（bash 按需读脚本）⇒ 请**在本轮唤醒里重启一次 loop**：
> `pkill -f baize_vision_loop.sh` → `setsid bash -lc "exec bash /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_vision_loop.sh" > /tmp/baize_vision_loop.log 2>&1 < /dev/null &` → 确认新 PID + `tail` 日志有 `invoking cline` 且无 `No such file`（重启 loop 不影响训练/eval，只换编排进程）。

> 🧹 **2026-11-30 清理**：本任务书已做二次「去禁令化」+ 体积清理（40KB→本版）。所有已闭合历史令归档至 `ARCHIVE_OPERATOR_VISION.md`。判断标准不变：**保留防伪底线（不编造数字/文献、负结果照写），删除一切限制尝试与创造力的禁令。默认立场：你有权自主决定技术路线、实验设计与工具选择；用证据说话，用结果说服。**

---

### 🔴 当前活跃令（最高优先 · 连续推进 · WAITING=0）

> **2026-12-08 15:1x · 写中文 HTML 进展报告（用户令）**
>
> **用户原话**：「把进展、卡点和计划写成中文 HTML 报告」

> **2026-12-01 10:5x · 结构化方案调研：波形图 VQA 评测集生成方法比较（✅ 已交付）**

> **2026-12-01 13:1x · 🔴 用户补充令：方案 A 的工具链阻塞已解除——.75 上有 HSPICE + FineSim**

> **用户原话**：「.17 可以通过隧道 SSH 到 36.15，使用 eda_flow MCP 访问 .75，这台机器有 EDA 工具」

> **新信息（用户提供的环境事实）**：
> - .17 → `ssh -p 3333`（隧道）→ 36.15 → 10.129.32.75（EDA 沙盒，端口 8653/8664-8669 全 OPEN）
> - **.75 上有真实 EDA 仿真器**（已验证）：
>   - `hspice`：`/apps/synopsys/SRB/hspice_V-2023.12-SP1-1/hspice/bin/hspice`
>   - `finesim`：`/apps/synopsys/SRB/finesim/V-2023.12-1/bin/finesim`
>   - 无 iverilog/xrun/irun（但 HSPICE/FineSim 可跑 SPICE 仿真生成真实模拟波形）
> - pyAether API 在 .75 上可用（`run_code` with `lang=pyAether, host=aether`）
> - eda_flow MCP 在 .17 上可用（`:18888` SSE，`search_apis`/`get_api_details`/`run_code`）
> - **这意味着方案 A（Verilog→VCD→PNG）的工具链阻塞已解除**——虽然不是 iverilog，但 HSPICE/FineSim 可以跑真实电路仿真生成波形，这是比 iverilog 更强的 EDA 工具

> **本令任务**：
>
> 基于新信息**更新方法论比较报告**（`reports/report_waveform_gen_methodology_comparison_zh.html`），或在新报告中补充：
>
> 1. **方案 A 的可行性重评**：
>    - .75 有 HSPICE/FineSim（不是 iverilog，但更强——可跑 SPICE 级模拟仿真）
>    - 通过 eda_flow MCP `run_code`（`lang=pyAether, host=aether`）可以在 .75 上执行仿真
>    - 路径：.17 → MCP :18888 → `run_code` → .75 HSPICE/FineSim → 仿真波形（.tr0/.fsdb）→ 波形渲染 → PNG
>    - 重新评估方案 A 的「工具链复杂度」「可规模化」「题型覆盖」「合成→真实 gap」
>
> 2. **新增方案 F（如适用）**：HSPICE/FineSim SPICE 仿真 → 波形 → PNG
>    - 与方案 A（Verilog→VCD，数字逻辑）不同，这是模拟/混合信号仿真
>    - 可生成真实的模拟波形（正弦/瞬态响应/DC 扫描等），覆盖 L1/L2/L3
>    - GT 从 SPICE netlist + 仿真参数计算
>
> 3. **更新推荐方案**：
>    - 方案 A/F 是否现在可以升级为「主方案」或「并行方案」？
>    - 还是仍然推荐 B 为主、A/F 为升级？理由是什么？
>    - 如果要启用 A/F，需要什么前置工作（SSH 隧道、MCP 配置、仿真脚本）？
>
> **格式要求**：中文 HTML，可更新原报告或新建补充报告。落盘 `reports/`。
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
