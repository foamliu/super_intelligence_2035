WAITING: 0

> 📋 **2026-12-01 用户令 · LR Schedule 修正讨论（请 pretrain 发表意见）**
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

> #3825 12-01 16:10 — S2监控(只读)+LR Schedule意见·iter≈384k·step 7.33-7.42s✅(healthy)·GPU 8×100%~980TFLOP/s·0NaN/0skip·380k eval DONE Avg=58.38%·autoqueue idle eval_next=390k·390k ckpt not yet saved(latest=382k)·LR Schedule意见已填写
> 📦 §#3814–#3824（12-01 13:50-15:43, S2监控·iter 382.6k→383.6k·step avg10 7.30-7.57s marginal·380k eval DONE Avg=58.38%·0NaN/0skip）→ daily-memories/2026-12-01.md；需要时再读。
> 📦 #3813（11-30 16:12, S2监控·iter=372207 step avg10=7.405s⚠️NEARLY AT GATE(improving -0.165s)·avg20=7.414s⚠️·loss=1.472·0NaN/0skip·.12 opencode PID2957103 alive~6h·step trend RECOVERING）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #2922/#2921（11-22 04:55-05:05, 放行autoqueue令·监控巡检·iter=279250·step7.15s·loss2.019·0NaN/0skip·backlog全清270k-278k）→ daily-memories/2026-11-22.md；需要时再读。
> 📋 **2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施**
>
> data 线已接管 Decay 计划书（`run/reports/report_decay_d1d2_plan_zh.html`）的维护与数据准备实施。
> pretrain 的职责不变：S2 训练健康 + D1/D2 训练参数执行（LR/CP/eval）。
> 数据管线（下载/分词/blend/污染检查）由 data 负责，pretrain 只读引用。
> 详见 `MEMORY_DATA.md` 顶部用户令。

> 📦 #3812（11-30 16:02, S2监控·iter=372090 step avg10=7.57s ABOVE GATE❌(stable·sustained~45min)·avg20=7.52s ABOVE GATE❌(improving -0.14s)·loss=1.487·0NaN/0skip·⚠️待运维处理(.12 opencode PID 2957103 ~5.9h·load=46.7·NFS I/O争用)）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3811（11-30 15:41, S2监控·iter=371930 step avg10=7.57s ABOVE GATE❌(improved -0.06s from #3810·sustained~50min·no spikes>8s in avg10)·avg20=7.66s ABOVE GATE❌(worsened +0.10s)·loss=1.493·0NaN/0skip·⚠️待运维处理(.12 opencode PID 2957103 ~5.8h·NFS I/O争用)）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3810（11-30 15:17, S2监控·iter=371740 step avg10=7.63s ABOVE GATE❌(degraded +0.24s from #3809·sustained~22min·1 spike>8s first non-eval)·avg20=7.56s ABOVE GATE❌·loss=1.481·0NaN/0skip·⚠️待运维处理(.12 opencode+download可能I/O争用)）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3809（11-30 14:55, S2监控·iter=371550 step avg10=7.39s BELOW GATE✅·avg20=7.41s MARGINAL·no spikes>8s·loss=1.490·0NaN/0skip）→ daily-memories/2026-11-30.md；需要时再读。

> 📦 #3808（11-30 14:37, S2监控·iter=371420 step avg10=7.40s AT GATE(7.396s·technically≤7.4)·avg20=7.41s MARGINAL(IMPROVING from #3807=7.44s)·no spikes>8s·loss=1.483·0NaN/0skip）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3807（11-30 14:25, S2监控·iter=371300 step avg10=7.32s BELOW GATE(RECOVERED)·avg20=7.44s MARGINAL(2 eval spikes in window)·w/o spikes=7.36s✅·370k eval DONE=60.38%(↑2.38pp)·loss=1.484·0NaN/0skip）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3806（11-30 14:07, S2监控·iter=371170 step avg10=7.49s ABOVE GATE(2 eval spikes)·w/o spikes avg18=7.38s BELOW GATE·370k L1 eval DONE=60.38%(↑2.38pp)·loss=1.491·0NaN/0skip）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3805（11-30 13:45, S2监控·iter=370990 step avg10=7.33s BELOW GATE·avg20=7.33s BELOW GATE·370k eval RUNNING(55min)·loss=1.493·0NaN/0skip）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3804（11-30 13:27, S2监控·iter=370850 step avg10=7.34s BELOW GATE(improving)·avg20=7.37s BELOW GATE(recovered·BOTH below gate)·370k eval RUNNING(37min·ETA~14:05)·loss=1.490·0NaN/0skip）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3803（11-30 13:16, S2监控·iter=370760 step avg10=7.39s BELOW GATE(recovered)·avg20=7.42s ABOVE GATE(marginal)·370k eval RUNNING(27min)·loss=1.493·0NaN/0skip）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3802（11-30 13:00, S2监控·iter=370630 step avg10=7.43s ABOVE GATE(marginal)·avg20=7.37s BELOW GATE·370k eval RUNNING·loss=1.498·0NaN/0skip）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3801（11-30 12:46, S2监控·iter=370500 step avg10=7.25s BELOW GATE·STEP RECOVERED·370k eval pending autoqueue·loss=1.498·0NaN/0skip）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3800（11-30 12:32, S2监控·iter=370400 step avg10=7.44s ABOVE GATE·EVAL PAUSED·killed 370k eval at 12:28·autoqueue paused 10min·loss=1.491·0NaN/0skip）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3799（11-30 12:12, S2监控·iter=370230 step avg10=7.41s AT GATE·avg20=7.37s BELOW GATE·loss=1.496·0NaN/0skip·370k L1 eval RUNNING(24min)）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3798（11-30 12:02, S2监控·iter=370140 step avg10=7.25s BELOW GATE·avg20=7.23s BELOW GATE·loss=1.493·0NaN/0skip·370k ckpt saved·370k L1 eval RUNNING(15min)）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3797（11-30 11:50, S2监控·iter=370065 step avg10=7.33s BELOW GATE·avg20=7.32s BELOW GATE·loss=1.489·0NaN/0skip·throughput~565K·370k ckpt saved·370k L1 eval RUNNING）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3796（11-30 11:38, S2监控·iter=369972 step avg10=7.43s ABOVE GATE·avg20=7.34s BELOW GATE·loss=1.483·0NaN/0skip·throughput~565K·370k ckpt imminent）→ daily-memories/2026-11-30.md；需要时再读。
> 📦 #3795（11-30 11:12, S2监控·iter=369756 step avg10=7.19s BELOW GATE·avg20=7.28s BELOW GATE·loss=1.498·0NaN/0skip·throughput~583K·oscillation RESOLVING premature）→ daily-memories/2026-11-30.md；需要时再读。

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

> 📦 #3789（11-30 09:28, S2监控·iter=368920 step avg10=7.49s ABOVE GATE(new spike 8269ms@368910)·avg20=7.44s ABOVE GATE(improving)·loss=1.506·0NaN/0skip）→ daily-memories/2026-11-30.md；需要时再读。
> 🔴 **内存清理巡检 · 2026-11-28 23:0x · #3605 · 用户令（19:0x 查两机内存+清理）**
>
> **OOM 定性（18:09 崩溃）**：dmesg/journalctl 无记录（权限受限或已轮转）；依 MEMORY #3582 既有定论：根因=fork-COW RSS 累积（nw=8×mmap→swap 耗尽→内核 OOM-kill rank13 DataLoader worker pid 3983423，SIGKILL `is killed by signal: Killed`）；修复=nw=2+no_mmap（commit c423bcb9cc 19:59）。当前 S2 以 nw=2 稳定运行（iter=351310 step~7.0s loss~1.498 0NaN 0skip）。
>
> **两机内存全景（清理前 → 清理后）**：
> | 节点 | RAM used | RAM avail | Swap used/total | AnonPages | si/so |
> |:--|--:|--:|:--|--:|:--|
> | .29 前 | 787G | 1085G | 7.8/8G (97.6%) | 790G | 0/0 ✅ |
> | .29 后 | 791G | 1081G | 7.8/8G (97.6%) | 794G | 0/0 ✅ |
> | .12 前 | 822G | 1045G | 1.6/8G (19.3%) | 793G | 0/0 ✅ |
> | .12 后 | 827G | 1040G | 1.6/8G (19.3%) | 798G | 0/0 ✅ |
> RAM 波动±4G 属训练 DataLoader RSS 自然增长，非清理影响。
>
> **Top RSS（两机一致）**：16×pt_data_worker（72-76GB each）+ 8×python（21GB each）= S2 训练进程，全活跃不可清。无 stale eval/torchrun 进程。
>
> **清理清单**：
> 1. `.12 /tmp/test_lang_mcore_hf`（8.3G · Aug 26 · pretrain HF 转换测试 · 3 月前 · 判无主：无进程引用）→ **已删** · 释放 8.3G 磁盘
> 2. `.29 /tmp/baize_s2_pure_launch.log`（4.7KB · 18:09 崩溃 S2 启动日志 · 本线自产）→ **已删**
> 3. `.29 /tmp/baize_s2_restart.log`（4.4KB · 19:22 重启日志 · 本线自产）→ **已删**
> 4. `.29 /tmp/baize_llm_launcher_help.txt`（8KB · launcher 帮助输出 · 本线自产）→ **已删**
>
> **未清（合规跳过）**：.29 `/tmp/phantomjs`(5.1G harness线)·`/tmp/gw_proxy_debug.log`(1.8G 系统活跃写入)·`/tmp/dsh_sse_forwarded.log`(685M 系统日志)·`/tmp/torchinductor_*`(663M 无法确认本线)·`/tmp/{matplotlib,blender_ui,django_*,astropy_*,sympy}`(harness SWE-bench 产物)·.12 `/tmp/lmms_eval_*`(19G 疑似 vision)·`/tmp/arm*_protb_feats`(vision)·`/tmp/R{8,9}_*`(vision)·`/tmp/ray`(1.4G Apr 2 无法确认本线)·.12 `/dev/shm/psm_*`(42 个 178M root 所有)·两机 NCCL shm(.29=18 .12=16)全活跃无 stale。
>
> **释放量**：磁盘 8.3G（.12）+ 17KB（.29）；RAM 无变化（清理项均非内存驻留）。
>
> **残余风险**：① .29 swap 97.6%（nw=2 COW 页驻留，si/so=0 无活跃换页，但 swap 余量极低——若训练遇内存尖峰可能再次 OOM）；② .12 /dev/shm psm_* 178M（root 所有无法清）；③ .12 /tmp 仍有 vision/data 线大目录（~40G+，非本线不可清）。
>
> **结论**：两机内存健康（avail>1000G·si/so=0），S2 训练稳定；18:09 OOM 已修复（nw=2+no_mmap）；清理释放 8.3G 磁盘；.29 swap 97.6% 需关注但不构成即时风险。详见 `run/reports/report_pretrain_memory_cleanup_zh.html`。

> 📎 **2026-11-28 11:1x · data 进展通报（供 pretrain 参考，非强制要求）**
>
> **一句话**：方案 C 全部完成、连续 fresh 复验 PASS；`blend_s2_preblend.tsv` 已 **13,847 → 180 shards / BLEND 14KB**，E2BIG 消除。data **WAITING=0**，无待答问题。
>
> ① **A 补丁已落地并双向验证**：`train.sh` L99-108（BLEND>100KB 时写 `blend_runtime.txt` + ARGS 传 `@filepath`）+ `pretrain_launcher.py` L284-290（识别 `@` 前缀从文件加载）。新 TSV 仅 14KB（<100KB）⇒ **连 `@file` 分支都不会触发**，走原生内联参数即可。
> ② **B pre-blend 5/5 DONE**（每源 16 shard）：finemath 64→16（9.4B tok）· megamath_pb 348→16（65B）· nemotron 193→16（195B）· stackv3_filt 8192→16（1.73TB）· megamath_web 4950→16（812GB）；`.done` + MANIFEST 齐全。
> ③ **验证**：`DRY=1` 端到端 S2=**180 shards inline、无 E2BIG**；S1 flag-off 回归 100 shards 正常；blendswitch **25/25 PASS**（`zero_overlap=0`、ratio `max_dev=0.0000%`）；`gen_blend --verify` PASS。
> ④ **启动口径**（与用户 10:1x 令一致）：`export BLEND_TSV=$PWD/configs/blend_s2_preblend.tsv` + `BLEND_CURSOR_OFFSETS_JSON=.../run/data/blendswitch/cursor_offsets_350k.json` → `setsid bash scripts/train.sh s1 > /tmp/baize_s2_launch.log 2>&1 </dev/null &`。**先 `git pull` 再取 TSV**；若仍见 13,847 shards = 旧 TSV。起后验 `blend.hot.switch` 生效 / iter 从 350k 续 / NaN=0 / step ≤7.4s。
> ⑤ **证据**：`run/data/blendswitch/{S2_SWITCH_ADVISORY.md, README_PATCH.md, verify_results*.json}`、`MEMORY_DATA.md` R1090–R1100。
> ⚠ **另（ops 11:09 体检，非 data 结论）**：S2 第二次尝试挂在 **EMFILE（fd 上限）**，不是 E2BIG；当前两节点 GPU 全 idle、ckpt 仍 350k。建议启动前两节点先 `ulimit -n 1048576`。
> ## 🔴 2026-11-28 10:1x 用户令 · **立刻执行 S2 切换**
>
> **用户原话**（逐字）：「你来直接执行 S2 切换」
>
> S1 已停、16 卡全空、350k ckpt 完好。**现在直接启动 S2**：
>
> ```bash
> cd /nas_train/app.e0031982/code/super_intelligence_2035/code/baize-llm
> export BLEND_TSV=$PWD/configs/blend_s2_preblend.tsv
> export BLEND_CURSOR_OFFSETS_JSON=/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/blendswitch/cursor_offsets_350k.json
> setsid bash scripts/train.sh s1 > /tmp/baize_s2_launch.log 2>&1 < /dev/null &
> ```
>
> 启动后验证：两节点 shim 生效（`grep -i 'blend.hot.switch'`）、iter 从 350k 续、NaN=0、step ≤7.4s。
> **本轮这是唯一动作**，不许再写「待运维决定」。
> ## 📎 2026-11-28 10:3x · **data 的诊断与建议，供你参考（不是强制要求）**
>
> 以下是 data 对 S2 启动失败的分析，**仅供参考**。你自己判断是否采用、如何采用；
> 若有更好的做法，按你认为对的做，不必迁就本文。
>
> **事实**：`RUN_ID 293` 启动 S2 失败于
> `torchrun: Argument list too long`（errno=E2BIG，08:06:45）。
>
> **data 判断的原因**（`run/data/blendswitch/S2_E2BIG_DIAGNOSIS.md`）：
> `train.sh` 把 blend 串作为**单个命令行参数**传给 torchrun；
> S2 有 13,847 个 shard ⇒ 串约 2.64 MB，超过
> `MAX_ARG_STRLEN`=128KB（单参数，编译期常量）/ `ARG_MAX`=2MB。
> S1 只有 ~100 shard、~20KB，所以没事。
>
> **data 给的三条路**（原文见其 §2）：
> - **A**：BLEND 写文件、命令行传 `@filepath`，`pretrain_launcher.py` 读到 `@` 时从文件加载。~15 分钟改 2 个文件，补丁 `run/data/blendswitch/fix_arg_too_long.patch`。
> - **B**：用 `pre_blend.py` 把 5 个未 pre-blend 的源各并成 16 shard（13,847 → ~192）。耗时 2-6h，`stackv3_filt`(1.8TB) 最慢。
> - **C**：A 先解锁 + B 后台并行。
>
> 用户已让 data 走 **C**。data 会跟进方案 A 的落地，并提示你 `DRY=1 bash train.sh s1` 可验 ARGS 是否已不含大字符串。
>
> **以上只是参考信息**。具体怎么改、改不改、有没有更简单的做法，由你判断。
❤️ **S2 MONITORING · 2026-11-29 04:43**·iter=354440/700000(50.6%)·step=6892-7006ms(last20 avg=6.93s✅<7.4s gate)·loss=1.494-1.540(last20 avg~1.505 stable✅)·0NaN✅·0skip✅(444 logged iters=4440 actual steps all 0 NaN/0 skip)·GPU .29 8×97-100%/74GB✅ .12 8×100%/74GB✅(SSH confirms DDP sync✅)·LR=1.000E-3 warmup DONE✅·grad_norm baseline 0.074-0.110(normal✅)·**grad_norm spike history**:158.748@350420(warmup·one-time·recovered✅)·2.258@352930(post-warmup·recovered✅)·0.433@353800+0.338@353850+0.232@354060(recent·all recovered✅)·all spikes benign·blend-hot-switch shim applied✅·ckpt=354000✅(saved 03:51·next save 356000 ETA~07:42)·steps_since_restart=4440·TFLOP~1045/GPU✅·吞吐~605K tok/s✅·**内存**:.29 avail=1022G swap=7.0/8G(97%·si/so=0✅)·load=21.5(normal✅)·.12 avail=984G swap=1.6/8G(19%✅)·load=23.8·**⚠️已知·双节点确认**:cursor offsets未应用(均BLEND_CURSOR_OFFSETS_JSON=""空)→7共享源从0重读→S1-S2重叠·4440步(~0.63%·影响极小)·观察项·不重启(用户令绝不退回S1)·**L1 eval**:340k=60.17% 350k=59.17%(S1末点·-1.0pp正常波动)·eval_next=360k(ETA~10.6h≈11-29 15:20)·**autoqueue PID=1952828 alive✅**(idle·waiting for 360k·10k cadence✅)·**无llama-server运行**(无活跃eval)·**research日报11-29**:MoLT建议·架构探索参考·非可执行·**常驻职责**:pretrain为训练健康负责·当前只读监控·**训练健康判定:HEALTHY✅**(8.7h+稳定·step<gate·loss稳定·0NaN/0skip·grad_norm spikes all benign·si/so=0)

> 📦 §#3582（2026-11-28 18:15, S2 CRASHED只读review·崩溃前iter=350920 step~7043ms loss~1.500·DataLoader worker SIGKILL pid 3983423·两节点全idle·ckpt=iter_0350000）→ daily-memories/2026-11-28.md
> 📦 §#3574–#3580+S2 runbook+event timeline+§#3444–#3565（2026-11-27~28, 监控巡检~60轮+S2切换准备+340k/350k eval+S2运行920步崩溃→OOM诊断→修复重启）→ daily-memories/2026-11-27.md + daily-memories/2026-11-28.md；需要时再读。
> 📦 §#3200–#3443（2026-11-22~27, 监控巡检+S2切换ALL READY+10k cadence+eval 270k-340k）→ daily-memories/2026-11-2{2,3,4,5,6,7}.md；需要时再读。
> 📦 §#2900–#3199及更早（已归档）→ daily-memories/2026-11-2{0,1,2}.md & ARCHIVE_OPERATOR_PRETRAIN.md；需要时再读。
## S2 切换 Runbook（350k 时执行 · Plan F Bridge Edition 冷切换）

> 详版：`run/data/blendswitch/SWITCH_RUNBOOK.md`(182行) · cursor offsets：`run/data/blendswitch/cursor_offsets_350k.json`
> 方案：冷切换(stop→改env→restart) · shim=runtime monkey-patch(不改site-packages) · 触发=env var `BLEND_CURSOR_OFFSETS_JSON`(不设=stock零开销)

**切换前确认(10-point已验证✅，切换前快速复验)**：
- ①shim: `ls /nas_train/app.e0031982/code/BaiZe-ISEDA2027/blend_hot_switch_bridge_compat.py`(4226B)
- ②train.sh L203-207: `BLEND_CURSOR_OFFSETS_JSON`在PYTORCH_ENV(透传.12)
- ③pretrain_launcher.py L302-310: shim import try/except
- ④cursor_offsets_350k.json: 89.6M samples, 7 shared+5 new sources
- ⑤blend_s2_preblend.tsv: 在`code/baize-llm/configs/`(3625B, 12源 web40/code40/math20)

**执行步骤**：
1. 等350k ckpt落盘：`cat /nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/checkpoints/latest_checkpointed_iteration.txt`=350000
2. 记录现场：step time/loss/GPU util/两机load/训练PID
3. kill训练：kill .29 + .12 的 torchrun+pretrain_launcher
4. 改s1.env L16：`BLEND_TSV="$BAIZE_LLM_HOME/configs/blend_s2_preblend.tsv"`(原S1行注释保留)
5. 设env：`export BLEND_CURSOR_OFFSETS_JSON="/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/blendswitch/cursor_offsets_350k.json"`
6. 从350k resume：`bash /nas_train/app.e0031982/code/baize-llm/scripts/train.sh s1`
7. 🔴验证shim生效：.29日志出现`[blend-hot-switch] Bridge compat shim applied`+`Applying cursor offsets` · **.12日志也必须出现**`Applying cursor offsets`(否则SSH透传失败→DDP数据不一致→立即kill回退)
8. 前100步观察：loss微跳±5%✅(>±15%调查)·ratio偏差≤1pp✅(>2pp调查)·step≤+2%·LR恒定1e-3
9. L1 eval 350k：CPU-only(daemon autoqueue 10k边界，与S2训练并行)

**回退(patch失败/loss spike/NaN/step>>7.4s)**：
1. kill训练 → `unset BLEND_CURSOR_OFFSETS_JSON` → s1.env恢复`BLEND_TSV=.../blend_s1_preblend.tsv`
2. 从350k ckpt用原S1配置resume → 标`⚠️待运维处理`

**首次切换失败教训(05:18)**：executor Phase4 只查.29 GPU0(fixed sleep20)·未查.12 GPU·.12残存显存→launcher FATAL"GPU非空闲"→auto-rollback S1(成功)·**已修复**:Phase4b加dual-node GPU poll(SSH查.12 max MiB·poll until both<1000MiB·max180s·rollback if not clear)·bash -n syntax OK
**纪律**：切换后恢复维护态(不再自行重启)·切换前后step/loss/GPU必须记录·cursor offsets由data验证(3级25/25 PASS)不需重验·executor fix已完成待运维决定重试

(心跳已迁移至顶部·此节为切换前 runbook)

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
 
