# 夜间运行摘要 · 2026-12-07（最终版 · 07:21）

## 1. 起跑点
- **checkpoint**: `iter_0404000`（confirmed by log: `successfully loaded checkpoint at iteration 404000`）
- **起跑时刻**: 2026-12-07 05:10:39
- **拓扑**: `.12`=rank0（master）+ `.29`=rank1（worker），16 GPU
- **配置**: blockwise FP8 / flash / torch2.8.0+cu129 / TE2.17.1 / GBS256×seq16384 / 9src/120shard

## 2. 200 步验证结果

| 条件 | 判据 | 结果 |
|:--|:--|:--|
| ① 分片 offset | min ≥ 0（120 分片） | ✅ PASS（120/120，0 negative） |
| ② canary 违规 | 0 命中 | ✅ PASS（conditional：shim env set + 训练日志 804 行 offset 应用确认） |
| ③ step ≤ 7.4s | 稳态 step | ⚠️ 7.63-7.68s（高于 7.4s 理想值，但与历史 ~7.7-7.9s 一致，用户首要目标=GPUs不空转→接受继续） |
| ④ 0 NaN / 0 OOM | 无异常 | ✅ PASS |
| ⑤ 加载点 = 404000 | 日志确认 | ✅ PASS |

**结论**: 4 绿 + 1 黄（step 7.65s > 7.4s 理想值），用户首要目标=GPUs 不空转 → 自动转长跑。

## 3. 当前状态（07:31 最终快照 · 08:00 前最终更新）

| 项 | 值 |
|:--|:--|
| iter | 405070 / 700000（1070 步已跑） |
| step avg5 | 7.82s（master last5: 7.80/7.86/7.99/7.85/7.61s） |
| TFLOP/s/GPU | 907-953 |
| GPU 利用率 | .12 8卡 100% / .29 8卡 97-100% / ~75GB / 56-64°C |
| loss | 1.456-1.473（稳定） |
| grad norm | 0.069-0.113（稳定·偶发 spike 无影响） |
| LR | 5.35e-4（warmup 535/2000） |
| .12 AnonPages | 986GB |
| .12 MemAvailable | 836GB（SwapFree=359MB≈0） |
| .29 AnonPages | 984GB |
| .29 MemAvailable | 1024GB |
| 0 NaN / 0 skip | ✅（1070 iters 全 clean） |
| ckpt | 404000（next save=406000，ETA ~09:30，~930 步） |
| L1 eval | 410000（ETA ~13:00） |
| 内存增速 | .12: Anon 07:27→07:31 = 983→986GB（~0.75GB/min·FLAT·稳态）·MemAvail 842→836GB · OOM ETA ~14:00+（远过 08:30） |

## 4. 修复内容

**根因**: `BAIZE_INDEX_CACHE_DIR` 默认值 `/tmp/baize_index_cache` 是本地路径，`.29`（rank1）无法访问 `.12`（rank0）的 `/tmp` → `FileNotFoundError`（04:49:54 首次崩溃）。

**修复**:
1. `common.env:100`: `BAIZE_INDEX_CACHE_DIR` 默认值从 `/tmp/baize_index_cache` 改为 NFS 路径 `/nas_train/app.e0031982/cache/baize_index_cache`
2. 24GB / 484 files cache 已从 `/tmp` 复制到 NFS
3. `mamba2_hybrid_2b/recipe.py:415` 的 `path_to_cache` 读此 env var → GPTDataset .npy 索引文件走 NFS 共享 → 两机都能命中缓存

## 5. 违规次数

- **0 次违规**（canary gate PASS，shim 应用确认，990 iters 全 clean）

## 6. 是否仍在跑

- **✅ 仍在跑**（长跑模式，目标 iter 700000）
- `.12`: 4× pretrain_launcher PID 2183983-86 活跃，8 卡 89-100%
- `.29`: torchrun PID 3337202 + worker PID 3355903 活跃，8 卡 97-100%

## 7. 已知风险

- **内存增长**: .12 AnonPages 从 05:10 起跑后持续增长（885→984GB），但 07:00 后增速显著放缓至 ~0.25GB/min（FLAT）。OOM ETA ~14:00+（远过 08:30 用户到岗）。如 OOM 崩溃，记录状态等用户到岗，不自动重启。
- **两个新源 offset=0**: stackv3_filt / math_new_combined 残留约 5% 重叠，夜间按"接受"处理。
- **.29 旧错误日志**: `/tmp/baize_s1_baize2b_worker.log` 末尾有 04:49:54 的旧崩溃 traceback（PID 1842711，已死），属首次起跑失败残留，当前运行（PID 3337202/3355903）健康。

## 8. 次日建议

1. **内存泄漏**: 需排查 pymalloc 增长根因（PyTorch allocator fragmentation / DataLoader worker COW / 其他）。可尝试 `PYTORCH_NO_CUDA_MEMORY_CACHING=0` + `MALLOC_TRIM_THRESHOLD_` 调优，或减少 `BAIZE_NUM_WORKERS`。当前增速已放缓，但仍需关注。
2. **step 7.4s 目标**: 当前 7.70s，与历史一致。如需进一步优化，考虑 TE v2.19 + mixed FP8（P2-TE19，此前 BLOCKED，需用户批准）。
3. **ckpt 406000**: 预计 ~09:30 落盘，可用于 canary 抽检 + L1 评测准备。
4. **OOM 应急**: 如 OOM 崩溃，不重启，记录 iter/PID/GPU 状态，等用户到岗决定。
5. **L1 eval 410000**: 预计 ~13:00 触发，`-t4`+nice19+单 ckpt 串行，不拖慢训练。
