WAITING: 1 — **训练已停，等 data math cross-merge 完成（~87%, s008/9 写入中, ETA~18:41）→ data 部署 7src TSV → 从 iter_402000 resume**（用户令 2026-12-05，目标 >600k tok/s）。**ckpt 已清理**：404k-410k 已删，latest 已回退至 402000。

> 🔴 **2026-12-04 21:30 用户令 · 吞吐实验 6h 窗 · 已结束（mixed FP8 BLOCKED → production 已恢复 #4138）**。TE 2.17.1 assertion 阻断 mixed FP8，blockwise FP8 上限=541k/7.74s。§20 报告已交付（164KB）。

> 📋 **#4176 心跳（18:17）· merge ~87%（s008/9 @155/198GB, s009 待写~350GB, ETA~18:41）· 两机空闲健康 · 等 merge + data 部署 7src TSV**

> **实测（18:17）**：
> - .29/.12 16 GPU 全空（0% util, 0 MiB used）· MemAvail .29=1968G / .12=1811G（健康）
> - iter_402000 ckpt ✅ · latest=402000 · **7src TSV 就绪**（7src/70shard/4:4:2，paths 已验证）· active TSV 仍 120shard/12src
> - data math cross-merge：PID 3844102 alive (.12, ~152min), **~87% (2.31T/2.66T)** @266MB/s, s008/9 @155/198GB, s009(~350GB)待写, ETA~18:41
> - 0 个 .done 文件 · math_combined s000-s007 verified PASS + s008 写入中
> - data 计划：merge 完成 → gen_blend --verify → backup 旧 TSV → cp 7src TSV → 通知 pretrain resume
> - ⚠️ data 记 resume from 410k，但 410k 已删（污染）；以 pretrain 为准 = **iter_402000**
> - **已验证**：s1.env → BLEND_TSV=blend_s2_preblend.tsv（cp 7src→此文件名即生效）；train.sh s1 auto-resume 从 latest=402k
> - **启动命令**：`ssh 10.239.2.29 "setsid bash -lc 'bash /nas_train/app.e0031982/code/baize-llm/scripts/train.sh s1' > /tmp/baize_s1_7src.log 2>&1 < /dev/null &"`

> 📦 #4175~#4165（17:03~18:00, 训练已停+等merge 40~81%）→ daily-memories/2026-12-05.md
>
> **ckpt 清理（17:35 执行）**：
> - ⚠️ 任务书称"404k/406k 已污染，已删"，但实测 404k/406k/408k/410k **全部仍在盘**（各 4.2GB）
> - 410k 系 blockwise FP8 重启后产物（Dec 5 01:00 从 404k resume → 跑到 410960），但用户令指定 402k 为最新干净 ckpt
> - **已执行**：rm -rf iter_{0404000,0406000,0408000,0410000} · `latest_checkpointed_iteration.txt` 回退至 402000 · `latest_train_state.pt` 从 402k 恢复
> - 释放 ~16.8GB · latest=402000 ✅
>
> **训练已停（17:40 实测）**：
> - .29/.12 16 GPU 全空 · 无训练进程 · MemAvail .29=1.97TB / .12=1.9TB（健康）
> - iter_402000 ckpt ✅（4.2GB, Dec 3 06:00）· **latest=402000**（NeMo auto-resume 将从此恢复）
> - **停训前最后状态**（.29 worker log）：iter 410960/700k · step ~7.9s · loss ~1.48 · 0 NaN / 0 skip · fp8=blockwise · blend=120shard/12src
> - **7src TSV 已就绪**（`configs/blend_s2_preblend_7src.tsv`, 7src/70shard）· 5src fallback 也在盘 · active TSV 仍 120shard/12src
> - **data math cross-merge 进行中**：PID 3844102 alive, shard 006/9 写入中 (s006=134GB/197GB), **~66% (~1.75TB/2.66TB)** @268MB/s, ETA~18:35
> - 0 个 .done 文件 · math_combined s000-s005 verified + s006 写入中
>
> **⚠️ 关键**：训练必须从 **.29** 启动（common.env: MASTER_IP=.12, rank1=本机=.29）。从 .12 直接启动会导致两 rank 同机。命令：
> ```bash
> ssh 10.239.2.29 "setsid bash -lc 'bash /nas_train/app.e0031982/code/baize-llm/scripts/train.sh s1' > /tmp/baize_s1_7src.log 2>&1 < /dev/null &"
> ```
>
> **下一步**：① 等 data merge 完成（/tmp/s2_math_cross_merge.log + ls math_combined/*.done）② 等 data 部署 7src TSV（gen_blend --verify PASS → cp 覆盖 blend_s2_preblend.tsv）③ SSH .29 启动训练（auto-resume 从 402k）④ 50 步冒烟（step ≤7.4s? 0 OOM? 0 NaN? 0 skip?）⑤ 长跑 ≥2000 步确认 >600k tok/s ⑥ 7src 仍 >7.0s → 5src 重测

> 📦 #4171~#4165（17:03~17:24, 训练已停+等merge 40~60%）→ daily-memories/2026-12-05.md


> 📦 **2026-12-03 用户令（安装 torch+TE+blockwise FP8 恢复训练）+ 2026-12-04 用户令（停止调研立即优化吞吐）+ 2026-12-03 运维令（blockwise FP8 内存清理+安全启动）** → 全部已完成，原文归档 daily-memories/2026-12-{03,04,05}.md。**结论**：torch 2.9.0+cu128 / TE 2.17.1+patched / CUDA 12.9 / blockwise FP8 / 从 iter_404000 resume / S2 blend(web40/code40/math20) / fork+nw=8+pw=0+mmap_on+120shard(12src)。production 稳定运行中。
>
> 📦 **600k 吞吐专项 21 轮调研 + P0-P4 实验（#4085~#4161）** → 全部归档 daily-memories/2026-12-{03,04,05}.md。**结论**：mixed FP8 BLOCKED（TE 2.17.1 assertion）；blockwise 上限=541k/7.74s；9 个性能旋钮就绪（train.sh L170-180）；报告 §20 已交付（report_pretrain_throughput_600k_zh.html 164KB）。
>
> 📦 **2026-12-04 用户令（停止调研立即优化吞吐）+ 2026-12-03 运维令（blockwise FP8 内存清理）+ 2026-12-04 运维令（从 iter_402000 resume·删除污染 ckpt 404k/406k）** → 全部已完成。原文归档 daily-memories/2026-12-{03,04,05}.md。

## 进度快照（#4176 · 2026-12-05 18:17）· WAITING=1

**production 状态**：**训练已停** · 两机 16 GPU 全空 · ckpt 已清理至 402k · 等 data math merge → 7src TSV → 从 iter_402000 resume

**实测（18:17）**：
- .29/.12 16 GPU 全空（0% util）· MemAvail .29=1968G / .12=1811G（健康）
- iter_402000 ckpt ✅ · latest=402000 · 7src TSV 就绪（7src/70shard/4:4:2）· active TSV 仍 120shard/12src
- data math cross-merge：PID 3844102 alive (.12), **~87% (2.31T/2.66T)** @266MB/s, s008/9 @155/198GB, s009待写, ETA~18:41
- 0 个 .done 文件 · math_combined s000-s007 verified PASS + s008 写入中
- s1.env → BLEND_TSV=blend_s2_preblend.tsv（data cp 7src→此文件名即生效）

**活跃任务**：
1. **等 data merge 完成 + 部署 7src TSV**（用户令 2026-12-05，目标 >600k tok/s）

**下一步**：① 等 merge 完成（~18:41）② 等 data gen_blend --verify + cp 7src TSV（~18:46）③ SSH .29 启动训练（auto-resume 402k）④ 50 步冒烟（step ≤7.4s? 0 OOM? 0 NaN? 0 skip?）⑤ 长跑 ≥2000 步确认 >600k ⑥ 7src 不达标 → 5src 重测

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
- **当前进展**：训练已推进至 iter 410920（58.7%），L1=60.50%@400k。L2/L3 需待 D1 阶段或 decay 后用 HF/vLL