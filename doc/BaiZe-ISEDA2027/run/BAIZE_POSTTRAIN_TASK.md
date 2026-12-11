# BAIZE_POSTTRAIN_TASK.md
> ## 🔴 用户指正 · 2026-12-11 22:55（**最高优先 · 立即纠正 posttrain 的沙盒探测口径**）
>
> **用户原话**：「posttrain 在 32.17，是通过 36.15 的 MCP 访问 10.129.32.75 的，从来也不是 SSH+HTTP」
>
> **结论：wake1515 / wake1516 里「sandbox 10.129.32.75 STILL DOWN（SSH 22 timeout / HTTP closed）」是无效探测，作废。**
> - `.17` → `.75` **不存在直连 SSH/HTTP 通路**；从 `.17` `ssh 10.129.32.75` 失败是**必然结果**，不能证明沙盒不可用。
> - 真实链路：`.17` →（`ssh -p 3333 app.e0031982@localhost` 隧道，本机 PID 1501818）→ `10.251.36.15`（hfeg0tedaap02）→ 该机 EDA sandbox / MCP 池（`:8664` / `:18888`）→（如需）`10.129.32.75`。
>
> **按正确链路重测（只读，🚫 不 kill / 不重启 / 不改配置），四跳逐跳给「命令 + 输出」**：
> 1. **本地监听**：`ss -tlnp | grep -E ':(3333|8664|8653|8669|18888|9003)'`；`pgrep -af 'ssh .*3333|ssh -L'`。
> 2. **隧道这一跳**：`timeout 10 ssh -o BatchMode=yes -p 3333 app.e0031982@localhost hostname` → 期望 `hfeg0tedaap02`（=36.15）。失败=**隧道断**，不是沙盒死。
> 3. **MCP 这一跳（关键）**：🚫 不是 `curl /` 看 404。走 MCP 协议（`initialize` → `tools/list` → **真实调用 1 个沙盒工具**，最小参数），把工具清单与返回内容贴出来。**只有这一步真调用失败，才允许写 BLOCKED。**
> 4. **沙盒池 / .75 这一跳**：若 MCP 工具调用报连不到主机，再**从 36.15 侧**（经隧道 `ssh ... 'ssh 10.129.32.75 hostname'`）验证；🚫 不得从 `.17` 直连 `.75` 下结论。
>
> **判据与落盘**：
> - 每条结论必须写清**哪一跳**失败：`隧道 / MCP / 沙盒池 / .75`；🚫 不许再用「sandbox down」这种笼统说法。
> - 若 MCP 真调用成功 ⇒ **撤回「所有 eval 无法执行」**，把 assemble 失败重新归因（本地 codegen 产物 / 评测参数），并与本次 survey2 结果分开记录。
> - `MEMORY_POSTTRAIN.md` 顶部把该条改标「❌ 无效探测·作废（口径错：.17 无直连 .75 通路）」，并新增一行**正确拓扑**防再犯。
> - ops 已下发 `RUN_ID 366`（四跳探测命令模板）。**⚠️ 实测 ops relay 只在 `.12`/`.29` 执行，`.17` 从不执行**（outbox 全量 `host=*p17` 计数 = 0，366 在 `.12`/`.29` 均为 SKIP）⇒ **你必须在 `.17` 自己执行这四跳**，把「命令 + 输出」贴进 MEMORY/报告，不要等 relay。

---




> ## 🔴🔴🔴 用户令 · 2026-12-09 10:0x（**扩展 2-10B 小模型 survey**）
>
> **用户原话**：「再找几个 2-10B 的模型来测。比如：Qwen3.5-4B、Qwen3.5-9B、Gemma 4 E4B/E2B、Phi-4-mini-instruct、Granite 4.2 8B、Ministral 3 8B」
>
> **任务**：在 EDA-Eval-PyAether 158 用例上测以下模型，1-run，同口径（cline harness / RAG :9003 / 沙盒 MCP :18888 / PreToolUse hook）。
>
> **模型清单与本地状态**（已查 `/nas_data/app.e0031982/models/`）：
>
> | # | 模型 | 本地路径 | 状态 |
> |:--|:--|:--|:--|
> | 1 | Qwen3.5-4B | 需下载（HF: `Qwen/Qwen3.5-4B-Instruct`） | ⬜ |
> | 2 | Qwen3.5-9B | 需下载（HF: `Qwen/Qwen3.5-9B-Instruct`） | ⬜ |
> | 3 | Gemma 4 E2B | `/nas_data/app.e0031982/models/gemma-4-E2B-it` | ✅ 已有 |
> | 4 | Gemma 4 E4B | 需下载（HF: `google/gemma-4-E4B-it`） | ⬜ |
> | 5 | Phi-4-mini-instruct | `/nas_data/app.e0031982/models/Phi-4-mini-instruct` | ✅ 已有（上次 0% infra，这次修 parser） |
> | 6 | Granite 4.2 8B | 需下载（HF: `ibm-granite/granite-4.2-8b-instruct`） | ⬜ |
> | 7 | Ministral 3 8B | 需下载（HF: `mistralai/Ministral-3-8B-Instruct-2412`） | ⬜ |
>
> **执行要点**：
> - **本地已有模型优先测**（Gemma 4 E2B、Phi-4-mini），同时后台下载其他模型
> - **本地 serve**：SGLang 优先（dense 模型），SGLang 不支持的用 vLLM
> - **GPU 4-5 可用**（posttrain 自有），2-10B 模型单卡可 serve
> - ⚠️ **CUDA 初始化慢（~100s）**，serve 脚本 timeout 需 ≥120s，不要因慢判失败
> - **逐个 serve → eval → 下一个**（串行，避免 GPU 冲突）
> - **Phi-4-mini**：上次 0% 是 parser 不兼容，这次试不同 `--tool-call-parser`（`llama3_json` / `hermes` / `mistral`）或 `--enable-auto-tool-choice` 不带 parser
> - **Granite**：上次 infra 失败，排查 serve 是否正常启动
> - **落盘**：`baseline_<model>_survey_run1_summary.json` + `_pertask.jsonl`，label = `<model>-survey`
> - **负结果照写**：infra 失败的标注 infra 原因，不猜能力结论
>
> **WAITING: 0**（GLM-5.2 eval 在跑但可并行准备模型下载 + serve）


> ## 🔴🔴🔴 用户令 · 2026-12-09 09:1x（**测 GLM-5.2 作为参考模型**）— 进行中
>
> **用户原话**：「安排 posttrain 测一下 GLM-5.2 吧，作为参考，我测得的分数是 83.3 ± 3.1」
>
> GLM-5.2 cloud eval codegen 进行中（batch 2026_1209_092425）。落盘 `baseline_glm-5.2_cloud_survey_run1_summary.json`。


> ## 📦 已闭合令（2026-12-08 及更早）— 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`
>
> 以下令已全部闭合，详见归档：
> - 2026-12-08 写中文 HTML 进展报告 ✅（`reports/report_posttrain_progress_20261208_zh.html`）
> - 2026-12-08 清理矛盾规则 + 重启 loop ✅
> - 2026-12-08 Qwen4-35B-A3B 评分 ✅（44.30%）
> - 2026-12-08 Qwen3.8-27B rerun ✅（67.09%）/ Mistral-24B rerun ✅（7.0%）
> - 2026-12-07 SGLang 优先令 ✅ / providers.json BUG ✅
> - 2026-12-06 隧道端口漂移 ✅
> - 2026-12-05 扩展 survey ✅ / 2026-12-01 小模型 survey ✅
> - 2026-11 月全部已闭合令 → 见 `ARCHIVE_OPERATOR_POSTTRAIN.md`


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
