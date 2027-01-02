# BAIZE_DATA_TASK.md

> 🔴 **用户令 · 2027-01-02 15:3x — 审视 decay 数据 + 参考 posttrain 最近实验：评估「decay 后 L1 / L2 能否超越 MiniCPM5-2B」**
>
> **用户原话**：「安排 data 审视一下 decay 数据，参考 posttrain 最近的实验，评估一下 decay 后 L1 和 L2 能否超越 MiniCPM5-2B」
>
> **为什么现在做（时间压力）**：D1 起训在即 —— pretrain 现 iter ~686k/700k，latest ckpt 684000，**700k ETA ~01-04 凌晨**，自动触发器 `decay_700k_ready()` 已在线（判据 latest==700000 + `iter_0700000/common.pt`，见 `run/BAIZE_PRETRAIN_2B_TASK.md`）。**若结论是「不能 / 差得远」，必须在 D1 起训前把 data 侧可改的东西改完**（改 blend TSV 属 data 交付物），否则 D1+D2 的 ~240B token（D1 200B / D2 37.5B）就白烧了。**要求 01-03 白天出结论**，最迟不迟于 700k 落盘。
>
> ### 必须回答的三问
> 1. decay 数据现在到底是什么（现状审视，只陈述事实）
> 2. 参考 posttrain 最近实验，这套数据能把 L1 / L2 推到多少（定量预估）
> 3. 能否超越 MiniCPM5-2B → 否则 data 侧怎么改（可落地）
>
> ### 参考基线（已落盘，直接引用，不许另编口径）
>
> | 对标 / 现状 | L1 Avg（8 集 harness 口径） | L2 Avg（6 集：gsm8k / math / humaneval / mbpp / bbh / mmlu） | 口径 / 来源 |
> |:--|--:|--:|:--|
> | **MiniCPM5-2B（目标线）** | **66.13%** | **58.5%** | llama.cpp GGUF F16 · limit=100 · `run/rl_baize2b_l2_summary.json` → `results.minicpm5_2b_ref`（L1 逐项 arc_c .38 / arc_e .71 / boolq .84 / hellaswag .58 / obqa .38 / piqa .79 / sciq .95 / wino .66；L2 逐项 gsm8k .79 / math .46 / humaneval .70 / mbpp .24 / bbh .87 / mmlu .45） |
> | BaiZe-2B **pretrain ckpt** L1（llama.cpp GGUF F16 · limit=100 · **同口径**） | 660k **60.87%** / 670k **59.75%** / 680k **59.63%** | — | `run/reports/` L1 GGUF lmeval（同口径可直接比 ⇒ **差 ~6.5pp**） |
> | BaiZe-2B **pretrain ckpt** L2（无 SFT） | — | 670k **18.17%**（680000 评测进行中） | `.29` L2 autoq |
> | BaiZe-2B **SFT 后** L2（posttrain · HF transformers direct CPU bf16 · ⚠️ 与 MiniCPM5 口径不同） | — | **best 37.5%**（`sft_balanced_295k_600k` 1ep）· 2ep step4000 **37.33%**（峰值）→ step5000 35.0 → step6000 34.5（**过拟合确认**）· hlr7(lr=7e-5) step6000 35.33 → step6500 34.33（**更差**，已停） | `run/rl_baize2b_l2_summary.json` |
> | 各维度最好（SFT 后，不同 ckpt 各自峰值） | — | gsm8k **49%** / math **30%** / humaneval **38%** / mbpp **29%** / bbh **74%** / mmlu **36%** | 同上 |
> | 参照上限（同轮） | — | dsv41_1bit **61.2%**（说明该评测可拉很高） | 同上 |
>
> ⚠️ **口径警告（必须在报告里显式写清）**：posttrain 的 L2 是 **HF transformers direct CPU bf16**，MiniCPM5-2B 的 L2 是 **llama.cpp GGUF F16** —— 同模型换口径会有若干 pp 差。所以「能否超越 58.5%」这个判断，**必须先处理口径**：报告要写明是否有同口径（llama.cpp）的 BaiZe L2 数字；没有就给「补测 1 个 ckpt 同口径」的成本 + 复现命令。**L1 侧无此问题**（两边都是 llama.cpp F16 GGUF）。

>
> ### 任务（逐项可执行，带判据）
> 1. **decay 数据现状审视（只读，不改）**：把 3 个 blend TSV 的真实成分列全 —— `code/baize-llm/configs/blend_d1_template.tsv`（212 shard / 22 源）、`blend_d1_transition_50_50.tsv`（212 / 22）、`blend_d2_template.tsv`（81 / 14）：
>    - 逐源：`prop` / `tokens`（`.bin` 字节/4，int32）/ `epoch`（= total_tokens×prop/source_tokens；D1_total≈200B、D2_total≈37.5B）/ 归桶到 D1 计划书 §3.2 的 7 桶（Agentic SFT 25% / Code SFT 20% / Math SFT 15% / Instr SFT 10% / Web PT 15% / Code PT 8% / Math PT 7%）；
>    - **实际配比 vs 计划书 §3.2 的偏差**（逐桶 实际 vs 目标，>1pp 的偏差必须标出）；
>    - SFT:PT 实际比（目标 70:30）；D2 是否真含 20% D1 保留数据（防回退）；
>    - **哪一桶撑不起目标**：结合第 2 项 posttrain 实测（mmlu 36 / math 30 / humaneval 38 / mbpp 29 是短板），指出哪维缺数据、缺格式。
> 2. **必读 posttrain 最近实验（证据已在盘）**：`run/rl_baize2b_l2_summary.json` + `run/daily-memories-posttrain/2027-01-02.md`。关键事实：① SFT 能带来约 +14pp 量级提升（pretrain 670k L2 18.17% → SFT 后 37.5%），但天花板停在 37.5%，离 58.5% 差 21pp；② **过拟合已确认**（2ep / hlr7 两条线都在 step4000–6000 见顶后回落）；③ 提 lr（hlr7=7e-5）比 2ep（5e-5）更差；④ 逐维度：只有 **mbpp 29% > MiniCPM5 的 24%**（唯一已超越），其余全落后。→ **逐维度算「还差多少 pp」，反推必须在预训练 decay 阶段补什么**（知识面→MMLU、CoT 数学→MATH、指令式代码→HumanEval）。
> 3. **定量评估：decay 后 L1 / L2 能否超越 MiniCPM5-2B（本令核心，必须给「能/不能 + 差距 pp」）**：
>    - 给 **三情景（保守 / 基准 / 乐观）× 两条口径**（a. decay 完直接评；b. decay→SFT 后 L2 = 最终可达）；**每个数字必须挂依据**（data 证据 / posttrain 实测 / 计划书 §8 / 文献），不许只写「可能」；
>    - 对照计划书 **§8.3 的既有预估**（GSM8K 35–45 / MATH 15–25 / HE 45–55 / MBPP 45–55 / MMLU 40–48 / BBH 25–35 / L1 58–60 / TB 5–12）：**它与 posttrain 实测（37.5%）是否一致 / 矛盾**？矛盾以实测为准并说明；
>    - **明确回答**：L1（66.13% vs 现 59.63%）能否超越？L2（58.5% vs 现 37.5%）能否超越？**若不能 → 给诚实的差距区间（pp）+ 归因**；
>    - 结论要敢下，不许骑墙。
> 4. **若不能 → data 侧可落地改法（按优先级排序）**：
>    - 每条写：`改什么（具体到源 / 桶）｜怎么改（prop / 新增源 / 每源 epoch）｜预期 L2 收益 pp｜风险｜多久能落地｜是否需 pretrain 配合`；
>    - **硬约束**：S2 期 🚫 不动训练仓；D1 起训 ~01-04 凌晨 ⇒ 只有「01-03 前能交付」的改动才有意义。**必须区分「D1 前能改」与「只能 D2 / 后续」**；
>    - 不许无证据大改（如无依据翻倍 math SFT）—— 给数字和依据。
> 5. **交付（3 件）**：
>    - `run/data/decay_l1l2_forecast_20270102.md`：数据成分表 + 三情景预估表 + 判据 + 改法表（数字齐、可复核）；
>    - `run/reports/report_decay_l1l2_vs_minicpm5_zh.html`（自包含中文 HTML · 内联 CSS · 0 script/CDN/外链图片）：一句话结论 → 现状 vs 目标 → 逐维度差距 → 三情景表 → 改法 → 口径与局限 → 自查；
>    - `MEMORY_DATA.md` 顶部一行（一句话结论：「decay 后 L1≈xx% vs 66.13% / L2≈xx% vs 58.5% ⇒ 能/不能，差 xx pp」）+ 本令写入 `daily-memories-data`。
> 6. **不要编造**：数字必须来自落盘文件或实测；查不到写 `TODO(BLOCKED: 原因)` + 可复现命令；
> 7. **只读 + 纯 CPU**（`nice -n 19`）：不碰训练仓 / GPU / pretrain 训练 I/O（S2 训练不可被打断）；
> 8. 交付前自查：逐数字对源（TSV / tokens / JSON）；口径差异写清；结论直接。
>
> **纪律**：本令非例行巡检 ⇒ 优先级高于巡检，**WAITING: 0**。
>
> ⚠️ 本令若被 data-prep auto-commit 覆盖删除，以 git 历史为准恢复（`git log --oneline -- doc/BaiZe-ISEDA2027/run/BAIZE_DATA_TASK.md`）。
>
> ---

> 🔴 **用户令 · 2027-01-02 11:4x— 接管并修复 `d2_packing.patch` 语法硬伤（pretrain 实测问题，用户指派 data 线解决）**
>
> **用户原话**：「pretrain 说的问题，安排给data去解决。」
>
> **问题（pretrain 01-02 11:17 心跳 · 衔接点 6 已由 ✅ 降级 ❌）**：`run/data/d2_packing.patch` 文本 `git apply --check` PASS，但**真 apply 后 `pretrain_launcher.py` 是 SyntaxError** —— patch 把
> `if any(getattr(args,f,False) for f in (...)): call_kwargs.update(...)` 这一块插进了 `call_kwargs = dict(...)` 构造器**内部**（`load_dir=args.load_dir,` 与 `# perf optimization knobs` 之间），`python3 -m py_compile` 实测 FAIL（pretrain 已在 /tmp 隔离复现）。recipe.py 那一半 OK（`reset_attention_mask/reset_position_ids/eod_mask_loss` 三开关 False→参数，py_compile 过）。**D2 起训即崩 ⇒ 硬 gate。**
>
> **现状**：pretrain 11:33 已先抢修一版（commit `6cd7624a2e`，把 if 块移到 `call_kwargs = dict(...)` 收尾 `)` 之后、并补了 `diff --git`/`index` 头与上下文行）。**该文件是 data 交付物 ⇒ 由 data 线正式接管：复核修法 + 出证据链 + 同步全部 data 侧交付文档。**（S2 训练期未结束，🚫 不要在训练仓里真 apply，只在 /tmp 隔离副本做验证。）
>
> **任务（逐项可执行，带判据）**：
> 1. **复核 pretrain 的修法（/tmp 隔离，不碰训练仓）**：把训练仓 `/nas_train/app.e0031982/code/BaiZe-ISEDA2027` 的 `pretrain_launcher.py` + `mamba2_hybrid_2b/recipe.py` 拷到 /tmp 目录 → `git apply`（或用 `patch -p1`）**当前 origin 版** `run/data/d2_packing.patch` → 对**两个文件**跑 `python3 -m py_compile`，必须双 PASS；同时在训练仓跑 `git apply --check run/data/d2_packing.patch` 必须 PASS。
>    ⚠️ pretrain 提到训练仓里 `recipe.py` / `pretrain_launcher.py` **有未提交改动**（FP8 custom 配方，Dec-7 03:53）⇒ patch 的上下文行必须与**训练仓现实文件**对齐（不是与 git HEAD 对齐），否则 D2 前 apply 会被拒或打歪。这点必须实测确认。
> 2. **逻辑复核（不只是语法过）**：① 三个 CLI arg `--reset-position-ids / --reset-attention-mask / --eod-mask-loss` 是否真贯通 `args → call_kwargs → pretrain_config() → GPTDatasetConfig`；② if 块是否在 `call_kwargs = dict(...)` **之后**、且 `call_kwargs` 在同一作用域可改（对齐既有 `if getattr(args,"rotary_base",None) is not None: call_kwargs["rotary_base"]=...` guard 模式）；③ 缺省（三个 flag 都不传）时 `call_kwargs` **完全不变** ⇒ minicpm5/xmodel recipe 不受影响、S1/S2 行为 100% 向后兼容；④ `recipe.py` 三开关默认 False 且真接到 `GPTDatasetConfig(reset_attention_mask=..., reset_position_ids=..., eod_mask_loss=...)`。
> 3. **证据链（修前 FAIL → 修后 PASS）**：用修前版本（`6cd7624a2e^` 的 patch）在 /tmp 复现语法 FAIL、用当前版本复现 PASS，两条命令与输出摘要记进交付 JSON（不要只写"已修"）。
> 4. **同步 data 侧交付物**（不改 pretrain 文件）：
>    - 新建 `run/data/d2_packing_verify_20270102.json`：字段至少含 patch sha256、`git apply --check` rc、两个文件的 `py_compile` rc、if-block 是否在 dict 构造器外、默认 False 兼容性核对、训练仓未提交改动对齐结论。
>    - 回填 `run/data/D2_PACKING_ANALYSIS.md`（补丁版本/SHA/修法/验证结论）+ `run/data/blendswitch/DECAY_SWITCH_RUNBOOK.md` §5（应用方式、三个 `BAIZE_*` env、D2-4/5 的 `--no-create-attention-mask-in-dataloader`），确保 runbook 描述的是**当前在盘版**的 patch。
>    - `MEMORY_DATA.md` 一行结论（3 blend prop_sum 复验仍 = 1.000000 顺带复核）。
> 5. **回报**：结论一句话写进 `MEMORY_DATA.md`（含「patch 已可干净 apply + py_compile 双 PASS + 默认 False 兼容」判据）；若发现 pretrain 这版修法仍有问题（上下文行对不上训练仓现实文件、arg 未贯通等），在 `D2_PACKING_ANALYSIS.md` 写清根因与正确修法并给出一句给 pretrain 的话，**不要动 pretrain 的文件**。
>
> **纪律**：纯 CPU / 隔离目录（/tmp）/ S2 期🚫 不动训练仓代码、🚫 不在训练仓真 apply、🚫 不碰 torchrun 与 GPU；不抢 S2 训练 I/O（`nice -n 19`）；数字追到落盘文件、不编造。**WAITING: 0（本条令优先于例行巡检）。**
>
> ⚠️ 本令若被 data-prep auto-commit 覆盖删除，以 git 历史为准恢复（`git log --oneline -- doc/BaiZe-ISEDA2027/run/BAIZE_DATA_TASK.md`）。
>
> ---

> 🔴 **用户令 · 2026-12-28 — decay（D1+D2）训练前数据就绪终检 + 收尾补齐**
>
> **背景**：pretrain S2 训练 iter≈630k→700k，**ETA ≈ 2027-01-03 收尾**，随即进入 decay 阶段（D1 能力退火 200B + D2 长上下文 37.5B）。`DECAY_D1D2_PLAN.md` 的 D1/D2 数据自 **2026-12-07** 最后一次 `gen_blend --verify` PASS 后已 **~3 周未复验**（期间 data 线在忙其它任务、且有多轮磁盘清理 / git 事故），现在 decay 临近，需要对 decay 数据做一次**端到端就绪终检 + 收尾补齐**，确保 pretrain 在 S2 结束后能直接拉起 decay。
>
> **任务（4 项，逐项可执行，带判据）**：
>
> 1. **D1/D2 blend 就绪终检**：对 `code/baize-llm/configs/blend_d1_template.tsv`、`blend_d1_transition_50_50.tsv`、`blend_d2_template.tsv` 三个 blend 逐一重跑 `gen_blend --verify`，确认：① 所有 TSV 引用的 tokenized 目录（`.bin/.idx`）仍在盘且可解析；② `weight_sum` 精确 = 1.000000；③ 无 shard 缺失 / `.incomplete` 残留。交付：一份 verify 结果 JSON（落 `run/data/`）+ MEMORY 一行（3 blend 各自 PASS/FAIL + weight_sum + shard 数）。
>
> 2. **补齐 2 类 LLM 生成合成检索数据**：`run/data/generate_synthetic_retrieval.py` 的 `multihop` / `nolima` 两个 stub（此前「待 deepseek-v4-pro API」，12-16 已换 deepseek-v4-pro-cloud，现在可用）。生成后过 13-gram 污染黑名单 → 分词 → 入 `blend_d2` 的 synth_retrieval（或单列子源）→ 重跑 `gen_blend --verify`。**不阻塞**：若 API 额度/时间不允许，写 `TODO(BLOCKED: 原因)`（模板 3 类 636M tok 已在 blend 内）。
>
> 3. **D2 packing 文档边界隔离复核**：确认 D2 长文档 `.bin/.idx` 的 EOD 分隔 + attention mask 隔离与 `run/data/d2_packing.patch` 一致，给 pretrain 一句话可复现结论（D2 起训前要不要 apply patch、怎么 apply）。
>
> 4. **交付 decay 切换交接包**（给 pretrain 的 runbook，1 页，落 `run/data/blendswitch/DECAY_SWITCH_RUNBOOK.md`）：decay 数据路径 / 3 个 blend TSV 路径 / **S2→D1 过渡**（前 250 步 50:50 → 后 250 步 0:100，blend_switcher 二值切换）/ D1→D2 切换点 / 各源 epoch 口径 / gen_blend --verify 结果 / 与 pretrain 协调「内存根治 dataloader 改 `.idx` mmap」是否影响 data 产物（`.idx` 格式不变 ⇒ 无需 data 重产）。
>
> **纪律**：纯 CPU / 只读为主（`gen_blend --verify` 只读；合成检索生成用 `nice -n 19` + `ionice -c 3`，不抢 S2 训练 I/O）；不改 pretrain 的文件、不碰训练；数字追到落盘文件。**WAITING: 0**。
>
> ---

> 🔴 **用户令 · 2026-12-27 — 在 `.29` 机器上复测 Baize-2B 的 CPU 8 线程推理速度，写一份简单的中文 HTML 报告**
>
> **背景**：V4 文档 §06 注释原写「2B 模型 CPU 8 线程解码约 30 token/s」，但全库找不到任何实测记录（data 线自己的 v4 改进报告也把它标为「待实测核」）。目前唯一可溯源的 CPU 8 线程实测是 2026-11-04 #1355 的 `llama-bench: F16 CPU 8线程 pp128=82 / tg64=21 t/s`（Baize-2B，F16 GGUF）——已先写进 V4 注释。**本条令要求：在 `.29` 上把这个数字复测一遍，给出可复现的实测值与完整环境口径。**
>
> **用户原话**：「通过修改任务书，安排 data 在 .29 机器上复测一下 Baize-2B 的CPU8线程推理速度，写个简单的中文HTML报告」。
>
> **任务（可执行）**
> 1. **机位**：`10.239.2.29`（SSH 可达；该机 8×H100 被 pretrain 700k 训练占用 —— 🚫 **不碰 GPU / 不 kill 任何训练进程**；本任务纯 CPU，用 `nice -n 19` 降权，`taskset`/`-t 8` 限 8 线程，避免抢占 pretrain 训练 CPU。跑前 `uptime` 记录 load，跑后复核 pretrain step time 未超阈值）。
> 2. **被测模型**：Baize-2B checkpoint（按 run 目录里最新的 `iter_*` ckpt 或 `final`；**在报告里写清 ckpt 路径 + mtime + 参数口径**）。
> 3. **后端**：llama.cpp（`llama-bench`）。若现成 GGUF 不在盘上，先做转换（F16 GGUF，与 #1355 同口径）；若因为 Mamba2 数值 bug（#1355 的根因）导致该 GGUF 不可用，要在报告里**如实写清**——然后退回用 HF transformers 的 CPU 路径测（标明“非 llama.cpp 口径、速度与前者不可比”）。
> 4. **测速口径（必报全）**：`-t 8`（8 线程，与用户令一致）、`-n` / `-p` 用 llama-bench 的 tg64 / pp128（与 #1355 同参数，便于对比）、重复 ≥3 次给 mean ± std；同时把 CPU 型号、核数、内存、当时 load、`--threads`、context 长度、batch、量化格式、模型文件 SHA 记全。
> 5. **对照/校准**：可同时补测 `-t 4` 与 `-t 16`（可选，看是否值得），或复跑一次 HF CPU 基线（#1355 记 ~3 t/s）——用于确认「本次测量 vs 历史 #1355」是否同量级。
> 6. **不要编造**：数字必须来自本轮真实输出；跑不起来就写 `TODO(BLOCKED: 原因)` 并给出可复现命令，不要沿用「30 token/s」这个无出处的数。
>
> **交付**：`doc/BaiZe-ISEDA2027/run/reports/report_baize2b_cpu_8thread_speed_zh.html`（简单中文 HTML，自包含、内联 CSS、0 script / 0 CDN / 0 外链图片），含：① 一句话结论（8 线程 decode = ? t/s）② 实测表（mean±std、n、单次值）③ 环境口径（机器/CPU/内存/load/llama.cpp 版本/模型 ckpt+SHA/命令）④ 与历史 #1355 的 21 t/s 对照（同/不同口径）⑤ 局限性 ⑥ 复现命令。
>
> **完成后**：把结果数字同步到 `doc/idea/从基模差距到Specializing_Harness_EDA_Agent_下一步_V4.html` §06 注释（当前写的是「约 21 token/s（Baize-2B，llama.cpp F16 GGUF，llama-bench tg64）」——若本轮实测值与 21 有出入，以本轮为准并在 V4 注明）。**WAITING: 0（本条令非例行巡检，优先级高于常规轮询）**。
>
> ⚠️ 本令曾于 12-27 07:37 / 07:54 两次被 data-prep auto-commit 覆盖删除；若再被覆盖以 git 历史为准恢复。
>
> ---

> 🔴 **用户令 · 2026-12-27 — 阅读 `doc/idea/从基模差距到Specializing_Harness_EDA_Agent_下一步_V4.html`，产出一份「可执行、可定位、不编造」的中文 HTML 改进建议报告**
>
> **用户原话**：「安排 research 和 data 各自阅读 doc/idea/从基模差距到Specializing_Harness_EDA_Agent_下一步_V4.html，善用 web search 工具，产出一份可执行、可定位、不编造的中文 HTML 改进建议报告」。
>
> **输入文档**：`doc/idea/从基模差距到Specializing_Harness_EDA_Agent_下一步_V4.html`（10,817 字纯文本 / 43,928 B）。**开工前先通读全文**（10 节：基模竞争分化 / RSI / 烛龙 / 三层评测 / Qiming / 大小模型协作 / 领域多模态 / 价值评价 / 领域特化 Harness / 参考文献）。
>
> **你的角色（data 线）= 从数据/训练数据侧挑毛病、给可落地的改动**：报告聚焦 V4 里跟数据生产、数据配比、数据质量、合成数据、评测数据/污染隔离相关的论断，并且只提 data 线自己能落地的改进。
>
> **硬要求**：① V4 数据侧论断逐条拎出给证据等级（每条：V4 原话口径 / 能否验证 / 有无更强或相反证据 / data 线资产能否对账）；② 善用 web search（cimi MCP / arXiv / HF / Common Crawl 官方），查不到写 `TODO(BLOCKED)`，禁止编造，引用带可点链接+日期+来源；③ 建议可执行可定位（编号｜对应节/句｜现状｜缺口(证据)｜改法｜优先级｜data 是否可立即做｜收益/风险）；④ 不编造，质疑必须先抄 V4 原句。
>
> **交付**：`doc/BaiZe-ISEDA2027/run/reports/report_v4_improve_data_zh.html`（自包含 HTML · 内联 CSS · 0 script/CDN/外链图片），含 ①摘要 ②V4 数据侧论断×证据对照表 ③改进建议表(含优先级) ④参考文献(可点) ⑤自查清单。**WAITING: 0（与例行巡检并列，只读调研，不跑重型 I/O）**。
>
> ⚠️ 本令曾于 12-27 07:37 / 07:54 两次被 data-prep auto-commit 覆盖删除；若再被覆盖以 git 历史 `89ae7f0638`/`6388f5d2ea` 为准恢复。
>
> ---

> 📦 **§用户令 · 2026-12-22（生成 ckpt 分析 A/B/C 中文 HTML 报告·内联 SVG）· ✅ 已交付（wake1758）** → 交付 `run/reports/report_ckpt_analysis_abc_zh.html`（23,879B · 3 内联 SVG · 0 script/CDN/外链/外图 · 数字全追 `ckpt_expA_structure.json`+`ckpt_expBC_summary.json` · 含「α 判据对 mamba2 仅同架构横向自比、不套 dense 绝对阈值」局限声明 · 纯 CPU 只读 JSON）。原文归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2026-12-22」。锚点：B α 9 点 6.39→3.50→4.0-4.4 无 α<2 / C 相邻窗 rel_delta 0.966→0.836 · cosine 0.489→0.624 / A 参数 mlp 939.5M·mamba 708.5M·emb+lm_head 530.1M·attention 41.9M。

> 📦 **§用户令 · 2026-12-20（放行 ckpt 分析实验 A/B/C）· ✅ 已交付闭环** → 原文归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2026-12-20」。交付 `data/ckpt_analysis_experiments_20261220.md`(10950B) + `data/ckpt_expA_structure.json`(131204B·A=2.2203B/323 张量) + `data/ckpt_expBC_summary.json`(7643B·B α 9 点 6.39→3.50→4.0-4.4 无 α<2 / C base→latest rel_delta 1.95 EXTREME)。**锚点：A/B/C 已闭环 · 吞吐红线 step<8.0s 全程实测无三连>8.0s**。
>
> 📦 **§用户令 · 2026-12-20（调研 Baize-2B 检查点分析方法）· ✅ 已交付闭环** → 原文归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2026-12-20」。交付 `data/ckpt_analysis_survey_20261220.md`(19807B·方法对照表+query 记账)。**锚点：ckptkit/modeldelta/WeightWatcher/CircuitKIT/nnviz/ModelMRI 逐条 cimi_search 核实 · Nemotron-H 兼容性 · 纯 CPU 不占 GPU**。
>
> ---

> 📦 **§用户令 · 2026-12-19（CPU 对 Baize-2B 高效微调工具调研）· ✅ 已交付闭环** → 原文归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2026-12-19」。交付 `data/cpu_finetune_tools_survey_20261219.md`（31KB/209 行）+ R841/842/843 三步实测；最推荐 = HF+PEFT+TRL 纯 CPU fp32 LoRA（已实证可行）。

> ## 🔴 用户令 · 2026-12-16 09:4x — cimi MCP 健康 / 下 Unsloth DeepSeek-V4.1-1214 1-bit / 测 CPU 推理 → 见 MEMORY_DATA.md · WAITING: 0

> ## 🔴 用户令 · 2026-12-09 · **放行 S3 数据下载 → /nas_inference**
>
> **用户令**：放行 data 的 S3 数据下载，下载落盘到 `/nas_inference`（29T 可用，38% used）。
>
> **具体要求**：
> 1. S3 新数据下载一律落 `/nas_inference/app.e0031982/`（不落 /nas_user 或 /nas_train，避免挤占训练盘）。
> 2. 按已完成的 S3 调研报告（26 候选源）执行下载，优先下载已选定的大源（FineWeb-Edu / IFM-Code-Reasoning / IFM-Math-Reasoning 等）。
> 3. 下载用 `nice -n 19` + `ionice -c 3`，限并发，监控 pretrain step time（<8.0s 阈值）。
> 4. 下载完成后分词也落 `/nas_inference`，再按需 pre-blend。
> 5. 与 S2 训练 I/O 错峰：重 I/O 安排在 ckpt save 窗口（每 2000 步≈4h）。
> 6. **下载任务在 `.12` 和 `.29` 上分摊**：两机各跑一部分源的下载，平分网络/I/O 压力，减少对 pretrain 训练的影响。
> 7. **使用 `.25` 代理**：下载走 `http://172.19.92.25:13128` 代理（`https_proxy=http://172.19.92.25:13128`），确保 HF 下载通畅。
> 8. **🔴 限流令（2026-12-09 追加）**：S3 分词/下载对 pretrain 训练吞吐影响已显现（step ~8.0s，之前 ~7.7s）。**S3 不急（S2 ETA ~2027-01-01，S3 至少一月中旬以后才需要）**，立即限流：
>    - **分词 workers 减半**：每源从 8w 降到 4w，从 4w 降到 2w
>    - **目标 step <7.8s**：限流后观察 10 轮 step time，如仍 ≥7.9s 则继续降并发
>    - **如限流后 step 仍 ≥8.0s**：暂停 S3 分词（kill 进程，保留已有产物），等 S2 训练完成后再恢复
>    - 已完成的分词产物保留不动，限流只影响未完成部分
>
> **不阻塞**：S2 训练由 pretrain 负责，data 的下载不干扰 S2 运行。

> ## 🔴🔴🔴 用户令 · 2026-12-08 22:0x · **S3 数据调研与准备（1.5T tok · web:code:math = 4:4:2）**
>
> **用户原话**：「安排 data 调研/准备 S3 的数据，数据量 1.5T tok，配比 web:code:math=4:4:2，先调研 hf.co 和已下载没用过的数据，写成中文 HTML 报告。」
>
> **A. 目标口径（先钉死）**
> - S3 总量 **1.5T tokens**，配比 **web:code:math = 4:4:2** ⇒ **web 600B / code 600B / math 300B**。
> - token 口径与 S1/S2 **同一 tokenizer**；`token` 一律指 `.bin/.idx` 里的训练 token（不是字符数、不是 hf 页面上的 "tokens" 宣传值）。
> - 与 S1（9src/120shard）、D1（22 源/68 行）、D2（14 源/44 行）**同源不重复计算**：凡已进过上述 blend 的源，S3 只能用「未消耗的额外分片/额外子集」，且必须写清是哪一部分。
>
> **B. 第一步：调研（本轮交付，先不铺开下载）**
> 1. **已下载但没用过的数据**：盘 `/nas_user/app.e0031982/datasets/`（`du -sh` + `find` 数 shard），与 `run/data/DATA_MAPPING.md`、`run/data/D1_SOURCE_RESEARCH.md` 台账交叉，列出**尚未进入任何 blend** 的目录。有 `.bin/.idx` 的按 `.idx` 精确统计；只有 parquet/jsonl 的用**采样估算**（写清：采样 shard 数、样本字节数、tokens/byte、95% 置信区间）⇒ 报告里每个源必须给「实测 or 估算(方法)」标签。
> 2. **hf.co 候选**：按 web / code / math 三类各找 ≥8 个候选（repo_id、license、语言、规模、是否 gated、是否需 hf_transfer、预估下载体积与耗时）；优先能补 4:4:2 缺口且 license 可用的。
> 3. **去重与污染**：给出**来源级**去重台账（源 × 是否已用于 S1/D1/D2 × 预计与已有源的重叠风险）。🚫 评测集相关数据（EDA-Eval-PyAether 158 / EDA-Flow-Bench）一律不得进 S3。
> 4. **4:4:2 组合表**：每类的候选源 → 目标 token → 可获得量 → 缺口；若某类凑不满（如 math 不足 300B），给**降级方案**（换源 / 提高 web 或 code 占比 / 明确标注偏差），🚫 不许虚报"已凑满"。
>
> **C. 交付物**
> 5. **中文 HTML 报告**：`run/reports/report_s3_data_research_zh.html`，含 ①目标口径 ②已下载未用清单（含实测/估算 token） ③hf 候选表 ④去重台账 ⑤4:4:2 组合与缺口 ⑥下载+分词计划（预估耗时/磁盘/是否抢 S2 I/O） ⑦许可与风险 ⑧待用户决策项。
> 6. 落盘原始盘点 JSON/TSV（`run/data/s3_inventory_*.json`、`s3_candidates_*.tsv`），报告里每个数字能追到文件+字段。
>
> **D. 纪律**
> 7. **不抢 S2 训练 I/O**：任何下载/扫描用 `nice -n 10 ionice -c3`，先小样本试（≤1 个 shard）；`/nas_user` 现余 23T，1.5T tok ≈ 3TB 训练二进制 + 原始文件，需在报告里给出磁盘预算表。
> 8. **不估不猜**：取不到就写 `TODO(BLOCKED: 原因)`；hf 页面宣称的 token 数只能作"参考"，不得直接进合计。
> 9. 完成调研报告后 **WAITING: 1** 并说明「等用户批准下载清单」；🚫 未经批准不得开始 T 级下载。

> 📦 **§2026-12-07 两条已闭环令（prolong c5/c6 Stale 修复 + Decay D1+D2 数据准备）** → 原文已归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2026-12-20」。结论：D2 6/6 DONE（prolong 8/8 chunks merged 30.83B tok），gen_blend --verify PASS。

> 📦 §2026-12-06/07 零重叠全线令（夜间令 + 21:0x/21:3x 整改 + 18:30 重做 + 15:1x/15:0x 停止 + 19:4x 计划书整改 + 14:0x merge + seed 讨论）→ 全部已完成，归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2026-12-06/07」。**结论**：9src/120shard + cursor offset 部署成功，pretrain 实测重叠 = 0.0000%，canary 200 PASS，训练长跑中。

---

> 📦 **§2026-11-28 两条已闭环令（走方案 C = A 立即解锁 + B 后台 pre-blend；关注 S2 切换献计献策）** → 原文见 git history。结论：已交付闭环，S2 已切（现训练 673k/700k）。


> 📦 **§用户令 · 2026-11-27 08:3x（S2 切换职责分工：data 交付 patch + know-how，pretrain 执行切换）· ✅ 已交付闭环** → 原文见 git history。交付 `run/data/blendswitch/`（blend_hotswitch.patch / blend_switcher.py / README_PATCH.md / s2_blend_switch_config.json / test_blend_switch.py / verify_results.json 8/8 + integration 7/7）+ `blend_s2_preblend.tsv` + `SWITCH_RUNBOOK.md`。结论：S2 已切（现 673k/700k），后续由 12-06 零重叠令收口。



---

> 📦 **用户令 · 2026-11-22 19:4x（F 方案小白科普报告·内联SVG）· ✅ 已交付** → `run/reports/report_s1s2_blendswitch_f_explainer_zh.html`（40,743B ≤80KB✅ / `<script`=0 / `https?://`=0 / `<svg`=6≥5 / div·table·tr·td 全配对 23/6/36/163）。8 节（一页看懂→背景5词→为什么难→三路线对比→F原理逐步图解→代码改动4处→7项验证+条形图→FAQ5条）+ 6 张手写内联 SVG（时间轴/配比双饼/stock重叠/per-source游标映射核心图/验证条形图/切换时序）。每个术语首次出现带白话+类比（游标=书签/epoch=翻完一遍/blend=混几桶米/shard=分小袋/shuffle=打乱书页）。诚实标注：实测(zero_overlap=0 / ratio dev 0.0087% / flag-off byte-identical / new-source 0 / 7项全 PASS，来源 `data/blendswitch/verify_results.json`) vs 估算(D+E ~12% 未实测) vs 待测(GPU step time/显存)。v4/v5 保留不删。commit `b23a829b46`+`30ea2164f3` 已 push。原文归档 `ARCHIVE_OPERATOR_DATA.md`「§用户令·2026-11-22 19:4x」。

---


> 📦 **§用户令 · 2026-11-22 11:0x（F 方案 = 自定义改造·权重热更新 + 跨 blend 游标映射）· ✅ 已交付闭环** → 原文见 git history（commit `b23a829b46`+`30ea2164f3` 及本文件历史）；生产结论见 `ARCHIVE_OPERATOR_DATA.md` 2026-12-06 问答（零重叠=设计意图 verify_results 8/8+7/7 PASS / 生产实际 53.7%·cursor offsets 未部署）。锚点：**F 自定义改造 / per-source 游标映射 / 零重叠 = 0 实测 / 11-27 截止**。交付：`reports/report_s1s2_blend_hotswitch_v5_zh.html` + `data/blendswitch/` patch+verify_results.json + zero_overlap=0 + WBS 回填。

---


> 📦 **§用户令 · 2026-11-22 10:0x（重写 S1/S2 报告出 v4）✅ 已交付** → `run/reports/report_s1s2_split_data_v4_zh.html`（12,282B ≤15KB✅）。
> 锚点保留：**v4 路径** = `run/reports/report_s1s2_split_data_v4_zh.html` · **≤15KB** 已达标 · **方案 F** = stock Megatron 不可行（`blended_dataset.py:41-110` 无权重更新 API；`samplers.py:234/263` resume 保留游标不可行）· **首屏口径** = v3 §0.1「83-100% 重叠」仅在「重开 run」前提下成立、D+E 的 ~12% 属未量化假设。
> —— 该令已被 **2026-11-22 11:0x 新令覆盖**：F 改走「自定义改造（权重热更新 + 跨 blend 游标映射）」实现零重叠 + 换比例，见本文件顶部令。原文已归档 `ARCHIVE_OPERATOR_DATA.md`（搜索「v4 报告令」）。

---

> 📦 **§用户令 · 2026-11-19 16:0x（刷新 S1/S2 报告出 v3）✅ 已交付** → `run/reports/report_s1s2_split_data_v3_zh.html`（57,681B）
> —— **但已被 2026-11-22 新令判定存在框架性缺陷（漏掉「同 run 切换配比」），需按上文 v4 令重写**；要点：PC-1~PC-5 实测状态 / S2 零重叠方案（现为 D+E）/ 切换点 350k / 数据源引用 / 中文单文件 HTML 0外链0script。原文见 git history。

---

> 📦 **§用户令 · 2026-11-19 13:2x（改论文第二轮：Fig-2 饼图调优 / TABLE IV 精简 / 数据源与数据引用）✅ 已交付**
> —— 覆盖 ① Fig-2 `fig:data-mix` 三饼图（去重叠 / 直径扩 2–3 倍 / 图题去文件名）② TABLE IV `tab:prod-budget` 删 Wall-clock + Status 两列 ③ Nemotron-CC-Math / finemath / MegaMath / stack-v3 补 `reference.bib` + `\\cite`（查不到标「未查到」，不编造）④ Decay instruction-SFT / agentic-SFT 列名 + 引用 ⑤ Long-Context 数据列名 + 引用 ⑥ `latexmk -pdf` 0 error / 0 undefined。
> 论文：`doc/BaiZe-ISEDA2027/BaiZe-ISEDA2027/ISEDA2027/4_llm_pretrain.tex` + `reference.bib`。**原文见 git history**。

---

> 📦 **§用户令 · 2026-11-19 08:3x（重画 Fig-1 三饼图跨双栏 + 刷新 S1→S2→Decay 文字）✅ 已交付**（原文见 git history）。
> 锚点：论文 `ISEDA2027/4_llm_pretrain.tex` `fig:data-mix` = **`figure*` 三饼图**（S1 74/19/7 · S2 40/40/20 · Decay instr60/agentic12/web22/math4/code2）· 切换点 ~350k · `latexmk -pdf` 0 error。

---

> 📦 **§用户令 · 2026-11-18 14:2x（排查 .12 分词任务 + 分词任务 .12/.29 分机）✅ 已交付**（原文见 git history）。
> 常驻结论：**分词任务必须 .12/.29 分机**，不得让 data 自家分词抢占 pretrain 训练 CPU；无用僵尸分词进程可清理（先确认无未完成 shard）。

---

> 📦 **§已交付（原文归档）· 2026-11-18 S2 blend 排除研究 / 2026-11-17 v2 报告纠错 / 2026-11-17 下载优先级** → `ARCHIVE_OPERATOR_DATA.md`（搜索「S2 blend 排除研究」）。
> - **S2 是否排除 S1 已训数据**：已由 v3/v4/v5 迭代收口（现行路线 = **F 自定义改造**，见顶部令）；shard 级排除不可行（S1 已用全部 shard）、样本级排除需改源码、完全换源无 Web 替代。
> - **时间口径（随 iter 滚动更新）**：350k 切换点 ≈ 2026-11-28；700k 终点 ≈ 2026-12-26。
> - **下载/落盘常驻**：S2 预训练源（MegaMath-web / Nemotron-CC-Math / finemath）优先；`stack-v3-train` 仅 train 15.9TB（🚫 full 113.7TB、🚫 the-stack-v2）；SFT/RL 小集穿插空闲带宽；`/nas_user` 可用 **≥5TB** 红线随时检查。

---

### ✅ 用户令 · 2026-11-13 18:5x（ETA 审计）· ✅ 已确认 → 原文归档 `ARCHIVE_OPERATOR_DATA.md`「§用户令·2026-11-13 ETA审计」；结论：本次下载 3.546TB（非15.9TB），剩余1.195TB，ETA保守~14.7h，StepC护栏已修复。

---

> 📦 **用户令 · 2026-11-13b（分词数据搬/nas_user+下载后分词）· ✅ 已完成** → 原文归档 `ARCHIVE_OPERATOR_DATA.md`「§用户令·2026-11-13b」；结论：926GB已分词数据搬至/nas_user，全量stack-v3下载+分词完成，DATA_MAPPING.md已更新。

---

> 📦 **用户令 · 2026-11-13a（stack-v3-train全量下载/nas_user）· ✅ 已完成** → 原文归档 `ARCHIVE_OPERATOR_DATA.md`「§用户令·2026-11-13a」；结论：2TB已挪/nas_user，全量下载完成，/nas_inference源已清理，DATA_MAPPING.md已更新。

---

### 📦 归档指针 · 2026-11-11 ~ 11-12 三条已交付令（原文见 `ARCHIVE_OPERATOR_DATA.md`）
- **11-12 EDA 脚本价值分析** → V1~828 文件/~0.01B tok、V2~6854/~0.04B tok、V3~139518；Tcl 唯一显著命中 39.2% / SKILL 未检出 / PyAether 0；报告 `reports/report_data_stackv3_eda_script_value_zh.html`
- **11-12 stack-v3-train 2TB 分词** → 4600/4600 shard DONE（245.8B tok / 926GB）；rerun 40 shard 0 ERR；产物已搬 `/nas_user`
- **11-11 vision 图文对** → 归因 + 25 源盘点 + Top5；报告 `reports/report_vision_textpair_sourcing_zh.html`


### 🧭 工作约定（常驻 · 中性表述，替代旧「收尾铁律／体积规程／归档纪律／报告纪律」四段）

1. **每轮收尾**：体积自检 → `MEMORY` 写一行心跳 → 当日日报一行 →
   `git add <本线文件>`（**不用 `-A`**，共享副本上别把别线在途改动卷进提交）→ `commit + push` →
   `git status -sb` 应干净、`git log -1` 时间戳 = 本轮。
2. **体积**：本任务书与 `MEMORY` 各自 **≤32KB**（40KB 为硬上限）；超了就把**已闭合**的段落原文搬进本线
   `ARCHIVE_*.md`、留 1 行指针。**尚未交付的运维令留在正文**，搬完当轮继续把它做完。
3. **报告**：默认不新开文件——维护本线既定的固定报告（原地覆盖）；
   只有**用户点名**或**里程碑**才新增，文件名写里程碑；产物一律落 `reports/`。
4. **边界**：只写本线文件与目录；跨线需要改动时先在自己的 MEMORY 里记一行，再交给对应线。
5. **数字与证据**：结论要能追到落盘文件（路径/行号/命令输出）；取不到就标 `TODO/BLOCKED`，不要估。

> 📦 §运维令 2026-11-10 08:1x（更新论文数据节：淡化源名+双饼图）**已撤回**（用户 11-10 改令：改由 opencode 直接执行，data 不再承接）。需要时再读。

### 📌 常驻 · 论文观察日报（research 线产出 · 2026-11-07 用户令）

> 索引：`doc/personal-watch/run/research/daily/index.html`｜最新一期：`doc/personal-watch/run/research/daily/<日期>.html`
> 更新：每日 06:00 / 18:00（本地时区）。每期含「对各线的可执行建议」节，覆盖 pretrain / vision / harness / data / zhulong / designflow。
> 用法：每次唤醒 `git pull` 后先看索引最新一期；若「本线建议」有相关条目 -> 纳入本轮计划，并在心跳注明「来自 research 日报 <日期>」；无相关条目则忽略，不影响既有排期。
> 定位：仅作输入参考、不构成新指令；与本任务书冲突时以本任务书为准。

### 📦 归档指针 · 2026-11-07 10:10「stack-v3-train 正式放行」· ✅ 已交付（2TB / 7 批 / 4600 parquet / 0 inc / ROI 复盘有价值 / 97.6% 独特）。原文见 `ARCHIVE_OPERATOR_DATA.md`

> **现行口径（不必回读原文）**：
> - **授权范围**：`HuggingFaceCode/stack-v3-train` **仅 train 分片**（🚫 full 113.7TB）；总量红线 2TB；每批 ≤300GB，逐批实测/校验/回填后 commit 再起下一批；`/nas_user` 余量 ≥5T 不足则暂停报运维
> - **"优质"判定**：Python（含 PyAether/EDA 工具链）> C/C++ > Verilog/SV > Tcl > Makefile/CMake/Shell/Bazel；剔除 minified / generated / vendored / test fixture / 纯配置大文件 / 单文件 >1MB 生成物；剔除无 license / 星数极低 / 空仓库 / 纯文档仓库
> - **每批必交付**：`du -sb` 字节 + 文件数 + `.incomplete` 数 + 语言分布与 token 估算（给方法）+ 过滤命中数 + `DATA_MAPPING.md` 增行
> - **2TB 完成后要复盘**：每 TB 的 token / 独特性 / 与 UltraData-Code L2/L3 重叠度（抽样 1 万文件估 n-gram）；**2TB 不是要"下满"，够用即停**
> - `the-stack-v2` 仍**禁下**；其余单集 <1TB 按 ROI 自排

---


### 📦 归档指针 · 2026-11-07 08:5x「代码语料放行 stack-v3-train」· ✅ 已交付（ROI表+8源25.14GB+stack-v3调研+2TB全下+ROI复盘）。现行要点：`the-stack-v2` 🚫禁下；`stack-v3-train` 仅 train 15.9TB（🚫 full 113.7TB）；其它单集 <1TB 按 ROI 自排；code 补料属**低压力背景任务**（用户：有也行无也行、不急、不挤 S1 带宽）。原文见 ARCHIVE「归档块 · 2026-11-11」

> 📦 **归档指针 · 2026-10-31 ~ 11-04 五条旧令**（原文见 `ARCHIVE_OPERATOR_DATA.md`）：11-04 B 类 agentic 下载 12/12 落地 78.73GiB ｜ 11-04 RL+数学+agentic 调研 + 复杂推理+代码 SFT 调研 → `report_data_reasoning_code_sft_survey_zh.html`(79KB)+`report_data_rl_math_survey_zh.html`(38KB)，口径=只调研不下载、真去 hf.co 核实、奖励信号单列、与盘上 12 源去重 ｜ 11-04 A 类长上下文下载 ｜ 11-04 85M 确认 ｜ 10-31 长上下文+agentic 调研 → `report_data_lc_agentic_survey_zh.html`(117KB)，decay-B 闸门 = `en_v1_4` 里 ≥32K 仅 2.52% token、≥128K 仅 0.03%，目标 ≥20%/≥1%
### ⚖️ 口径仲裁（2026-10-25 13:3x · **与下文任何旧条冲突时，一律以本表为准**）
| 冲突点 | 旧说法 | **现在按这个做** |
|---|---|---|
| `env14_*` / `/nas_env/full_*`「不碰」 | 12:5x 块末写「不碰原件」 | 「不碰」= **不删 / 不改 / 不移动 / 不复制**；**允许**建 hardlink（同盘 env14）与 symlink（跨盘 `/nas_env`）用于新布局 |
| 报告能不能改 | 13:2x「停止一切报告工作」 | **结构冻结**（1 个 `<table>`、6 列、无解读段）；**内容允许**随实测更新——即按新 `tok_dir` 重跑生成器 |
| 新增分词落哪 | 11:0x「落 `baize-data/text/`」 | **一律落 `baize-data/tokenized/<镜像下载路径>/`**；`text/` 不再新增任何文件 |
| 前缀命名 | 11:0x `ufw_en_*` / `ultrax_*` | 12:5x 表为准：`ufw_en_s*` / `ufw_l1hq_s*` / `ufw_zh_s*` / `ultrax_aicc_s*` |
| 并发 | 2026-10-18「32 或 64 核」 | 12:5x 为准：**96/144/192/224 四档各 60s 标定**，取拐点，`workers=min(拐点,200)`，`nice -n 5` |
| 提交方式 | 收尾铁律「🚫 不用 `git add -A`」 | **已放开**：白名单 = `run/**` + `reports/**`；必要时允许 `-A`（仅本线路径） |
| 收尾铁律/体积 | 旧：≤32KB 必归档、`git add` 只许 8 个路径 | **已放开**：≤40KB 直接干活；体积**永不**优先于交付；归档只在 >40KB 时做 |
| 下载白名单 | 旧表：只许下 2 个源 | 只约束**新增下载**；**不约束**本轮分词与目录整理 |
| 目录命名 | 12:5x「路径镜像 HF 下载目录」写死 | **目录名不重要**：分词后允许自由改名；硬要求 = 映射表能一一对上且校验通过 |
| 盘点交付物 | 报告 HTML 为必交付 | **`run/data/DATA_MAPPING.md`（Markdown）为单一事实源**；HTML 报告 = 按需由 md 生成，不是必交付 |
| 32 uncovered shard | 待人工裁决（长期挂账、阻塞感） | **不阻塞**：映射表单列「未映射」节，逐条写证据与建议；未批准不许删 |

### [已归档] §运维令·2026-10-25 13:2x（停止一切报告工作，只做布局+分词两件事）**已完成**（布局 7896810a3、分词 94/131 在跑、报告已验收）-> 原文归档到 `run/ARCHIVE_OPERATOR_DATA.md`。需要时再读。

> 📦 §运维令·2026-10-25 12:5x（本轮执行顺序：①已分词布局镜像hardlink/symlink ②未分词4源开跑224核）已归档 → run/ARCHIVE_OPERATOR_DATA.md；**结论**：①布局DONE(tokenized/镜像10目录/815shard/INDEX.tsv)+②分词DONE 131/131(09:43:35,1.18T/4.05TB)；口径仲裁表(本文件下方)仍为活口径不归档。需要时再读。


> 📦 **归档指针 · 2026-10-25 三条旧令**（均已在 `run/ARCHIVE_OPERATOR_DATA.md`）：
> - **11:0x「重盘盘点 + 未分词开跑」** → 已被 12:5x 令取代。要点：224 核是上限不是指标；分词器 `tokenizer_eod`（vocab 129,281 / pad 129,408）；产物落 `baize-data/tokenized/<镜像下载路径>/`；每前缀必须有 manifest；`setsid` 后台。
> - **10:3x「删不可对应产物」** → 已执行完毕：判定 110 shard，删 78（被 `full_*` 覆盖，3.69 TiB）+ 删 32（无法产物级对应，1.91 TiB），`baize-data/text/` 现 110 shard / 8.93 TB。
> - **08:0x「重写报告 v2」** → 已闭合，被 12:5x 令取代。

> 📄 **报告格式常驻规程（2026-10-24 用户令）**：**所有报告一律用中文 HTML**（单文件自包含、无外链/CDN），除非用户另行指定；🚫 不用 `.md` / `.pdf` / 纯文本顶替。

> 📦 **归档指针 · 2026-10-17 ~ 10-23 六条旧令**（原文均已在 `run/ARCHIVE_OPERATOR_DATA.md` 或对应 daily）：
> - **10-23 22:1x**：代理走 92.25 + hf.co 直连；迁移铁律 = `rsync -a` 不用 `mv`、校验 shard+字节一致才删源、先建软链接、`/nas_env` 余量 ≥ 数据×1.1
> - **10-21 04:0x**：MiniCPM5 全量分词完成（574 shards / 1056.36B tokens / 4.24TB），env14 亦完成（110/110 / 8.88TB）
> - **10-20 15:5x**：en_v1_4 下载恢复完成
> - **10-18 21:0x**：env14 全量分词 110/110 完成（2238.14B tokens / 8.93TB）；"32 或 64 核"限速口径已被 10-25 的 96–224 四档标定取代
> - **10-18 10:2x**：git push 修复（需剥离 HF 代理：`env -u http_proxy -u https_proxy git push`）
> - **10-17**：本线 `/tmp` 残留清理完成

### 🧹 运维总则 · 2026-10-18（禁令作用域清理）
- **保留（全局有效）**：不伪造、不泄密、不杀健康训练、不覆盖他线产物、不绕过验证/实名/风控。
- **降级为局部**：旧块里的"等运维许可 / 不重启 / 暂停 / 不开跑 / 不碰 X"只在**该块任务**内有效；与最新用户令或最新任务块冲突时，**以最新块为准**。
- **已闭合旧块**不再作为禁令来源；唤醒时按各线体积规程归档到 `ARCHIVE_*`，不要让它继续占用 prompt。

### 🆕 运维指令 · 2026-10-15（⬇️ **补下 `UltraData-RL-2609`** + 复核 SFT-2605）· 用户直令 · 最高优先

> 📦 **已归档（2026-10-18 运维滚动，原文未改）** → `run/ARCHIVE_OPERATOR_DATA.md`「§运维指令·2026-10-15（补下 RL-2609 + 复核 SFT-2605）」。
> **结论**：RL-2609 已下满并逐文件字节自校通过（20 jsonl / 174.75 GiB）；SFT-2605 复核通过（1504 jsonl / 0 incomplete），🚫 不需重下。需要时再读。


> **用户令（2026-10-15）**：「data：验证一下 `UltraData-SFT-2605`、`UltraData-RL-2609` 是否真的没有，没有就重新下载。」

### 🆕 运维指令 · 2026-10-14（▶️ 恢复全部 4 路下载 · 断点续传）· 用户直令 · 最高优先> 📦 **已归档（2026-10-18 运维滚动，原文未改）** → `run/ARCHIVE_OPERATOR_DATA.md`「§运维指令·2026-10-14（恢复全部 4 路下载·断点续传）」。
> **结论**：WebMix-38M / InternVL-SA1B / wit_base 已下满；en_v1_4 由 2026-10-18（.23 + hf-mirror 续传）接管。需要时再读。

### 🆕 运维指令 · 2026-10-14（💾 新增下载落盘位置 `/nas_env`）· 用户直令 · 常驻> 📦 **已归档（2026-10-18 运维滚动，原文未改）** → `run/ARCHIVE_OPERATOR_DATA.md`「§2026-10-14（新增落盘位置 `/nas_env`）」。常驻口径不变：`/nas_env` 仍为合法落盘地（仅用于新增下载）。需要时再读。

### 🆕 运维指令 · 2026-10-13（⏸ 暂停 85M + 📥 下载 HF 图文对 TOP-5 中「未下载」的 4 个 · 落 `/nas_inference` 或 `/nas_user` 的 datasets（🚫 不放 `/nas_train`））· 用户直令 · 最高优先
> 📦 已闭合（TOP-5 4 路均下完；85M 仍暂停）→ 原文 `daily-memories-data/2026-10-13.md`。

### 🧭 运维规程 · 2026-10-06（【agent 归档 MEMORY + 任务书】 —— 由你自己滚，不再由运维代劳）· 常驻

> 📦 §运维规程·agent归档（2026-10-06）已归档 → run/ARCHIVE_OPERATOR_DATA.md；结论：agent自滚MEMORY+任务书,判据≤32KB/红线40KB,做法=只搬迁留指针（与「体积维护规程」同口径）。需要时再读。


### 🆕 运维口径 · 2026-10-05（你的 shell 被剥了代理 ⇒ 一切「外网不可达」先按本口径显式带 proxy 复测）

> 📦 §proxy口径·定位与反证段（2026-10-05）已归档 → run/ARCHIVE_OPERATOR_DATA.md；结论：loop剥代理致外网不可达是预期→外网命令显式带proxy(见下方用法)。需要时再读。
> 🔧 正确用法（🚫 不要去改 loop 的剥代理，改了会让网关 403）：凡访问外网的那一条命令，自己显式带上代理（内网 hub / 网关 / `ssh 10.239.2.29|.12` 都不要带）：
> ```bash
> P=http://172.19.92.25:13128                          # `.29` 的代理（见 ~/.bashrc:140）；在 `.12` 上请用你自己 ~/.bashrc 里的那个值
> https_proxy=$P http_proxy=$P git fetch origin        # git 拉
> https_proxy=$P http_proxy=$P git push origin main    # git 推（本地已 ahead 的提交这样就上去了）
> python -m pip install --proxy $P --index-url https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com <pkg>
> ```
> 🚫 装包别动共享 py310 env（P-9.8 arm B 崩溃即「共享 env 被污染」所致；P-9.9 现在还在跑）→ 用 `--target` 或独立 venv，起服时补 `PYTHONPATH`。

> 📦 §运维指令 · 2026-10-05（分卡协调 GPU2-7）已归档 → run/ARCHIVE_OPERATOR_DATA.md；结论：GPU2-7 归 data、配比实验已开工。需要时再读。

## 📊 进度快照（每次唤醒必须更新，供远程巡检）

> 固定格式写在 `MEMORY_DATA.md` 最顶部，便于运维一条命令读到全局状态。

```
PHASE:        <当前阶段>
已完成:       <阶段清单>
当前动作:     <本次唤醒在做什么>
下一步:       <下次唤醒要做什么>
阻塞:         <无 / 具体阻塞 + 需要运维做什么>
ERROR_COUNT:  <n>
```

⚠️ `WAITING` 只写在 `MEMORY_DATA.md` 的顶部单独一行（`baize_data_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它来决定睡眠时长）。
绝不要在正文、快照或流水里再出现以 `WAITING:` 开头的行——否则会误触发 30 分钟长睡。
（pretrain loop 就是因为正文里出现了一句 `WAITING: **1**` 的散文而被误匹配，一直在长睡。）

运维巡检方式：外部运维通过 `git pull` 读取 `MEMORY_DATA.md` 顶部 + `DATA_LEDGER.md` + `CONTAMINATION_CHECK.md` 即可掌握进度；不需要登录服务器。

---

> 📦 §0「当前主攻」+ §0.6「R4阶段 P-8 数据配方」（2026-10-02）已归档 → run/ARCHIVE_DATA_SPEC_HISTORY.md；结论：R/R2 调研完成、配比实验已改道为小代理+BO（见运维指令区改道方案块）。需要时再读。
---
## 1. 任务目标

把已在盘上的原始语料，变成训练可直接消费、配比正确、且不污染评测集的形式。产出五类（见方案文档 §2.2）：

1. 通用文本 stable 主体（mcore `.bin/.idx`）
2. 退火混合源（code / math）　~~EDA~~ ← 🚫 已取消（运维指令区 ②；与评测集同源，无意义）
3. 多模态训练集（webdataset tar）
4. 多模态 held-out 评估集
5. 污染隔离白/黑名单 + 校验脚本（红线，P0）

上游方案文档（先读它）：`doc/BaiZe-ISEDA2027/BAIZE_DATA_PREP_PLAN.html`
时间线约束：ISEDA 2027 投稿截止 ≈ 2027-02-01；本任务必须在 2026-11 底前可交接（见方案 §6）。

> 注意本任务的定位：瓶颈是算力窗口不是数据量（方案 §2.1）。
> 所以不要把精力花在"下载/切分更多数据"上，而要花在质量、配比、格式可用性、隔离上。

> 📦 §1.1「数据落盘地图」已归档 → run/ARCHIVE_DATA_SPEC_HISTORY.md；结论：实测数据位置详见 DATA_LEDGER.md。需要时再读。

> 📦 §2「阶段与推荐执行顺序」已归档 → run/ARCHIVE_DATA_SPEC_HISTORY.md；结论：R/phase0/phase5 完成，当前主攻=配比实验（见运维指令区）。需要时再读。

## 3. 红线：污染隔离（违反则全部下游结论作废）

🚨 `EDA-Eval-PyAether` 的 158 个任务内容（`prompt` / `entry_point` / `test` 断言；注：v20260311 版无 `canonical_solution` 字段，见 DATA_LEDGER §1.3）
绝对不能进入任何训练集。 改写/paraphrase 也不洗白。

- ✅ 允许入训练集：PyAether / SKILL 的 API 参考文档（它是任务的"来源材料"）
- ❌ 禁止入训练集：评测任务的 prompt、函数名、参考解、断言代码，及其改写版
- 机制必须包含：① 黑名单指纹 ② 训练集侧扫描 ③ 阈值写明可复现 ④ SFT 语料同闸 ⑤ 独立报告
- 同一条规则适用于多模态 held-out 评估集（如 `eval5k`）：与训练集不同源 + 跨集去重比对

评测集本体路径（用于建黑名单，只读，绝不写入任何训�
