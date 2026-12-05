WAITING: 1 — **训练已停，等 data math cross-merge 完成后部署 7src TSV → 从 iter_402000 resume**（用户令 2026-12-05，目标 >600k tok/s）。merge 进度 ~60%（shard 005/9 写入中, s005=240GB/363GB, ~1.6TB/2.66TB @270MB/s），ETA~18:30。

> 🔴 **2026-12-04 21:30 用户令 · 吞吐实验 6h 窗 · 已结束（mixed FP8 BLOCKED → production 已恢复 #4138）**。TE 2.17.1 assertion 阻断 mixed FP8，blockwise FP8 上限=541k/7.74s。§20 报告已交付（164KB）。

> 📋 **#4171 心跳（17:24）· 训练已停 · 等 data merge ~60%（s005 写入 240GB/363GB）· 一切就绪待命**
>
> **训练已停（17:24 实测）**：
> - .29/.12 16 GPU 全空 · 无训练进程 · MemAvail .29=2.06TB / .12=1.9TB（健康）
> - iter_402000 ckpt ✅（Dec 3, distcp present）· 410k 也在盘（Dec 5 14:16, 干净）
> - **7src TSV 已就绪**（`configs/blend_s2_preblend_7src.tsv`, 7src/70shard）· 5src fallback 也在盘 · active TSV 仍 120shard/12src
> - **data math cross-merge 进行中**：PID 3844102 alive (~6000s), shard 005/9 写入中 (s005=240GB/363GB), **~60% (~1.6TB/2.66TB)** @270MB/s, ETA~18:30
> - 0 个 .done 文件（merge 未结束）· math_combined s000-s004 verified + s005 写入中
> - **部署链路就绪**：data 线 `deploy_120shard_restart.sh` / `auto_deploy_wrapper.sh` 在盘 · pretrain 只需等通知后 resume
> - **下一步**：merge 完成 + data 部署 7src TSV 后 → 从 iter_402000 resume S2 → 50 步冒烟（step ≤7.4s / 0 NaN / 0 skip）→ 长跑 ≥2000 步确认 >600k tok/s

> 📦 #4170（17:19, 训练已停+等merge 54%）→ daily-memories/2026-12-05.md
>
> **训练已停（17:19 实测）**：
> - .29/.12 16 GPU 全空 · 无训练进程 · MemAvail .29=2.06TB / .12=1.90TB（健康）
> - iter_402000 ckpt ✅ · 7src TSV 已就绪（`configs/blend_s2_preblend_7src.tsv` 25行/7src）· active TSV 仍 120shard/12src
> - **data math cross-merge 进行中**：PID 3844102 alive (5786s), shard 005/9 写入中 (s005=132GB/363GB), **~54% (~1.44TB/2.66TB)** @270MB/s, ETA~18:35
> - 0 个 .done 文件（merge 未结束）· math_combined s000-s004 verified + s005 写入中
> - **下一步**：merge 完成 + data 部署 7src TSV 后 → 从 iter_402000 resume S2 → 50 步冒烟（step ≤7.4s / 0 NaN / 0 skip）→ 长跑 ≥2000 步确认 >600k tok/s

> 📋 **#4169 心跳（17:15）· 训练已停 · 等 data merge ~49.2%（shard 005/9 写入中）· 7src resume 待命**
>
> **训练已停（17:15 实测）**：
> - .29/.12 16 GPU 全空 · 无训练进程 · MemAvail .29=2.06TB / .12=1.90TB（健康）
> - iter_402000 ckpt ✅ · 7src TSV 已就绪（`configs/blend_s2_preblend_7src.tsv` 25行/7src）· active TSV 仍 120shard/12src
> - **data math cross-merge 进行中**：PID 3844102 alive (5488s), shard 005/9 写入中, **~49.2% (~1.31TB/2.66TB)** @270MB/s, ETA~18:33
> - 0 个 .done 文件（merge 未结束）· math_combined s000-s004 verified + s005 写入中（101GB/363GB）
> - **下一步**：merge 完成 + data 部署 7src TSV 后 → 从 iter_402000 resume S2 → 50 步冒烟（step ≤7.4s / 0 NaN / 0 skip）→ 长跑 ≥2000 步确认 >600k tok/s

> 📋 **#4168 心跳（17:12）· 训练已停 · 等 data merge ~49%（shard 005/9 开始）· 7src resume 待命**
>
> **训练已停（17:12 实测 .29）**：
> - .29 8 GPU 全空（0% util / 0 MiB）· 无 torchrun/train.sh 进程
> - iter_402000 ckpt ✅（Dec 3, distcp shards present）· 7src TSV 未部署（等 merge 完）
> - **data math cross-merge 进行中**：PID 3844102 alive (5277s), shard 005/9 开始, **~49.2% (~1.31TB/2.66TB)** @270MB/s, ETA~18:31
> - 0 个 .done 文件（merge 未结束）· math_combined s000-s004 verified + s005 写入中
> - **下一步**：merge 完成 + data 部署 7src TSV 后 → 从 iter_402000 resume S2 → 50 步冒烟（step ≤7.4s / 0 NaN / 0 skip）→ 长跑 ≥2000 步确认 >600k tok/s

> 📋 **#4166 心跳（17:03）· 训练已停 · 等 data merge ~49% · 7src resume 待命**
>
> **训练已停（17:03 实测）**：
> - .12 8 GPU 全空（0% util / 0 MiB / ~70W idle）· 无 torchrun/train.sh 进程
> - iter_402000 ckpt ✅（4.2GB, Dec 3 06:00）· 用户令指定从 402000 resume
> - .12 MemAvailable ~1.9TB（训练停后全释放）
> - **data math cross-merge 进行中**：PID 3842076 alive (~4810s), shard 004/9 写入中, **~49% (~1.3TB/2.66TB)** @268MB/s, ETA~18:28
> - **7src TSV 已就绪**（未部署）：`baize-llm/configs/blend_s2_preblend_7src.tsv`（7 src / 70 shard / web40·code40·math20）· 5src fallback TSV 也在盘
> - math_combined/ 有 s000-s003 完整(verified) + s004 写入中（~135GB/247GB）
> - 当前 active TSV 仍是 120-shard/12src 版（`blend_s2_preblend.tsv`）
>
> **部署链路（data 线负责，pretrain 只读）**：merge 完成 → `gen_blend --tsv 7src --verify` PASS → backup 旧 TSV → cp 7src → `blend_s2_preblend.tsv` → 通知 pretrain
>
> **⚠️ ckpt 选项**：用户令明令 iter_402000；盘上 410k（Dec 5 14:16）也干净，若用户允许可省 8k 步重算——按令默认 402000，待 merge 完后再确认。
>
> **下一步**：① 监控 merge（/tmp/s2_math_cross_merge.log + ls math_combined/*.done 全 10 个）② 等 data 部署 7src TSV（gen_blend --verify PASS）③ 从 iter_402000 resume S2：`setsid bash -lc 'bash /nas_train/app.e0031982/code/baize-llm/scripts/train.sh s1' > /tmp/baize_s1_7src.log 2>&1 < /dev/null &` ④ 50 步冒烟（step ≤7.4s? 0 OOM? 0 NaN? 0 skip?）⑤ 长跑 ≥2000 步确认 >600k tok/s ⑥ 若 7src 仍 >7.0s → data 合 code（12→5src）→ 5src TSV 重测
>
> 📦 #4165（16:55, 训练已停+等merge 40%）→ daily-memories/2026-12-05.md


> 📦 **2026-12-03 用户令（安装 torch+TE+blockwise FP8 恢复训练）+ 2026-12-04 用户令（停止调研立即优化吞吐）+ 2026-12-03 运维令（blockwise FP8 内存清理+安全启动）** → 全部已完成，原文归档 daily-memories/2026-12-{03,04,05}.md。**结论**：torch 2.9.0+cu128 / TE 2.17.1+patched / CUDA 12.9 / blockwise FP8 / 从 iter_404000 resume / S2 blend(web40/code40/math20) / fork+nw=8+pw=0+mmap_on+120shard(12src)。production 稳定运行中。
>
> 📦 **600k 吞吐专项 21 轮调研 + P0-P4 实验（#4085~#4161）** → 全部归档 daily-memories/2026-12-{03,04,05}.md。**结论**：mixed FP8 BLOCKED（TE 2.17.1 assertion）；blockwise 上限=541k/7.74s；9 个性能旋钮就绪（train.sh L170-180）；报告 §20 已交付（report_pretrain_throughput_600k_zh.html 164KB）。
>
> 📦 **2026-12-04 用户令（停止调研立即优化吞吐）+ 2026-12-03 运维令（blockwise FP8 内存清理）+ 2026-12-04 运维令（从 iter_402000 resume·删除污染 ckpt 404k/406k）** → 全部已完成。原文归档 daily-memories/2026-12-{03,04,05}.md。

## 进度快照（#4171 · 2026-12-05 17:24）· WAITING=1

**production 状态**：**训练已停** · 两机 16 GPU 全空 · 等 data math merge → 7src TSV → 从 iter_402000 resume

**实测（17:24）**：
- .29/.12 16 GPU 全空 · 无训练进程 · MemAvail .29=2.06TB / .12=1.9TB（健康）
- iter_402000 ckpt ✅（4.2GB）· 410k 也在盘（Dec 5 14:16，干净但用户令指定 402000）
- data math cross-merge：PID 3844102 alive (~6000s), shard 005/9 写入中 (s005=240GB/363GB), **~60% (~1.6TB/2.66TB)** @270MB/s, ETA~18:30
- **7src TSV 已就绪**（`baize-llm/configs/blend_s2_preblend_7src.tsv`, 7src/70shard）· 5src fallback 也在盘 · active TSV 仍 120shard/12src
- math_combined/：s000-s004 完整(verified) + s005 写入中（240GB/363GB）· s006-s009 待写

**活跃任务**：
1. **等 data merge 完成**（用户令 2026-12-05，目标 >600k tok/s）
2. **589k 吞吐实验**：四答已回（#4161），被 600k 路线覆盖优先，待 7src 结果再定是否需调参
3. **看护**：训练已停，监控 merge 进度

**下一步**：① 监控 merge（/tmp/s2_math_cross_merge.log + ls math_combined/*.done 全 10 个）② 等 data 部署 7src TSV（gen_blend --verify PASS）③ 从 iter_402000 resume S2 ④ 50 步冒烟（step ≤7.4s? 0 OOM? 0 NaN? 0 skip?）⑤ 长跑 ≥2000 步确认 >600k ⑥ 7src 仍 >7.0s → 5src 重测

**报告**：§20 ✅（report_pretrain_throughput_600k_zh.html 164KB）· L1 报告 report_pretrain_llamacpp_scaling_zh.html
**体积**：MEMORY < 32KB ✅

---

> 📦 #4150~#4085（2026-12-03~05, 600k 专项 21 轮调研+P0-P4 实验+看护心跳 iter 390610→410920）→ daily-memories/2026-12-{02,03,04,05}.md
> 📦 #4084~#3904（2026-12-02~03, ~100 rounds read-only monitoring iter 390610→405560 · 390k eval 60.62% · 400k eval 60.50%）→ daily-memories/2026-12-0{2,3}.md

> 📋 **2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施** — data 线已接管 Decay 计划书维护与数据准备。pretrain 职责：S2 训练健康 + D1/D2 训练参数执行（LR/CP/eval）。数据管线由 data 负责，pretrain 只读引用。

> 📦 LR Schedule 修正讨论(#3825) + D2 packing 审阅(#3833) + D1+D2 计划书审阅(#3791) + S2切换Runbook → 已归档 daily-memories/2026-12-03.md。

---

## 待决策（等用户拍板）

### P2-001: L2/L3 评测瓶颈（2026-11-12 #2063 · HF五重验证完成）
- **现状**：160k ckpt(25%训练) L2 评测：llama.cpp 全 0%（SSM 生成 bug）。HF transformers 五重验证：HumanEval=15.0% + GSM8K=10.0% + MBPP=5.0% + BBH=3.3% + MATH=0.0%，MMLU=23.16%(≈随机)。
- **根因**：① llama.cpp SSM 生成 bug（主因，PR #31703 修复映射但生成仍退化）→ L2/L3 应用 HF/vLLM 替代 ② 数据配比 code19%+math7%=26% 不足 ③ 训练早期(25%)。
- **L3**：无可用 GPU 做 vLLM-based 评测。L4 已移交 post-train。
- **当前进展**：训练已推进至 iter 410920（58.7%），L1=60.50%@400k。L2/L3 需待 D1 阶段或 decay 后用 HF/vLLM 重评。
