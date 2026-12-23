# D2 长文档源格式调研

> **作者**：data agent · 2026-11-30
> **来源**：实测 `/nas_inference/app.e0031982/datasets/` 下各源文件
> **用途**：为 D2 长上下文阶段准备转换器（plain text → parquet → tokenized）

---

## 1. 总表

| # | 源名 | 路径 | 大小 | 格式 | Schema 关键列 | 转换难度 | 备注 |
|:--|:--|:--|--:|:--|:--|:--|:--|
| 1 | ProLong-Data-512K | `princeton-nlp/prolong-data-512K/` | 115G | MDS (Mosaic Streaming) | `domain`(str), `indices`(uint32[]), `input_ids`(uint32[]) | 🔴 难 | 预分词（Llama-3），需 streaming 库 + tokenizer decode |
| 2 | Whole-Books | `ysngkil/whole-books/` | 26G | Parquet | `id,source,title,text` | 🟢 易 | 纯文本，直接提取 `text` 列 |
| 3 | NExtLong-128K | `caskcsg/NExtLong-128K-dataset/` | 24G | JSONL (104 files) | `text` | 🟢 易 | 纯文本，直接提取 |
| 4 | LongAlign-10k | `THUDM/LongAlign-10k/` | 768M | JSONL (1 file) | `dataset,id,messages,length` | 🟡 中 | Chat 格式，需展平 messages |
| 5 | mix-context-128k | `ghostcc3/mix-context-post-training-128k/` | 33G | Parquet (227 files) | `input_ids,position_ids` | 🔴 难 | 预分词（Llama-3），需 tokenizer decode |

**总计**：~199G，其中纯文本 ~51G（Whole-Books + NExtLong + LongAlign），预分词 ~148G（ProLong + mix-context）

---

## 2. 逐源详细分析

### 2.1 ProLong-Data-512K（115G · MDS 格式 · 🔴 难）

- **格式**：Mosaic ML Streaming Format（`.mds` + `index.json`）
- **子目录**：`arxiv/`（含 128 个 shard，proc00-64 ~ proc63-64）
- **Schema**：`domain`(str), `indices`(uint32[]), `input_ids`(uint32[])
- **关键问题**：`input_ids` 是 **Llama-3 tokenizer 的 token ID**（非 BaiZe tokenizer_eod vocab 129,281）
- **转换方案**：
  1. 安装 `streaming` 库读取 MDS 文件
  2. 用 Llama-3 tokenizer 将 `input_ids` decode 回文本
  3. 转为 parquet（content 列）供 `preprocess_data.py` 分词
- **风险**：需确认 Llama-3 tokenizer 可用；MDS 读取可能需要特定 `streaming` 版本
- **替代**：如果 decode 太复杂，可跳过 ProLong，用 Whole-Books + NExtLong 替代

### 2.2 Whole-Books（26G · Parquet · 🟢 易）

- **格式**：Parquet
- **子集**：`doab/doab_whole.parquet` + `gutenberg/project_gutenberg-dolma-0000~6.parquet`
- **Schema**：`id, source, added, language, license, provenance, title, url, text`
- **内容**：Project Gutenberg 书籍 + DOAB 学术书籍，纯英文
- **转换方案**：直接提取 `text` 列 → parquet（content 列）
- **示例**：`text` = "December, 1971 [Etext #1]..."（独立宣言全文）
- **优势**：格式标准、内容质量高（经典书籍）、无版权问题（Public Domain）

### 2.3 NExtLong-128K（24G · JSONL · 🟢 易）

- **格式**：JSONL（104 个文件，`NExtLong-cosmopedia-v2_train-00000-of-00104.jsonl`）
- **Schema**：`text`（单列）
- **内容**：Cosmopedia v2 长文档，每条 ≥128K tokens
- **转换方案**：读取 JSONL → 提取 `text` → parquet（content 列）
- **优势**：格式最简单、文档足够长

### 2.4 LongAlign-10k（768M · JSONL · 🟡 中）

- **格式**：JSONL（单文件 `long.jsonl`）
- **Schema**：`dataset, id, messages, length`
- **内容**：长指令对话数据，`messages` = list[{role, content}]
- **转换方案**：展平 `messages` 为纯文本（`role: content\n` 拼接）→ parquet（content 列）
- **注意**：含 user/assistant 对话，不是纯文档；D2 可用作长指令训练

### 2.5 mix-context-post-training-128k（33G · Parquet · 🔴 难）

- **格式**：Parquet（227 个文件）
- **Schema**：`input_ids, position_ids`
- **关键问题**：`input_ids` 是 **Llama-3 tokenizer 的 token ID**（128000 = `<|begin_of_text|>`）
- **转换方案**：
  1. 用 Llama-3 tokenizer decode `input_ids` 回文本
  2. 转为 parquet（content 列）供 BaiZe tokenizer 重新分词
- **风险**：与 ProLong 相同的 tokenizer 不兼容问题

---

## 3. 转换器实现计划

### 3.1 优先级排序

| 优先级 | 源 | 原因 |
|:--|:--|:--|
| P0 | Whole-Books | 纯文本、格式标准、无依赖 |
| P0 | NExtLong-128K | 纯文本、格式最简 |
| P1 | LongAlign-10k | 小量、Chat 格式需展平 |
| P2 | ProLong-Data-512K | 最大但需 streaming 库 + Llama-3 tokenizer |
| P2 | mix-context-128k | 需 Llama-3 tokenizer decode |

### 3.2 转换器设计

**通用输出格式**：parquet（`content` 列），与 `convert_d1_sft_to_parquet.py` 一致

**P0 转换器**（Whole-Books + NExtLong）：
- 直接读取 parquet/jsonl → 提取 text → 写 parquet
- 可复用 `convert_d1_sft_to_parquet.py` 的 `--kind plaintext` 路径
- 预计 0.5 人日

**P1 转换器**（LongAlign）：
- 读取 JSONL → 展平 messages → 写 parquet
- 展平规则：`{role}: {content}\n` 拼接（与 SFT 转换器一致）
- 预计 0.5 人日

**P2 转换器**（ProLong + mix-context）：
- 前置条件：确认 Llama-3 tokenizer 可用（`transformers.AutoTokenizer.from_pretrained('meta-llama/Meta-Llama-3-8B')`）
- ProLong 额外需 `streaming` 库读取 MDS
- decode `input_ids` → text → parquet
- 预计 1 人日

### 3.3 时间线

- D2 在 S2 完成后启动（ETA ≈ 2026-12-25）
- P0 转换器可在 S2 期间 CPU 闲时编写（不读数据，只写脚本）
- P2 转换器需先确认 Llama-3 tokenizer 可用性

---

## 4. 注意事项

1. **tokenizer 不兼容**：ProLong 和 mix-context 使用 Llama-3 tokenizer（vocab 128,000），BaiZe 使用 `tokenizer_eod`（vocab 129,281）。必须 decode → re-tokenize，不能直接复用 token ID。
2. **文档长度筛选**：D2 各阶梯需按序列长度筛选文档（≥32K/≥64K/≥128K/≥256K/≥512K）。Whole-Books 和 NExtLong 需在转换时标注文档长度。
3. **D2 packing**：D2 需自定义 packing 逻辑（EOD 分隔 + attention mask 隔离），当前 Megatron `GPTDataset` 默认不做 packing。
4. **磁盘空间**：转换后的 parquet 预计 ~50-80G（纯文本部分），落 `/nas_user`（39T avail ✅）。
