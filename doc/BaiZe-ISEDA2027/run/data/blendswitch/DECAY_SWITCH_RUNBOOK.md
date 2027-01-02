# DECAY_SWITCH_RUNBOOK — decay（D1+D2）数据切换交接包

> 给 pretrain 的 runbook · data 线交付 · 2027-01-01 · 1 页
> 配套证据：`run/data/decay_verify_20270101.json` + `run/data/decay_verify_<blend>.json` ×3
> 计划书：`run/DECAY_D1D2_PLAN.md`

## 0. 一句话结论

D1/D2 三个 blend 全部 `gen_blend --verify` **PASS**（weight_sum=1.000000 · 0 缺 shard · 0 `.incomplete`），数据可直接拉起 decay；**唯一前置动作 = pretrain 起 D2 前 `git apply run/data/d2_packing.patch`**（D2 文档边界隔离，现 recipe.py 仍硬编码 `False`）。

## 1. 三个 blend TSV 与 verify 结果（2027-01-01 复验）

| blend TSV | 阶段 | shards | sources | weight_sum | .incomplete |
|:--|:--|--:|--:|--:|--:|
| `code/baize-llm/configs/blend_d1_template.tsv` | D1（100%） | 212 | 22 | **1.000000** | 0 |
| `code/baize-llm/configs/blend_d1_transition_50_50.tsv` | S2→D1 过渡（阶梯 1） | 212 | 22 | **1.000000** | 0 |
| `code/baize-llm/configs/blend_d2_template.tsv` | D2（长上下文） | 81 | 14 | **1.000000** | 0 |

复验命令（只读，纯 CPU）：
```bash
python code/baize-llm/scripts/gen_blend.py --tsv code/baize-llm/configs/<blend>.tsv --tok-root / --verify --json
```

数据落盘根（TSV 内均为绝对路径，无需 `--tok-root` 前缀）：
- D1 SFT 新源：`/nas_user/app.e0031982/datasets/baize-data/tokenized/d1_sources/`
- pre-blend（SFT/PT 复用）：`/nas_user/app.e0031982/datasets/pre-blend/`
- D2 长文档：`/nas_user/app.e0031982/datasets/baize-data/tokenized/d2_sources/`
- 唯一跨盘项：`ufw_zh` 在 `/nas_train/app.e0031982/datasets/baize-data/tokenized/Ultra-FineWeb/ultrafineweb_zh`

## 2. S2→D1 过渡（前 250 步 50:50 → 后 250 步 0:100）

- **二值切换，非连续插值**：`run/data/blendswitch/blend_switcher.py`（Plan F：权重热更新 + 跨 blend 游标映射），`--blend-hot-switch` 默认关（关 = stock 逐字节等价）。
- 阶梯 1（前 250 步）：`blend_d1_transition_50_50.tsv`（S2 PT 50% + D1 50%，SFT:PT=35:65）。
- 阶梯 2（后 250 步）：`blend_d1_template.tsv`（100% D1，SFT:PT=70:30）。
- 验证：`run/data/blendswitch/verify_results.json`（standalone 8/8）+ `verify_results_integration.json`（7/7）PASS。
- 注意：`configs/decay.env` / `longctx.env` 是**旧设计**（blend_decay.tsv · 20k 步 · 83.9B），**不用于 D1/D2**；D1/D2 训练参数以 `run/DECAY_D1D2_PLAN.md` §3.4/§4.5 为准（D1=200B/47700 步/16K，D2=37.5B/4472 步/32K→512K+YaRN 1M），env 由 pretrain 按计划书新配。

## 3. D1→D2 切换点

- 切换点 = **D1 结束**（47700 步 / 200B tok，LR 衰减至 1e-5）→ 直接换 `blend_d2_template.tsv`（81 shard）。
- D2 内部 seq 阶梯（32K→64K→128K→256K→512K→YaRN 1M）共用同一 `blend_d2_template.tsv`，仅改 `--seq-length`/`CP`/`GBS`，**不改 blend**。

## 4. 各源 epoch 口径

- 公式：`epoch = total_tokens × prop / source_tokens`；`total_tokens` 取 D1_total≈200B、D2_total≈37.5B。
- 实测 source_tokens 见 `run/data/decay_verify_<blend>.json` 的 `sources[].tokens`（`.bin` 字节/4，int32）。
- 短 PT 源（en_v1_4/code_l2 等）epoch < 0.1（不完全消费）；SFT 小源（Magicoder/MetaMath 等）epoch 数百（多轮重复）。非 bug，是配比设计（SFT 高 epoch 强化）。

## 5. D2 packing（文档边界隔离）— 起 D2 前必须做

- **EOD 已就位**：tokenizer = `$BAIZE_TRAIN_CODE/data/tokenizer_eod`（eod_token `<|endoftext|>` eod_id=129280，vocab 129281），长文档 `.bin/.idx` 已按文档间 EOD 分隔。
- **隔离开关当前未开**：`mamba2_hybrid_2b/recipe.py:378-380` 仍硬编码 `reset_attention_mask/reset_position_ids/eod_mask_loss=False`；`pretrain_launcher.py` 无对应 CLI。
- **应用方式**：`git apply run/data/d2_packing.patch`（**01-02 已复验可干净 apply**：`git apply --check` rc=0 + /tmp 隔离 `py_compile` 双 PASS；sha256 `490a309c...`，证据链见 `run/data/d2_packing_verify_20270102.json`）。D2 env 再设 `BAIZE_RESET_POSITION_IDS=1`、`BAIZE_RESET_ATTENTION_MASK=1`、`BAIZE_EOD_MASK_LOSS=1`（或直接传 `--reset-position-ids --reset-attention-mask --eod-mask-loss`）。
- 注意：patch 用**显式开启才透传**的 guard，minicpm5/xmodel recipe 不受影响；D2-4/5（256K/512K）因显存需加 `--no-create-attention-mask-in-dataloader`（见 `run/data/D2_PACKING_ANALYSIS.md` §6）。

## 6. synth_retrieval 补齐状态（原「待 API」已闭环）

- multihop/nolima 两 stub 已改为**模板生成（无需 LLM/API）**：`run/data/generate_synthetic_retrieval.py`。
- 已生成 + 已分词入 `blend_d2` 的 synth_retrieval（prop 0.20）：`636,215,500 tok / 9000 docs / 25 文件 = 5 任务(passkey/vartrack/aggregate/multihop/nolima) × 5 长度(32K/64K/128K/256K/512K)`，含 multihop/nolima 各 1800 行。无需再补。

## 7. dataloader `.idx` mmap 改造 对 data 产物的影响

- **结论：无影响，data 无需重产**。`.idx` 是 Megatron 标准二进制（int64 文档偏移 + int32 长度），mmap 改造只改**读取方式**（懒加载映射），不改 `.bin/.idx` **格式与字节**；三个 blend 的 `.bin/.idx` 均已通过 `gen_blend --verify` 解析。
