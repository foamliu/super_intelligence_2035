# 夜间运行摘要 · BaiZe Pretrain S2 · 2026-12-06 22:0x → 12-07 08:00

> **状态**: DRAFT（将在 08:00 前更新最终数字）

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

- **iter**: 405710+ / 700000（将持续更新）
- **已跑步数**: ~1710 步（从 404000 起）
- **进度**: 57.96% / 700k

## 4. 平均 step

- **avg step**: ~7.8s（7.65-8.10s 波动）
- **吞吐**: ~535-542k tok/s / ~910-950 TFLOP/s/GPU
- **loss**: stable ~1.47（1.46-1.48）
- **grad norm**: 0.06-0.12
- **LR**: warmup 中（8.55e-4/1e-3，~1710/2000）

## 5. 违规次数

- **canary 违规**: 0（启动门 PASS，2000步抽检待 406000 执行）
- **NaN**: 0（全部 iters clean）
- **skip**: 0
- **overflow**: 0

## 6. 是否仍在跑

- **状态**: ✅ 仍在跑（截至 02:25）
- **16 GPU**: .12 8卡 100% / .29 8卡 97-100%
- **ckpt**: 404000 → next 406000（ETA ~03:02）

## 7. 内存风险

- **.12 MemAvailable**: 波动 39-107GB（非单调下降，kernel 动态回收 Cached）
- **AnonPages**: 波动 1.60-1.80TB（非单调增长，有 GC/复用）
- **Cached**: 159-233GB（kernel 动态管理）
- **OOM ETA**: 不确定（波动大），ckpt 406000 ETA ~03:02 先于悲观 OOM
- **.29 MemAvailable**: 230GB（不是瓶颈）
- **夜间令**: OOM 崩溃则记状态等 08:30，不重启

## 8. 已知局限

- 两个新源（stackv3_filt / math_new_combined）offset=0 → 残留约 5% 重叠，夜间按"接受"处理
- data 线发现 52/120 shard wrapping（~4.85% overlap），修正方案已准备但未部署

## 9. 次日建议

- **若训练仍在跑**: 继续 → 410000 L1 eval（ETA ~11:48，超 08:00 但夜间令仍跑）
- **若 OOM 崩溃**: 从 406000 ckpt 恢复（若已落盘）→ 评估内存泄漏根因 → 重启需用户/运维令
- **canary 2000 步抽检**: 在 406000 执行（脚本 `pretrain/s2_canary_gate.py --steps 2000`）
- **内存**: 白天需排查 AnonPages 增长根因（64 个 data worker × ~47GB RSS，可能有内存泄漏）
- **L1 eval**: 410000（ETA ~11:48），按 10k 节奏

---

> 生成时间: 2026-12-07 02:25 · 最终版将在 08:00 前更新
