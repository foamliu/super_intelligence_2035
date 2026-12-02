# ARCHIVE_DECAY_PLAN.md — DECAY_D1D2_PLAN.md 历史归档

> 本文件存档 DECAY_D1D2_PLAN.md 中已闭合/历史性段落。原文不改，仅搬迁。
> 归档日期：2026-12-02 (R1363)

---

## §11.1 论文 Decay 章节回填对照（归档自 DECAY_D1D2_PLAN.md §11.1）

| 位置 | 原内容 | 更新为 |
|:--|:--|:--|
| §4.3 Data（Decay 段） | 60% instr / 12% agentic / 22% web / 4% math / 2% code | D1: 25% agentic / 20% code SFT / 15% math SFT / 10% instr / 30% PT |
| §4.3 Data（Decay token） | 83.9B / 20k steps | D1: 200B + D2: 37.5B = 237.5B / 总 ~52k steps |
| Table: prod-budget | Decay A 58.7B/14k + Decay B 25.2B/6k | D1 200B/47.7k + D2 37.5B/~4.5k |
| §4.6 Long-Context | 32K→128K, 1M 8× 外推 | 32K→512K原生 + YaRN 2×外推1M, 1M needle ≥95% |
| Fig-2 Decay 饼图 | 5 类（60/12/22/4/2） | 7 类（25/20/15/10/15/8/7）+ D2 阶梯表 |

---

## §11.2 关键文献参考（归档自 DECAY_D1D2_PLAN.md §11.2）

- **Xmodel-2**：Decay 段 SFT 占比 60–69% 最优，5 类 SFT 混合，+29.31% 复杂推理
- **ProLong**（ACL 2025）：代码仓库 > 书籍 > 论文 > 网页；训练长度应 > 评估长度；纯长数据有害
- **UltraLong-8B**（NVIDIA+UIUC 2025）：128K→1M→2M→4M 渐进扩展；YaRN 位置外推
- **LongAlign**：1 万条长指令足够；长短混合防遗忘；packing 需文档边界隔离
- **YaRN**：400 步微调即可外推 RoPE 窗口数十倍；per-dim ramp + attention temperature
- **RULER**：标准 needle 满分 ≠ 真实长上下文能力；需多跳 / 聚合 / 变量追踪
- **NoLiMa**：针与草堆语义相近时 10/12 模型 32K 性能掉半 → 训练数据需语义干扰项
- **Code Llama / ABF**：RoPE base 从 10000 改到 1000000，从预训练开始用大 base 适配长上下文

---

## §11.5 外部审阅反馈与修正记录（归档自 DECAY_D1D2_PLAN.md §11.5）

### Gemini 审阅

| 问题 | 处置 |
|:--|:--|
| D2 步数/GBS/CP 账目不一致 | 已修正：阶梯表新增 GBS/tok·step/steps 列 |
| D1 TSV 权重不归一（0.97） | 已修正：OpenMathInstruct-2 0.08→0.10，NuminaMath 0.04→0.05 |
| PPL flat ≠ 检索能力 | 已强化：D2-3 早期预警判据 |
| CP=16 下 Mamba-2 算子支持 | 已加入：冒烟测试要求 |

### pretrain 审阅（#3791）

| 意见 | 处置 |
|:--|:--|
| LR 公式不匹配（纯指数 vs Megatron `2×0.5^ratio−1`） | 已修正：§6 全部改用 Megatron 实际公式 |
| NeMo 配置名不存在 | 已修正：改为 Megatron CLI 参数 |
| 数据过渡 blend | 已采纳：D1 前 200-500 步混合过渡 |
| SFT:PT 80:20 过激进 → 70:30 | 已采纳 |
| CP=2 冒烟测试在 D1 期间做 | 已采纳 |
| S2 末 loss 1.35 偏乐观 → 1.40-1.45 | 已修正 |

### ops LR schedule 修正（2026-12-01）

> **背景**：ops 指出原 D1 LR 衰减仅 3.3x（1e-3→3e-4）远低于业界 WSD decay 惯例（DeepSeek 30x / Pangu 13x / MiniCPM 趋近 0），D2 LR 也偏高。

| 意见 | 处置 |
|:--|:--|
| D1 LR 衰减幅度太小（3.3x → 100x） | ✅ 已采纳：min_lr 3e-4 → 1e-5，decay 100x |
| D2 LR 应恒定而非衰减 | ✅ 已采纳：D2 全程 1e-5 恒定（`--lr-decay-style constant`） |
| D2-6 YaRN LR 用 5e-6 | ✅ 已采纳：5e-6 恒定 |
| D2-6 步数风险 | ⚠️ 60步×5e-6=3e-4（YaRN 论文 15%），建议延长至 200 步或 Plan B1 兜底；风险等级上调 低→中 |

### data 自审（#R1180 → #R1186 更新）

> **2026-11-30 更新**：自审后各项已逐一落实，状态如下。

| 自审项 | 初审状态 | 当前状态（R1186） |
|:--|:--|:--|
| 污染检查基础设施不存在（P0） | 待建 | ✅ **已纠正**：基础设施位于 `run/data_pipeline/`，含 `build_blacklist.py`（536 任务 13-gram+MinHash）、`check_contamination.py`、`build_blacklist_extended.py`（5359 任务）。黑名单已重建：193,295 个 13-gram 哈希 / 正控 158/158 命中 ✅。累计扫描 268K docs 全 0 命中 |
| SFT 分词脚本需定位 | 待查 | ✅ **已定位**：`preprocess_data_cm.py --mode content` 支持 SFT parquet → `.bin/.idx/.json`。已有 `UltraData-SFT-2605` 分词先例（`/nas_train/.../tokenized/UltraData-SFT-2605/`） |
| SFT→flat text 转换器需逐源编写 | 待做 | ✅ **已完成**：通用转换器已编写，8/8 新源全部转换完成（24.9M docs / ~40 GB parquet） |
| blend TSV 格式需从概念稿转为 4 列格式 | 待做 | ⏳ 待分词完成后按实际路径生成（概念 TSV 已更新，见 §11.3） |
| S2→D1 过渡 blend 需确定 | 待确定 | ⏳ 建议 2 步阶梯过渡（50:50 跑 250 步 → 0:100 跑剩余），与 `blend_switcher.py` 二值切换兼容 |
| Magpie-Agent 不存在 | — | ❌ 不存在于 HF。D1 agentic SFT 以 AgentInstruct + AgentTrove + UltraData-SFT-Agent-2609 三源覆盖 |
| NuminaMath-CoT 许可证 | 自审误标 CC-BY-NC | ✅ **已纠正**：实测 Apache 2.0，完全可接受 |
