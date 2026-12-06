# FROZEN_MANIFEST.md — 冻结配置快照（2026-12-06 08:10）

> 用户令 2026-12-06 · 首轮必做：报当前真实值 + 生成冻结快照

## 快照文件

- `common.env.FROZEN.bak`（md5 = `686cd08287fb22173e23a719d5776921`）
- 生成时间：2026-12-06 08:10
- 生成时 common.env 已修正 FP8_RECIPE tensorwise→blockwise

## 当前真实值 vs 冻结锁定值

| # | 冻结项 | 锁定值 | 当前值 | 状态 |
|:--|:--|:--|:--|:--|
| 1 | FP8_RECIPE | blockwise | **blockwise**（已从 tensorwise 修正） | ✅ 已修正 |
| 2 | 精度 | FP8 | FP8 | ✅ |
| 3 | GBS × seq | 256 × 16384 | 256 × 16384（s1.env GBS=256, common.env SEQ=16384） | ✅ |
| 4 | torch 版本 | 2.8.0+**cu129** | 2.8.0+**cu128** | ⚠️ **不一致** |
| 5 | attention backend | flash | flash | ✅ |
| 6 | CUDA version | 12.9 | **12.8** | ⚠️ **不一致** |
| 7 | data blend | S2 code=40%, 5src | 5src, code=0.40（blend_s2_preblend.tsv） | ✅ |
| 8.1 | OVERLAP_GATHER | 0 | 0 | ✅ |
| 8.2 | FP8_DPA | 0 | 0 | ✅ |
| 8.3 | BIAS_ACT | 0 | 0 | ✅ |
| 8.4 | CUDA_GRAPH_OFF | 1 | 1 | ✅ |
| 8.5 | MBS | 1 | 1 | ✅ |
| 8.6 | DP/TP/CP | 16/1/1 | 16/1/1（NNODES=2 × NPROC=8） | ✅ |
| 8.7 | activation recompute | OFF | OFF（train.sh 无 --recompute-num-layers） | ✅ |
| 8.8 | CE/ROPE_FUSION | 1/1 | 1/1 | ✅ |
| 8.9 | FP8_WGRAD | 1 | 1 | ✅ |
| 8.10 | grad reduce 精度 | fp32=True | 需读 recipe.py 确认 | 需人工确认 |
| 8.11 | distributed optimizer 三件 | 均启用 | 需读 recipe.py 确认 | 需人工确认 |
| 8.12 | 模型/数据身份 | 2.22B·Mamba2-56L·hidden2048·ffn8192·4attn·GQA·head_dim128·vocab129281·DeepSeek-V4.1-Flash·seq16384 | 需读 config dump 确认 | 需人工确认 |

## ⚠️ torch cu128 vs cu129 不一致说明

- **当前**：`torch.__version__ = '2.8.0+cu128'`，`torch.version.cuda = '12.8'`（`/nas_train/app.e0031982/miniforge3/envs/py310/lib/python3.10/site-packages/torch/version.py` 确认）
- **冻结要求**：torch 2.8.0+cu129，torch.version.cuda=12.9
- **pip 元数据异常**：`pip show torch` 报 2.9.0+cu128（与 version.py 不符，可能因手动替换 torch/ 目录未更新 dist-info）
- **TE blockwise patch 已就位**：`_compute_fp8_block_scaling_support()` 已 patch，仅检查 `get_device_compute_capability() >= (9,0)`，移除了 `float(torch.version.cuda) >= 12.9` 检查 ⇒ **blockwise FP8 在 cu128 上可工作**
- **S1 baseline（7.0s/613k）使用的就是 cu128** —— 用户令#4「torch 2.9→2.8 回退…保留」未指定 cu128/cu129
- **切换 cu129 需重建全栈**（torch wheel + flash_attn + TE + mamba_ssm + causal_conv1d），预计数小时
- **结论**：本轮保持 cu128，blockwise FP8 经 TE patch 可正常工作；cu129 升级待用户裁定

## 纠正记录

- **2026-12-06 08:08**：FP8_RECIPE tensorwise→blockwise（纠正无授权变更，common.env 注释原写「2026-12-06 blockwise→tensorwise」，违反冻结#1）
- TE 版本：2.17.1+4329ff84（editable install from `/nas_train/app.e0031982/code/TransformerEngine/`）
