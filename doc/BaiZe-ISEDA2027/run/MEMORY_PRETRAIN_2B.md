WAITING: 1 — **训练已停，等 data math cross-merge 完成后部署 7src TSV → 从 iter_402000 resume**（用户令 2026-12-05，目标 >600k tok/s）。merge 进度 28.1%（shard 003/9），ETA~18:00。

> 🔴 **2026-12-04 21:30 用户令 · 吞吐实验 6h 窗 · 已结束（mixed FP8 BLOCKED → production 已恢复 #4138）**。TE 2.17.1 assertion 阻断 mixed FP8，blockwise FP8 上限=541k/7.74s。§20 报告已交付（164KB）。

> 📋 **#4163 心跳（16:33）· 训练已停 · 等 data merge · 7src resume 待命**
>
> **训练已停（16:33 实测）**：
> - 两机 16 GPU 全空（0% util / 0 MiB / ~70W idle）· 无 torchrun/train.sh 进程
> - iter_402000 ckpt 存在 ✅（4.2GB, Dec 3 06:00）· 404k-410k 也在盘（最新训练 run 产出，非旧污染 ckpt）
> - .29 MemAvailable=2.07TB（训练停后全释放）· .12 MemAvailable=1.88TB
> - **data math cross-merge 进行中**：PID 3842076, shard 003/9, 28.1%, ~286MB/s, ETA~18:00-18:30
> - 7src TSV 尚未部署（等 merge 完成）
> - 589k 吞吐实验四答已回（#4161），但被 600k 用户令（7-source 路线）覆盖优先
>
> **下一步**：① 等 merge 完成（监控 /tmp/s2_math_cross_merge.log + ls *.done）② data 部署 7src TSV ③ 从 iter_402000 resume S2 ④ 50 步冒烟（step≤7.4s? 0 OOM/NaN/skip?）⑤ 长跑 ≥2000 步确认 >600k tok/s
>
> 📦 #4162（16:20, 训练健康 iter410920 + 四答）→ daily-memories/2026-12-05.md
> 📦 #4161（07:50, A0 生效性核查+四答 → daily-memories/2026-12-05.md）


> 📦 **2026-12-03 用户令（安装 torch+TE+blockwise FP8 恢复训练）+ 2026-12-04 用户令（停止调研立即优化吞吐）+ 2026-12-03 运维令（blockwise FP8 内存清理+安全启动）** → 全部已完成，原文归档 daily-memories/2026-12-{03,04,05}.md。**结论**：torch 2.9.0+cu128 / TE 2.17.1+patched / CUDA 12.9 / blockwise FP8 / 从 iter_404000 resume / S2 blend(web40/code40/math20) / fork+nw=8+pw=0+mmap_on+120shard(12src)。production 稳定运行中。
>
> 📦 **600k 吞吐专项 21 轮调研 + P0-P4 实验（#4085~#4161）** → 全部归档 daily-memories/2026-12-{03,04,05}.md。**结论**：mixed FP8 BLOCKED（TE 2.17.1 assertion）；blockwise 上限=541k/7.74s；9 个性能旋钮就绪（train.sh L170-180）；报告 §20 已交付（report_pretrain_throughput_600k_zh.html 164KB）。
>
> 📦 **2026-12-04 用户令（停止调研立即优化吞吐）+ 2026-12-03 运维令（blockwise FP8 内存清理）+ 2026-12-04 运维令（从 iter_402000 resume·删除污染 ckpt 404k/406k）** → 全部已完成。原文归档 daily-memories/2026-12-{03,04,05}.md。

## 进度快照（#4163 · 2026-12-05 16:33）· WAITING=1

**production 状态**：**训练已停** · 两机 16 GPU 全空 · 等 data math merge → 7src TSV → 从 iter_402000 resume

**实测（16:33）**：
- 两机 16 GPU 0% / 0 MiB / ~70W idle · 无训练进程
- iter_402000 ckpt ✅（4.2GB）· 404k-410k 也在盘（最新 run 产出）
- .29 MemAvail=2.07TB / .12 MemAvail=1.88TB（训练停后全释放）
- data math cross-merge：PID 3842076, shard 003/9, 28.1%, ~286MB/s, ETA~18:00-18:30
- 7src TSV 未部署

**活跃任务**：
1. **等 data merge 完成**（用户令 2026-12-05，目标 >600k tok/s）
2. **589k 吞吐实验**：四答已回（#4161），被 600k 路线覆盖优先，待 7src 结果再定是否需调参
3. **看护**：训练已停，监控 merge 进度

**下一步**：① 监控 merge（/tmp/s2_math_cross_merge.log + ls *.done）② merge 完成后等 data 部署 7src TSV ③ 从 iter_402000 resume S2 ④ 50 步冒烟 ⑤ 长跑 ≥2000 步确认 >600k

**报告**：§20 ✅（report_pretrain_throughput_600k_zh.html 164KB）· L1 报告 report_pretrain_llamacpp_scaling_zh.html
**体积**：MEMORY 9.4KB < 32KB ✅（本轮归档 #4085~#4150 + 旧令块 + 600k 调研全文）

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
