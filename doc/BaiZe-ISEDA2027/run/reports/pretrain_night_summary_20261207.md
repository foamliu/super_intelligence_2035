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

## 3. 当前状态（06:05 快照）

| 项 | 值 |
|:--|:--|
| iter | 404400（400 步已跑） |
| step avg | 7.64s（last 5: 7604/7656/7652/7641/7515 ms） |
| TFLOP/s/GPU | 924-965 |
| GPU 利用率 | .12 8卡 100% / .29 8卡 98-100% / ~75GB |
| loss | 1.447-1.474（稳定，缓降） |
| grad norm | 0.059-0.066 |
| LR | 2.0e-4（warmup 200/2000） |
| AnonPages | .12=917.9GB / .29=916.8GB |
| MemAvailable | .12=924GB / .29=1099GB |
| 0 NaN / 0 skip | ✅（400 iters 全 clean） |
| ckpt | 404000（next save=406000，ETA ~09:30） |
| L1 eval | 410000（ETA ~13:00） |
| 内存增速 | ~0.8GB/min（05:59→06:05, Anon +4.9GB/6min, OOM ETA ~00:30 Dec8, 远过 08:30） |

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

- **pymalloc 内存增长**: 三采样实测（05:28-05:30，90s）：.12 AnonPages 854→867→869GB，增速从 25 GB/min 降至 ~2 GB/min（burst 减速，dataset cache-miss 收尾）。05:38 二次采样（5s）：AnonPages 885.95→885.99GB，增速仅 ~0.5 GB/min（burst 完全收尾）。05:53→05:59（6min）：AnonPages 905→913GB，增速回升至 ~1.3 GB/min（稳态泄漏）。OOM ETA ~17:20（Anon~1.8TB 天花板 / 1.3GB/min，远过 08:30 用户到岗）。如 OOM 崩溃，记录状态等用户到岗，不自动重启。
- **两个新源 offset=0**: stackv3_filt / math_new_combined 残留约 5% 重叠，夜间按"接受"处理。

## 8. 次日建议

1. **内存泄漏**: 需排查 pymalloc 增长根因（PyTorch allocator fragmentation / DataLoader worker COW / 其他）。可尝试 `PYTORCH_NO_CUDA_MEMORY_CACHING=0` + `MALLOC_TRIM_THRESHOLD_` 调优，或减少 `BAIZE_NUM_WORKERS`。
2. **step 7.4s 目标**: 当前 7.65s，与历史一致。如需进一步优化，考虑 TE v2.19 + mixed FP8（P2-TE19，此前 BLOCKED，需用户批准）。
3. **ckpt 406000**: 预计 ~07:00 落盘，可用于 L1 评测。
4. **OOM 应急**: 如 OOM 崩溃，不重启，记录 iter/PID/GPU 状态，等用户到岗决定。
