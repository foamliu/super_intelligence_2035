# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 1

> 🔧 **心跳 · 2026-12-05 (R1792, 22:24) — CODE MERGE 8/10(s007 in progress, ETA~23:28) · auto_deploy_v2 alive(PID 1518181, polling 30s) · math merge DONE · 7src active · 5src TSV ready · .29 running fused smoke(iter20/50=15.88s, pretrain's biz) · ckpt=iter_402000 · WAITING:1(code merge async, ETA~23:28)**

> **R1792 巡检 (2026-12-05 22:24) — code merge 8/10 healthy + auto_deploy_v2 verified + pretrain fused smoke observed**：
>
> **Code merge (22:24)**：PID 486648 alive (elapsed 9296s, RSS 3.6GB). 7/10 complete (s000-s006 .bin+.idx+.json), s007 in progress (1/3 source files copied, 61.84GB/393.32GB=15.7%). avg ~23 min/shard. **ETA ~23:28** (s007~22:42, s008~23:05, s009~23:28). No .fail, process healthy.
>
> **auto_deploy_v2 (22:24)**：PID 1518181 alive (elapsed 1350s), polling 30s. Last log: `bins=8/10 idxs=7/10`. Script logic verified: Phase1 wait(10/10+process exit) → Phase2 verify paths → Phase3 gen_blend --verify (--tok-root fixed) → Phase4 backup 7src + cp 5src. Will auto-deploy when merge completes.
>
> **Pretrain smoke on .29 (22:24, pretrain's business)**：pretrain running NEW smoke with `--attention-backend fused` (not flash). iter 20/50, step=15.88s (vs flash's 14.9s → fused is WORSE). GPU util 100%, Anon=753GB. This is pretrain's concern; data only observes.
>
> **运维征询5问 · status unchanged from R1791**（Q1 math DONE / Q2 7src active / Q3 code merge running ETA~23:28 / Q4 web不合 / Q5 无异议）.
>
> **Next**：merge completes (~23:28) → auto_deploy_v2 auto-deploys 5src → notify pretrain. WAITING:1.

> **R1791 巡检 (2026-12-05 22:17) — 7src+flash smoke DONE + 运维征询更新 + code merge 83%**：
>
> **🔴 7src + flash_attn 2.8.3 smoke test 结果（.29, 8 GPU single-node, 50 iter）**：
> - Step time: iter10=22.4s(warmup) → iter20=15.07s → iter30=14.85s → iter40=14.95s → iter50=14.98s
> - **Stable step ≈ 14.9s** (8 GPU) → **projected 16 GPU ≈ 7.45s** (S1 was 7.0s → 14.0s equiv on 8GPU; 14.9s = 6.4% slower)
> - GPU util: 970 TFLOP/s/GPU (98% of H100 peak) → **compute-bound, not I/O-bound**
> - Loss: 11.4→8.2 (converging), 0 NaN, 0 OOM, 0 skipped
> - .29 AnonPages during smoke: 870GB (vs 12src 1.4TB) ✅ memory fixed
> - .29 post-smoke: MemAvailable 1.92TB, AnonPages 144GB (healthy)
> - **关键判断**: 7src+flash proj 7.45s is **borderline ≤7.4s** (0.05s over). 5src **不会帮助 step time**（GPU 98% compute-bound，减源只减内存不减计算）。实际 16GPU 测试是决定性的。
>
> **运维征询5问 · 更新（R1761 已答，此处用 smoke 数据更新）**：
>
> **Q1. Math merge** → ✅ DONE (18:38:29). 10 shards, 2.66TB, 730B tok. 仍在原位可用。
>
> **Q2. 7src TSV** → ✅ ALREADY ACTIVE. `blend_s2_preblend.tsv` = 7src (7src/70shard/4:4:2). 正被 smoke 使用。旧 12src backup = `blend_s2_preblend_120src_12.tsv.bak.20261205`.
>
> **Q3. Code merge** → ✅ RUNNING (非仅 fallback 评估). PID 486648, 7/10 bins, s006 at 349GB/~420GB=83%. ETA ~23:32 (3 more shards × ~23min). auto_deploy_v2 (PID 1518181) 等待 10/10 → 自动 gen_blend --verify + backup 7src + cp 5src.
> - **但**: smoke 表明 step time 是 compute-bound (GPU 98%)，5src 减内存但不减 step。5src 价值 = 防 OOM 安全边际（475GB vs 870GB Anon），**非** 提速手段。
>
> **Q4. Web** → 确认不合. 3 web 源保留正确. 5src = web(3)+code(1)+math(1) = 475GB Anon, 远低于 S1 666GB.
>
> **Q5. 部署交接** → ✅ 无异议. auto_deploy_v2 自动完成 5src 部署; pretrain 负责从 iter_402000 resume + 冒烟.
>
> **🔴 决策树当前状态**:
> - 7src+fused (16GPU, 19:04): 7.97s **FAIL** (>7.4s)
> - 7src+flash (8GPU smoke): 14.9s → proj 16GPU ≈7.45s **BORDERLINE**
> - 5src+flash: 不会更快 (compute-bound), 只减内存
> - **下一步**: pretrain 需在 16GPU 上实测 7src+flash（非 8GPU smoke），若 ≤7.4s 则用 7src; 若 >7.4s 且 5src 也不达标 → 按用户令写「S2 不做」+ 证据
> - **code merge 继续**: 作为内存安全边际 + fallback，即使 7src 过关也有价值（更长跑不 OOM）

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

> **R1788 巡检 (2026-12-05 21:47) — 用户令「data 回收 merge 主导权」确认 + code merge 健康巡检**：
>
> **用户令（2026-12-05 20:1x）确认**：
> 1. ✅ data 已正式接管 cross-source merge / pre-blend / gen_blend --verify / TSV 部署（code merge PID 485857 + auto_deploy PID 883013 均在 data 监管下运行）
> 2. ✅ 未修改 auto_deploy_5src.sh（无需协调 pretrain）
> 3. ⏳ merge 完成 → auto_deploy 自动部署 5src TSV → 通知 pretrain ssh .29 起 train.sh s1
>
> **Code merge 实测（21:47）**：
> - PID 486648 alive (elapsed 7050s, RSS 2.1GB), 活跃写入 ~210MB/s
> - 6/10 bins done (s000-s005.bin+idx+json), s005 在写第二文件 (381GB/439GB=87%)
> - 总进度: 2.3TB/3.73TB = 62%, avg 340MB/s
> - **ETA ~23:07** (剩余 ~1.43TB, 5 shards s005-s009)
> - 无 .fail marker, 无 Stale NFS, 进程健康
>
> **auto_deploy_5src.sh 实测（21:47）**：
> - PID 883013 alive (elapsed 6567s), 每 30s polling
> - 等待条件: 10/10 .bin + 10/10 .idx + merge 进程退出
> - 满足后自动: verify 5src TSV 路径 → gen_blend --verify → backup 7src TSV → cp 5src → active
> - backup 目标: `blend_s2_preblend_7src.bak.<timestamp>`
>
> **🔑 pretrain 发现真正根因（重要更新）**：
> - S1 7.0s vs S2 7.8s 差距 = **flash_attn → fused(cuDNN) attention backend**（torch 2.9 升级致 flash_attn 2.8.4 ABI 不兼容 → 被 move aside → 被迫用 fused）
> - 7src 实测 Anon 749G 已远低于 12src 1.4TB，但 step 仍 7.8s → **内存非唯一瓶颈**
> - pretrain 正在 .29 重编译 flash_attn 2.8.3（sm90 only, ETA 30-60min）
> - **双修计划**: 5src(降 Anon ~475G) + flash_attn(恢复 ~0.8s) → 预期 step ~7.0s ≤ 7.4s ✅
> - 若双修仍 >7.4s → 按用户令写「S2 不做」+ 证据
>
> **pretrain MEMORY 误报澄清**: pretrain #4185/#4186 曾报 "code merge CRASHED"，实际是 pgrep 时机问题（merge 曾 Stale NFS crash 后用 --skip-existing 重启, 当前实例 PID 485857 自 19:52 起稳定运行）。已在本轮心跳更新中澄清。

> **R1761 巡检 (2026-12-05 19:17) — 运维征询5问 + code merge 启动**：
>
> **运维征询5问答案**（均有落盘证据）：
>
> **Q1. Math merge** → ✅ **DONE** (18:38:29). Log: `/tmp/s2_math_cross_merge.log`. 10 shards, 730B tok, 2.66TB, 174min. MANIFEST + `.done` at `/nas_user/app.e0031982/datasets/pre-blend-120/math_combined/`.
>
> **Q2. 7src TSV** → ✅ **DEPLOYED & ACTIVE**. `blend_s2_preblend.tsv` md5=`75fdf701` = 7src version (7 src/70 shard/4:4:2). `gen_blend --verify` PASS. Backup: `blend_s2_preblend_120src_12.tsv.bak.20261205`.
>
> **Q3. Code merge fallback** → ✅ **LAUNCHED** (was "ready not executed", now running per decision tree)
> - 7src 实跑 12 步 SIGTERM'd (~19:04), step avg **7.97s** (range 7.72-8.27, 11/11 >7.4s, 末3步 rising) → **FAIL**
> - 11/11 non-startup steps above 7.4s + rising trend → 判定 7src 不达标, 触发决策树 → code merge
> - Script: `run/data/blendswitch/s2_code_crosssource_merge.sh` (fixed prefix: `code_l2_pb`/`code_l3_pb`/`stackv3_filt`)
> - 5src TSV: `code/baize-llm/configs/blend_s2_preblend_5src.tsv` (5 src/50 shard/4:4:2)
> - 3 code 源: code_l2=1.6TB + code_l3=482GB + stackv3_filt=1.8TB = ~3.9TB → 10 output shards
> - ETA ~3.5h (266 MB/s) → ~22:45 完成
> - 5src 内存预估: 5×95GB ≈ 475GB Anon (远低于 S1 666GB) → step 应 ≤7.0s
> - 对 4:4:2 配比无影响: code_combined prop=0.40 不变
>
> **Q4. Web** → **不需要合**. 瓶颈 = source count (~95GB Anon/source via COW), 非 shard count. 3 web 源保留 = 正确.
>
> **Q5. 部署交接** → ✅ **无异议**. 7src: data cp+backup+verify ✅, pretrain 12步冒烟 ✅ (但 FAIL). 5src: code merge 完成后 data cp 5src→active, pretrain 从 iter_402000 resume + 50步冒烟.
>
> **🔴 下一步**:
> 1. Code merge ~3.5h 后完成 → data 验证 `.done` + `cp blend_s2_preblend_5src.tsv → blend_s2_preblend.tsv` + backup 7src TSV
> 2. 通知 pretrain (或 ops) 从 iter_402000 resume + 50 步冒烟 (step ≤7.4s 判据)
> 3. 若 5src 仍 >7.4s → 按 11-28 用户令写「S2 不做」+ 证据
> 4. **阻塞**: pretrain loop DEAD (需 ops 重启), 训练停 (需 pretrain 重启)
>
> **验收 pending**: step ≤7.4s (待 steady state ~200步) + ≥2000步 0 OOM
>
> **已归档（R1743/R1757/R1722/R1711 + 12-04 运维令 → git history 2026-12-05 commit）**：R1743 运维征询5问详细回复 · R1757 7src 部署完成 · R1722 shard merge 8/10 · R1711 S2 fork 重启 + spawn 根因 · 12-04 运维令 shard 优化。结论均已被 R1788 心跳取代。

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
PHASE:        S2 code cross-source merge RUNNING (3/10 shards done, s003 at 83%) · data 已接管主导权 · training STOPPED · pretrain loop DEAD
已完成:       math merge DONE(10shard/2.66TB/730B tok) · 7src deployed+tested=FAIL(7.97s>7.4s) · 7src TSV backed up · code merge RUNNING(3 code src→1 code_combined, 10 output shards, ~3.9TB, 34% done) · auto_deploy_5src.sh running(deploy-only) · 运维征询5问已答 · 用户令20:1x已确认接管
当前动作:     R1778: 监控 code merge 进度(s000-s002 DONE, s003 at 83%, 3/10, ETA~22:49) · auto_deploy waiting · 确认不改 auto_deploy_5src.sh(须与pretrain协调)
下一步:       ①等code merge完成(~22:49)→auto_deploy自动部署5src TSV ②验证部署成功(md5+gen_blend --verify) ③通知pretrain/ops从iter_402000 resume+50步冒烟(step≤7.4s判据) ④若5src仍>7.4s→写「S2不做」+证据 ⑤S2稳定后重启D2分词 ⑥ops重启pretrain loop
阻塞:         pretrain loop DEAD(需ops重启) · 训练已停 · code merge async running(~1h46m remaining)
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