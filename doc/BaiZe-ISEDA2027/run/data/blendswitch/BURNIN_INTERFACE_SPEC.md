# S2 Zero-Overlap Burn-In: Pretrain Interface Spec

> **版本**: v3_120shard_fixed (Option A′)
> **日期**: 2026-12-06
> **状态**: 烧入完成，待 pretrain 部署验证

## 1. 改了什么

对 120 个 shard 的 GPTDataset cache 中的 `shuffle_index.npy` 执行了截断（trim）：
- **原始**: `shuffle_index` 长度 = N_s（全量排列）
- **烧入后**: `shuffle_index` 长度 = N_s − offset（截去前 offset 条）
- **备份**: 原文件保存为 `<hash>-shuffle_index.npy.bak_burnin`

**效果**: stock Megatron 从 position 0 读 trimmed shuffle_index = 原始 shuffle_index 的 position `offset` = S1 已消费位置之后 → 天然零重叠。

## 2. 运行时需要做什么

### 2.1 删除 shim（必须）

在 `pretrain/pretrain_launcher.py` 中，注释掉或删除以下行：

```python
# 删除这三行
from blend_hot_switch_bridge_compat import apply_blend_cursor_offset_shim
apply_blend_cursor_offset_shim()
```

### 2.2 清空环境变量（必须）

在 `configs/s1.env` 中，将 `BLEND_CURSOR_OFFSETS_JSON` 设为空：

```bash
BLEND_CURSOR_OFFSETS_JSON=""
```

### 2.3 TSV 不变

`blend_s2_preblend.tsv` 保持现状（9 sources / 120 shard entries / web40/code40/math20）。

## 3. 不需要做什么

- ❌ 不需要改 `blend_hotswitch.patch`
- ❌ 不需要改 `blend_switcher.py`
- ❌ 不需要改 `gen_blend.py`
- ❌ 不需要重新生成任何 .bin / .idx 文件
- ❌ 不需要设 `BLEND_CURSOR_OFFSETS_JSON`（offsets 已烧入数据）

## 4. 守恒校验

| 指标 | 值 | 来源 |
|:--|:--|:--|
| Σ 各分片 offset | **89,600,000** | `cursor_offsets_350k_120shard_fixed.json` shard_details |
| S1 总消费样本 | **89,600,000** | 350,000 steps × 256 GBS |
| 守恒 | **✅ 精确** | diff = 0 |

### 逐源对账

| 源 | 分片数 | offset_sum | source_consumed | diff |
|:--|:--:|:--:|:--:|:--:|
| en_v1_4 | 16 | 58,240,000 | 58,240,000 | 0 |
| ufw_l1_en_hq | 16 | 4,480,000 | 4,480,000 | 0 |
| ufw_zh | 4 | 3,584,000 | 3,584,000 | 0 |
| code_l2 | 16 | 13,440,000 | 13,440,000 | 0 |
| code_l3 | 16 | 3,584,000 | 3,584,000 | 0 |
| math_l1 | 16 | 4,480,000 | 4,480,000 | 0 |
| math_l3 | 16 | 1,792,000 | 1,792,000 | 0 |
| stackv3_filt | 10 | 0 | 0 | 0 |
| math_new_combined | 10 | 0 | 0 | 0 |
| **合计** | **120** | **89,600,000** | **89,600,000** | **0** |

## 5. 逐分片 offset 表（120 行）

> 字段: `shard_idx` | `source_key` | `shard_name` | `per_shard_offset` (sample) | `is_shared` | `unit=sample` | `granularity=shard`

| idx | source | shard | offset | shared |
|---:|:--|:--|--:|:--:|
| 0 | en_v1_4 | en_v1_4_pb_s000 | 3,640,000 | ✓ |
| 1 | en_v1_4 | en_v1_4_pb_s001 | 3,640,000 | ✓ |
| 2 | en_v1_4 | en_v1_4_pb_s002 | 3,640,000 | ✓ |
| 3 | en_v1_4 | en_v1_4_pb_s003 | 3,640,000 | ✓ |
| 4 | en_v1_4 | en_v1_4_pb_s004 | 3,640,000 | ✓ |
| 5 | en_v1_4 | en_v1_4_pb_s005 | 3,640,000 | ✓ |
| 6 | en_v1_4 | en_v1_4_pb_s006 | 3,640,000 | ✓ |
| 7 | en_v1_4 | en_v1_4_pb_s007 | 3,640,000 | ✓ |
| 8 | en_v1_4 | en_v1_4_pb_s008 | 3,640,000 | ✓ |
| 9 | en_v1_4 | en_v1_4_pb_s009 | 3,640,000 | ✓ |
| 10 | en_v1_4 | en_v1_4_pb_s010 | 3,640,000 | ✓ |
| 11 | en_v1_4 | en_v1_4_pb_s011 | 3,640,000 | ✓ |
| 12 | en_v1_4 | en_v1_4_pb_s012 | 3,640,000 | ✓ |
| 13 | en_v1_4 | en_v1_4_pb_s013 | 3,640,000 | ✓ |
| 14 | en_v1_4 | en_v1_4_pb_s014 | 3,640,000 | ✓ |
| 15 | en_v1_4 | en_v1_4_pb_s015 | 3,640,000 | ✓ |
| 16-31 | ufw_l1_en_hq | s000-s015 | 280,000 | ✓ |
| 32-35 | ufw_zh | train_s0-s3 | 896,000 | ✓ |
| 36-51 | code_l2 | s000-s015 | 840,000 | ✓ |
| 52-67 | code_l3 | s000-s015 | 224,000 | ✓ |
| 68-77 | stackv3_filt | s000-s009 | 0 | ✗ |
| 78-93 | math_l1 | s000-s015 | 280,000 | ✓ |
| 94-109 | math_l3 | s000-s015 | 112,000 | ✓ |
| 110-119 | math_new_combined | s000-s009 | 0 | ✗ |

完整 120 行 JSON: `data/blendswitch/cursor_offsets_350k_120shard_fixed.json`

## 6. 验证结果

| 检查 | 结果 | 文件 |
|:--|:--|:--|
| 守恒校验 Σ=89,600,000 | ✅ PASS | `reports/s2_burnin_result.json` |
| 烧入后 overlap 审计 | ✅ 0 overlap (100 shards, 89.6M S1 IDs, 60.9M S2 IDs) | `reports/s2_burnin_overlap_audit.json` |
| N_s 权威值 (.idx) | ✅ 见 `s2_ns_authoritative_r1.json` | `reports/s2_ns_authoritative_r1.json` |
| 52.2% 结论 | ❌ 作废（token 级估算，分母错误） | 见本文件 §7 |

## 7. 52.2% 作废说明

| 数字 | 分母 | 定义 | 状态 |
|:--|:--|:--|:--|
| 52.2% | 421.5B tokens | code_l2 S1 消费 token / 总 token 估算 | **作废**（421.5B 是早期 token 估算，非 .idx 实测） |
| 5.04% | 266,878,376 | code_l2 S1 消费样本 / .idx sequence_count | **有效**（.idx MMIDIDX 头实测） |
| 6.53% | 205,786,301 | code_l2 S1 消费样本 / .idx sequence_count（旧值） | **作废**（205M 来自 glob 多算 hash 变体） |

> 注：5.04% 与 s2_capacity_r1.json 中的 6.531% 差异来源：5.04% 使用旧 N_s=266,878,376（.idx 16-shard 合计），6.531% 使用更新后的 N_s=205,786,301。**两者均远低于 52.2%，结论不变：无 wrap 风险。**

## 8. Runtime Canary（pretrain 执行）

起跑后 30-60min 内检查：

1. **不应出现** `[blend-hot-switch]` 日志（shim 已移除）
2. **step time** ≤ 7.4s
3. **0 OOM / 0 NaN**
4. **前 200 步 loss 无异常突跳**
5. **可选**：随机抽 1 个 shard 的 cache 目录，确认 `shuffle_index.npy` 长度 < `shuffle_index.npy.bak_burnin` 长度

## 9. 回滚

如果烧入后训练异常：
1. 恢复 shuffle_index：`find <pre-blend dirs> -name '*.npy.bak_burnin' -exec sh -c 'mv "$1" "${1%.bak_burnin}"' _ {} \;`
2. 重新启用 shim：取消注释 `pretrain_launcher.py` 中的 shim 行
3. 设置 `BLEND_CURSOR_OFFSETS_JSON` 指向 `cursor_offsets_350k_120shard_fixed.json`
4. 从 iter_350000 重新 resume
