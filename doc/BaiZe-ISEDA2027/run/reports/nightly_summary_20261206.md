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

## 5. 次日建议（供 08:30 到岗参考）

### P0：解决 wrapping 问题（阻塞零重叠目标）
- **根因**: cursor JSON 的 offset 基于 `.idx` 序列数（`shard_seq_count`），但 shim 的 `ds_size` 是 GPTDataset 样本数（seq_length=16384 打包后）。两者单位不匹配。例如 en_v1_4_s014: JSON `shard_seq_count=141,637,452` vs runtime `ds_size=7,535,778`（差 18.8×）。
- **修复方向**: ① 重算 offset 用 GPTDataset 样本数（从运行时 `ds_size` 取值）而非 `.idx` 序列数；② 或改 shim 用文档级 offset 映射。
- **验证**: 修复后所有 100 个 shared shard 必须 `offset + samples ≤ ds_size`（0 wrapping）。

### P1：解决 step time 超标
- 200 步均值 7.92s > 7.4s 目标。需排查是否为 S2 数据加载开销（120 shard vs S1 的 100 shard）或 Anon 内存增长。
- 可能需要减少 source count 或优化 dataloader 配置。

### P2：wrapping 修复后重跑 canary
- 修复 offset 后需重启训练（从 iter_0404000 resume），重跑 200 步 canary。
- canary 通过 + 0 wrapping + step≤7.4s → 写 outbox READY 行。

### P3：新源排除方案（已就绪，按需部署）
- 当前排除量=0（跨源不匹配）。若需内容级去重，可用 `rewrite_new_src_idx.py --deploy` 部署。

### P4：pretrain loop 行为监控
- pretrain loop 之前曾将 120shard JSON 回退为 9src JSON（R1919 已修复）。需确认 pretrain 不再改 s1.env。

---

## 6. 未执行的动作（遵守夜间令禁止项）

- ❌ 未改 `s1.env` / `cursor_offsets_*.json` / `shuffle_index.npy` / 任何训练正在读的文件
- ❌ 未 restart 训练
- ❌ 未部署新源排除方案（只准备脚本+清单）
- ✅ 只做了只读监控 + 脚本准备 + 文档更正 + canary 证据更新
