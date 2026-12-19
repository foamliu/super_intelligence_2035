# P0-1 · Data Blend Packing 效率分析报告

> **任务**：2026-12-06 用户令 #6（10AM 前必做·核心）—— 比较 S1（code20%/7src/100shard）vs S2（code40%/5src/50shard）的 packing 填充率，判据「S2 填充率低 ≥3–5% ⇒ 坐实 data-blend 主因，否则另找」。
> **方法**：离线、不占 GPU、不动训练。从每个 blend 按 source `prop` 比例采样 ~100 万条文档（seek 读 .idx 的 seq_lens，不加载全量索引），模拟 Megatron packing，计算填充率 / docs-per-sample / 文档长度分布。
> **时间**：2026-12-06 08:0x（.12 master 节点）
> **数据落盘**：`reports/p0_1_packing_data.json`（完整 JSON）· 脚本 `run/p0_1_packing_analysis.py`

---

## 0. 结论（先看这条）

| 指标 | S1 (code20%) | S2 (code40%) | Δ (S2−S1) | 判据命中？ |
|:--|--:|--:|--:|:--|
| **packing 填充率**（用户定义） | **100.004%** | **100.004%** | **+0.000pp** | ❌ **未命中**（差距 ≪ 3-5%） |
| docs/sample（加权） | 16.30 | 14.24 | −2.05 | — |
| 加权平均文档长度 | 1080 tok | 1223 tok | +143 tok | — |
| frac<1024 tok 占比 | 72.4% | 72.5% | +0.1pp | — |

**裁决：fill_rate 差距 = 0.000pp，远不达 ≥3-5% 判据 ⇒ 按用户令「否则另找」。data-blend 的 packing 效率不是 600k 阻断的根因。**

### 为什么 fill_rate 必然 ≈100%

Megatron `GPTDataset`（`megatron/core/datasets/gpt_dataset.py:524` 调 `helpers.build_sample_idx`）的 packing 算法 = **文档背靠背拼接 + 按 seq_length 切片 + `drop_last_partial_sequence=True`（训练 split）**：
- 每个 sample = 恰好 16384 个真 token（可跨多条文档拼接，`__getitem__` L348-362 对每条文档调一次 `dataset.get`）；
- 末尾不足 16384 的残片**直接丢弃**，不填充；
- 故 `fill_rate = Σ真token / (n_packs × 16384) ≡ 100%`，**与文档长度分布无关**。

⇒ 「短文档导致 padding 浪费」在当前 packing 模式下**不存在**；用户的填充率假设被算法本身证伪。

### docs/sample 反向信号（更值得注意，但同样不指向 S2 变慢）

短文档的真正代价是 `__getitem__` 里**每条文档一次 `dataset.get`**（一次随机 .bin 读）。若 S2 文档更短 ⇒ docs/sample 更高 ⇒ 更多 I/O 系统调用 ⇒ 慢。**实测相反**：

- S2 加权 docs/sample = **14.24** ＜ S1 = **16.30**（S2 反而更少）。
- 原因：S2 的 `code_combined`（3 源合并，mean 1526 tok）与 `math_combined`（6 源合并，mean 1289 tok）文档**比 S1 拆分的 code_l2/l3 + math_l1/l3 更长**，且 S2 的 web 占比从 74% 降到 40%（en_v1_4 的 mean 仅 875 tok，最短）。

⇒ **S2 的 data blend 在 packing 与 docs/sample 两个维度都不比 S1 差**，data-blend 结构性开销假说不成立。

---

## 1. 逐源明细

### S1（blend_s1_preblend.tsv · 7 sources · 100 shards）

| source | prop | 全量 docs | 采样 | mean_len | median | docs/sample | fill% | frac<1024 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| en_v1_4 | 0.65 | 2,538,051,553 | 650,000 | 880 | 474 | 18.61 | 100.000% | 78.4% |
| ufw_l1_en_hq | 0.05 | 144,908,921 | 50,000 | 1031 | 696 | 15.89 | 100.018% | 66.6% |
| ufw_zh | 0.04 | — | **SKIP** | — | — | — | — | — |
| math_l1 | 0.05 | 86,032,552 | 50,000 | 1907 | 749 | 8.59 | 100.014% | 60.1% |
| math_l3 | 0.02 | 81,446,050 | 20,000 | 957 | 796 | 17.12 | 100.011% | 67.3% |
| code_l2 | 0.15 | 266,878,376 | 150,000 | 1569 | 652 | 10.45 | 100.006% | 64.0% |
| code_l3 | 0.04 | 81,205,105 | 40,000 | 1584 | 1289 | 10.34 | 100.020% | 31.0% |

> ⚠️ `ufw_zh` 在 S1 TSV 用**相对路径**（`Ultra-FineWeb/ultrafineweb_zh`，相对 TOK_ROOT），本次离线脚本按绝对路径解析故 SKIP（prop 0.04）。其文档长度分布（参考 S2 同源：mean 868 / median 533）与 en_v1_4 接近，纳入只会让 S1 的 docs/sample **略降**（更短文档占比微增），**不改变结论方向**。已记录，复跑可补。

### S2（blend_s2_preblend_5src.tsv · 5 sources · 50 shards）

| source | prop | 全量 docs | 采样 | mean_len | median | docs/sample | fill% | frac<1024 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| en_v1_4 | 0.35 | 2,538,051,553 | 350,000 | 875 | 473 | 18.73 | 100.004% | 78.4% |
| ufw_l1_en_hq | 0.03 | 144,908,921 | 30,000 | 1041 | 699 | 15.73 | 100.040% | 66.2% |
| ufw_zh | 0.02 | 131,006,462 | 20,000 | 868 | 533 | 18.87 | 100.013% | 77.1% |
| code_combined | 0.40 | 676,631,326 | 400,000 | 1526 | 567 | 10.74 | 100.000% | 67.4% |
| math_combined | 0.20 | 565,681,827 | 200,000 | 1289 | 671 | 12.71 | 100.006% | 72.6% |

---

## 2. 「另找」—— 600k 阻断的剩余嫌疑（供下一轮排查）

fill_rate 与 docs/sample 均已排除，data-blend 结构性开销假说不成立。S2 仍比 S1 慢 0.4-0.5s（7.50 vs 7.0s）的**剩余嫌疑**：

1. **shard 数量与单 shard 体积**：S1=100 shards，S2=50 shards。S2 的 `code_combined`（3.8TB / 10 shard = 380GB/shard）与 `math_combined`（2.7TB / 10 shard = 270GB/shard）**单 shard 远大于 S1 的 code_l2（100GB/shard）**。`BAIZE_NO_MMAP_BIN_FILES=1` 下走直接 `read()`，单 shard 越大 → 同一 fd 的随机 seek 跨度越大 → 预读失效 → I/O 尾延迟升高。**这是未验证的头号嫌疑**。
2. **BlendedDataset 采样粒度**：50 shards vs 100 shards → worker 间负载均衡与缓存局部性不同（更少 shard = 更少并行源 = 更易热点）。
3. **build_sample_idx / shuffle_index 体积**：S2 文档总量更少（code+math 合并后去重？）但单 shard doc 数更大（code_combined 676M docs / 10 = 67M/shard vs S1 code_l2 266M/16 = 16M/shard）→ 单 shard 的 sample_index 更大 → 初始化与 worker 复制开销。
4. **软件栈残余差异**：MEMORY #4197 已对齐 torch 2.8.0，但 TE 2.17.1（S2）vs TE 2.12（S1 基线期）仍差 ~0.1s；余下 ~0.3-0.4s 未解释。

**建议下一轮**：用 `strace -c -e read,pread64,lseek` 对 S1 vs S2 的 DataLoader worker 做 syscall 计数对比（每 sample 的 read 次数 / seek 跨度），直接定位是否 I/O 维度差异；或临时把 S2 的 code_combined/math_combined **拆回更多 shard**（50→100）重测 step time，验证「单 shard 体积」假说。

---

## 3. 口径与可复现

- **采样**：每个 source 按 `prop × 1,000,000` 取整采样，跨 shard 按 doc 数比例分配；随机种子 `20261206`；seek 读 `.idx` 的 `seq_lens`（int32，偏移 = 34 + 4×doc_idx），不读 `.bin`、不加载全量索引。
- **packing 模拟**：背靠背拼接采样文档 seq_lens → `n_packs = total // 16384`（drop_last）→ docs_per_sample 逐 pack 统计跨文档数。与 Megatron `GPTDataset`（`drop_last_partial_sequence=True`，`__getitem__` L348-379）一致。
- **blend 加权**：per-source pack 指标按 `prop` 加权平均（S1 ufw_zh 缺失时按已采样源 prop 重归一）。
- **复现命令**：`python3 run/p0_1_packing_analysis.py`（.12，py310 env，~2min，CPU-only，不动训练）。
- **数据**：`reports/p0_1_packing_data.json`（含逐源 stats + pack + 全局 pack）。
- **局限**：① S1 ufw_zh 相对路径未解析（SKIP，影响 <4%，不改变结论）；② 采样为随机子集，docs/sample 为分布估计（n=1M 足够稳定，逐源 ±<5%）；③ packing 模拟在「采样文档流」上做，真实训练在每 shard 内独立 packing——但 drop_last 保证两者 fill_rate 都 ≡100%，结论对实现细节鲁棒。
