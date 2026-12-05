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

## 结论

**600k 的可行路径 = TE v2.19 升级 + mixed FP8**，而非 source 合并。
source 合并（5src）仍应完成（降内存解 harness OOM），但不应期待 step 改善。
