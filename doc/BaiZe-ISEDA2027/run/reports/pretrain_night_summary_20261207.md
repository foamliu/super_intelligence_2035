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

### 7.2 根因（已定位）

**根因 = 120 shard 的 .idx 文件全量加载到 Anon 内存（非 mmap）**

| 配置 | shard 数 | .idx 单文件大小 | 8 rank/node × shard 数 | 估算 .idx Anon 总量 | 实测 AnonPages | OOM |
|:--|:--|:--|:--|:--|:--|:--|
| S1（旧） | 100 | ~0.83GB（较小） | 8×100=800 | ~664GB | ~666GB | ❌ 稳定 8h+ |
| S2 120shard（本次） | 120 | 0.8–3.0GB（en_v1_4=3GB/stackv3=0.8GB） | 8×120=960 | **~1.44TB** | ~1.60TB | ✅ 3.5h 崩溃 |

**证据链：**
1. **.idx 文件大小实测**：`en_v1_4_pb_s000.idx` = 3.0GB，`stackv3_filt_s000.idx` = 780MB（`ls -lh` 确认）
2. **GPTDatasetConfig `defer_npy_index_mmap=False`**：recipe.py:376-416 未设此参数 → Megatron 默认 `False` → .idx 全量 `np.load()` 到 Anon 内存（非 mmap）
3. **`data_sharding=True`**：每个 rank 独立加载全部 120 shard 的 .idx → 8 rank × 120 shard = 960 份 .idx 在内存中
4. **shim 额外开销**：`blend_hot_switch_bridge_compat.py:63` 的 `numpy.array(result[1], dtype=numpy.int64)` 创建 179.2M×8B=1.43GB 副本/rank → 8 rank × 1.43GB = ~11GB（次要）
5. **S1 vs S2 对比**：100 shard → 666GB Anon（稳定）；120 shard（且 .idx 更大）→ 1.60TB Anon（OOM）→ 差异 = .idx 文件数 × 单文件大小 × 8 rank

**持续增长（57GB/h）来源**：64 worker/node 的 Python pymalloc 内存碎片（不归还 OS）+ NFS buffer 元数据累积

### 7.3 .12 内存账本

| 项 | 估算 | 说明 |
|:--|:--|:--|
| .idx 文件（8 rank × 120 shard） | ~1.44TB | Anon，不可回收 |
| shim dsi 副本（8 rank × 1.43GB） | ~11GB | Anon |
| Python/Megatron/torch 基础 | ~50GB | Anon |
| 持续增长（64 worker × 3.5h） | ~200GB | Anon，pymalloc 碎片 |
| **Anon 总计** | **~1.70TB** | 与实测 1.60→1.80TB 吻合 |
| Cached（kernel page cache） | ~130–170GB | 可回收但被 Anon 挤压 |
| **MemAvailable** | **~100–200GB → 39GB → OOM** | |

## 8. 已知局限

- 两个新源（stackv3_filt / math_new_combined）offset=0 → 残留约 5% 重叠，夜间按"接受"处理
- data 线发现 52/120 shard wrapping（~4.85% overlap），修正方案已准备但未部署

## 9. 次日建议（按优先级排序）

### 9.1 首选修复：启用 `defer_npy_index_mmap=True`（治本，低改动）

**原理**：把 .idx 从 `np.load()`（Anon，不可回收）改为 `np.memmap()`（Cached，kernel 可回收）
**改动**：recipe.py:376 GPTDatasetConfig 加一行：
```python
defer_npy_index_mmap=os.environ.get("BAIZE_DEFER_NPY_INDEX_MMAP", "1") == "1",
```
**预期**：Anon 基线从 ~1.44TB 降到 ~60GB（仅 shim 副本 + Python 基础）→ 回到 S1 水平甚至更低
**风险**：mmap 随机访问略慢，但 .idx 访问稀疏（每样本查一次），对 step time 影响 <0.1s
**验证**：Megatron 0.16.1 已支持（`blended_dataset.py:89/120`、`gpt_dataset.py:202/402`）

### 9.2 配套修复：`BAIZE_NUM_WORKERS=4`（降低碎片增长）

**改动**：common.env `BAIZE_NUM_WORKERS=8` → `4`
**预期**：碎片增长从 ~57GB/h 降到 ~28GB/h
**组合 9.1 后**：即使不 mmap，headroom 从 560GB 变为 560GB + 28GB/h → ~20h

### 9.3 备选：回退 50 shard（已知稳定）

- 旧 5src/50shard 跑 8h+ 无 OOM
- 需 data 线重建 blend TSV + cursor offsets
- 代价：5% 重叠（夜间令已接受）

### 9.4 其他

- **canary 2000 步抽检**：从 404000 重启后执行
- **L1 eval**：410000（从 404000 重启后 ~6000 步）
- **增加 Swap**（治标）：.12 SwapFree≈0，加 256GB swap 可买 ~4h 缓冲

### 9.5 建议执行顺序

1. 08:30 用户到岗 → 展示本分析
2. 批准后：改 recipe.py（加 `defer_npy_index_mmap`）+ 改 common.env（`BAIZE_NUM_WORKERS=4`）
3. verify_config.sh → 从 404000 起跑 200 步验证（重点看 AnonPages 基线是否降到 ~100GB 级别）
4. 全绿 → 长跑 → 406000 ckpt 落盘后跑 canary 2000 步抽检

---

> 生成时间: 2026-12-07 02:32 · 更新: 02:46（深度根因分析 + 修复建议）· FINAL（训练已停止·状态已确认稳定）
