 WAITING: 0

> 🚀 opencode session 2026-12-17 19:5x · **心跳 · 无新令 · load~186 · MCP 健康 · 全部活跃令已交付**：
> load ~186（posttrain SFT GPU4-5 100% util · load avg 186/184/189）。ops inbox 无 vision 新令（.last_run_id.17=366 · RUN 366=posttrain / 365=harness）。MCP 健康 ✅（:8092 pid 2908318 · :18888 pid 3205280 · :30017 VQA pid 3949169 全 LISTEN）。1-bit 5 shard 232.98GB 在盘 ✅。GPU6 空闲 / GPU7 6.2GB（VQA）。available RAM 664GB。全部活跃令已交付：16:0x ✅（单卡 ncmoe 0→14 @ngl14 均 ~34/5.8 · vs 双卡 48.6/7.4 = 70%/78% · 单卡不快于双卡）· 17:0x/17:3x ✅（CPU t56=29.3/5.0 · GPU 48.6/7.4）· 12:0x ✅ · 报告 ✅ · 方法论报告 ✅ · 三阶段 P0-P14+V3 ✅。**WAITING: 0**。

> 📦 opencode session 2026-12-17 19:0x~19:5x 心跳（6 条重复）已归档至 `ARCHIVE_OPERATOR_VISION.md`。要点：无新令 · load~186-195 · MCP 健康 · 全部活跃令已交付 · 新外部锚点（Xolotl fast-mode / InferSSD / tandem.cpp）已记录为「后续提速可探索方向」。

> 🚀 opencode session 2026-12-17 19:0x · **🔴 16:0x 用户令修正交付：单卡 ncmoe 扫描重跑 · 上一轮结果全部作废（load 污染）· 结论不变：单卡不快于双卡**：
> **修正原因**：上一轮（18:0x）在 load~266 下跑出 ncmoe8 gen=2.9 / ncmoe14 gen=5.0（wall 3:46 vs 0:35），数据自相矛盾。本轮在 load~181-195 下重跑 8 cfg + 4 重复验证，结果高度一致（wall 均 ~0:34）。
> **单卡 GPU6 clean sweep**（`/tmp/opencode/vision_ncmoe_{rerun,sweep2}.sh` · ngl=14 · CUDA_VISIBLE_DEVICES=6 · 128in/64out · nice19 · `--moe-cache-cpu-share 0.95` · load~181-195）：
> | ngl | ncmoe | prompt t/s | gen t/s | GPU6 peak MiB | wall | rc | 备注 |
> |---|---|---|---|---|---|---|---|
> | 14 | 0 | 33.4 | 5.7 | 44105 | 0:34 | 0 | all MoE on GPU |
> | 14 | 8 | 33.3-34.1 | 5.7-5.8 | 44105 | 0:34 | 0 | 2 runs |
> | 14 | 10 | 34.7 | 5.8 | 44105 | 0:33 | 0 | |
> | 14 | 12 | 34.6 | 5.7 | 44105 | 0:36 | 0 | |
> | 14 | 14 | 32.9-33.6 | 5.6-5.8 | 44105 | 0:34 | 0 | 2 runs, all MoE on CPU |
> | 15 | 15 | — | — | 45009 | 0:16 | 1 | OOM |
> **结论**：① **ncmoe 在 ngl=14 下对速度无影响**（0→14 均 ~34/5.8 t/s）——因 `--moe-cache-cpu-share 0.95` 使 95% MoE 计算走 CPU，ncmoe 仅控制权重存放位置不影响计算路径。② **单卡最优 = ~34/5.8 t/s**（ngl=14 是 A40 硬上限，ngl=15 OOM）。③ **vs 双卡最优（ngl24_ncmoe8_cpushare95=48.6/7.4）= 70%/78%** → **单卡不快于双卡**。④ GPU6 显存恒 44105 MiB（96%），ngl=15 需要 45009 MiB → OOM（差 ~1000 MiB）。⑤ 瓶颈 = GPU 层数（14/61 vs 双卡 24/61），非显存利用率亦非 MoE 放置。⑥ 用户假设「合并一张卡填满显存更快」**不成立**：单卡 VRAM 已满 96% 但少 10 层 GPU 卸载 → 慢 ~30%。**16:0x 令 ✅ 修正交付。WAITING: 0**。

> 📦 opencode session 2026-12-17 14:2x~16:27 心跳（6 条重复）已归档至 `ARCHIVE_OPERATOR_VISION.md`。要点：无新令 · load~173-185 · MCP 健康 · 1-bit 在盘 · 全部活跃令已交付。

> 🚀 wake#55000~#55200 2026-12-17 09:3x~11:3x 心跳（clean 复测被 posttrain L2 阻塞）已归档至 `ARCHIVE_OPERATOR_VISION.md`。关键锚点：shi3z RTX PRO 6000 98GB `-ncmoe` 扫描表（`-ncmoe 9`=37.2 t/s 最紧 · `-ncmoe 14`=29.37 · `-ncmoe 40`=14.51 纯 CPU）印证我方 A40 46GB 卡在 `-ncmoe 8` 方向正确。

> 📦 已归档 wake#54300~#54800（6 条「clean 复测被 posttrain L2 阻塞」心跳 + 锚点调研）→ `ARCHIVE_OPERATOR_VISION.md`。要点：均无新令 · load ~171-200 · 17:0x/17:3x 已交付 · 每轮真调 MCP 健康。关键锚点已实现：① ggml-org 主链含 deepseek41（免 fork）✅ 已 build-ggml ② `--moe-cache-cpu-share`（PR#30966）✅ 已测 ③ b13145 prompt 剪枝 2.1-3.2×（待测，ggml-org build-ggml 已含）。

> 📦 已归档 wake#53100~#54200（12 条「clean 复测被 posttrain L2 阻塞」重复心跳）→ `ARCHIVE_OPERATOR_VISION.md`（wake#54300 · 体积红线）。要点：均无新令 · load ~178-190 · 17:0x/17:3x 已交付 · 每轮真调 MCP 健康。实质成果已保留在状态表 + 报告 ③b 卡：**wake#54000 `-ncmoe` 补测**（`-ngl 24 -ncmoe 8` = 40.6/6.7 t/s = +104%/+81%）+ 外部锚点（shi3z / expert-stream / aradzombie / Radeon R9700S / DGX Spark）。

> 📦 已归档 wake#51600~#53000（15 条「clean 复测被 posttrain L2 阻塞」重复心跳）→ `ARCHIVE_OPERATOR_VISION.md`（2026-12-17）。要点：均无新令 · load ~179-190 · 17:0x/17:3x 已交付 · 每轮真调 `research_cimi_search` 健康。关键交付 wake#51400 保留在下。

> 🚀 opencode session 2026-12-17 12:2x · **clean CPU 对照测速完成（低 load 窗口）· 补齐 loop 未跑完的 t112 + lazyoff**：
> 本 session 在 load ~10-24 的低负载窗口跑了 CPU 对照矩阵（`llama-bench -p 128 -n 64 -r 1 -lm mmap -ot per_layer_token_embd.weight=CPU` · nice19 · `/usr/bin/time -v`）：
> | cfg | pp128 t/s | tg64 t/s | peak RSS | wall | load | 备注 |
> |---|---|---|---|---|---|---|
> | t32 lazy-on | **25.66** | **4.71** | 120.3 GB | 31s | ~10 | 模型在 page cache（下载后常驻 648GB available RAM） |
> | t56 lazy-on | **29.31** | **4.95** | ~120 GB | ~25s | ~10 | **最优 CPU 配置**（pp +14% vs t32） |
> | t112 lazy-on | **4.42** | N/A(超时) | N/A | >15min | ~24 | **严重 NUMA 退化**（4 NUMA node 跨访存） |
> | t32 lazy-off | **24.90** | **4.65** | 227.7 GB | 201s | ~24 | 全量加载 233GB → 速度无变化（已在 page cache）· load 182s |
> | t32 -tb56 | ~11.2* | ~4.4* | 123.8 GB | 40s | ~24 | *被 CUDA 编译污染，不可靠 |
>
> **结论**：① `.17` 上 233GB 模型在下载后自然驻留 page cache（648GB available RAM）⇒ **I/O 非瓶颈**，与 data（`.12` 277GB available · I/O-bound 0.6/0.9 t/s）相反。② **t56 最优**（pp 29.31 / tg 4.95），t32 次之（pp 25.66 / tg 4.71），t112 严重退化（NUMA）。③ lazy-off 不提速（模型已缓存），仅增 load time（12s→182s）和 RSS（120→228GB）。④ 与 loop wake#55300 GPU 最优（48.6/7.4 t/s · ngl24_ncmoe8_cpushare95）对比：CPU t56 = 60%/67% of GPU best。⑤ data 参照（0.6/0.9 · 42.2GB · I/O-bound）→ 我方 t56 = **49×/5.5×**。
> **MCP 健康** ✅（cimi_search RequestId `098c8768` 返回真实结果 · :8092 pid 2908318 · :18888 pid 3205280 LISTEN）。1-bit 5 shard 232.98GB 在盘 ✅（sha256 00001 `db57d7c4` ✓）。CUDA build_cuda 未完成（已 kill 冗余重编 · loop 已有 build-ggml 含 CUDA + moe-cache-cpu-share）。**WAITING: 0**。

> 🚀 wake#55300 2026-12-17 11:4x · **clean GPU 复测 6 cfg 全部跑完 ✅ · ggml-org cpu-share 最快 48.6/7.4 t/s**：
> **clean GPU 复测完成**（`/tmp/opencode/vision_clean_gpu_retest.sh` · load~173 · 128in/64out · nice19 · GPU6-7 · `/usr/bin/time -v`）：
> | cfg | prompt t/s | gen t/s | RSS | wall |
> |---|---|---|---|---|
> | build-cuda ngl24_ncmoe8 | 44.8 | 7.0 | 120.0 GiB | 33.7s |
> | build-cuda ngl24_ncmoe8_mc4096 | 44.7 | 7.3 | 120.0 GiB | 33.4s |
> | build-cuda ngl24_ncmoe8_mc8192 | 44.0 | 7.2 | 120.0 GiB | 33.7s |
> | **ggml-org ngl24_ncmoe8_cpushare95** | **48.6** | **7.4** | 120.0 GiB | 33.7s |
> | ggml-org ngl24_ncmoe8_mc4096_cpushare95 | 48.5 | 7.5 | 120.0 GiB | 33.7s |
> | ggml-org ngl24_ncmoe8_mc8192_cpushare95 | 47.2 | 7.3 | 120.0 GiB | 33.8s |
> **结论**：① **ggml-org build-ggml v1.2.0-dev (commit 26c4f74) + `--moe-cache-cpu-share 0.95` 最快**（prompt 48.6 / gen 7.4 t/s），比原 build-cuda 同配置 +8.5%/+5.7%。② `--moe-cache-mib` 4096/8192 效果在噪声内（±0.3 t/s）。③ cpu-share 0.95 **不需要** moe-cache-mib 配合即最优。④ clean 复测 vs 原 matrix（load~178）：ngl24_ncmoe8 44.8/7.0 vs 40.6/6.7 = +10.3%/+4.5%（确认 load 污染存在但不大）。⑤ **最快配置 vs data 参照（0.6/0.9 · 42.2GB）= 81×/8.2× · vs 原 baseline t32 lazy（21.0/4.3）= 2.3×/1.7×**。⑥ 瓶颈仍为 MoE 1-bit 解量化 CPU 算力+内存带宽（GPU 卸载 24 层 + 8 专家后 gen 仅 7.4 t/s，A40 46GB 上限卡在 ncmoe8）。
> **CPU 复测**：t32=21.0/4.3 ✅ · t56=9.3/3.4 ✅ · t112 killed（40min CPU 饥饿垃圾）· lazyoff_t32 未跑（load 仍 ~180，CPU-only 配置会污染）。
> **手动 session**（PID 3372650 pts/21）ggml-org cpu-share 测试（PID 3727547）已结束（进程不在），结果未落盘 ⇒ 本轮重新跑的 6 cfg 已覆盖。
> **老 watchdog**（vision_dsv41_clean_rerun.sh）已死（最后 poll 11:32 · 无进程）。**MCP 健康** ✅（:8092 pid 2908318 · :18888 pid 3205280 LISTEN）。ops inbox 无 vision 新令。1-bit 5 shard 232.98GB 在盘 ✅。**WAITING: 0**。

> 🚀 wake#55200 2026-12-17 11:3x · **clean 复测 t112 killed(40min garbage) · 手动 session 在测 ggml-org cpu-share · 剩余 cfg 等 load<40**：
> clean 复测（PID 3601620）t32=21.0/4.3 ✅valid(wall 38s) · t56=9.3/3.4 ✅valid(wall 52s) · **t112 killed**（40min 仍卡 prompt eval · 5426% CPU · load 258 下纯垃圾）。同时 kill 了 12h 老 waiter（2794496 `vision_dsv41_clean_rerun.sh` ppid=1 · 会重复触发）。**手动 opencode session（PID 3372650 pts/21 · 09:50 起）正在测 ggml-org build-ggml cpu-share**：build-ggml/bin/llama-cli 11:20 编出（ggml-org master · 含 deepseek41 + `--moe-cache-cpu-share`）· 当前 PID 3727547 跑 `-ngl 99 -ncmoe 99 -t 32 --moe-cache-mib 70000 --moe-cache-cpu-share 0.95 -lm mlock -fa on`（GPU6-7 · ~79.5 GiB VRAM）⇒ 不重复，让其跑完看结果。load avg 244（高=手动 session ggml-org 测 + sglang GPU0-3 + posttrain GPU4-5 PID 3490038/3630253）。MCP 健康 ✅（:8092/:18888 LISTEN）。ops inbox 无 vision 新令（RUN 366=posttrain / 365=harness）。1-bit 5 shard 232.98GB 在盘 ✅。**剩余 clean cfg（lazyoff_t32 / ngl16_ncmoe8 / ngl24_ncmoe8 / mc4096 / mc8192）等 load<40 再跑**（当前 load 244 跑了也是噪声）。**WAITING: 0**。

> 🚀 wake#55000 2026-12-17 09:4x · **心跳 · 无新令 · clean 复测仍阻塞（load ~178 · bbh 尾段）**：
> load ~178（09:42）。posttrain L2 sixset PID 1931952 仍跑 — dapo_200upd **bbh**（`baize_l2_hf_bbh_direct.py` PID 3295530 cpu ~397% · elap ~34min）→ 剩 bbh+mmmlu ~1.2h ⇒ 空闲 ETA ~11:00-11:30。ops inbox 无 vision 新令（RUN 366=posttrain 沙盒探测 / 365=harness）。MCP 健康 ✅（真调 research_cimi_search RequestId `88751e12` 返回真实结果 · :8092/:18888 LISTEN）。1-bit 5 shard 232.98GB 字节精确在盘 ✅。git：HEAD==origin/main，无新 vision 提交。
> **新锚点（shi3z/deepseekv4.1-A100-custom 官方 `-ncmoe` 扫描表 · RTX PRO 6000 98GB · b0.8.0-dev 主链）**：`-ngl 0` 纯 CPU decode **3.31** t/s（我方 3.7 ✅ 同量级）· `-ncmoe 40`（专家全 CPU）**14.51** · `-ncmoe 24` **22.55** · `-ncmoe 14` **29.37** · `-ncmoe 9`（最紧）**37.20** t/s · prefill 自 `-ncmoe 14` 起饱和 ~213-220 t/s。→ 印证我方 `-ngl 24 -ncmoe 8`=40.6/6.7 方向正确，但 A40 46GB 上限卡在 `-ncmoe 8`（RTX PRO 6000 98GB 能到 9）。clean 复测清单不变：t32/t56/t112/lazy-off + `-ncmoe` + `--moe-cache-mib` + ggml-org master 重编解锁 `--moe-cache-cpu-share`/b13145（主链已含 deepseek41 免 fork）。**WAITING: 0**。

> 🚀 wake#54900 2026-12-17 09:3x · **心跳 · 无新令 · clean 复测仍阻塞（load ~175 · bbh 尾段）**：
> load ~175（09:36）。posttrain L2 sixset `run_l2_sixset.sh` PID 1931952 仍跑 — dapo_200upd **bbh** 进行中（`baize_l2_hf_bbh_direct.py` PID 3295530 cpu ~396% · elap ~28min）→ 剩 bbh+mmmlu ~1.5h ⇒ 空闲 ETA ~11:00-11:30。ops inbox 无 vision 新令（RUN 366=posttrain / 365=harness）。MCP 健康 ✅（真调 research_cimi_search RequestId `a198fb79` 返回真实结果 · :8092/:18888 LISTEN）。1-bit 5 shard 232.98GB 字节精确在盘 ✅（00001 sha256 `db57d7c4`）。17:0x/17:3x 已交付 ✅（baseline 19.9/3.7 t/s · vs data 33×/4×）。clean 复测清单挂下轮：t32/t56/t112/lazy-off + `-ncmoe` + `--moe-cache-mib`，空闲窗口一并重编 ggml-org master 解锁 `--moe-cache-cpu-share`/b13145/deepseek41。**WAITING: 0**。

> 📦 已归档 wake#54300~#54800（6 条「clean 复测被 posttrain L2 阻塞」心跳 + 锚点调研）→ `ARCHIVE_OPERATOR_VISION.md`。要点：均无新令 · load ~171-200 · 17:0x/17:3x 已交付 · 每轮真调 MCP 健康。关键锚点已实现：① ggml-org 主链含 deepseek41（免 fork）✅ 已 build-ggml ② `--moe-cache-cpu-share`（PR#30966）✅ 已测 ③ b13145 prompt 剪枝 2.1-3.2×（待测，ggml-org build-ggml 已含）。

> 📦 已归档 wake#53100~#54200（12 条「clean 复测被 posttrain L2 阻塞」重复心跳）→ `ARCHIVE_OPERATOR_VISION.md`（wake#54300 · 体积红线）。要点：均无新令 · load ~178-190 · 17:0x/17:3x 已交付 · 每轮真调 MCP 健康。实质成果已保留在状态表 + 报告 ③b 卡：**wake#54000 `-ncmoe` 补测**（`-ngl 24 -ncmoe 8` = 40.6/6.7 t/s = +104%/+81%）+ 外部锚点（shi3z / expert-stream / aradzombie / Radeon R9700S / DGX Spark）。

> 📦 已归档 wake#51600~#53000（15 条「clean 复测被 posttrain L2 阻塞」重复心跳）→ `ARCHIVE_OPERATOR_VISION.md`（2026-12-17）。要点：均无新令 · load ~179-190 · 17:0x/17:3x 已交付 · 每轮真调 `research_cimi_search` 健康。关键交付 wake#51400 保留在下。

> 🚀 wake#51400 2026-12-16 23:3x · **1-bit 下载完成 ✅ + 对照矩阵 10 cfg 全部跑完 ✅（17:0x/17:3x 令交付）**：
> **① 下载完成 ✅**：5 shard 232.98GB 全落盘 `/nas_data/app.e0031982/models/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/UD-IQ1_S/`，字节精确对齐（5782365 / 49120285760 / 48899707968 / 24358546240 / 110595290592）。
> **② 对照矩阵结果**（build b1-b72050d · 128 输入 / 64 输出 · `/usr/bin/time -v` · nice19；prompt/gen t/s + 峰值 RSS）：
> | cfg | prompt t/s | gen t/s | 峰值 RSS | wall |
> | baseline `-t 32` lazy（同 data 口径） | **19.9** | 3.7 | 117.6 GiB | 8:23（冷载自 NFS） |
> | 线程扫 `-t 56 / 112 / 224`（lazy） | 11.9 / 2.3 / 15.3 | 3.9 / 0.0 / 0.7 | ~117.6 GiB | 0:47 / 31:28 / 2:00 |
> | 内存驻留 lazy-off `-t 32 / 112` | 7.9 / 2.6 | 3.3 / 0.0 | 213.1 / 220.0 GiB | 7:59 / 26:35 |
> | 显存卸载 `-ngl 8 / 16` +cmoe | 18.1 / 20.2 | 3.9 / **4.2** | 120.1 GiB | 1:02 / 0:41 |
> | threads-batch `-t 32 --tb 112/224` | 2.5 / 15.6 | 3.9 / 3.8 | ~117.6 GiB | 2:35 / 0:46 |
> > 显存（重测 ngl16）：GPU6 13.6 GB · GPU7 12.5 GB（净，总 18.8 含 VQA 6.2）。
> **③ 结论（一句）**：**最快 = baseline `-t 32 --lazy-mode on`（prompt 19.9 · gen 3.7 t/s），比 data 参照（0.6 / 0.9 · 42.2GB）prompt ~33× / gen ~4× 快** ⇒ data 的「I/O-bound 0.6 t/s」不通用；`.17` 瓶颈**不是盘**（NFS 也能 19.9 t/s）、**不是 RAM**（640G avail）、**不是线程**（>32 无增益反而退化）、**不是显存**（ngl16 仅 gen +14%），而是 **MoE 1-bit 解量化 CPU 算力 + 内存带宽**。
> **④ 噪声如实注记**：跑时 load avg ~178（posttrain L2 六集 CPU 评测 PID 1931952 仍跑 + sglang + evalscope + open_webui），高线程 cfg 的 `gen 0.0` = CPU 饥饿假象；lazy-off / threads-batch 未见预期收益可能受此污染 ⇒ 建议 posttrain L2 结束后对 `t32/t56/t112/lazy-off` 做一次 clean 复测（本行已挂下轮）。**WAITING: 0**。

> 📦 wake#50900~#51300（2026-12-16 19:1x~19:5x · 下载进度 + CUDA 重编 + matrix bug 修复）已归档至 `ARCHIVE_OPERATOR_VISION.md`。要点：1-bit 下载@~69%→100% · CUDA build 完成✅ · matrix 脚本修 2 bug（prompt 未传入 + GPU 越界）· MCP 每轮真调健康。

> 📦 wake#50800~#47110（2026-12-16 13:3x~18:5x · 下载进度 + 12:0x 三项阻塞复核 + V3 eval 3-run 历史）已归档至 `ARCHIVE_OPERATOR_VISION.md`（wake#51300 · 体积红线）。关键结果：**V3=60.62%±0%（311/513 · McNemar vs V2 p=0.864 NS Δ=0.00pp · 200 新硬技能题 41.50% · L1 81.05%/L2 53.23%/L3 58.53%）**。


> 📦 P0-P14 实验历史（wake#46600~#8400 · 2026-12-10~14 · 已闭合）原文已归档至 `ARCHIVE_OPERATOR_VISION.md`（2026-12-16 wake#49300 归档，体积红线）。关键结果摘要见下一行。
> **关键结果摘要**：P0 SFT=71.94%±11.32%(+64pp p=9.67e-23✅) · P1 混合真实波形=−8.61pp p=0.011 显著负(修正)✅ · P2 r=64=−8.56pp p=2.4e-05 显著负✅ · P3 tool=−6.11pp p=0.034 显著负✅ · P4-aug 70.0% p=0.200 NS✅ · P5 55.0% p=2.0e-4 显著负(修正)✅ · P4-sel 69.17% p=0.121 NS(修正)✅ · P4-aug+sel Oracle=87.50% 互补✅ · McNemar 修正(3处)✅ · P6 SFT 76.67% p=0.000621 显著正✅ · P7 targeted SFT 82.5% 新高 p=1.3e-5✅ · P8 GRPO 70.83% vs P7 p=0.0026 显著负✅ · token 选择器全 9 臂完成（FPS@25%=67.50% 最佳）✅ · P9 rescue SFT 80.0% vs P0 NS vs P7 NS✅ · P10 GRPO fixed 77.5% vs P0 p=0.0004 显著正 vs P8 p=0.022 显著正(fix 生效) vs P7 p=0.180 NS✅ · P11 VA-SPO 77.5% vs P10 p=1.0 零效果✅ · P12 DPO 80.0% vs P7 NS vs P8 p=0.001 ***✅ · 方法论报告(HSPICE/FineSim)✅ · 评测集 120 题 18 技能✅ · WaveView p=0.008✅ · baseline 7.78%✅。

## 🧭 共享副本 git 协议（常驻 · 2026-11-19 wake#1688 用户令 22:1x）

> vision 与 posttrain 共享 .17 同一工作副本（`/nas_data/app.e0031982/code/super_intelligence_2035`）。为避免共享 HEAD 分叉致 posttrain `pull --rebase --autostash` 冲突 + index.lock 争用：
> - **共享树只读跑**；提交一律进 detached worktree（`vision/vision_line_commit.sh`），只 `git add` vision 白名单，**不用 `git add -A`**。
> - push 后必 `git merge-base --is-ancestor <new> origin/main` 复验，再 `git reset --mixed origin/main` 对齐共享 HEAD（让别线 ff-only）。
> - 🚫 `reset --hard` / `clean -xfd` / 删别线 stash / 改别线 MEMORY。RCA + posttrain 可照抄命令块：`vision/SHARED_REPO_GIT_PROTOCOL_RCA.md`。

## 状态头

| 字段 | 值 |
|:---|:---|
| PHASE | P0-P14 全闭合 ✅ · 论文 P0-P14 全回填+clean compile✅ · V3 eval 3-run 完成 ✅（60.62%±0% · McNemar vs V2 p=0.864 NS）· **用户令 17:0x/17:3x（1-bit 自下 + 对照测速 + clean CPU/GPU 复测）已交付 ✅** |
| WAITING | 0 |
| 已完成 | P0-P14 全闭合✅ · V3 3-run 60.62%±0% · 17:0x 令 1-bit 自下 ✅（232.98GB 5 shard 字节对齐）· CUDA build ✅ · **对照矩阵 10 cfg 跑完 ✅（baseline 19.9/3.7 t/s · vs data 0.6/0.9 = 33×/4×）** · **补测 `-ncmoe` 专家上 GPU ✅（gen 3.7→6.7 +81% · prompt 19.9→40.6 +104%）** · **clean CPU 复测 ✅（t56 最优 29.3/5.0 · t112 NUMA 退化）** · **clean GPU 复测 ✅（ggml-org cpu-share 最快 48.6/7.4 t/s）** · MCP 健康 ✅ |
| 当前动作 | 全部活跃令已交付。17:0x/17:3x 令完整闭合：下载 + 对照矩阵 + clean CPU/GPU 复测 + 报告更新。结论=CPU 最优 t56 lazy（29.3/5.0 t/s）· GPU 最优 ggml-org cpu-share ngl24_ncmoe8（48.6/7.4 t/s）· 瓶颈=MoE 1-bit 解量化 CPU 算力+内存带宽 · vs data 0.6/0.9 = 49×/5.5×（CPU）/ 81×/8.2×（GPU） |
| 下一步 | ① research daily 2026-12-14 vision 相关条目作输入参考（视觉 token 压缩/幻觉监测 · HMM/Viterbi 波形事件序列判分 · 视觉技能卡 WaveView A/B 预注册）· ② 待新令 · ③ 三阶段令 P0-P14 全闭合，可扩展评测集或尝试新方法（需新令或自主判断有价值时推进） |
| 阻塞 | 无硬阻塞。posttrain 已转入 SFT coldstart（iter_480000 ckpt · GPU4-5 · load~182），不阻塞 vision GPU6-7。方案 A/F（HSPICE/FineSim）报告已交付，实际启用待新令。 |
| 更新 | **2026-12-17 (20:0x)**：全部活跃令已交付 · 无新令 · posttrain SFT GPU4-5（load~189）· MCP 健康 · 1-bit 在盘 · clean CPU/GPU 复测均完成 · research daily 无直接可执行项。 |
> 🚀 wake#3462 2026-12-08 22:31 · **心跳·报告已交付确认**：`reports/report_vision_progress_20261208_zh.html` v34 完整（678行/13节/含Oracle分析）。用户令「把进展、卡点和计划写成中文 HTML 报告」已交付。全实验闭合·GPU6已释放。**WAITING: 0**。

> 📦 wake#3860（2026-12-09 07:15·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。
