# BAIZE_POSTTRAIN_TASK.md


> ## 🔴🔴🔴 用户令 · 2026-12-08 15:1x（**写中文 HTML 进展报告**）
>
> **用户原话**：「把进展、卡点和计划写成中文 HTML 报告」


> ## 🔴🔴🔴 用户令 · 2026-12-07 14:3x（**GPU 4 释放给 SGLang + Qwen4-35B-A3B — 立即 serve + eval**）
>
> **用户原话**：「安排 posttrain 把 GPU-4 释放给 SGLang+Qwen4-35B-A3B」
>
> **背景**：GPU 4 上的 MiniCPM5-2B :8098（vLLM）**已被运维 kill**（A0 5-run 已收口，不再需要该 serve）。GPU 4 现已空出（剩余 ~8GB 是 RAG :9003，不动）。模型已在 `/nas_data/app.e0031982/models/Qwen4-35B-A3B-FP8/`。
>
> **立即执行**：
> 1. **用 SGLang serve Qwen4-35B-A3B-FP8**（GPU 4, port 8098）：
>    ```bash
>    CUDA_VISIBLE_DEVICES=4 python -m sglang.launch_server \
>      --model-path /nas_data/app.e0031982/models/Qwen4-35B-A3B-FP8 \
>      --port 8098 --host 0.0.0.0 \
>      --trust-remote-code \
>      --mem-fraction-static 0.88
>    ```
>    - FP8 量化 35B 模型约需 ~35GB 显存，A40 46GB 可装下。
>    - 若 SGLang 报不兼容（MoE 架构 / FP8），记 infra 问题并报回，不要静默回退。
> 2. **serve 就绪后立即跑 eval**（158 题, 8 workers, 1-run）—— 注意 **providers.json BUG 修复令**（上方 14:0x 令）：eval 启动前必须验证 providers.json 的 model/baseUrl 指向本地 serve，加 pre-flight check。
> 3. Qwen4-35B-A3B 之前因「vLLM 不兼容」被 SKIP，现在换 SGLang 重试。
>
> **WAITING: 0**（本令为执行指令，不等异步）。

> ## 🔴🔴🔴 用户令 · 2026-12-07 14:0x（**providers.json BUG：GLM-4-9B / Mistral-24B eval 打到 cloud glm-5.2 而非本地 serve — 立即修 + 重跑**）
>
> **用户原话**：「这个 BUG 太低级了。下用户令让 posttrain 去修，评估一下影响范围，哪些模型需要重跑。」
>
> **BUG 描述**：`2026_1207_124159`（GLM-4-9B eval）和 `2026_1207_124201`（Mistral-24B eval）两个 batch 的 `providers.json` 写的是 `model=glm-5.2 / baseUrl=http://agi-gateway.cxmt.com/cloud/v1`（cloud API），而非本地 serve `:8096`/`:8095`。cline worker 实际打的是 **cloud glm-5.2**，不是 GLM-4-9B / Mistral-24B。GPU 5/7 的 serve 空跑无人调。
>
> **根因**：`/tmp/start_survey_evals.sh` 因 `langchain` 缺失失败后，手动重启 eval 时**未设 `CLINE_DATA_DIR`**（或设了但 `/tmp/cline_survey_glm` 里没 providers.json），eval 框架从默认 `~/.cline/data/settings/providers.json`（= loop `llm_rotate.sh` 选中的 glm-5.2 cloud）复制配置到各 worker data-dir。
>
> **运维已执行**：两个错误 batch（124159/124201）的 cline worker **已被运维 kill**。
>
> **影响范围评估（运维已审计全部 `/home/app.e0031982/eda_code_eval/2026_*/` batch）**：
>
> | 状态 | Batch | 期望模型 | 实际 providers.json model/baseUrl | 结论 |
> |:--|:--|:--|:--|:--|
> | ⛔ **CLOUD-NOT-LOCAL** | 2026_1207_124159 | GLM-4-9B @ :8096 | glm-5.2 @ cloud | **作废，需重跑** |
> | ⛔ **CLOUD-NOT-LOCAL** | 2026_1207_124201 | Mistral-24B @ :8095 | glm-5.2 @ cloud | **作废，需重跑** |
> | ⚠️ model 字段错误 | 2026_1130_160554 | MiniCPM5-2B @ :8098 | model=glm-5.2, base=:8098 | **结果有效**（vLLM 忽略 model 名，serve 的是 MiniCPM5-2B；元数据需修正） |
> | ⚠️ model 字段错误 | 2026_1201_081703 | MiniCPM5-2B @ :8098 | model=glm-5.2, base=:8098 | **结果有效**（同上） |
> | ✅ 正确 | 其余所有 batch | — | model+baseUrl 匹配 | **有效** |
>
> **需重跑的模型**：
> 1. **GLM-4-9B**（GPU 5, :8096）—— 从未有过成功 eval（083253/100722 因 serve 未就绪全 158 fail，124159 打错 endpoint）
> 2. **Mistral-Small-24B**（GPU 7, :8095）—— 124201 打错 endpoint
>
> **立即执行**：
> 1. **修 BUG**：eval 启动前必须验证 `providers.json` 的 `model` 和 `baseUrl` 指向正确的本地 serve；加 **pre-flight check**（`curl <baseUrl>/v1/models` 返回的 model 名与 providers.json 的 model 字段一致才放行）。
> 2. **重跑 GLM-4-9B + Mistral-24B eval**（各 1-run，158 题，8 workers）。
> 3. **修元数据**：`2026_1130_160554` 和 `2026_1201_081703` 的报告/记录里 model 名标注为 `minicpm5-2b`（非 glm-5.2），注明「providers.json model 字段误写，实际 serve = MiniCPM5-2B @ :8098」。
> 4. **审计报告**：出一份 `reports/report_eval_providers_audit_zh.html`，列出所有 batch 的 providers.json 审计结果（上面表格）。
>
> **WAITING: 0**（本令为执行指令，不等异步）。

> ## 🔴🔴🔴 用户令 · 2026-12-07 11:0x（**serve LLM 优先用 SGLang 而非 vLLM**）
>
> **用户原话**：「serve LLM 最好使用最新的 sglang 而非 vllm，他们是同一家做的，但是 SGLang 得到更多支持」
>
> **背景**：vLLM 反复出问题（GLM-4-9B `trust-remote-code` 崩、Coder-14B NFS 冷加载卡死）。SGLang 与 vLLM 同源（UC Berkeley / LMSYS），但 SGLang 在以下方面更优：
> - **RadixAttention**：对 agentic 负载（共享 system prompt、多轮工具调用、RAG 前缀复用）有结构性优势，prefix cache 命中率远高于 vLLM 的 block-level APC
> - **中小模型（≤30B）吞吐领先 ~29-33%**（2026 年多份独立基准一致）
> - **新模型 day-one 支持**更好（DeepSeek R1 等）
> - .17 上 root 已装 SGLang（GPU 0-3 跑 Qwen3.8-27B），可直接复用同一安装
>
> **立即执行**：
> 1. **后续所有 survey 模型 serve 一律用 SGLang**（`python -m sglang.launch_server`），不再用 vLLM（`vllm.entrypoints.openai.api_server`）。
> 2. SGLang 基本启动模板（单卡）：
>    ```bash
>    CUDA_VISIBLE_DEVICES=<N> python -m sglang.launch_server \
>      --model-path <model_dir> \
>      --port <port> --host 0.0.0.0 \
>      --trust-remote-code \
>      --mem-fraction-static 0.88
>    ```
> 3. 当前待 serve 的模型：GLM-4-9B-Chat（GPU 5）、Mistral-Small-3.1-24B（GPU 7）—— 均改用 SGLang。
> 4. 已用 vLLM 跑完的 survey 结果（MiniCPM5-2B A0、Qwen3-4B 等）**不需要重跑**；只影响后续新模型。
> 5. 若 SGLang 对某模型有兼容问题（报错/不支持的架构），记 infra 问题并报回，不要静默回退 vLLM。
>
> **WAITING: 0**（本令为执行指令，不等异步）。


> ## 🔴🔴🔴 用户令 · 2026-12-06 10:4x（**「隧道 DOWN」可能是假阴性：PC 侧隧道可能漂移到 3334 等端口**）
>
> **用户原话**：「我在 12/4-5 做了一个操作：把原来 VDI 启动的隧道关闭，在 PC 上重启了隧道。所以有一种可能：PC 起隧道时，看到 32.17 的 3333 端口被占据，选了其它端口比如 3334。让 posttrain 自己调研一下。」
>
> **立即执行**：`INFRA_TUNNEL_PORTDRIFT_SPEC.md`（同目录）。核心要求：
> 1. **先做全量端口普查**：在 `.17` 跑完整 `ss -tlnp`（不做端口过滤）+ `127.0.0.1:3300–3400` 逐个探活 + OPEN 端口的 banner/HTTP 指纹；查 `ps` 里 `ssh/autossh/socat` 的 `-L/-R` 端口、`journalctl -u sshd` 自 12-04 的 forward 记录；从 `.17` 反向探 `172.19.195.133` 与 `10.251.36.15` 的 3333/3334。
> 2. **≥3 条独立证据**才下结论；无证据写「未发现漂移端口」。
> 3. **命中** ⇒ 全局 `grep -rn 3333` 列出引用 → 只改本线脚本/`.env` → `ssh -p <新端口>` 落到 36.15 → `run_code 2+2=4` → 沙盒 18096/8664 复测 → 恢复 158 题 eval；MEMORY 顶部记端口映射与 e2e 时间；出 `reports/report_infra_tunnel_portdrift_zh.html`。
> 4. **未命中** ⇒ 报告附全量监听/PC 反向探测/sshd 日志/路由，并给用户 PC 侧命令（`Get-NetTCPConnection -State Listen` / `netstat -ano | findstr ":333"`）。
> 5. `ops/inbox.md` 已下发 **RUN_ID 326**（同一套只读普查，`.17` relay 会自动执行，结果在 `ops/outbox.md`）——先读 outbox；outbox 无结果就直接在 `.17` 跑同一套命令。
> 6. 纪律：`infra` 失败记为 infra（不写成能力结论）；时间点与端口以实测为准；改配置只动本线文件。
>
> **WAITING: 0**（本专项为主动调研，不等异步）。



> ## 🔴🔴🔴 用户令 · 2026-12-05 16:5x（**扩展 survey：加大模型 + 自选优秀 agentic 模型**）
>
> **用户原话**：「survey 加几模型：1. Qwen4-35B-A3B；2. Qwen3.8-27b；3. 请你自己再找一些 4-30B 的优秀 agentic 模型」
>
> **背景**：当前小模型 survey（1-4B 档）已收口（Qwen3-4B=15.82%✅ / Phi-4-mini=timeout❌ / Granite=0%❌ / LFM2 未跑）。用户现要求**扩展到 4-30B 档**，看更大的模型在 EDA-Eval-PyAether 158 题上是否有竞争力。
>
> **本令任务**：
>
> **必须评测的 2 个模型**（用户指定）：
>
> | # | 模型 | 参数 | 备注 |
> |:--|:--|:--|:--|
> | 1 | **Qwen4-35B-A3B** | 35B（A3B MoE） | Qwen 最新 MoE，激活参数仅 3B，agentic 能力强 |
> | 2 | **Qwen3.8-27B** | 27B | Qwen3.8 系列 dense 大模型 |
>
> **自选模型（3-5 个，4-30B 档，优秀 agentic）**：
> - 自行调研当前 4-30B 范围内** agentic / tool-calling 最强**的开源模型（参考 BFCL / SWE-bench / agent benchmarks）
> - 候选方向（不限定）：GLM-4-9B / Yi-1.5-9B / Llama-3.3-8B-Instruct / Mistral-Small / Gemma-2-27B / InternLM2.5 等
> - 选定后**先在 MEMORY 记录选型理由**再下载评测
> - 1-run 快速 survey，不做 5-run
>
> **执行要求**：
> 1. 先确认 GPU 显存够用（35B MoE A3B ≈ 需 ~40-70GB；27B dense ≈ 需 ~54GB；.17 的 A40 单卡 46GB ⇒ 大模型可能需要 TP=2 或量化）
> 2. 下载模型到 `/nas_data/app.e0031982/models/`
> 3. 用 vLLM serve（必要时 TP=2 跨 GPU 4-5），同口径评测（EDA-Eval-PyAether 158 题 / Pass@1 / cline harness / PreToolUse hook / 2500s / 1-run）
> 4. **GPU 分配**：GPU 4-5 可用（posttrain 自有）；🚫 不碰 GPU 0-3（root sglang）/ GPU 6-7（vision）
> 5. 所有 serve 当前 DOWN，需重启；eval 需要的 RAG :9003 和沙盒 MCP 也需确认可达
> 6. 结果落盘 `baseline_<model>_survey_run1_pertask.json` + `_summary.json`
> 7. 全部完成后更新 `reports/report_small_model_survey_zh.html`（改名为 `report_model_survey_zh.html` 或新建汇总报告）
>
> **纪律**：同口径 / 负结果照写 / 不碰别线 GPU / git worktree 隔离提交。**WAITING: 0**。


> ## 🔴🔴🔴 用户令 · 2026-12-01 11:0x（**新令 · A0 链跑完后接续执行**）
>
> **用户原话**：「除了 MiniCPM5-2B 和 Qwen3.5-2B，还有哪些 agentic 强悍的 1-4B 模型」→ 调研后用户令：「选 3-5 个下载，排队评测（1-run 就够了）」。
>
> **背景**：当前 A0（MiniCPM5-2B）和 A1（Qwen3.5-2B）已在 EDA-Eval-PyAether 158 题上评测。用户想 survey 其他 agentic 强势的 1-4B 模型，看哪些在 EDA 脚本任务上有竞争力。1-run 快速 survey，不做 5-run。
>
> **本令任务**：
>
> **选定的 4 个模型（按评测优先序）**：
>
> | # | 模型 | HuggingFace ID | 参数 | License | 选它的理由 |
> |:--|:--|:--|:--|:--|:--|
> | 1 | Phi-4-mini-instruct | `microsoft/Phi-4-mini-instruct` | 3.8B | MIT | 推理链最强；工具调用失败会自动分析错误重试（小模型罕见）；BFCL v4 低-中 80s；Local Agent Bench #1 |
> | 2 | Qwen3-4B-Instruct-2507 | `Qwen/Qwen3-4B-Instruct-2507` | 4B | Apache 2.0 | BFCL v3 sub-7B 榜首，并行函数调用最强；与 A1(Qwen3.5-2B) 同家族可对比 |
> | 3 | granite-4.1-3b | `ibm-granite/granite-4.1-3b` | 3.4B | Apache 2.0 | IBM 企业级 tool calling，schema 遵循好；RunMyLLM agents shortlist |
> | 4 | LFM2-1.2B | `LiquidAI/LFM2-1.2B` | 1.2B | 待确认 | 状态空间混合架构；Local Agent Bench #1（与 Phi-4-mini 并列），延迟最低 |
>
> **执行步骤**：
>
> 1. **下载模型**（现在就可以开始，不占 GPU）：
>    - 下载到 `/nas_data/app.e0031982/models/` 下
>    - 用 `huggingface-cli download` 或 `git lfs clone`
>    - 下载完验证文件完整性
>
> 2. **排队评测**（A0 5-run 链跑完后开始，或 GPU 有空闲时开始）：
>    - **🆕 2026-12-01 15:xx 更新：vision 已释放 GPU7，A1 5-run 已完成 GPU5 可释放 → GPU5 + GPU7 均可用，允许并行评测**
>    - **并行方案**：GPU5 和 GPU7 各 serve 一个 survey 模型，两个 eval 同时跑。用 `CLINE_DATA_DIR` 环境变量隔离 providers.json（每个 eval 用独立 DATA_DIR），避免共享单例冲突。示例：`mkdir -p /tmp/cline_survey_phi4 && CLINE_DATA_DIR=/tmp/cline_survey_phi4 cline ...`
>    - 如果 `CLINE_DATA_DIR` 不生效，改用「serve 两个模型到不同端口 → 两个 eval 脚本分别指向各自端口 → 各自管理 providers.json 备份/恢复」方案
>    - **不并行 A0 链**：A0 run4/run5 用 GPU4 :8098 + 默认 providers.json，survey eval 用 GPU5/GPU7 + 隔离 DATA_DIR，互不干扰
>    - 每个模型：用新框架（vLLM 0.33.0 + cu130）起 serve → 1-run eval（158 题，Pass@1，2500s，`-p 8 -n`）
>    - **口径与 A0_base_ragfix 一致**：has-RAG :9003 + 沙盒可达 + no_sandbox prompt + cline harness + PreToolUse hook
>    - 如果某模型 vLLM 不支持（如 LFM2 非 transformer 架构），跳过并在报告中标注 `SKIP(vLLM不支持)`
>    - 如果某模型需要特殊 parser（如 MiniCPM5 的 skip_special_tokens=false），自行处理
>
> 3. **交付物**（每个模型）：
>    - `baseline_<model_name>_run1_pertask.json`
>    - `baseline_<model_name>_run1_summary.json`（含 pass_rate、模型路径、serve 参数、口径）
>    - 所有模型完成后出一份汇总：`reports/report_small_model_survey_zh.html`
>      - 表格：模型 / 参数 / Pass@1 / 通过题数 / 与 A0(39.24%) / A1(2.15%) 对比
>      - 逐题画像：哪些题多个模型都 pass / 都 fail
>
> 4. **调度纪律**：
>    - 🚫 不碰 GPU0-3 / GPU6
>    - ✅ **GPU5 + GPU7 可用**（A1 5-run 已完成，vision 已释放 GPU7）
>    - 🚫 不 kill A0 5-run 链（等它跑完）
>    - ✅ 下载模型不占 GPU，可与 A0 链并行
>    - 🔴 **并行 eval 时必须隔离 providers.json**（用 `CLINE_DATA_DIR` 或各自备份/恢复），否则两个 eval 互相踩端口配置
>    - 🔴 B1 身份四证（每个模型 serve 后验证 model name + 路径）
>
> 5. **注意**：
>    - 这 4 个模型的 tool calling 格式可能各不相同（special tokens / parser），需逐个适配
>    - LFM2 是非 Transformer 架构（状态空间混合），vLLM 可能不支持 → 如果不支持就跳过，不折腾
>    - Phi-4-mini 和 Qwen3-4B 是重点（agentic benchmark 最强），优先评测
>    - 1-run 只做 survey，发现好的模型后续可补 5-run

---
> ## 🔴🔴🔴 用户令 · 2026-11-30 08:4x（**A0 新框架 5-run · 跑完后接续上面的模型 survey 令**）
>
> **用户原话**：「重新用新框架测 A0」
>
> **背景**：A0 权威基线 45.06%±3.89% 测于**旧框架**（vLLM 0.7.3 + cu124 + transformers 4.49），A1 的 2.15%±1.06% 测于**新框架**（vLLM 0.33.0 + cu130 + transformers 5.20.2 + skip_special_tokens=false）。A0 在新框架下校准单 run = 39.2%（wake884），比旧框架 5-run mean 低 ~5.8pp（N3 caveat）。为消除框架差异对 A0-vs-A1 配对检验的影响，**需用新框架重测 A0 完整 5-run**。
>
> **本令任务**：
>
> 1. **用新框架跑 A0（MiniCPM5-2B）完整 5-run**：
>    - serve = base:8098（已在新框架 vLLM 0.33.0 + `--override-generation-config '{"skip_special_tokens":false}'` + minicpm5 parser，PID1956081）
>    - 口径 = A0_base_ragfix 同口径（has-RAG :9003 + 沙盒可达 + no_sandbox prompt + cline harness + PreToolUse hook + `-p 8 -n` + 158 题 + Pass@1 + 2500s + 单 trace）
>    - 评测框架 = 新框架（`EVAL_FW_DIR=/nas_data/app.e0031982/code/EDA-Eval-Framework` + `5run_eval.sh --benchmark pyAether-158`）
>    - **5-run**，报 mean ± std
>
> 2. **交付物**：
>    - `baseline_A0_newframework_run<N>_pertask.json` × 5
>    - `baseline_A0_newframework_5run_summary.json`
>    - `baseline_A0_newframework_vs_A1_paired_compare.json`（新框架下 A0 vs A1 逐题配对检验，McNemar / paired bootstrap）
>
> 3. **新框架 A0 成为权威 A0**：跑完后，新框架 A0 5-run 结果**替代**旧框架 45.06%±3.89% 成为权威 A0 基线，N3 caveat 消除。A0-vs-A1 配对检验用新框架同框架数字。
>
> 4. **纪律**：
>    - 🚫 不碰 GPU0-3 / GPU6-7
>    - 🚫 不 kill 别线进程
>    - ✅ 每轮 MEMORY 心跳 + daily 一行
>    - ✅ 串行纪律：起 eval 前 `pgrep -af '5run_eval|run_cline'` 确认无在跑
>    - 🔴 预注册判据不变（B1 身份四证 / B3 judge_sd=0 / 配对检验 / 5-run mean±std）

---
> ## 🔴 2026-11-28 09:0x 用户令（最高优先 · 澄清定案 · 覆盖此前所有 A0/A5 口径表述）
>
> **用户澄清（逐字）**：
> - 「A0 = MiniCPM5-2B｜.17 起评｜无 RAG｜无沙盒 MCP 这是错误的」
> - 「A0_base_ragfix 臂 = 恢复向量召回(:9003) + 沙盒可达 这才是真正的 A0」
> - 「A5 除模型外其他的设置要跟 A0_base_ragfix（真 A0）一致」
> - 「现在我只认 A0_base_ragfix（真 A0）的结果，早先结果可以删除」
> - 「A5 我看应该叫 A1，其他跟 A0_base_ragfix（真 A0）一致，只有模型不同」
>
> **定案**：
> 1. **A0 = A0_base_ragfix**（恢复向量召回 :9003 + 沙盒可达）。任务书里「A0 = 无 RAG / 无沙盒 MCP」的表述**作废**，请改正。
> 2. **A5 改名为 A1**；A1 = Qwen3.5-2B，口径与 A0_base_ragfix 完全一致，**唯一差别 = 基座模型**。
> 3. 原「A1 = SFT v39 step105」**改名为 A1sft**（其旧结果 4.56%±1.70% 按用户令可删除/不再采用）。
> 4. 早先的 3.04% / 6.84% / 43.29% 等旧结果**不再采用，可删除**；只认 A0_base_ragfix 的 45.06%±3.89%（5-run）。


> ## 🔴 2026-11-28 08:4x 用户令（最高优先 · 定案口径矛盾）
>
> 「posttrain：A5 跟 A0 同口径，唯一差别就是模型从 MiniCPM5-2B -> Qwen3.5-2B。传达下去，再看看他们任务书和记忆有没有矛盾困惑之处」
>
> **指令**：A5 与 A0 **必须同口径**，**唯一自变量 = 基座模型（MiniCPM5-2B → Qwen3.5-2B）**。
> 其余（RAG / 沙盒 MCP / hook / harness / 题量 / timeout / run 数 …）一律照 **A0 实际执行所用**的口径，不做任何其他改动。
>
> **另交**：逐条排查你的任务书与 MEMORY 中互相矛盾/易困惑之处，列清单上报。


### 🔴🔴🔴 用户令 · 2026-11-27 17:4x（**最高优先 · 覆盖下列全部旧令的排期**）

> **用户原话**：「安排 posttrain 启动 A5，现在显卡驱动和 CUDA 都已升级，可以用 vllm/sglang 启动 Qwen3.5-2B 了，启动评测。」

#### 背景：阻塞已解除

- **显卡驱动已升级**：`595.91.07`（原 `550.54.14`，曾因 <560 导致 vLLM 无法启动 Qwen3.5-2B hybrid 架构）。
- **CUDA 已升级**：`13.1`（nvcc `V13.1.115`，原 12.4）。`/usr/local/cuda` → `/usr/local/cuda-13.1/`。
- **GPU 现状**：GPU 0-3 = root SGLang（不可动）；**GPU 4-7 全空（0 MiB）**。
- **Qwen3.5-2B 模型**：`/nas_data/app.e0031982/models/Qwen3.5-2B`（fp16）。
- **⚠️ 旧 `/tmp/vllm_venv` 已丢失**（/tmp 重启后丢失）⇒ **需重建 venv**（或用 conda py310 环境装 vllm/sglang）。

#### 本令任务

**启动 A5 臂：用 vLLM 或 SGLang 在 GPU 上启动 Qwen3.5-2B（fp16），跑 EDA-Eval-PyAether 158 题评测。**

1. **重建推理环境**：
   - vLLM 或 SGLang 任选（哪个先跑通用哪个）；优先用 conda `py310` 环境（`/nas_data/app.e0031982/miniforge3/envs/py310`）安装，避免 /tmp 丢失问题。
   - Qwen3.5-2B 是 hybrid 架构，需确认 vLLM/SGLang 版本支持；若 vLLM 仍不认 hybrid，改用 SGLang。
   - `CUDA_HOME=/usr/local/cuda-13.1`（已在本机 `.bashrc` 设好，`bash -lic` 可继承）。

2. **起 serve**：
   - GPU 选 **GPU5 或 GPU7**（GPU4 留给 A0 base :8098 standby；**🚫 不碰 GPU0-3 / GPU6**）。
   - `--served-model-name qwen3.5-2b-a5`，端口 **`:8097`**。
   - 起前 `nvidia-smi` 确认目标卡为空；起后 `curl :8097/v1/models` 验证 **B1 身份四证**。

3. **跑评测**（对齐 A0 口径，§二预注册判据不变）：
   - **158 题 / Pass@1 / 2500s / 单 trace / `-p 8 -n` / cline harness**。
   - **先跑 1 run 冒烟**，确认 serve 正常 + 量尺无异常后，再跑满 **5-run**。
   - 口径 = **与 A0_base_ragfix（真 A0）完全一致**：有 RAG（:9003 向量召回）+ 外部沙盒可达 + no_sandbox prompt + cline harness + PreToolUse hook。🔴 **2026-11-28 09:0x 用户令已作废**原「无 RAG / 无沙盒 MCP / 无 hook（与 A0_base 同口径）」表述——真 A0 = A0_base_ragfix（有 RAG + 沙盒可达）；A5（已改名 A1）须与 A0_base_ragfix 同口径，唯一差别 = 基座模型。

4. **交付**：`baseline_A5_qwen35_2b_run<N>_pertask.json` × 5 + `baseline_A5_qwen35_2b_5run_summary.json` + `baseline_A0_vs_A5_paired_compare.json`。

5. **判据**（§二预注册不变）：B1 身份四证 / B3 judge 确定性 / A5 vs A0 逐题配对检验（McNemar / paired bootstrap）/ 5-run mean±std / 双向解释。

#### 纪律

- 🚫 不碰 GPU0-3（root sglang）与 GPU6（vision VQA 服务，如有）；
- 🚫 不 kill 别线进程；
- ✅ 每轮 MEMORY 心跳 + daily 一行；`git add -- <本线路径>`，不用 `-A`。
- 🔴 旧令（2026-11-22 运维令及更早）的 A1/A0 报告等已闭合项不再重复；本令专注 A5。

---

### 🔴🔴 运维令 · 2026-11-22 09:3x（**已被上方 2026-11-27 用户令覆盖排期**）

> **用户原话**：「把指令下发给 posttrain，让他写一份吧。」（针对 A0 能力对照报告的署名与执行主体）

#### 一、当前任务优先级

| 顺序 | 任务 | 说明 |
|:--|:--|:--|
| **P0-1** | **继续完成 A1** | 5-run 跑完 → compare-watcher 出 A0 vs A1 配对统计（McNemar / paired bootstrap）→ report-watcher 重生成里程碑报告。**这是主线，不许让路。** |
| **P0-2** | **新臂 A5（Qwen3.5-2B）就位** | A0 配置为基线，唯一变化 = `MiniCPM5-2B` → `Qwen3.5-2B`。**先 serve 就位 + 1 run 冒烟，A1 未收口前不并行跑满 5-run。** |
| **P1** | **A0 深度数据分析报告（本令核心交付）** | 在 P0 有空隙时执行。**由 posttrain 自己撰写并署名**，见下节要求。 |

#### 二、A5 臂定义（预注册 · 先写判据再跑 · 跑完不许改）

- **A5 = Qwen3.5-2B 原模型**（非 SFT、非 adapter）。
- **完全对齐 A0_base_ragfix（真 A0）口径**：`.17` 起评 / **有 RAG**（:9003 向量召回）/ **外部沙盒可达** / no_sandbox prompt / cline harness / `-p 8 -n` / PreToolUse hook / 修复后量尺 / **158 题** / Pass@1 / 2500s / 单 trace / **5-run**。🔴 **2026-11-28 09:0x 用户令已作废**原「无 RAG / 无沙盒 MCP / 无 hook」口径——真 A0 = A0_base_ragfix；A5（已改名 A1 = Qwen3.5-2B）须与此同口径，唯一差别 = 基座模型。
- **唯一自变量 = 基座模型**。其余六元组逐项必须一致；任一项漂移 ⇒ 视为口径错误需重跑。
- **判据（预注册，先写进 MEMORY 再跑）**：
  1. **B1 身份四证**：`curl /v1/models` id == requested == served，否则停跑；
  2. **B3 judge 确定性**：judge_sd = 0，且同臂两 run 差值 < 2×judge_sd，否则先修协议；
  3. **主判据**：**A5 vs A0 逐题配对检验**（McNemar / paired bootstrap，158 题），报 **Δ 与 95% CI**；
  4. 报 **5-run mean ± std**；随机性结论以 5-run 为准；
  5. **双向解释**：A5 显著优于 A0 ⇒ 瓶颈在「2B 通用基模选择」而非 EDA 领域知识；A5 ≈ A0 ⇒ MiniCPM5-2B 已近 2B 同规模上限，提升必须来自方法创新（奖励设计 / 数据构造）。
- **资源纪律**：Qwen3.5-2B 当前在 **GPU6** 由 vision 用作 VQA 服务（`:30001` / `:30003`）——**🚫 绝不抢占或 kill vision 服务**。请在 **GPU5 或 GPU7** 新起 vLLM serve，`--served-model-name qwen3.5-2b-a5`，端口 **`:8097`**（`:8098` 保持 A0 base 不动）。起 serve 前 `nvidia-smi` 确认目标卡为空；**不碰 GPU0-3 / GPU6**。
- **交付**：`baseline_A5_qwen35_2b_run<N>_pertask.json` × 5 + `baseline_A5_qwen35_2b_5run_summary.json` + `baseline_A0_vs_A5_paired_compare.json`。

#### 三、A0 深度数据分析报告（**本令要求 posttrain 自己写**）

> 🚩 **背景**：2026-11-22 09:21 有一份 `reports/_ops_draft_A0_vs_deepseek_capability_zh.html` 是 **ops 代拟稿**（不是 posttrain 自己写的，未进正史，文件名带 `_ops_draft_` 前缀即为标记）。
> **本令要求 posttrain 以第一责任方身份重新撰写、复核并署名**。可参考代拟稿的分析角度，但**所有数字必须自己从落盘 JSON 重新算一遍**，不许直接抄。

**交付路径**：`run/reports/report_posttrain_A0_capability_deepdive_zh.html`

**必须回答的核心问题**：
> **MiniCPM5-2B 跟 DeepSeek-V4-Pro 相比，哪些能力接近，哪些能力有明显不足？**

**硬性要求**：

1. **口径声明必须在首屏**（不许含糊）：
   - A0 = MiniCPM5-2B｜`.17` 起评｜**有 RAG（:9003 向量召回）+ 外部沙盒可达**｜**45.06% ± 3.89%（5-run，A0_base_ragfix，权威）**。🔴 **2026-11-28 09:0x 用户令已作废**原「无 RAG｜无沙盒 MCP｜43.29% ± 3.92%」口径——只认 A0_base_ragfix 45.06%±3.89%；旧 43.29% 不再采用。
   - DeepSeek-V4-Pro = **36.15** 起评｜**有 RAG**｜**有 MCP**｜82.1% ± 3.0%（5/5，来源 `PLAN_MINICPM5_PYAETHER_158.md` L24）
   - ⇒ **四维不同（机器 / RAG / MCP / 规模），绝对差值同时含能力与环境两个成分 ⇒ 禁止把两个百分比直接相减当能力差**
   - 引用 `doc/AGENTS.md` §4.3「大模型参照不可与 2B 比较」
2. **只做结构性 / 行为学对照**，不做裸分数排名：失败模式分布、工具行为、产出形态、稳定性、规划效率。
3. **数据必须自己算**，数据源：
   - `run/baseline_A0_base_run1_pertask.json`（158 题逐题：`tool_calls` / `input_tokens` / `output_tokens` / `fail_mode` / `error_types` / `generation_status` / `execution_status`）
   - `run/baseline_A0_base_run{2,3,4}_pertask.json` + `baseline_A0_base_4run_interim_summary.json`
   - `run/baseline_A0_base_5run_summary.json`（在 `.17`，若本地无则从 MEMORY 取并标注来源）
4. **建议分析维度**（可增不可减）：① 5-run 稳定性与逐题类别（pass_all / fail_all / partial）；② 五分类失败模式；③ 底层异常类型（TypeError / AttributeError / AssertionError …）；④ **PASS 组 vs FAIL 组的工具行为与 token 效率差异**；⑤ 工具使用广度；⑥ 与 A1（SFT 退化）的相互印证。
5. **诚实性**：
   - DeepSeek 侧**只有单点分数锚点、无逐题数据** ⇒ 明确写「无法做配对检验」，不得伪造逐题对照；
   - 已知局限照写（如 run 间极差、cancelled session 未回溯）；
   - 负结果不洗白。
6. **格式**：中文、单文件 HTML、**0 外链、0 script**、内联 CSS、关键数字卡片、每节有表格、末尾附「证据索引」表（产物路径 + 复现命令）。

#### 四、纪律

- 🚫 不改题面 / `check.py` / 判分口径 / 超时 / `-p`；
- 🚫 不碰 GPU0-3（root sglang）与 GPU6（vision）；
- 🚫 不 kill 别线进程；串行纪律：A1 优先，A5 只做就位；
- ✅ 每轮 MEMORY 心跳 + daily 一行；`git add -- <本线路径>`，不用 `-A`。
- 🔴 **🚫 不得整段删除或覆盖本节（本令由 ops 下发，未执行完前必须保留）**。若因体积需压缩，只能降级为「1 行指针 + 原文已归档到 ARCHIVE」的形式，且**必须保留「A5 臂 / A0 报告交付路径 / 预注册判据」三个关键锚点**。

---

### 🔴 用户令 · 2026-11-20 21:1x（**第一步：把 baseline 做扎实** —— 先钉死「MiniCPM5-2B 作为 cline 底模在 158 题得多少分、错在哪」，其余一切让路）

> **用户原话**：「第一步需要把 baseline 做扎实，也就是 MiniCPM5-2B 作为 cline 底模后，能在 158 题得多少分，哪些地方出错，这个根本问题需要先搞清楚。」
>
> **为什么现在做**：上一轮评审件 `reports/report_posttrain_selfplay_plan_zh.html`（2026-11-20 21:05）已指出——若基线口径不干净，后面 SFT / RL / 合成题的每一个 Δ 都不可解释。本轮先把地基打完；该件里的 Gate-0 与造题线**顺延到本轮之后**。

#### A. 必须先承认的三条现状（写进报告首屏，不许含糊）

1. **现有 `3.04% ± 0.83%` 不是 base 模型**——它是 `SFT v39 global_step_105`。**MiniCPM5-2B 原模型作为 cline 底模的 5-run 数字，至今不存在。**
2. **`6.84% ± 6.12%` 是混合口径**：run1 = 18.99% 为 ws-only 锚点（分母仅 36 个 ws 段），run2–5 为 recovered 口径；剔除 run1 后 recovered 4-run = **3.80% ± 0.90**。⇒ 报告必须同时给「混合 5-run」与「recovered 4-run」，**主结论用后者**。
3. **量尺本身有 bug**：`format_cline_cli_output.py:163` 只读 `ws/pyAether_code`、丢 no-ws 代码（历史 run2/3/4 因此假跌到 0%）。已知该 bug 造成的偏差可达 **+15pp**（18.99% vs 2.5–4.4%），**比任何模型效应都大**。

#### B. 五道验收项（全过才算「baseline 扎实」）

1. **身份证明**（防「报告里的模型 ≠ 实际服务的模型」）：`curl $EP/v1/models` 取返回 id；`ps -o args=` 取 serve 进程的 `--model/--served-model-name` 与 ckpt 路径 + mtime；再采固定 prompt 指纹（同一 prompt 采样 3 次，记输出 md5 + 首 32 token）。报告写 `requested_model` / `served_model` / `ckpt_path` / `fingerprint` 四字段，**任一不一致 ⇒ 判 fail 并停跑**（历史已出现过 `final_report.model_name=zhulong_deepseek_v32` 陈旧标签）。
2. **量尺一致性**：同一 batch 的 jsonl，分别用「原始抽取」与「`rca_recover_extract.py` 回补」两条路径评分，**两者差值必须作为「量尺误差」写进报告**；正式数字用修复后口径。**抽取器源头修复优先于事后回补**。
3. **打分器噪声**：`run_eval.py` 是纯打分（读已执行结果），对**同一份 jsonl 重评 10 次**，报 Pass@1 的 mean ± sd。判据：**同一臂两次独立 run 的差值应 < 2 × judge_sd**；否则说明协议不稳，先修协议再谈模型。
4. **执行确定性**：抽 10 个已判定题（5 PASS / 5 FAIL），同一份代码在沙盒各跑 10 次，报**判决翻转率**（历史实测 direct 2/79 vs rescue 0/79）。
5. **逐题画像**（回答「哪些地方出错」）：题级 pass 率分布（0/5…5/5）、fail_mode 五分类、四指标（是否进入 agent 回路 / 工具调用数 / 报错率 / 是否真的查过 RAG）。⚠️ **必须用 MiniCPM5 自己的数据重做**，不得沿用 `r83_difficulty_analysis.json` 里基于 DeepSeek 的 fail_mode 分布。

#### C. 臂矩阵（先做 A0 / A1 两臂，其它等这两臂干净了再说）

| 臂 | 底模 | 口径 | 用途 |
|:--|:--|:--|:--|
| **A0** | **MiniCPM5-2B 原模型**（GPU4 `:8098` 现成 standby） | `.17` **A0_base_ragfix 口径（有 RAG :9003 + 沙盒可达）** | **用户要的那个数字 = 45.06%±3.89%（5-run，权威）** 🔴2026-11-28 09:0x 已作废原「无 RAG / 无沙盒 MCP」口径 |
| **A1sft**（原 A1，🔴2026-11-28 09:0x 改名） | SFT v39 `global_step_105` | 同 A0_base_ragfix 口径 | 旧 4.56%±1.70% **不再采用**（历史参考）。**注：A1 现指 Qwen3.5-2B 原模型臂**（见 2026-11-27/28 用户令） |
| A2/A3（暂缓） | +RAG / +沙盒 MCP | 36.15 口径 | 分离环境杠杆；**待 zhulong 当前 batch 跑完再排**（它正在 36.15 用 cline + providers.json） |

- 两臂同：158 题 / Pass@1 / `-p 8 -n` / 2500s / 5-run / 同一抽取器 / 同一 fail_mode 分类器。
- **串行纪律**：`providers.json` 是共享单例，与 vision 的评测**不得并发**；起跑前 `pgrep -f run_cline_script` + `ss -tlnp | grep -E ':(30|80)'` 自检，发现他线在跑就等。

#### D. 分段交付与时间盒（每段结束写一行 MEMORY，不要攒到最后）

- **Stage 1（≤2h，零 codegen）**：B1 身份四证 + B3 judge 噪声（复用历史 jsonl 重评 10 次）+ B2 量尺差值（复用历史 batch）→ 产出 `baseline_measurement_audit.json`。
- **Stage 2（单 run）**：A0 跑 **1 个 run**，出**逐题画像**（B5）。这是回答「错在哪」的最小代价，先出结论再决定要不要 5-run。
- **Stage 3（5-run）**：A0 补满 5-run；A1 同尺 5-run → 出正式基线表。
- 任一段发现 B1 失败或 judge 噪声过大 ⇒ **停、先报，不许硬跑 5-run**。

#### E. 交付物

1. `reports/report_posttrain_baseline_nailed_zh.html`（**新增里程碑文件**，中文）：首屏三句 + A/B/C/D 全表 + 逐题画像 + 口径六元组 + 全部落盘路径。
2. 逐题 JSON：`baseline_<arm>_run<N>_pertask.json`（每题的 pass 次数 / fail_mode / 工具调用统计）。
3. `MEMORY_POSTTRAIN.md` 顶部写入**预注册**（臂、判据、时间戳）；跑完不许改判据。

#### F. 🚫 本轮禁止

- 🚫 在五道验收项过之前起任何 GRPO / SFT / 造题 / 合成题池（`report_posttrain_selfplay_plan_zh.html` 的 Gate-0 一并顺延）。
- 🚫 改 158 题面 / `check.py` / 评测协议 / 超时 / `-p` 并发。
- 🚫 把 `3.04%` 说成「base 模型的结果」；把 `6.84%` 说成「干净 5-run」。
- 🚫 跨口径比较（`.17` vs `36.15`、ws-only vs recovered、1-run vs 5-run）不标注就写进论文。

### 🔴 用户令 · 2026-11-19（**GPU 分配调整：收缩到 GPU 4-5**）

> **.17 GPU 分配**：**GPU 4-5 → posttrain**，GPU 6-7 → vision。
>
> **背景**：vision 以前用 CPU 跑 RL，现在迁回 GPU 6-7。posttrain 从原来的 GPU 4/6/7 收缩到 GPU 4-5。
>
> **你要做的**：
> 1. **vLLM 服务迁移**：当前 3 个 vLLM 服务分别在 GPU 4（base :8098）、GPU 6（SFT :8096）、GPU 7（GRPO :8095）。把 GPU 6 和 GPU 7 上的服务迁移到 GPU 4 和 GPU 5（或按需合并/裁减）。如果某些服务当前无流量，也可以直接关掉释放显存。
> 2. **迁移顺序**：先在 GPU 5 上起服务 → 确认端口可用 → 再 kill GPU 6/7 上的旧进程。避免服务中断。
> 3. **vision 的 VQA 服务**（GPU 5 上的 Qwen3.5-2B `:30001`/`:30003`）会由 vision 线自己迁移到 GPU 6。你启动 GPU 5 上的服务前，先检查 GPU 5 是否已被释放（`nvidia-smi`）。
> 4. **不要碰 GPU 0-3**（sglang TP4，非本线）和 **GPU 6-7**（vision 线）。

### 🔴 用户令 · 2026-11-16 22:0x（自建沙盒池/MCP，别再跟 zhulong 互相等）· ✅ 已闭合（wake628 全流程闭环）→ 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`；**结论**：STEP1 verdict=共用 8090 池+-p2（`SandboxEndpointPool` 独占租借+asyncio.Queue 池满排队，`cap`=池总并发=4，不起新 MCP，同 workdir `t0002997_1..4`⇒与 run1-4 同口径可并入 5run mean）；run5 Pass@1=4.43%(7/158,exec44 行 VALID)+冒烟 PASS+`env_fingerprint.json` 在位(pool_mode=shared_8090_exclusive_queue/shared_with_zhulong=true/new_mcp=false)；5-run 收口 n=5 mean=6.84%±6.12% [18.99,4.43,2.53,3.80,4.43]% rca_status=CLEAN，McNemar chi2=13.5 p<0.001 vs 旧.17 3.04%±0.74%；报告§10/§8 5-run 同表+口径 caveat。需要时再读。


### 📦 用户令 · 2026-11-16 20:5x（取消全局排队·8650–8670 端口池并行）· ✅ 已闭合（被 22:0x STEP1 取代）→ 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`；**结论**：客户端不可重路由 code-gen（cline_mcp_settings.json 硬编码 8090、main.py 启动建池），8656–8670 均他人 daemon（t0002441_*）无可用 4 口独立池；改由 22:0x「共用 8090 池 + -p2」路径取代。需要时再读。

### 📦 用户令 · 2026-11-16 18:3x（恢复「干净 5-run」· 已授权）· ✅ 已闭合（wake628）→ 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`；**结论**：run5 完成 Pass@1=4.43%(7/158, exec44 行 VALID)；5-run 收口 n=5 mean=6.84%±6.12% [18.99,4.43,2.53,3.80,4.43]% rca_status=CLEAN，McNemar chi2=13.5 p<0.001 vs 旧.17 3.04%±0.74%；报告 §10/§8 已改 5-run 同表+口径 caveat。需要时再读。

### 📦 用户令 · 2026-11-15 23:0x（停止盲跑·先查 trace/管线）· ✅ 已闭合（RCA 交付）→ 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`；**结论**：run2/3/4「各仅 1 条 execution_result=0.0%」主因=管线 ws/no-ws 路径失配（抽取器 format_cline_cli_output.py:163 ws-only 无回退），非模型 collapse；rca_recover_extract.py 回补后干净 Pass@1 run2/3/4=4.43/2.53/3.80% exec43/28/35≫1，已接入链脚本自愈。报告 reports/report_posttrain_collapse_rca_zh.html。需要时再读。

### 📦 用户令 · 2026-11-15 08:1x（158 评测改用 zhulong 方式·36.15 eda_fastmcp）· ✅ 已闭合（wake628 全流程闭环）→ 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`；**结论**：36.15 zhulong 口径重测完成（PreToolUse 白名单 run_commands 禁用 + RAG + 沙盒 MCP）；cline 版本补齐(zhulong fork 3.0.29 / cline 3.0.51)；真 MCP 拒绝率(排除 run_commands)=6.3%；5-run mean=6.84%±6.12% rca_status=CLEAN；旧 .17 报告已加 PENDING-REMOTEST banner。需要时再读。

> 🧹 **2026-11-15 用户令 · 本任务书已做「去禁令化」清理**：删除限制探索与创造力的禁令，保留全部**防伪底线**（不猜不编、infra≠能力、失败分类由你自己提炼）。判断标准只有一条：**这条约束是为了「防止说谎」还是「防止尝试」？** 前者保留，后者删除。**默认立场：你有权自主决定 SFT/RL 技术路线、超参与实验设计；结果说话。**

### 📦 用户令 · 2026-11-14 23:4x（隧道怎么坏的·自己查清出报告）· ✅ 已闭合（wake507）→ 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`；**结论**：隧道坏过现已恢复（最后通 20:41:50 / 首断 22:4x / 恢复 23:26 / 故障域=中继侧 / 非本线造成亦非本线修复）。报告 reports/report_infra_tunnel_postmortem_zh.html。需要时再读。

### 📦 用户令 · 2026-11-14 21:5x（今晚自己出计划并直接执行）· ✅ 已闭合 → 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`；**结论**：POSTTRAIN_PLAN_NEXT.md 已填并执行；归因夜报 + A1/A3 两臂 40 题 + T6 归因表 + 补丁 dev 前后对比交付。需要时再读。

## 🎯 本线使命（常驻 · 2026-11-14 用户订正 · **每轮开始先读这一块**）

**一句话**：把 2B 基模在 EDA 脚本任务上的通过率，用 SFT/RL 做**显著提升**。

**唯一主线（四步）**：
1. **基模 = `minicpm5-2b`**（MiniCPM5-2B；2026-11-12 用户令已解除对 BaiZe 预训练模型的依赖）。
2. **测基线**：`EDA-Eval-PyAether` **158 题**（写 PyAether 脚本的能力），5-run Pass@1。
3. **领域适配**：**SFT**（agentic 轨迹）→ **RL**（可验证奖励 GRPO），一步一拍，每步单独测。
4. **交付判据**：**同测法下**，post-SFT / post-RL 的通过率相对基线**显著提升**（预注册判据 + 配对检验），并出中文 HTML 报告。

**不是主业（做了也不算产出）**：造题 / 写 `check.py`（designflow 的活）· 评测框架开发 · 环境排障 · 监控心跳 · 报告美化。这些是**必要手段**，只有当它直接服务于「拿到可信的提升数字」时才值得花轮次。

**每轮自检三问**：
① 本轮是否让「基线 → SFT → RL」这条链更清楚、或更接近交付？
② 我报的数字是否**同测法、可复现、有配对检验**？跨测法的差值一律标「不可比」。
③ 若本轮只做了监控/报告，那「未完成指令」是什么、ETA 多少？

---

> 🔴 **用户直令 · 2026-11-14 19:2x — 「3.04% → 15.82%」≈5× 跳升归因 + prompt 迭代（最高优先，压过例行巡检）**
>
> **用户原话**：「请 posttrain 分析一下这 ≈5 倍跳升从何而来……如果系统 PROMPT 差异这么大，那么看看 trace，是否还能继续优化系统 PROMPT 来提分？」
>
> **完整规格 → `run/POSTTRAIN_ENV_ATTRIBUTION_SPEC.md`（含 4 变量前提纠正 / A0–A3 单变量消融 / P1–P3 最小补丁 / train-dev 79:79 / 预注册判据），本令只强调三件事**：
> 1. 目的 = **钉死评测口径**，让「基线 → SFT → RL」三段可比；跨测法的差值一律标「不可比」。
> 2. **不许**把 5× 归给 prompt —— 同时变了「系统提示 / RAG 后端 / 沙盒可达性 / 网络延迟」四件事。
> 3. 🚫 不改 benchmark / check.py / 题面、不挑题、不引用未跑完的 run；commit 前缀 `posttrain attribution:`。
> 4. ⚠️ 本任务书已超 40KB 硬上限 ⇒ 下轮**先**归档已闭合块；**本使命块与本令不得被归档**。

### 🧭 工作约定（常驻 · 中性表述，替代旧「收尾铁律／体积规程／归档纪律／报告纪律」四段）

1. **每轮收尾**：体积自检 → `MEMORY` 写一行心跳 → 当日日报一行 →
   `git add <本线文件>`（**不用 `-A`**，共享副本上别把别线在途改动卷进提交）→ `commit + push` →
   `git status -sb` 应干净、`git log -1` 时间戳 = 本轮。
2. **体积**：本任务书与 `MEMORY` 各自 **≤32KB**（40KB 为硬上限）；超了就把**已闭合**的段落原文搬进本线
   `ARCHIVE_*.md`、留 1 行指针。**尚未交付的运维令留在正文**，搬完当轮继续把它做完。
3. **报告**：默认不新开文件——维护本线既定的固定报告（原地覆盖）（本线现有：`reports/report_posttrain_research_zh.html`）；
   只有**用户点名**或**里程碑**才新增，文件名写里程碑；产物一律落 `reports/`。
4. **边界**：只写本线文件与目录；跨线需要改动时先在自己的 MEMORY 里记一行，再交给对应线。
5. **数字与证据**：结论要能追到落盘文件（路径/行号/命令输出）；取不到就标 `TODO/BLOCKED`，不要估。

## 🔧 运维指令区（OPERATOR NOTES）— 每次唤醒必须先读本区

### 📦 2026-11-14 已闭合两条令（16:3x RCA 重写 / 16:1x 看 trace 判定工具调用）→ 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`
> **结论**：v2 RCA 报告已交付并独立复验 PASS（`reports/report_posttrain_pyaether_rca_v2_zh.html`）；工具调用画像已入报告核心章（MCP 6051 / submit_and_exit 13,699 次 91.77% 报错 / degenerate pass 479-790=60.63% / 仅 9.88% 题进入「检索→执行→修错」）。
> **仍有效**：15:4x「在 36.15 启动评测」与 09:0x「先分析基线」两条仍在办（5-run RUNNING），正文保留。需要时再读

### 📦 用户令 · 2026-11-14 15:4x（PyAether 评测必须在 36.15 启动·非 .17）· ✅ 已闭合（wake628）→ 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`；**结论**：36.15 zhulong 口径重测完成，旧 .17 3.04% 基线口径存疑已用 6.84%±6.12%(n=5) 取代；环境差异已标注（旧=.17 无 RAG/无 MCP vs 新=36.15 有 RAG+MCP+沙盒）；旧 RCA 报告已加 SUPERSEDED/PENDING-REMOTEST 声明。需要时再读。

### 📦 用户令 · 2026-11-14 09:0x（暂停 RL·分析基线 3.04% 与 trace）· ✅ 已闭合（RCA 交付）→ 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`；**结论**：基线 RCA 报告交付（reports/report_posttrain_baseline_pyaether_rca_zh.html + v2），158 题逐题结果核对 3.04% 对账，失败逐类统计+饼图+表格+逐类 fix 方案；后经 15:4x 令在 36.15 重测取代。需要时再读。

### 🔴 用户令 · 2026-11-12（**L4 领域评测改由 post-train 主责**）· 用户直令 · 最高优先 · 未完成

> **用户原话**：「既然后训练说『隧道第 4 次复验 OK』，那么 Pretrain 说的 L4 BLOCKED 就不成立了。这件事 Pretrain 不要管，由 Post-Train 负责。」

**背景**：R331 已实测 `ssh -p 3333 app.e0031982@localhost` → TUNNEL_OK（hfeg0tedaap02 = 10.251.36.15），`run_code` 端到端 PASS（2+2=4，py3.9.0）。即 pretrain 报的「.15/.17 SSH 不通 ⇒ L4 BLOCKED」在你这套隧道方案下**不成立**。

**立即执行**（与现有 post-SFT eval 主线并行，不得因此停 SFT eval）：

1. **L4 定义**：① zhulong 消融评测（EDA-Eval-PyAether 158 题，cline harness，`model` 可配）；② designflow（EDA-Flow-Bench，`cline_eval/`，61 任务）。
2. **先出基线**：选 1 个已导出的 BaiZe ckpt（优先 170k/180k HF 目录），经隧道在 36.15 起 OpenAI-compatible 服务（vLLM/SGLang/llama-server 三选一，按可用性），用两个 bench 的 `--model` 指过去，各跑**最小可跑子集**（zhulong 先 5–10 题、designflow 先 5 个任务）→ 出基线数 + 复现命令。
3. **再扩到全量**：最小子集 PASS 后，zhulong 158 题；designflow 按其 README 全量。记录 Pass@1、耗时、失败分类（infra vs 能力）。
4. **落盘**：`MEMORY_POSTTRAIN.md` 关键事实段写清「隧道→36.15→EDA 环境→bench 启动」的实际命令链；结果进 `EXPERIMENTS_POSTTRAIN.md` 与对应报告；勿把凭证写进仓库/日志。
5. **对 pretrain**：L4 数字由你产出后，pretrain 只读引用；不要再让 pretrain 碰 .15/.17。

**边界**：不改变 Phase1/Phase2/Phase3 主线优先级；L4 是并行交付项，出数即可，不为追分改 benchmark 协议。

---


### 📦 用户令 · 2026-11-12 11:2x（沙盒隧道 SSH 到 36.15）· ✅ 已闭合 → 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`；**结论**：dual-nix-tunnel 已通（TUNNEL_OK 实测、run_code e2e PASS 2+2=4），连通配置已落 eda_fastmcp .env + MEMORY 关键事实段。需要时再读。

### 📦 用户令 · 2026-11-10 17:10（serve 占住 GPU5-7 防挖用）· ✅ 已闭合（前提已消失：沙盒已通）→ 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`；**结论**：占位目的达成后 GPU5 转交 vision R9、GPU6/7 转为 step105/R2 eval serve。需要时再读。

### 📦 用户令 · 2026-11-10 13:40（GPU 4-7 到位·三阶段替身计划启动）· ✅ 已闭合（三阶段均交付）→ 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`；**结论**：Phase1 基线评测完成（MiniCPM5-2B 36% / step105 3.04%±0.83% locked）；Phase2 替身 SFT 完成（v39 step105）；Phase3 替身 RL/GRPO 完成（R0 200步诚实负结果 + R2 200步 4-run mean≈0.475% decisively 负）。报告 report_posttrain_{baseline_3model,sft_surrogate,rl_surrogate}_zh.html。需要时再读。

### 📦 §用户令·2026-11-07 10:10（GPU 11/9 到位是既定安排，不要再问；等待期继续深入调研）· ✅ 已闭合 → 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`；**结论**：R1-R143 调研全完成（EDA交互RL方案/造题/奖励设计/失败模式/GRPO超参/rollout调度/verl hooks），GPU 11/9 已到位并启动 Phase 1。

> **用户原话**：「posttrain：不是说了11/9吗，还问啥。继续调研啊。」

#### 0. 口径澄清（一次性钉死，之后不得再问）

- `.17` 的 4 张 A40 于 **2026-11-09** 到位，这是**既定安排**，不需要用户再确认、不需要运维协调。
- 后续任何唤醒：🚫 **不得**再把「什么时候给 GPU」「是否现在腾卡」「要不要等 11/9」写成阻塞项或待用户决策。
- 正确做法：按 11/9 倒排准备，**到位当天自动起跑**（不等到下次唤醒再问）。

#### 1. 11-07 -> 11-09 的主任务 = 深入调研（不是例行巡检）

每轮唤醒必须至少产出**一项实质内容**并落盘，从下列任选（鼓励都做）：（🚨 注意：**不是每轮一份 HTML 报告**；HTML 按顶部「报告生成纪律」执行，日常产出写 EXPERIMENTS/MEMORY 即可）

| 编号 | 调研方向 | 必须回答的问题 |
|:--|:--|:--|
| R1 | **EDA 环境交互式 RL 的可执行方案** | 环境接口（SSH/双向隧道/本地 clone）如何稳定调用？奖励如何自动可判定？单题 rollout 预算？超时与部分失败的恢复策略？ |
| R2 | **PyAether 造题与难度分层** | 把 500 题模板扩展到可自动判定正确性的规模（目标 2k-5k）；难度标定方法（pass@8 profiling 还是规则分层）；每档题的区分度证据 |
| R3 | **奖励设计与 GRPO 稳定性** | 连续化/分档混合、省 GPU 的 group 配置、长度与格式作弊的抑制、KL 与 clip 的取值依据；失败模式（对照 vision 线离散奖励教训） |
| R4 | **35% 侧失败模式分类** | 从 MiniCPM5-2B 36% 基线出发，按 API 类别/错误类型（语法错、API 误用、逻辑错、超时、缺依赖）建分类法；等 GPU 后用真实轨迹校正 |

#### 2. 反空转条款

- 🚫 禁止「只写心跳 + 置 `WAITING: 1`」式空转。
- **连续两轮无新增调研产出 = 未完成任务**，必须 `WAITING: 0` 继续做。
- 每轮心跳必须写清：`本轮新增调研产出：<文件/章节/结论>`；没有就说明为什么。

#### 3. 交付物

1. 调研结论写入 `EXPERIMENTS_POSTTRAIN.md` 新节（或扩写既有节），带检索词与来源链接；
2. 需要时产出中文 HTML 报告到 `doc/BaiZe-ISEDA2027/reports/`（单文件自包含）；
3. 可执行脚本/配置/数据落 `run/`，须 `bash -n` / `--help` 可跑通；
4. commit 前缀 `posttrain research:` 或 `posttrain prep:`。

#### 4. 11/9 GPU 到位后的第一件事（预先写死）

1. `vllm serve /tmp/models/MiniCPM5-2B`（venv 已就绪）-> 复测 36% 基线（同口径 5-run）；
2. 采集真实失败轨迹，**用实测替换 R4 调研中的假设**；
3. 按 R1/R2/R3 结论起第一轮 EDA 交互式 RL（替身预演），报告显著标注「收益不可迁移到白泽」。

---


### 📦 §用户令·2026-11-07（替身模型 × EDA 交互式 RL 预演）· ✅ 已交付 → 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`；**结论**：L1.0 eda_fastmcp 本地克隆✅ + L1.1 API 分级(3276纯函数/1652副作用/3535不适用)✅ + L2 500题✅(0污染命中) + synth_rl_plan HTML✅ + Tunnel-SOP✅ + SFT-Verify✅(99.76G=75.87+23.89分词产物,.29/.12 NFS可达)。需要时再读。

---

### 📦 §用户令·2026-11-06 22:5x（后训练各阶段数据调研 + 本机硬盘体检）· ✅ 已交付 → 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`

> 交付：`reports/report_posttrain_stage_data_survey_zh.html`（45.4KB / 10 节 / 0 script / 0 外链）+ `EXPERIMENTS_POSTTRAIN.md` §E + 硬盘体检附节。**关键结论**：`/` 386G 可用(84%)、`/nas_data` 20T 可用(85%)，后训练全流程预估 200–300GB ⇒ **存储非瓶颈**；可清理候选 ≈4.7G（Qwen3.5-2B 4.3G 用途待确认）；`/nas_inference` 与 `/nas_env` 在 .17 **未挂载**。需要细节再读 archive。

### 📦 2026-11-06 运维直令（建立 post-train 线 · P0 诊断 + P1 数据盘点 + P2 方案书 + P3 脚本骨架）· ✅ 已闭合（P0/P1/P2/P3预备 全部 ✅；P3 正式训练 ⏻ 等 pretrain ckpt，已在「阻塞项」单列）→ 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`。需要时再读。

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
