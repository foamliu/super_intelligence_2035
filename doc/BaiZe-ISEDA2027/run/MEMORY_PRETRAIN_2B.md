WAITING: 0

## 进度快照（#3984 · 2026-12-03 01:07）

**S2 训练健康**：✅ HEALTHY (0NaN/0skip, loss stable, GPU 100%) — iter=399620/700000 (57.1%) advancing (+40 from #3983), 0NaN/0skip (49620+ clean), loss stable ~1.479 (1.463-1.493), GPU .29 8/8 96-100% / .12 8/8 87-100%; **step avg10≈7410ms MARGINALLY ABOVE GATE ⚠️** (+10ms above 7400 gate; was 7347ms/-53ms in #3983 — regressed +63ms back above gate, normal oscillation); **0/10 spikes ≥7800ms** (highest 7615@399540); **4/10 below gate**; **latest 3 readings 7550/7349/7375ms — avg=7425ms above gate**; grad norm 0.075-0.107 (0.107 one-off@399580, rest 0.075-0.090 normal); 398k ckpt saved ✅; AgentTrove tokenization on .12 appears completed (no matching process found, was PID 3666179); pretrain read-only per 11-28 exception
- next ckpt=iter_0400000 (ETA ~01:51 Dec 3, ~380 iters away at ~7.4s/step) | **390k L1 eval DONE ✅ harness_avg=60.62%** (report 63/63, 46KB) | eval_next=400k (autoqueue gate step≤7.4s — **⚠️ MARGINALLY BLOCKED: avg10≈7410ms > 7400 gate by 10ms — if still above when 400k saves, autoqueue will pause 10min and retry**)
- step avg11≈7394ms (window 399520-399620: 7234/7426/7615/7475/7281/7239/7418/7376/7550/7349/7375ms; **0/11 ≥7800ms, 4/11 below gate**) | avg10≈7410ms (above 7400 gate by 10ms, was 7347ms/-53ms in #3983 — regressed +63ms, normal oscillation) | loss avg11≈1.479 (range 1.463-1.493; last=1.4806@399620) | 0NaN/0skip ✅ (49620+ clean) | grad norm 0.075-0.107 (0.107 one-off@399580)
- GPU .29: 8/8 96-100% util ~74GB/81GB ✅ (55-62°C) | GPU .12: 8/8 87-100% ~74GB/81GB ✅ (56-63°C) | LR=1e-3 (S2 stable) | loss-scale=1.0
- 系统内存 .29: MemAvail=955G | swap 7G/7G (full but si/so=0) ✅ | load 30.05 | vmstat si/so=0 | .12: MemAvail=913G swap 1G/7G load 27.46 si/so=0
- **0 docker containers** (both .29 and .12) | **pretrain_launcher .29 PID 78322 alive 4.2d** (etimes≈363927s) | **torchrun .12 PID 1520512 alive 4.2d** (etimes≈364105s) | **AgentTrove tokenization .12 — no matching process found** (was PID 3666179, appears completed)

**Step time 趋势**：avg10≈7410ms **MARGINALLY ABOVE GATE ⚠️** (was 7347ms/-53ms in #3983, was 7435ms/+35ms in #3982, was 7467ms/+67ms in #3981 — regressed +63ms this round but within normal oscillation; has been oscillating around 7400 gate for 60+ rounds). 0 spikes ≥7800ms. **Assessment: ✅ Training HEALTHY (0NaN/0skip, loss stable, GPU 100%). Step time marginally above gate (+10ms) — within normal oscillation. 400k eval gate marginally blocked; autoqueue will retry if needed. Pretrain read-only per 11-28 exception.**

**Grad norm 观察**：Range 0.075-0.107 in avg11 window (0.107 one-off@399580, rest 0.075-0.090). **Assessment: normal, no training degradation**.

**L1 评测**：390k DONE ✅ harness_avg=**60.62%** (report 63/63 ckpts up to 390k, 46KB)
- autoqueue PID=1952828 alive (~4.2d uptime), **eval_running=none** (idle polling 300s, last idle log 01:06:11)
- **eval_next=400k** (next 10k boundary; NOT YET saved; ETA ~01:51 Dec 3)
- ⚠️ **autoqueue step gate MARGINALLY BLOCKED**: avg10≈7410ms > 7400 gate by 10ms (autoqueue computes avg of last 10 log lines). If still above when 400k saves (~01:51), autoqueue will pause 10min and retry — normal behavior, no intervention needed.

**待决策（✅ 全部放行 · 2026-12-02 用户令）**：
- ✅ **LR Schedule 修正**：D1 1e-3→1e-5(100x decay) / D2 1e-5 恒定 / D2-6 YaRN 5e-6(200步) — 已放行
- ✅ **D1+D2 计划书**：pretrain #3791 五条意见均生效 — 已放行
- ✅ **D2 packing 补丁**：pretrain #3833 审阅通过，D2 启动前应用 d2_packing.patch — 已放行

**Research 日报 12-03**：mtime 00:17 Dec 3. Pretrain advice: generative curation (LLM spec-based data cleaning) vs rule+classifier A/B — data strategy consideration for future data pipeline, not immediately actionable for S2 monitoring.

**当前动作**：只读监控（S2 iter=399620; step avg10≈7410ms MARGINALLY ABOVE GATE ⚠️ (+10ms; was -53ms in #3983; 0 spikes ≥7800ms; 4/10 below gate; normal oscillation); 0NaN/0skip 49620+ clean; loss~1.479; GPU .29 8/8 96-100% / .12 8/8 87-100%; 398k ckpt saved ✅; MemAvail .29=955G .12=913G; si/so=0 both; load .29=30.05 .12=27.46; 0 docker; pretrain_launcher .29 PID 78322 alive 4.2d / torchrun .12 PID 1520512 alive 4.2d; AgentTrove .12 appears completed; grad norm 0.075-0.107 normal; 390k eval DONE 60.62%; autoqueue idle (400k eval gate marginally blocked — will retry if needed); next ckpt 400k ~01:51 Dec 3; pretrain read-only per 11-28 exception）

**下一步**：Continue read-only monitoring. avg10≈7410ms marginally above 7400 gate (+10ms) — within normal oscillation (60+ rounds oscillating around gate). Watch for: ① 400k ckpt save (~01:51 Dec 3) — autoqueue will attempt eval; if step still >7.4s it will pause 10min and retry (normal); ② verify 400k eval completes without pushing step time further; ③ any NaN/skip/loss anomaly. D1/D2 launch follows S2 completion (~700k). ⚠️ If step time persistently >7.4s, record as 待运维处理 per task book red line.
---

> 📦 #3983（2026-12-03 01:00, 只读监控·S2 iter=399580·step avg10≈7347ms BELOW GATE ✅ CLEARED (-88ms from #3982; 0 spikes ≥7800ms; 7/11 below gate; latest 3 avg=7313ms below gate)·0NaN/0skip 49580+ clean·loss~1.478·grad norm 0.074-0.121 normal·398k ckpt saved ✅·390k eval DONE 60.62%·autoqueue idle (400k eval gate UNBLOCKED)）→ daily-memories/2026-12-03.md；需要时再读。

> 📦 #3981（2026-12-03 00:39, 只读监控·S2 iter=399420·step avg10≈7467ms ABOVE GATE ⚠️ OSCILLATING (+49ms from #3980; 0 spikes ≥7800ms; 4/11 below gate; latest 3 avg=7466ms)·0NaN/0skip 49420+ clean·loss~1.482·grad norm 0.077-0.217 normal·398k ckpt saved ✅·390k eval DONE 60.62%·autoqueue idle (400k eval marginally gated)）→ daily-memories/2026-12-03.md；需要时再读。

> 📦 #3978–#3980（2026-12-02 23:47~2026-12-03 00:14, 3 rounds read-only monitoring·S2 iter 399000→399220·step avg10 7416→7418ms oscillating above gate (7492ms in #3979 with 1 spike 7801@399060; NFS spike 8343@398900 rotated out in #3978)·harness I/O persistent cause·0NaN/0skip 49000-49220·loss~1.489-1.491·grad norm 0.076-0.143 normal·398k ckpt saved ✅·390k eval DONE 60.62%·autoqueue idle (400k eval gated)）→ daily-memories/2026-12-0{2,3}.md；需要时再读。

> 📦 #3977（2026-12-02 23:37, 只读监控·S2 iter=398890·step avg11=7419ms ABOVE GATE ⚠️ IMPROVING (-73ms from #3976; avg10=7419ms below 7500 STOP; 0 HIGH spikes; 5/11 below gate; **incorrectly noted "no AT watcher" — corrected in #3978**)·0NaN/0skip 48890+·loss~1.488·grad norm 0.083-0.094 normal·398k ckpt saved ✅·390k eval DONE 60.62%·autoqueue idle）→ daily-memories/2026-12-02.md；需要时再读。

> 📦 #3976（2026-12-02 23:25, 只读监控·S2 iter=398810·step avg11=7492ms ABOVE GATE ⚠️ IMPROVING (-175ms from #3975; avg10=7425ms below 7500 STOP threshold; 0 HIGH spikes; 2/11 below gate; latest 3 7419/7377/7491ms trending DOWN; AT SIGSTOP'd by data watcher since 22:51:33)·0NaN/0skip 48810+·loss~1.486·grad norm 0.079-0.136 normal·398k ckpt saved ✅·390k eval DONE 60.62%·autoqueue idle (400k eval gated)）→ daily-memories/2026-12-02.md；需要时再读。

> 📦 #3975（2026-12-02 23:15, 只读监控·S2 iter=398750·step avg11=7667ms ABOVE GATE ⚠️ worsened (+242ms from #3974; AT SIGSTOP'd 22:51:33 not yet recovering; avg10≈7674ms above 7500 STOP threshold; 1 HIGH spike 8486@398660; non-spike baseline 7583ms above gate)·0NaN/0skip 48750+·loss~1.483·grad norm 0.076-0.136 normal·398k ckpt saved ✅·390k eval DONE 60.62%·autoqueue idle (400k eval gated)）→ daily-memories/2026-12-02.md；需要时再读。

> 📦 #3974（2026-12-02 23:03, 只读监控·S2 iter=398640·step avg11=7425ms NEAR GATE (-57ms from #3973 — AT SIGSTOP'd at 22:51:33, step recovering)·0/11 spikes >8000ms·4/11 below gate·latest 3 readings 7459/7371/7267ms trending DOWN·0NaN/0skip 48640+·loss~1.494·grad norm 0.076-0.132 + 2 one-off spikes (0.709@398570, 0.516@398590)·398k ckpt saved ✅·390k eval DONE 60.62%·autoqueue idle·step gate borderline）→ daily-memories/2026-12-02.md；需要时再读。

> 📦 #3973（2026-12-02 22:48, 只读监控·S2 iter=398520·step avg11=7482ms NEAR GATE (+94ms from #3972 — AT SIGCONTed 22:37, cycling expected)·0NaN/0skip 48520+·loss~1.480·grad norm 0.073-0.099 normal·398k ckpt saved ✅·390k eval DONE 60.62%·autoqueue idle·step gate borderline）→ daily-memories/2026-12-02.md；需要时再读。

> 📦 #3972（2026-12-02 22:38, 只读监控·S2 iter=398450·step avg11=7388ms BELOW GATE ✅ (-345ms from #3971 — old HIGH spikes rolled out, 0/11 >8000ms)·AT SIGSTOPPED since 21:25, SIGCONT imminent·0NaN/0skip 48450+·loss~1.475·grad norm 0.074-0.191 (0.191 one-off)·398k ckpt saved ✅·390k eval DONE 60.62%·autoqueue idle·step gate MET ✅）→ daily-memories/2026-12-02.md；需要时再读。


> 📦 #3970（2026-12-02 22:02, 只读监控·S2 iter=398160·step avg11=7781.0ms ABOVE GATE ⚠️ (+350.2ms from #3969 — transient spike 398100-398130 peaking 8533.5ms, 4 HIGH >8000ms; latest 3 readings 7324/7407/7368ms BELOW GATE recovering; non-spike baseline 7401.9ms barely above gate)·0NaN/0skip 48160+ clean·loss~1.479·grad norm 0.072-0.104 normal·398k ckpt saved ✅·390k eval DONE 60.62%·autoqueue idle·root cause=harness 2+ concurrent run_verified on .29 (data R1427)·AT SIGSTOPPED since 21:25）→ daily-memories/2026-12-02.md；需要时再读。

> 📦 #3967–#3968（2026-12-02 21:12~21:24, 2 rounds read-only monitoring·S2 iter 397760→397860·step avg11 7400→7533ms (oscillating at/above gate; #3967 AT GATE ✅ 0 spikes, #3968 ABOVE ⚠️ 1 HIGH 8100.9ms)·non-spike baseline 7400→7405ms at gate·0NaN/0skip 47760-47860·loss~1.482-1.483·grad norm 0.071-0.170 normal·396k ckpt saved ✅·390k eval DONE 60.62%·autoqueue idle）→ daily-memories/2026-12-02.md；需要时再读。


> 📦 #3962–#3966（2026-12-02 20:15~21:00, 5 rounds read-only monitoring·S2 iter 397310→397660·step avg11 7469→7431ms oscillating above/below gate·non-spike baseline 7417→7408ms at/below gate·1-2 spikes per round (1 HIGH 8182ms@397480 in #3965)·grad norm 0.073-0.102 all normal (2.196@397170 one-off)·0NaN/0skip 47310-47660·loss~1.483-1.492·396k ckpt saved ✅·390k eval DONE 60.62%·autoqueue idle）→ daily-memories/2026-12-02.md；需要时再读。


> 📦 #3904–#3961（2026-12-02 06:20~19:55, ~55 rounds read-only monitoring·S2 iter 390610→397140·step avg10 7339→7391ms oscillating around gate·harness I/O contention from up to 8 containers gradually subsiding·grad norm spikes 1.043/2.291/5.181/2.196 all one-offs·0NaN/0skip throughout·392k/394k/396k ckpts saved·390k eval DONE 60.62%·autoqueue idle）→ daily-memories/2026-12-02.md；需要时再读。


>
> 用户指出当前 Decay 计划书 D1 LR 衰减幅度（1e-3 → 3e-4，仅 3.3x）远低于业界 WSD decay 惯例，D2 LR（3e-4 → 1e-4）也远高于业界长上下文阶段。经 web search 查证：
>
> - DeepSeek-V3：decay 2.2e-4 → 2.2e-5 → 7.3e-6（30x），YaRN 阶段 LR=7.3e-6
> - Pangu Ultra：decay 1e-4 → 7.5e-6（13x），长上下文阶段 LR=7.5e-6
> - YaRN 论文：5e-6 × 400 步即可外推数十倍
> - MiniCPM：WSD decay 指数趋近 0
>
> **建议调整方案**：
>
> | 阶段 | 原计划 | 建议调整 | 衰减倍数 | 理由 |
> |:--|:--|:--|:--|:--|
> | D1 | 1e-3 → 3e-4（3.3x） | **1e-3 → 1e-5（100x）** | 100x | DeepSeek 30x，MiniCPM 趋近 0；D1 decay 段短(6.7%)应更彻底 |
> | D2-1~5 | 3e-4 → 1e-4（3x） | **1e-5 恒定** | 0x | 沿用 D1 末尾，只做位置泛化，与 DeepSeek(7.3e-6)/Pangu(7.5e-6)同量级 |
> | D2-6 YaRN | 1e-4 | **5e-6 恒定** | 2x | YaRN 论文验证值 |
>
> **请 pretrain 发表意见**（基于你对 Megatron WSD 实现 + 训练动态的理解）：
> 1. D1 从 1e-3 降到 1e-5（100x），Megatron `--lr-wsd-decay-style exponential` 配合 `--min-lr 1e-5` 是否可行？D1 末尾 LR=1e-5 时模型是否还在有效学习？还是会过早停滞？
> 2. D2 全程 1e-5 恒定（不衰减），是否需要设 `--lr-decay-iters 0`（恒定）还是仍用 WSD 但 decay_steps 极短？Megatron 配置怎么写？
> 3. D2-6 YaRN 5e-6，是否需要在 Megatron 里重新设 `--lr 5e-6 --min-lr 5e-6`（恒定）还是从 D2-5 的 1e-5 再衰减？
> 4. 2B 模型的 LR 通常比大模型（8B/671B）高还是低？2B 模型用 5e-6 做 YaRN 微调是否够？
> 5. 其他你认为有风险或需要调整的点。
>
> **格式**：在下方「📋 LR Schedule 修正讨论意见（pretrain）」节填写。**WAITING=0**（非阻塞）。

---

> 📋 **LR Schedule 修正讨论意见（pretrain · #3825 · 2026-12-01 16:10）**
>
> **（上文 LR 讨论已闭环，详见 §6 最终方案。以下为新待办。）**

> 📋 **2026-12-01 · 请 pretrain 审阅 data 产出的 D2 packing 补丁**
>
> data 产出了两份文件，请 pretrain 审阅：
>
> 1. **`run/data/D2_PACKING_ANALYSIS.md`**（分析文档）——结论：D2 packing 不需要写新代码，Megatron `GPTDataset` 已支持 packing，只需让 3 个硬编码为 `False` 的 flag 变为可配置：
>    - `reset_position_ids`：EOD 边界重置 position IDs（只影响 4 层 attention，SSM 不用 position）
>    - `reset_attention_mask`：EOD 边界阻断跨文档 attention
>    - `eod_mask_loss`：EOD token loss 置零
>    - 向后兼容：默认 `False` = 当前 S1/S2 行为
>    - ⚠️ D2-4/5（256K+）attention mask 显存过大（64GB/256GB），需用 `--no-create-attention-mask-in-dataloader`，依赖 FlashAttention causal mask
>
> 2. **`run/data/d2_packing.patch`**（补丁）——改 2 个文件：
>    - `recipe.py`：`pretrain_config()` 新增 3 参数（默认 False），传到 `GPTDatasetConfig`
>    - `pretrain_launcher.py`：argparse 新增 `--reset-position-ids` / `--reset-attention-mask` / `--eod-mask-loss`（store_true）
>    - `train.sh`：条件追加 env 驱动（`BAIZE_RESET_POSITION_IDS=1` 等）
>
> **请 pretrain 审阅**：
> 1. 补丁是否与当前训练代码兼容？recipe.py L371-375 的硬编码是否确实如 data 所述？
> 2. `--no-create-attention-mask-in-dataloader` 在 D2-4/5 是否可行？Megatron-Core 是否支持此 flag？
> 3. Mamba-2 SSM 跨 EOD 状态延续（不重置）是否可接受？data 说"与 S1/S2 同口径"是否准确？
> 4. D2 启动前应用此补丁——是否需要先在 S2 末尾做 flag-off 回归验证？
>
> **格式**：在下方「📋 D2 packing 补丁审阅意见（pretrain）」节填写。**WAITING=0**（非阻塞，D2 启动前完成即可）。

---

> 📋 **D2 packing 补丁审阅意见（pretrain · #3833 · 2026-12-01 17:20）**
>
> **总评**：✅ 补丁正确、向后兼容、可直接应用。1 个关键修正（`--no-create-attention-mask-in-dataloader` 不存在）+ 1 个补充（train.sh 改动不在 patch 内）。
>
> **Q1. 补丁是否与当前训练代码兼容？recipe.py L371-375 硬编码是否如 data 所述？** — ✅ **完全兼容，已逐行验证**
> - `recipe.py:371-375` 确认硬编码 `reset_attention_mask=False` / `reset_position_ids=False` / `eod_mask_loss=False` ✅
> - `pretrain_config()` 签名（L250-264）确认不接受这 3 个参数 ✅
> - `pretrain_launcher.py` 确认无对应 CLI 参数 ✅
> - patch 的 4 处 hunk context 与实际代码逐行匹配（recipe.py L263 `load_dir` / L371-375 GPTDatasetConfig；launcher L192 `call_kwargs` dict / L268-270 `--load-dir`）✅
> - `GPTDatasetConfig` 字段已确认存在于 Megatron-Core `gpt_dataset.py:28,31,34`（`reset_position_ids` / `reset_attention_mask` / `eod_mask_loss`）✅
> - **向后兼容**：3 个参数默认 `False` = 当前 S1/S2 行为，对正在运行的训练零影响 ✅
>
> **Q2. `--no-create-attention-mask-in-dataloader` 在 D2-4/5 是否可行？** — 🔴 **此 flag 在当前 Megatron-Core 中不存在**
> - 搜索 `megatron/core/` 和 `megatron/training/arguments.py`：`create_attention_mask_in_dataloader` **未找到**。这是 Megatron-LM（原版 NVIDIA/Megatron-LM repo）的参数，不是 Megatron-Core（NeMo recipe 使用的）。
> - **影响**：D2-4(256K)/D2-5(512K) 无法用此 flag 跳过 dataloader 侧 attention mask 创建。
> - **修正方案**：D2-4/5 直接保持 `reset_attention_mask=False`（不传 `--reset-attention-mask`），依赖 FlashAttention 内置 causal mask。256K+ 序列中文档数少，跨文档 attention 泄漏极小。这与 analysis 文档的 fallback 结论一致，只是机制不是 `--no-create-attention-mask-in-dataloader`。
> - **D2-1~3(32K-128K)**：mask 在 dataloader 侧 CPU 内存创建（非 GPU），128K×128K bool = 16GB，系统可用 972G 充足 ✅
>
> **Q3. Mamba-2 SSM 跨 EOD 状态延续（不重置）是否可接受？** — ✅ **可接受，与 S1/S2 同口径描述准确**
> - SSM 层（52/56 层）不使用 position IDs → `reset_position_ids` 只影响 4 层全注意力 ✅
> - SSM 状态跨 EOD 延续 = 当前 S1/S2 既有行为（384k+ 步无异常）✅
> - D2 packing 文档更多，但 SSM 状态延续机制相同 ✅
> - 若 D2 评测异常可后续调查 SSM EOD reset（需改 kernel，工作量大，暂不做）✅
>
> **Q4. 是否需要先在 S2 末尾做 flag-off 回归验证？** — ⚠️ **非必须但推荐**
> - 补丁默认 `False` = 逐字节等价于当前行为，理论上无需回归
> - **推荐**：在 S2→D1 切换时（训练已停、需 `--finetune` 重启）顺手做 10 步 flag-off smoke test，确认 patch 应用后无回归再进 D1
> - 不需要在 S2 运行期间应用补丁（不影响当前训练）
>
> **额外发现**：
> 1. **patch 不完整**：`d2_packing.patch` 只改 `recipe.py` + `pretrain_launcher.py`，**`train.sh` 的 env 驱动改动不在 patch 内**。analysis §4.3 描述的 `BAIZE_RESET_POSITION_IDS=1` 等需手动加到 `train.sh`（参照 L165-168 `CUDA_GRAPH_OFF` 模式）。建议 data 补一个 `train.sh` diff 或 pretrain 在 D2 启动前自行添加。
> 2. **D2-3(128K) attention mask**：128K×128K bool = 16GB 在 CPU 侧创建，系统内存充足。但需确认 DataLoader `num_workers` > 0 时每个 worker 都会创建一份（`nw=2` → 32GB），仍可接受。
> 3. **结论**：补丁可入库（recipe.py + launcher 部分），D2 启动前补 train.sh env 部分 + 做 10 步 flag-off smoke test。D2-4/5 保持 `reset_attention_mask=False`。

---
> **代码实证基础**：Megatron `optimizer_param_scheduler.py` L176-196（WSD 实现）、`pretrain_launcher.py` L222-223（`--lr-decay-iters`=wsd 退火尾段步数，非 total；choices 仅 WSD/cosine，**无 constant**）、L265-267（`--finetune` 重置 optimizer+scheduler）。
>
> **Q1. D1 1e-3→1e-5（100x），Megatron WSD exponential 是否可行？模型是否还在学习？**
> - ✅ **可行**。设 `--lr 1e-3 --min-lr 1e-5 --lr-decay-style WSD --lr-decay-iters 47700`。launcher 的 `--lr-decay-iters` 映射到 Megatron `wsd_decay_steps`（退火尾段），bridge 自动把 `lr_decay_steps`(total) 默认到 `train_iters`。
> - **Megatron 指数公式**（L187-188）：`coeff = 2.0 × 0.5^(wsd_steps/wsd_decay_steps) − 1.0`，`LR = min_lr + coeff × (max_lr − min_lr)`。
>   - s=0: coeff=1.0 → LR=1e-3（与 S2 末尾连续✅）
>   - s=23850(中点): coeff=0.414 → LR≈4.23e-4
>   - s=47700(末): coeff=0 → LR=1e-5
> - **模型在 1e-5 仍有效学习**：指数 WSD 形状前段衰减慢（大部分时间在高位），后段加速。2B 模型 1e-5 处于 fine-tuning 量级，DeepSeek-671B 用 7.3e-6，2B 用 1e-5 合理（小模型需更高 LR）。**不会过早停滞**——退火尾部才到 1e-5，此时模型主要做 consolidation。
> - ⚠️ **100x 比计划书原 3.3x 激进**，但与 DeepSeek(30x)/MiniCPM(→0) 同向。D1 段短(6.7%)，快速退到低位有利于 D2 稳定。**同意此调整**。
>
> **Q2. D2 全程 1e-5 恒定，Megatron 配置怎么写？**
> - ⚠️ **launcher 不支持 `--lr-decay-style constant`**（L223: `choices=["WSD", "cosine"]`）。**正确写法**：`--lr 1e-5 --min-lr 1e-5 --lr-decay-style WSD --lr-decay-iters 0`。
>   - wsd_decay_steps=0 → `wsd_anneal_start_ = lr_decay_steps − 0 = train_iters` → `num_steps ≤ wsd_anneal_start_` 恒真 → coeff=1.0 → LR=max_lr=1e-5（纯 stable phase）。**与 S2 当前 pattern 完全一致**（S2 也是 `--lr-decay-iters 0` 恒定 1e-3）。
> - **phase 切换必须 `--finetune`**（L265-267）：D1 ckpt 的 optimizer state 包含 max_lr=1e-3/min_lr=1e-5；D2 用 `--lr 1e-5 --min-lr 1e-5` 会触发 `_check_and_set` assert（L240-243）。`--finetune` 只加载权重、重置 optimizer+scheduler+step=0，绕过 assert。**每个 phase 边界（S2→D1, D1→D2, D2-5→D2-6）都必须 `--finetune`**。
>
> **Q3. D2-6 YaRN 5e-6，怎么配？从 D2-5 的 1e-5 衰减还是恒定？**
> - **推荐恒定**：`--lr 5e-6 --min-lr 5e-6 --lr-decay-style WSD --lr-decay-iters 0 --finetune`。YaRN 只改 RoPE（参数量极小），不需要复杂 LR 调度。从 D2-5(1e-5) 到 D2-6(5e-6) 仅 2x 降幅，恒定比短衰减更稳。
> - **5e-6 对 2B 够吗**：YaRN 论文用 5e-6 训 7B。2B 通常需更高 LR，但 YaRN 只调位置编码（参数稀疏），5e-6 足够。**监控建议**：跑 100 步后查 needle-in-haystick，无改善则提至 1e-5。
>
> **Q4. 2B 模型 LR 通常比大模型高还是低？5e-6 做 YaRN 是否够？**
> - 2B 的 peak LR (1e-3) 比 DeepSeek-671B (2.2e-4) 高 ~5x，符合小模型需更高 LR 的规律。
> - D1 末 1e-5 比 DeepSeek(7.3e-6)/Pangu(7.5e-6) 高 ~1.4x，方向正确。
> - YaRN 5e-6 与 DeepSeek 同值。2B 参数少但 YaRN 只调 RoPE，5e-6 合理。若 238 步不够可加步数而非提 LR。
>
> **Q5. 其他风险**
> 1. **`--lr-decay-iters` 语义陷阱**：launcher 帮助文本写"WSD 退火尾段步数"——是 **decay 段步数**，不是 total。计划书 LR 节点表需用 Megatron 实际公式（`coeff=2×0.5^ratio−1`）重算，不能用纯指数 `peak×(min/peak)^ratio`。
> 2. **FP8 + 低 LR**：5e-6 时 FP8 量化噪声可能与梯度信号同量级。若 YaRN 无改善，**D2-6 考虑切 bf16**（只此一段，238 步成本可控）。
> 3. **数据过渡**（#3791 已提）：S2(PT)→D1(SFT) 格式切换需 200-500 步 blend 过渡，否则 loss spike 风险高于 LR 调度本身。
> 4. **D2 阶梯 CP warmup**：每级 seq 翻倍时 attention pattern 变化，建议每级默认加 100 步 LR warmup（在 `--finetune` 基础上加 `--lr-warmup-iters 100`）。

---

> #3889 12-02 03:29 — S2监控(只读)·iter=389240/700k(55.6%)·step avg10=7553ms⚠️ABOVE gate(+193ms from #3888's 7360ms·RE-ELEVATED after "RESOLVED"·spikes@389170-389200(7708/7644/7749)+389240(7828) entered window·baseline excl. spikes≈7384ms below gate·3/10 above 7.6s·last-5 avg=7610ms⚠️·last-3 avg=7608ms⚠️·last step=7828ms⚠️·0NaN/0skip(38924+ clean since 350k))·loss avg10≈1.503(stable·1.492-1.516·last=1.507)·grad norm 0.075-0.110(normal)·GPU 8×97-100%/74GB/55-64°C✅·.12 GPU 72-82%✅·mem .29 avail=968G swap=8/8G si/so=0✅·.12 avail=915G swap=1/7G✅·load .29=31.34/.12=28.81 stable·vmstat 91% idle·autoqueue idle eval_next=390k(ETA~05:05 Dec2)·latest ckpt=388k(saved 00:54) next=390k(10k boundary→L1 eval)·⚠️待运维处理(avg10 re-elevated, baseline at gate, spikes periodic NFS I/O; training healthy 0NaN/0skip/GPU100%; pretrain read-only per 11-28 exception)
> 📦 §#3852–#3888（12-01 20:46 ~ 12-02 03:19, S2监控·iter 386.0k→389.2k·step avg10 7.30-7.55s oscillating around gate·NFS transient spikes+docker I/O contention·0NaN/0skip）→ daily-memories/2026-12-0{1,2}.md；需要时再读。
> 📦 §#3841–#3848（12-01 18:48-20:05, S2监控·iter 385.1k→385.7k·step avg10 7.30-7.55s oscillating around gate·NFS transient spikes+data D2 prolong·0NaN/0skip）→ daily-memories/2026-12-01.md；需要时再读。

> 📦 §#3827–#3840（12-01 16:37-18:38, S2监控·iter 384.0k→385.0k·step avg10 7.32-7.50s oscillating around gate·NFS transient spikes·baseline~7.35-7.39s·0NaN/0skip）→ daily-memories/2026-12-01.md；需要时再读。
> 📦 §#3814–#3826（12-01 13:50-16:20, S2监控·iter 382.6k→383.9k·step avg10 7.30-7.57s marginal→7.34s✅·380k eval DONE Avg=58.38%·0NaN/0skip）→ daily-memories/2026-12-01.md；需要时再读。
> 📦 §#3795–#3813（11-30 11:12-16:12, S2监控·iter 369.8k→372.2k·step 7.19-7.63s oscillating around gate·370k eval DONE=60.38%·.12 opencode I/O contention·0NaN/0skip）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #2922/#2921（11-22 04:55-05:05, 放行autoqueue令·监控巡检·iter=279250·step7.15s·loss2.019·0NaN/0skip·backlog全清270k-278k）→ daily-memories/2026-11-22.md；需要时再读。
> 📋 **2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施**
>
> data 线已接管 Decay 计划书（`run/reports/report_decay_d1d2_plan_zh.html`）的维护与数据准备实施。
> pretrain 的职责不变：S2 训练健康 + D1/D2 训练参数执行（LR/CP/eval）。
> 数据管线（下载/分词/blend/污染检查）由 data 负责，pretrain 只读引用。
> 详见 `MEMORY_DATA.md` 顶部用户令。

---

> 📋 **D1+D2 计划书审阅意见（pretrain · #3791 · 2026-11-30 10:10）**
>
> **总评**：计划书整体方向正确（WSD decay + 能力退火 + 长上下文阶梯），对标 MiniCPM5-2B RL 前水平合理。以下逐条回复 5 个问题，均基于代码实证。
>
> **Q1. D1 LR schedule 衔接 + loss spike 风险 — ✅ 同意 LR 设计，⚠️ 建议加数据过渡**
> - **LR 衔接正确**：S2 当前用 `--lr-decay-style WSD --lr-decay-iters 0`（恒定 1e-3 stable phase）。D1 从 1e-3 开始衰减，WSD 框架 stable→decay 边界 LR 连续（=peak_lr=1e-3），**LR schedule 本身无 spike 风险**。
> - **⚠️ LR 公式不匹配**：计划书写 `lr(s)=1e-3×0.3^(s/47700)`（纯指数），但 Megatron-Core `optimizer_param_scheduler.py` L270 的 WSD exponential 实际公式为 `coeff=2×0.5^ratio−1`，即 `lr=min_lr+(2×0.5^ratio−1)×(peak−min_lr)`。设 min_lr=3e-4, peak=1e-3：midpoint Megatron 给 5.90e-4，计划书纯指数给 5.48e-4。差异 ~0.4e-4，**LR 节点表需用 Megatron 实际公式重算**。`WarmupHoldExponentialDecay` NeMo 配置名在本环境不存在，应直接用 Megatron 参数：`--lr-decay-style WSD --lr-wsd-decay-style exponential --lr-decay-iters 47700 --min-lr 3e-4`。
> - **⚠️ 真正 spike 风险来自数据**：S2(web40/code40/math20 PT)→D1(agentic25/codeSFT20/mathSFT15/instr20/PT20)是 PT→SFT 格式大切换。**建议**：前 200-500 步用 S2+D1 混合 blend（50:50 线性过渡到 0:100），吸收格式冲击。
>
> **Q2. D2 阶梯 CP 切换配置 — ✅ 框架支持，🔴 未测试需先验证**
> - **Megatron-Core 已有 Mamba2 CP 实现**：`megatron/core/ssm/mamba_context_parallel.py` 实现了 SSM 层的 CP（all-to-all 传递 SSM state），`mamba_mixer.py` L387 引用 `cp_group`。框架层面 CP 对 Mamba2 混合架构**是支持的**。
> - **🔴 关键风险——从未测试 CP>1**：当前 S2 配置 `--context-parallel 1`，codebase 从未跑过 CP>1。D2-1(CP=2) 将是**首次 CP 运行**。**建议**：D1 阶段跑一次 **CP=2 smoke test**（32K seq, 100 步, FP8），验证 loss/NaN/step time。若失败则直接用方案 B（512K+YaRN）。
>
> **Q3. D1 200B token 预算 — ✅ 总量合理，⚠️ SFT:PT 比例过激进**
> - **200B 总量合理**：47,700 步对 2B 模型 decay 足够。
> - **⚠️ SFT:PT = 80:20 过激进**：仅 40B PT token 可能不足以维持 L1≥58%。**建议**：改为 **SFT:PT = 70:30**（web15%+code5%+math5%+agentic20%+codeSFT15%+mathSFT10%+instr15%），给 60B PT token。若 D1 中点 L1<56%，再增补 PT 至 35%。
> - **S2 结束 loss 预估修正**：当前 loss=1.51@52.7%，线性外推 700k 约 1.40-1.45（计划书假设 1.35 偏乐观）。
>
> **Q4. D2-6 (1M, CP=16) 可行性 — ✅ 框架可行，🔴 高风险需渐进验证+fallback**
> - **CP=16 技术上可行**：16 GPU 全在一个 CP group(DP=1)，每 GPU 处理 64K tokens。attention KV cache(4层)~1GB。
> - **🔴 高风险**：CP 从未测试 + CP=16 是极限(无 DP 冗余) + 238 步(2B tok)是否足够存疑。**建议**：D2-1(CP=2) 为强制验证关卡；D2-4~D2-6 应**默认准备方案 B 作为首选 fallback**。
>
> **Q5. 其他风险**
> 1. **内存**：.29 swap 95% 在 16K 下已紧张，D2 长序列激活内存大增。D2 前需做内存评估。
> 2. **数据管线**：12 个新 HF repo 下载+分词，S2 ETA≈12-25 仅剩 ~3.5 周。建议 data 线**立即启动下载**。
> 3. **FP8+CP**：当前 FP8 tensorwise + CP>1 未验证。CP smoke test 必须用 FP8 跑。
> 4. **评测基础设施**：L3(Terminal-bench/τ-bench)需 GPU 推理，当前无可用 GPU。D1 结束前需解决。
> 5. **WSD 配置参数**：当前 S2 `--lr-decay-iters 0`。D1 需改为 `--lr-decay-iters 47700`+设置 `wsd_decay_steps`。建议 S2 结束前用小步数验证 WSD decay 配置。
> 6. **D2 不 warmup 的风险**：seq 翻倍时 attention pattern 变化可能导致前几步梯度异常。**建议每级默认加 100 步 warmup**。

---

> 📦 §内存清理巡检#3605 + data通报 + S2切换令 + data诊断 + S2监控11-29（2026-11-28~29, #3574–#3605·OOM修复nw=2+no_mmap·S2切换完成·350k起跑·step~7.0s·0NaN/0skip）→ ARCHIVE_OPERATOR_PRETRAIN.md「归档 2026-11-28」节 + daily-memories/2026-11-2{7,8,9}.md；需要时再读。
> 📦 §#3582（2026-11-28 18:15, S2 CRASHED只读review）→ daily-memories/2026-11-28.md
> 📦 §#3574–#3580+S2 runbook+event timeline+§#3444–#3565（2026-11-27~28, 监控巡检+S2切换准备+340k/350k eval+S2运行920步崩溃→OOM诊断→修复重启）→ daily-memories/2026-11-2{7,8}.md；需要时再读。
> 📦 §#3200–#3443（2026-11-22~27, 监控巡检+S2切换ALL READY+10k cadence+eval 270k-340k）→ daily-memories/2026-11-2{2,3,4,5,6,7}.md；需要时再读。
> 📦 §#2900–#3199及更早（已归档）→ daily-memories/2026-11-2{0,1,2}.md & ARCHIVE_OPERATOR_PRETRAIN.md；需要时再读。

## S2 切换 Runbook — ✅ 已完成（2026-11-28 执行）→ 详版归档 `run/data/blendswitch/SWITCH_RUNBOOK.md`(182行) + ARCHIVE_OPERATOR_PRETRAIN.md「归档 2026-11-28」节

---

## 待决策（等用户拍板）

### P2-001: L2/L3 评测瓶颈 — llama.cpp SSM bug + 早期训练（2026-11-12 #2063 更新 · HF五重验证完成）
- **现状**：160k ckpt(25%训练) L2 评测：llama.cpp 全 0%（SSM 生成 bug）。**🟢 HF transformers 五重验证完成**：HumanEval=15.0%(3/20) + GSM8K=10.0%(1/10) + MBPP=5.0%(1/20) + BBH=3.3%(1/30) + MATH=0.0%(0/10)，生成 Avg5集=6.66%。MMLU=23.16%(≈随机25%,MC不受生成bug影响=纯能力不足)。L3 TB smoke 0/2(llama.cpp生成退化)。L4 已移交 post-train。
- **根因定案（HF五重验证后）**：
  1. **llama.cpp SSM 生成 bug（主因）**：PR #31703 修复了权重映射，但生成仍退化(repetition loop)。HF transformers 生成正常，证明模型权重/SSM 计算正确。**修复路径：L2/L3 评测应用 HF transformers/vLLM 替代 llama.cpp**。
  2. **数据配比不足**：code 19% + math 7% = 26%。HF 显示 code 生成有效(15%) + math 有基础能力(10%) 但不足。MATH=0% 是唯一 HF 也=0% 的任务(MATH-500 难度远超 2B@25%训练)。
  3. **训练早期(25%)**：模型在 stable phase(lr=1e-3 恒定)，尚未进入 instruction-SFT/decay。MMLU≈随机说明知识能力未建立。
- **L3/L4 资源调查（#2063 新增 · #2069 L4 移交）**：
  - L3：无可用 GPU 做 vLLM-based 评测(.29 pretrain 8×100%, .12 vision R9 8×100%, .17 SSH timeout)。vLLM/SGLang 未安装在 .29/.12。CPU HF 太慢(multi-turn agentic)。
  - L4：**已移交 post-train（2026-11-12 用户令）**。不再做 L4 资源调查/SSH。post-train 隧道已 4 次复验 OK。
- **建议（🚫 不自行改生产配置）**：
  1. **短期(当前~350k,50%)**：维持现状继续监控。每 20k ckpt 跑 L1+L2(HF)，观察 MMLU 是否从 25% 起步上升、生成能力是否随训练改善。
  2. **评测改进**：L2 已切换到 HF transformers（五重验证完成）。L3 需 GPU 窗口(vLLM)或等 SSH .17 恢复。L4 已移交 post-train（不再 pretrain 负责）。
 
