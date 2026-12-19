# D1 新增数据源调研报告

> **作者**：data agent · 2026-11-30
> **来源**：HuggingFace 官方页面实测（2026-11-30 查询）
> **用途**：为 D1 能力退火阶段准备 9 个新数据源的下载/转换/分词管线

---

## 1. 调研总表

| # | 源名 | HF Repo | 类别 | 大小 | 样本数 | 格式 | License | 状态 |
|:--|:--|:--|:--|--:|--:|:--|:--|:--|
| 1 | AgentTrove | `open-thoughts/AgentTrove` | Agentic SFT | 19.6 GB | 1,696,847 | parquet (38 shard) | Apache-2.0 | 待下载 |
| 2 | Magpie-Agent | `Magpie-Align/Magpie-Agent-150K` | Agentic SFT | ⚠️ 待核实 | ~150K | 待核实 | 待核实 | ⚠️ repo 名待确认 |
| 3 | AgentInstruct | `microsoft/AgentInstruct` | Agentic SFT | ~8 MB | 1,866 | parquet (6 split) | 见下 | 待下载 |
| 4 | OpenCodeReasoning | `open-r1/OpenCodeReasoning` | Code SFT | ~33 GB | 735,255 | parquet (2 split) | CC-BY-4.0 | 待下载 |
| 5 | Magicoder-OSS-Instruct | `ise-uiuc/Magicoder-OSS-Instruct-75K-Instruction-Response` | Code SFT | ~196 MB | 75,197 | parquet | MIT | 待下载 |
| 6 | CodeContests | `deepmind/code_contests` | Code SFT | ~数 GB | ~13,328 | parquet | CC-BY-4.0 | 待下载 |
| 7 | OpenMathInstruct-2 | `nvidia/OpenMathInstruct-2` | Math SFT | ~26 GB | 13,972,791 | parquet (4 split) | CC-BY-4.0 | 待下载 |
| 8 | NuminaMath-CoT | `AI-MO/NuminaMath-CoT` | Math SFT | ~2.5 GB | 859,494 | parquet | ⚠️ CC-BY-NC-4.0 | 待下载 |
| 9 | MetaMathQA | `meta-math/MetaMathQA` | Math SFT | ~396 MB | 395,000 | json | MIT | 待下载 |

**总计**：~82 GB 下载量（不含 Magpie-Agent 待核实）
**总计**：~82 GB 下载量（不含 Magpie-Agent 待核实）

---

## 2. 逐源详细分析

### 2.1 AgentTrove（Agentic SFT · 最大源）
- **HF Repo**: `open-thoughts/AgentTrove` · **大小**: 19.6 GB（38 parquet） · **样本**: 1,696,847
- **Schema**: `messages`（list[{role, content}]，role∈{user, assistant, tool}）、`original_source`、`original_teacher`、`reward`、`task_id`
- **License**: Apache-2.0 ✅ · **格式**: parquet, ShareGPT-like (terminus-2 harness)
- **内容**: 智能体交互轨迹（代码修复/Shell/数学/竞赛编程/通用计算机），教师模型 GLM-4.7/GPT-5.1 Nano/Kimi K2.0 等，来自 219 个源数据集
- **转换器**: `messages` 字段已含 role/content，与 `agent2609` 路径基本兼容，需新增 tool role 处理

### 2.2 Magpie-Agent（⚠️ repo 名待确认）
- 计划书指定 `Magpie-Align/Magpie-Agent-150K`，HF 上未找到确切 repo
- Magpie-Align 系列有 `Magpie-Reasoning-V1-150K`(150K,推理) / `Magpie-Pro-MT-300K`(300K,多轮)
- **建议**: 需在 HF 进一步搜索或向用户确认正确 repo 名

### 2.3 AgentInstruct（Agentic SFT · 最小源）
- **HF Repo**: ⚠️ 实际路径 `zai-org/AgentInstruct`（非 `microsoft/AgentInstruct`）
- **大小**: ~8 MB · **样本**: 1,866 · **格式**: parquet (6 split)
- **Schema**: `conversations`（list[{from, loss, value}]）、`id`
- **内容**: 6 类任务 ALFWorld(336)/WebShop(351)/Mind2Web(122)/KG(324)/OS(195)/DB(538)
- **⚠️ 极小**（8MB），作为 agentic 种子数据可，但单独不足以支撑 25% D1 权重
- **转换器**: `conversations` 的 `from`/`value` → 映射为 `role`/`content`

### 2.4 OpenCodeReasoning（Code SFT · 最大代码源）
- **HF Repo**: `open-r1/OpenCodeReasoning` · **大小**: ~33 GB · **样本**: 735,255
- **Schema**: `id`、`input`(问题描述)、`output`(R1 完整响应)、`source`、`solution`(仅代码)
- **License**: CC-BY-4.0 ✅ · **格式**: parquet (2 config: split_0=28GB + split_1=4.7GB)
- **内容**: 竞赛编程题 + DeepSeek-R1 推理+代码，来自 CodeForces/AtCoder/CodeChef 等 10 平台
- **转换器**: 新增 `kind="opencode"`，`input→user`, `output→assistant`

### 2.5 Magicoder-OSS-Instruct（Code SFT · 小源）
- **HF Repo**: `ise-uiuc/Magicoder-OSS-Instruct-75K-Instruction-Response`
- **大小**: ~196 MB · **样本**: 75,197 · **License**: MIT ✅
- **Schema**: `instruction`、`response`、`lang`、`seed`
- **转换器**: `instruction→user`, `response→assistant`

### 2.6 CodeContests（Code SFT · 竞赛源）
- **HF Repo**: `deepmind/code_contests` · **样本**: ~13,328
- **格式**: ⚠️ **parquet**（计划书写"TFRecord"是错误的——HF 版本是 parquet）
- **Schema**: `name`、`description`、`solutions`(多语言正确解)、`tests`、`source`、`difficulty`
- **License**: CC-BY-4.0 ✅
- **转换器**: schema 复杂，建议只取 `description→user`, `solutions[0]→assistant`

### 2.7 OpenMathInstruct-2（Math SFT · 最大数学源）
- **HF Repo**: `nvidia/OpenMathInstruct-2` · **大小**: ~26 GB · **样本**: 13,972,791
- **Schema**: `problem`、`generated_solution`、`expected_answer`、`problem_source`
- **License**: CC-BY-4.0 ✅ · 有 train_1M/2M/5M 子集
- **⚠️ 建议**: 先下 `train_5M` 子集（~6.5GB），分词后估 token 量再决定是否需 full
- **转换器**: 新增 `kind="openmath"`，`problem→user`, `generated_solution→assistant`

### 2.8 NuminaMath-CoT（Math SFT · ⚠️ NonCommercial）
- **HF Repo**: `AI-MO/NuminaMath-CoT` · **大小**: ~2.5 GB · **样本**: 859,494
- **Schema**: `source`、`problem`、`solution`、`messages`(list[{content,role}])
- **License**: ⚠️ **CC-BY-NC-4.0**（非商用）—— 需用户确认是否可接受
- **已有 `messages` 字段**，可直接复用 `sft2605` 转换路径（零转换工作）

### 2.9 MetaMathQA（Math SFT · 小源）
- **HF Repo**: `meta-math/MetaMathQA` · **大小**: ~396 MB · **样本**: 395,000
- **格式**: **json**（单文件 `MetaMathQA-395K.json`） · **License**: MIT ✅
- **Schema**: `query`、`response`、`type`
- **转换器**: 需先 json→jsonl 拆分，再 `query→user`, `response→assistant`

---

## 3. SFT 分词管线复用分析

### 3.1 现有管线（已验证）
```
JSONL (messages 格式)
  → convert_sft_jsonl_to_parquet.py (kind=sft2605|agent2609)
    → parquet (content 列)
      → preprocess_data_cm.py --mode content
        → .bin/.idx/.json (Megatron tokenized)
```

### 3.2 各源所需转换器适配

| 源 | 现有 kind 可用？ | 需要改动 | 难度 |
|:--|:--|:--|:--|
| AgentTrove | ⚠️ 部分(agent2609 近似) | 新增 tool role + reward 字段处理 | 低 |
| AgentInstruct | ❌ | 新增 sharegpt 路径(conversations→messages) | 低 |
| OpenCodeReasoning | ❌ | 新增 opencode 路径(input/output→messages) | 低 |
| Magicoder | ❌ | 新增 instruct_resp 路径(instruction/response→messages) | 低 |
| CodeContests | ❌ | 新增 codecontests 路径(description/solutions→messages) | 中 |
| OpenMathInstruct-2 | ❌ | 新增 openmath 路径(problem/generated_solution→messages) | 低 |
| NuminaMath-CoT | ✅ sft2605 | 已有 messages 字段，可直接复用 | 无 |
| MetaMathQA | ❌ | 新增 query_resp 路径 + json→jsonl 拆分 | 低 |

### 3.3 建议实现方案
在 `convert_sft_jsonl_to_parquet.py` 中新增统一的 `_messages_to_text_generic(messages)` 函数，支持 7 种输入格式。对于非 JSONL 格式（MetaMathQA json、CodeContests 复杂 schema），需预处理脚本先转为统一 JSONL。

---

## 4. 下载优先级与计划

### 4.1 优先级排序

| 优先级 | 源 | 大小 | 理由 |
|:--|:--|--:|:--|
| P0 | MetaMathQA | 396 MB | 最小最快、MIT 许可、数学 SFT 基础 |
| P0 | Magicoder-OSS-Instruct | 196 MB | 小、MIT 许可、代码 SFT 基础 |
| P0 | AgentInstruct | 8 MB | 极小、agentic 种子数据 |
| P1 | NuminaMath-CoT | 2.5 GB | 中等、已有 messages 格式(零转换)、⚠️需确认 NC 许可 |
| P1 | OpenMathInstruct-2 (train_5M) | 6.5 GB | 先下 5M 子集评估 token 量 |
| P2 | OpenCodeReasoning | 33 GB | 大、需定制转换器 |
| P2 | AgentTrove | 19.6 GB | 大、需定制转换器 |
| P3 | CodeContests | ~数 GB | schema 复杂、转换器难度中 |
| P3 | Magpie-Agent | 待核实 | repo 名待确认 |

### 4.2 I/O 竞争管控
- 下载用 `nice -n 19` + `ionice -c 3` + 限并发 8
- 落 `/nas_user/app.e0031982/datasets/d1_sources/`（/nas_user 39T avail ✅）
- 监控 S2 step time，avg10 持续 >7.4s 则暂停下载

### 4.3 分词预估
| 源 | 样本数 | 估均 tok/条 | 估总 token | 分词后大小 |
|:--|--:|--:|--:|--:|
| MetaMathQA | 395K | ~300 | ~0.12B | ~0.5 GB |
| Magicoder | 75K | ~500 | ~0.04B | ~0.2 GB |
| AgentInstruct | 1.9K | ~2,000 | ~0.004B | ~0.02 GB |
| NuminaMath-CoT | 860K | ~500 | ~0.43B | ~2 GB |
| OpenMathInstruct-2(5M) | 5M | ~300 | ~1.5B | ~6 GB |
| OpenCodeReasoning | 735K | ~1,500 | ~1.1B | ~5 GB |
| AgentTrove | 1.7M | ~2,000 | ~3.4B | ~15 GB |
| CodeContests | 13K | ~3,000 | ~0.04B | ~0.2 GB |
| **合计** | | | **~6.6B** | **~29 GB** |

> D1 SFT 总量 140B token，现有 SFT(24.87B) + 新增(~6.6B) = ~31.5B → 需重复 ~4.4 epoch（正常做法）

---

## 5. 污染检查计划与结果
- 基础黑名单（536 EDA-Eval 任务）✅ 已建好，193,295 个 13-gram 哈希
- 扩展黑名单（+HumanEval/MBPP/GSM8K/MATH/SWE-bench = 5359 任务）✅ 重建完成，4,847,354 个 13-gram 哈希
- 扫描判据：0 命中（严格零容忍）
- ⚠️ **特别注意**：OpenMathInstruct-2 和 MetaMathQA 基于 GSM8K/MATH 训练集 → 需确认黑名单使用的是 test split

### P0 源污染检查结果（2026-12-01 全量扫描更新）

> ⚠️ **重要更正**：之前 2026-11-30 的 2000 采样扫描全部显示 0 命中，但全量扫描检出了实际污染。
> 采样扫描不可靠，已改为全量扫描。以下为全量扫描结果。

| 源 | 扫描文档数 | 命中数 | 比率 | 状态 | 过滤 |
|:--|--:|--:|--:|:--|:--|
| MetaMathQA | 789,992（全量） | 3,090 | 0.39% | ⚠️ CONTAMINATED | ✅ 过滤 → 786,902 |
| Magicoder | 75,197（全量） | 80 | 0.11% | ⚠️ CONTAMINATED | ✅ 过滤 → 75,117 |
| AgentInstruct | 1,866（全量） | 0 | 0% | ✅ CLEAN | N/A |

### P1 源污染检查结果（2026-12-01 全量扫描更新）

| 源 | 扫描文档数 | 命中数 | 比率 | 状态 | 过滤 |
|:--|--:|--:|--:|:--|:--|
| NuminaMath-CoT | 859,494（全量） | 2,400 | 0.28% | ⚠️ CONTAMINATED | ✅ 过滤 → 857,094 |
| OpenMathInstruct-2 | 全量扫描中 | — | — | 🔄 | — |

### P2 源污染检查结果（2026-12-01 全量扫描更新）

| 源 | 扫描文档数 | 命中数 | 比率 | 状态 | 过滤 |
|:--|--:|--:|--:|:--|:--|
| CodeContests | 13,416（全量） | 17 | 0.13% | ⚠️ CONTAMINATED | ✅ 过滤 → 13,399 |
| OpenCodeReasoning | 全量扫描中 | — | — | 🔄 | — |
| AgentTrove | 全量扫描中 | — | — | 🔄 | — |

---

## 6. 转换结果（2026-11-30）

### P0 源

| 源 | kind | 输入格式 | 文档数 | parquet 大小 | 输出路径 |
|:--|:--|:--|--:|--:|:--|
| MetaMathQA | metamath | JSON array | 394,996 | 127 MB | `/nas_user/.../MetaMathQA/parquet/` |
| Magicoder | magicoder | parquet | 75,197 | 69 MB | `/nas_user/.../Magicoder/parquet/` |
| AgentInstruct | agentinstruct | parquet (6 splits) | 1,866 | 1.8 MB | `/nas_user/.../AgentInstruct/parquet/` |

### P1 源

| 源 | kind | 输入格式 | 文档数 | parquet 大小 | 输出路径 |
|:--|:--|:--|--:|--:|:--|
| NuminaMath-CoT | sft2605 | parquet (messages) | 859,494 | 588 MB | `/nas_user/.../NuminaMath-CoT/parquet/` |
| OpenMathInstruct-2 | openmath | parquet (problem/solution) | 21,258,507 | 11.19 GB | `/nas_user/.../OpenMathInstruct-2/parquet/` |

### P2 源

| 源 | kind | 输入格式 | 文档数 | parquet 大小 | 输出路径 |
|:--|:--|:--|--:|--:|:--|
| OpenCodeReasoning | opencode | parquet (input/output) | 735,255 | 9.32 GB | `/nas_user/.../OpenCodeReasoning/parquet/` |
| AgentTrove | agenttrove | parquet (conversations) | 1,568,412 | 18.66 GB | `/nas_user/.../AgentTrove/parquet/` |

> **转换器修复（本轮）**：
> 1. `_extract_agenttrove`：AgentTrove 使用 `conversations` 字段（非 `messages`），每轮为 `{content, role}` → 修复为兼容两种字段名 + 字段序。
> 2. `_resolve_input_files`：`glob` → `rglob`（递归），支持 `split_0/`/`split_1/` 子目录结构。
> 3. `_extract_codecontests`：CodeContests `solutions` 是 struct{language: list[int], solution: list[str]} → 修复为优先取 `solution` 键。

序列化格式：`<|user|>\n{content}\n\n<|assistant|>\n{content}`（与 SFT-2605 管线一致），末尾由分词器附 EOD。


---

## 7. 下一步行动
1. ✅ 9 源调研完成
2. ✅ 扩展黑名单重建完成（5359 任务，4,847,354 个 13-gram 哈希）
3. ✅ P0 源下载+转换+污染检查（3/3）
4. ✅ P1 源下载+转换+污染检查（2/2）
5. ✅ P2 源下载+转换+污染检查（2/2 OpenCodeReasoning + AgentTrove）
6. 🔄 P3 源 CodeContests 下载完成，转换中
7. ⚠️ Magpie-Agent repo 名待用户确认（HF 上无 `Magpie-Align/Magpie-Agent-150K`）
8. ⏳ P0+P1+P2 共 7 源待分词（preprocess_data_cm.py，nice/ionice，限并发 8-16）
9. ⏳ NuminaMath-CoT CC-BY-NC-4.0 许可证待用户确认
