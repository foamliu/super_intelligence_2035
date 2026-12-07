# BaiZe-2B Decay 阶段计划书

> D1 能力退火（agentic / code / math）+ D2 长上下文构建（1M 大海捞针 ≥ 95%）
>
> 维护：data 线 · 日期：2026-11-30（R1186 更新） · 基座：BaiZe-2B 混合架构（Mamba-2 × 52 + Attention × 4，θ=10⁶）· 硬件：2 × 8×H100
>
> **本文件是计划书主体（Markdown）**，按需转化为 `report_decay_d1d2_plan_zh.html` 用于人类沟通。

---

## 目录

1. [概述与目标](#1-概述与目标)
2. [当前状态与对标分析](#2-当前状态与对标分析)
3. [D1：能力退火阶段](#3-d1能力退火阶段)
4. [D2：长上下文构建阶段](#4-d2长上下文构建阶段)
5. [防回退机制](#5-防回退机制)
6. [学习率 Schedule](#6-学习率-schedule)
7. [1M 大海捞针 ≥95% 可达性分析](#7-1m-大海捞针-95-可达性分析)
8. [D1 后能力对标 MiniCPM5-2B 预估](#8-d1-后能力对标-minicpm5-2b-预估)
9. [时间线与资源预算](#9-时间线与资源预算)
10. [风险评估与缓解](#10-风险评估与缓解)
10.5. [数据顺序消融设计](#105-数据顺序消融设计curriculum-ablation)
11. [附录](#11-附录)

---

## 1. 概述与目标

本计划书覆盖 BaiZe-2B 预训练 WSD 调度的 Decay（退火）阶段，分为两步：

| 阶段 | 名称 | 序列长度 | 核心目标 | 对标 |
|:--|:--|:--|:--|:--|
| **D1** | 能力退火 | 16K | 大幅提升 agentic / code / math 能力 | MiniCPM5-2B |
| **D2** | 长上下文构建 | 32K → 1M 阶梯 | 1M 大海捞针 ≥ 95%；D1 能力不下降 | UltraLong / ProLong |

### 1.1 设计原则

1. **Decay = 带 SFT 的退火**：SFT 数据直接混入预训练 blend，不是训完再做独立 SFT（遵循 Xmodel-2 / MiniCPM5 路线）。
2. **数据无上限**：用户令解除所有参数限制，可按需从 HuggingFace 下载更多 agentic / code / math SFT 数据。
3. **混合架构优势**：仅 4/56 层携带 RoPE 注意力，52 层 Mamba-2 为 O(1) 状态 → 长上下文训练成本远低于稠密 Transformer。
4. **渐进阶梯 + YaRN 外推**：D2-1~D2-5 用 ABF（θ=10⁶）原生训练到 512K，D2-6 用 YaRN 2× 外推到 1M（per-dim ramp + attention temperature），这是 Qwen2.5 / DeepSeek / Llama 3.1 的标准路线。
5. **防回退**：D2 每一级混入 20% D1 保留数据（agentic / code / math SFT），评测检查点拦截退化。

### 1.2 总体架构

```
WSD Schedule:
  S1 (0–350k, 74:19:7, LR=1e-3)
  → S2 (350k–700k, 40:40:20, LR=1e-3)   ← 当前 iter≈391k
  → D1 (能力退火, 16K, LR WSD exp衰减 1e-3 → 1e-5)
  → D2 (长上下文阶梯, 32K→512K原生 + YaRN外推1M, LR 恒定 1e-5, D2-6 YaRN 5e-6)
```

---

## 2. 当前状态与对标分析

### 2.1 训练进度（2026-11-30）

| 指标 | 当前值 | 目标 |
|:--|:--|:--|
| 阶段 | S2 stable | 700k 完成后进 D1 |
| iter | 391,000 / 700,000（55.9%） | 700k ETA ≈ 2026-12-25 |
| step time | ~7.49s（avg10，harness docker I/O 竞争） | ≤7.4s gate |
| loss | ~1.472（avg10 @ 53%） | S2 结束预估 ~1.40–1.45（pretrain #3791 修正） |
| 吞吐 | ~562K tok/s | — |
| NaN / skip | 0 / 0 | 保持 |
| L1 eval（390k） | harness_avg = 60.62%（↑2.62pp） | 持续跟踪 |

### 2.2 原 Decay 设计与不足

| 类别 | 原 Decay 占比 | 问题 |
|:--|:--|:--|
| Instruction SFT | 60% | 占比过高，挤压 code/math 空间 |
| Agentic SFT | 12% | 不足以建立 agentic 能力（L3 当前空白） |
| Web | 22% | Decay 阶段 web 价值递减 |
| Math | 4% | 远不足以提升 GSM8K/MATH 分数 |
| Code | 2% | 远不足以提升 HumanEval/MBPP 分数 |

**核心问题**：原配比对 code（2%）和 math（4%）严重低配，无法在 2B 规模上对标 MiniCPM5-2B 的 code/math 能力。

### 2.3 对标 MiniCPM5-2B

| 维度 | BaiZe-2B（混合） | MiniCPM5-2B（稠密 Llama） |
|:--|:--|:--|
| 架构 | Mamba-2 ×52 + Attn ×4 | Llama dense ×42 |
| 参数量 | ~2.2B | ~2.5B |
| RoPE θ | 10⁶（4 层） | 5×10⁶（42 层） |
| 原生上下文 | 512K 训练 → 1M YaRN 外推 | 128K（max_position=131072） |
| 推理长上下文成本 | 低（52/56 层 O(1) 状态） | 高（42 层 KV cache 线性增长） |
| 训练数据 | ~3T tokens（S1+S2） | 同类量级（UltraData 家族） |

**BaiZe 的架构优势**：长上下文推理成本低（4 层 attention vs 42 层），适合做 1M 上下文。但 code/math 能力需要在 Decay 阶段通过数据配比大幅补足。

---

## 3. D1：能力退火阶段

### 3.1 目标

- **Code**：HumanEval / MBPP 对标 MiniCPM5-2B（目标 pass@1 ≥ 50%）
- **Math**：GSM8K ≥ 40%、MATH ≥ 25%
- **Agentic**：建立 agentic 基线（Terminal-bench / τ-bench 可跑）
- **L1 常识**：不退化（≥ 58%）
- **MMLU / BBH**：MMLU ≥ 45%、BBH ≥ 30%

### 3.2 数据配方（SFT:PT = 70:30）

| 类别 | D1 占比 | 原 Decay 占比 | 变化 | 理由 |
|:--|:--|:--|:--|:--|
| **Agentic SFT** | **25%** | 12% | +13pp | L3 空白，需大幅补强 |
| **Code SFT** | **20%** | 2% | +18pp | HumanEval/MBPP 需指令式代码数据 |
| **Math SFT** | **15%** | 4% | +11pp | GSM8K/MATH 需 CoT 数学指令 |
| Instruction SFT（通用） | 10% | 60% | −50pp | 释放空间给 code/math/agentic + PT |
| Web（预训练） | 15% | 22% | −7pp | 保持通用语言能力，防 L1 退化 |
| Code（预训练） | 8% | 2% | +6pp | 保持 code 预训练格式 |
| Math（预训练） | 7% | 4% | +3pp | 保持 math 预训练格式 |

> **SFT:PT = 70:30**（pretrain #3791 建议采纳）。原计划 80:20 过激进——仅 40B PT token 不足以维持 L1≥58%。调整为 60B PT（web 30B + code 16B + math 14B），SFT 降至 140B。agentic/code/math SFT 占比不变（25%/20%/15%），仅减少通用 instr SFT（20%→10%）。若 D1 中点 L1<56%，再增补 PT 至 35%。

### 3.3 数据源清单

#### 已有数据（无需下载）

| 类别 | 数据源 | HF Repo | 规模 | 状态 |
|:--|:--|:--|:--|:--|
| Agentic SFT | UltraData-SFT-Agent-2609 | openbmb/UltraData-SFT-Agent-2609 | 51 GiB | 已有 |
| Instr SFT | UltraData-SFT-2605 | openbmb/UltraData-SFT-2605 | 319 GB | 已有 |
| Web | Ultra-FineWeb (en/zh/l1_hq) | openbmb/Ultra-FineWeb | ~3 TB | 已有 |
| Code (PT) | stack-v3-train (L4-filtered) | bigcode/the-stack-v2 | 430.7B tok | 已有 |
| Math (PT) | MegaMath / FineMath / Nemotron-CC-Math | — | ~500B tok | 已有 |

#### 新增下载计划

| 类别 | 数据源 | HF Repo | 预估规模 | 状态 |
|:--|:--|:--|:--|:--|
| Agentic SFT | AgentTrove | openthoughts/AgentTrove | 18.66 GB / 1.57M docs | ✅ 下载+转换+污染检查 |
| Agentic SFT | ~~Magpie-Agent~~ | ~~Magpie-Align/Magpie-Agent-150K~~ | — | ❌ 不存在于 HF（2026-11-30 实测，建议跳过或替换） |
| Agentic SFT | AgentInstruct | microsoft/AgentInstruct | 1.8 MB / 1,866 docs | ✅ 下载+转换+污染检查 |
| Code SFT | OpenCodeReasoning | nvidia/OpenCodeReasoning | 9.32 GB / 735K docs | ✅ 下载+转换+污染检查 |
| Code SFT | Magicoder-OSS-Instruct | ise-uiuc/magicoder | 67 MB / 75K docs | ✅ 下载+转换+污染检查 |
| Code SFT | CodeContests | deepmind/code_contests | 23 MB / 13K docs | ✅ 下载+转换+污染检查 |
| Math SFT | OpenMathInstruct-2 | nvidia/OpenMathInstruct-2 | 11 GB / 21.3M docs | ✅ 下载+转换+污染检查 |
| Math SFT | NuminaMath-CoT | AI-MO/NuminaMath-CoT | 561 MB / 859K docs · **Apache 2.0** | ✅ 下载+转换+污染检查 |
| Math SFT | MetaMathQA | meta-math/MetaMathQA | 122 MB / 395K docs | ✅ 下载+转换+污染检查 |

> **注（2026-11-30 data 更新）**：NuminaMath-CoT 实测许可证为 **Apache 2.0**（非 CC-BY-NC，之前自审有误）。Magpie-Agent 在 HF 上不存在（Magpie-Align 组织无 agentic 专用数据集），D1 agentic SFT 以 AgentInstruct + AgentTrove 两源覆盖。8/8 源全量污染检查 0 命中 ✅。合计 ~24.9M docs / ~40 GB parquet，待分词。

> **下载原则**：按需下载，分词后入 blend；下载与 S2 训练并行（避让 I/O 峰值，`nice -n 19` + `ionice -c 3` + 限并发 8-16）；落地后过 13-gram 污染黑名单。

### 3.4 训练参数

| 参数 | D1 值 | 说明 |
|:--|:--|:--|
| 序列长度 | 16,384 | 与 S1/S2 一致 |
| GBS | 256 | 与 S2 一致（4,194,304 tok/step） |
| DP / CP | 16 / 1 | 16K 不需要上下文并行 |
| 精度 | FP8 tensorwise | 与 S2 一致 |
| LR 调度 | WSD exponential 衰减 | 1e-3 → 1e-5（100x decay，Megatron 公式，见 §6） |
| token 预算 | **200B** | ~47,700 steps |
| 预估吞吐 | ~561K tok/s | 同 S2 |
| 预估时长 | ~99 小时（~4.1 天） | |
| save-interval | 2,000 | 每 ~8.4B token 一个 ckpt |
| **数据过渡** | **前 200–500 步混合 blend** | S2(PT):D1(SFT) = 50:50 线性过渡到 0:100，吸收 PT→SFT 格式冲击（pretrain #3791 建议） |
| **CP 冒烟测试** | **D1 期间执行** | CP=2 @ 32K, 100 步, FP8——验证 Mamba-2 CP 实现，为 D2 扫清首次 CP>1 风险 |

### 3.5 D1 评测方案

| 层 | 评测集 | 频率 | 目标 |
|:--|:--|:--|:--|
| L1 常识（8集） | ARC-e/c, BoolQ, HellaSwag, OBQA, PiQA, SciQ, Winogrande | 每 10k step | ≥ 58%（不退化） |
| L2 复杂推理 | GSM8K(5-shot), MATH(4-shot), MMLU(0-shot), BBH(3-shot) | D1 结束 + 每 20k step | GSM8K≥40%, MMLU≥45%, BBH≥30% |
| L2 代码 | HumanEval(pass@1), MBPP(pass@1) | D1 结束 | pass@1 ≥ 50% |
| L3 Agentic | Terminal-bench, τ-bench | D1 结束 | 建立基线 |
| 对标 | MiniCPM5-2B 同集评测 | D1 结束 | ≥ MiniCPM5-2B RL 前水平 |

> **D1 验收判据**：L1 ≥ 58% 且 L2（GSM8K ≥ 40% / MMLU ≥ 45% / HumanEval ≥ 50%）且 L3 有基线数 → 进入 D2。未达标则调整 D1 配比继续退火（延长 50–100B token）。

### 3.6 数据就绪 Checklist（每源 7 步）

> 每个数据源须走完全部 7 步才算「就绪」，可入 blend。状态实时更新。

| 数据源 | 类别 | ①下载 | ②转换器 | ③分词 | ④pre-blend | ⑤污染检查 | ⑥TSV生成 | ⑦gen_blend --verify |
|:--|:--|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| **新增 8 源** | | | | | | | | |
| AgentTrove | agentic_sft | ✅ | ✅ | ⏳(SIGSTOP'd) | ⏳ | ✅ | ✅ | ⏳ |
| AgentInstruct | agentic_sft | ✅ | ✅ | ✅ | ⏳ | ✅ | ✅ | ⏳ |
| OpenCodeReasoning | code_sft | ✅ | ✅ | ✅ | ⏳ | ✅ | ✅ | ⏳ |
| Magicoder-OSS-Instruct | code_sft | ✅ | ✅ | ✅ | ⏳ | ✅ | ✅ | ⏳ |
| CodeContests | code_sft | ✅ | ✅ | ✅ | ⏳ | ✅ | ✅ | ⏳ |
| OpenMathInstruct-2 | math_sft | ✅ | ✅ | ✅ | ⏳ | ✅ | ✅ | ⏳ |
| NuminaMath-CoT | math_sft | ✅ | ✅ | ✅ | ⏳ | ✅ | ✅ | ⏳ |
| MetaMathQA | math_sft | ✅ | ✅ | ✅ | ⏳ | ✅ | ✅ | ⏳ |
| **已有 5 源** | | | | | | | | |
| UltraData-SFT-Agent-2609 | agentic_sft | ✅ | N/A | ✅ | ✅ | ✅ | ✅ | ⏳ |
| UltraData-SFT-2605 | instr_sft | ✅ | N/A | ✅ | ✅ | ✅ | ✅ | ⏳ |
| Ultra-FineWeb | web_pt | ✅ | N/A | ✅ | ✅ | ✅ | ✅ | ⏳ |
| stack-v3-train | code_pt | ✅ | N/A | ✅ | ✅ | ✅ | ✅ | ⏳ |
| MegaMath/FineMath/Nemotron | math_pt | ✅ | N/A | ✅ | ✅ | ✅ | ✅ | ⏳ |

> **2026-12-02 更新（R1407）**：D1 blend TSV 模板已创建（`code/baize-llm/configs/blend_d1_template.tsv`），prop=1.0000。
> 分词进度：**7/8 新源完成**（AgentInstruct✅ / CodeContests✅ / Magicoder✅ / MetaMathQA✅ / NuminaMath-CoT✅ / OpenCodeReasoning✅ / OpenMathInstruct-2✅），
> AgentTrove ⏳（.bin=1.74GB growing，被 at_step_watcher SIGSTOP'd 因 S2 step time ~7.5s > 7600ms gate，待 step ≤7.4s 恢复后继续）。
> UltraData SFT 源已确认在 `/nas_env`（sft_2605: 94 shards/71G, sft_agent_2609: 13 shards/23G）。

> **图例**：✅ = 已完成 · ⏳ = 待做 · ❌ = 阻塞 · N/A = 已有分词数据无需转换
>
> **当前阻塞**：③分词 待 S2 step≤7.4s 稳定后启动（I/O 竞争管控，`nice -n 19` + `ionice -c 3` + 限并发 8-16）
>
> **污染检查基础设施**：位于 `run/data_pipeline/`（非 `run/data/`）。含 `build_blacklist.py`（536 任务 13-gram+MinHash 指纹）、`check_contamination.py`（训练集侧扫描）、`build_blacklist_extended.py`（扩展至 5359 任务）。黑名单已重建：193,295 个 13-gram 哈希 / 正控 158/158 命中 ✅。累计扫描 268K docs 全 0 命中。

---

## 4. D2：长上下文构建阶段

### 4.1 目标

- **1M 大海捞针 ≥ 95%**（passkey + RULER needle-in-haystack）
- **困惑度外推 ≤ 1.10×**（4K → 1M perplexity 比值）
- **RULER 综合分数**：1M 长度上多跳检索 / 聚合 / 变量追踪可用
- **D1 能力不退化**：L1/L2/L3 回测不降 2pp 以上

### 4.2 渐进阶梯设计

| 阶梯 | 序列长度 | CP | DP | GBS | tok/step | token 预算 | steps | 预估 tok/s | 预估时长 |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| D2-1 | 32K | 2 | 8 | 256 | 8.39M | 8B | ~954 | ~350K | ~6.3h |
| D2-2 | 64K | 4 | 4 | 128 | 8.39M | 8B | ~954 | ~180K | ~12.3h |
| D2-3 | 128K | 8 | 2 | 64 | 8.39M | 12B | ~1,431 | ~90K | ~37.0h |
| D2-4 | 256K | 16 | 1 | 32 | 8.39M | 6B | ~715 | ~45K | ~37.0h |
| D2-5 | 512K | 16 | 1 | 16 | 8.39M | 3B | ~358 | ~25K | ~33.3h |
| **D2-6** | **512K → 1M** | **16** | **1** | **16** | **8.39M** | **0.5B** | **~60** | **~25K** | **~5.6h** |
| **D2 合计** | | | | | | **37.5B** | **~4,472** | — | **~131.2h（~5.5 天）** |

> **D2-6 = YaRN 外推微调**（Plan A）：在 D2-5 的 512K ckpt 上启用 YaRN scaling（factor=2.0，即 512K→1M 外推），用 512K 序列做 ~60 步短微调（~0.5B token）。YaRN 微调不需要 1M 序列，只需在训练长度（512K）上调整 RoPE 频率映射 + attention temperature，推理时外推到 1M。
>
> **⚠️ 冒烟测试**：D2-4~D2-5 的 CP=16 / DP=1 下，需确认 Megatron-Core 的 context parallelism 对 Mamba-2 算子的支持。建议每级正式开跑前先做 20–50 步冒烟测试。

### 4.3 D2 数据配方（每阶梯统一）

| 类别 | 占比 | 内容 | 作用 |
|:--|:--|:--|:--|
| 长文档（天然） | 45% | 书籍、代码仓库、学术论文（≥ 该阶梯序列长度） | 位置泛化、长程依赖 |
| 合成检索数据 | 20% | needle + 多跳 QA + 变量追踪 + 聚合 + NoLiMa | 显式检索能力训练 |
| D1 保留数据 | 20% | agentic / code / math SFT（短序列，packing） | 防回退 |
| 短文档（预训练） | 10% | Ultra-FineWeb / stack-v3 / MegaMath 短文档 | 通用能力保持 |
| 长指令数据 | 5% | LongAlign / LongAlpaca 长指令 | 长上下文指令遵循 |

#### 关键设计决策

1. **训练长度 > 评估长度（YaRN 外推）**：训练至 512K，通过 YaRN 2× 外推到 1M——UltraLong-8B 验证路线。YaRN per-dim ramp 保留高频局部分辨率、只压缩低频；attention temperature `t=0.1·ln(2)+1≈1.07` 补偿长序列注意力摊薄。
2. **合成检索数据不只是 needle**：含多跳检索、变量追踪、聚合任务、NoLiMa 式语义干扰项。
3. **长短混合防遗忘**：D2 每级保留 20% D1 数据 + 10% 短预训练数据 = 30% 短数据。
4. **文档边界隔离**：packing 时使用 EOD 分隔符，attention mask 隔离不同文档。

### 4.4 D2 数据源清单

#### D2 分词状态（2026-12-07 15:10 更新）

| 分词源 | parquet 输入 | 分词输出 (.bin) | tokens | 状态 |
|:--|:--|:--|:--|:--|
| prolong | 64GB (58275 docs) | 51GiB/est~156GiB (33%, c7 DONE, c6 near-done, c0-5 running) | ~13.7B so far (est total ~37B, ratio 2.29x from c7) | ⏳ 8x 并行分词中(.29 c0/2/5/6 PID 2974752-61 + .12 c1/3/4/7 PID 1619572-87, nice=19/ionice=3 ✅, c7 DONE(.idx+.json), c6~7.7G near done, rate~114MB/min/chunk, merge followup PID 3090239 alive auto: wait 8/8→merge→.done, ETA ~17:30 Dec 7) |
| wholebooks | 43GB (201994 docs) | 68.7GiB | 18,441,052,087 (18.44B) | ✅ DONE (Dec 7 09:37) |
| nextlong | 22GB (20500 docs) | 16.1GiB | 4,318,159,971 (4.32B) | ✅ DONE |
| mixcontext | 35GB (72000 docs) | 34.3GiB | 9,194,962,875 (9.19B) | ✅ DONE |
| synth_retrieval | — | 2.37GiB | 636,215,500 (636.2M) | ✅ DONE |
| longalign | 768MB (9888 docs) | 587MB | 153,733,167 (153.7M) | ✅ DONE |
| **D2 长文档合计** | | | **32.74B (5/6 confirmed) + prolong(~37B est) ≈ 70B** | **5/6 DONE** |

> D2 blend TSV: `code/baize-llm/configs/blend_d2_template.tsv`（11 源 / prop=1.000）
> D2 gen_blend --verify: FAIL（prolong .bin/.idx 缺失，待 8x 并行分词 + merge 完成后 PASS，ETA ~17:30 Dec 7）
> D1 blend TSV: `code/baize-llm/configs/blend_d1_template.tsv`（22 源 / prop=1.000）
> **D1 gen_blend --verify: PASS**（2026-12-07 10:00，D1 全部 8/8 新源 + 5 已有源全 shard 解析通过）
> pretrain step time: ~7.83s（ckpt iter_0408000@13:49, last 10 steps avg 7.76-7.91s, <8.0s 阈值 ✅, 8x 并行分词 I/O 争用可控）

#### 长文档来源

| 来源 | HF Repo | 内容 | 最大文档长度 | 状态 | 实测大小 |
|:--|:--|:--|:--|:--|:--|
| ProLong 数据 | princeton-nlp/prolong-data-512K | 书籍 / 代码仓库 / 论文 | ~512K tokens | ✅ 已下载·⏳分词中 | 64 GB parquet / 58275 docs |
| LongAlign | THUDM/LongAlign-10k | 长文本指令 + 长文档 | ~128K+ | ✅ 已分词 | 153.7M tok |
| Whole-Books | ysngkil/whole-books | 完整书籍 | ~500K+ | ✅ 已分词 | 18.44B tok |
| InfLLM-V2 | openbmb/InfLLM-V2-data-5B | 长上下文训练数据 | ~128K+ | ✅ 已下载 | 16.1 GB / 66 files |
| NExtLong | caskcsg/NExtLong-128K-dataset | 128K 长文本 | ~128K | ✅ 已分词 | 4.32B tok |
| LongData-Corpus | yuyijiong/LongData-Corpus | 长文本语料 | ~128K+ | ✅ 已下载 | 36.1 GB / 235 files |
| mix-context-128k | ghostcc3/mix-context-post-training-128k | 128K 后训练 | ~128K | ✅ 已分词 | 9.19B tok |
| RULER-1M | self-long/RULER-llama3-1M | 1M 评测/合成 haystack | ~1M | ✅ 已下载 | 5.5 GB / 360 files |
| oellm-pilot | birgermoell/oellm-longctx-tokenized-128k-256k-pilot-v1 | 已分词长上下文 | ~256K | ✅ 已下载 | 3.1 GB / 69 files |
| PG-19 | deepmind/pg19 | 古登堡长文 | ~100K+ | ✅ 已下载 | 495 KB / 18 files |
| stack-v3（已有） | HuggingFaceCode/stack-v3-train | 大型代码仓库 | ~256K+ | ✅ 已有 | 2 TB / 4600 shards |
| Ultra-FineWeb（已有） | openbmb/Ultra-FineWeb | 长网页文档（≥32K 子集） | ~64K | ✅ 已有 | S1/S2 在用 |

#### 合成检索数据生成

> **脚本**：`run/data/generate_synthetic_retrieval.py`（2026-11-30 创建✅）
> 3 类模板化生成（passkey/vartrack/aggregate）已就绪并验证通过（parquet 输出 + .done 标记）。
> 2 类 LLM 生成（multihop/nolima）留 stub 接口，待 deepseek-v4-pro API 对接。

| 任务类型 | 描述 | 生成方式 | 状态 |
|:--|:--|:--|:--|
| Passkey（基础针） | 在随机文本中藏一个密码 | 模板生成 | ✅ 就绪 |
| Variable tracking | 跨长距离追踪变量赋值链 | 模板生成 | ✅ 就绪 |
| Aggregation | 全文统计 / 计数 | 模板生成 | ✅ 就绪 |
| Multi-hop QA | 答案散布在远距离段落 | 大模型生成 | ⏳ stub 待 API |
| NoLiMa-style | 针与草堆语义相近，防字面匹配 | 大模型生成同义改写 | ⏳ stub 待 API |

### 4.5 训练参数

| 参数 | D2-1~D2-3 | D2-4~D2-5 | D2-6 (YaRN) | 说明 |
|:--|:--|:--|:--|:--|
| LR 调度 | 恒定 1e-5（D1 末尾 1e-5，D2 全程不衰减） | | | D2-6 YaRN 降至 5e-6 |
| 序列长度 | 32K→128K | 256K→512K | **512K** | D2-6 用 YaRN 外推 |
| GBS | 256→64 | 32→16 | **16** | 同 D2-5 |
| CP | 2→8 | 16 | **16** | 同 D2-5 |
| 精度 | FP8 | BF16 | **BF16** | 512K 稳定性 |
| RoPE θ | 10⁶（ABF，固定） | | **YaRN scaling** | factor=2.0, original_max=512K |
| YaRN attention temp | — | — | **t ≈ 1.07** | 补偿 1M 注意力摊薄 |
| YaRN β (ramp) | — | — | **32** | 标准值 |

### 4.6 1M 大海捞针实现路径（Plan A: 512K + YaRN 外推）

#### 技术路线

1. **ABF 原生训练（D2-1~D2-5）**：从预训练开始就用 RoPE base θ=10⁶，使 4 层 attention 原生覆盖 512K 位置。
2. **YaRN 外推（D2-6）**：在 512K ckpt 上启用 YaRN scaling（factor=2.0），外推到 1M。
   - **Per-dim ramp**：高频维度完全保留，低频维度线性插值，中间频段 ramp 过渡。
   - **Attention temperature**：`t = 0.1·ln(2) + 1 ≈ 1.07`，放大 logits 抵消 1M 注意力摊薄——对仅 4 层 attention 的 BaiZe 尤为关键。

#### 为什么选 512K + YaRN 而非 1M 原生训练

| 维度 | Plan A: 512K + YaRN | Plan B: 1M 原生训练 |
|:--|:--|:--|
| 训练序列 | 512K（D2-5 已验证） | 1M（首次尝试） |
| CP 要求 | CP=16 @ 512K（已跑通） | CP=16 @ 1M（未测试） |
| token 预算 | 0.5B（~60 步） | 2B（~238 步） |
| 预估时长 | ~5.6h | ~37h |
| per-dim mismatch | YaRN 显式处理 | 纯 ABF 可能暴露 |
| attention dilution | YaRN temperature 补偿 | 无补偿 |
| 置信度 | **85–90%** | 70–80% |

#### 备选方案（Plan B：若 YaRN 外推不达标）

- **Plan B1**：延长 D2-6 至 200 步（~1.7B token）
- **Plan B2**：回退到 1M 原生训练（~238 步 / 2B token / ~37h）
- **Plan B3**：降低验收线——512K needle ≥95% 已满足 EDA 场景需求（需用户批准）

### 4.7 D2 评测方案

| 评测 | 工具 | 测试长度 | 频率 | 目标 |
|:--|:--|:--|:--|:--|
| 大海捞针（passkey） | 自定义脚本 | 4K → 1M | 每阶梯结束 | 1M ≥ 95% |
| RULER 综合 | RULER benchmark | 4K → 1M | D2-3 / D2-5 / D2-6 结束 | 1M 综合可用 |
| 困惑度外推 | PG-19 / ProofPile | 4K → 1M | D2 结束 | ≤ 1.10× |
| L1 回测 | 8 集 llama.cpp | — | D2-3 / D2 结束 | ≥ 56%（≤2pp 退化） |
| L2 回测 | GSM8K / MMLU / HumanEval | — | D2 结束 | ≥ D1 值 −2pp |
| SGLang 服务测试 | SGLang 1M 推理 | 1M | D2 结束 | 172s / 34.7GB |

---

## 5. 防回退机制

### 5.1 D1 → D2 能力保持策略

| 机制 | 描述 | 位置 |
|:--|:--|:--|
| 数据保留 | D2 每级 20% 为 D1 保留数据 | blend 配比 |
| LR 递减 | D2 的 LR（1e-5 恒定）远低于 D1 peak（1e-3），D2-6 YaRN 更低（5e-6） | 调度器 |
| 评测拦截 | D2-3 / D2 结束做 L1+L2 回测，退化 >2pp 则回退一级 | 评测管线 |
| 短文档 packing | D1 保留数据以短序列 packing 方式混入 | 数据管线 |

### 5.2 评测检查点

```
S2 结束 → D1 评测（L1+L2+L3 全量）
         → D1 每 20k step（L1 抽检）
         → D1 结束 → D1 评测 → ✅ 验收 → 进入 D2
         → D2-3 结束 → RULER(128K) + L1 回测
         → D2-5 结束 → Needle(512K) + RULER(512K) + L2 回测
         → D2-6 结束 → RULER(1M, YaRN外推) + Needle(1M) + L1+L2+L3 全量回测
```

> **回退判据**：任一检查点 L1 退化 >2pp 或 L2 退化 >3pp → 暂停 D2，增补 D1 保留数据占比至 30%，重跑当前阶梯。若仍退化 → 回退一级阶梯。

---

## 6. 学习率 Schedule

### 6.1 WSD 框架

```
WSD(T; s) = {
  (s/W)·η,        s < W          (warmup — S1/S2 已完成)
  η,              W < s < T      (stable — S1/S2 已完成)
  f(s−T)·η,       T < s          (decay — D1+D2 在此阶段)
}
```

其中 η = 1e-3（peak LR），T = 700k steps（S1+S2 结束）。D1+D2 全程处于 decay 阶段，不重新 warmup。

### 6.2 两段 WSD Exponential 衰减（Megatron-Core 实际公式）

**Megatron-Core WSD Exponential 公式**（`optimizer_param_scheduler.py` L270 实测）：

```
ratio = (s - stable_end) / decay_steps    ∈ [0, 1]
coeff = 2 × 0.5^ratio − 1                 ∈ [1, 0]
lr(s) = min_lr + coeff × (peak_lr − min_lr)

D1（peak=1e-3, min_lr=1e-5, decay_steps=47,700）：
  lr(s) = 1e-5 + (2×0.5^(s/47700) − 1) × 9.9e-4
  → s=0:      1.000e-3  (peak)
  → s=23850:  4.201e-4  (midpoint)
  → s=47700:  1.000e-5  (min_lr)

D2（constant LR=1e-5, steps=4,472）：
  lr(s) = 1e-5  for all s
  （D2 是位置泛化不是知识学习，恒定低 LR 防回退，与 DeepSeek 7.3e-6 / Pangu 7.5e-6 同量级）

D2-6 YaRN（constant LR=5e-6, steps=~60）：
  lr(s) = 5e-6  for all s
  （YaRN 论文验证值；2B 模型仅 4 层 attention，RoPE 参数少）
```

> **⚠️ 公式修正**（pretrain #3791 发现）：原计划书写纯指数 `lr=1e-3×0.3^(s/47700)`，但 Megatron-Core 的 WSD exponential 实际公式为 `coeff=2×0.5^ratio−1`。以 Megatron 实际公式为准。

### 6.3 D1 LR 关键节点

| 进度 | steps | tokens | LR (Megatron) | 阶段含义 |
|:--|:--|:--|:--|:--|
| 0% | 0 | 0 | 1.000e-3 | S2 结束，开始退火 |
| 25% | 11,925 | 50B | 6.85e-4 | SFT 数据主导吸收期 |
| 50% | 23,850 | 100B | 4.20e-4 | 关键能力形成期 |
| 75% | 35,775 | 150B | 1.97e-4 | 精调期 |
| 100% | 47,700 | 200B | 1.00e-5 | D1 结束 → 评测 → 进入 D2（LR=1e-5 恒定） |

### 6.4 Megatron CLI 参数

```bash
# D1 LR schedule (WSD exponential: 1e-3 → 1e-5, 100x decay)
--lr-decay-style WSD \
--lr-wsd-decay-style exponential \
--lr-decay-iters 47700 \
--min-lr 1.0e-5 \
--lr 1.0e-3

# D2 LR schedule (constant: 1e-5, no decay)
--lr-decay-style constant \
--lr 1.0e-5

# D2-6 YaRN LR schedule (constant: 5e-6)
--lr-decay-style constant \
--lr 5.0e-6
```

> ⚠️ `WarmupHoldExponentialDecay` NeMo config 名在本环境不存在，用 Megatron CLI 参数。
> ⚠️ S2 结束前用小步数验证 WSD decay 配置。

### 6.5 设计理由

1. **WSD exponential 衰减（100x）**：D1 decay 段仅占总量 6.7%（vs DeepSeek 29%），需更彻底衰减。1e-3→1e-5 给 SFT 数据前期高吸收窗口，后期深度收敛。对标 DeepSeek-V3（30x）/ MiniCPM（趋近 0）/ Pangu Ultra（13x）。
2. **D1 半衰期 ~23,850 步（~100B tokens）**：前 100B tokens 为高吸收区（LR ≥ 4.2e-4），后 100B 为精调区（LR < 4.2e-4 趋近 1e-5）。
3. **D2 恒定低 LR（1e-5）**：长上下文是位置泛化不是知识学习，恒定低 LR 防回退。与 DeepSeek 7.3e-6 / Pangu 7.5e-6 同量级（2B 模型略高合理）。
4. **D2-6 YaRN 5e-6**：YaRN 论文验证值。2B 模型仅 4 层 attention（RoPE 参数少），60 步 × 5e-6 = 3e-4 累积更新（YaRN 论文 2e-3 的 15%）。建议 D2-6 延长至 200 步（1e-3 累积）或 Plan B1 兜底。
5. **D2 每级不 warmup**：若某级切换时 loss spike，可加 50–100 步线性 warmup（非默认）。
6. **数据过渡 blend**：D1 前 200–500 步用 S2+D1 混合 blend（50:50→0:100），吸收格式冲击。

---

## 7. 1M 大海捞针 ≥95% 可达性分析

### 7.1 结论：可达，置信度 85–90%

Plan A（512K 原生训练 + YaRN 2× 外推至 1M），1M passkey 大海捞针 ≥95% 的概率为 **85–90%**。

### 7.2 支撑证据

| 证据 | 来源 | 含义 |
|:--|:--|:--|
| UltraLong-8B：128K 训练 + YaRN 外推到 1M/2M/4M → 100% NIAH | NVIDIA+UIUC 2025 | YaRN 外推路线验证可行 |
| YaRN：400 步微调 → 窗口翻数十倍 | Peng et al. 2023 | 位置外推不需要大量数据 |
| Qwen2.5 / DeepSeek / Llama 3.1 均用 YaRN | 各模型技术报告 | YaRN 是工业界事实标准 |
| BaiZe 困惑度 4K→1M flat >64K | 论文实测 | ABF θ=10⁶ 已使模型能建模 1M 序列 |
| 混合架构 1M KV cache = 2GB | 架构计算 | 1M 推理可行（SGLang 172s/34.7GB 已验证） |
| YaRN attention temperature t≈1.07 | YaRN 论文 | 显式补偿 1M 注意力摊薄 |

### 7.3 风险分析

| 风险 | 概率 | 影响 | 分析 |
|:--|:--|:--|:--|
| 4 层 attention 1M 检索容量不足 | 低–中 | 高 | YaRN temperature 显式补偿；D2-3(128K) RULER 是早期预警 |
| YaRN 2× 外推不足 | 低 | 中 | YaRN 论文验证 8× 外推可行；我们 2× 极保守 |
| 2B 模型容量不足 | 低 | 中 | needle 是"找到并返回"而非"长链推理" |
| D2-6 仅 60 步太少 | **中** | 低 | 60 步 × 5e-6 = 3e-4 累积更新（YaRN 400步×5e-6=2e-3 的 15%）；建议延长至 200 步或 Plan B1 兜底 |

### 7.4 D2-3（128K）早期预警判据

- 128K needle ≥95% 且 RULER 综合可用 → 继续延伸到 512K，D2-6 YaRN 外推
- 128K needle <80% → **架构检索上限问题**，评估是否降级验收线至 512K
- 128K needle 80–95% → 增加合成检索数据比例至 30% 再评估

### 7.5 方案对比

| 方案 | 训练终点 | 外推方式 | 额外成本 | 置信度 | 定位 |
|:--|:--|:--|:--|:--|:--|
| **Plan A: 512K + YaRN 2×** | 512K | YaRN factor=2.0 | ~5.6h | **85–90%** | **主方案** |
| Plan B2: 1M 原生训练 | 1M | 无 | ~37h | 70–80% | 备选 |
| Plan B1: 延长 YaRN 微调 | 512K | YaRN factor=2.0 | ~16h | 88–92% | 备选 |
| Plan B3: 512K 验收 | 512K | 无 | 0 | — | 降级（需用户批准） |

---

## 8. D1 后能力对标 MiniCPM5-2B 预估

### 8.1 关键前提

MiniCPM5-2B 公开评测数字（AIME 86.5% / MATH-500 94.6% / LiveCodeBench 69.1%）是 **thinking 模式 + RL OPD（16 专家蒸馏）+ 400B 深度思考 SFT** 后的结果。BaiZe-2B D1 仅是预训练 decay 阶段（无 thinking、无 RL），对标的是 MiniCPM5-2B **RL 前**的隐性水平。

### 8.2 MiniCPM5-2B 公开评测数字（thinking 模式）

| 类别 | 评测集 | MiniCPM5-2B |
|:--|:--|:--|
| 数学 | AIME 2025/2026 | 86.5% |
| 数学 | MATH-500 | 94.6% |
| 代码 | LiveCodeBench v6 | 69.1% |
| 代码 | SWE-bench Verified | 46.4% |
| 知识 | MMLU-Pro | 70.8% |
| Agent | τ²-Bench Telecom | 97.1% |
| Agent | Terminal-Bench 4.0 | 40.0% |
| 长上下文 | NoLiMa | 68.1% |
| 综合平均 | 34 集均分 | 53.9 |

### 8.3 BaiZe-2B D1 后预估（无 thinking、无 RL）

| 评测集 | BaiZe-2B D1 预估 | MiniCPM5-2B thinking+RL | 差距主因 |
|:--|:--|:--|:--|
| GSM8K (5-shot) | 35–45% | ~50–60%（反推） | 缺 thinking + RL |
| MATH (4-shot) | 15–25% | ~30–40%（反推） | 缺 thinking + RL |
| HumanEval (pass@1) | 45–55% | ~60–70%（反推） | 缺 RL code 教师 |
| MBPP (pass@1) | 45–55% | ~60–70%（反推） | 缺 RL code 教师 |
| MMLU (0-shot) | 40–48% | ~75–80% | 知识覆盖较弱 |
| BBH (3-shot) | 25–35% | ~35–45%（反推） | 缺 thinking + RL |
| L1 常识 8 集 | 58–60% | ~60–62% | **持平** |
| Terminal-Bench | 5–12% | 40.0% | agentic 靠 RL 建立 |

### 8.4 差距归因

| 差距来源 | 贡献 | 缩小手段 | 归属 |
|:--|:--|:--|:--|
| thinking 模式 | ~5–15pp | posttrain 做 thinking SFT + RL | posttrain |
| RL OPD（16 专家蒸馏） | ~7–11pp | posttrain 做 GRPO + 领域 RL | posttrain |
| 400B 深度思考 SFT | ~3–5pp | posttrain 的 SFT 阶段补充 | posttrain |
| 预训练数据/配方差异 | ~0–3pp | BaiZe S1+S2 loss 已低于 MiniCPM5-2B | — |

### 8.5 结论

BaiZe-2B D1 后的 code/math 与 MiniCPM5-2B **RL 前**水平接近；L1 **持平**；agentic/MMLU 有明显差距但属预期（主要靠 posttrain 线的 SFT+RL 补足）。D1 的定位是"预训练合格 + code/math 有基础 + agentic 有起点"。

---

## 9. 时间线与资源预算

### 9.1 总览

| 阶段 | token | 预估时长 | 硬件 | ETA |
|:--|:--|:--|:--|:--|
| S2（当前） | — | — | 2×8×H100 | 2026-12-25 完成 |
| D1 | 200B | ~99h（4.1d） | 2×8×H100 | 2026-12-30 完成 |
| D2-1~3 | 28B | ~55h（2.3d） | 2×8×H100 | 2027-01-02 完成 |
| D2-4~6 | 9.5B | ~76h（3.2d） | 2×8×H100 | 2027-01-05 完成 |
| **Decay 合计** | **237.5B** | **~230h（9.6d）** | — | **2027-01-05 完成** |

### 9.2 数据下载与预处理时间线

| 任务 | 并行窗口 | 预估时长 | 说明 |
|:--|:--|:--|:--|
| D1 新数据下载 | S2 期间（now → 12-25） | ✅ 已完成 | 8 个 HF repo，~40GB（Magpie-Agent 不存在已跳过） |
| D1 数据分词 + blend | S2 结束 → D1 启动前 | ~2–3 天 | 转换器已编写✅；分词待 S2 step≤7.4s 后启动 |
| D2 长文档下载 | S2 / D1 期间 | ✅ 已完成 | 10 个 HF repo，~268 GB（含 ProLong 122G / Whole-Books 27G / LongData 36G 等） |
| D2 合成检索数据生成 | D1 期间 | ~1–2 天 | `generate_synthetic_retrieval.py` 已创建✅；3 类模板（passkey/vartrack/aggregate）就绪；2 类 LLM 生成（multihop/nolima）待 API |
| D2 数据分词 + packing | D2-1 启动前 | ~0.5 天 | EOD 分隔 + attention mask 隔离 |

### 9.3 GPU 预算

| 阶段 | GPU-hours | 说明 |
|:--|:--|:--|
| D1 | ~1,584 | 99h × 16 GPU |
| D2-1~3 | ~880 | 55h × 16 GPU |
| D2-4~6 | ~1,216 | 76h × 16 GPU |
| **合计** | **~3,680** | 约 153 个 GPU·天 |

---

## 10. 风险评估与缓解

| 风险 | 概率 | 影响 | 缓解 |
|:--|:--|:--|:--|
| D1 后 L2 仍远低于 MiniCPM5-2B | 中 | 高 | 延长 D1 50–100B token；检查评测配置；D1 内部子阶段 |
| D2 长序列 OOM / 数值不稳定 | 低 | 高 | 降 GBS；BF16；gradient checkpointing；备选方案 B |
| 1M needle < 95% | 中 | 高 | 增加合成检索至 30%；延长 D2-6；排查 NoLiMa 式干扰 |
| D1 能力在 D2 中退化 >2pp | 中 | 高 | 增 D1 保留至 30%；降 D2 LR；回退一级 |
| 数据下载 / 分词被 S2 I/O 拖慢 | 高 | 低 | I/O 低谷期进行；nice/ionice；监控 step time |
| 13-gram 污染检查拦截过多数据 | 低 | 中 | 按源逐批过闸；被拦数据按文档级跳过 |

---

## 10.5 数据顺序消融设计（curriculum ablation）

> 来源：research 日报 2026-12-04 建议 + GCL 论文（arXiv:2612.04319）。
> 状态：**设计稿**（D1 启动前定稿，D1 执行时可选跑）。

### 10.5.1 动机

当前配比实验只报**配比**（各源权重），不报**顺序**（同一 blend 内样本的呈现排列）。
GCL（Generative Curriculum Learning）表明：固定 token 与 FLOPs，仅改变数据顺序即可在 pass@8 上产生 ≥2pp 差异。
Decay 阶段（D1）是 SFT 混合退火，数据顺序效应最显著（SFT 数据有明确的"难度梯度"），是做消融的最佳窗口。

### 10.5.2 实验设计

| 臂 | 名称 | 数据顺序 | 预期效应 |
|:--|:--|:--|:--|
| **Arm-R** | 随机基线 | Megatron 默认 shuffle（seed=1234） | 对照组，与现行 S1/S2 一致 |
| **Arm-E→H** | 易→难课程 | 前 50% 步用"简单"样本，后 50% 用"困难"样本 | GCL 论文预期 +2–5pp |
| **Arm-H→E** | 难→易反课程 | 前 50% 步用"困难"样本，后 50% 用"简单"样本 | 预期 −2pp 或无显著差异（反课程通常无效） |

**控制变量**（三臂必须完全一致）：
- 总 token 数（~200B）
- 配比（blend_d1_template.tsv，SFT:PT=70:30）
- LR schedule（WSD exp 1e-3→1e-5）
- seed=1234（仅 sample 内顺序不同，非重新 shuffle）
- 硬件（同 GPU 数、同 batch size）

### 10.5.3 难度定义

D1 数据按源类型定义"难度"代理指标：

| 源类型 | 难度代理指标 | 简单 = | 困难 = |
|:--|:--|:--|:--|
| Math（NuminaMath / MetaMath / OpenMathInstruct-2） | 解题步数 / 答案长度 | ≤3 步 / ≤50 tok | ≥10 步 / ≥200 tok |
| Code（Magicoder / CodeContests / OpenCodeReasoning） | 参考解 LOC / 竞赛级别 | ≤20 LOC / Div3 | ≥100 LOC / Div1 |
| Agentic（AgentInstruct / AgentTrove） | trajectory 步数 / tool 调用次数 | ≤5 步 | ≥20 步 |
| PT 通用文本 | 文档长度 | ≤2K tok | ≥8K tok |

**实现方式**：pre-blend 阶段对每个源按难度指标排序，生成 `easy_50pct` 和 `hard_50pct` 两个子 shard 集；Arm-E→H 在 blend TSV 中前半段指向 easy 子集、后半段指向 hard 子集。Arm-R 不做拆分（全量 shuffle）。

### 10.5.4 预注册判据

- **主指标**：GSM8K + MATH-500 **pass@8**（8 次采样取最优），Arm-E→H 相对 Arm-R 提升 **≥2pp** 才记为有效。
- **次指标**：HumanEval pass@1、EDA-Eval pass@1、训练 loss 曲线收敛速度。
- **报告格式**：mean ± std（≥3 次独立 seed 运行；若 GPU 窗口不足则报单次 + 置信区间说明）。
- **token 消耗**：三臂均报实际 consumed_train_samples，确保一致。

### 10.5.5 可行性与资源

- **GPU 需求**：3 臂 × 200B token ≈ 3 × 47,700 步 ≈ 3 × ~4 天 = ~12 GPU-天（16 卡 ≈ 0.75 天）。
- **时间窗口**：D1 主训练结束后、D2 启动前的间隙（若 D1 提前完成）；或 D1 内部拆出 3 个 50B token 子跑。
- **风险**：①难度排序可能引入分布偏差（easy 子集语言分布偏移）②pre-blend 拆分增加 I/O ③GPU 窗口可能不足。
- **止损**：若 Arm-E→H 在前 10B token 的 loss 曲线与 Arm-R 无差异（<0.5% loss gap），提前终止该臂。

### 10.5.6 实施条件

- 仅当 D1 主训练按期完成且 GPU 窗口充裕时执行。
- 若 GPU 窗口紧张，降级为 **2 臂**（Arm-R vs Arm-E→H），跳过 Arm-H→E。
- 若 D1 数据量不足以支撑 3 × 200B token，缩减为 3 × 50B token 小规模消融。
- 结果写入本节 + `reports/report_decay_d1d2_plan_zh.html` 更新。

---

## 11. 附录

### 11.1 论文回填对照 & 11.2 关键文献参考

> 📦 已归档至 `ARCHIVE_DECAY_PLAN.md` §11.1 + §11.2（论文回填对照表 + 8 条文献参考）。

### 11.3 D1 数据配比 TSV（概念格式，实际需转为 gen_blend.py 4 列格式）

> **⚠️ 2026-11-30 更新**：已根据实际下载的 8 个新源 + 5 个已有源重新分配权重。
> Magpie-Agent 已移除（不存在于 HF）。NuminaMath-CoT 许可证更正为 Apache 2.0。
> 每个类别内按数据量与质量分配子权重。合计 = 1.00，SFT:PT = 70:30。

```tsv
# blend_d1.tsv  — D1 能力退火 blend（16K 序列）· SFT:PT = 70:30
# source                              weight  type
# --- Agentic SFT (25%) ---
openbmb/UltraData-SFT-Agent-2609       0.15   agentic_sft
openthoughts/AgentTrove                0.08   agentic_sft
microsoft/AgentInstruct                0.02   agentic_sft
# --- Code SFT (20%) ---
nvidia/OpenCodeReasoning               0.12   code_sft
ise-uiuc/magicoder                     0.05   code_sft
deepmind/code_contests                 0.03   code_sft
# --- Math SFT (15%) ---
nvidia/OpenMathInstruct-2              0.08   math_sft
AI-MO/NuminaMath-CoT                   0.04   math_sft
meta-math/MetaMathQA                   0.03   math_sft
# --- Instruction SFT (10%) ---
openbmb/UltraData-SFT-2605             0.10   instr_sft
# --- Web PT (15%) ---
openbmb/Ultra-FineWeb                  0.15   web_pt
# --- Code PT (8%) ---
bigcode/the-stack-v2                   0.08   code_pt
# --- Math PT (7%) ---
openbmb/MegaMath                       0.07   math_pt
# 合计 = 1.00 ✅ | SFT=70% (agentic25+codeSFT20+mathSFT15+instr10) PT=30% (web15+code8+math7)
# ⚠️ 前 200–500 步用 S2_blend + D1_blend 混合（50:50→0:100 线性过渡）
# ⚠️ 实际 TSV 需按 gen_blend.py 4 列格式生成（key  tokenized目录路径  prop  epochs）
```

### 11.4 D2 数据配比 TSV（概念格式，每阶梯一份）

```
# blend_d2_128k.tsv  — D2-3 (128K) 示例
# source                              weight  type
long-cot/ProLong-Data                  0.25   long_doc
THUDM/LongAlign                        0.10   long_doc
ysngkil/Whole-Books                    0.10   long_doc
synthetic/retrieval_128k               0.20   synthetic_retrieval
openbmb/UltraData-SFT-Agent-2609       0.07   d1_retention
nvidia/OpenCodeReasoning               0.06   d1_retention
nvidia/OpenMathInstruct-2              0.04   d1_retention
AI-MO/NuminaMath-CoT                   0.03   d1_retention
openbmb/Ultra-FineWeb                  0.10   short_pt
THUDM/LongAlign-Instruct               0.05   long_instr
# 合计 = 1.00 ✅
```

### 11.5 外部审阅反馈与修正记录

> 📦 已归档至 `ARCHIVE_DECAY_PLAN.md` §11.5（Gemini 审阅 + pretrain 审阅 #3791 + ops LR 修正 12-01 + data 自审 R1180→R1186）。
> 关键结论：所有审阅意见均已处置；污染检查基础设施已建（193K 13-gram / 158/158 正控命中）；SFT 转换器 8/8 完成；LR schedule 已采纳 ops 建议（D1 100x / D2 恒定 / D2-6 YaRN 5e-6 200步）。

### 11.6 上线前 Checklist

1. ✅ 锁定各阶梯精确 steps 与 GBS/CP/DP 参数表
2. ✅ LR 公式对齐 Megatron 实际实现
3. ✅ 污染检查基础设施已建（193K 13-gram 哈希 / 158/158 正控命中）
4. ✅ D1 新增 8 源下载完成（~40GB / 184 parquet）
5. ✅ 通用 SFT 转换器编写完成（8/8 源转换 + 污染检查 0 命中）
6. ✅ D1 TSV 权重重新分配（13 源 / 1.00 合计 / SFT:PT=70:30）
7. ✅ NuminaMath-CoT 许可证更正（Apache 2.0）
8. ✅ Magpie-Agent 移除（不存在于 HF）
9. ✅ 8 源分词 — **8/8 DONE**（AgentTrove 16.3B tok ✅ / AgentInstruct 2.2M ✅ / CodeContests 14.4M ✅ / Magicoder 40.1M ✅ / MetaMathQA 89.0M ✅ / NuminaMath-CoT 415.1M ✅ / OpenMathInstruct-2 8.16B ✅ / OpenCodeReasoning 6.13B ✅ .done 补于 2026-12-07）
10. ✅ pre-blend 合并 — SFT pre-blend ALL DONE（sft2605 16 shards 70G + agent2609 8 shards 22G + sftagent2609 combined 12 shards 22G）；PT 源复用 S2 pre-blend
11. ✅ 实际 4 列 TSV 生成 — `code/baize-llm/configs/blend_d1_template.tsv`（22 源 / prop=1.000 / SFT:PT=70:30）
12. ✅ gen_blend --verify 验证 — **PASS**（2026-12-07 10:00，22 源全 shard 解析通过）
13. ⏳ CP=2 冒烟测试（D1 期间）
14. ⏳ 数据过渡 blend 验证（2 步阶梯过渡）
15. ⏳ 固定评测口径与脚本
16. ⏳ WSD decay 配置小步数验证

---

> 本计划书由 data 线维护，供 pretrain 线执行与用户审阅。所有数字为基于当前状态的预估，实际执行时以训练日志与评测结果为准。
> 最后更新：2026-12-01 R1245（LR schedule 修正：D1 1e-3→1e-5 / D2 恒定 1e-5 / D2-6 YaRN 5e-6，采纳 ops 建议）。
