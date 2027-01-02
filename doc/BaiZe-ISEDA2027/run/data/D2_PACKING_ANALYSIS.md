# D2 Packing 逻辑分析 · 实现方案与补丁

> **作者**：data agent · 2026-11-30
> **背景**：DECAY_D1D2_PLAN.md §4.3 要求「packing 时使用 EOD 分隔符，attention mask 隔离不同文档」
> **结论**：D2 packing **不需要写新代码**，只需让 Megatron 已有的 3 个 CLI flag 变为可配置（当前硬编码为 `False`）。补丁向后兼容（默认 `False` = 当前 S1/S2 行为）。

---

## 1. 问题定义

D2 长上下文训练中，短文档（D1 保留数据 / 短预训练数据）需要 **packing** 进长序列（32K–512K）。
Megatron 的 `GPTDataset` 已支持 packing（`_build_document_sample_shuffle_indices` 拼接多文档为 `seq_length` sample），
需确保：① EOD 分隔 ② Attention mask 隔离 ③ Position ID 重置 ④ Loss mask on EOD。

## 2. Megatron 框架已有支持

`GPTDatasetConfig`（`gpt_dataset.py:25-62`）已有三个字段：

| 字段 | 作用 | 当前值 |
|:--|:--|:--|
| `reset_position_ids` | EOD 边界重置 position IDs | `False`（硬编码） |
| `reset_attention_mask` | EOD 边界阻断跨文档 attention | `False`（硬编码） |
| `eod_mask_loss` | EOD token loss 置零 | `False`（硬编码） |

CLI 参数（`arguments.py:2314-2319`）：`--reset-position-ids` / `--reset-attention-mask` / `--eod-mask-loss`（均 `store_true`，默认 `False`）。

实现（`utils.py:314-370`）：reset_attention_mask 在 EOD 位置阻断后续对前面文档的 attention；reset_position_ids 在 EOD 后重置 position；eod_mask_loss 把 EOD token loss 置零。

## 3. 阻塞点：recipe.py 硬编码

**文件**：`code/BaiZe-ISEDA2027/mamba2_hybrid_2b/recipe.py:371-375`

```python
dataset=GPTDatasetConfig(
    reset_attention_mask=False,   # ← 硬编码
    reset_position_ids=False,     # ← 硬编码
    eod_mask_loss=False,          # ← 硬编码
```

`pretrain_config()` 签名（`recipe.py:204-263`）不接受这三个参数。`pretrain_launcher.py` 也无对应 CLI 参数。


## 4. 补丁方案（向后兼容）

### 4.1 recipe.py

`pretrain_config()` 签名新增 3 参数（默认 `False`），传到 `GPTDatasetConfig`。

### 4.2 pretrain_launcher.py

`build_config()` 的 `call_kwargs` 新增 3 项；argparse 新增 `--reset-position-ids` / `--reset-attention-mask` / `--eod-mask-loss`（`store_true`）。

### 4.3 train.sh

条件追加（类似 RoPE/cuda-graph 模式）：
```bash
[ "${BAIZE_RESET_POSITION_IDS:-0}" = "1" ] && ARGS+=( --reset-position-ids )
[ "${BAIZE_RESET_ATTENTION_MASK:-0}" = "1" ] && ARGS+=( --reset-attention-mask )
[ "${BAIZE_EOD_MASK_LOSS:-0}" = "1" ] && ARGS+=( --eod-mask-loss )
```

### 4.4 D2 env 配置

```bash
export BAIZE_RESET_POSITION_IDS=1
export BAIZE_RESET_ATTENTION_MASK=1
export BAIZE_EOD_MASK_LOSS=1
```

### 4.5 补丁版本与验证（2027-01-02 更新）

**版本/SHA**：`run/data/d2_packing.patch`（3154B），sha256 `490a309c6043f15b02aaa22956325024807863b3e7230a888f85a25a091a3300`。
当前版 = pretrain 11:33 抢修版（commit `6cd7624a2e`），data 线 01-02 11:4x 正式复核接管。

**修法（修前 → 修后）**：旧版（`37dcb6487b` / 2804B）把
`if any(getattr(args,f,False) for f in (...)): call_kwargs.update(...)` 块插进 `call_kwargs = dict(...)` 构造器**内部**
（`load_dir=...` 与 `# perf knobs` 之间）→ apply 后 `pretrain_launcher.py` **SyntaxError（line 180）**。
修法 = 把该 if 块移到 `call_kwargs = dict(...)` 收尾 `)` **之后**、`# RoPE theta` guard 之前（对齐既有 `rotary_base` guard 模式）。

**验证结论（证据链见 `run/data/d2_packing_verify_20270102.json`）**：
- 修前：`py_compile pretrain_launcher.py` rc=1（SyntaxError line 180）；`recipe.py` rc=0。
- 修后：训练仓 `git apply --check` rc=0（clean）；/tmp 隔离 apply + `py_compile` 两文件 **双 PASS**（rc=0/0）。
- 逻辑复核：3 flag 贯通 `args → call_kwargs → pretrain_config() → GPTDatasetConfig`；if 块在 dict 构造器外；默认 False ⇒ `call_kwargs` 不变（minicpm5/xmodel 不受影响，minicpm5 recipe `reset_position_ids=False` 仍硬编码但收不到这些 kwarg）。
- 训练仓未提交改动（FP8 custom：recipe.py 12-07 03:53 / launcher 12-05 20:50）对齐结论：patch 上下文与**现实文件**对齐，`git apply --check` rc=0、apply 时 1–5 行 offset 均成功（fuzzy 匹配）。

## 5. Mamba-2 SSM 状态考量

- SSM 不使用 position IDs → `reset_position_ids` 只影响 4 层全注意力
- SSM 跨 EOD 状态延续 = 当前 S1/S2 既有行为（已验证不影响质量）
- D2 序列更长、packing 文档更多，但与 S1/S2 同口径，非阻塞
- 若 D2 评测异常，可考虑 SSM EOD 状态重置（需改 kernel，工作量大）

## 6. Attention Mask 显存影响

| 阶梯 | seq | mask 显存 (MBS=1) | 状态 |
|:--|--:|--:|:--|
| D2-1 | 32K | 1GB | ✅ 可接受 |
| D2-2 | 64K | 4GB | ✅ 可接受 |
| D2-3 | 128K | 16GB | 🟡 偏高 |
| D2-4 | 256K | 64GB | ❌ 用 `--no-create-attention-mask-in-dataloader` |
| D2-5 | 512K | 256GB | ❌ 同上 |

D2-4/5 放弃 document 隔离（256K+ 序列中文档数少，影响小），依赖 FlashAttention causal mask。

## 7. 验证计划

1. **单元验证（CPU）**：构造含 EOD 的 sample，验证 position/attention/loss mask 行为
2. **冒烟测试**：D2-1 @ 32K, 50 步, 0 NaN, loss 无突跳
3. **回归验证**：flag off = stock 行为（ARGS 不含 reset flags）

## 8. 结论

| 项目 | 状态 |
|:--|:--|
| EOD 分隔 | ✅ 已有（tokenizer_eod） |
| Attention/Position/Loss 隔离 | 🔧 需补丁（recipe.py 硬编码→可配置） |
| Mamba-2 SSM 状态 | ⚠️ 不重置（与 S1/S2 同口径） |
| D2-4/5 显存 | ⚠️ 需 `--no-create-attention-mask-in-dataloader` |
| 补丁向后兼容 | ✅ 默认 False = 当前行为 |
| 影响 S2 训练 | ✅ 无影响 |

**D2 packing = 3 处向后兼容补丁 + env 配置。无需新写 packing 代码。**
补丁文件：`run/data/d2_packing.patch`（D2 启动前由 pretrain 线应用）。