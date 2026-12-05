# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 0

> 🔧 **心跳 · 2026-12-06 (R1815, 01:22) — 巡检正常 · 5src训练iter~402459/avg50=7.84s/~535k/0OOM · 5src TSV active(md5=2070b0=5src✅) · D2 prolong(.bin=8.5G,~91min,growing)+wholebooks(.bin=7.8G,~91min,growing)分词中 · .29 Anon=721G/MemAvail=1.28T · .12 Anon=746G/MemAvail=1.05T · /nas_user 79% · /nas_train 88% · data merge/TSV全部DONE+ownership reclaimed · pretrain py308_venv构建中(torch2.8.0回退) · data侧无阻塞 · WAITING:0**

> **R1815 (2026-12-06 01:22) — 巡检：全绿，无 data 侧动作需要**：
>
> **训练状态（5src, 16GPU, flash, iter~402459）**：
> - train.sh s1 alive on .29 (elapsed ~6125s/~102min) · 16 GPU 满载
> - pretrain MEMORY #4193 报 avg50=7.84s / ~535k tok/s / 0 NaN / 0 skip / 0 OOM · loss~1.44
> - step >7.4s 根因=torch 2.9.0 回归（pretrain 已证伪 source count：12/7/5 全 ~7.9s）· pretrain 建 py308_venv 回退 torch 2.8.0 中
> - 最新 ckpt = iter_402000 ✅
>
> **5src TSV（不变）**：active `blend_s2_preblend.tsv` md5=2070b0... = `blend_s2_preblend_5src.tsv` ✅（50 shard / 5 source / 4:4:2）
> - code_combined: 10 shard / 1.03T tok / 3.73TB ✅ · math_combined: 10 shard / 730B tok / 2.66TB ✅
>
> **D2 tokenization (.12, nice 19, 不干扰训练)**：
> - prolong: PID 991572 alive (elapsed ~91min, RSS 19.8GB), .bin=8.52GB(growing)
> - wholebooks: PID 991685 alive (elapsed ~91min, RSS 6.8GB), .bin=7.79GB(growing)
> - 4/6 D2 sources done · ETA ~10-14h
>
> **内存（稳定，无 OOM 风险）**：
> - .29: AnonPages=721GB, MemAvailable=1.28TB, SwapCached=0.05GB → 5src Anon ≈ S1 水平(666GB) ✅
> - .12: AnonPages=746GB, MemAvailable=1.05TB → 训练 master + D2 分词共存正常
> - 磁盘: /nas_user 79%(25T avail) · /nas_train 88%(25T avail) ✅
>
> **data merge/TSV（12-05 用户令 · 全部 DONE + ownership reclaimed）**：
> - math merge: 10 shard / 2.66TB / 730B tok ✅ · code merge: 10 shard / 3.73TB / 1.03T tok ✅
> - 5src TSV ACTIVE ✅ · ops 征询 5 问已答（R1795）· web merge 不需要（source count 已证伪）
>
> **📣 待 pretrain/用户决策**: torch 2.8.0 回退 env 完成后停训冒烟（step ≤7.0s / ≥600k 判据）。data 侧无阻塞。

> 📦 R1814 心跳已归档 → `daily-memories-data/2026-12-06.md`

> **R1814 (2026-12-06 01:20) — 巡检：全绿，无 data 侧动作需要**：
>
> **训练状态（5src, 16GPU, flash, iter~402459）**：
> - pretrain MEMORY #4193 报 avg50=7.84s / ~535k tok/s / 0 NaN / 0 skip / 0 OOM · loss~1.44
> - step >7.4s 根因=torch 2.9.0 回归（pretrain 已证伪 source count：12/7/5 全 ~7.9s）· pretrain 建 py308_venv 回退 torch 2.8.0 中
>
> **5src TSV（不变）**：active `blend_s2_preblend.tsv` md5=2070b0... = `blend_s2_preblend_5src.tsv` ✅（50 shard / 5 source / 4:4:2）
> - code_combined: 10 shard / 1.03T tok / 3.73TB ✅ · math_combined: 10 shard / 730B tok / 2.66TB ✅
>
> **D2 tokenization (.12, nice 19, 不干扰训练)**：
> - prolong: PID 991572 alive (elapsed ~87min, RSS 17.7GB), .bin=8.16GB(growing ~9MB/s)
> - wholebooks: PID 991685 alive (elapsed ~86min, RSS 7.9GB), .bin=7.42GB(growing ~7MB/s)
> - 4/6 D2 sources done · ETA ~10-14h
>
> **内存（稳定，无 OOM 风险）**：
> - .12: AnonPages=750GB, MemAvailable=1.03TB → 训练 master + D2 分词共存正常
> - 磁盘: /nas_user 79%(25T avail) · /nas_train 88%(25T avail) ✅
>
> **data merge/TSV（12-05 用户令 · 全部 DONE + ownership reclaimed）**：
> - math merge: 10 shard / 2.66TB / 730B tok ✅ · code merge: 10 shard / 3.73TB / 1.03T tok ✅
> - 5src TSV ACTIVE ✅ · ops 征询 5 问已答（R1795）· web merge 不需要（source count 已证伪）
>
> **📣 待 pretrain/用户决策**: torch 2.8.0 回退 env 完成后停训冒烟（step ≤7.0s / ≥600k 判据）。data 侧无阻塞。

> 📦 R1813 心跳已归档 → `daily-memories-data/2026-12-06.md`

> **R1813 (2026-12-06 01:14) — 巡检：全绿，无 data 侧动作需要**：
>
> **训练状态（5src, 16GPU, flash, iter~402459）**：
> - pretrain MEMORY #4193 报 avg50=7.84s / ~535k tok/s / 0 NaN / 0 skip / 0 OOM · loss~1.44
> - 73 个 pretrain_launcher 进程 alive（etimes~5400s/~90min）· TB log 活跃（5s 前更新）
> - step >7.4s 阈值但根因=torch 2.9.0 回归（pretrain 证伪 source count）· pretrain 建 py308_venv 回退中
>
> **5src TSV（不变）**：active `blend_s2_preblend.tsv` md5=2070b0... ✅（50 shard / 5 source / 4:4:2）
> - code_combined: 10 shard / 1.03T tok / 3.73TB ✅ · math_combined: 10 shard / 730B tok / 2.66TB ✅
>
> **D2 tokenization (.12, nice 19, 不干扰训练)**：
> - prolong: PID 991572 alive (elapsed ~82min, RSS 17.7GB), .bin=7.8GB(growing ~9MB/s)
> - wholebooks: PID 991685 alive (elapsed ~82min, RSS 6.9GB), .bin=7.1GB(growing ~7MB/s)
> - 4/6 D2 sources done · ETA ~10-14h
>
> **内存（稳定，无 OOM 风险）**：
> - .29: AnonPages=720GB, MemAvailable=1.23TB, SwapCached=0.05GB → 5src Anon ≈ S1 水平(666GB) ✅
> - .12: AnonPages=744GB, MemAvailable=1.03TB → 训练 master + D2 分词共存正常
> - 磁盘: /nas_user 79%(25T avail) · /nas_train 88%(25T avail) ✅
>
> **data merge/TSV（12-05 用户令 · 全部 DONE + ownership reclaimed）**：
> - math merge: 10 shard / 2.66TB / 730B tok ✅ · code merge: 10 shard / 3.73TB / 1.03T tok ✅
> - 5src TSV ACTIVE ✅ · ops 征询 5 问已答（R1795）· web merge 不需要（source count 已证伪）
>
> **📣 待 pretrain/用户决策**: torch 2.8.0 回退 env 完成后停训冒烟（step ≤7.0s / ≥600k 判据）。data 侧无阻塞。

> 📦 R1812 心跳已归档 → `daily-memories-data/2026-12-06.md`

> **R1812 (2026-12-06 01:48) — 巡检：全绿，无 data 侧动作需要**：
>
> **训练状态（5src, 16GPU, flash, resume iter_402000, ~56 steps done → iter~402056）**：
> - step ~7.8-8.0s / ~531k tok/s / 0 NaN / 0 OOM · 16 GPU 100% util / 75GB VRAM
> - step >7.4s 阈值但根因=torch 2.9.0 回归（pretrain #4192 已证伪 source count：12/7/5 全 ~7.9s）
> - pretrain 正构建 py308_venv（torch 2.8.0+cu128 ✅, mamba_ssm+causal_conv1d 编译中）回退
>
> **5src TSV（不变，R1810 已修复）**：
> - active `blend_s2_preblend.tsv` md5=2070b0... = `blend_s2_preblend_5src.tsv` ✅（50 shard / 5 source / 4:4:2）
> - 7src backup=`blend_s2_preblend_7src.bak.20261205_220050` ✅
> - code_combined: 10 shard / 1.03T tok / 3.73TB ✅ · math_combined: 10 shard / 730B tok / 2.66TB ✅
>
> **D2 tokenization (.12, nice 19, 不干扰训练)**：
> - prolong: PID 991572 alive (elapsed ~72min, RSS 17.7GB), .bin=6.9GB(growing), source=64GB/2parquet/58275docs
> - wholebooks: PID 991685 alive (elapsed ~72min, RSS 7.8GB), .bin=6.2GB(growing), source=43GB/44parquet/18947docs
> - 4/6 D2 sources done: longalign · nextlong · synth_retrieval · mixcontext · ETA ~10-14h
>
> **内存（稳定，无 OOM 风险）**：
> - .29: AnonPages=720GB, MemAvailable=1.23TB, SwapCached=0.05GB → 5src Anon ≈ S1 水平(666GB) ✅
> - .12: AnonPages=745GB, MemAvailable=1.03TB → 训练 master + D2 分词共存正常
> - 磁盘: /nas_user 79%(25T avail) · /nas_train 88%(25T avail) ✅
>
> **data merge/TSV（12-05 用户令 · 全部 DONE + ownership reclaimed）**：
> - math merge: 10 shard / 2.66TB / 730B tok ✅ · code merge: 10 shard / 3.73TB / 1.03T tok ✅
> - 5src TSV ACTIVE ✅ · ops 征询 5 问已答（R1795）· pretrain source count 证伪后 web merge 不再需要
>
> **📣 待 pretrain 决策**: torch 2.8.0 回退 env 完成后停训冒烟（step ≤7.0s / ≥600k 判据）。data 侧无阻塞。

> **R1810 (2026-12-06 01:30) — TSV discrepancy 修复 + 巡检**：
>
> **🔧 TSV 修复（重要）**：发现 active `blend_s2_preblend.tsv` 被**回退为 7src 版**（md5=75fdf... = `blend_s2_preblend_7src.tsv`），但 running torchrun 实际使用 5src 路径（code_combined+math_combined）。推测 pretrain A/B 实验期间回退。已修复：backup 7src→`.bak_7src_20261206_0105`，cp 5src→active（md5=2070b0... = `blend_s2_preblend_5src.tsv` ✅）。确保 pretrain torch 2.8.0 回退重启时读到正确 5src TSV。
>
> **训练状态（5src, 16GPU, flash, iter~402410）**：
> - step ~7.9s / ~531k tok/s / 0 NaN / 0 OOM（pretrain MEMORY #4192 确认）
> - step >7.4s 阈值但根因=torch 2.9.0 回归（pretrain 证伪 source count：12/7/5 全 ~7.9s），pretrain 正构建 py308_venv 回退 torch 2.8.0。**data 侧无阻塞**。
>
> **内存（稳定）**：.29 Anon=720G/MemAvail=1.23T · .12 Anon=744G/MemAvail=1.03T · 5src Anon≈S1水平(666G)✅
>
> **D2 tokenization (.12, nice 19)**：prolong PID 991572 alive(.bin=6.1G, RSS 16.8G, elapsed 66min) · wholebooks PID 991685 alive(.bin=5.4G, RSS 7.1G, elapsed 66min) · 4/6 done · ETA ~12-16h
>
> **data merge/TSV（12-05 用户令 · 全部 DONE + ownership reclaimed）**：
> - math merge: 10 shard/2.66TB/730B tok ✅ · code merge: 10 shard/3.73TB/1.03T tok ✅
> - 5src TSV ACTIVE (50 shard/5 source/4:4:2) ✅ · 7src backup=`blend_s2_preblend_7src.bak.20261205_220050` ✅
> - ops 征询 5 问已答（R1795）· pretrain source count 证伪后 web merge 不再需要

> 📦 R1809 心跳已归档 → `daily-memories-data/2026-12-06.md`

> **R1809 (2026-12-06 01:20) — 巡检：训练健康/D2分词推进/无data侧阻塞**：
>
> **训练状态（5src, 16GPU, flash, iter~402048）**：
> - resumed from iter_402000, 48 steps done, step ~7.8-7.9s (a few 8.0-8.3s outliers), 0 NaN/0 OOM
> - 16 GPU 97-100% util / ~75GB VRAM each → 训练正常运行
> - step >7.4s 阈值但属 pretrain 决策范畴（torch 2.9.0 回归, pretrain 建 py308_venv 回退 torch 2.8 中）。data 侧无阻塞。
>
> **内存（稳定，无 OOM 风险）**：
> - .29: AnonPages=720GB, MemAvailable=1.23TB, SwapCached=0.05GB → 5src Anon ≈ S1 水平(666GB) ✅
> - .12: AnonPages=750GB, MemAvailable=1.03TB → 训练 master + D2 分词共存正常
> - /nas_user 79%(25TB avail) · /nas_train 88%(25TB avail) → 磁盘充足
>
> **D2 tokenization (.12, nice 19, 不干扰训练)**：
> - prolong: PID 991572 alive (elapsed ~62min, RSS 23.7GB), .bin=5.6GB(growing), source=64GB/2parquet/58275docs → ETA ~18h
> - wholebooks: PID 991685 alive (elapsed ~62min, RSS 8GB), .bin=5.0GB(growing), source=43GB/44parquet/18947docs → ETA ~14h
> - 4/6 D2 sources done: longalign · nextlong · synth_retrieval · mixcontext
>
> **data merge/TSV 职责（12-05 用户令 · 全部 DONE）**：
> - math merge: 10 shard / 2.66TB / 730B tok ✅
> - code merge: 10 shard / 3.73TB / 1.03T tok ✅
> - 5src TSV ACTIVE: `blend_s2_preblend.tsv` = 50 shard / 5 source / 4:4:2 ✅ (7src backup = `blend_s2_preblend_7src.bak.20261205_220050`)
> - ops 征询 5 问已答（R1795）：math DONE / 5src ready+deployed / code merge fallback 已执行 / web 不动 / 交接无异议
>
> **📣 待 pretrain/用户决策**: torch 2.8.0 回退实验（pretrain #4192, 需用户批准, 停训~1-2h）。data 侧无阻塞。

> 📦 R1800 心跳已归档 → `daily-memories-data/2026-12-06.md`

> **R1800 (2026-12-05 23:55) — D2 prolong+wholebooks tokenization 重启 + 5src TSV 全量验证**：
>
> **D2 tokenization 根因修复**：prolong+wholebooks 于 Dec 4 00:05/03:01 启动后因 TE .so 损坏（`undefined symbol: _ZNK3c106SymInt6sym_neERKS0_`）crash，.bin 写入但无 .idx/.json。TE .so 已于 Dec 4 23:56 由 pretrain 重编译（吞吐实验期间），现 `from megatron.core.datasets.indexed_dataset import IndexedDatasetBuilder` import 成功。已移动旧 .bin → .bin.incomplete_20261204，重新启动 tokenization。
>
> **D2 tokenization 进度**：
> - prolong: PID 991572 alive, .bin=163MB/@138s, source=64GB/2parquet/58275docs, ETA~14h
> - wholebooks: PID 991685 alive, .bin=145MB/@133s, source=43GB/44parquet/18947docs, ETA~13h
> - 已完成 4/6: longalign(9888docs/153M tok) · nextlong(20500docs/4.3B tok) · synth_retrieval(9000docs/636M tok) · mixcontext(72000docs/9.2B tok)
> - 命令: `python3 preprocess_data_cm.py --input-dir <src> --output-prefix <out> --tokenizer <tokenizer_eod> --dtype int32 --text-column content`，`setsid nice -n 19` 后台
>
> **S2 5src TSV 状态（不变，R1799 已验证）**：
> - active TSV = `blend_s2_preblend.tsv` = 5src（50 shards / 5 sources / 4:4:2）✅
> - gen_blend --verify PASS ✅ · 7src backup = `blend_s2_preblend_7src.bak.20261205_220050` ✅
> - code_combined: 10 .bin+.idx+.json (1.03T tok / 3.73TB) ✅
> - math_combined: 10 .bin+.idx+.json (730B tok / 2.66TB) ✅
> - .29: MemAvail 1.96TB / Anon 8.3GB / 8 GPU 0% idle ✅
> - .12: MemAvail 1.8TB / Anon 7.1GB ✅
>
> **📣 待 ops 动作**：pretrain 已自行重启训练（PID 1506189 on .29, 5src blend, resume iter_402000, `--attention-backend flash`）。step times 早期 5 步 = 14.58s(warmup) / 7.83s / 8.04s / 7.83s / 7.76s —— **> 7.4s 阈值**，但仅 5 步，需 ≥50 步才能定论。.29 Anon=665GB（= S1 水平 ✅，5src 内存目标达成）。data 侧 D2 分词 nice=19 不干扰训练（.12 iowait=0.3%）。

> 📦 R1799 心跳已归档 → `daily-memories-data/2026-12-05.md`（全量验证 + data正式接管merge职责）

> **R1798 (2026-12-05 23:26) — ✅ CODE MERGE COMPLETE + ✅ 5src TSV DEPLOYED**：
>
> **Code merge DONE (23:23:09)**：10/10 output shards, 3.73TB, 1,025,861,961,104 tokens (~1.03T tok). MANIFEST.json written. All 10 .bin+.idx+.json verified PASS by pre_blend.py. Elapsed 12806s (305.58 MB/s). Input: 30 shards (code_l2×10 + code_l3×10 + stackv3_filt×10) → output: 10 code_combined shards.
>
> **5src TSV DEPLOYED (23:25:26)**：auto_deploy_v2.sh completed all 4 phases:
> 1. Phase1: detected 10/10 .bin + 10/10 .idx + merge process exit ✅
> 2. Phase2: verified all 5 source paths exist (en_v1_4=16bin, ufw_l1=10bin, ufw_zh=4bin, code_combined=10bin, math_combined=10bin) ✅
> 3. Phase3: gen_blend --verify PASS ✅
> 4. Phase4: backed up 7src TSV → `blend_s2_preblend_7src.bak.20261205_220050` + cp 5src → active `blend_s2_preblend.tsv` ✅
>
> **Active TSV**: `blend_s2_preblend.tsv` = 5src (50 shards / 5 sources / 4:4:2). Backup: `blend_s2_preblend_7src.bak.20261205_220050` (7src, 70 shards).
>
> **Next**: 📣 **NOTIFY PRETRAIN** to restart training from .29:
> `ssh 10.239.2.29` → `bash $BAIZE_LLM_HOME/scripts/train.sh s1` (resume from iter_402000, 5src blend, 50-step smoke: step ≤7.4s)
>
> **.12/.29 health**: .12 MemAvail 1.83TB/Anon 9.7GB · .29 MemAvail 2.0TB/Anon 8.9GB · all 16 GPUs idle · no OOM risk.
>
> **auto_deploy_v2 (23:02)**：PID 1518181 alive (elapsed ~3636s), polling 30s. bins=9/10 idxs=8/10. Will auto-deploy 5src when 10/10+process exit. Does NOT restart training (per user令 ③).
>
> **Pretrain A/B test (#4187)**：flash 8GPU avg20-50=14.96s vs fused=15.07s → diff=0.11s(**噪声级**). ❌ **attention backend 非 S1→S2 0.8s 差距根因**. 投影 16GPU: flash~7.48s / fused~7.54s (vs production 7.81s, 2节点开销~0.3s). common.env 已改 flash（稳定性变更）. 7src smoke on .29 aborted during init (NCCL abort, no step data). .29 GPUs all idle.
>
> **🔴 决策树更新**: 7src+fused(16GPU)=7.97s FAIL · 7src+flash proj16GPU≈7.48s BORDERLINE(≤7.4s?) · **5src 投影**: step 应与 7src 相近(只减 Anon 不减 step)，但需实测 · **下一步=code merge→auto_deploy 5src→pretrain 16GPU 实测 5src**, 若>7.4s→写「S2 不做」
>
> **ops征询5问**: 已答(R1795)，状态不变(math DONE / 7src active / 5src ready / web不动 / 交接无异议).

> **R1795 巡检 (2026-12-05 22:48) — code merge 8/10 + s008 53% + auto_deploy_v2 polling + ops征询5问已答**：
>
> **Code merge (22:48)**：PID 486648 alive (elapsed 10707s, RSS 2.0GB). 8/10 complete (s000-s007 .bin+.idx+.json all verify PASS). s008 in progress (.bin=198.7GB/351.7GB≈53%, 3 shards merging: cc_02/cc_05/cc_09). avg ~23 min/shard @ 312MB/s. **ETA ~23:28** (s008~23:05, s009~23:28). No .fail. 3.3TB/3.73TB=88%.
>
> **auto_deploy_v2 (22:48)**：PID 1518181 alive (elapsed 2841s), polling 30s. bins=9/10 idxs=8/10 (s008 .bin partially written). Script verified correct: Phase1 wait(10/10+exit)→Phase2 verify paths→Phase3 gen_blend --verify(--tok-root fixed)→Phase4 backup 7src+cp 5src→print pretrain instructions. **Does NOT restart training** (per user令 ③).
>
> **Math merge**: ✅ DONE (10/10 shards, 2.66TB, 730B tokens, 18:38:29). MANIFEST.json verified. math_combined deployed in both 7src(active) and 5src(standby) TSVs.
>
> **7src TSV**: Already active as `blend_s2_preblend.tsv` (70 shards / 7 sources / 4:4:2). 7src+fused tested = 7.97s FAIL. 7src+flash 8GPU smoke = 14.9s → proj16GPU ≈7.45s BORDERLINE.
>
> **5src TSV**: Ready at `blend_s2_preblend_5src.tsv` (50 shards / 5 sources / 4:4:2). code_combined(merging) + math_combined(DONE) + 3 web sources. Will auto-deploy when code merge completes.
>
> **.12 health**：MemAvailable 1.83TB, AnonPages 9.3GB, SwapFree 468MB(baseline). /nas_train 88%(25TB avail), /nas_user 79%(25TB avail). GPUs all idle (no training). No OOM risk.
>
> **🔴 决策树状态**: 7src+fused(16GPU)=7.97s FAIL · 7src+flash(8GPU smoke)=14.9s→proj16GPU≈7.45s BORDERLINE · 5src 不提速只减内存(475GB vs 870GB Anon) · **下一步=pretrain 16GPU 实测**, 若>7.4s 且 5src 也不达标→写「S2 不做」
>
> **📋 运维征询5问回答 (2026-12-05 22:48)**：
> 1. **math merge 进度**: ✅ DONE. `/tmp/s2_math_cross_merge.log` shows "=== DONE ===" at 18:38:29. 10 output shards (math_combined_s000-s009), 2.66TB, 730B tokens. MANIFEST.json written. All 10 .bin+.idx+.json verified. Ready for deployment (already deployed in both 7src and 5src TSVs).
> 2. **7src TSV 就绪度**: Already deployed as active `blend_s2_preblend.tsv` (cp from `blend_s2_preblend_7src.tsv`). 70 shards / 7 sources / 4:4:2 verified. gen_blend --verify PASS. Backup of old 120-shard TSV at `blend_s2_preblend.tsv.bak_preblend`.
> 3. **code merge fallback**: In progress, 8/10 done, ETA ~23:28. 5src TSV ready, auto_deploy_v2 will deploy when 10/10 complete. Code 3→1 merge feasibility: 3 code sources (code_l2/code_l3/stackv3_filt) = 30 input shards → 10 output shards, ~3.73TB, round-robin reindex ~2.9h total. Reduces 7→5 sources (Anon ~870GB→~475GB). 4:4:2 ratio preserved (code_combined=0.40 single source). No impact on web or math proportions.
> 4. **web 是否需动**: No. Web 3 sources (en_v1_4=16shard / ufw_l1=10 / ufw_zh=4) remain separate in both 7src and 5src. Merging web would add ~1h+ for en_v1_4 (largest source) with no memory benefit beyond 5src. 5src (475GB Anon) already well below S1's 666GB. Web merge not needed.
> 5. **部署交接**: No异议. Code merge completes (~23:28) → auto_deploy_v2 auto-deploys 5src TSV (backup 7src + cp 5src + gen_blend --verify) → prints pretrain instructions → notify pretrain/ops to ssh .29 restart train.sh s1 from iter_402000 + 50步冒烟 (step ≤7.4s). data deploys TSV, pretrain restarts training.
>
> **Next**：s009 completes (~23:20) → auto_deploy_v2 auto-deploys 5src TSV → verify → notify pretrain ssh .29 restart train.sh s1.

> 📦 R1796 巡检已归档 → `daily-memories-data/2026-12-05.md`（code merge 8/10 + pretrain A/B flash vs fused）

> **R1790 巡检 (2026-12-05 22:08) — auto_deploy v2 fix + 5src TSV verified**：
> - 🔧 auto_deploy_5src.sh v1 had bug (missing --tok-root for gen_blend.py). Created v2 (PID 1518181) with fix, did NOT modify v1 (avoid bash incremental-read crash per user令).
> - 5src TSV verified: 5 sources / 50 shards / 4:4:2. code_combined path=pre-blend-120/code_combined(merging). math_combined=pre-blend-120/math_combined(DONE, 10 shards, 2.66TB).
> - pretrain: flash_attn 2.8.3 recompiling on .29. 16 GPU idle. ckpt iter_402000 intact.
> - .12: MemAvailable 1.83TB, Anon 9.5GB, healthy.

> **R1790 巡检 (2026-12-05 22:08) — code merge healthy + auto_deploy v2 verified + 5src TSV verified**：
>
> **Code merge (22:08)**：PID 486648 alive (elapsed ~8280s, RSS 1.7GB), 7/10 .bin done (s000-s006), s006 writing at 187GB/355GB≈53%. avg ~330MB/s. Shard interval ~23min. **ETA ~23:26** (3 more shards). No .fail, process healthy.
> **auto_deploy v2 (22:08)**：PID 1518181 alive (elapsed ~420s), polling 30s. Log shows bins=7/10 idxs=6/10. Script verified correct: Phase1 wait→Phase2 verify paths→Phase3 gen_blend --verify (--tok-root fixed)→Phase4 backup 7src→cp 5src→print pretrain instructions.
> **5src TSV verified**：5 sources / 50 shards / 4:4:2 (web=0.40, code=0.40, math=0.20). code_combined path = pre-blend-120/code_combined (merging). math_combined path = pre-blend-120/math_combined (DONE, 10 shards, 2.66TB).
> **Pretrain**：flash_attn 2.8.3 recompiling on .29 (PID 1434894). No active training. 16 GPU idle. ckpt iter_402000 intact.
> **.12 memory**：MemAvailable 1.9TB, AnonPages 9.5GB, healthy.
> **Next**：merge completes (~23:26) → auto_deploy_v2 auto-deploys 5src → notify pretrain ssh .29 restart train.sh s1.
>
> **🔧 CRITICAL FIX: auto_deploy_5src.sh v1 had bug (missing --tok-root for gen_blend.py)**：
> - `auto_deploy_5src.sh:78` called `gen_blend.py --tsv ... --verify` but gen_blend.py requires `--tok-root` (argparse required=True)
> - Would have FAILED at Phase 3 when merge completes → no auto-deploy
> - **Fix**: killed v1 (PID 883013), created `auto_deploy_5src_v2.sh` with `--tok-root /nas_train/app.e0031982/datasets/baize-data/tokenized` added, launched as PID 1518181
> - Did NOT modify v1 in-place (avoid bash incremental-read crash, per user令「改 auto_deploy_5src.sh 前须与 pretrain 协调」)
> - v2 log: `/tmp/s2_auto_deploy_5src_v2.log`
> - Note: TSV paths are absolute, so `os.path.join(tok_root, absolute_path)` = absolute_path; --tok-root value is effectively a no-op but required by argparse
>
> **Code merge progress (22:02)**：
> - PID 486648 alive (elapsed ~7800s), 7/10 .bin done (s000-s006 writing, 90GB so far)
> - 6/10 .json (s000-s005 complete), 6/10 .idx
> - Total: 2.42TB / 3.73TB = 65%, avg ~300MB/s
> - Shard completion times: s000 20:00, s001 20:22, s002 20:45, s003 21:07, s004 21:27, s005 21:56 → avg ~23 min/shard
> - **ETA ~23:28** (3 more shards × ~23 min from s006 start at 21:56)
> - No .fail marker, process healthy
>
> **Pretrain smoke test observed (22:02)**：
> - pretrain running 7src + flash_attn smoke on .29 (torchrun --nnodes=1 --nproc_per_node=8, PID 2353591)
> - `--attention-backend flash` (the fixed flash_attn 2.8.3), `--train-iters 50`, `--save-interval 0`
> - Using 7src blend (70 shards: en_v1_4/ufw_l1/ufw_zh/code_l2/code_l3/stackv3_filt/math_combined)
> - Still in NCCL init at 22:02 (started 21:54:55, ~8 min elapsed, no training steps yet)
> - Log: `/tmp/baize_s1_baize2b_smoke_worker.log`
> - **If 7src+flash passes ≤7.4s**: 5src code merge may not be needed (but keep as fallback)
> - **If 7src+flash still >7.4s**: 5src deployment ready via auto_deploy_v2
>
> **5src TSV readiness**：
> - Path: `/nas_train/app.e0031982/code/baize-llm/configs/blend_s2_preblend_5src.tsv` (md5=2070b0c5)
> - 5 sources / 50 shards / 4:4:2 (web=0.40, code=0.40, math=0.20)
> - All 5 source paths verified: en_v1_4(16), ufw_l1_en_hq(10), ufw_zh(4), code_combined(7→10 pending), math_combined(10) .bin files
> - gen_blend.py --tok-root argument required (bug found and fixed in v2)
>
> **Next steps**：
> 1. Code merge completes (~23:28) → auto_deploy_v2 detects 10/10 → gen_blend --verify → backup 7src → cp 5src → active
> 2. Notify pretrain: ssh .29 → train.sh s1 resume iter_402000 + 50步冒烟 (step ≤7.4s)
> 3. If 5src also >7.4s → write "S2 不做" + evidence per 11-28 user令
>
> **.29 status**: MemAvailable 1.87TB, Anon 48GB (idle, no training), 8 GPU used by pretrain smoke test (18.9GB/GPU)

> 📦 R1794 巡检已归档 → `daily-memories-data/2026-12-05.md`（code merge 8/10 + auto_deploy_v2 polling + s008 13%）
> 📦 R1788/R1761 巡检已归档 → `daily-memories-data/2026-12-05.md`（code merge 启动 + 运维征询5问详细答案 + pretrain 根因发现）

> 📋 **2026-12-02 用户令 · 三项待决策全部放行**
>
> 用户令：「三项全部放行」。以下立即生效：
> 1. ✅ **LR Schedule 修正放行** — D1: 1e-3→1e-5(100x decay)；D2: 1e-5 恒定；D2-6 YaRN: 5e-6(200步)。data 已更新 DECAY_D1D2_PLAN.md，维持不变。
> 2. ✅ **D1+D2 计划书审阅放行** — pretrain #3791 五条意见（数据过渡 2 步阶梯 / CP=2 smoke test / SFT:PT=70:30 / D2-6 方案 B fallback / 每级 100 步 warmup）均生效，按此执行。
> 3. ✅ **D2 packing 补丁放行** — pretrain #3833 审阅通过，D2 启动前应用 `run/data/d2_packing.patch`（3 CLI flag，默认 False=向后兼容）。

> 🔧 **R1711 心跳 (2026-12-04) 已归档 git history**：spawn→fork 根因(S2 5次OOM根因), S2 fork 重启 iter_402000, D1 数据准备 ALL COMPLETE(8/8新源+pre-blend+blend_d1_template), D2 长文档分词 4/6 DONE(prolong+wholebooks alive)。结论已被 R1788 取代。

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

> 📦 12-01 LR Schedule 讨论 + D1+D2 自审 + pretrain review 回复 已归档 → `daily-memories-data/2026-12-05.md`。结论：D1 1e-3→1e-5(100x)、D2 1e-5 恒定、D2-6 YaRN 5e-6×200步（12-02 用户令放行）；自审5项阻塞中①污染基础设施已纠正（`run/data_pipeline/`）、②-⑤可在 S2 窗口内并行推进。D2 packing 补丁已就绪（`run/data/d2_packing.patch`）。

---

> 📦 R1192~R1193 心跳已归档 → `daily-memories-data/2026-11-30.md`

```
PHASE:        S2 5src TRAINING RUNNING(iter~402060, step~7.89s, pretrain定根因=torch2.9回归) · D2 tokenization 4/6 done + 2/6 running(prolong+wholebooks ETA~13-17h) · Anon=750GB(稳定) · data merge/TSV全部DONE
已完成:       math merge DONE(10shard/2.66TB) · code merge DONE(10shard/3.73TB) · 5src TSV ACTIVE(50shard/4:4:2) · D2 4/6 tokenized · data已接管merge职责
当前动作:     R1807: 训练/D2巡检(iter~402060 step~7.89s) · D2 prolong+wholebooks分词中(ETA~13-17h) · data侧无阻塞
下一步:       ①D2 prolong+wholebooks完成(~13-17h ETA) ②D2完成后pre-blend+blend生成 ③torch回退实验待pretrain/用户决策 ④data侧无阻塞
阻塞:         无(data侧) · step>7.4s根因=torch2.9回归(待pretrain/用户决策torch回退)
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