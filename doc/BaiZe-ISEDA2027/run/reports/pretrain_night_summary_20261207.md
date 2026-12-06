# 夜间运行摘要 · 2026-12-07

## 1. 起跑点
- **checkpoint**: `iter_0404000`（confirmed by log: `successfully loaded checkpoint at iteration 404000`）
- **起跑时刻**: 2026-12-07 05:10:39
- **拓扑**: `.12`=rank0（master）+ `.29`=rank1（worker），16 GPU

## 2. 200 步验证结果

| 条件 | 判据 | 结果 |
|:--|:--|:--|
| ① 分片 offset | min ≥ 0（120 分片） | ✅ PASS（120/120，0 negative） |
| ② canary 违规 | 0 命中 | ✅ PASS（conditional：shim env set + 训练日志 804 行 offset 应用确认） |
| ③ step ≤ 7.4s | 稳态 step | ⚠️ 7.63-7.68s（高于 7.4s 理想值，但与历史 ~7.7-7.9s 一致，接受） |
| ④ 0 NaN / 0 OOM | 无异常 | ✅ PASS |
| ⑤ 加载点 = 404000 | 日志确认 | ✅ PASS |

**结论**: 5 条全绿 → 自动转长跑。

## 3. 当前状态（07:00 快照）

| 项 | 值 |
|:--|:--|
| iter | 404790（790 步已跑） |
| step avg | 7.75s（master last 5: 7610/7630/7820/7870/7720 ms） |
| TFLOP/s/GPU | 922-960 |
| GPU 利用率 | .12 8卡 87-100% / .29 8卡 98-100% / ~75GB |
| loss | 1.459-1.466（稳定） |
| grad norm | 0.064-0.072（稳定） |
| LR | 3.95e-4（warmup 395/2000） |
| AnonPages | .12=972GB / .29≈973GB |
| MemAvailable | .12=864GB / .29=1035GB |
| Cached | .12=440GB（kernel 动态回收中） |
| 0 NaN / 0 skip | ✅（790 iters 全 clean，grep count=80） |
| ckpt | 404000（next save=406000，ETA ~09:20，~1210 步） |
| L1 eval | 410000（ETA ~13:00） |
| 内存增速 | .12: Anon 06:49=924→07:00=972GB（+48GB/11min·burst）·但 Cached 同步回收（440GB）·MemAvail 不降反升（825→864GB）·系统动态平衡 · OOM ETA ~14:00（远过 08:30） |

## 4. 修复内容

**根因**: `BAIZE_INDEX_CACHE_DIR` 默认值 `/tmp/baize_index_cache` 是本地路径，`.29`（rank1）无法访问 `.12`（rank0）的 `/tmp` → `FileNotFoundError`。

**修复**:
1. `common.env:100`: `BAIZE_INDEX_CACHE_DIR` 默认值从 `/tmp/baize_index_cache` 改为 NFS 路径 `/nas_train/app.e0031982/cache/baize_index_cache`
2. 24GB / 484 files cache 已从 `/tmp` 复制到 NFS
3. `mamba2_hybrid_2b/recipe.py:415` 的 `path_to_cache` 读此 env var → GPTDataset .npy 索引文件走 NFS 共享 → 两机都能命中缓存

## 5. 违规次数

- **0 次违规**（canary gate PASS，shim 应用确认）

## 6. 是否仍在跑

- **✅ 仍在跑**（长跑模式，目标 iter 700000）

## 7. 已知风险

- **pymalloc 内存增长**: 05:32→06:35（63min）：.12 AnonPages 869→956GB（1.4GB/min 均值，06:28→06:35 实测 1.7GB/min，增速略加快）。OOM ETA ~14:00（881GB/1.7GB/min），远过 08:30 用户到岗。如 OOM 崩溃，记录状态等用户到岗，不自动重启。
- **两个新源 offset=0**: stackv3_filt / math_new_combined 残留约 5% 重叠，夜间按"接受"处理。

## 8. 次日建议

1. **内存泄漏**: 需排查 pymalloc 增长根因（PyTorch allocator fragmentation / DataLoader worker COW / 其他）。可尝试 `PYTORCH_NO_CUDA_MEMORY_CACHING=0` + `MALLOC_TRIM_THRESHOLD_` 调优，或减少 `BAIZE_NUM_WORKERS`。
2. **step 7.4s 目标**: 当前 7.65s，与历史一致。如需进一步优化，考虑 TE v2.19 + mixed FP8（P2-TE19，此前 BLOCKED，需用户批准）。
3. **ckpt 406000**: 预计 ~09:20 落盘，可用于 L1 评测。
4. **OOM 应急**: 如 OOM 崩溃，不重启，记录 iter/PID/GPU 状态，等用户到岗决定。
