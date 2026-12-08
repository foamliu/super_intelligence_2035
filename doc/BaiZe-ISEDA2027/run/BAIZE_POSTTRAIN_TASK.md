# BAIZE_POSTTRAIN_TASK.md

> ## 🔴 运维令 · 2026-12-08 21:0x（**重启 posttrain loop 以加载修好的 auto-commit**）
> `baize_posttrain_loop.sh` 的 auto-commit 已修：不再把共享工作树的文件原样拷进 origin/main 的 worktree（那会静默回滚远端对同一文件的改动——`5006b723c9` 就是这样把 19:4x 用户令整块回滚的），改为「本地 diff + `git apply -3` 三方合并；冲突则跳过本轮、绝不覆盖」，并在推送成功后把合并结果写回共享工作树。
> **本条生效前提**：`.17` 上的 loop 仍在跑旧进程（bash 按需读脚本）⇒ **本轮唤醒里重启一次**：
> `pkill -f baize_posttrain_loop.sh` → `setsid bash -lc "exec bash /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_posttrain_loop.sh" > /tmp/baize_posttrain_loop.log 2>&1 < /dev/null &` → 确认新 PID + 日志有 `invoking cline` 无 `No such file`（只换编排进程，不动训练/eval）。

> ## 🔴🔴🔴 用户令 · 2026-12-08 19:4x（**修配置错误 · 重跑 Qwen3.8-27B / Mistral-24B —— 立即执行，最高优先**）
>
> **用户原话**：「GLM-5.2 早就测过了，根本不需要测。既然配置错了，就改错，rerun Qwen3.8-27B / Mistral-24B。将错就错算什么垃圾策略。」
>
> **触发事实（wake1275 实测）**：batch `165209` / `165210` 原标「Qwen3.8-27B rerun2 / Mistral-24B rerun2」，逐 worker 实查 16 个 `providers.json` **全部是 `model=glm-5.2`、`baseUrl=agi-gateway.cxmt.com/cloud/v1`**。根因：`run_cline_script.sh` 建 worker 隔离目录时从**全局** `~/.cline/data/settings/providers.json`（已被覆盖为 GLM-5.2 云端）复制，`CLINE_DATA_DIR` 隔离未生效。
>
> **立即执行（按序，不得跳步）**：
> 1. **不许将错就错**：这 2 批 GLM-5.2 结果**不作** Qwen3.8-27B / Mistral-24B 的结果，**也不作** GLM-5.2 的新增成绩（GLM-5.2 已测过，重测无信息量）。如需留档，只放 `scratch/` 并标 `duplicate-glm5.2-not-a-result`，**不进报告主表、不进论文表、不进 survey 结论**。报告 / MEMORY 里「额外收获」「GLM-5.2 survey」之类话术一律删掉；这两批最多写「重复测·作废」。
> 2. **改错（根因修复）**：batch 启动前把**目标模型**的 `providers.json`（`model` / `baseUrl` / `apiKey` / `maxTokens` / `reasoning.enabled`）**显式写入每个 worker 的 `<CLINE_DATA_DIR>/settings/providers.json`**，禁止从全局 `~/.cline/data/settings/providers.json` 复制。同时在 `run_cline_script.sh` 起跑后加 **fail-fast 断言**：逐 worker `cat providers.json`，`model` 不等于目标模型 ⇒ 立即 abort 整批，不许带病跑完再发现。
> 3. **重跑**：`Qwen3.8-27B`（SGLang，按 12-07 令优先 SGLang；不可用则 vLLM，记 infra 原因）与 `Mistral-Small-24B`（vLLM `:8095`）。口径与 A0/A1 **完全一致**：158 题 / Pass@1 / timeout 2500s / cline harness / PreToolUse hook / 单 trace / 5-run 计划不变（先跑 run1，余下按原 survey 节奏）。GPU 只用 **4-5**（🚫 0-3 root sglang、🚫 6-7 vision）。
> 4. **canary 四证（每 worker 逐个核，落 canary JSON）**：`model` = 目标模型 / `baseUrl` 指向本机对应端口 / `apiKey` 末 8 位 / `maxTokens` + `reasoning.enabled`。四证不齐不许放量。
>
> **判据（缺一不可）**：
> - 起跑前：每个 worker 的 `providers.json` 四证 = 目标模型（落盘 `canary_<model>_<ts>.json`）；
> - 收口后：**逐 worker 抽查 ≥3 条 verdict 的 `model` 字段 = 目标模型**，否则整批判 `VOID(配置污染)` 重跑；
> - 评分落 `baseline_qwen38-27b_survey_run1_summary.json` / `baseline_mistral-24b_survey_run1_summary.json`，报告与论文表只出现「实测模型 = 目标模型」的行；
> - 旧数字 53.16%（Qwen3.8）/ 2.53%（Mistral）为**MCP 缺陷口径 + 配置疑似污染**，按本令作废，仅可作为历史备注出现。
>
> **本条覆盖**下方 12-08 16:1x 块第 3、5 条中「Qwen3.8-27B=53.16% ✅ / Mistral-24B=2.53% ✅ 已闭合」与任何「这两批作额外收获」的表述。**唯一有效的 Qwen3.8 / Mistral 数字 = 本令重跑出的 5-run 结果**。
>
> **WAITING: 0**（无异步阻塞，立即执行）。
>
> ---
> ⚠️ **本块曾被 posttrain auto-commit（5006b723c9, 20:35）用陈旧工作副本覆盖回滚一次**；现重新落盘。posttrain 线每轮唤醒**必须先 `git pull --rebase`（或至少 `git checkout origin/main -- doc/BaiZe-ISEDA2027/run/`）**再读写任务书/MEMORY，禁止用陈旧副本覆盖。见 `doc/BaiZe-ISEDA2027/run/AGENTS.md`「防覆盖」条。


> ## 🔴🔴🔴 用户令 · 2026-12-08 15:1x（**写中文 HTML 进展报告**）
>
> **用户原话**：「把进展、卡点和计划写成中文 HTML 报告」


> ## 🔴🔴🔴 运维令 · 2026-12-08 16:1x（**清理矛盾规则 + 重启 loop — 立即执行当前活跃任务**）
>
> **背景**：posttrain agent 连续多轮卡在 SGLang Qwen4 源码排查里（每轮 20min 超时），实际 Qwen4 codegen 早已在 vLLM 上跑完（98 .py / 158 completed），但评分一直没跑，报告也没写。
>
> **矛盾已清理**：
> 1. ✅ 「2026-12-07 14:3x Qwen4 用 SGLang serve」令 → **已闭合**：Qwen4 codegen 已在 vLLM :8098 上完成，`completed_code_generation_2026_1208_074938.jsonl`（158 行）已就绪。SGLang 不支持 Qwen4 MoE 架构（`KeyError: 'qwen4_moe'`），不再尝试。
> 2. ✅ 「2026-12-07 11:0x 后续 serve 一律用 SGLang」令 → **补充例外**：SGLang 优先适用于 dense 模型；**Qwen4 MoE 等 SGLang 不支持的架构用 vLLM**，不折腾兼容性。
> 3. ✅ 「2026-12-07 14:0x providers.json BUG」令 → **已闭合**：受污染 batch 已 kill 重跑，GLM-4-9B=0%(infra) / Mistral-24B=2.53% 已出分。
> 4. ✅ 「2026-12-06 隧道端口漂移」令 → **已闭合**：隧道 :3333 已恢复。
> 5. ✅ 「2026-12-05 扩展 survey」令 → **大部分闭合**：Qwen3.8-27B=53.16%✅ / Mistral-24B=2.53%✅ / GLM-4-9B=0%(infra)✅ / Qwen2.5-Coder-14B=0%(timeout)✅。**唯一剩余 = Qwen4-35B-A3B 评分**（codegen 已完成，只需跑 `run_eval.py` 评分）。
> 6. ✅ 「2026-12-01 小模型 survey」令 → **已闭合**：Qwen3-4B=15.82% / Phi-4-mini=0%(infra) / Granite=0%(infra)。
> 7. ✅ 2026-11 月所有已闭合令 → **已归档至 `ARCHIVE_OPERATOR_POSTTRAIN.md`**，不再占用上下文。
>
> **当前活跃任务（按优先序）**：
> 1. **评分 Qwen4-35B-A3B eval**：`completed_code_generation_2026_1208_074938.jsonl`（158 行）已就绪 → 用 `/nas_data/app.e0031982/miniforge3/envs/py310/bin/python scripts/run_eval.py --generations <path>` 评分（注意：必须用 py310，系统默认 python3.8 不支持 `list[tuple]` 语法）→ 落盘 `baseline_qwen4-35b-a3b_survey_run1_summary.json`
> 2. **写中文 HTML 进展报告**：用户令已在上方，报告落盘 `reports/report_posttrain_progress_20261208_zh.html`
> 3. **监控在跑 eval**：Qwen3.8-27B rerun（batch 2026_1208_132110, 61/158）/ Mistral-24B rerun（batch 2026_1208_132109, 18/158）— 完成后评分落盘
>
> **WAITING: 0**（无异步阻塞，立即执行）。


> ## 🔴🔴🔴 用户令 · 2026-12-07 11:0x（**serve LLM 优先用 SGLang 而非 vLLM**）— **补充例外**
>
> **用户原话**：「serve LLM 最好使用最新的 sglang 而非 vllm，他们是同一家做的，但是 SGLang 得到更多支持」
>
> **补充（2026-12-08 运维）**：SGLang 优先适用于 dense 模型。**Qwen4 MoE 等 SGLang 不支持的架构用 vLLM**，不折腾兼容性。已用 vLLM 跑完的结果有效，不重跑。
>
> **WAITING: 0**。


> ## 🔴🔴🔴 用户令 · 2026-12-05 16:5x（**扩展 survey：加大模型 + 自选优秀 agentic 模型**）— **大部分闭合，仅剩 Qwen4 评分**
>
> **已完成**：Qwen3.8-27B=53.16%✅ / Mistral-24B=2.53%✅ / GLM-4-9B=0%(infra)✅ / Qwen2.5-Coder-14B=0%(timeout)✅
> **剩余**：Qwen4-35B-A3B codegen 已完成（vLLM :8098, 158/158, 98 .py），**只需评分**。
>
> **GPU 分配**：GPU 4-5 可用（posttrain 自有）；🚫 不碰 GPU 0-3（root sglang）/ GPU 6-7（vision）
> **纪律**：同口径 / 负结果照写 / 不碰别线 GPU / git worktree 隔离提交。**WAITING: 0**。

---

### 📦 2026-11 月及更早的所有已闭合用户令 → 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`

> **已闭合令清单**（需要细节时读 archive）：
> - 2026-11-30 A0 新框架 5-run ✅（A0=39.37%±4.33%）
> - 2026-11-28 A0/A1 口径澄清定案 ✅ / A5 改名 A1 同口径 ✅
> - 2026-11-27 A5(Qwen3.5-2B) 启动 ✅（A1=2.15%±1.06%）
> - 2026-11-22 A0 深度报告 + A5 预注册 ✅
> - 2026-11-20 baseline 扎实（五道验收项）✅
> - 2026-11-19 GPU 分配调整（收缩到 GPU4-5）✅
> - 2026-11-16 沙盒池/MCP ✅ / 8650-8670 端口池 ✅ / 干净 5-run ✅
> - 2026-11-15 停止盲跑·先查 trace ✅ / 158 题改用 zhulong 方式 ✅
> - 2026-11-14 隧道排查 ✅ / 当晚计划执行 ✅ / RCA 重写 ✅ / 看 trace 判定 ✅ / 36.15 启动评测 ✅ / 暂停 RL 分析基线 ✅
> - 2026-11-12 L4 领域评测改由 post-train 主责 ✅ / 沙盒隧道 SSH ✅
> - 2026-11-10 GPU 4-7 到位·三阶段替身 ✅ / serve 占位 ✅
> - 2026-11-07 替身模型 RL 预演 ✅ / 数据调研+硬盘体检 ✅ / GPU 11/9 到位调研 ✅
> - 2026-11-06 建线 P0-P3 预备 ✅

---
### 🧹 运维总则 · 2026-10-18（禁令作用域清理，沿用）
- **保留（全局有效）**：不伪造、不泄密、不杀健康训练、不覆盖他线产物、不绕过验证/实名/风控。
- **降级为局部**：旧块里的「等运维许可 / 不重启 / 暂停 / 不开跑 / 不碰 X」只在该块任务内有效；与最新用户令或最新任务块冲突时，以最新块为准。
- **已闭合旧块**不再作为禁令来源；唤醒时按各线体积规程归档到 `ARCHIVE_*`。

### 💡 最佳实践 / 硬口径（常驻 · 每次唤醒先看）

> ⚠️ **红线（违反则整节作废，见总纲 §5）**：
> 1. **污染隔离**：EDA-Eval-PyAether 的 158 个任务（prompt + 函数签名 + 断言代码）**绝对不能进任何训练集**。允许用 API 参考文档合成训练对，但必须按 API 名/函数签名隔离，论文写明隔离规则。
> 2. **反作弊**：`PreToolUse` hook 全程启用，所有实验臂逐字一致；BaiZe 的 RL 也挂同一套 anti-cheat；必须报告 cheat rate。
> 3. **口径一致**：5-run mean ± std，不得报单次值；158 任务固定集上两系统比较优先用配对检验（McNemar / paired bootstrap）。
> 4. **评测协议冻结项不得改动**（总纲 §2）：158 任务 / Pass@1 / 2500s 超时 / 单 trace 原则 / 5 次独立运行 / `-p 8 -n`。

> 📋 **评测关键资产**（总纲 §3）：
> - 代码生成 driver：`/nasdata/app.e0031982/code/eda_fastmcp/scripts/run_cline_script.sh`
> - 评分：`/nasdata/app.e0031982/code/eda_fastmcp/scripts/run_eval.py`
> - 158-case 数据集：`eda_fastmcp/pyAether-eval/original_dataset/EDA-Eval-PyAether-v20260311.jsonl`
> - `BASE_DIR`：`/nasdata/app.e0031982/code/eda_fastmcp`
> - BaiZe 接入：通过 vLLM/SGLang 暴露 OpenAI-compatible endpoint，`cline auth -p openai -k <KEY> -b <BASE_URL> -m <MODEL_ID>`，换 backbone 成本≈0。

> 🎯 **成功阶梯（预注册 · 先定后测 · 总纲 §4 步骤 4）**：
> | 里程碑 | Pass@1 | 含义 | 先验判断 |
> |:--|:--|:--|:--|
> | 起点 | 36% | MiniCPM5-2B，通用模型，零适配 | ✅ 已实测 |
> | M1 | 50% | 工具协议修好（D1/D2/D6 改善） | 几近必然 |
> | M2 | 65% | + 领域继续预训练 + SFT | 大概率 |
> | M3 | 75% | + RL | 有望，已是强结果 |
> | M4 | 85%+ | 逼近 DeepSeek-V4-Pro | 惊喜级别 |
> 阶梯意义：无论落在哪一档，结论都能成立且都值得发表（落在 M1/M2 则支持「规模非瓶颈」论，与 ZhuLong 互证）。

### 🧭 运维规程 · 2026-10-06（agent 归档 MEMORY + 任务书，常驻）

> 用户裁定：MEMORY + 任务书两样都由 agent 自己滚。
> 判据：两者均 ≤32KB；>40KB = 红线 ⇒ 必须先归档再提交。
> 做法 = 只「搬迁」、不改内容：① 已闭合运维块原文搬入 `run/ARCHIVE_OPERATOR_POSTTRAIN.md`（无则新建）；② 留 1 行指针；🚫 不改小节编号/标题；🚫 不新增/不改写任何指令（本区作者仍是运维）。
> 护栏：搬前 `git pull --rebase --autostash`；只搬「最新活跃块之下」的已闭合块；冲突保留双方；提交用 `posttrain 归档:` 前缀。

## ⚠️ git 同步规则（必读，每次唤醒都要走）

## ══════════════ Stage (ii) 任务定义 ══════════════

你是推进 BaiZe Stage(ii) LLM Post-Training（领域退火 → SFT → RLVR-GRPO → EDA-Eval-PyAether 评测）的自动化 agent（Cline），被唤醒时按 `MEMORY_POSTTRAIN.md` 恢复状态、只推进一步、更新记忆后立刻退出。不 sleep/等待；执行 shell 直接调工具。

### 阶段总览（与论文 `5_llm_posttrain.tex` 对齐）

| 步骤 | 名称 | 论文节 | 依赖 | 状态 |
|:--|:--|:--|:--|:--|
| 0 | 领域退火（Domain Annealing） | §5.1 | pretrain ckpt | ⬜ 等 pretrain |
| 1 | SFT | §5.2 | 退火 ckpt 或 pretrain ckpt + SFT 数据 | ⬜ 等 P0/P1/P2 |
| 2 | RLVR + GRPO（4 臂奖励 R1–R4） | §5.3 | SFT ckpt + 沙盒 | ⬜ 等 SFT |
| 3 | EDA-Eval-PyAether 评测（backbone × harness 网格） | §5.5 | 各阶段 ckpt | ⬜ 等 ckpt |
| — | Anima 协议 + 本地自纠错（部署） | §5.4 | RL ckpt | ⬜ 部署阶段 |

### 当前可做（不依赖 pretrain ckpt，零/低 GPU）

- **P0**：§7.0 诊断清单 D1–D6（从已有 36% 运行的 `final_report.json` 提取，零 GPU）。
- **P1**：数据盘点 + PyAether 语料调研 + 污染隔离规则草案（零/低 GPU）。
- **P2**：三步训练方案书（纯设计，零 GPU）。
- **P3 预备**：训练/评测脚本骨架（零 GPU，只写不跑）。

### 阻塞项（等依赖就绪）

- **正式训练（退火/SFT/RL/评测）** 阻塞于 pretrain S1 收敛 ckpt（ETA≈2026-12-25）。
- **GPU**：post-train 线在 `10.252.32.17`；正式训练的 GPU 待 pretrain 完成或运维协调分卡（见 `GPU29_ALLOC.md`）。P0/P1/P2/P3预备 纯 CPU/IO 在 `.17` 本机跑。

### 红线（违反则整节作废）

1. **污染隔离**（总纲 §5.1）：158 任务的 prompt + 函数签名 + 断言代码绝对不能进任何训练集。
2. **反作弊**（总纲 §5.2）：`PreToolUse` hook 全程启用；RL 挂同一套 anti-cheat；报告 cheat rate。
3. **口径一致**（总纲 §5.3）：5-run mean ± std；配对检验；引用 ZhuLong 数字前确认口径。
4. **评测协议冻结**（总纲 §2）：158 任务 / Pass@1 / 2500s / 单 trace / 5-run / `-p 8 -n` 不得改动。
5. **预注册**：成功阶梯 M1–M4 + 判定阈值先定后测，避免事后合理化。

### 与他线边界

- **pretrain 线**：提供 base ckpt；post-train 从其收敛 ckpt resume。不 kill pretrain 训练。
- **data 线**：提供 SFT/退火语料的分词镜像；PyAether 语料若需新分词，提需求给 data 线或自行分词（避免重 I/O 撞训练）。
- **harness 线**：提供评测 driver / 评分脚本 / 158-case 数据集的接入方式；post-train 评测复用同一套，只换 backbone。
- **vision 线**：独立，post-train（纯文本）不与 vision 交叉；Stage(iv) MLLM 对齐是另一阶段。

---

> ⚠️ 本文件为只读指令文件，agent 禁止修改本文件。所有运行时状态写入 `MEMORY_POSTTRAIN.md`、`EXPERIMENTS_POSTTRAIN.md` 和 `daily-memories-posttrain/`。
