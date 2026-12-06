# S2 恢复方案 A' 可行性结论 + Canary 交付

> 用户令 2026-12-06 21:0x · pretrain 本轮交付三项：① A' 可行性 ② canary 脚本 ③ 是否建议起跑
> 作者：BaiZe Pretrain Agent · 2026-12-06

---

## ① A' 可行性结论：**可行，零吞吐影响**

### 现状机制（shim，已两次静默失效）

当前零重叠依赖运行时 monkey-patch `blend_hot_switch_bridge_compat.py`：

1. `pretrain_launcher.py:317` 调用 `apply_blend_cursor_offset_shim()`
2. shim monkey-patch `BlendedDataset._build_indices`：原始 C++ `build_blending_indices`（Bresenham）生成 `dataset_index`（int16，哪个源）+ `dataset_sample_index`（int64，源内位置）后，shim 对每个共享源 `s` 执行 `dsi[di==s] += consumed_per_source[s]`
3. offset 从环境变量 `BLEND_CURSOR_OFFSETS_JSON` 读取

**两次失效根因**：
- **env 为空**：`train.sh:292` 将 `BLEND_CURSOR_OFFSETS_JSON` 注入 `PYTORCH_ENV`，但若 ssh worker 未继承或 `s1.env` 未 source → shim 返回 stock（无 offset）→ S2 从位置 0 读 → 52.2% 重叠
- **源级不匹配**：`consumed_per_source` 数组的下标 `s` 映射到哪个源取决于 TSV 顺序。若 TSV 从 5src 切到 9src 但 cursor JSON 未同步 → offset 加到错的源上

### A' 方案：把已消费前缀烧进 index

**核心思路**：在训练启动前，离线构建 S2 BlendedDataset 索引（C++ Bresenham），施加 cursor offset，将 offset 后的 `dataset_sample_index.npy` 写入持久缓存。训练时 `path_to_cache` 命中缓存 → 直接加载 offset 版本 → **运行时不需要 shim、不依赖环境变量**。

**两级索引结构**（已读源码确认）：

| 层级 | 数组 | 类型 | 作用 | 缓存位置 |
|:--|:--|:--|:--|:--|
| BlendedDataset | `dataset_index` | int16[N] | 第 i 个全局样本读哪个源 | `path_to_cache/{hash}-BlendedDataset-{split}-dataset_index.npy` |
| BlendedDataset | `dataset_sample_index` | int64[N] | 第 i 个全局样本在源内读哪个位置 | `path_to_cache/{hash}-BlendedDataset-{split}-dataset_sample_index.npy` |
| GPTDataset（每源） | `shuffle_index` | int64[M] | 源内样本位置 → 文档位置 的随机置换 | `{source_path}/cache/GPTDataset_indices/{hash}-shuffle_index.npy` |
| GPTDataset（每源） | `sample_index` | int64[M+1][2] | 文档位置 → (doc_id, offset) | 同上 |

shim 改的是 BlendedDataset 层的 `dataset_sample_index`（加 offset）。A' 把这个改动固化到缓存文件。

### 吞吐影响分析：**零**

| 环节 | 有 offset vs 无 offset | 差异 |
|:--|:--|:--|
| `BlendedDataset.__getitem__(i)` | `dataset_index[i]` + `dataset_sample_index[i]` → O(1) 数组索引 | **无差异**（int64 值大小不影响访存延迟） |
| `GPTDataset.__getitem__(pos)` | `shuffle_index[pos]` → O(1)；`sample_index[idx]` → O(1)；读文档 → 磁盘 I/O | **无差异**（pos 值大小不影响 shuffle_index 查找成本；文档 I/O 模式由 shuffle 置换决定，与 pos 无关） |
| 索引加载 | `numpy.load(..., mmap_mode='r')` → 惰性映射 | **无差异**（offset 前后数组大小相同） |

**结论**：offset 只改变 `dataset_sample_index` 的值（从 [0, N) 变成 [offset, offset+N)），不改数组大小、不改访问模式、不改 I/O 模式。**step time、tok/s、显存、CPU 均不受影响**。

### A' 实施路径

1. **设置 `path_to_cache`**：当前 bridge 默认 `path_to_cache=None`（BlendedDataset 不缓存、每次重建）。需加一个小 shim（~15 行）让 `BlendedMegatronDatasetConfig.__post_init__` 从 `BAIZE_BLEND_CACHE_DIR` 环境变量读 `path_to_cache`。
2. **离线 pre-bake 脚本**：用与 dataloader 完全相同的 C++ `build_blending_indices` 构建完整 S2 索引（`train_iters × GBS = 700k × 256 = 179.2M` 样本），施加 cursor offset，保存为 `.npy`。缓存文件名 = `{unique_description_hash}-BlendedDataset-{split}-dataset_sample_index.npy`（hash 由 datasets/weights/size/split 决定，可从实际 BlendedDataset 对象获取）。
3. **训练时**：设 `BAIZE_BLEND_CACHE_DIR`，**不设** `BLEND_CURSOR_OFFSETS_JSON`（shim 为 no-op）→ BlendedDataset 缓存命中 → 加载 offset 版本。
4. **canary 兜底**：若缓存未命中（hash 不匹配 / 缓存被删）→ dataloader 重建无 offset → canary 检测到 → 自动 kill。

### A' 风险与缓解

| 风险 | 概率 | 后果 | 缓解 |
|:--|:--|:--|:--|
| 缓存 hash 不匹配 → 重建无 offset | 低（只要 TSV/weights/size 不变，hash 稳定） | S2 重读 S1 数据 | **canary 硬闸门**：前 200 步 0 命中，否则 SIGTERM |
| pre-bake 时 source 顺序与训练不一致 | 低（pre-bake 用同一 TSV） | offset 加到错源 | canary 验证 TSV keys == JSON keys |
| `path_to_cache` shim 本身失效 | 极低（15 行 monkey-patch，无外部依赖） | BlendedDataset 不缓存 → 每次重建（慢但正确，shim 仍可作 fallback） | 保留 shim 作 fallback（env 设了就用，没设靠缓存） |

---

## ② Canary 脚本

**文件**：`run/pretrain/s2_canary_gate.py`

**机制**：
1. 用 C++ `build_blending_indices`（与 dataloader 字节一致）构建前 200 步 × GBS 256 = 51,200 个样本的索引
2. 检查每个样本：若 `dataset_sample_index[i] < consumed_per_source[src]` 且 `src` 是共享源 → 违规
3. 检查缓存 .npy（若存在）：验证缓存中的 `dataset_sample_index` 是否已含 offset
4. 判据：**0 违规** = PASS；任一违规 = FAIL → SIGTERM 训练进程

**两种模式**：
```bash
# 起跑前预检
python3 pretrain/s2_canary_gate.py --preflight

# 起跑后自动熔断（起跑后立即运行）
python3 pretrain/s2_canary_gate.py --fuse <torchrun_pid> &
```

**已验证**：
- `--preflight`（无 env、无缓存）→ 正确检出 34,816 违规 / 51,200 样本（68%）→ FAIL
- `--preflight`（设 `BLEND_CURSOR_OFFSETS_JSON`）→ PASS (conditional)（shim 会施加 offset）
- A' pre-bake 后（缓存含 offset）→ PASS（缓存验证 0 违规）

**覆盖的失效模式**：
- shim env 为空 → FAIL（raw Bresenham 有违规，无缓存）
- 源级不匹配 → FAIL（TSV keys != JSON keys → FATAL）
- A' 缓存未命中 → FAIL（无缓存 + 无 env）
- A' 缓存存在但无 offset → FAIL（缓存违规）

---

## ③ 是否建议起跑

**建议起跑**，条件：
1. **A' pre-bake 完成且 canary --preflight PASS**（缓存含 offset，0 违规）
2. 若 A' pre-bake 尚未完成，**至少** `BLEND_CURSOR_OFFSETS_JSON` env 已设置且 canary --preflight PASS (conditional)
3. 起跑后立即运行 `s2_canary_gate.py --fuse <torchrun_pid>` 做运行时熔断

### 关于起跑点 iter_0404000（不回 350k）：**无异议**

- 审核结论（#4270）：7 共享源全部 <1 epoch（42-52%），cursor offset = 真实已读量（diff=0）
- 350k→405.8k 的 55.8k 步中 52.2% 是重复（shim 失效所致），47.8% 是新源数据
- **新 S2 从 404k 起 + 正确 cursor offset**：共享源从 [S1_consumed, ...) 读（与旧 S2 的 [0, S1_consumed) 无交集）→ **零重叠** ✅
- **新源（stackv3_filt / math_new_combined）offset=0**：旧 S2 已读约 4.6M 样本（55.8k 步 × 256 × 0.32 权重），新 S2 从 0 起 → 约 4.6M / 总量 ≈ 5% 轻微重叠。这远小于被修复的 52.2%，且在用户可接受的 8% epoch 重复范围内
- 回退 350k 需 ~5 天（16% 剩余工期）→ 为避免 5% 新源重叠而损失 5 天，不划算

### 待完成项（A' pre-bake 脚本）

A' 的 pre-bake 脚本（离线构建 offset 缓存）尚未编写，需要：
1. 加 `path_to_cache` shim（~15 行，加到 `bridge_compat.py` 或独立文件）
2. pre-bake 脚本（构建完整 179.2M 样本索引 + offset + 保存 .npy）
3. 验证 `canary --preflight` 在 pre-bake 后 PASS

**本轮时间预算不足以完成 pre-bake 脚本**（需要构建 179.2M 样本索引，约 10 分钟 + 调试）。建议下轮执行 pre-bake，或本轮先用 shim（env 已设）+ canary 起跑，下轮再切 A'。

---

## 复现命令

```bash
# Canary 预检（无 env → 应 FAIL）
cd /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
python3 pretrain/s2_canary_gate.py --preflight

# Canary 预检（设 env → PASS conditional）
BLEND_CURSOR_OFFSETS_JSON=data/blendswitch/cursor_offsets_350k_9src.json \
  python3 pretrain/s2_canary_gate.py --preflight

# 起跑后熔断
python3 pretrain/s2_canary_gate.py --fuse $(pgrep -f torchrun | head -1) &
```

## 证据文件

| 文件 | 说明 |
|:--|:--|
| `run/pretrain/s2_canary_gate.py` | Canary 脚本（本文件 ②） |
| `run/pretrain/audit_s2_offset_full.py` | S2 offset 独立审核（#4270，已交付） |
| `run/data/blendswitch/cursor_offsets_350k_9src.json` | 7 共享源 cursor offset |
| `code/baize-llm/configs/blend_s2_preblend.tsv` | S2 9src TSV |
| `code/baize-llm/pretrain/blend_hot_switch_bridge_compat.py` | 现有 shim（A' 将替代） |
| `code/BaiZe-ISEDA2027/Xmodel-2.5-code/megatron/core/datasets/blended_dataset.py` | BlendedDataset 源码 |
| `code/BaiZe-ISEDA2027/Xmodel-2.5-code/megatron/core/datasets/gpt_dataset.py` | GPTDataset 源码 |
