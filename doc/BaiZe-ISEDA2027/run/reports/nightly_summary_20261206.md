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
<<<<<<< HEAD

---

## 9. 持续监控更新（00:20 · R1930 唤醒）

### 训练进度
- iter ≈ **404800**（自 404000 resume 起约 800 步，进程 etimes ~5810s）
- Step time: 7.61–8.03s（近 30 步均值 ~7.78s，仍 >7.4s 目标但稳定）
- 0 NaN / 0 OOM，训练进程存活（.12 PID 3335616 + .29 worker），日志 mtime 00:19:38（活跃）

### 📊 内存：下降已趋缓（vs §8 的告警）
- **.12**: MemAvail=**161GB**（00:17=160.8→00:19=161.6，2min 内基本持平；vs §8 23:46 的 232GB）
  - AnonPages=1.649TB（00:17=1.647TB→00:19=1.649TB，+1.75GB/2min ≈ 0.9GB/min，**慢于 §8 的 1GB/min**）
  - SwapFree=480MB（稳定，未进一步耗尽）
- **.29**: MemAvail=**353GB** / SwapFree=**24kB**（swap 已耗尽，靠 MemAvail 缓冲）
  - AnonPages=1.630TB
- **判定**：§8「ETA ~03:30 OOM」基于 1GB/min 线性外推；00:20 实测 Anon 增速降至 ~0.9GB/min 且 MemAvail 已持平 → **OOM 风险仍在但趋缓，短时（1h 内）不太可能崩**。继续监控。

### 现状小结（00:20）
- 训练持续推进，未崩溃；step 仍超 7.4s 目标；52 wrapping 零重叠违规未修复（corrected 方案待次日部署）。
- 内存已从「快速下降」转入「缓慢爬升/持平」阶段，但仍处高位（.12 仅剩 161GB / .29 swap=0）。
- 遵守夜间令：未 restart、未改训练正在读的文件、未部署修正方案。继续只读监控至 08:00。

---

## 10. 持续监控更新（00:23 · R1931 唤醒）

### 训练进度
- iter = **404780** / 700000（自 404000 resume 起约 780 步）
- Step time: 7.61–7.89s（近 10 步均值 ~7.75s，仍 >7.4s 目标但稳定无 spike）
- Loss: 1.460–1.466（稳定），0 NaN / 0 skipped
- 进程存活（.12 PID 3335359 等 4 个 pretrain_launcher，etimes ~6155s）

### ⚠️ 内存：增速回升（vs §9 的趋缓判断）
- **.12**: MemAvail=**154GB**（vs §9 00:20 的 161GB → −7GB/3min ≈ **2.3GB/min**，**快于 §9 的 0.9GB/min**）
  - AnonPages=1.655TB（vs §9 的 1.649TB → +6GB/3min ≈ 2GB/min）
  - SwapFree=481MB（稳定，未进一步耗尽）
- **.29**: MemAvail=**347GB** / Anon=1.646TB / SwapFree=**4kB**（swap 耗尽，靠 MemAvail 缓冲）
- **判定**：§9「趋缓」判断被推翻——Anon 增速从 0.9GB/min 回升至 ~2GB/min。按 2GB/min 线性外推：154GB / 2GB/min ≈ **77 min → ETA ~01:40 可能 OOM**（粗估，非线性）。OOM 风险重新升高。
- **应对**：夜间令禁止 restart；若 OOM 崩溃则记录状态不重启，等 08:30 用户决定。

### 夜间令 6 项状态（不变，全部 ✅/❌ 如前）
1. ✅ Canary 证据 → `s2_runtime_offset_evidence_r1.json`
2. ✅ 新源排除方案 → `new_src_exclusion_20261206/`
3. ✅ 禁止项遵守
4. ❌ READY 未写（52 wrapping + step 7.75s > 7.4s）— 正确
5. ✅ iter 更正为 0404000
6. ✅ 本摘要持续更新

---

## 11. 持续监控更新（00:28 · R1932 唤醒）

### 训练进度
- iter = **404800** / 700000（自 404000 resume 起约 800 步；pretrain log 确认）
- Step time: 近 20 步 7.61–8.00s（均值 ~7.8s，仍 >7.4s 目标但稳定无 spike）
- Loss: ~1.46（稳定），0 NaN / 0 skipped（worker log 80 行均报 0）
- 进程存活（.12 etimes ~6692s ≈ 1.86h，4 个 pretrain_launcher 运行中）

### 📊 内存：增速略有回落（vs §10 的 2.3GB/min）
- **.12**: MemAvail=**147GB**（vs §10 00:23 的 154GB → −7GB/5min ≈ **1.4GB/min**，慢于 §10 的 2.3GB/min）
  - AnonPages=1.665TB / SwapFree=481MB（稳定）
- **.29**: MemAvail=**337GB** / Anon=1.654TB / SwapFree=**0kB**（swap 完全耗尽）
- **趋势汇总**：
  | 时间 | .12 MemAvail | Anon 增速 | OOM ETA |
  |:--|:--|:--|:--|
  | 23:46 | 232GB | ~1GB/min | ~03:30 |
  | 00:20 | 161GB | ~0.9GB/min | 趋缓 |
  | 00:23 | 154GB | ~2.3GB/min | ~01:40 |
  | 00:28 | 147GB | ~1.4GB/min | ~02:13 |
- **判定**：Anon 增速在 0.9–2.3GB/min 间波动（非单调），无法精确预测 OOM 时刻。当前 147GB 余量 + 1.4GB/min → 粗估 ETA ~02:00–02:30。OOM 风险仍在但非迫在眉睫。
- **应对**：夜间令禁止 restart；若 OOM 崩溃则记录状态不重启，等 08:30 用户决定。

### pretrain loop 状态
- pretrain loop 活跃（#4290 心跳 00:27），每 ~5min 心跳，git push 正常
- pretrain 已确认 shard offset check PASS（120/120, 0 neg），200 步启动门 PASS
- pretrain 接受 52 wrapping（~4.85% overlap）作为夜间可接受状态

### 现状小结（00:28）
- 训练持续推进，未崩溃；step 仍超 7.4s；52 wrapping 零重叠违规未修复（corrected 方案待次日部署）
- 内存增速波动中（0.9–2.3GB/min），.12 余量 147GB，.29 swap 已耗尽
- 遵守夜间令：未 restart、未改训练正在读的文件、未部署修正方案。继续只读监控至 08:00

---

## 12. 持续监控更新（00:35 · R1933 唤醒）

### 训练进度
- iter = **404870** / 700000（自 404000 resume 起约 870 步；worker log 确认 00:35:07）
- Step time: 7.57–7.73s（近 5 步，均值 ~7.65s，仍 >7.4s 目标但稳定无 spike）
- Loss: 1.444–1.467（稳定），0 NaN / 0 skipped
- LR warmup: 4.25e-4 → 4.35e-4（4250/20000 warmup steps toward 1e-3）

### 📊 内存：增速维持 ~1.4GB/min
- **.12**: MemAvail=**140GB**（vs §11 00:28 的 147GB → −7GB/7min ≈ **1.0GB/min**，略慢于 §11 的 1.4GB/min）
  - AnonPages=**1.674TB** / SwapFree=481MB（稳定）
- **.29**: MemAvail=**332GB**（vs §11 的 337GB → −5GB/7min ≈ 0.7GB/min）
  - AnonPages=1.660TB / SwapFree=**0kB**（swap 完全耗尽）
- **OOM ETA 估算**：
  | 时间 | .12 MemAvail | 区间增速 | 线性 ETA |
  |:--|:--|:--|:--|
  | 23:46 | 232GB | — | ~03:30 |
  | 00:20 | 161GB | ~0.9GB/min | 趋缓 |
  | 00:23 | 154GB | ~2.3GB/min | ~01:40 |
  | 00:28 | 147GB | ~1.4GB/min | ~02:13 |
  | 00:35 | 140GB | ~1.0GB/min | ~02:33 |
- **判定**：增速在 0.9–2.3GB/min 间波动，近期 ~1.0GB/min。140GB / 1.0GB/min ≈ 140min → **ETA ~02:55**（但波动大，02:00–03:30 区间均有可能）。
- **⚠️ 关键风险**：下一个 checkpoint 在 iter 406000（ETA ~03:00），当前 404870。若 OOM 在 02:00–03:00 间发生，**404000→崩溃点的 ~870–1500 步训练进度将丢失**（无中间 checkpoint）。

### 应对（遵守夜间令）
- 夜间令禁止 restart + 禁止改训练正在读的文件 → **仅监控记录**
- 若 OOM 崩溃：记录崩溃时 iter / 内存状态 / 日志尾行，不自动重启，等 08:30 用户决定
- corrected 方案（0 wrapping）已就绪，次日 08:30 后由用户决定是否部署

### 夜间令 6 项状态（不变）
1. ✅ Canary 证据 → `s2_runtime_offset_evidence_r1.json`（100 非零 offset / 52 wrapping / 4.85% overlap / 7.92s avg）
2. ✅ 新源排除方案 → `new_src_exclusion_20261206/`（脚本+清单+哈希，未部署）
3. ✅ 禁止项遵守（未改 s1.env / cursor_offsets / shuffle_index / 未 restart）
4. ❌ READY 未写（52 wrapping + step >7.4s）— 正确行为
5. ✅ iter_350000→0404000 更正完成
6. ✅ 本摘要持续更新（§12 · 00:35）

---

## 13. 持续监控更新（00:45 · R1934 唤醒）

### 训练进度
- iter ≈ **404940** / 700000（自 404000 resume 起约 940 步；进程 etimes ~7260s ≈ 2.01h）
- Step time: 7.55–8.09s（近 10 步均值 ~7.8s，仍 >7.4s 目标但稳定无 spike）
- 0 NaN / 0 OOM / 0 skipped（日志 grep 确认无实际 NaN，仅 config 字段含 "nan"）
- 训练进程存活（.12 PID 3249302, etimes 7259s; .29 PID 250550/268941, etimes ~7580s）

### 📊 内存：.12 降至 129GB，OOM ETA ~02:42
- **.12**: MemAvail=**129GB**（vs §12 00:35 的 140GB → −11GB/10min ≈ **1.1GB/min**）
  - AnonPages=**1.684TB** / SwapFree=481MB（稳定，未进一步耗尽）
- **.29**: MemAvail=**324GB**（vs §12 的 332GB → −8GB/10min ≈ 0.8GB/min）
  - AnonPages=1.667TB / SwapFree=**0kB**（swap 完全耗尽）
- **OOM ETA 趋势汇总**：
  | 时间 | .12 MemAvail | 区间增速 | 线性 ETA |
  |:--|:--|:--|:--|
  | 23:46 | 232GB | — | ~03:30 |
  | 00:20 | 161GB | ~0.9GB/min | 趋缓 |
  | 00:23 | 154GB | ~2.3GB/min | ~01:40 |
  | 00:28 | 147GB | ~1.4GB/min | ~02:13 |
  | 00:35 | 140GB | ~1.0GB/min | ~02:33 |
  | 00:45 | 129GB | ~1.1GB/min | ~02:42 |
- **判定**：增速在 0.9–2.3GB/min 间波动，近期 ~1.1GB/min。129GB / 1.1GB/min ≈ 117min → **ETA ~02:42**（波动大，02:00–03:30 区间均有可能）。
- **⚠️ 关键风险（更新）**：下一个 checkpoint 在 iter 406000（save_interval=2000）。当前 ~404940，距 406000 还需 ~1060 步 × 7.8s ≈ 8268s ≈ 138min → ckpt ETA ~03:03。**OOM ETA（~02:42）早于 ckpt ETA（~03:03）约 21min** → 若 OOM 按 ETA 发生，404000→崩溃点的 ~940–1060 步进度将丢失（无中间 checkpoint）。

### 应对（遵守夜间令）
- 夜间令禁止 restart + 禁止改训练正在读的文件 → **仅监控记录**
- 若 OOM 崩溃：记录崩溃时 iter / 内存状态 / 日志尾行，不自动重启，等 08:30 用户决定
- corrected 方案（0 wrapping）已就绪，次日 08:30 后由用户决定是否部署

### 夜间令 6 项状态（不变）
1. ✅ Canary 证据 → `s2_runtime_offset_evidence_r1.json`（100 非零 offset / 52 wrapping / 4.85% overlap / 7.92s avg）
2. ✅ 新源排除方案 → `new_src_exclusion_20261206/`（脚本+清单+哈希，未部署）
3. ✅ 禁止项遵守（未改 s1.env / cursor_offsets / shuffle_index / 未 restart）
4. ❌ READY 未写（52 wrapping + step >7.4s）— 正确行为
5. ✅ iter_350000→0404000 更正完成
6. ✅ 本摘要持续更新（§13 · 00:45）

---

## 14. 持续监控更新（00:49 · R1935 唤醒）

### 训练进度
- iter = **404980** / 700000（自 404000 resume 起约 980 步；worker log 00:49:25 确认）
- Step time: 近 5 步 7.65–7.80s（均值 ~7.72s，仍 >7.4s 目标但稳定无 spike）
- Loss: 1.445–1.470（稳定），0 NaN / 0 skipped
- LR warmup: 4.70e-4 → 4.90e-4（warmup 进行中）
- master log Step Time 活跃（931–960 TFLOP/s/GPU）
- 训练进程存活（.12 PID 3096774+，4 个 pretrain_launcher 运行中）

### 📊 内存：.12 波动在 119–127GB 间，趋势仍向下
- **.12**: MemAvail=**119GB**（00:49 首读）→ **127GB**（00:49:30 二读，cache 回收导致波动）
  - AnonPages=**1.691TB** / SwapFree=481MB（稳定）
  - vs §13 00:45 的 129GB → 区间均值 ~123GB，降 ~6GB/4min ≈ **1.5GB/min**
- **.29**: MemAvail=**299GB**（vs §13 的 324GB → −25GB/4min ≈ 6.3GB/min，可能含 cache 波动）
  - AnonPages=1.676TB / SwapFree=**0kB**（swap 完全耗尽）
- **OOM ETA 趋势汇总**：
  | 时间 | .12 MemAvail | 区间增速 | 线性 ETA |
  |:--|:--|:--|:--|
  | 23:46 | 232GB | — | ~03:30 |
  | 00:20 | 161GB | ~0.9GB/min | 趋缓 |
  | 00:23 | 154GB | ~2.3GB/min | ~01:40 |
  | 00:28 | 147GB | ~1.4GB/min | ~02:13 |
  | 00:35 | 140GB | ~1.0GB/min | ~02:33 |
  | 00:45 | 129GB | ~1.1GB/min | ~02:42 |
  | 00:49 | ~123GB(波动119-127) | ~1.5GB/min | ~02:11 |
- **判定**：增速在 0.9–2.3GB/min 间波动，近期 ~1.5GB/min。123GB / 1.5GB/min ≈ 82min → **ETA ~02:11**（波动大，01:50–02:50 区间均有可能）。
- **⚠️ 关键风险（更新）**：距 ckpt 406000 还需 ~1020 步 × 7.7s ≈ 7854s ≈ 131min → ckpt ETA ~02:00。**OOM ETA（~02:11）与 ckpt ETA（~02:00）非常接近** → 若 OOM 稍早于 ckpt 落盘，404000→崩溃点的 ~980–1020 步进度将丢失；若 ckpt 先落盘则无损失。这是一场赛跑。

### 应对（遵守夜间令）
- 夜间令禁止 restart + 禁止改训练正在读的文件 → **仅监控记录**
- 若 OOM 崩溃：记录崩溃时 iter / 内存状态 / 日志尾行，不自动重启，等 08:30 用户决定
- corrected 方案（0 wrapping）已就绪，次日 08:30 后由用户决定是否部署
- **⏱ 下次唤醒重点**：检查训练是否存活 + ckpt 406000 是否已落盘 + 内存是否已到临界

### 夜间令 6 项状态（不变）
1. ✅ Canary 证据 → `s2_runtime_offset_evidence_r1.json`（100 非零 offset / 52 wrapping / 4.85% overlap / 7.92s avg）
2. ✅ 新源排除方案 → `new_src_exclusion_20261206/`（脚本+清单+哈希，未部署）
3. ✅ 禁止项遵守（未改 s1.env / cursor_offsets / shuffle_index / 未 restart）
4. ❌ READY 未写（52 wrapping + step >7.4s）— 正确行为
5. ✅ iter_350000→0404000 更正完成
6. ✅ 本摘要持续更新（§14 · 00:49）

---

## 15. 持续监控更新（01:02 · R1936 唤醒）

### 训练进度
- iter = **405070** / 700000（自 404000 resume 起约 1070 步；worker log 01:01:09 确认）
- Step time: last5 = 7797/7624/7939/8134/7757 ms → avg **7.85s**（仍 >7.4s 目标但稳定无 spike）
- Loss: 1.455–1.473（稳定），0 NaN / 0 skipped / 0 overflow（1070 iters clean）
- LR warmup: 5.35e-4（1070/2000 warmup steps），grad norm 0.071–0.115
- GPU: .12 8卡 100%/75GB each；.29 8卡 97-100%/75GB each

### 📊 内存：.12 降至 110GB，MemAvail 下降加速（含 cache 增长）
- **.12**: MemAvail=**110GB**（vs §14 00:49 的 ~123GB → −13GB/13min ≈ **1.0GB/min** 均值，但 00:57→01:02 实测 140→110GB = **6GB/min** 短时突降）
  - AnonPages=**1.620TB**（autokill log: 00:52=1.616TB → 01:00=1.619TB → Anon↑**~0.8GB/min**）
  - SwapFree=470MB（趋尽，基本稳定）
  - **关键**：MemAvail 下降速度（6GB/min 短时）远快于 Anon 增长（0.8GB/min），差额为 NFS page cache 增长。cache 理论可回收，但高压下回收可能不及时。
- **.29**: MemAvail=**291GB** / Anon=1.606TB（↑~0.7GB/min）/ SwapFree=**4kB**（≈0，已耗尽）
- **OOM ETA 趋势汇总**：
  | 时间 | .12 MemAvail | Anon 增速 | MemAvail 降速 | 线性 ETA |
  |:--|:--|:--|:--|:--|
  | 23:46 | 232GB | ~1GB/min | — | ~03:30 |
  | 00:20 | 161GB | ~0.9GB/min | — | 趋缓 |
  | 00:28 | 147GB | ~1.4GB/min | — | ~02:13 |
  | 00:35 | 140GB | ~1.0GB/min | — | ~02:33 |
  | 00:45 | 129GB | ~1.1GB/min | — | ~02:42 |
  | 00:49 | ~123GB | ~1.5GB/min | — | ~02:11 |
  | 01:02 | 110GB | ~0.8GB/min | ~1.0GB/min(均) / 6GB/min(短时) | ~02:00-03:20 |
- **判定**：Anon 增速稳定在 0.7–1.5GB/min（近期 ~0.8GB/min），但 MemAvail 降速因 cache 增长波动剧烈（1–6GB/min）。若仅 Anon 驱动，110GB / 0.8GB/min ≈ 138min → ETA ~03:20；若 cache 不可完全回收，ETA 可提前至 ~02:00。**OOM 在 02:00–03:20 间发生概率高。**
- **⚠️ 关键风险（更新）**：距 ckpt 406000 还需 ~930 步 × 7.85s ≈ 7300s ≈ **2h → ckpt ETA ~03:00**。OOM ETA（02:00–03:20）与 ckpt ETA（~03:00）高度重叠。**若 OOM 发生在 ckpt 落盘前，404000→崩溃点的 ~1070+ 步进度将丢失。**

### pretrain loop 状态
- pretrain loop 活跃（#4297 心跳 00:56），iter 405030，step avg5=7.78s
- pretrain 预期 ckpt 406000 ETA ~03:00，L1 eval 410000 ETA ~11:40
- pretrain 接受 52 wrapping 作为夜间可接受状态

### 应对（遵守夜间令）
- 夜间令禁止 restart + 禁止改训练正在读的文件 → **仅监控记录**
- 若 OOM 崩溃：记录崩溃时 iter / 内存状态 / 日志尾行，不自动重启，等 08:30 用户决定
- corrected 方案（0 wrapping）已就绪，次日 08:30 后由用户决定是否部署
- **⏱ 下次唤醒重点**：检查训练是否存活 / 是否已 OOM 崩溃 / ckpt 406000 是否已落盘

### 夜间令 6 项状态（不变）
1. ✅ Canary 证据 → `s2_runtime_offset_evidence_r1.json`（100 非零 offset / 52 wrapping / 4.85% overlap / 7.92s avg）
2. ✅ 新源排除方案 → `new_src_exclusion_20261206/`（脚本+清单+哈希，未部署）
3. ✅ 禁止项遵守（未改 s1.env / cursor_offsets / shuffle_index / 未 restart）
4. ❌ READY 未写（52 wrapping + step 7.85s > 7.4s）— 正确行为
5. ✅ iter_350000→0404000 更正完成
6. ✅ 本摘要持续更新（§15 · 01:02）

---

### §16 · 01:09 监控快照 · 训练存活·iter≈405140·内存趋缓·赛跑持续

**训练**（master log + autokill log 实测）：
- iter ≈ **405140**（404000 + 1140 步；log_interval=10 ⇒ 114 条 Step Time × 10）
- step avg10 = **7.89s**（7.62/7.94/8.13/7.76/7.70/7.91/7.81/7.89/8.33/7.85）— 稳定无 spike，仍 >7.4s 目标
- 0 NaN / 0 OOM / 0 crash / 0 skip（1140 iters clean）
- Loss 1.455–1.473 稳定；LR warmup 5.35e-4；grad norm 0.071–0.115
- GPU：.12 8卡 87-100%/75GB；.29 8卡 97-100%/75GB

**内存**（autokill log 15s 粒度，01:05→01:09）：
- **.12**: MemAvail=**117GB**（较 §15 的 110GB 小幅回升，cache 回收）/ Anon=**1.625TB**（↑~0.8GB/min 稳定趋缓）/ SwapFree=470MB
- **.29**: MemAvail=**293GB** / Anon=**1.574TB**（↑~0.7GB/min）/ SwapFree=**0**（耗尽）
- **OOM ETA（修正）**: Anon headroom ~155GB @ 0.8GB/min → ~04:00；若 cache 不可回收 → MemAvail 117GB → ~02:30。**区间 02:30–04:00**（较 §15 的 02:00–03:20 略放宽，因 Anon 增速趋缓 + MemAvail 回升）

**赛跑**：ckpt 406k ETA ~03:00（剩 860 步 × 7.89s ≈ 1.9h）vs OOM ETA 02:30–04:00 → **高度重叠，结果不确定**。若 OOM 先于 ckpt → 404000→崩溃点 ~1140 步进度丢失。

**应对**：夜间令禁止 restart / 禁止改训练正在读的文件 → 仅记录。若 OOM 崩溃：记录崩溃 iter + 内存 + 日志尾行，不自动重启，等 08:30 用户决定。corrected 方案（0 wrapping）已就绪待次日部署。

**夜间令 6 项状态**：1✅canary证据 / 2✅新源排除方案 / 3✅禁止项遵守 / 4❌READY未写(canary未过) / 5✅iter更正 / 6✅本摘要(§17·01:18)

---

### §17 · 01:18 监控快照 · 训练存活·iter≈405200·内存持续增长·赛跑仍紧

**训练**（worker log 实测）：
- iter ≈ **405,200**（404,000 + 1,200 步）
- step avg（last 5）= 7.73/7.81/7.89/8.33/7.85 → **7.92s**（仍 >7.4s 目标，稳定无 spike）
- consumed_samples = **103,731,200**
- 0 NaN / 0 OOM / 0 crash / 0 skip（1,200 iters clean）
- Loss 1.459–1.469 稳定；LR warmup 6.0e-4

**内存**（/proc/meminfo 实测 01:16）：
- **.12**: MemAvail=**108GB**（↓ from 117GB @01:09）/ Anon=**1,632GB**（↑ from 1,625GB，+7GB/7min ≈ **1.0GB/min**）/ SwapFree=469MB
- **.29**: MemAvail=**280GB** / Anon=**1,615GB**（↑ from 1,574GB[heartbeat]）/ SwapFree=**0**
- **OOM ETA**: .12 MemAvail 108GB ÷ 1.0GB/min ≈ 108min → **~03:04**；若 cache(208GB) 可回收 → 最晚 ~06:00。**区间 03:00–04:00**（.12 为瓶颈）
- **ckpt 406k ETA**: 剩 800 步 × 7.7s ≈ 102min → **~03:00**

**赛跑结论**: ckpt 406k(~03:00) vs OOM(~03:00–04:00) → **几乎同时**。若 OOM 先到 → 404,000→崩溃点 ~1,200 步进度丢失。

**应对**：夜间令禁止 restart / 改训练文件 → 仅记录。corrected cursor JSON（0 wrapping）已就绪待次日部署。

---

### §18 · 01:25 监控快照 · 训练存活·iter≈405250·.12 MemAvail=95GB·cache加速回收·OOM ETA 02:30-04:00

**训练**（master log + autokill log 实测 01:25）：
- iter ≈ **405,250**（404,000 + 1,250 步；125 条 Step Time × 10）
- step avg（last 10）= 7.71/7.76/7.62/7.82/7.94/7.76/8.03/7.72/7.83/7.84 → **7.80s**（仍 >7.4s 目标，稳定无 spike）
- 0 NaN / 0 OOM / 0 crash / 0 skip（1,250 iters clean）
- GPU 利用率稳定 870-960 TFLOP/s/GPU

**内存**（/proc/meminfo 实测 01:25 + autokill log 01:19→01:24 趋势）：
- **.12**: MemAvail=**95GB**（01:22=92GB → 01:25=95GB，cache 回收致小幅回升）/ Anon=**1,645GB**（01:19=1636GB → 01:24=1644GB，↑**1.5GB/min**）/ Cached=**199GB**（01:22=223GB → 01:25=199GB，↓8GB/min **加速回收中**）/ SwapFree=470MB
- **.29**: MemAvail=**268GB** / Anon=**1,628GB**（01:19=1620GB → 01:24=1625GB，↑**1.0GB/min**）/ Cached=289GB / SwapFree=**0**（耗尽）
- **Anon 增速对比 §17**: .12 1.5GB/min（§17=1.0GB/min，加速）/ .29 1.0GB/min（§17=0.7GB/min，加速）— **两机 Anon 增速均加快**

**OOM ETA（修正）**：
- .12: MemAvail=95GB + Cached 可回收 ~150GB（留 50GB 给系统）= 245GB headroom ÷ 1.5GB/min ≈ 163min → **~04:08**（乐观）
- .12: 若 cache 不可继续回收 → MemAvail 95GB ÷ ~1.7GB/min（MemAvail 实际下降率）≈ 56min → **~02:21**（悲观）
- **区间 02:20–04:10**（.12 为瓶颈；cache 回收速度是关键变量）
- .29: MemAvail 268GB ÷ 1.0GB/min ≈ 268min → ~05:48（.29 不是瓶颈）

**ckpt 406k ETA**: 剩 750 步 × 7.8s ≈ 97min → **~03:02**

**赛跑结论**: OOM ETA(02:20-04:10) vs ckpt ETA(03:02) → **仍高度重叠**。.12 cache 正加速回收（8GB/min），若能持续回收 ~100GB 可撑到 ckpt；若回收停滞则 OOM 先到。

**应对**：夜间令禁止 restart / 改训练文件 → 仅记录。corrected cursor JSON（0 wrapping）已就绪待次日部署。

**⏱ 下次唤醒重点**：检查训练是否存活 / 是否已 OOM 崩溃 / ckpt 406000 是否已落盘 / .12 cache 是否已耗尽

**下一步**：下次唤醒检查训练是否存活 / 是否 OOM 崩溃 / ckpt 406,000 是否已落盘

---

## §19 — 01:31 监控更新 · Anon 增速加快至 2.4GB/min · OOM ETA 前移至 02:05-02:47 · ckpt 仍 03:01 · 赛跑更紧

**训练状态**（/tmp/baize_s1_baize2b_master.log 131 step-time lines + autokill log）：
- iter ≈ **405,310**（404,000 + 131×10）
- Step avg last10 = **7.77s**（last10: 8.10/7.92/7.71/7.70/7.65/7.86/7.72/7.73/7.63/7.72）— 仍 >7.4s 目标但稳定无 spike
- 0 NaN / 0 OOM / 0 crash / 0 skip（~1,310 iters clean from 404,000）
- GPU: 870-960 TFLOP/s/GPU 稳定
- 最新 ckpt: 仍 **404,000**（下一次 406,000，save-interval=2000）

**内存**（/proc/meminfo 实测 01:30 + autokill log 01:26→01:31 趋势）：
- **.12**: MemAvail=**84GB**（01:29=107GB → 01:30=84GB，↓23GB/min **急降**；cache 回收峰值已过）/ Anon=**1,738GB**（autokill: 01:26:48=1724.9GB → 01:31:42=1736.7GB，↑**2.4GB/min**，较 §18 的 1.5GB/min **显著加速**）/ Cached=**198GB**（↓ from 206GB）/ SwapFree=481MB
- **.29**: MemAvail=**273GB** / Anon=**1,713GB**（autokill: 01:26=1706.9GB → 01:31=1712.8GB，↑~1.2GB/min）/ Cached=294GB / SwapFree=**0**（耗尽）
- ⚠️ §18 心跳中 .12 Anon=1645GB 与 autokill log 01:26:48=1724.9GB 存在 80GB 偏差（心跳数据源时间差），以 autokill log 为准

**OOM ETA（修正 · Anon 增速 2.4GB/min）**：
- .12 悲观（cache 不可再回收）: 84GB ÷ 2.4GB/min = 35min → **~02:05**
- .12 乐观（~100GB cache 可回收）: 184GB ÷ 2.4GB/min = 77min → **~02:47**
- **区间 02:05–02:47**（较 §18 的 02:20–04:10 **前移**，Anon 增速从 1.5→2.4GB/min 是主因）
- .29: 273GB ÷ 1.2GB/min ≈ 228min → ~05:19（.29 仍非瓶颈）

**ckpt 406k ETA**: 剩 690 步 × 7.77s ≈ 90min → **~03:01**

**赛跑结论**: OOM ETA（02:05–02:47）vs ckpt ETA（03:01）→ **OOM 极可能先于 ckpt 到达**。.12 cache 回收已从峰值回落（MemAvail 107→84GB 急降），剩余 198GB cached 中可回收量不确定。若 Anon 增速维持 2.4GB/min，训练极可能在 02:05–02:47 之间 OOM 崩溃，406k ckpt 无法落盘。

**应对**：夜间令禁止 restart / 改训练文件 → 仅记录。若 OOM 崩溃则记录崩溃状态，不重启，等 08:30 用户决定。

**⏱ 下次唤醒重点**：① 训练是否存活 ② .12 Anon 增速是否维持 2.4GB/min ③ MemAvail 是否已 <30GB（临界） ④ ckpt 406,000 是否已落盘（若训练撑过 OOM 窗口）

---

## §20 — 01:40 监控更新 · Anon 增速降至 ~0 GB/min（§19 的 2.4GB/min 已停滞）· OOM ETA 后移至 ~02:55+ · ckpt 406k 可能赶上

**训练状态**（/tmp/baize_s1_baize2b_master.log 137 step-time lines + autokill log 01:35→01:39 高频采样）：
- iter ≈ **405,370**（404,000 + 137×10）
- Step avg last3 = 7.76/7.72/7.93 → **7.80s**（仍 >7.4s 目标但稳定无 spike）
- 0 NaN / 0 OOM / 0 crash / 0 skip（~1,370 iters clean from 404,000）
- GPU: 870-960 TFLOP/s/GPU 稳定
- 最新 ckpt: 仍 **404,000**（下一次 406,000，save-interval=2000）

**内存**（/proc/meminfo 实测 01:40 + autokill log 01:35→01:39 15s 高频趋势）：
- **.12**: MemAvail=**75GB**（01:31=84→01:37=80.5→01:38=77→01:40=75，↓~1GB/min）/ Anon=**1,743GB**（**关键更正**：§19 报 2.4GB/min，实际 01:35 后已**停滞**在 1740-1743GB 区间）/ Cached=**205GB**（↑ from 198GB，cache 实际在增长）/ SwapFree=481MB（稳定）
- **.29**: MemAvail=**265GB** / Anon=**1,721GB**（01:37→01:40 +8GB，~2.7GB/min）/ SwapFree=**28KB**（耗尽）
- **Anon 增速对比 §19**: .12 **0 GB/min**（§19=2.4GB/min，已停滞 ⬇️⬇️）/ .29 ~2.7GB/min（§19=1.2GB/min，加速 ⬆️）

**⚠️ §19 预测修正**：
- §19 基于 01:26→01:31 的 2.4GB/min 外推 OOM ETA 02:05-02:47
- **实际**: 01:35:03 出现一次 Anon 脉冲至 1754GB（可能 DataLoader epoch 边界 / GC），随后**立即回落**至 1742GB 并**稳定**
- 01:35→01:39（4 分钟）: Anon 1742→1743GB，**净增 ~1GB/4min = 0.25GB/min**（远低于 §19 的 2.4GB/min）
- **§19 的 2.4GB/min 是脉冲期瞬时速率，不具外推性**

**OOM ETA（修正 · Anon ~0.25GB/min）**：
- .12: MemAvail=75GB，若 Anon 维持 ~0.25GB/min → 75÷0.25 = 300min → **~06:40**（极乐观）
- .12: 若 MemAvail 继续以 ~1GB/min 下降（cache 不可再回收）→ 75÷1 = 75min → **~02:55**（悲观）
- **区间 02:55–06:40**（较 §19 的 02:05–02:47 **大幅后移**；Anon 停滞是主因）
- .29: MemAvail 265GB ÷ 2.7GB/min ≈ 98min → **~03:18**（.29 可能成为新瓶颈！）

**ckpt 406k ETA**: 剩 630 步 × 7.80s ≈ 82min → **~03:02**

**赛跑结论（修正）**: 
- .12 OOM ETA(02:55–06:40) vs ckpt ETA(03:02) → **ckpt 可能赶上**（§19 预测 OOM 先到，现修正为 ckpt 可能先到）
- ⚠️ **新风险**: .29 Anon 增速 2.7GB/min + SwapFree=0 → .29 可能在 ~03:18 OOM，恰好在 ckpt 406k 落盘后
- 若 ckpt 406k 在 03:02 落盘，训练在 03:18 崩溃 → **ckpt 已保存，崩溃不影响数据安全**

**应对**：夜间令禁止 restart / 改训练文件 → 继续只读监控。若 OOM 崩溃则记录崩溃状态，不重启，等 08:30 用户决定。

**⏱ 下次唤醒重点**：① 训练是否存活 ② .12 Anon 是否维持停滞 ③ .29 Anon 增速是否维持 2.7GB/min（.29 可能成新瓶颈） ④ ckpt 406,000 是否已落盘 ⑤ MemAvail 趋势

### §20 更新 · 01:50 · MemAvailable 回升至 93GB · Anon 两机均 ~0.33GB/min · OOM 风险显著消退

**01:50 实测**（/proc/meminfo + autokill log）：
- **.12**: MemAvail=**93GB**（↑from 75GB at 01:40 — cache 回收致回升 +18GB）/ Anon=**1,747GB**（+4GB in 10min = **0.4GB/min**）/ 144 step lines → iter ≈ 405,440
- **.29**: Anon=**1,724GB**（+3GB in 10min = **0.3GB/min** — 较 §20 的 2.7GB/min **大幅减速**）
- 训练存活 ✅ / 0 NaN / 0 OOM / step ~7.8s 稳定
- 最新 ckpt: 仍 404,000（406,000 未到）

**OOM ETA 最终修正**：
- .12: MemAvail=93GB + Anon ~0.4GB/min → 93÷0.4 = 232min → **~05:42**（且 MemAvailable 在回升，实际可能更久）
- .29: Anon ~0.3GB/min → 265÷0.3 = 883min → **~16:23**（.29 不再是瓶颈）
- **结论**: OOM 风险**显著消退**。§19 的 2.4GB/min 是 01:26-01:35 脉冲期瞬时速率（可能 DataLoader epoch 边界/GC），不具外推性。两机 Anon 均已减速至 ~0.3-0.4GB/min。
- **ckpt 406k ETA**: 剩 560 步 × 7.8s ≈ 73min → **~03:02** → **极可能成功落盘**

**应对**：继续只读监控至 08:00。ckpt 406k 落盘后训练仍可能继续，但 wrapping 问题（52 shard / 4.85% overlap）未解决 → 次日需用户决定是否停训部署 corrected cursor JSON。

### §21 更新 · 01:53 · 训练 iter=405470 · Anon 两机均回落 · MemAvail .12=64GB/.29=239GB · ckpt 406k ETA ~03:03

**01:53 实测**（/proc/meminfo + worker log）：
- **训练**: iter=**405470**（+30 steps since §20）/ consumed=103,800,320 / step last3=7.86/7.95/7.79s → avg **~7.9s**（>7.4s 目标但稳定）/ loss=1.47 / 0 NaN / 0 OOM / 0 crash
- **.12**: MemAvail=**64GB**（↓from 93GB at §20）/ Anon=**1,677GB**（↓from 1,747GB — ~70GB 回落，可能 DataLoader epoch 边界释放）/ Cached=**180GB** / SwapFree=**470MB**（swap 近耗尽但非零）
- **.29**: MemAvail=**239GB**（↓from 265GB）/ Anon=**1,653GB**（↓from 1,724GB — ~71GB 回落）/ Cached=**266GB** / SwapFree=**0**
- **Anon 回落解读**: 两机同时下降 ~70GB，与训练步进无直接关联，可能是 DataLoader 内部 epoch/GC 释放 mmap 映射。MemAvail 下降是因为 Cached 也在波动。整体 OOM 风险 **维持低位**（Anon 不再单调上升）。
- 最新 ckpt: 仍 **404,000**（406,000 未到）

**ckpt 406k ETA（修正）**: 剩 530 步 × 7.9s ≈ 70min → **~03:03** → **极可能成功落盘**

**OOM ETA**: .12 MemAvail=64GB（偏低但 Anon 在回落，不再单调增长）→ 难以线性外推；若 Anon 维持回落趋势则 OOM 风险继续消退。.29 MemAvail=239GB 充裕。

**canary 状态**: 52 wrapping / 4.85% overlap（deployed cursor JSON 缺陷）/ corrected JSON（0 wrapping）已就绪未部署 / READY 未写（正确）

**⏱ 下次唤醒重点**: ① ckpt 406,000 是否已落盘（~03:03）② Anon 是否继续回落 ③ .12 MemAvail=64GB 偏低，关注是否进一步下降 ④ 训练是否存活

### §22 更新 · 02:02 · 训练存活 iter≈405,540 · ckpt 406k 未到(ETA~03:02) · .12 MemAvail=57GB 缓降 · canary 仍未过

**02:02 实测**（master log + /proc/meminfo + ssh .29）：
- **训练**: 存活 ✅ / master log 153 step lines（窗口式，非全量）/ step last6=7.87/7.86/7.92/7.67/8.34/8.00s → avg **~7.95s**（>7.4s 目标，稳定无 spike）/ 0 NaN / 0 OOM / 0 crash / 0 autokill 事件
- **iter 估算**: resume 22:37:40 @ 404000 → 现 02:02 ≈ 3h25m ≈ 12,280s ÷ 7.9s ≈ **1,554 步 → iter ≈ 405,554**（与 §21 的 405,470@01:53 推进 ~84 步一致）
- **ckpt**: 仍 **404,000**（406,000 未到）/ 剩 ~446 步 × 7.9s ≈ 59min → **ETA ~03:01**
- **.12**: MemAvail=**57GB**（↓ 64→60→57，缓降 ~3.5GB/10min）/ Anon=**1,760GB**（≈稳定，§21 回落后持平）/ Cached=**182GB** / SwapFree=**481MB**（近耗尽但非零）
- **.29**: MemAvail=**246GB** / Anon=**1,739GB**（≈稳定）/ Cached=**267GB** / SwapFree=**0**
- **OOM 风险**: .12 MemAvail 缓降但 Anon 不再单调增长（epoch/GC 波动主导），无 OOM 事件；.29 充裕。ckpt 406k 极可能先于任何 OOM 落盘。

**canary / READY 状态（不变）**:
- deployed `cursor_offsets_350k_120shard.json` 缺陷：52 shard wrapping / **4.85% overlap**（4.34M/89.6M samples）/ avg step 7.92s > 7.4s ⇒ **CANARY NOT PASS**
- corrected JSON `cursor_offsets_350k_120shard_corrected.json`（all_no_wrap=True，域级 40/40/20 保持，权重再分配）**已就绪未部署**（夜间令禁止部署）
- **READY 未写** ✅（正确行为：canary 未过 + wrapping 违规）

**夜间令 6 项状态（不变，全部已完成/正确未做）**:
1. ✅ Canary 证据 → `reports/s2_runtime_offset_evidence_r1.json`
2. ✅ 新源排除方案 → `data/blendswitch/new_src_exclusion_20261206/`（脚本+清单+哈希，未部署）
3. ✅ 禁止项遵守：未改 s1.env/cursor_offsets/shuffle_index/未 restart
4. ❌ READY 未写（canary 未过：52 wrapping + step 7.92>7.4）— 正确
5. ✅ iter_350000→0404000 更正完成
6. ✅ 夜间摘要本文（持续更新至 §22 02:02）

**次日建议（供 08:30 用户决定）**:
1. **wrapping 缺陷需修**：当前 deployed cursor JSON 导致 4.85% S1/S2 重叠（52 shard wrap）。corrected JSON 已就绪（0 wrap），但部署需同时换 TSV（权重再分配）+ restart from 404000。建议停训 → 部署 corrected JSON + 新 TSV → resume 404000 → 重跑 200 步 canary。
2. **step 7.9s > 7.4s 目标**：即便 wrapping 修复，吞吐仍未达标。需 pretrain 侧排查（120 shard vs 9src 的 dataloader 开销）。
3. **ckpt 406k**：预计 03:01 落盘，可作为安全 resume 点。

**⏱ 下次唤醒重点**: ① ckpt 406,000 是否落盘 ② .12 MemAvail 是否跌破 50GB ③ 训练是否存活 ④ 08:00 前出最终摘要

### §23 更新 · 02:07 · 训练存活 iter=405,580 · .12 MemAvail=46GB(↓加速) · Anon=1768GB(↑加速) · OOM 风险升高 · ckpt 406k ETA~03:03

**02:07 实测**（worker log + /proc/meminfo + ssh .29）：
- **训练**: 存活 ✅ / iter=**405,580**（worker log 02:07:43）/ step last3=7716/8090/7718ms → avg **~7.84s** / 0 NaN / 0 skip / 0 OOM / 0 crash
- **loss**: 1.459–1.472（stable ~1.47）/ grad norm 0.074–0.083 / LR warmup 7.9e-4/1e-3（1580/2000）
- **ckpt**: 仍 **404,000** / 剩 420 步 × 7.9s ≈ 55min → **ETA ~03:03**
- **.12**: MemAvail=**46GB**（↓ 57→46 = -11GB/5min = **-2.2GB/min 加速下降**）/ Anon=**1,768GB**（↑ 1760→1768 = +8GB/5min = **+1.6GB/min 加速增长**）/ Cached=**173GB** / SwapFree=**359MB**（近耗尽）
- **.29**: MemAvail=**233GB** / Anon=**1,750GB** / Cached=**259GB** / SwapFree=**0**
- **OOM 风险**: ⚠️ **升高** — .12 Anon 恢复增长（§21-§22 的回落趋势已反转），MemAvail 下降加速。若 Anon 维持 +1.6GB/min，55min 后 +88GB → MemAvail 可能跌至 0（但 kernel 会回收 173GB Cached）。**ckpt 406k vs OOM = 赛跑**，ckpt 仍略占优但不确定。若 OOM 崩溃：记录 iter/PID/GPU 状态，不重启（夜间令），等 08:30 用户决定。

**canary / READY 状态（不变）**: 52 wrapping / 4.85% overlap / corrected JSON 就绪未部署 / READY 未写 ✅

**夜间令 6 项状态（不变，全部已完成/正确未做）**: 1✅ 2✅ 3✅ 4❌(正确) 5✅ 6✅(本文)

**⏱ 下次唤醒重点**: ① 训练是否存活（OOM 风险升高）② ckpt 406k 是否落盘 ③ .12 MemAvail 是否跌破 30GB ④ 08:00 前出最终摘要
