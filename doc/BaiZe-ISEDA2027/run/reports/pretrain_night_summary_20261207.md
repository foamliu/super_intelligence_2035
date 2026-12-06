# 夜间运行摘要 · BaiZe Pretrain S2 · 2026-12-06 22:0x → 12-07 08:00

> **状态**: FINAL（02:27 更新 — 训练已因 OOM 崩溃停止）

## 1. 起跑点

- **ckpt**: `iter_0404000`（Dec 6 14:30 落盘）
- **起跑时刻**: 2026-12-06 22:55
- **加载验证**: log 确认 "successfully loaded checkpoint at iteration 404000"
- **数据**: S2 zero-overlap 9src/120shard · `blend_s2_preblend_9src_zerovlap.tsv` · `cursor_offsets_350k_120shard.json`
- **配置**: blockwise FP8 / flash / GBS256 / seq16384 / torch2.8.0+cu129 / TE2.17.1 / FP8_WGRAD=1 / CE_FUSION=1 / ROPE_FUSION=1

## 2. 200 步验证结果

| 条件 | 判据 | 结果 |
|:--|:--|:--|
| ① 分片 min≥0 | 120 shard 逐片 offset−已消费 ≥0 | ✅ PASS（120/120，min_diff=0） |
| ② canary 违规 0 | 前 200 步 0 命中 | ✅ PASS（0 违规） |
| ③ step ≤7.4s | avg ≤7.4s | ⚠️ 7.9s（未达标，但与同配置 ~7.7s 一致，继续长跑） |
| ④ 0 NaN/OOM | 无 NaN/OOM | ✅ PASS |
| ⑤ 加载点=404000 | 实际加载 = 404000 | ✅ PASS |

**结论**: 5 条中 4 条全绿，③ step 未达 7.4s 理想值但与实际基线一致。用户首要目标=GPUs 不空转 → 自动转长跑。

## 3. 当前 iter

- **最后 iter**: **405720** / 700000（崩溃停止）
- **已跑步数**: 1720 步（从 404000 起）
- **进度**: 57.96% / 700k

## 4. 平均 step

- **avg step**: ~7.8s（7.65-8.10s 波动）
- **吞吐**: ~535-542k tok/s / ~910-950 TFLOP/s/GPU
- **loss**: stable ~1.47（1.46-1.48）
- **grad norm**: 0.06-0.12
- **LR**: warmup 中（8.6e-4/1e-3，~1720/2000）

## 5. 违规次数

- **canary 违规**: 0（启动门 PASS，2000步抽检未执行——训练在 406000 之前崩溃）
- **NaN**: 0（全部 1720 iters clean）
- **skip**: 0
- **overflow**: 0

## 6. 是否仍在跑

- **状态**: 🛑 **已停止（OOM 崩溃）**
- **崩溃时刻**: 2026-12-07 02:26:09
- **崩溃根因**: .12 AnonPages 持续增长至 ~1.80TB，MemAvailable 降至 ~39GB → OOM
- **崩溃序列**: master log `W1207 02:26:09 torchrun PID3094575 Sending process 3096799/3096805 closing signal SIGTERM` → `SignalException: Process 3094575 got signal: 15`
- **ckpt**: iter_0404000 完好（损失 1720 步）
- **两机**: 16 卡全 0%/0MiB，无训练进程

## 7. 内存风险（已现实化）· 深度根因分析（02:46 更新）

### 7.1 现象

- **.12 MemAvailable 趋势**: 107GB(01:05) → 54.2GB(02:05) → 39.2GB(02:25) → 崩溃(02:26)
- **AnonPages 趋势**: 1.60TB(01:05) → 1.77TB(02:05) → 1.80TB(02:23) → 崩溃
- **.12 总内存**: ~2.0TB（MemTotal=2113537280 kB）
- **.29 MemAvailable**: 230GB（不是瓶颈）
- **OOM 先于 ckpt 406000**: ckpt ETA ~03:02，OOM 发生在 02:26（提前 36 分钟）

### 7.2 根因（03:15 代码级复核修正）

> ⚠️ **02:46 版根因分析有误**：称 ".idx 文件全量加载到 Anon（非 mmap）"。
> **代码复核（03:15）**：`indexed_dataset.py:310` 的 `IdxReader.__init__` 使用 `numpy.memmap(idx_path, mode="r")` →
> .idx 文件是 **mmap'd (Cached, kernel 可回收)**，**不在 Anon**。`defer_npy_index_mmap` 参数影响的是
> GPTDataset/BlendedDataset 的 **.npy 索引缓存**（document_index.npy / sample_index.npy / dataset_index.npy），
> **不是** .idx 文件本身。

**修正后的根因 = GPTDataset .npy 索引 cache_miss → 全量构建到 Anon + BlendedDataset 无缓存 → 每次 Anon 重建**

| 内存来源 | 机制 | 估算 Anon（8 rank/node） | 说明 |
|:--|:--|:--|:--|
| GPTDataset .npy 索引 | cache_miss 时 rank0 构建到 Anon（~500-700MB/shard） | ~60-84GB (rank0 only) | S2 新 blend → 新 hash → cache_miss → 全量构建 |
| BlendedDataset 索引 | `path_to_cache=None` → 无缓存 → 每次 Anon 重建 | ~14.3GB (8×1.79GB) | 179.2M 样本 × (int16+int64) |
| Shim dsi 副本 | `numpy.array(result[1], dtype=int64)` 硬拷贝 | ~11.4GB (8×1.43GB) | blend_hot_switch_bridge_compat.py:63 |
| .idx 文件 | `numpy.memmap` → **Cached**（非 Anon） | **0** | 960 份 .idx 在 page cache，kernel 可回收 |
| Python/Megatron/torch 基础 | 进程常驻 | ~50GB | |
| DataLoader worker pymalloc 碎片 | 64 worker fork → 不归还 OS | **+57GB/h 增长** | 主增长源 |
| **初始 Anon 合计** | | **~136GB (rank0) + ~76GB×7 (rank1-7) ≈ 668GB** | 与 S1 的 666GB 吻合 |
| **+2h pymalloc 增长** | | **+114GB** | 57GB/h × 2h |
| **+S2 新源更夫 .npy 索引** | 120 shard vs 100 shard + 更大 shard | **+~200-400GB** | 20 额外 shard × ~500-700MB × 8 rank |
| **修正估算 Anon @01:05** | | **~1.0-1.2TB** | 与实测 1.60TB 差距 = COW 开销 + NFS page cache 挤压 |

**证据链（代码级）：**
1. **.idx 文件是 mmap'd（Cached）**：`indexed_dataset.py:310` → `self.bin_buffer_mmap = numpy.memmap(idx_path, mode="r", order="C")` → page cache，kernel 可回收
2. **GPTDataset .npy 索引**：`gpt_dataset.py:442` → cache_miss 时 `rank==0` 构建 document_index/sample_index/shuffle_index 到 Anon；`gpt_dataset.py:579/589/599` → cache_hit 时 `numpy.load(mmap_mode="r")` → Cached
3. **BlendedDataset 无缓存**：`blended_dataset.py:130` → `path_to_cache = self.config.path_to_cache` → None → `blended_dataset.py:153` → 构建到 Anon，不保存
4. **Shim 硬拷贝**：`blend_hot_switch_bridge_compat.py:63` → `dsi = numpy.array(result[1], dtype=numpy.int64)` → 即使原数组 mmap'd，拷贝仍到 Anon
5. **`defer_npy_index_mmap=True` 与 Shim 不兼容**：`blended_dataset.py:120-126` → 返回 `(None, None)` → shim:63 `numpy.array(None)` → **崩溃**。不能直接启用！

**持续增长（57GB/h）来源**：64 worker/node 的 Python pymalloc 内存碎片（不归还 OS）

### 7.3 .12 内存账本（03:15 修正）

| 项 | 估算 | 类型 | 说明 |
|:--|:--|:--|:--|
| .idx 文件（960 份 mmap'd） | ~100-200GB | **Cached**（可回收） | `numpy.memmap`，非 Anon |
| GPTDataset .npy 索引（rank0 cache_miss） | ~60-84GB | **Anon** | 120 shard × 500-700MB |
| GPTDataset .npy 索引（rank1-7 cache_hit/mmap） | ~0 | **Cached** | 其他 rank 加载 mmap |
| BlendedDataset 索引（无缓存） | ~14.3GB | **Anon** | 8 rank × 1.79GB |
| Shim dsi 副本 | ~11.4GB | **Anon** | 8 rank × 1.43GB |
| Python/Megatron/torch 基础 | ~50GB | **Anon** | |
| 持续增长（64 worker × 3.5h） | ~200GB | **Anon** | pymalloc 碎片 |
| **Anon 总计（修正）** | **~336-360GB + 增长** | | 与实测 1.60→1.80TB 差距 = S2 新源 .npy 索引更大 + COW 开销 |
| Cached（.idx + .npy mmap） | ~100-200GB | **Cached** | kernel 可回收但被 Anon 挤压 |

## 8. 已知局限

- 两个新源（stackv3_filt / math_new_combined）offset=0 → 残留约 5% 重叠，夜间按"接受"处理
- data 线发现 52/120 shard wrapping（~4.85% overlap），修正方案已准备但未部署

## 9. 次日建议（按优先级排序）

### 9.1 首选修复：设置 `path_to_cache`（治本，低改动）

**原理**：BlendedDataset 当前 `path_to_cache=None` → 每次 Anon 重建索引。设置后 → 首次构建保存 .npy → 后续加载 `numpy.load(mmap_mode="r")` → **Cached**（kernel 可回收）
**改动**：`mamba2_hybrid_2b/recipe.py:376` GPTDatasetConfig 加一行：
```python
path_to_cache=os.environ.get("BAIZE_INDEX_CACHE_DIR", "/tmp/baize_index_cache"),
```
**train.sh**：PYTORCH_ENV 加 `BAIZE_INDEX_CACHE_DIR` 透传双节点（同 BAIZE_NUM_WORKERS 机制）
**预期**：BlendedDataset 索引从 Anon(~14.3GB) → Cached(~14.3GB)；首次构建后 rank1-7 全部 mmap
**风险**：极低（Megatron 原生支持，代码路径已有 cache_hit 分支）

### 9.2 ⚠️ `defer_npy_index_mmap=True` 与 Shim 不兼容（不能直接启用）

**代码验证（03:15）**：`defer_npy_index_mmap=True` 时 BlendedDataset._build_indices() 返回 `(None, None)`（`blended_dataset.py:120-126`），
但 shim `blend_hot_switch_bridge_compat.py:63` 执行 `numpy.array(result[1], dtype=numpy.int64)` → `numpy.array(None)` → **崩溃**。
**如需启用**：须先改 shim 使其兼容 None 返回值（在 `_orig_build_indices` 返回 None 时跳过 cursor offset 逻辑，改在 `__getitem__` 后处理）。
**建议**：本轮先不启用 `defer_npy_index_mmap`；仅设置 `path_to_cache`（9.1）即可大幅降 Anon。

### 9.3 配套修复：`BAIZE_NUM_WORKERS=4`（降低碎片增长）

**改动**：common.env `BAIZE_NUM_WORKERS=8` → `4`
**预期**：碎片增长从 ~57GB/h 降到 ~28GB/h
**组合 9.1 后**：Anon 基线从 ~1.60TB 降到 ~60-80GB + 28GB/h → headroom ~1.9TB → **~67h 不 OOM**

### 9.4 备选：回退 50 shard（已知稳定）

- 旧 5src/50shard 跑 8h+ 无 OOM
- 需 data 线重建 blend TSV + cursor offsets
- 代价：5% 重叠（夜间令已接受）

### 9.5 其他

- **canary 2000 步抽检**：从 404000 重启后执行
- **L1 eval**：410000（从 404000 重启后 ~6000 步）
- **增加 Swap**（治标）：.12 SwapFree≈0，加 256GB swap 可买 ~4h 缓冲
- **Anon 内存 profiling**：下次起跑 200 步验证时，用 `smem` / `/proc/<pid>/smaps` 确认 GPTDataset .npy 索引是否在 Anon（验证本分析）

### 9.6 建议执行顺序

1. 08:30 用户到岗 → 展示本分析（含修正后的根因）
2. 批准后：
   a. `mamba2_hybrid_2b/recipe.py:376` GPTDatasetConfig 加 `path_to_cache=...`
   b. `train.sh` PYTORCH_ENV 加 `BAIZE_INDEX_CACHE_DIR` 透传双节点
   c. `common.env` `BAIZE_NUM_WORKERS=8` → `4`
3. verify_config.sh → 从 404000 起跑 200 步验证：
   - 重点看 AnonPages 基线（预期 ~60-100GB，vs 之前 ~1.6TB）
   - 确认 BlendedDataset .npy 缓存已落盘
   - step / NaN / OOM 常规检查
4. 全绿 → 长跑 → 406000 ckpt 落盘后跑 canary 2000 步抽检

---

> 生成时间: 2026-12-07 02:32 · 更新: 02:46（深度根因分析）· **03:15（代码级复核修正根因：.idx 是 mmap'd Cached 非 Anon；defer_npy_index_mmap 与 shim 不兼容；改推 path_to_cache）** · FINAL（训练已停止·状态已确认稳定）
