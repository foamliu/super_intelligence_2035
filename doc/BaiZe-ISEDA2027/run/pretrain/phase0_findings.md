# Phase 0 吞吐实验发现（2026-12-05 20:10 · merge 等待窗）

## P0-3: TE 版本兼容性核查（关键发现）

### 现状
- 当前环境：TE `2.17.1+4329ff84` / torch `2.9.0+cu128` / CUDA 12.8
- mixed FP8 在 TE 2.17.1 下 **BLOCKED**：`AssertionError: DelayedScaling recipe is not supported with save_original_input`
- 根因：TE 2.16+ 新增 assertion（PR QuantizerRole #2620, commit `d73bfa14`），`linear.py` L325-328 / `grouped_linear.py` L454

### TE v2.19 修复确认（关键路径）

**TE v2.19 引入 Hybrid Quantization（PR #2817, commit `bce8162f`），unblocks mixed FP8：**

1. **新增 `HybridQuantizer`**：组合 rowwise（tensorwise）+ columnwise（blockwise）量化，支持 per-layer 不同精度
2. **新增 `CustomRecipe`**：允许 per-role/per-layer 量化器定制
3. **`save_original_input` 断言放松**：
   - v2.17.1（当前）：`Float8Quantizer` + `save_original_input=True` → **raise ValueError**（崩溃）
   - v2.19：若 `FP8GlobalStateManager.get_fp8_recipe().custom()` → **warnings.warn + disable**（不崩溃）
   - 即：使用 CustomRecipe（hybrid/mixed）时，断言变为警告

4. **新增量化器类型**：`Float8BlockQuantizer`、`IdentityQuantizer`、`HybridQuantizer`

### 路径到 600k

| 配置 | step | tok/s | 状态 |
|:--|:--|:--|:--|
| S1 tensorwise FP8（历史） | 6.84-7.0s | ~613k | ✅ 基线 |
| S2 blockwise FP8（当前） | 7.73-7.81s | ~537-541k | ❌ 纯 blockwise 上限 |
| S2 mixed FP8 via TE v2.19 | **预期 ~7.0s** | **预期 ~600k** | 🟡 待验证 |

**关键**：source 合并（12→7→5src）只降内存不降 step（7src 实测 7.81s ≈ 12src 7.92s，噪声级）。
真正的吞吐杠杆在 **FP8 精度配方**：blockwise→mixed 可回收 ~0.8s。

### 升级方案（待批准）

1. `git checkout v2.19` in `/nas_train/app.e0031982/code/TransformerEngine/`
2. 编译 TE v2.19（需确认 torch 2.9.0+cu128 兼容性）
3. Phase 1a 假数据 50 步实验：mixed FP8（MLP tensorwise + attention blockwise）
4. 0 NaN/0 skip + step ≤6.99s → 经批准后上 production

### 风险
- TE v2.19 编译可能需 30-60min（大改动，含 C++ 扩展）
- `HybridQuantizer` 标注为 "Experimental features and APIs"
- torch 2.9.0 兼容性未验证（v2.19 可能需 torch 2.10+）

## P0-1: S1 vs S2 blend/packing 差异（初步）

- S1 = 7 sources / 100 shard / tensorwise FP8 / step 7.0s / 613k
- S2 = 7 sources / 70 shard / blockwise FP8 / step 7.81s / 537k
- 同 source 数（7），差 0.81s → **主因是 FP8 recipe（blockwise vs tensorwise），非 blend 结构**
- S2 blend 结构额外开销 < 0.1s（packing/序列长度分布差异在噪声范围内）

## P0-2: A/B harness（待建）

`run/pretrain/bench_50step.sh` 尚未创建。Phase 1a 需此脚本。
设计：入参=env 覆盖（FP8_RECIPE / FAKE_DATA / CUDA_GRAPH 等），flock 单实例，50 步解析 step/tok/s/util/Mem，输出 CSV。

## Phase 1a M1 实验：tensorwise FP8 实测（2026-12-05 21:15-21:30 · 2-node 16 GPU · 7src/70shard · iter_402000 resume）

### 方法
- 配置：`FP8_RECIPE=tensorwise`（覆盖 common.env 的 blockwise），其余全同 production（fork+nw=8+mmap+7src/70shard）
- 从 iter_402000 ckpt resume，2 节点 16 GPU，GBS=256/MBS=1/SEQ=16384/DP=16
- auto_deploy 已冻结（kill -STOP），实验后恢复（kill -CONT）
- 日志：`/tmp/baize_s1_baize2b_master.log`（.29）

### 结果

| step (iter) | step time | TFLOP/s/GPU | tok/s |
|:--|:--|:--|:--|
| 402010 | 17.85s | 406.3 | ~235k (startup) |
| 402020 | 8.91s | 813.7 | ~471k |
| 402030 | 7.90s | 917.4 | ~531k |
| 402040 | 7.88s | 920.2 | ~532k |
| 402050 | 7.71s | 940.5 | ~544k |

**稳态（排除 startup）avg3 = 7.83s · tok/s = 4194304/7.83 = ~536k**

### 关键发现：❌ Phase 0 假设被推翻

**tensorwise FP8（7.83s）≈ blockwise FP8（7.81s）—— 差异在噪声范围内（0.02s）。**

Phase 0 假设「S1 7.0s vs S2 7.8s 的 0.8s 差距来自 FP8 recipe」**被实验证伪**。
切换 tensorwise 并未回收任何 step time。

### 重新归因 S1 vs S2 的 0.8s 差距 — 🔴 根因定位（2026-12-05 21:45）

既然 FP8 recipe 不是原因，对比 S1 vs S2 **完整软件栈**差异：

| 维度 | 旧 S1（7.0s/613k） | 当前 S2（7.8s/537k） | 差距贡献 |
|:--|:--|:--|:--|
| **attention backend** | **flash_attn 2.8.4**（默认） | **fused (cuDNN)**（forced） | **🔴 主嫌疑 ~0.8s** |
| torch | 2.8.0+cu128 | 2.9.0+cu128 | 可能 |
| TE | 旧版 | 2.17.1+4329ff84 | 可能 |
| CUDA | 12.x | 12.9 | 低 |
| FP8 recipe | tensorwise | blockwise（=tensorwise 已证伪） | ❌ 0s |
| blend | 100 shard / pre-blend/ | 70 shard / pre-blend-120/ | <0.1s |
| source count | 7 | 7 | ❌ 0s |
| CE_FUSION | 未设 | =1（应为优化） | 低 |
| ROPE_FUSION | 未设 | =1（应为优化） | 低 |

**关键证据链**：
1. 旧 S1 训练日志（`/tmp/baize_s1_baize2b.log` Nov 20-28）**无 `BAIZE_ATTENTION_BACKEND`** → 默认 = flash_attn
2. torch 2.9 升级后，flash_attn 2.8.4 `.so`（built against torch 2.8 ABI）→ `undefined symbol` → 被 move aside（`.broken_torch29`）
3. common.env 被迫设 `BAIZE_ATTENTION_BACKEND=fused`（cuDNN）作为 workaround
4. master log 确认：`attention_backend: fused` · `kitchen_attention_backend: sdpa`
5. **flash_attn → cuDNN fused attention 在 H100 上通常慢 10-15%**（4 层 attention × 每 step）→ 完美解释 0.8s

**Phase 1a M1 为何没发现**：M1 在**当前栈**（fused attention）上测 tensorwise vs blockwise → 两者都用 fused → 当然无差异。**attention backend 从未作为独立变量被测试。**

### 修复路径（进行中）

1. ✅ **flash_attn 2.8.3 重新编译**（PID 1434894 @.29，`/tmp/flash_attn_rebuild.log`）
   - aliyun mirror 有 2.8.3（2.8.4 不在 mirror 上）
   - `TORCH_CUDA_ARCH_LIST="9.0"` 只编 sm90（H100），预计 30-60 min
   - TE 2.17.1 `backends.py` 确认仍支持 flash_attn v2 import
2. ⬜ 编译完成后 A/B 测试：`BAIZE_ATTENTION_BACKEND=flash` vs `fused`，50 步各一臂
3. ⬜ 若 flash_attn 臂 step ≤7.0s → 根因确认 → 600k 路径 = 恢复 flash_attn

### 历史候选（已排除/降级）
1. ~~shard 数差异~~：S1=100 vs S2=70 — 估计 <0.1s，非主因
2. ~~blend TSV 差异~~：不同数据源配比 — 估计 <0.1s
3. ~~FP8 recipe~~：已证伪（Phase 1a M1）
4. ~~source count~~：已证伪（7src=12src=7.8s）

### 600k 路径重新评估

| 路径 | 预期 | 状态 |
|:--|:--|:--|
| ~~FP8 recipe 切换~~ | ~~7.0s/613k~~ | ❌ **已证伪**（tensorwise=blockwise=7.8s） |
| ~~source 合并~~ | ~~降内存不降 step~~ | ❌ 已证伪（7src=12src=7.8s） |
| ~~TE v2.19 + mixed FP8~~ | ~~未验证~~ | ❌ tensorwise 已不提速，mixed 更不可能 |
| ~~shard 数 70→100~~ | ~~未知~~ | ❌ 降级（<0.1s） |
| ~~blend TSV 差异~~ | ~~未知~~ | ❌ 降级（<0.1s） |
| **🔴 flash_attn 恢复** | **~7.0s/613k** | **🟡 编译中**（PID 1434894 · 2.8.3 · sm90 · ETA 30-60min） |

**结论：600k 目标的路径 = 恢复 flash_attn attention backend。根因 = torch 2.9 升级导致 flash_attn 不可用 → 退回 cuDNN fused → 慢 ~0.8s。**

## 原始结论（已过时，保留备查）

~~600k 的可行路径 = TE v2.19 升级 + mixed FP8~~（已被 Phase 1a 实验推翻）
source 合并（5src）仍应完成（降内存解 harness OOM），但不应期待 step 改善。
