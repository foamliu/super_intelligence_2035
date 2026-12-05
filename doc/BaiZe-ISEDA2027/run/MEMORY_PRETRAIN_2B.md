WAITING: 0 — 看护训练健康中。589k 吞吐实验令**待用户/Cline 确认开工**（四答已回 #4161，非作废）。7-source 征询四答 + pre-blend 内存四答已回（见下）。

> 🔴 **2026-12-04 21:30 用户令 · 吞吐实验 6h 窗 · 已结束（mixed FP8 BLOCKED → production 已恢复 #4138）**。TE 2.17.1 assertion 阻断 mixed FP8，blockwise FP8 上限=541k/7.74s。§20 报告已交付（164KB）。production blockwise FP8 稳定运行中。

> 📋 **#4162 心跳（16:20）· 训练健康 · 7-source 征询四答 + pre-blend 内存四答 · 589k 待确认**
>
> **训练实测（16:17, .29 worker.log + nvidia-smi + /proc/meminfo）**：
> - iter 410920/700000(58.7%) · step avg30≈7.95s/~527k · loss avg30≈1.487 · **0NaN/0skip** ✅
> - 16GPU 96-100% util / ~75GB / 681-695W · config=blockwise FP8/fork+nw=8/pw=0/mmap_on/120shard(12src)
> - ⚠️ **.29 MemAvail=485G（<500G 红线！）** · Cached=402G(可回收) · AnonPages=1476G · SwapFree=1G · si/so≈0（无 swap 压力但余量极低）
> - iter_410000 ckpt 已落盘 ✅ · autoqueue next=410k(L1 eval, 10k 节奏)
> - harness 运行中（cline + opencode 活跃，SWE-bench 9-way ablation）
>
> ### 7-source 征询四答（运维令顶部「📋 运维征询」）
> **① 同意「等 7-source 就绪后停训换数据 → 从 iter_410000 resume」作为提速主项？**
> **YES**。data 线已确认根因=source count（非 shard count），内存 ∝ ~95GB/source。S1=7src/666GB/7.0s vs S2=12src/1.48TB/7.9s。7-source 将 Anon 从 1.48TB→~666GB，同时解决 OOM 风险 + step 回归 ~7.0s。**这是最高 ROI 单项改动**。当前 production=fork+nw=8（已确认 ps eww），step 7.95s 已是 nw=8 下的值，内存代价已付但 MemAvail=485G 红线告警——7-source 降 Anon 也是内存刚需。
>
> **② 停训换数据窗口顾虑：**
> - **ckpt 连续性**：iter_410000 ckpt 已落盘 ✅（`checkpoints/iter_0410000` 已验证存在）
> - **LR warmup**：**不需重置**。LR 由 iter 位置决定（当前已 at peak 1e-3），resume 后自动取正确 LR
> - **blend 切换 loss 跳变**：风险低。7-source TSV 保持 web40/code40/math20 同比例（data 线已 verify），仅 math 6 源合并为 1 源。前 100 步监控 loss，若跳变 >0.1 需排查
>
> **③ 若 7-source 实跑 step 仍 >7.4s，是否支持继续合 code 到 5 sources？**
> **支持，但设止损**。若 7src 给出 7.0-7.4s → 成功，不继续合。若 7src 给 7.4-7.6s → 合 code（12→5）重试，预期再降 ~0.1-0.2s。若 7src 仍 >7.6s → 瓶颈非 source count，写「S2 step=X，证据=Y」收工，不再合 code。
>
> **④ 已验证可行的独立提速项（不重复 BLOCKED 项）：**
> - **NUMA 绑核**（report §16.3 候选#19）：NUMA0=GPU0-3/CPU0-55,112-167，NUMA1=GPU4-7/CPU56-111,168-223。`numactl --cpunodebind` 按 GPU↔NUMA 绑核，预估 ~1-2%。**独立于 source count，可并行**
> - 其余（mixed FP8/CUDA Graph/bias_act）均 BLOCKED，不重复
>
> ### Pre-blend 内存四答（运维令「📋 用户令 · 2026-12-05（附加）」）
> **① 昨天 pre-blend 最终结论？**
> data 线停在 RUN#4（fork+nw=8+120shard, auto-kill@1.8TB）VERDICT PENDING。但 **production 当前就是 fork+nw=8+120shard（12src）**，已跑 6700+ 步 0 OOM，Anon 稳在 1.48TB。MemAvail=485G（<500G 红线）但 Cached=402G 可回收、si/so=0。**结论：fork+nw=8 在 12src 下可跑但内存紧张，7-source 是根治方案。**
>
> **② shard 能否再降？**
> **问题不在 shard 数而在 source 数**。120 shard from 7 sources = OK（S1 有 100 shard from 7 sources = 666GB）。data 线已在合并 math 6→1（进度 7.2%, ETA~17:47），完成后 12→7 sources，Anon 预计 1.48TB→~666GB。shard 数（70 vs 120）对内存影响不大（index 按 source 非 shard 分配）。
>
> **③ 除降 source 外还有别的手段？**
> - `nw=4`：减半 COW 内存但也减半数据加载吞吐，GPU 100% 时不推荐
> - `persistent_workers=1`：已测过（spawn+nw=2+pw=1），不解决根本问题
> - `mmap MAP_SHARED` 共享 index：理论可行但需改 DataLoader 代码，未测
> - **最有效 = 降 source count（12→7），data 线已在做**
>
> **④ production 当前到底哪个配置？**
> **从 `ps eww <PID>` 实测（不从 common.env 推断）**：
> `BAIZE_NUM_WORKERS=8` / `BAIZE_DATALOADER_START_METHOD=fork` / `BAIZE_PERSISTENT_WORKERS=0` / `BAIZE_NO_MMAP_BIN_FILES=0`(mmap ON)
> **= fork + nw=8 + pw=0 + mmap_on + 120shard(12sources)**
> ⇒ 528k 已是 nw=8 下的值，内存代价已付（Anon 1.48TB）。**589k 实验不必为内存让步**。但 MemAvail 485G < 500G 红线，重启前需 `drop_caches`。
>
> ### 589k 吞吐实验状态
> **四答已回（#4161 07:50），待用户/Cline 确认后开工 P-1 备份**。A0 生效性核查完成（3/4 项生效，NVLS 存疑）。对 589k 判断：现实上限 ~550-560k，589k 需 A4 级改动才有机会，但负结果也照写。首个结果 ETA：P-1 备份 40min + A0 基线 30min = ~70min。
>
> 📦 #4161（07:50, A0 生效性核查+四答 → daily-memories/2026-12-05.md）
> 📦 #4160~#4154（05:49~07:10, 看护轮 iter406160→406760 step7.87~7.95s 0NaN/0skip）→ daily-memories/2026-12-05.md


> 📦 **2026-12-03 用户令（安装 torch+TE+blockwise FP8 恢复训练）+ 2026-12-04 用户令（停止调研立即优化吞吐）+ 2026-12-03 运维令（blockwise FP8 内存清理+安全启动）** → 全部已完成，原文归档 daily-memories/2026-12-{03,04,05}.md。**结论**：torch 2.9.0+cu128 / TE 2.17.1+patched / CUDA 12.9 / blockwise FP8 / 从 iter_404000 resume / S2 blend(web40/code40/math20) / fork+nw=8+pw=0+mmap_on+120shard(12src)。production 稳定运行中。
>
> 📦 **600k 吞吐专项 21 轮调研 + P0-P4 实验（#4085~#4161）** → 全部归档 daily-memories/2026-12-{03,04,05}.md。**结论**：mixed FP8 BLOCKED（TE 2.17.1 assertion）；blockwise 上限=541k/7.74s；9 个性能旋钮就绪（train.sh L170-180）；报告 §20 已交付（report_pretrain_throughput_600k_zh.html 164KB）。
>
> 📦 **2026-12-04 用户令（停止调研立即优化吞吐）+ 2026-12-03 运维令（blockwise FP8 内存清理）+ 2026-12-04 运维令（从 iter_402000 resume·删除污染 ckpt 404k/406k）** → 全部已完成。原文归档 daily-memories/2026-12-{03,04,05}.md。

## 进度快照（#4162 · 2026-12-05 16:20）· WAITING=0

**production 状态**：blockwise FP8 · S2 blend(web40/code40/math20) · fork+nw=8+pw=0+mmap_on+120shard(12src) · TE 2.17.1+assertion patch · CUDA 12.9 · torch 2.9.0+cu128

**训练实测（16:17, .29 worker.log + nvidia-smi + /proc/meminfo）**：
- iter 410920/700000(58.7%) · step avg30≈7.95s/~527k · loss avg30≈1.487 · 0NaN/0skip ✅
- 16GPU 96-100% / ~75GB / 681-695W · LR=peak 1e-3
- ⚠️ .29 MemAvail=485G（<500G 红线！Cached=402G 可回收，si/so≈0）· AnonPages=1476G
- iter_410000 ckpt 已落盘 ✅ · autoqueue next=410k(L1 eval, 10k 节奏)
- harness 运行中（SWE-bench 9-way ablation）

**活跃任务**：
1. **7-source 征询**：四答已回（见上），等运维确认后执行
2. **pre-blend 内存检查**：四答已回（见上），结论=降 source count 是根治方案
3. **589k 吞吐实验**：四答已回（#4161），待用户/Cline 确认开工 P-1 备份
4. **看护训练**：持续监控 step/loss/NaN/mem

**下一步**：① 看护训练健康 ② 等待 589k 实验确认 or 7-source 部署指令 ③ data 线 math merge 完成后（ETA~17:47）配合 7-source 重启 ④ autoqueue 410k L1 eval（10k 节奏）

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
