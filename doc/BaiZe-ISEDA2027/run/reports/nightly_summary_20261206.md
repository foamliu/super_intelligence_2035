# 夜间摘要 · 2026-12-06 22:0x → 12-07 08:00

**生成时间**: 2026-12-06 ~22:40（更新: 23:08 — canary 200/200 步完成）
**值班线**: data
**机器**: 10.239.2.12

---

## 1. Canary 证据（只读监控）

**训练状态**: pretrain loop 已启动训练（.12 rank0 + .29 rank1），从 `iter_0404000` resume。Checkpoint 加载成功。**Canary 200/200 步已完成**（iter 404200），step times 排除 warmup 后均值 **7.92s**（**高于 7.4s 目标**）。0 NaN, 0 OOM。

**Offset 生效证据**: ✅ 已落 `reports/s2_runtime_offset_evidence_r1.json`
- 日志文件: `/tmp/baize_s1_baize2b_master.log`
- 首条 offset 行: **line 3036**
- 非零 offset 唯一源数: **100**（预期 100 ✅）
- 零 offset 新源: 20 条（shim 跳过未打印，但 .idx 文件加载已确认）
- 前 3 条样例:
  - `Source 0 (en_v1_4/en_v1_4_pb_s000): offset=3640001 ds_size=8304861 samples=3920002`
  - `Source 1 (en_v1_4/en_v1_4_pb_s001): offset=3640001 ds_size=8565654 samples=3920002`
  - `Source 2 (en_v1_4/en_v1_4_pb_s002): offset=3640001 ds_size=7726125 samples=3920002`

### ⚠️ 重大发现：52 个分片存在 wrapping（零重叠违规）

**52 个 shared shard 的 `offset + samples > ds_size`**，意味着 S2 会回绕重读 S1 已消费数据：

| 源 | wrapping 分片数 | 每分片 deficit | 说明 |
|:--|:--|:--|:--|
| math_l3 | 14/16 | ~58K samples/shard | 大部分 wrap，总 deficit ~810K |
| math_l1 | 16/16 | 95K–218K samples/shard | 全部 wrap，总 deficit ~2.5M |
| ufw_l1_en_hq | 16/16 | 29K–133K samples/shard | 全部 wrap，总 deficit ~691K |
| ufw_zh | 4/4 | ~71K samples/shard | 全部 wrap，总 deficit ~286K |
| en_v1_4 | 1/16 (s014) | 24K samples | 部分 wrap |
| code_l3 | 1/16 (s015) | 26K samples | 部分 wrap |

**总重叠量**: ~4.34M samples / 89.6M total = **4.85% S1-S2 overlap**（零重叠未达成）。
最严重域: math_l1 (31.1%) > math_l3 (24.6%) > ufw_l1_en_hq (12.9%) > ufw_zh (8.0%) > code_l3 (4.7%) > en_v1_4 (0.6%)。

**根因分析**：cursor JSON 的 `per_shard_offset` 基于 `.idx` 文档/序列数（`shard_seq_count`），但 shim 运行时的 `ds_size` 是 GPTDataset 打包后的样本数（seq_length=16384 打包后远小于文档数）。两者单位不匹配导致 offset 占比过高，剩余容量不足以满足 S2 需求。

**影响**：canary 200 步已完成，但**零重叠目标未达成** + step time 超标。READY 行 **不应写入**。

---

## 2. 新源文档级排除方案进度

**状态**: ✅ 已完成（只准备，未部署）

**落盘目录**: `data/blendswitch/new_src_exclusion_20261206/`

| 交付物 | stackv3_filt | math_new_combined |
|:--|:--|:--|
| 排除表 | `exclusion_table_stackv3_filt.json` ✅ | `exclusion_table_math_new_combined.json` ✅ |
| 分片清单+哈希 | `shard_inventory_stackv3_filt.json` ✅ | `shard_inventory_math_new_combined.json` ✅ |
| .idx 改写计划 | `idx_rewrite_plan_stackv3_filt.json` ✅ | `idx_rewrite_plan_math_new_combined.json` ✅ |
| .idx 改写脚本 | `rewrite_new_src_idx.py` ✅ (dry-run 验证通过) | 同左 ✅ |
| 守恒校验 | 328.5M seqs vs 14.1M need (2331%) ✅ | 398.2M seqs vs 10.2M need (3922%) ✅ |

**关键发现**:
- 新源与 S1 共享源的数据来源不同（stackv3_filt 来自 stack-v3-train，math_new_combined 来自新数学数据集），doc-id 为各自源内的位置索引，**跨源 doc-id 匹配不适用**。
- S1 从共享源消费的 doc-ids: code 域 11.47M、math 域 4.50M（≈ 夜间令预计 4.6M）。
- 排除量 = 0（跨源不匹配），但脚本已就绪，如后续发现内容级重叠可立即部署。
- 守恒校验: 两源容量远超 S2 需求，no_wrap=True。

---

## 3. READY 行状态

**未写入**。原因:
1. **52 个分片 wrapping 违规**（零重叠未达成，~4.85% overlap，不满足 "0 违规" 要求）
2. Step time 均值 7.92s > 7.4s 目标（200 步确认，非 warmup 效应）
3. Canary 虽达 200/200 步，但上述两项判据未过

---

## 4. iter_350000 → iter_0404000 更正

已完成。`iter_0404000` 为唯一恢复点，已在 MEMORY_DATA.md 和部署记录中更正。

---

## 5. ✅ wrapping 修复方案已准备（夜间新增，未部署）

### 根因（已定位，比此前分析更精确）

**两个独立问题叠加**：
1. **offset 单位不匹配**：cursor JSON 的 offset 基于 S1 blend 消费量（`weight_s1 × 89.6M / n_shards`），而 shim 运行时的 `ds_size` 是 GPTDataset 打包后样本数（seq_length=16384）。两者不是同一单位。
2. **BlendedDataset 容量约束**：BlendedDataset 有 **179,200,000** 条目（700k steps × 256 GBS），每个源分到 `weight × 179.2M` 条 blend entry。约束是 `offset + blend_count ≤ ds_size`（而非 `offset + S2_demand ≤ ds_size`，因为 S2 只读 50% 但 blend 全量建索引）。对 4 个源，S1_consumed + blend_count > total_ds → wrapping。

### 修复方案（已落盘，0 wrapping）

**两部分**：
1. **权重再分配**（域级 40/40/20 不变）：
   - 降低容量不足源：ufw_l1_en_hq (0.030→0.021), ufw_zh (0.020→0.017), math_l1 (0.045→0.027), math_l3 (0.021→0.015)
   - 增加容量充裕源：en_v1_4 (0.350→0.362), math_new_combined (0.134→0.158)
   - 约束：`s1_fraction × min_ds + (weight/n_shards) × 179.2M ≤ min_ds`（用每源最小 shard 的 ds_size）
2. **重算 offset**：`corrected_offset = s1_fraction × runtime_ds_size`（用运行时 GPTDataset 实际样本数）

**结果**：52 wrapping → **0 wrapping**（零重叠可达成）

### 交付物（新路径，未部署）
- 修正 cursor JSON：`data/blendswitch/cursor_offsets_350k_120shard_corrected.json`
- 修正 TSV：`data/blendswitch/blend_s2_preblend_9src_zerovlap_corrected.tsv`
- 部署指南：`data/blendswitch/DEPLOY_CORRECTED_OFFSETS.md`

## 6. 次日建议（供 08:30 到岗参考）

### P0：部署修正 offsets + 重启 canary（方案已就绪）
1. 停训练（.12 + .29）
2. `cp blend_s2_preblend_9src_zerovlap_corrected.tsv → configs/blend_s2_preblend.tsv`
3. s1.env 设 `BLEND_CURSOR_OFFSETS_JSON` → `cursor_offsets_350k_120shard_corrected.json`
4. 从 iter_0404000 resume，跑 200 步 canary
5. 判据：0 wrapping + step≤7.4s + 0 NaN + 0 OOM → 写 outbox READY

### P1：解决 step time 超标
- 200 步均值 7.92s > 7.4s 目标。可能是 120 shard 数据加载开销或 Anon 内存增长。
- 权重再分配后 shard 数不变，step time 可能不变。需在 canary 中观察。

### P2：pretrain loop 行为监控
- pretrain 之前曾回退 cursor JSON。部署修正版后需确认 pretrain 不再改 s1.env。

---

## 7. 未执行的动作（遵守夜间令禁止项）

- ❌ 未改 `s1.env` / `cursor_offsets_*.json`（正在用的）/ `shuffle_index.npy` / 任何训练正在读的文件
- ❌ 未 restart 训练
- ❌ 未部署修正方案（只写新路径文件 + 部署指南）
- ❌ 未部署新源排除方案（只准备脚本+清单）
- ✅ 只做了只读监控 + 脚本/JSON 准备（新路径）+ 文档更正 + canary 证据 + 修复方案准备

---

## 8. 持续监控更新（23:46 · R1926 唤醒）

### 训练进度
- iter **404480** / 700000（480 步 since resume from 404000）
- Step time: 7.62–8.31s（均值 ~7.8s，与 canary 期一致，仍 >7.4s 目标）
- 0 NaN / 0 OOM / GPU 8×100%

### ⚠️ 内存告警（新增）
- AnonPages = **1.56 TB**（S1 时期仅 666 GB → 增长 2.3×）
- MemAvailable = **232 GB** / SwapFree = **469 MB**（swap 几乎满）
- 30s 双采样：AnonPages 增长 **~496 MB / 30s ≈ 1 GB/min**
- 前次 S2 OOM 发生在 920 步；当前 480 步
- 按线性增长估算：ETA ~3.9h → step ~2280 可能 OOM（即 ~03:30 左右）
- 夜间令禁止 restart，仅监控记录；**若 08:00 前发生 OOM，corrected 方案需提前部署**

### 建议
1. 若 03:00 前 AnonPages 仍持续增长，考虑提前（08:00 前）部署 corrected 方案并重启
2. corrected 方案权重再分配后 shard 数不变，内存画像可能不变 → step time 超标问题需另行解决
3. pretrain 需确认不再回退 s1.env 的 CURSOR JSON

---

## 9. 持续监控更新（23:59 · R1928 唤醒）

### 训练进度
- iter **~404570** / 700000（~570 步 since resume from 404000）
- Step time: avg5 ≈ 7.75s（仍 >7.4s 目标）
- 0 NaN / 0 OOM / GPU 8×87-100% / 75GB/81.5GB

### 🚨 内存告警升级（下降速率加快）
- **.12**: MemAvailable = **208 GB**（23:50=228 → 23:55=218 → 23:59=208，下降率 ≈ **2.4 GB/min**）
- **.12**: AnonPages = **1.597 TB** / SwapFree = **480 MB**（几乎满）
- **.29**: MemAvailable = **392 GB** / AnonPages = **1.602 TB** / SwapFree = **824 bytes**（完全满！）
- **ETA 修正**: 208 GB ÷ 2.4 GB/min ≈ **~87 min → ~01:25**（较此前 03:30 估计大幅提前）
- 下降率从 1 GB/min（23:46）加速至 2.4 GB/min（23:59），趋势恶化
- 前次 S2 OOM 在 920 步（旧 12src 配置）；当前 570 步但内存增长更快

### 判断
- 夜间令禁止 restart，但允许「若 08:00 前 OOM 风险加剧，corrected 方案可紧急部署」
- 当前 OOM ETA ~01:25，**风险已加剧**；corrected 方案已就绪（`cursor_offsets_350k_120shard_corrected.json` + `blend_s2_preblend_9src_zerovlap_corrected.tsv`）
- **建议**：若 MemAvail 降至 <100 GB（~30 min 后），应紧急部署 corrected 方案（停训→换 TSV/JSON→从 iter_0404000 resume）
- 但 corrected 方案不改变 shard 数/数据量，**内存画像可能不变** → OOM 根因可能是 120 shard 数据加载本身，而非 offset 配置

### 下一步
- 继续只读监控（每轮唤醒采样内存）
- 若训练 OOM 崩溃：记录崩溃时 iter/step/内存状态，不自动重启
- 等 08:30 用户到岗后决定：部署 corrected 方案 vs 其他内存修复

---

## 10. 持续监控更新（00:05 · R1929 唤醒）

### 训练进度
- iter **~404570+** / 700000（pretrain 23:56 心跳确认 404570；00:08 master log 仍活跃）
- Step time: avg5 ≈ 7.75–7.8s（仍 >7.4s 目标）
- 0 NaN / 0 OOM（训练进程 .12 PID 3094575 + .29 PID via ssh 均存活）
- pretrain agent 仍在看护（最后心跳 23:56，每 30min 心跳）

### 🚨 内存告警持续（下降率略有波动但趋势不变）
- **.12**: MemAvailable = **200 GB**（23:59=208 → 00:05=200，下降率 ≈ **1.3 GB/min**，较 23:59 的 2.4 GB/min 略缓）
- **.12**: AnonPages = **1.622 TB** / SwapFree = **480 MB**（几乎满）
- **.29**: MemAvailable = **371 GB**（23:59=392 → 00:05=371，下降率 ≈ **4.2 GB/min**，较 .12 更快）
- **.29**: AnonPages = **1.623 TB** / SwapFree = **8 bytes**（完全耗尽！）
- **ETA 修正**：.12 按 1.3 GB/min → ~154 min → ~02:39；.29 按 4.2 GB/min → ~88 min → ~01:33
- **.29 更可能先 OOM**（SwapFree 已归零，MemAvail 下降最快）
- 前次 S2 OOM 在 920 步（旧 12src 配置）；当前 ~570+ 步

### 判断
- 夜间令明确禁止改 s1.env / cursor_offsets / shuffle_index / restart 训练
- corrected 方案已就绪但**不部署**（遵守夜间令禁止项第 3 条）
- 若训练在 08:00 前 OOM 崩溃：记录崩溃状态（iter/step/内存/GPU），不自动重启，等 08:30 用户到岗
- pretrain agent 也在看护训练健康，若 OOM 发生 pretrain 应会记录

### 下一步
- 继续只读监控，每轮唤醒采样 .12/.29 内存
- 若训练 OOM：记录崩溃时 iter/step/内存状态，不自动重启
- 08:00 前交最终夜间摘要（含 OOM 是否发生、崩溃时状态、corrected 方案状态）

---

## 11. 持续监控更新（00:13 · R1930 唤醒）

### 训练进度
- iter **~404738** / 700000（从 404000 resume 约 1h35m，7.77s/step 估算 ~738 步）
- Step time: avg **7.77s**（last 10，仍 >7.4s 目标）
- 0 NaN（日志中 nan 仅为 `check_for_nan_in_grad/loss: true` 配置行）/ 0 OOM
- 训练进程存活：.12 PID 3094575 + .29 PID 250550（torchrun）
- master log mtime 00:13:10（活跃写入）

### 🚨 内存告警（.12 加速下降 / .29 下降趋缓但 swap 已空）
- **.12**: MemAvailable = **180 GB**（00:05=200 → 00:13=180，下降率 ≈ **2.9 GB/min**，较 00:05 的 1.3 GB/min 加速）
- **.12**: AnonPages = **1.633 TB** / SwapFree = **480 MB**（几乎满）
- **.29**: MemAvailable = **363 GB**（00:05=371 → 00:13=363，下降率 ≈ **1.1 GB/min**，较 00:05 的 4.2 GB/min 趋缓）
- **.29**: AnonPages = **1.630 TB** / SwapFree = **0 kB**（完全耗尽，已持续 >1h）
- **ETA 修正**：
  - .12 按 2.9 GB/min → 180/2.9 ≈ 62 min → **~01:15**（较 00:05 估算 02:39 提前）
  - .29 按 1.1 GB/min → 363/1.1 ≈ 330 min → **~05:43**（趋缓，但 SwapFree=0 仍高危，任何尖峰可即时 OOM）
- **趋势**：.12 与 .29 的下降率出现交叉——.12 加速、.29 减速，可能是 page cache 回收行为在不同节点间波动

### 判断
- 夜间令禁止项仍生效：不改 s1.env / cursor_offsets / shuffle_index / 不 restart
- corrected 方案已就绪但**不部署**
- **.12 OOM ETA ~01:15 是当前最大风险**（仅 ~1h 后）
- 若 .12 OOM 崩溃：记录崩溃 iter/step/内存，不自动重启，等 08:30 用户到岗

### 下一步
- 继续只读监控
- 若训练 OOM：记录崩溃状态，不自动重启
- 08:00 前交最终摘要
