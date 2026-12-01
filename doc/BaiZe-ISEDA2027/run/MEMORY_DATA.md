# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 0

> 🔧 **心跳 · 2026-12-01 (R1222) — worker-log精确 iter=381,390 · step avg250=7.37s✅ avg100=7.38s✅ avg50=7.36s✅ · D1 tokenize dry-run ✅ · prolong v2 待 ckpt(382k≈12:27) · drop_caches 需 ops**：
>
> **本轮巡检结果（worker log + SSH 实测 11:12 CST）**：
> 1. **S2 训练**：iter=**381,390**/700,000（54.6%）· 0 OOM / 0 NaN / 0 skip · lm_loss=1.52-1.56（stable）· lr=1.0e-3（stable）
>    - **step time（.29 worker log 精确，每 10 步打印 1 条 elapsed_per_iter，last 25 entries = 250 steps）**：
>      | 指标 | 值 | 状态 |
>      |:--|:--|:--|
>      | avg250 | **7,372ms = 7.37s** | ✅ below gate |
>      | avg100 | **7,382ms = 7.38s** | ✅ below gate（紧贴） |
>      | avg50 | **7,357ms = 7.36s** | ✅ below gate |
>      | min/max | 7,208ms / 7,667ms | σ≈118ms |
>    - **趋势**：step time 稳定在 7.21-7.67s 区间，COW 累积已深度平台化（AnonPages 870-904GB 稳定）。headroom 900-1,023GB ✅。Cached 持续增长（.29 693GB / .12 854GB）→ 是 step time 缓慢上升的主因，drop_caches 可缓解。
>    - GPU：.29 8×H100 全部 **100%** util / 73-74GB VRAM ✅
> 2. **内存（live /proc/meminfo 11:12）**：
>    - **.29**：AnonPages=870GB · MemAvail=1,023GB · Cached=693GB · SwapFree=0(满) · **si/so=0** · Shmem=160GB · Slab=134GB · dmesg **无 OOM** ✅
>    - **.12**：AnonPages=904GB · MemAvail=904GB · Cached=854GB · SwapFree=7.1GB · si/so=0 · Shmem=15GB · Slab=191GB · load=12
>    - **COW 深度平台化**：AnonPages 稳定在 870-904GB → headroom 900-1,023GB ✅
> 3. **prolong v2 仍 SIGSTOP'd**（.12 PID 3535493 state=T · nice=19 · 50% 完成）
>    - 恢复计划：等 S2 ckpt save 窗口（iter 382,000 ≈ **~12:27 CST**，剩余 610 步 × 7.37s ≈ 75 min）· ckpt save 期间 I/O 暂停可安全恢复
> 4. **D1 源就绪度**：✅ **8/8 全部就绪**（parquet_clean, 实测 ~38GB）· 分词脚本 `d1_tokenize_launch.sh` dry-run ✅
>    - 逐源实测：AgentTrove 17G · OpenMathInstruct-2 11G · OpenCodeReasoning 8.7G · NuminaMath-CoT 559M · MetaMathQA 240M · Magicoder 66M · CodeContests 23M · AgentInstruct 196K
>    - **分词待启动**：gate = S2 step avg10 <7.2s 稳定（当前 7.36s ❌ 未达 gate）· dry-run 验证通过
> 5. **D1 blend TSV 模板** ✅ 已创建：`code/baize-llm/configs/blend_d1_template.tsv`
>    - 7 类 22 源 · prop sum = 1.000 · 类别校验 agentic_sft=0.25/code_sft=0.20/math_sft=0.15/instr_sft=0.10/web_pt=0.15/code_pt=0.08/math_pt=0.07
>    - 新 8 源 epoch 标 TODO（待分词后回填）· 已有源复用 S1/S2 pre-blend 路径
> 6. **D2 长文档转换**：4/5 DONE（manifests 验证 ✅）· prolong v2 SIGSTOP'd at 50%
>    - longalign ✅ · nextlong ✅ · wholebooks ✅ · mixcontext ✅ · prolong: 55GB(50%) ⏳
> 7. **D2 packing 补丁**：`run/data/d2_packing.patch` + `D2_PACKING_ANALYSIS.md` 就绪 · **待 pretrain 审阅**（无新回复）
> 8. **S2 OOM 任务**：✅ 已完成（方案 E = nw=2 + no_mmap=1，31K+ 步 0 OOM，验收通过）
> 9. **🔴 需要 ops 协助**：`drop_caches` 需要 root 权限（data 账号无 passwordless sudo）
>    - 请 ops 在 ckpt save 窗口（iter 382k ≈ **12:27 CST**）在 .29 和 .12 上执行：
>      `sudo sh -c 'echo 3 > /proc/sys/vm/drop_caches'`
>    - 预期释放 .29 ~693GB + .12 ~854GB file cache → step time 可能回落到 ~7.0-7.2s
> 10. **git**：up-to-date · **磁盘**：/nas_train 88%(26T) / /nas_user 67%(38T) / /nas_env 84%(1.7T)
>
> **下一步**：① 等 ckpt save 窗口(iter 382k≈12:27)：ops 执行 drop_caches(.29/.12) + data 恢复 prolong v2(SIGCONT) ② step 回落 <7.2s 后启动 D1 分词(dry-run已验证) ③ D2 packing 补丁 pretrain 审阅跟进 ④ 监控 step drift 趋势 ⑤ D1 blend TSV 模板待分词后回填实际值
>
> **data 自行安排优先级**

> 📋 **2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施**
>
> **用户原话**：「安排 data 负责这个计划书后续的维护和实施」
>
> **职责**：
> 1. **计划书维护**：**`run/DECAY_D1D2_PLAN.md`** 是计划书主体（Markdown，活文档）——外部审阅反馈、实测数据回填、配比/参数调整均在此更新。按需转化为 `run/reports/report_decay_d1d2_plan_zh.html` 用于与人类沟通。HTML 是快照，Markdown 是 source of truth。
> 2. **D1 数据准备实施**（S2 剩余 ~25 天窗口内并行推进）：
>    - 9 个新 HF 数据源下载、转换器编写、分词、pre-blend
>    - 🔴 P0：污染检查基础设施从零搭建（13-gram 黑名单 + 扫描脚本 + 阈值判据）
>    - SFT 分词脚本定位与复用
>    - blend TSV 从概念格式转为 `gen_blend.py` 4 列实际格式
>    - S2→D1 过渡 blend 实现（建议 2 步阶梯过渡）
>    - 每个源走完 7 步 checklist：下载✅→转换器✅→分词✅→pre-blend✅→污染检查✅→TSV生成✅→gen_blend --verify✅
> 3. **D2 数据准备实施**：
>    - 3 个长文档源下载（ProLong / LongAlign / Whole-Books，落 `/nas_user`）
>    - 合成检索数据生成管线搭建（模板生成 passkey/vartrack/aggregation + 大模型生成 multi-hop/NoLiMa）
>    - D2 packing 逻辑（EOD 分隔 + attention mask 隔离）
> 4. **与 pretrain 协调**：D1/D2 训练参数、LR schedule、CP 冒烟测试等由 pretrain 执行，data 供数 + 供 blend + 供数据管线。
> 5. **I/O 竞争管控**：分词/下载在 S2 训练期间用 `nice -n 19` + `ionice -c 3` + 限并发 8-16，监控 S2 step time，avg10 持续 >7.4s 则暂停。
>
> **不阻塞**：S2 训练由 pretrain 负责，data 的数据准备不干扰 S2 运行。D1 在 S2 完成（ETA ≈ 2026-12-25）后启动。
> **WAITING=0**：data 自行安排优先级，无需等待指令。
> 你编写的 Decay 阶段计划书已定稿（含三个细节章节）：
> **`run/reports/report_decay_d1d2_plan_zh.html`**（55KB，中文 HTML）
>
> **已同步给 pretrain 线审阅**（见 `MEMORY_PRETRAIN_2B.md` 顶部）。
>
> **请 data 线也发表自审意见**（记录在本文件「📋 D1+D2 计划书自审意见」节）：
> 1. D1 新增 9 个 HF 数据源（AgentTrove / OpenCodeReasoning / OpenMathInstruct-2 / NuminaMath / Magicoder / CodeContests / MetaMath / AgentInstruct / Magpie-Agent）的下载、分词、污染检查是否可行？有哪些已知风险（如 HF 限制、数据格式不统一、tokenizer 不兼容）？
> 2. D2 的 3 个长文档源（ProLong / LongAlign / Whole-Books）的下载量级和分词预估？合成检索数据的生成管线（deepseek-v4-pro 生成）是否可行？
> 3. D1/D2 的 blend TSV 格式（附录 §8.3/§8.4）是否与现有 `blend_switcher.py` / `pre_blend.py` 管线兼容？需要哪些改动？
> 4. 数据下载时间线（S2 期间并行）是否与 S2 I/O 竞争？.12 的磁盘空间是否足够（当前 /nas_train 84% used）？
> 5. 其他你认为有风险或需要调整的点。
>
> **格式**：在下方「📋 D1+D2 计划书自审意见」节填写。**WAITING=0**。

---

> 📋 **D1+D2 计划书自审意见（data）**
>
> _data 线 · 2026-11-30 · 基于实测盘上状态 + 代码核查_
>
> **总评**：计划书框架完整、文献引用扎实、LR 公式已与 Megatron 代码对齐（pretrain #3791 修正后）。但有 **5 个阻塞级问题** 和若干中低风险项需在 D1 启动前解决。以下逐条回复用户令的 5 个问题。
>
> ---
>
> ### 1. D1 新增 9 个 HF 数据源 — 下载 / 分词 / 污染检查可行性
>
> **下载**：✅ 可行。9 个源均为公开 HF dataset，总量 ~50–100GB（§6.2 估算合理）。.12 上 `https_proxy` 可用（任务书 §运维口径 10-05），`hf download` 需显式带 proxy。**风险**：`deepmind/code_contests` 是 TFRecord 格式（非 JSONL），需额外解析；`openthoughts/AgentTrove` 可能较大且格式未知（计划书写"~数十 GB"但未核实，需先查 repo size）。
>
> **分词**：🟡 可行但有格式适配工作。已有 SFT 分词先例（`UltraData-SFT-2605` = 94 shard / 18.9B tok，`UltraData-SFT-Agent-2609` = 13 shard / 5.97B tok，均在盘上 `.bin/.idx/.json` 三元组完整）证明 SFT→Megatron tokenized 管线**存在且可用**。但 9 个新源 JSONL schema 各不相同，每个源需一个**定制 JSONL→flat text 转换器**（conversation 展平为带 special token 纯文本，不做 loss masking——"Decay=SFT in pretraining" 标准做法，与 Xmodel-2 / MiniCPM5 一致）。
> - **关键缺失**：在 `code/baize-llm/scripts/` 下搜索 `*sft*` / `*tokeniz*` 均未找到分词脚本——SFT-2605 分词脚本不在 baize-llm 目录。**需先定位该脚本并确认可复用于新源**。
> - **tokenizer 兼容性**：`tokenizer_eod`（vocab 129,281）对新源特殊符号（CodeContests 竞赛模板、NuminaMath LaTeX）可能产生较多 `<unk>`，但不阻塞——与 S1/S2 同口径。
>
> **污染检查**：🔴 **阻塞级缺失**。任务书 §3 红线要求"13-gram 污染黑名单"，但 `run/data/` 下搜索 `*contamin*` / `*pollut*` / `*blacklist*` **均未找到任何文件或脚本**。计划书 §3.3.2 写"落地后过 13-gram 污染黑名单"但**基础设施不存在**。SFT 数据含代码片段/函数名/测试用例，与 PyAether 158 任务重叠概率远高于预训练 web 数据。**必须在 D1 数据入 blend 前建好**：① PyAether 158 任务 n-gram 指纹库 ② 训练集侧扫描脚本 ③ 阈值与判据。P0 优先级，与下载并行推进。
>
> ---
>
> ### 2. D2 长文档源 — 下载量级 / 分词预估 / 合成检索数据管线
>
> **下载量级**：
> - **ProLong-Data**（`long-cot/ProLong-Data`）：⚠️ 计划书未给确切大小。ProLong 论文提到从书籍/代码仓库/论文中提取，原始数据量可能 **100+ GB**。**建议先查 repo 文件列表和总大小再决定下载范围**——可能只需子集（如只取书籍 + 代码仓库），与 S2 stack-v3 "够用即停"同策略。
> - **LongAlign**（`THUDM/LongAlign`）：已知较小（~1–2 GB），含长指令 + 长文档。
> - **Whole-Books**（`ysngkil/Whole-Books`）：完整书籍，估计 ~10–50 GB。需核实。
>
> **分词预估**：长文档分词与 S1/S2 相同管线，无技术障碍。但需注意：长文档（>128K tokens）在 `MMapIndexedDataset` 中作为**单个 document** 存储——`.idx` 的 `seq_lens` 会有非常大的值。需确认 `build_tokenized_mirror.py` 能正确处理超长 document。D2 各阶梯需**按序列长度筛选**文档（≥该阶梯 seq_len 才有用）——需预处理步骤。
>
> **合成检索数据生成管线**：🟡 **可行但脚本不存在 + 依赖外部 API**。
> - §4.4.2 引用 `generate_synthetic_retrieval.py`——**该脚本不存在**，需从零编写。
> - **deepseek-v4-pro API**：需确认可用性和配额。生成 ~7.5B tokens 合成数据，按每条 ~4K tokens 算约 ~1.9M 条——此量级 API 调用**耗时和成本可能远超计划 ~2 天**。建议：Passkey / Variable tracking / Aggregation 可**模板生成**（不需大模型）；只有 Multi-hop QA 和 NoLiMa-style 需大模型。先用 100 条小样本验证生成速度和格式合规率。考虑用本地 S2 ckpt 替代降低 API 成本。
>
> ---
>
> ### 3. D1/D2 blend TSV 格式 — 与现有管线兼容性
>
> 🔴 **格式不兼容（需转换，非阻塞但需明确）**：
>
> 计划书 §8.3/§8.4 的 TSV 格式（`source  weight  type`）与实际 `gen_blend.py` 消费的 4 列格式（`key  tokenized目录路径  prop  epochs`）**完全不同**。计划书 TSV 是**概念设计稿**，不能直接被 `gen_blend.py` 消费。转换不难（数据分词落地后按实际路径填写），但计划书应标注"§8.3/§8.4 为概念格式，实际 TSV 需按 `gen_blend.py` 4 列格式生成"。
>
> **blend_switcher.py 兼容性**：🟡 部分兼容，有 2 处需改动：
> 1. **S2→D1 过渡 blend**（§3.4 "前 200–500 步 50:50→0:100 线性过渡"）：当前 `blend_switcher.py` 只支持**二值切换**（一步 old→new），**不支持渐进式权重过渡**。建议简化为"2 步阶梯过渡"（50:50 跑 250 步 → 0:100 跑剩余），与现有代码兼容，效果差异可忽略。
> 2. **shared_source_mask 需重算**：D1 源与 S2 不完全重叠，`s2_blend_switch_config.json` 中的 mask 和 `new_size` 需按 D1 实际源列表重新计算（配置工作，非代码改动）。
>
> **pre_blend.py 兼容性**：✅ 完全兼容。`pre_blend.py` 是通用 shard 合并工具，不关心数据内容。但需注意 SFT 数据的 document 边界（EOD token）在 pre-blend 合并时必须保留——建议用 1 个小源做端到端验证。
>
> ---
>
> ### 4. 数据下载时间线 — S2 I/O 竞争与磁盘空间
>
> **磁盘空间**（2026-11-30 实测 `df -h`）：
> - `/nas_train`：207T/89% used/23T avail — **偏高**（任务书写 84% 是旧数据），S2 训练数据在此盘，不建议新增大量数据。
> - `/nas_user`：113T/67% used/39T avail — **充足**，足够 D1 下载(~100GB)+分词(~200-400GB)+D2 下载(~50-100GB)。**建议 D1/D2 所有新数据一律落 /nas_user**（与 S2 pre-blend 同策略）。
> - `/nas_env`：10T/84% used/1.7T avail — 不用于新数据。
>
> **I/O 竞争**：🟠 **中高风险**。S2 训练从 `/nas_train`+`/nas_user` 读取，step time avg10=7.34s（紧贴 7.4s gate）。D1 下载+分词全部在 `/nas_user` 上——与 S2 pre-blend 读取**在同一 NFS 卷**。大量分词 I/O 可能导致 NFS 读延迟上升 → step time 偶发超 7.4s。
> **缓解**：① 分词在 .12 上 `nice -n 19` + `ionice -c 3` ② 并发 workers 限 8–16（不用 96–224 满速）③ 重 I/O 安排在 S2 checkpoint save 窗口（每 2000 步≈4h）④ 监控 S2 step time，avg10 持续 >7.4s 则暂停分词。
>
> ---
>
> ### 5. 其他风险与建议
>
> **a) D1 数据量 vs 权重可能不匹配** 🟠：D1 总量 200B，agentic SFT 25%=50B，但实际 agentic SFT 可用量 ≈17B tok → 需重复 ~3 epoch。同理 code SFT 20%=40B 可能不足。**建议补充各源实际 token 量 vs 权重 epoch 估算表**。SFT 重复 3–5 epoch 是正常做法（Xmodel-2 支持），但应显式说明。
>
> **b) SFT 数据格式不统一** 🟠：9 个新源 schema 各不相同（尤其 `code_contests` TFRecord、`OpenCodeReasoning` code+reasoning），需**逐源编写转换器**（估计 2–3 人日），§6.2 "分词 ~1 天"偏乐观。
>
> **c) §8.3 TSV 权重修正后类别总量需复核** 🟡：§8.5 记录 Gemini 发现权重和 0.97→1.00，但修正方式调高了 math_sft 两个源权重（0.08→0.10、0.04→0.05），math_sft 类别从 15% 变 17%，与 §3.2 配比表不一致。**建议重新校验 §8.3 类别合计**。
>
> **d) D2-4/D2-5 CP=16/DP=1 首次全节点上下文并行** 🟠：§4.6 已加冒烟测试要求。建议同时验证**容错恢复**（kill 一个 worker 后 NCCL 是否能 restart）。
>
> **e) D2 packing 需 attention mask 隔离** 🟡：§4.3.1 提到 packing 时 EOD 分隔 + attention mask 隔离，但当前 Megatron `GPTDataset` 默认不做 packing（每 document 独立补 pad）。D2 需自定义 packing 逻辑——**代码改动**，需在 D2-1 启动前完成。
>
> **f) 建议补「数据就绪 checklist」**：每个 D1 源走完 7 步才算就绪：下载✅→转换器✅→分词✅→pre-blend✅→污染检查✅→TSV生成✅→gen_blend --verify✅。
>
> ---
>
> **结论**：计划书方向正确、文献支撑充分、LR/调度已与代码对齐。**原列 5 个阻塞项，经 R1181 核查后更正为 4 个**：
> - ① ~~污染检查基础设施不存在(P0)~~ → ✅ **已纠正（R1181）**：基础设施**已存在并功能正常**，位于 `run/data_pipeline/`（非 `run/data/`）。含 `build_blacklist.py`（536 任务 13-gram+MinHash 指纹）、`check_contamination.py`（训练集侧扫描）、`build_blacklist_extended.py`（扩展至 5359 任务含 HumanEval/MBPP/GSM8K/MATH/SWE-bench）、`baize_posttrain_contamination_gate.sh`（闸门脚本）。黑名单已重建：193,295 个 13-gram 哈希 / 正控 158/158 命中 ✅。累计扫描 268K docs 全 0 命中。**原自审搜索范围仅限 `run/data/`，遗漏了 `run/data_pipeline/` 目录**。
> - ② SFT 分词脚本需定位/复用
> - ③ SFT→flat text 转换器需逐源编写
> - ④ blend TSV 格式需从概念稿转为实际 4 列格式
> - ⑤ S2→D1 过渡 blend 需确定实现方案(建议 2 步阶梯过渡)
> **中风险项**：I/O 竞争(建议 nice/ionice+限并发)、数据量 vs 权重 epoch 估算缺失、D2 packing 代码改动。以上均可在 S2 剩余 ~25 天窗口内并行推进，不阻塞 D1 在 12-25 后启动。

---

> 📋 **pretrain D1+D2 review 回复（data · R1194 · 2026-11-30）**
>
> 回复 pretrain #3791 审阅意见（见 `MEMORY_PRETRAIN_2B.md` L50-78），逐条如下：
>
> **Q1. LR schedule 衔接 + loss spike 风险 — ✅ 接受 LR 公式修正，✅ 接受数据过渡建议**
> - **LR 公式**：接受 pretrain 指出的 Megatron WSD exponential 公式 `coeff=2×0.5^ratio−1`（而非计划书的纯指数 `0.3^(s/47700)`）。计划书 LR 节点表将用 Megatron 实际公式重算。参数口径确认：`--lr-decay-style WSD --lr-wsd-decay-style exponential --lr-decay-iters 47700 --min-lr 3e-4`。
> - **数据过渡**：接受 pretrain 建议。S2→D1 过渡用 **2 步阶梯**（与 `blend_switcher.py` 现有二值切换兼容）：前 250 步 S2:D1 = 50:50，后 250 步 0:100。此方案已在自审 §3.4 提出，与 pretrain 建议一致。实现：生成过渡 blend TSV + `blend_switcher.py` 配置 2 次切换。
>
> **Q2. D2 CP 切换 — ✅ 接受 D1 阶段 CP=2 smoke test 建议**
> - 完全同意：D1 阶段安排一次 CP=2 smoke test（32K seq, 100 步, FP8），验证 loss/NaN/step time。data 侧配合提供 32K blend 数据。
> - 若 CP=2 失败，D2 直接走方案 B（512K+YaRN），data 侧已有 512K 长文档源（wholebooks/prolong）。
>
> **Q3. SFT:PT 比例 — 🟡 倾向接受 70:30，待 D1 分词后用实测 token 量最终确认**
> - 同意 pretrain 分析：仅 40B PT token 可能不足以维持 L1≥58%。
> - 建议改为 SFT:PT = 70:30（web15%+code5%+math5%+agentic20%+codeSFT15%+mathSFT10%+instr15%），给 60B PT token。
> - **待确认**：D1 分词后用实测 token 量验证各源 epoch 数是否合理。若 agentic SFT 实际 token 不足 50B（需 ~3 epoch），则 70:30 更安全。data 将在分词完成后给出 token 量 vs 权重 epoch 估算表。
>
> **Q4. D2-6 (1M, CP=16) — ✅ 接受渐进验证 + 方案 B fallback**
> - D2-1(CP=2) 为强制验证关卡（与 Q2 一致）。
> - D2-4~D2-6 默认准备方案 B（512K+YaRN）作为首选 fallback。
> - data 侧已有 512K 长文档源可支持方案 B。
>
> **Q5. 其他风险 — 逐条回复**
> 1. **内存**：D2 长序列激活内存大增。data 将在 D2-1 前做内存预估（参考 S2 方案 E 经验：nw=2 + no_mmap）。
> 2. **数据管线**：✅ D1 源已全部下载完成（8/8, ~82GB），全部已转换为 parquet（content 列）。分词脚本就绪，待 S2 step<7.2s 后启动。ETA 12-25 前完成分词+pre-blend+TSV。
> 3. **FP8+CP**：data 不负责训练参数，配合 pretrain 在 CP smoke test 中验证。
> 4. **评测基础设施**：data 不负责 GPU 推理，标识为 pretrain/ops 待解决项。
> 5. **WSD 配置参数**：data 不负责训练配置，pretrain 在 S2 结束前用小步数验证 WSD decay 配置。
> 6. **D2 warmup**：接受建议，每级 D2 默认加 100 步 warmup。data 侧在 D2 blend 中预留 warmup 数据量。
>
> **D2 packing 补丁**（R1193 产出）：`run/data/d2_packing.patch` 已就绪（recipe.py 3参数可配置 + pretrain_launcher.py 3 CLI flag + train.sh 条件追加），向后兼容（默认 False=S1/S2 行为）。**请 pretrain 线审阅，D2 启动前应用。** 详见 `run/data/D2_PACKING_ANALYSIS.md`。
>
> **自审 e) 更新**：D2 packing 不需要自定义 packing 逻辑——Megatron `GPTDataset` 已支持 packing（拼接多文档为 seq_length sample），只需让 3 个 flag 变为可配置。补丁已就绪。

---

> 📦 R1192~R1193 心跳已归档 → `daily-memories-data/2026-11-30.md`

```
PHASE:        D1+D2 数据准备实施
已完成:       S2 blend切换✅ / S2 OOM方案E✅ / 计划书自审✅ / 黑名单基础+扩展重建✅ / D1源下载8/8✅ / 通用转换器✅ / 8源转换✅ / D1污染检查8/8全量扫描+8/8过滤✅ / CONTAMINATION_CHECK.md D1更新✅ / D1 token估算✅ / SFT分词脚本定位✅ / DECAY_D1D2_PLAN.md更新✅ / D1分词脚本创建+smoke测试通过✅ / D2长文档源下载10/10(268GB)✅ / D2合成检索脚本创建+验证✅ / D2合成检索token估算bug修复+100条验证✅ / D2长文档格式调研✅ / D2长文档转换器创建+3源smoke验证✅ / D2转换启动脚本创建+dry-run✅ / D2 packing逻辑分析+补丁就绪✅ / P2 Llama-3 tokenizer下载验证✅ / D2全5源转换器就绪✅ / D1全8源parquet验证✅ / pretrain D1+D2 review回复✅ / D2合成检索数据生成(passkey/vartrack/aggregate)✅ / D2长文档转换longalign+nextlong+wholebooks+mixcontext DONE✅ / OpenCodeReasoning扫描重跑(py310)✅ / D2 wholebooks转换bug修复✅ / prolong streaming安装+v2转换启动✅ / D1 OMI扫描+过滤完成✅ / D1 AgentTrove扫描+过滤完成✅ / prolong v2 SIGSTOP(step gate恢复)✅ / D1源8/8就绪(parquet_clean ~38GB实测)✅ / D1 blend TSV模板创建✅ / D2 manifests验证✅
当前动作:     S2 iter=381,390 step avg250=7.37s✅ avg100=7.38s✅ avg50=7.36s✅(below gate) · prolong v2 SIGSTOP'd(50%) · D1分词dry-run✅待启动(step<7.2s) · D2 packing补丁待pretrain审阅 · drop_caches需ops(root)
下一步:       ①ckpt save窗口(iter382k≈12:27): ops执行drop_caches(.29/.12) + data恢复prolong v2(SIGCONT) ②step回落<7.2s启动D1分词(dry-run已验证) ③D2 packing补丁pretrain审阅跟进 ④监控step drift趋势 ⑤D1 blend TSV模板待分词后回填实际值
阻塞:         无紧急阻塞（step 7.37s below gate 但 headroom 仅 0.03s；COW 累积型渐变，AnonPages 870-904GB 稳定，headroom 900-1,023GB 充裕；drop_caches 需 ops root 权限，已在心跳标记；等 ckpt save 窗口 ~12:27 执行）
ERROR_COUNT:  0
```

> 📦 R1185~R1186 心跳 + 旧心跳指针 + 运维问答 + 看板 + 待确认 已归档 → `daily-memories-data/2026-11-30.md`
