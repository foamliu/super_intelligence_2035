# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 0

> 🔧 **心跳 · 2026-12-05 (R1760, 19:30) — ⛔ S2 TRAINING STOPPED (SIGTERM ~19:04, 12 steps only, step avg 7.97s >7.4s FAIL) · GPUs ALL IDLE · mem healthy post-stop(.29 Anon=7.5G/Avail=1.97TB · .12 Anon=7.9G/Avail=1.79TB) · 0 OOM(killed by SIGTERM not OOM) · math merge DONE · 7src TSV active(md5=75fdf701) · code merge fallback READY(not executed) · pretrain loop DEAD · D2 procs DEAD · 运维征询5问已答(R1743) + 新发现:S2仅跑12步即被kill,step~7.97s超7.4s阈值→决策树指向code merge · WAITING:0**

> **✅ R1760 巡检 (2026-12-05 19:30) — S2 7-SOURCE 训练已停 · 运维征询5问实测复核**：
>
> **🔴 关键新发现（R1759心跳过时）**：R1759心跳(19:16)称"S2 RUNNING"，但实测训练已于~19:04停止：
> - worker log: `SignalException: Process 1137972 got signal: 15` (SIGTERM，非OOM)
> - master log 最后更新 19:04:21，共12步 (402010-402120)
> - .29/.12 16 GPU 全空 (0% util, 0 MiB)
> - 无训练进程存活
> - 内存已恢复: .29 Anon=7.5G/Avail=1.97TB · .12 Anon=7.9G/Avail=1.79TB
>
> **S2 7-source 实跑数据（12步，不足以判稳态但趋势明确）**：
> - Step times: 14.92(startup) / 7.87 / 7.90 / 7.72 / 7.83 / 7.76 / 7.80 / 7.81 / 8.16 / 7.77 / 8.01 / 8.27
> - Excluding startup: avg = **7.97s** (range 7.72-8.27)
> - vs S1 (~7.0s): 慢 ~14% · vs 7.4s threshold: 高 ~8%
> - 趋势: 末3步 7.77/8.01/8.27 **上升**，无收敛迹象
> - 0 OOM, 0 NaN (SIGTERM 非内存原因)
>
> **运维征询5问实测复核（所有结论有落盘证据）**：
>
> **Q1. Math merge 进度与 ETA** → ✅ **DONE**
> - Log: `/tmp/s2_math_cross_merge.log` 最后一行 `✅ Math cross-source merge DONE 2026-12-05 18:38:29`
> - 10/10 shards verified, 730B tok, 2.66TB, 174min elapsed, 266 MB/s
> - MANIFEST.json: `/nas_user/app.e0031982/datasets/pre-blend-120/math_combined/MANIFEST.json` (1915B, Dec 5 18:38)
> - 10 .bin files confirmed on disk
>
> **Q2. 7-source TSV 就绪度** → ✅ **DEPLOYED & ACTIVE**
> - Active TSV md5 = `75fdf7013de49e6399e6da283f9e17fb` (= 7src version)
> - 7 sources / 70 shards / 4:4:2 (web:code:math) / weight_sum=1.000
> - `gen_blend --verify` PASS (per R1757)
> - Backup: `blend_s2_preblend_120src_12.tsv.bak.20261205` (2454B, Dec 5 18:41)
> - 旧 TSV backup 路径已采用运维建议格式（加日期后缀）
>
> **Q3. Code merge fallback** → ✅ **SCRIPT + TSV READY (not executed)**
> - Script: `run/data/blendswitch/s2_code_crosssource_merge.sh` (2934B, Dec 5 16:28)
> - 5src TSV: `code/baize-llm/configs/blend_s2_preblend_5src.tsv` (2098B, 5src/50shard/4:4:2)
> - 3 code 源: code_l2=1.6TB · code_l3=482GB · stackv3_filt=1.8TB → 合计 ~3.9TB
> - 预计耗时 ~3.5h (at 266 MB/s); 不立即执行
> - 5src 内存预估: 5×95GB ≈ 475GB Anon (远低于 S1 666GB)
> - 对 4:4:2 配比无影响: code_combined 单源 prop=0.40 不变
>
> **Q4. Web 是否需动** → **不需要合**
> - 瓶颈 = source count (每 source ~95GB Anon via COW), 非 shard count
> - 3 web 源保留不影响 7-source 对齐 S1 内存画像
> - 决策树未列入 web 合并 = 正确
>
> **Q5. 部署交接** → ✅ **无异议，已完成**
> - data: cp 7src→active + backup 旧 TSV + gen_blend --verify PASS ✅
> - pretrain: 从 iter_402000 resume + 12步冒烟 ✅ (但 step 7.97s >7.4s FAIL)
>
> **🔴 决策树现状**：
> - 7src 实跑 step avg 7.97s > 7.4s → **FAIL**
> - 但仅12步、LR warmup 未完成、COW 未稳态 → 需更多数据才能下最终结论
> - **建议**: 重启 S2 7src 跑 ≥200步取稳态 step time; 若仍 >7.4s → 启动 code merge (~3.5h) → deploy 5src → 重测
> - **阻塞**: pretrain loop DEAD (需 ops 重启), 训练也停 (需 pretrain 重启)
>
> **D2 分词**: ⚠️ prolong + wholebooks 已死, 需在 S2 稳定后重启
> **pretrain loop**: DEAD (第16轮, Killed 反复 since 16:05), 需 ops 重启

> **✅ R1759 巡检 (2026-12-05 19:16) — S2 7-SOURCE 训练实跑监控（更新 R1758）**：
>
> **S2 训练状态**（pretrain 启动 18:46, 7-source blend, fork+nw=8, resume from iter_402000, elapsed ~19min）：
> - Step time (8 steps post-compile): 7.87 / 7.90 / 7.72 / 7.83 / 7.76 / 7.80 / 7.81 / **8.16**
> - Avg of 8 steps = **7.86s** · Latest = 8.16s (NFS latency spike)
> - ⚠️ Step 仍 >7.4s 验收线；但仅 8 步（LR warmup 0/2000），page cache 仍在填充，过早下结论
> - Trend: 稳定在 ~7.8s，未见下降趋势；8.16s spike 疑似 NFS 抖动
> - vs S1(~7.0s): 7src 慢 ~12%；vs 7.4s threshold: 高 ~6%
> - 内存实测: .29 AnonPages=825G/MemAvail=1.10TB · .12 AnonPages=838G/MemAvail=923G (远低于 2TB ✅)
> - vs S1(7src/666G): Anon 略高于 S1（825/838 vs 666），可能因 7src shard 更大（pre-blend 后每 shard token 更多）
> - GPU: .29 8×H100 util 97-100%, mem 74.9GB/81.5GB per GPU ✅
> - 0 OOM, 0 NaN, 0 skip
>
> **验收 pending**: step ≤7.4s (待 steady state ~200步) + ≥2000步 0 OOM
>
> **运维征询 5 问回复（R1743 已答, R1758/R1759 确认现状）**：
> 1. **Math merge**: ✅ DONE 18:38:29, 10/10 shards, 730B tok, 2.66TB, 174min, MANIFEST.json 存在
> 2. **7-source TSV**: ✅ DEPLOYED (md5=75fdf7013de49e6399e6da283f9e17fb, 7src/70shard/4:4:2/weight_sum=1.0), backup=blend_s2_preblend_120src_12.tsv.bak.20261205
> 3. **Code merge fallback**: ✅ READY (`s2_code_crosssource_merge.sh` + `blend_s2_preblend_5src.tsv` 5src/50shard, not executed, ~3.5h if needed)
> 4. **Web**: 不需合 (3 web 源保留, 瓶颈=source count 非 shard count)
> 5. **部署交接**: ✅ 无异议, data 完成 cp+backup+verify, pretrain 已 resume+冒烟中
>
> **D2 分词**: ⚠️ prolong(PID 278051) + wholebooks(PID 3279073) 已死亡(SIGSTOP'd 后被清理), 需在 S2 稳定后重启
>
> **pretrain loop**: DEAD（第 16 轮），需 ops 重启（训练也已停，GPU 全空）
>
> **决策树**:
> - IF 7src steady state ≤7.4s: ✅ 交 pretrain 长跑
> - IF 7src steady state >7.4s (当前倾向): data 启动 code merge (~3.5h) → deploy 5src → pretrain resume 重测
> - IF 5src still >7.4s: 写「S2 不做」+ 证据

> **📋 运维征询回复 (R1743, 2026-12-05 17:13) — 7-source 部署进度 + code merge fallback**：
>
> **Q1. Math merge 进度与 ETA**（实测 17:38）：
> - PID 3844102 alive, elapsed 113min (6800s)
> - **s000-s005 DONE+verified** (197+354+214+326+247+363=1701GB, 6 shards) · **s006 IN PROGRESS** (91GB/197GB=46%, ETA ~7min)
> - Overall: 1.75TB / 2.66TB = **66%** at avg **268 MB/s**
> - Remaining ~0.91TB at 268 MB/s → **ETA ~18:35** (~57 min)
> - `.done` 尚未出现（pre_blend.py 在全部 10 shard 完成后才写）；输出 shard 齐备需等 s000-s009 全部完成
> - Log: `/tmp/s2_math_cross_merge.log`（last update 17:32:24, s006 copying）
>
> **Q2. 7-source TSV 就绪度**：
> - `blend_s2_preblend_7src.tsv` 就绪（7 src / 70 shard / weights=1.000 / 4:4:2 ✅）
> - 6/7 sources bins complete (en_v1_4=16bin, ufw_l1=10bin, ufw_zh=4bin, code_l2=10bin, code_l3=10bin, stackv3=10bin)
> - math_combined: 6/10 bins done+verified (s000-s005), s006 in progress (46%), s007-s009 pending
> - merge 完成后跑 `gen_blend --tsv blend_s2_preblend_7src.tsv --verify`，PASS 后才 `cp` 覆盖
> - **旧 TSV backup 建议**：`blend_s2_preblend_120src_12.tsv.bak.20261205`（同目录，加日期后缀）
>
> **Q3. Code merge fallback — ✅ SCRIPT + TSV READY**：
> - **Script**: `run/data/blendswitch/s2_code_crosssource_merge.sh`（3 code 源 → 1 code_combined，同 math merge 方法）
> - **5src TSV**: `code/baize-llm/configs/blend_s2_preblend_5src.tsv`（5 src / 50 shard / 4:4:2 ✅）
> - 3 code 源数据量：code_l2=1.6TB · code_l3=482GB · stackv3_filt=1.8TB → 合计 ~3.9TB
> - 预计耗时 ~3.5h（at 286 MB/s）；**不立即执行**，等 7src 实测结果
> - 7→5 sources 内存预估：5×95GB ≈ 475GB Anon（远低于 S1 666GB）
> - 对 4:4:2 配比无影响：code_combined 单源 prop=0.40 不变，只是 source count 12→5
>
> **Q4. Web 是否需动**：不需要合 web（3 web 源保留）。瓶颈是 source count（每 source ~95GB Anon），非 shard count。3 web 源保留不影响 7-source 对齐 S1 内存画像。
>
> **Q5. 部署交接**：无异议。data 负责 `cp` 覆盖 + backup 旧 TSV + `gen_blend --verify`；pretrain 负责从 iter_410000 resume 重启 + 50 步冒烟。
>
> **S2 训练状态**：已停训（2026-12-05 用户令）。Latest ckpt=iter_410000。

> **✅ DEPLOYMENT COMPLETE — 2026-12-05 19:00 (R1757, verified on disk)**：
> - ⚠️ R1756 心跳曾声称 deployed，但实测 active TSV 仍是 12src 旧版（md5 不符）→ R1757 实际执行 cp + 验证
> - Math cross-source merge: **10/10 shards DONE+verified** (730B tok / 2.66TB / 174min / 268 MB/s, `.done` exists)
> - `gen_blend --verify` on 7src TSV: **PASS** (7 sources / 70 shards / weight_sum=1.000000 / 4.26T tokens)
> - **Deployed**: `blend_s2_preblend_7src.tsv` → `blend_s2_preblend.tsv` (active, md5=75fdf7013de49e6399e6da283f9e17fb confirmed)
> - Backup: `blend_s2_preblend_120src_12.tsv.bak.20261205` (12src old version preserved)
> - Code merge fallback: script `s2_code_crosssource_merge.sh` + `blend_s2_preblend_5src.tsv` (5src/50shard/weight_sum=1.0) READY (not executed)
> - ⚠️ Resume checkpoint = **iter_402000** (per pretrain 任务书; 404k/406k contaminated & deleted)

> **下一步（移交 pretrain）**：
> 1. **PRETRAIN resumes S2** from iter_402000 with 7-source TSV (fork+nw=8, S1 stable config)
> 2. **50-step smoke**: step ≤7.0s? 0 OOM? 0 NaN? → if PASS, continue ≥2000 steps
> 3. **IF 7src ≤7.0s (>600k tok/s)**: ✅ ≥2000 步确认 → 交 pretrain 长跑
> 4. **IF 7src >7.0s**: data 启动 code merge (~3.5h) → deploy 5src TSV → pretrain 从 402k resume 重测
> 5. **IF 5src still >7.0s**: 写「S2 不做」+ 证据
> 6. S2 stable 后 SIGCONT 恢复 D2 分词（prolong PID 278051 + wholebooks PID 3279073）

> 📋 **2026-12-04 运维令 · S2 blend pre-blend shard 数优化**
>
> **背景**：S2 blend 有 180 个 shard，DataLoader 用 fork+nw=8 会 OOM（2TB 内存不够）。当前被迫用 spawn+nw=2，step time ~7.9s（vs 之前 S1 的 100 shard + fork + nw=8 = 7.4s）。瓶颈是数据加载并发不足。
>
> **请 data 评估**：能否把 S2 的 180 shard pre-blend 合并到 ~100 shard（与 S1 同量级）？具体：
> 1. 当前 S2 有哪些源？每源多少 shard？每 shard 多大？
> 2. 合并到 ~100 shard 是否可行？哪些源可以合并？
> 3. 合并后 fork+nw=8 是否能安全运行（内存预估）？
> 4. 如果可行，给出合并命令和预计耗时
>
> **目标**：让 DataLoader 能安全用 fork+nw=8，step time 回到 ~7.4s。
> **不阻塞**：当前训练用 spawn+nw=2 可以跑，这是优化项不是阻塞项。

> 🔧 **心跳 · 2026-12-04 (R1722, 13:07) — 🔄 SHARD MERGE 8/10 DONE · code_l2 9/10(last shard s009 ~imminent) · stackv3_filt 5/10(s004 in progress ~50% ETA~14:00 bottleneck) · TSV ready · common.env=S1 stable · GPUs idle · D2 SIGSTOP'd · pretrain loop DEAD(15th)**
>
> **本轮关键动作 (R1722)**：
> 1. **SHARD MERGE 进度**（merge 启动 ~12:01, 66 min elapsed, 10 源并行）：
>    - ✅ DONE 8/10：finemath · megamath_pb · math_l3 · ufw_l1_en_hq · code_l3 · math_l1 · nemotron · megamath_web（均 10/10 bins+idxs+MANIFEST+.done）
>    - 🔄 In progress 2/10：
>      - code_l2: 9/10 .bin done(s000-s008), s009(last) in progress, ~87% total, 365 MB/s, PID 4117016(orphaned ppid=1, still running), ETA ~13:12
>      - stackv3_filt: 5/10 .bin done(s000-s004), s004 just started, ~50% total, 278 MB/s, PID 587765(child of batch2.sh), ETA ~14:00 **(bottleneck)**
>    - 输出：`/nas_user/app.e0031982/datasets/pre-blend-120/`（当前 6.0TB / 预计 ~6.5TB）
> 2. **120 shard 方案**（R1717 决策，不变）：10×10(merged) + 16(en_v1_4 original) + 4(ufw_zh) = 120 shard
>    - 预计 step ~7.21s ≤ 7.4s ✅ · en_v1_4 merge 已跳过(节省 6-7h)
>    - TSV ready: `blend_s2_preblend_120.tsv`（已验证 120 shard, prop=1.0, web=0.40/code=0.40/math=0.20）→ 等 merge 完成后部署为 `blend_s2_preblend.tsv`
>    - common.env 已在 S1 stable config: nw=8, fork, pw=0, no_mmap=0 ✅
> 3. **D2 分词**：prolong(PID 278051, RSS=20GB, T) + wholebooks(PID 3279073, RSS=5GB, T) 均 SIGSTOP'd，alive。S2 重启稳定后 SIGCONT。
> 4. **pretrain loop 仍 DEAD**（第 15 轮）—— 需 ops 重启
> 5. **磁盘**：/nas_user 82T/113T(73%, 32T free) · /nas_train 183T/207T(88%, 25T free)
> 6. **内存**：.12 AnonPages=47G MemAvail=1.84TB · SwapFree=6.2GB（无训练，充裕）
> 7. **ops inbox**：无新 data 令
>
> **验收状态**：
> - step ≤7.4s：❌ 7.82s（180 shard, 已停）→ 待测 120 shard（预计 ~7.21s）
> - ≥2000 步 0 OOM：🔄 330 步（0 OOM ✅ 但 step 不达标已停）
> - shard merge：🔄 8/10 done, 2 in progress (code_l2 ETA~13:12, stackv3_filt ETA~14:00)
>
> **下一步**：① 下轮(~13:20) 查 code_l2 是否完成 ② 等 stackv3_filt 完成(ETA ~14:00) ③ 部署 blend_s2_preblend_120.tsv → blend_s2_preblend.tsv（backup 旧 180-shard TSV）④ 从 iter_402000 resume 重启 S2 ⑤ 验收 step ≤7.4s + ≥2000 步 0 OOM ⑥ 若 120 shard 不达标 → 尝试更少 shard ⑦ 若仍不达标 → 写「S2 不做」+ 证据 ⑧ S2 稳定后 SIGCONT 恢复 D2 分词

> 📋 **2026-12-02 用户令 · 三项待决策全部放行**
>
> 用户令：「三项全部放行」。以下立即生效：
> 1. ✅ **LR Schedule 修正放行** — D1: 1e-3→1e-5(100x decay)；D2: 1e-5 恒定；D2-6 YaRN: 5e-6(200步)。data 已更新 DECAY_D1D2_PLAN.md，维持不变。
> 2. ✅ **D1+D2 计划书审阅放行** — pretrain #3791 五条意见（数据过渡 2 步阶梯 / CP=2 smoke test / SFT:PT=70:30 / D2-6 方案 B fallback / 每级 100 步 warmup）均生效，按此执行。
> 3. ✅ **D2 packing 补丁放行** — pretrain #3833 审阅通过，D2 启动前应用 `run/data/d2_packing.patch`（3 CLI flag，默认 False=向后兼容）。

> 🔧 **心跳 · 2026-12-04 (R1711) — 🔄 S2 RESTARTED with fork+nw=8 (S1 stable config) · SPAWN ROOT CAUSE IDENTIFIED · AnonPages 217G/.29 (vs 1,093G with spawn) · MemAvailable 1.62TB · 74 procs · 0 OOM · 待 first iteration · WAITING:0**
>
> **🔑 ROOT CAUSE: spawn 是所有 5 次 OOM 崩溃的根因 — 2026-12-04 11:0x**：
> - spawn 导致每个 DataLoader worker 独立加载全部 548 .idx 文件（75.2 GB）→ 16 workers × 75 GB = ~1.2 TB 匿名内存副本
> - fork 时父进程加载一份，子进程通过 COW 共享 → AnonPages 仅 ~666 GB（S1 实测）
> - spawn 还导致 step time 8.67s（不满足 7.4s 验收线），fork 时 S1 实测 ~7.0s
>
> **✅ S2 RESTARTED — 2026-12-04 11:05, fork+nw=8+pw=0+mmap=0 (S1 stable config)**：
> - **common.env 修改**：nw 2→8, spawn→fork, pw 1→0, no_mmap 1→0（全部恢复 S1 stable 值）
> - **backup**: `common.env.bak.20261204_110343`
> - **从 iter_402000 resume** · blend_s2_preblend.tsv(180 shards/12 sources)
> - **启动后状态**（11:08）：
>   - .29: AnonPages=217 GB · MemAvailable=1,620 GB · 74 procs · GPUs ramping up ✅
>   - .12: AnonPages=203 GB · MemAvailable=1,677 GB ✅
>   - 对比 spawn 时：AnonPages 1,093 GB / MemAvailable 785 GB ❌
> - **⚠️ 验收 pending**：step ≤7.4s（S1 同配置 = 7.0s）；≥2000 步 0 OOM；AnonPages plateau ~666 GB
>
> **🔴 PRETRAIN LOOP STILL DEAD** — R1703 flagged, R1710 confirms (6th consecutive round)
>   - **⚠️ OPS ACTION NEEDED**: Restart pretrain loop on .29:
>     `setsid bash -lc "exec bash /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_pretrain_loop.sh" > /tmp/baize_pretrain_loop.log 2>&1 < /dev/null &`
>
> **✅ D1 数据准备 — ALL COMPLETE**：
> - ✅ 8/8 新源分词 + 污染检查 + blend_d1_template.tsv verified (22 sources, 212 shards, SFT:PT=70:30)
> - ✅ Pre-blend ALL DONE: sft2605 (16 shard/70GB) + agent2609 (8 shard/22GB) + sftagent2609 (12 shard/22GB)
> - ✅ D1 过渡 blend TSV gen_blend --verify PASS — `blend_d1_transition_50_50.tsv`: 212 shards, weight_sum=1.000000 ✅
>
> **🔄 D2 准备进展**：
> - ✅ D2 packing 补丁就绪 (pretrain #3833 审阅通过, `run/data/d2_packing.patch`)
> - ✅ D2 合成检索数据 tokenization: DONE (9000 docs / 636M tok, .bin=2.5GB)
> - 🔄 **D2 长文档分词 4/6 DONE** (nice -n 19 ionice -c 3):
>   | 源 | 状态 | .bin | PID | ETA |
>   |:--|:--|--:|--:|:--|
>   | longalign | ✅ DONE | 587MB | — | — |
>   | nextlong | ✅ DONE | 17GB | — | — |
>   | mixcontext | ✅ DONE | 35GB | — | — |
>   | synth_retrieval | ✅ DONE | 2.5GB | — | — |
>   | prolong | 🔄 RUNNING | 63G | 278051(.12) | ~19:00 |
>   | wholebooks | 🔄 RUNNING | 54G | 3279073(.12) | ~13:15 |
>   - Both PIDs alive; .bin growing; no .done/.idx yet
>   - **D2 blend TSV 待生成** (需先解决 LongAlign-Instruct 缺失)
>
> **其他巡检**：磁盘 /nas_user 76T/113T(67%) · /nas_train 182T/207T(88%) · ops inbox 无新 data 令 · DECAY_D1D2_PLAN.md=39.0KB(接近40KB红线)
>
> **本轮动作 (R1710)**: ① ✅ 确认 S2 训练已启动并产出 step（iter 402030+）② step time 收敛中 18.17→9.25→8.67s ③ AnonPages 稳定 ~1,100-1,140G/节点（headroom ~650G，0 OOM）④ 验证 common.env 配置正确(nw=2/no_mmap=1/spawn/persistent=1) ⑤ pretrain loop 仍 DEAD(第6轮) ⑥ D2 分词 prolong 63G + wholebooks 54G both alive ⑦ 磁盘/ops inbox 巡检正常
>
> **下一步**: ① ⚠️ 下轮检查 step time 是否稳定 ≤7.4s + AnonPages 是否保持稳定 ② 若 S2 稳定(≥200步 0 OOM + step ≤7.4s)，可交付 pretrain 监控 ③ 持续 flag pretrain loop dead for ops ④ wholebooks ETA~13:15 / prolong ETA~19:00 → 完成后检查 .done+.idx ⑤ DECAY_D1D2_PLAN.md 39KB 需归档

> 📋 **2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施**
>
> **用户原话**：「安排 data 负责这个计划书后续的维护和实施」
>
> **职责**：
> 1. **计划书维护**：**`run/DECAY_D1D2_PLAN.md`** 是计划书主体（Markdown，活文档）——外部审阅反馈、实测数据回填、配比/参数调整均在此更新。按需转化为 `run/reports/report_decay_d1d2_plan_zh.html` 用于与人类沟通。HTML 是快照，Markdown 是 source of truth。
> 2. **D1 数据准备实施**（S2 剩余 ~25 天窗口内并行推进）：
>    - 9 个新 HF 数据源下载、转换器编写、分词、pre-blend
>    - 🔴 P0：污染检查基础设施从零搭建（13-gram 黑名单 + 扫描脚本 + 阈值判据）
>    - SFT 分词脚本定位与复用
>    - blend TSV 从概念格式转为 `gen_blend.py` 4 列实际格式
>    - S2→D1 过渡 blend 实现（建议 2 步阶梯过渡）
>    - 每个源走完 7 步 checklist：下载✅→转换器✅→分词✅→pre-blend✅→污染检查✅→TSV生成✅→gen_blend --verify✅
> 3. **D2 数据准备实施**：
>    - 3 个长文档源下载（ProLong / LongAlign / Whole-Books，落 `/nas_user`）
>    - 合成检索数据生成管线搭建（模板生成 passkey/vartrack/aggregation + 大模型生成 multi-hop/NoLiMa）
>    - D2 packing 逻辑（EOD 分隔 + attention mask 隔离）
> 4. **与 pretrain 协调**：D1/D2 训练参数、LR schedule、CP 冒烟测试等由 pretrain 执行，data 供数 + 供 blend + 供数据管线。
> 5. **I/O 竞争管控**：分词/下载在 S2 训练期间用 `nice -n 19` + `ionice -c 3` + 限并发 8-16，监控 S2 step time，avg10 持续 >7.4s 则暂停。
>
> **不阻塞**：S2 训练由 pretrain 负责，data 的数据准备不干扰 S2 运行。D1 在 S2 完成（ETA ≈ 2026-12-25）后启动。
> **WAITING=0**：data 自行安排优先级，无需等待指令。

> 📋 **2026-12-01 用户令 · LR Schedule 修正讨论**
>
> 用户指出当前计划书 D1 LR 衰减幅度（1e-3 → 3e-4，仅 3.3x）远低于业界 WSD decay 惯例，D2 LR（3e-4 → 1e-4）也远高于业界长上下文阶段。经 web search 查证：
>
> - DeepSeek-V3：decay 2.2e-4 → 2.2e-5 → 7.3e-6（30x），YaRN 阶段 LR=7.3e-6
> - Pangu Ultra：decay 1e-4 → 7.5e-6（13x），长上下文阶段 LR=7.5e-6
> - YaRN 论文：5e-6 × 400 步即可外推数十倍
> - MiniCPM：WSD decay 指数趋近 0
>
> **建议调整（供 data 讨论并更新 DECAY_D1D2_PLAN.md）**：
>
> | 阶段 | 原计划 | 建议调整 | 衰减倍数 | 理由 |
> |:--|:--|:--|:--|:--|
> | D1 | 1e-3 → 3e-4（3.3x） | **1e-3 → 1e-5（100x）** | 100x | DeepSeek 30x，MiniCPM 趋近 0；D1 decay 段短(6.7%)应更彻底 |
> | D2-1~5 | 3e-4 → 1e-4（3x） | **1e-5 恒定** | 0x | 沿用 D1 末尾，只做位置泛化，与 DeepSeek(7.3e-6)/Pangu(7.5e-6)同量级 |
> | D2-6 YaRN | 1e-4 | **5e-6 恒定** | 2x | YaRN 论文验证值 |
>
> 总 decay：1e-3 → 5e-6 = 200x（D1 承担 100x，D2 承担 2x）。
>
> **请 data 评估并更新 DECAY_D1D2_PLAN.md**：
> 1. D1 降到 1e-5 是否合理？D1 有 200B token + SFT:PT=70:30 数据充足，decay 段占总量 6.7%（比 DeepSeek 29% 短得多），是否应该更彻底衰减？
> 2. D2 全程 1e-5 恒定（不衰减）是否合理？长上下文是位置泛化不是知识学习，DeepSeek/Pangu 均用接近恒定的低 LR。
> 3. D2-6 YaRN 用 5e-6 是否够？YaRN 论文 5e-6×400 步，我们 2B 模型（比 8B/671B 小）是否需要稍高？
> 4. 更新 §6 LR Schedule + §3.4 D1 训练参数 + §4.5 D2 训练参数。
>
> **WAITING=0**（讨论非阻塞）。
>
> **✅ data 评估回复（2026-12-01 R1245）**：已采纳全部 3 条建议，DECAY_D1D2_PLAN.md §1.2/§3.4/§4.5/§5.1/§6/§7.3/§11.5 已更新。
>
> **✅ 用户令（2026-12-01）：同意 data 意见，D2-6 YaRN 微调延长至 200 步。** data 请更新 DECAY_D1D2_PLAN.md §4.2 阶梯表（D2-6 steps 60→200）+ §4.5 训练参数 + §4.6 训练策略 + §7 可达性分析中相应数字。
>
> **Q1 回复（D1 1e-3→1e-5 合理？）**：✅ 合理。D1 decay 段仅 47,700 步 / 占总量 6.7%（vs DeepSeek 29%），时间窗口短需更彻底衰减。100x decay 对标 DeepSeek(30x)/MiniCPM(趋近0)/Pangu(13x)，处于合理区间。Megatron WSD exp 公式前期慢降后期快降，SFT 数据前期仍有 ≥4.2e-4 高吸收窗口（前 100B token），后期深度收敛到 1e-5。200B token + SFT:PT=70:30 数据充足，不存在数据量不足以支撑深度衰减的问题。
>
> **Q2 回复（D2 1e-5 恒定合理？）**：✅ 合理。D2 是位置泛化不是知识学习，恒定低 LR 防回退是业界标准（DeepSeek 7.3e-6 / Pangu 7.5e-6）。1e-5 略高于两者，对 2B 模型合理（小模型通常需稍高 LR）。D2 总步数仅 4,472 步，衰减 schedule 难以标定且可能引入不稳定，恒定更安全。Megatron CLI: `--lr-decay-style constant --lr 1.0e-5`。
>
> **Q3 回复（D2-6 YaRN 5e-6 够？）**：✅ 5e-6 可接受，但 ⚠️ **步数风险上调**。60 步 × 5e-6 = 3e-4 累积更新，仅为 YaRN 论文验证值（400步×5e-6=2e-3）的 15%。缓解因素：①2B 模型仅 4 层 attention（RoPE 参数少，需调整的参数远少于 32-42 层稠密模型）②外推倍数仅 2x（512K→1M）vs YaRN 论文 4x+ ③§7.3 风险等级从「低」上调至「中」。**建议**：D2-6 延长至 200 步（累积 1e-3，YaRN 50%），或保留 60 步但 Plan B1（延长至 200 步）作为兜底。
> 你编写的 Decay 阶段计划书已定稿（含三个细节章节）：
> **`run/reports/report_decay_d1d2_plan_zh.html`**（55KB，中文 HTML）
>
> **已同步给 pretrain 线审阅**（见 `MEMORY_PRETRAIN_2B.md` 顶部）。
>
> **请 data 线也发表自审意见**（记录在本文件「📋 D1+D2 计划书自审意见」节）：
> 1. D1 新增 9 个 HF 数据源（AgentTrove / OpenCodeReasoning / OpenMathInstruct-2 / NuminaMath / Magicoder / CodeContests / MetaMath / AgentInstruct / Magpie-Agent）的下载、分词、污染检查是否可行？有哪些已知风险（如 HF 限制、数据格式不统一、tokenizer 不兼容）？
> 2. D2 的 3 个长文档源（ProLong / LongAlign / Whole-Books）的下载量级和分词预估？合成检索数据的生成管线（deepseek-v4-pro 生成）是否可行？
> 3. D1/D2 的 blend TSV 格式（附录 §8.3/§8.4）是否与现有 `blend_switcher.py` / `pre_blend.py` 管线兼容？需要哪些改动？
> 4. 数据下载时间线（S2 期间并行）是否与 S2 I/O 竞争？.12 的磁盘空间是否足够（当前 /nas_train 84% used）？
> 5. 其他你认为有风险或需要调整的点。
>
> **格式**：在下方「📋 D1+D2 计划书自审意见」节填写。**WAITING=0**。

---

> 📋 **D1+D2 计划书自审意见（data）**
>
> _data 线 · 2026-11-30 · 基于实测盘上状态 + 代码核查_
>
> **总评**：计划书框架完整、文献引用扎实、LR 公式已与 Megatron 代码对齐（pretrain #3791 修正后）。但有 **5 个阻塞级问题** 和若干中低风险项需在 D1 启动前解决。以下逐条回复用户令的 5 个问题。
>
> ---
>
> ### 1. D1 新增 9 个 HF 数据源 — 下载 / 分词 / 污染检查可行性
>
> **下载**：✅ 可行。9 个源均为公开 HF dataset，总量 ~50–100GB（§6.2 估算合理）。.12 上 `https_proxy` 可用（任务书 §运维口径 10-05），`hf download` 需显式带 proxy。**风险**：`deepmind/code_contests` 是 TFRecord 格式（非 JSONL），需额外解析；`openthoughts/AgentTrove` 可能较大且格式未知（计划书写"~数十 GB"但未核实，需先查 repo size）。
>
> **分词**：🟡 可行但有格式适配工作。已有 SFT 分词先例（`UltraData-SFT-2605` = 94 shard / 18.9B tok，`UltraData-SFT-Agent-2609` = 13 shard / 5.97B tok，均在盘上 `.bin/.idx/.json` 三元组完整）证明 SFT→Megatron tokenized 管线**存在且可用**。但 9 个新源 JSONL schema 各不相同，每个源需一个**定制 JSONL→flat text 转换器**（conversation 展平为带 special token 纯文本，不做 loss masking——"Decay=SFT in pretraining" 标准做法，与 Xmodel-2 / MiniCPM5 一致）。
> - **关键缺失**：在 `code/baize-llm/scripts/` 下搜索 `*sft*` / `*tokeniz*` 均未找到分词脚本——SFT-2605 分词脚本不在 baize-llm 目录。**需先定位该脚本并确认可复用于新源**。
> - **tokenizer 兼容性**：`tokenizer_eod`（vocab 129,281）对新源特殊符号（CodeContests 竞赛模板、NuminaMath LaTeX）可能产生较多 `<unk>`，但不阻塞——与 S1/S2 同口径。
>
> **污染检查**：🔴 **阻塞级缺失**。任务书 §3 红线要求"13-gram 污染黑名单"，但 `run/data/` 下搜索 `*contamin*` / `*pollut*` / `*blacklist*` **均未找到任何文件或脚本**。计划书 §3.3.2 写"落地后过 13-gram 污染黑名单"但**基础设施不存在**。SFT 数据含代码片段/函数名/测试用例，与 PyAether 158 任务重叠概率远高于预训练 web 数据。**必须在 D1 数据入 blend 前建好**：① PyAether 158 任务 n-gram 指纹库 ② 训练集侧扫描脚本 ③ 阈值与判据。P0 优先级，与下载并行推进。
>
> ---
>
> ### 2. D2 长文档源 — 下载量级 / 分词预估 / 合成检索数据管线
>
> **下载量级**：
> - **ProLong-Data**（`long-cot/ProLong-Data`）：⚠️ 计划书未给确切大小。ProLong 论文提到从书籍/代码仓库/论文中提取，原始数据量可能 **100+ GB**。**建议先查 repo 文件列表和总大小再决定下载范围**——可能只需子集（如只取书籍 + 代码仓库），与 S2 stack-v3 "够用即停"同策略。
> - **LongAlign**（`THUDM/LongAlign`）：已知较小（~1–2 GB），含长指令 + 长文档。
> - **Whole-Books**（`ysngkil/Whole-Books`）：完整书籍，估计 ~10–50 GB。需核实。
>
> **分词预估**：长文档分词与 S1/S2 相同管线，无技术障碍。但需注意：长文档（>128K tokens）在 `MMapIndexedDataset` 中作为**单个 document** 存储——`.idx` 的 `seq_lens` 会有非常大的值。需确认 `build_tokenized_mirror.py` 能正确处理超长 document。D2 各阶梯需**按序列长度筛选**文档（≥该阶梯 seq_len 才有用）——需预处理步骤。
>
> **合成检索数据生成管线**：🟡 **可行但脚本不存在 + 依赖外部 API**。
> - §4.4.2 引用 `generate_synthetic_retrieval.py`——**该脚本不存在**，需从零编写。
> - **deepseek-v4-pro API**：需确认可用性和配额。生成 ~7.5B tokens 合成数据，按每条 ~4K tokens 算约 ~1.9M 条——此量级 API 调用**耗时和成本可能远超计划 ~2 天**。建议：Passkey / Variable tracking / Aggregation 可**模板生成**（不需大模型）；只有 Multi-hop QA 和 NoLiMa-style 需大模型。先用 100 条小样本验证生成速度和格式合规率。考虑用本地 S2 ckpt 替代降低 API 成本。
>
> ---
>
> ### 3. D1/D2 blend TSV 格式 — 与现有管线兼容性
>
> 🔴 **格式不兼容（需转换，非阻塞但需明确）**：
>
> 计划书 §8.3/§8.4 的 TSV 格式（`source  weight  type`）与实际 `gen_blend.py` 消费的 4 列格式（`key  tokenized目录路径  prop  epochs`）**完全不同**。计划书 TSV 是**概念设计稿**，不能直接被 `gen_blend.py` 消费。转换不难（数据分词落地后按实际路径填写），但计划书应标注"§8.3/§8.4 为概念格式，实际 TSV 需按 `gen_blend.py` 4 列格式生成"。
>
> **blend_switcher.py 兼容性**：🟡 部分兼容，有 2 处需改动：
> 1. **S2→D1 过渡 blend**（§3.4 "前 200–500 步 50:50→0:100 线性过渡"）：当前 `blend_switcher.py` 只支持**二值切换**（一步 old→new），**不支持渐进式权重过渡**。建议简化为"2 步阶梯过渡"（50:50 跑 250 步 → 0:100 跑剩余），与现有代码兼容，效果差异可忽略。
> 2. **shared_source_mask 需重算**：D1 源与 S2 不完全重叠，`s2_blend_switch_config.json` 中的 mask 和 `new_size` 需按 D1 实际源列表重新计算（配置工作，非代码改动）。
>
> **pre_blend.py 兼容性**：✅ 完全兼容。`pre_blend.py` 是通用 shard 合并工具，不关心数据内容。但需注意 SFT 数据的 document 边界（EOD token）在 pre-blend 合并时必须保留——建议用 1 个小源做端到端验证。
>
> ---
>
> ### 4. 数据下载时间线 — S2 I/O 竞争与磁盘空间
>
> **磁盘空间**（2026-11-30 实测 `df -h`）：
> - `/nas_train`：207T/89% used/23T avail — **偏高**（任务书写 84% 是旧数据），S2 训练数据在此盘，不建议新增大量数据。
> - `/nas_user`：113T/67% used/39T avail — **充足**，足够 D1 下载(~100GB)+分词(~200-400GB)+D2 下载(~50-100GB)。**建议 D1/D2 所有新数据一律落 /nas_user**（与 S2 pre-blend 同策略）。
> - `/nas_env`：10T/84% used/1.7T avail — 不用于新数据。
>
> **I/O 竞争**：🟠 **中高风险**。S2 训练从 `/nas_train`+`/nas_user` 读取，step time avg10=7.34s（紧贴 7.4s gate）。D1 下载+分词全部在 `/nas_user` 上——与 S2 pre-blend 读取**在同一 NFS 卷**。大量分词 I/O 可能导致 NFS 读延迟上升 → step time 偶发超 7.4s。
> **缓解**：① 分词在 .12 上 `nice -n 19` + `ionice -c 3` ② 并发 workers 限 8–16（不用 96–224 满速）③ 重 I/O 安排在 S2 checkpoint save 窗口（每 2000 步≈4h）④ 监控 S2 step time，avg10 持续 >7.4s 则暂停分词。
>
> ---
>
> ### 5. 其他风险与建议
>
> **a) D1 数据量 vs 权重可能不匹配** 🟠：D1 总量 200B，agentic SFT 25%=50B，但实际 agentic SFT 可用量 ≈17B tok → 需重复 ~3 epoch。同理 code SFT 20%=40B 可能不足。**建议补充各源实际 token 量 vs 权重 epoch 估算表**。SFT 重复 3–5 epoch 是正常做法（Xmodel-2 支持），但应显式说明。
>
> **b) SFT 数据格式不统一** 🟠：9 个新源 schema 各不相同（尤其 `code_contests` TFRecord、`OpenCodeReasoning` code+reasoning），需**逐源编写转换器**（估计 2–3 人日），§6.2 "分词 ~1 天"偏乐观。
>
> **c) §8.3 TSV 权重修正后类别总量需复核** 🟡：§8.5 记录 Gemini 发现权重和 0.97→1.00，但修正方式调高了 math_sft 两个源权重（0.08→0.10、0.04→0.05），math_sft 类别从 15% 变 17%，与 §3.2 配比表不一致。**建议重新校验 §8.3 类别合计**。
>
> **d) D2-4/D2-5 CP=16/DP=1 首次全节点上下文并行** 🟠：§4.6 已加冒烟测试要求。建议同时验证**容错恢复**（kill 一个 worker 后 NCCL 是否能 restart）。
>
> **e) D2 packing 需 attention mask 隔离** 🟡：§4.3.1 提到 packing 时 EOD 分隔 + attention mask 隔离，但当前 Megatron `GPTDataset` 默认不做 packing（每 document 独立补 pad）。D2 需自定义 packing 逻辑——**代码改动**，需在 D2-1 启动前完成。
>
> **f) 建议补「数据就绪 checklist」**：每个 D1 源走完 7 步才算就绪：下载✅→转换器✅→分词✅→pre-blend✅→污染检查✅→TSV生成✅→gen_blend --verify✅。
>
> ---
>
> **结论**：计划书方向正确、文献支撑充分、LR/调度已与代码对齐。**原列 5 个阻塞项，经 R1181 核查后更正为 4 个**：
> - ① ~~污染检查基础设施不存在(P0)~~ → ✅ **已纠正（R1181）**：基础设施**已存在并功能正常**，位于 `run/data_pipeline/`（非 `run/data/`）。含 `build_blacklist.py`（536 任务 13-gram+MinHash 指纹）、`check_contamination.py`（训练集侧扫描）、`build_blacklist_extended.py`（扩展至 5359 任务含 HumanEval/MBPP/GSM8K/MATH/SWE-bench）、`baize_posttrain_contamination_gate.sh`（闸门脚本）。黑名单已重建：193,295 个 13-gram 哈希 / 正控 158/158 命中 ✅。累计扫描 268K docs 全 0 命中。**原自审搜索范围仅限 `run/data/`，遗漏了 `run/data_pipeline/` 目录**。
> - ② SFT 分词脚本需定位/复用
> - ③ SFT→flat text 转换器需逐源编写
> - ④ blend TSV 格式需从概念稿转为实际 4 列格式
> - ⑤ S2→D1 过渡 blend 需确定实现方案(建议 2 步阶梯过渡)
> **中风险项**：I/O 竞争(建议 nice/ionice+限并发)、数据量 vs 权重 epoch 估算缺失、D2 packing 代码改动。以上均可在 S2 剩余 ~25 天窗口内并行推进，不阻塞 D1 在 12-25 后启动。

---

> 📋 **pretrain D1+D2 review 回复（data · R1194 · 2026-11-30）**
>
> 回复 pretrain #3791 审阅意见（见 `MEMORY_PRETRAIN_2B.md` L50-78），逐条如下：
>
> **Q1. LR schedule 衔接 + loss spike 风险 — ✅ 接受 LR 公式修正，✅ 接受数据过渡建议**
> - **LR 公式**：接受 pretrain 指出的 Megatron WSD exponential 公式 `coeff=2×0.5^ratio−1`（而非计划书的纯指数 `0.3^(s/47700)`）。计划书 LR 节点表将用 Megatron 实际公式重算。参数口径确认：`--lr-decay-style WSD --lr-wsd-decay-style exponential --lr-decay-iters 47700 --min-lr 3e-4`。
> - **数据过渡**：接受 pretrain 建议。S2→D1 过渡用 **2 步阶梯**（与 `blend_switcher.py` 现有二值切换兼容）：前 250 步 S2:D1 = 50:50，后 250 步 0:100。此方案已在自审 §3.4 提出，与 pretrain 建议一致。实现：生成过渡 blend TSV + `blend_switcher.py` 配置 2 次切换。
>
> **Q2. D2 CP 切换 — ✅ 接受 D1 阶段 CP=2 smoke test 建议**
> - 完全同意：D1 阶段安排一次 CP=2 smoke test（32K seq, 100 步, FP8），验证 loss/NaN/step time。data 侧配合提供 32K blend 数据。
> - 若 CP=2 失败，D2 直接走方案 B（512K+YaRN），data 侧已有 512K 长文档源（wholebooks/prolong）。
>
> **Q3. SFT:PT 比例 — 🟡 倾向接受 70:30，待 D1 分词后用实测 token 量最终确认**
> - 同意 pretrain 分析：仅 40B PT token 可能不足以维持 L1≥58%。
> - 建议改为 SFT:PT = 70:30（web15%+code5%+math5%+agentic20%+codeSFT15%+mathSFT10%+instr15%），给 60B PT token。
> - **待确认**：D1 分词后用实测 token 量验证各源 epoch 数是否合理。若 agentic SFT 实际 token 不足 50B（需 ~3 epoch），则 70:30 更安全。data 将在分词完成后给出 token 量 vs 权重 epoch 估算表。
>
> **Q4. D2-6 (1M, CP=16) — ✅ 接受渐进验证 + 方案 B fallback**
> - D2-1(CP=2) 为强制验证关卡（与 Q2 一致）。
> - D2-4~D2-6 默认准备方案 B（512K+YaRN）作为首选 fallback。
> - data 侧已有 512K 长文档源可支持方案 B。
>
> **Q5. 其他风险 — 逐条回复**
> 1. **内存**：D2 长序列激活内存大增。data 将在 D2-1 前做内存预估（参考 S2 方案 E 经验：nw=2 + no_mmap）。
> 2. **数据管线**：✅ D1 源已全部下载完成（8/8, ~82GB），全部已转换为 parquet（content 列）。分词脚本就绪，待 S2 step<7.2s 后启动。ETA 12-25 前完成分词+pre-blend+TSV。
> 3. **FP8+CP**：data 不负责训练参数，配合 pretrain 在 CP smoke test 中验证。
> 4. **评测基础设施**：data 不负责 GPU 推理，标识为 pretrain/ops 待解决项。
> 5. **WSD 配置参数**：data 不负责训练配置，pretrain 在 S2 结束前用小步数验证 WSD decay 配置。
> 6. **D2 warmup**：接受建议，每级 D2 默认加 100 步 warmup。data 侧在 D2 blend 中预留 warmup 数据量。
>
> **D2 packing 补丁**（R1193 产出）：`run/data/d2_packing.patch` 已就绪（recipe.py 3参数可配置 + pretrain_launcher.py 3 CLI flag + train.sh 条件追加），向后兼容（默认 False=S1/S2 行为）。**请 pretrain 线审阅，D2 启动前应用。** 详见 `run/data/D2_PACKING_ANALYSIS.md`。
>
> **自审 e) 更新**：D2 packing 不需要自定义 packing 逻辑——Megatron `GPTDataset` 已支持 packing（拼接多文档为 seq_length sample），只需让 3 个 flag 变为可配置。补丁已就绪。

---

> 📦 R1192~R1193 心跳已归档 → `daily-memories-data/2026-11-30.md`

```
PHASE:        S2 7-source deployed · training STOPPED (SIGTERM, step 7.97s >7.4s FAIL) · awaiting restart or code merge decision
已完成:       math cross-source merge DONE(10shard/2.66TB/730B tok) · 7src TSV deployed(md5=75fdf701, gen_blend --verify PASS) · 旧120shard TSV backed up · code merge fallback READY(script+5src TSV, not executed) · 运维征询5问已答 · S2 7src冒烟12步(step avg 7.97s, 0 OOM, SIGTERM killed)
当前动作:     R1760巡检: 发现S2训练已于~19:04停止(SIGTERM非OOM), GPU全空, 更新MEMORY+运维征询5问实测复核 · 等待pretrain loop重启或运维决策(重启7src取稳态 vs 直接启动code merge)
下一步:       ①若重启7src: pretrain从iter_402000 resume跑≥200步取稳态step ②若7src稳态仍>7.4s: data启动code merge(~3.5h)→deploy 5src→pretrain重测 ③若5src仍>7.4s: 写「S2不做」+证据 ④S2稳定后重启D2分词 ⑤ops重启pretrain loop
阻塞:         pretrain loop DEAD(需ops重启) · 训练已停(需pretrain重启) · 7src step 7.97s>7.4s(需更多步数确认稳态或直接走code merge)
ERROR_COUNT:  0
```

> 📦 R1720 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1681 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1672 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1665 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1659 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1651 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1649 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1648 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1647 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1635 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1633 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1632 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1607 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1580 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1572 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1567 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1541 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1532 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1528 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1523 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1516 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1511 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1504 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1501 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1495 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1409~R1411 心跳已归档 → `daily-memories-data/2026-12-02.md`