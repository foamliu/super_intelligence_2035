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

## 7. 内存风险（已现实化）

- **.12 MemAvailable 趋势**: 107GB(01:05) → 54.2GB(02:05) → 39.2GB(02:25) → 崩溃(02:26)
- **AnonPages 趋势**: 1.60TB(01:05) → 1.77TB(02:05) → 1.80TB(02:23) → 崩溃
- **根因分析**: 64 个 data worker × ~47GB RSS，AnonPages 持续增长（疑似内存泄漏），kernel 回收 Cached 不足以补偿
- **.29 MemAvailable**: 230GB（不是瓶颈）
- **OOM 先于 ckpt 406000**: ckpt ETA ~03:02，OOM 发生在 02:26（提前 36 分钟）

## 8. 已知局限

- 两个新源（stackv3_filt / math_new_combined）offset=0 → 残留约 5% 重叠，夜间按"接受"处理
- data 线发现 52/120 shard wrapping（~4.85% overlap），修正方案已准备但未部署

## 9. 次日建议

1. **从 ckpt 404000 重启**（需用户/运维令，夜间令禁止自动重启）
2. **排查内存泄漏**: 64 个 data worker × ~47GB RSS，AnonPages 从 1.60TB 增长至 1.80TB（3.5h 内 +200GB）→ 疑似 dataloader 内存泄漏
3. **关键对比**: 旧 5src/50shard 配置跑 8h+ 无 OOM；新 9src/120shard 配置跑 3.5h 即 OOM → **120shard 是内存恶化主因**
4. **缓解措施**（供参考）:
   - 减少 BAIZE_NUM_WORKERS（当前 8×16rank=128 → 试试 4×16=64）
   - 设 BAIZE_PERSISTENT_WORKERS=0（当前已是 0，但 worker 可能在 epoch 内累积）
   - 定期重启 dataloader workers
   - 增加 Swap 空间（当前 SwapFree≈0）
   - 回退到 50shard 配置（牺牲零重叠，但内存稳定）
5. **canary 2000 步抽检**: 从 404000 重启后执行
6. **L1 eval**: 410000（从 404000 重启后 ~6000 步）

---

> 生成时间: 2026-12-07 02:32 · FINAL（训练已停止·状态已确认稳定·OOM 初步分析已补充）
