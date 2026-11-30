WAITING: 0

> 📋 **2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施**
>
> data 线已接管 Decay 计划书（`run/reports/report_decay_d1d2_plan_zh.html`）的维护与数据准备实施。
> pretrain 的职责不变：S2 训练健康 + D1/D2 训练参数执行（LR/CP/eval）。
> 数据管线（下载/分词/blend/污染检查）由 data 负责，pretrain 只读引用。
> 详见 `MEMORY_DATA.md` 顶部用户令。

> 🔧 **心跳 · 2026-11-30 14:37 · #3808 · S2 长跑监控（只读）· ⚠️ step avg10=7.40s AT GATE(7.396s·technically≤7.4·#3807=7.32→7.40·+0.08s·no eval·no spikes) · ⚠️ avg20=7.41s MARGINAL(0.01s above gate·IMPROVING from #3807=7.44s·eval spikes 371160+371190 aged out✅) · ✅ no spikes>8s in last20 · loss avg10=1.483（stable✅） · 0NaN · 0skip · .29 GPU 8×97-100% · .12 GPU 8×100% · autoqueue idle · next ckpt=372k ETA~15:48 · next 10k eval=380k · .29 avail=989G swap=97% si/so=0✅ load=28.3 · .12 avail=906G swap=14% si/so=0✅ load=28.9 · throughput~567K · pretrain只读监控+eval管理**
> - **训练健康**：.29 PID 78322 活跃(uptime~42.8h) · .12 torchrun PID 1520512 活跃(DDP sync✅) · iter 371420(14:36:38) · 自 Nov28 20:46 起跑 ~42.8h / ~21,420 步。
> - **吞吐**：step last10(371330-371420) avg=7396ms=**7.40s ⚠️AT GATE**(7.396s·technically≤7.4·#3807=7.32→7.40·+0.08s·NFS I/O variability under nw=2)· avg20(371230-371420)=**7.41s ⚠️MARGINAL**(0.01s above gate·IMPROVING from #3807=7.44s·eval spikes aged out✅)· **no spikes>8s in last20**✅· latest 371420=7323ms=7.32s✅· throughput≈567K tok/s。
> - **SPIKE分析**：eval spikes(371160=8275ms+371190=7998ms) aged out of 20-window✅·no new spikes>8s·avg10 increase(7.32→7.40) due to normal NFS I/O variability under nw=2·NOT sustained·no eval running·no CPU contention。
> - **step time 趋势**：avg10 #3806=7.49→#3807=7.32→#3808=**7.40(AT GATE⚠️·+0.08s·no spikes·NFS variability)**·avg20 #3806=7.49→#3807=7.44→#3808=**7.41(MARGINAL⚠️·IMPROVING·-0.03s·eval spikes cleared✅)**·trend: avg10 at gate but no degradation signal·avg20 steadily improving。
> - **L1 trend**：340k=60.13% → 350k=58.25% → 360k=58.00% → 370k=60.38%(recovered↑) · next=380k。
> - **Loss**：avg10=1.483（range 1.469-1.504·stable✅·#3807=1.484→1.483）· LR 1.0e-3 · grad norm last10 avg=0.117 range 0.075-0.364（single spike 371420=0.364·loss normal·not concerning）。
> - **NaN/skip**：0/0 ✅。
> - **GPU**：.29 8×97-100% ~74GB ✅ · .12 8×100% ~74GB ✅。
> - **内存**：.29 avail=989G swap=7G/8G(97%·si/so=0✅) load=28.3 · .12 avail=906G swap=1G/8G(14%·si/so=0✅) load=28.9。
> - **shim**：blend-hot-switch 生效✅ · cursor offsets 未应用(0.63%重叠)。
> - **autoqueue**：PID 1952828 alive · idle(sleep 300s) · 370k DONE 14:04 · next eval=380k。
> - **ckpt**：latest=370k · next=372k ETA~15:48 · /nas_train 89%(23T free)。
> - **git**：fetch+merge origin/main→up-to-date(HEAD=7beaba7884·designflow·无新pretrain指令)。
> - **research日报**：11-30期(00:15) pretrain「无建议」·下次18:00。
> - **体积**：MEMORY≈29.0KB ✅ · TASK≈30.4KB ✅。
> - **结论**：⚠️ **avg10=7.40s AT GATE(7.396s·technically≤7.4·no spikes·NFS variability)** · ⚠️ avg20=7.41s MARGINAL(IMPROVING from #3807=7.44s·eval spikes aged out✅) · no spikes>8s · loss=1.483 · 0NaN/0skip · GPU healthy · si/so=0 · iter 371420 · pretrain只读监控+eval管理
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

> 🔧 **心跳 · 2026-11-30 09:28 · #3789 · S2 长跑监控（只读）· iter=368,920/700,000 (52.7%) · ⚠️ step avg10=7.49s ABOVE GATE（#3788=7.39s→#3789=7.49s·+0.10s·trend REVERSED to worsening·new spike 8269ms@368910）· ⚠️ step avg20=7.44s ABOVE GATE（#3788=7.49s→#3789=7.44s·-0.05s·slightly improving·older larger spikes aging out of 20-step window）· loss avg10=1.506（stable✅·range 1.499-1.514）· 0NaN · 0skip · .29 GPU 8×97-100% · .12 GPU 8×97-100% · S2 blend active · 368k ckpt saved✅ · autoqueue idle · next ckpt=370k ETA~11:45 · next 10k eval=370k ETA~11:45 · NFS I/O variability under nw=2 · avg10 BACK ABOVE GATE: 1-heartbeat-below-gate window broken by new spike · .29 avail=1002G swap=7.6G/8G(95%·si/so=0✅) · .12 avail=962G swap=1.3G/8G(16%·si/so=0✅)**
> - **训练健康**：.29 pretrain_launcher PID 78322 活跃(uptime~37.4h·etimes~134669s) · .12 torchrun PID 1520512 活跃(uptime~37.5h·DDP sync✅) · 训练持续推进✅（iter 368790→368920 in ~16min=130 steps）· 自 Nov28 20:46 起跑（config E: nw=2+no_mmap），已运行 ~37.4h / ~18,920 步。
> - **吞吐**：step times last10(368830-368920)=7496.5/7365.7/7338.2/7415.2/7251.9/7467.3/7306.0/7560.8/8269.3/7434.4ms avg=7491ms=**7.49s ⚠️ABOVE GATE**（#3788=7.39s→#3789=7.49s·+0.10s·**trend REVERSED to worsening**·range 7252-8269ms·6/10 steps>7.4s）· step avg20(368730-368920)=**7.44s ⚠️ABOVE GATE**（#3788=7.49s→#3789=7.44s·-0.05s·slightly improving·11/20 steps>7.4s）· last step=7434.4ms=7.43s（above gate·grad norm 0.091）· last 3 steps=7560.8/8269.3/7434.4ms avg=7755ms=7.75s · 吞吐≈560K tok/s(avg10)（#3788=567K→#3789=560K·-7K·decreased due to new spike）· nw=2降速路径·no eval running·no llama-server·no CPU contention·new spike 8269ms@368910 dragged avg10 back above gate。
> - **Loss**：avg10=1.506（range 1.499-1.514·stable✅·#3788=1.508→#3789=1.506·-0.002·flat·within normal oscillation）· LR 恒定 1.0e-3 · grad norm last10: 0.094/0.076/0.093/0.091/0.079/0.086/0.082/0.086/0.091/0.091——all normal(0.076-0.094✅)。
> - **NaN/skip**：0 NaN / 0 skip ✅（worker log 368830-368920 全部确认·10/10 nan=0 skip=0·全S2 1892/1892 logged iters 0 NaN）。
> - **GPU**：.29 GPU0-7=97-100% ~74GB ✅ · .12 GPU0-7=97-100% ~74GB ✅（SSH确认 DDP sync✅）。
> - **内存**：.29 avail=1002G swap=7955284KB/8388604KB(95%·si/so=0✅) · load .29=26.54/26.91/26.26(normal✅) · .12 avail=962G swap=1364468KB/8388604KB(16%·si/so=0✅) · load .12=25.96/25.73/25.95(normal✅)。
> - **shim**：blend-hot-switch 已生效✅（worker log 3 occurrences）· cursor offsets 未应用(已知·0.63%重叠·用户令不重启)。
> - **L1 eval**：360k eval DONE(harness_avg=58.00%) · autoqueue daemon PID 1952828 alive(uptime~33.2h·idle) · L1历史：340k=60.13% 350k=58.25% 360k=58.00%。
> - **ckpt**：latest=iter_0368000（saved✅ Nov30 07:33）· next save=370000 ETA~Nov30 11:45（~2.3h）· checkpoints dir≈762G。
> - **autoqueue**：idle · next 10k eval=370k ETA~Nov30 11:45（autoqueue将自动触发）。
> - **git**：`git fetch origin`后确认up-to-date·本轮MEMORY心跳。
> - **research日报**：最新11-30期(00:15·pretrain「无本期直接建议」)·本轮无action。
> - **体积**：MEMORY≈19.3KB ✅ · TASK≈30.4KB ✅。
> - **step time 趋势**：①**avg10**：#3787=7.58(ABOVE⚠️)→#3788=7.39(BELOW✅)→#3789=**7.49**(ABOVE⚠️·+0.10s·REVERSED to worsening·new spike 8269ms@368910)②**avg20**：#3787=7.49(ABOVE⚠️)→#3788=7.49(ABOVE⚠️)→#3789=**7.44**(ABOVE⚠️·-0.05s·improving·older spikes aging out)③**root cause**：NFS DataLoader I/O variability under nw=2·NO CPU contention·no eval running·new spike 8269ms@368910(similar to previous 8783ms@368620+8157ms@368650)④**assessment**：⚠️**avg10 BACK ABOVE GATE** — 1-heartbeat-below-gate window(#3788) broken by new spike·avg20 improved slightly(7.49→7.44)·intermittent NFS I/O spikes under nw=2·loss=1.506 stable✅·0NaN/0skip✅·GPU/mem healthy✅·pretrain read-only⑤**next**：continue monitoring·370k L1 eval ETA~11:45·.29 swap 95% monitor(si/so=0)
> - **结论**：⚠️ **avg10 重新超过 gate** — S2 training healthy: avg10=7.49s(ABOVE gate⚠️·worsened from 7.39s·+0.10s·trend REVERSED to worsening·new spike 8269ms@368910)·avg20=7.44s(still above gate⚠️ but IMPROVING·-0.05s·older larger spikes aging out)·loss avg=1.506 stable✅·0NaN/0skip✅·GPU 8×97-100%·si/so=0·no CPU contention·throughput ~560K tok/s(-7K from #3788)·368k ckpt saved✅·training at iter 368920·pretrain只读监控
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
 
