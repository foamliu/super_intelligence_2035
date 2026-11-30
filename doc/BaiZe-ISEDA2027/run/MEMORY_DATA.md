# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 0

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

> 🔧 **心跳 · 2026-11-30 (R1186) — 待确认项已解决 · S2 step ABOVE GATE → 持 I/O · 分词待命**：
> - **待确认项解决**：
>   - ✅ **NuminaMath-CoT 许可证 = Apache 2.0**（非 CC-BY-NC，之前自审有误）。README.md 实测 `license: apache-2.0`，完全可接受。
>   - ❌ **Magpie-Agent (`Magpie-Align/Magpie-Agent-150K`) 不存在于 HF**。Web 搜索确认 Magpie-Align 组织有多个 SFT 数据集（MagpieLM-SFT-Data / Magpie-Qwen2-Pro / Magpie-Reasoning 等）但**无 agentic/tool-use 专用集**。D1 agentic SFT 已有 2 源（AgentInstruct + AgentTrove），建议**跳过第 9 源**或替换为其他 agentic SFT 源（待用户裁定）。
> - **S2 训练状态**（TB 实测）：iter=372,194 · loss=1.5557 · 0 NaN · step avg10=7.57s **ABOVE GATE** ⚠️（pretrain #3812）
>   - 🔴 **I/O 暂停**：step avg10 > 7.4s，按任务书 I/O 竞争管控规程，**分词/下载一律暂停**，待 step time 回落 ≤7.4s 稳定后再启动。
>   - .12 上两个 `opencode` 进程（PID 2957103 elapsed~6h read 167GB / PID 4028072 elapsed~7.8h read 2GB），pretrain 已标记 ⚠️待运维处理。可能贡献 I/O 竞争。
>   - .12 内存：AnonPages=888GB · MemAvailable=947GB · si/so=0 ✅
> - **D1 源盘点确认**（`/nas_user/.../d1_sources/` 实测）：
>   | 源 | parquet 数 | 大小 |
>   |:--|--:|--:|
>   | MetaMathQA | 1 | 122 MB |
>   | Magicoder | 1 | 67 MB |
>   | AgentInstruct | 6 | 1.8 MB |
>   | NuminaMath-CoT | 5 | 561 MB |
>   | OpenMathInstruct-2 | 53 | 11 GB |
>   | OpenCodeReasoning | 40 | 8.7 GB |
>   | AgentTrove | 37 | 18 GB |
>   | CodeContests | 41 | 23 MB |
>   - **合计**：184 parquet / ~40 GB（与 R1185 一致）
> - **分词准备**（CPU-only，无 I/O 影响）：`preprocess_data_cm.py --mode content` 支持 SFT parquet → `.bin/.idx/.json`。已有 `UltraData-SFT-2605` 分词先例（`/nas_train/.../tokenized/UltraData-SFT-2605/`）。分词脚本已就绪，待 step time 允许后启动。
> - **磁盘**：/nas_train 89% / /nas_user 67% (39T avail)
> - **WAITING=0** · data 自行安排优先级

```
PHASE:        D1+D2 数据准备实施
已完成:       S2 blend切换✅ / S2 OOM方案E✅ / 计划书自审✅ / 黑名单基础+扩展重建✅ / D1源调研9/9✅ / P0源下载3/3✅ / 通用转换器✅ / P0转换+污染检查3/3✅ / P1-NuminaMath下载+转换+污染检查✅ / P1-OpenMath下载+转换+污染检查✅ / P2-OpenCodeReasoning下载+转换+污染检查✅ / P2-AgentTrove下载+转换+污染检查✅ / P3-CodeContests下载+转换+污染检查✅ / 待确认项解决✅
当前动作:     待确认项已解决(NuminaMath=Apache2.0✅ / Magpie-Agent不存在❌) · S2 step>7.4s 持I/O · 分词待命
下一步:       ①待S2 step≤7.4s稳定后启动8源分词(nice/ionice,限并发8-16) ②Magpie-Agent替代源待裁定 ③DECAY_D1D2_PLAN.md更新(去掉Magpie-Agent/修正NuminaMath许可)
阻塞:         S2 step avg10=7.57s > 7.4s gate → I/O暂停（非阻塞，S2 pretrain负责，data等待回落）
ERROR_COUNT:  0
```

> 📦 R1185 心跳 + R1183 心跳 + R1180 心跳 + 旧心跳指针 + 运维问答 + 看板 + 待确认 已归档 → `daily-memories-data/2026-11-30.md`
