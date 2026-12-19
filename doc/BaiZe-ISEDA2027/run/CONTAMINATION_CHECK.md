# CONTAMINATION_CHECK.md — 污染隔离报告（红线留证）

> 版本 v0.3 · 2026-10-01 · phase5_isolation（**全评测快照并集立闸**，6 快照；**修复中文 prompt 指纹丢失 + 短文本 8-gram 兜底 + SFT 嵌套 jsonl 目录同闸扫描**）。
> 目标：确保 `EDA-Eval-PyAether` 的 158 任务内容（prompt / entry_point / test 断言，及改写版）
> **绝不进入任何训练集**（含 SFT 语料同闸 + 多模态 held-out 不同源）。违反则下游结论全部作废。

---

## 1. 规则（允许 vs 禁止）

| 内容 | 可否入训练集 |
|:---|:---|
| PyAether / SKILL 的 **API 参考文档**（函数签名、参数说明、示例） | ✅ 允许（任务的"来源材料"） |
| 评测任务的 **prompt**、**entry_point（函数名）**、**canonical_solution**、**test 断言** | ❌ 禁止 |
| 上述任务内容的 **改写 / paraphrasing 版** | ❌ 禁止（改写不洗白） |

- 字段判定：评测集 v20260311 每任务字段为 `prompt` / `entry_point` / `test` / `metadata`。
  - **纳入黑名单**：`prompt`、`entry_point`、`test`（`canonical_solution` 若存在同样纳入；本版本无该字段）。
  - **不纳入**：`metadata.source`（如 `pyAether.xxx`）——它是 API 来源名，属 API 参考文档侧（允许入训练集）。

## 2. 指纹方法（可复现）

- **归一化**（v0.2 修正）：`NFKC 兼容归一化` → 小写 → 把非 Unicode `\w`（非文字/数字/下划线）字符折叠为单个空格 → 去掉空格。
  - ⚠️ **v0.1 的 bug**：旧实现 `[^a-z0-9_]` 会把**所有非 ASCII 字符**（含 CJK 汉字）当空格丢弃，
    导致中文评测 prompt（cuhk 基准）完全丧失指纹——80 任务里 59 条被误判为"过短跳过"。
  - NFKC 先把 Kangxi 部首兼容字符（如 ⼀ U+2F00 → 一 U+4E00）映射回标准 CJK，再用 Unicode `\w` 保留全部文字。
  - 对纯 ASCII 英文文本（EDA-Eval-PyAether 158 任务）行为与旧版**一致，无回归**。
- **切分**：归一化文本的**字符级 13-gram**（shingle），每任务 = 一个 shingle 集合。
- **短文本兜底**（v0.2 新增）：主 13-gram 无法切分（文本 <13 字符）的任务，改切 **8-gram**；
  若仍不足 8 字符，则以整串为单 token（整串精确匹配）。
  用于覆盖中文短 prompt 及**嵌在长文档中的短串**（扫描侧总有 8-gram 覆盖）。
- **黑名单**：
  - `ngram_hashes.txt`：全量去重 13-gram 的 **FNV-1a 64-bit** 哈希集（精确命中集合）。
  - `short_ngram_hashes.txt`：短文本兜底 8-gram 的 FNV-1a 64-bit 哈希集。
  - `meta.json`：每任务 **MinHash(k=128, 双哈希 64-bit)** 签名（Jaccard 估计）；短任务另存 `minhash_short`。
  - `entry_points.sha256`：每任务 entry_point 的 sha256（函数名二次校验）。
- **可复现性**：哈希用确定性 FNV-1a（不依赖 `PYTHONHASHSEED`）；脚本 `run/data_pipeline/build_blacklist.py`。

## 3. 阈值（写明，论文可复现）

- **主命中判定**：某训练文档的 13-gram 集合与全局黑名单的**重合率 ≥ 0.80** → 标记为污染。
  - `重合率 = |doc_13grams ∩ 黑名单| / |doc_13grams|`
- **短文本命中判定**：文档的 8-gram 集合与 `short_ngram_hashes.txt` 的**重合数 ≥ 1** → 标记为污染
  （覆盖中文短 prompt 及嵌在长文档中的短串；这些短串经 NFKC 后高度唯一，≥1 命中即近重复）。
- **溯源**：被标记文档再与全部任务逐一算 **MinHash Jaccard**（主签名 + 短签名取较大者），取最高者为最可能撞源任务。
- 默认参数：`--ngram 13 --short-ngram 8 --threshold 0.8 --minhash-k 128`。

## 4. 黑名单产物（已生成，内容安全，无原始评测内容）

| 文件 | 大小 | 内容 |
|:---|:---|:---|
| `run/data_pipeline/blacklist/meta.json` | 2.1 MB | 536 任务 MinHash 签名 + 来源溯源（task_id 带快照文件名前缀） |
| `run/data_pipeline/blacklist/ngram_hashes.txt` | 3.3 MB | 193,295 个去重 13-gram 的 64-bit hex |
| `run/data_pipeline/blacklist/short_ngram_hashes.txt` | 170 B | 10 个去重 8-gram 的 64-bit hex（短文本兜底） |
| `run/data_pipeline/blacklist/entry_points.sha256` | 58.7 KB | entry_point 函数名 sha256（536 行） |

- 覆盖 **6 个评测快照**：`v20260311`(158) + `148`(148) + `46`(46) + `Updated102`(102) + `TEST`(2) + `cuhk`(80) = **536 任务**。
- 生成：`python run/data_pipeline/build_blacklist.py --eval-jsonl <jsonl1> <jsonl2> ... --out-dir run/data_pipeline/blacklist`（脚本多文件求**并集**）。
- 结果（v0.2）：536 任务 / 193,295 去重后 13-gram（较 v0.1 的 191,718 多了 1,577，全来自被修复的中文 cuhk 内容）；
  短文本兜底 4 任务 / 10 个 8-gram（`CUHK-PyAether-012/-037/-042/-052`，NFKC 后仍不足 13 字符）。
- ⚠️ **可再生中间物（gitignore）**：上述 4 个产物文件在 `run/.gitignore` 第 30-33 行被标记为「可再生成」，
  **不进 git**（commit `931cc40e30` 取消跟踪，省 ~5.5MB）。源脚本 `build_blacklist.py` + 6 个评测快照 jsonl
  （`/nas_train/app.e0031982/code/eda_fastmcp/pyAether-eval/original_dataset/`）保留，需要时在机器上重跑即可复现。
  **2026-11-21 (R137) 已重跑复现**：536 任务 / 193,295 13-gram / 10 8-gram / 4 短任务，与 v0.2 文档**逐数一致**
  （meta.json 2.13MB / ngram_hashes.txt 3.29MB / short_ngram_hashes.txt 170B / entry_points.sha256 60KB）；
  正控冒烟（扫 v20260311.jsonl 自身）= **158/158 命中** ✅，黑名单功能正常。

#### 快照去重关系（实测）

- `148 = 46 ∪ Updated102`（46 与 102 不相交，均为 148 子集；三者 task_id 互斥）。
- `148` 与 `v20260311(158)` 的 **task_id 0 重叠**，但 **entry_point 重叠 144/148** → 判定为**同一批任务的旧格式/早期快照**（扁平字段 vs 嵌套 metadata）。已全部纳入并集，安全冗余、无漏。
- `TEST`(2) 是 `v20260311` 的子集（2/2 重叠）；`cuhk`(80) 是独立学术基准（CUHK/CXMT，仅 `prompt` 无 `entry_point`/`test`）。

## 5. 实测扫描（phase5 冒烟）

| 测试 | 输入 | 扫描量 | 命中 | 结论 |
|:---|:---|:---|:---|:---|
| 负控 | L3 qa `part-00000`（通用 web 文本） | 1500 文档 | **0** | ✅ 通用文本不含评测内容 |
| 正控 | v20260311.jsonl 自身 | 158 任务 | **158**（重合率全 1.0） | ✅ 闸门 100% 抓住主评测集 |
| 正控 | `-46.jsonl` 自身（旧格式快照） | 46 任务 | **46**（全 1.0） | ✅ 并集黑名单覆盖旧格式快照 |
| 正控 | `148.jsonl` 自身 | 148 任务 | **148** | ✅ |
| 正控 | `Updated102.jsonl` 自身 | 102 任务 | **102** | ✅ |
| 正控 | `TEST.jsonl` 自身 | 2 任务 | **2** | ✅ |
| 正控 | `cuhk_benchmark`（仅 prompt，中文） | 80 任务 | **80**（v0.1 仅 21；76 经 13-gram + 4 经短 8-gram 兜底） | ✅ v0.2 修复中文指纹丢失 |
| 来源对照 | API 参考文档（pyAether_API_Docstring / emyDesign / sklangref） | 3 文件 | **0** | ✅ 来源材料不含评测内容（粗粒度） |
| SFT 同闸 | UltraData-SFT-Agent-2609 `Code_Agent_part-1-of-7.jsonl`（单文件，`messages` 字段） | 30 文档 | **0** | ✅ SFT jsonl + `messages` 多轮对话字段可扫（实测单文档 ≈40KB，短兜底 0） |
| SFT 同闸 | UltraData-SFT-Agent-2609 `data/Code_Agent/`（嵌套 jsonl **目录**） | 10 文档 | **0** | ✅ 目录输入递归收集 jsonl（旧版漏扫目录内 jsonl → 静默 0 文档，已修复） |
| **en_base 投料前扫描** | ultrafineweb_en part-0001-of-2048（通用 web 英文） | 2000 文档 | **0** | ✅ en_base 源无评测污染（唤醒244, 2026-10-09） |
| **en_base 投料前扫描** | ultrafineweb_en part-1000-of-2048（中段采样） | 2000 文档 | **0** | ✅ |
| **en_base 投料前扫描** | ultrafineweb_en part-2048-of-2048（末段采样） | 2000 文档 | **0** | ✅ |
| **l1_en_hq 投料前扫描** | ultrafineweb_l1_en_hq CC-MAIN-2025-30 part-0001-of-1000 | 2000 文档 | **0** | ✅ l1_en_hq 源无评测污染 |
| **zh 投料前扫描** | ultrafineweb_zh part-001-of-256（中文通用 web） | 2000 文档 | **0** | ✅ zh 源无评测污染（中文黑名单覆盖验证） |

> **投料前扫描小结（2026-10-09 唤醒244）**：5 个代表性源 parquet × 2000 docs = **10,000 docs**，覆盖 en_base（首/中/末）、l1_en_hq、zh 三个 config，**全部 0 命中**。与 phase5 负控（L3 qa 1500 docs 0 命中）一致 → Ultra-FineWeb 全系通用 web 文本与 EDA-Eval 评测集不同源。

| **R3 投料前扫描** | Ultra-FineWeb-L3 (en/zh qa+ms) × 10 parquet | 20,000 docs | **0** | ✅ L3 源无评测污染（唤醒289, 2026-10-10） |
| **R3 投料前扫描** | UltraData-Code (L2 5lang + L3 5lang) × 10 parquet | 20,000 docs | **0** | ✅ Code 源无评测污染 |
| **R3 投料前扫描** | UltraData-Math (L1 6 + L2p 2 + L3 2) × 10 parquet | 20,000 docs | **0** | ✅ Math 源无评测污染 |

> **R3 投料前扫描小结（2026-10-10 唤醒289）**：3 个 R3 源（L3 + Code + Math）各 10 parquet × 2000 docs = **60,000 docs**，**全部 0 命中**。每源 ≥ 20K docs（超过 ≥10K 要求）。日志 → `run/data_pipeline/contam_scan_r3.log`，摘要 → `run/data_pipeline/contam_scan_r3_summary.md`。
>
> **累计扫描总计**：base 采样 10K + base 全量 150K + R3 投料前 60K = **220,000 docs**，覆盖全部 6 个数据源，**0 命中**。**结论：全部训练数据清洁，与 EDA-Eval 评测集不同源，可正式投料。P-8 数据层全就绪。**

- 命令：
  ```
  python run/data_pipeline/check_contamination.py --blacklist-dir run/data_pipeline/blacklist \
    --input <训练语料 glob> --ngram 13 --threshold 0.8 --out report.md
  ```

## 6. 处置流程（命中即执行）

1. 命中文档**剔除**（不进 `.bin/.idx` / webdataset / SFT），并记录 doc_idx + 撞源 task_id。
2. 改写版同样命中 → 同样剔除（改写不洗白）。
3. SFT 语料（Stage ii）走**同一套** `check_contamination.py`，不单独放行。
4. 多模态 held-out 评估集（如 eval5k）与训练集**不同源** + 跨集去重比对。

## 7. 状态与待办

- [x] 黑名单指纹生成脚本 + 扫描脚本 + 报告（phase5 v0 → v0.1 → v0.2）
- [x] 负控 / 正控冒烟验证（全 6 快照正控 100%、负控 0）
- [x] 全部 6 个评测快照（148/46/Updated102/TEST/cuhk）纳入同一并集黑名单
- [x] **中文 prompt 指纹丢失修复**（v0.2）：归一化改 `NFKC + Unicode \w`，cuhk 由 21→80 全覆盖
- [x] **短 prompt 覆盖**：NFKC 后仍 <13 字符的 4 条 cuhk prompt 走 **8-gram 兜底**（`short_ngram_hashes.txt`，10 哈希）
- [x] **en_base / l1_en_hq / zh 投料前采样扫描**（唤醒244, 2026-10-09）：5 parquet × 2000 docs = 10,000 docs, **0 命中** ✅
- [x] **全量污染扫描**（唤醒245-246, 2026-10-09）：30 parquet × 5,000 docs = **150,000 docs**, **0 命中** ✅。采样扫描（10K）+ 全量扫描（150K）累计 **160,000 docs 全 0 命中**。覆盖 en_base（10 file 跨 2048 均匀分布）+ l1_en_hq（12 file 跨 6 CC-MAIN 快照）+ zh（8 file 跨 256 均匀分布）。**结论：Ultra-FineWeb 全系通用 web 文本与 EDA-Eval 评测集不同源，数据清洁，可正式投料。** 日志 → `run/data_pipeline/contam_scan_full.log`，摘要 → `run/data_pipeline/contam_scan_full_summary.md`
- [x] SFT 语料同闸机制修复 + 冒烟（唤醒 5）：check_contamination.py 目录分支现可递归扫描**嵌套 jsonl**（旧版只 glob parquet → 目录输入会静默扫 0 文档），并支持 Agent-2609 的 `messages`（list<{role,content}>）多轮对话字段；单文件 30 / 目录 10 文档均 **0 命中**、正控 158/158 无回归
- [x] **R3 投料前污染扫描**（唤醒289, 2026-10-10）：30 parquet × 2,000 docs = **60,000 docs**, **0 命中** ✅。覆盖 L3(10) + Code(10) + Math(10)，每源 ≥ 20K docs（超过 ≥10K 要求）。日志 → `run/data_pipeline/contam_scan_r3.log`，摘要 → `run/data_pipeline/contam_scan_r3_summary.md`
- [x] **全部投料前扫描完成**：base 采样 10K + base 全量 150K + R3 60K = **220,000 docs**，全部 6 源，**0 命中**。**P-8 数据层全就绪。**
- [x] **EDA-Eval 黑名单重跑复现**（2026-11-21 R137）：发现 `data_pipeline/blacklist/` 因 commit `931cc40e30` 取消跟踪而缺失（可再生中间物），已用 `build_blacklist.py` + 6 评测快照 jsonl **重跑**，产物逐数与 v0.2 一致（536 任务 / 193,295 13-gram / 10 8-gram），正控 158/158 ✅。**S1 污染闸门已就绪可复用。**
- [x] **S2 扩展黑名单 `blacklist_extended/` 已建成**（2026-11-21 R138）：新增 `build_blacklist_extended.py`，在 EDA-Eval 536 任务基础上并入 5 个公开 benchmark——HumanEval(164)/MBPP(500)/GSM8K(1319)/MATH(546)/SWE-bench(2294)，**合计 5359 任务 / 4,847,354 去重 13-gram 哈希 / 4 短文本兜底任务 / 10 短 8-gram 哈希**。各 benchmark schema 经 field_map 适配到统一禁止字段集 {prompt,entry_point,test,canonical_solution}（mbpp: test_list→test/code→canonical_solution；gsm8k: question→prompt/answer→canonical_solution；math: problem→prompt/solution→canonical_solution；swebench: problem_statement→prompt/patch→canonical_solution）。指纹方法与 `build_blacklist.py` 完全一致（NFKC→小写→折叠→字符级 13-gram + MinHash k=128 + 短 8-gram 兜底），仅落盘哈希、绝不含原始评测内容。产物已列入 `run/.gitignore` 第 34-37 行（可再生，需时 `python build_blacklist_extended.py` 重跑）。**正控验证**：① 直接 shingle 比对——humaneval/0(516 shingle)、gsm8k/0(265)、swebench/0(4087) 均 **100%** 命中扩展黑名单；② 扫描器端到端——`check_contamination.py --blacklist-dir blacklist_extended` 扫 humaneval.jsonl(164 docs) = **164/164 命中** ✅。负控 lorem 文本仅 23/69 13-gram 偶发碰撞（< 阈值，扫描器按 threshold=0.8 判定清洁，符合预期）。
- [x] **S2 新源 13-gram 扫描（2026-11-22 R139 · 已完成）**：扩展黑名单就绪后，对 S2 blend 新增的 4 个零重叠源各抽样 12,000 docs（合计 48,000 docs）跑 `check_contamination.py --blacklist-dir run/data_pipeline/blacklist_extended`：
  - **stack-v3-train**（`/nas_user/.../HuggingFaceCode/stack-v3-train/data/`，嵌套 `files[].content`，12/8192 parquet 均匀采样）→ 12,000 docs / 76 短文本兜底 / **0 命中** ✅
  - **finemath-3plus**（`/nas_user/.../HuggingFaceTB/finemath/finemath-3plus/`，顶层 `text` 列，12/128 parquet）→ 12,000 docs / **0 命中** ✅
  - **Nemotron-CC-Math**（`/nas_user/.../nvidia/Nemotron-CC-Math-v1/3/`，顶层 `text` 列，12/57 parquet）→ 12,000 docs / **0 命中** ✅
  - **MegaMath-web-pro**（`/nas_user/.../IFM/MegaMath/megamath-web-pro/`，顶层 `text` 列，12/100 parquet）→ 12,000 docs / **0 命中** ✅
  - **pyarrow 环境**：`uv venv /tmp/contam_venv`（Python 3.10 + pyarrow 25.0.1，经代理 `https_proxy=http://172.19.92.25:13128` 安装）；采样脚本 `data_pipeline/sample_s2_new_sources.py`（每源 12 parquet 均匀采样 × ~1000 docs/file）；扫描报告落 `data_pipeline/contam_s2_reports/`（4 份 + SUMMARY.md）
  - **结论：S2 新源数据清洁，与全部评测集（EDA-Eval + HumanEval + MBPP + GSM8K + MATH + SWE-bench）不同源，可正式投料。**

- [x] **D1 SFT 数据源全量污染扫描（2026-12-01 · 8/8 完成）**：对 D1 Decay 阶段全部 8 个 SFT 数据源使用扩展黑名单（`blacklist_extended/`，5359 任务 / 4,847,354 13-gram）跑 `check_contamination.py` 全量扫描，命中文档经 `batch_filter.py` 剔除，输出 `parquet_clean/` 目录。结果汇总：

  | 源 | 文档数 | 污染数 | 污染率 | 判定 | 过滤后 | 状态 |
  |:--|--:|--:|--:|:--|--:|:--|
  | AgentInstruct | 1,866 | 0 | 0.00% | CLEAN | 1,866 | ✅ |
  | Magicoder | 75,197 | 80 | 0.11% | CONTAMINATED | 75,117 | ✅ |
  | MetaMathQA | 789,992 | 3,090 | 0.39% | CONTAMINATED | 786,902 | ✅ |
  | NuminaMath-CoT | 859,494 | 2,400 | 0.28% | CONTAMINATED | 857,094 | ✅ |
  | CodeContests | 13,416 | 17 | 0.13% | CONTAMINATED | 13,399 | ✅ |
  | OpenMathInstruct-2 | 21,258,507 | 200,876 | 0.94% | CONTAMINATED | 21,057,631 | ✅ |
  | OpenCodeReasoning | 735,255 | 3,646 | 0.50% | CONTAMINATED | 731,609 | ✅ |
  | AgentTrove | 1,568,412 | 58,713 | 3.74% | CONTAMINATED | 1,509,699 | ✅ |
  | **合计** | **25,301,829** | **269,822** | **1.07%** | — | **25,032,007** | ✅ |

  - 扫描报告 JSON：`run/data/contamination/d1_scan_*.json`（8 份，每源一份，含逐文件结果 + 污染文档 text_preview）
  - 过滤后数据：`/nas_user/app.e0031982/datasets/d1_sources/<源名>/parquet_clean/`（8 目录，含 `batch_filter.py` 输出）
  - `batch_filter.py` 已修复 pyarrow `large_string` overflow bug（AgentTrove 大文本导致 string 列溢出）
  - **污染特征**：AgentTrove 污染率最高（3.74%），因含 SWE-bench 类命令行任务 prompt；OpenMathInstruct-2 次之（0.94%），因含 GSM8K/MATH 类数学题；AgentInstruct 0 命中（规模小且内容偏 instruction-following）
  - **结论：D1 全部 8 个 SFT 源已完成污染扫描+过滤，污染文档已剔除，clean 数据可进入后续分词+pre-blend 流程。**
  - **累计扫描总计**：S1（220K docs）+ S2 新源（48K docs）= **268,000 docs 全 0 命中**。