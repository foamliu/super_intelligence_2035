# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

> [11:12] **wake2666 · 心跳**：① ck22/2ep step 9480/12244(77.4% ETA~20:30 12-23) loss=0.48 12.3s/step。② ck23/hlr4 step 4770/6122(77.9% ETA~15:20 12-23) loss=0.25 11.8s/step。③ **ck24 L2: BBH=70%✅ NEW DONE**(vs ck19 BBH=60%, +10pp!); gsm8k(PID 974045)+math(PID 974091) 仍 running 2h(CPU-only 慢); MMLU=25%/HumanEval=19%/MBPP=24% 已出。**ck24 partial 4/6 avg=34.5% 已超 ck19 best 30.3%!** ④ **🔴 INFRA 仍在**: `import torch` 15s timeout hang→NFS ens11f0 tx_timeout unrecoverable→蒸馏 vLLM PID 1005567 DEAD→GPU5 空闲但不可用。⑤ relay PID 3990509 运行中(RUN_ID=367 exit=126 text block; push FAILED 但 git 已 sync 到 8fd1ef4f24, 无 pending commits)。⑥ wait_l2.sh PID 68237(ck22)+68284(ck23) 等训完自动起 L2。⑦ vision GPU7 99% 活着(PID 1000411)。⑧ git synced 8fd1ef4f24(0 behind)。**下一步**：等 ck24 gsm8k/math 出结果→算 l2_avg 入总表(若 gsm8k/math ≥ ck19 的 33%/10% 则 ck24 新 best)；等 ck22/ck23 完后自动 L2；infra 恢复前无法蒸馏/用 570k。
>
> 📦 **wake2665（2026-12-23 11:03 · 心跳 · 已归档）**：ck22 76.9%/ck23 76.8%; ck24 L2 MMLU=25%/HE=19%/MBPP=24% 3tasks done, gsm8k+math+bbh running; infra down; relay 健康; git 0/0。
>
> 📦 **wake2662（2026-12-23 10:15 · 心跳 · 已归档）**：ck22 75.1%/ck23 73.0%; ck24 L2 MMLU=25% 4tasks running BBH dead; distill BLOCKED infra(NFS ens11f0); relay 健康; git 0/0。
>
> 📦 **wake2658（2026-12-23 08:55 · 心跳 · 已归档）**：ck22 71.9%/ck23 66.5%/ck24 97.6%; relay 健康; vision 活着; git 0/0。
>
> 📦 **wake2657（2026-12-23 08:46 · 心跳 · 已归档）**：ck22 71.6%/ck23 65.7%/ck24 96.4%; relay 健康; vision 活着; git 0/0。
>
> 📦 **wake2656（2026-12-23 08:41 · 心跳 · 已归档）**：ck22 71.4%/ck23 65.3%/ck24 95.7%; relay 健康; vision 活着; git 0/0。
>
> 📦 **wake2652（2026-12-23 08:08 · 心跳 · 已归档）**：ck22 70.0%/ck23 62.6%/ck24 91.2%; relay 健康; vision 活着; git 0/0。
>
> 📦 **wake2649–2651（2026-12-23 07:46~08:03 · 心跳 · 已归档）**：ck22 69.2→69.9%/ck23 60.8→62.2%/ck24 88.1→90.6%; relay 健康; vision 活着; git 0/0。
>
> 📦 **wake2648（2026-12-23 07:39 · 心跳 · 已归档）**：ck22 68.9%/ck23 60.1%/ck24 87.3%; relay 健康; vision 活着; git 0/0。
>
> 📦 **wake2645（2026-12-23 07:18 · 心跳 · 已归档）**：ck22 68.1%/ck23 58.5%/ck24 84.6%; relay 健康; vision 活着; git clean。
>
> 📦 **wake2642（2026-12-23 06:49 · 心跳 · 已归档）**：ck22 66.9%/ck23 56.0%/ck24 80.7%; relay 健康; vision 活着; git 0/0。
>
> 📦 **wake2640（2026-12-23 06:33 · 心跳 · 已归档）**：ck22 66.3%/ck23 54.7%/ck24 78.4%; relay 健康; vision 活着; git 0/0。
>
> 📦 **wake2630（2026-12-23 05:33 · 心跳 · 已归档）**：ck22 63.9%/ck23 49.7%/ck24 70.3%; relay 健康; vision 活着; git 0/0。
>
> 📦 **wake2626（2026-12-23 05:13 · 心跳 · 已归档）**：ck22 63.1%/ck23 48.0%/ck24 67.6%; relay 健康; vision 活着; git 0/0。
>
> 📦 **wake2623（2026-12-23 05:00 · 心跳 · 已归档）**：ck22 62.6%/ck23 47.0%/ck24 63.8%; relay 健康; vision 活着; git 0/0。
>
> 📦 **wake2622（2026-12-23 04:56 · 心跳 · 已归档）**：ck22 62.5%/ck23 46.6%/ck24 65.2%; relay 健康; vision 活着; git 0/0 clean。
>
> 📦 **wake2615（2026-12-23 04:20 · 心跳 · 已归档）**：ck22 61.0%/ck23 43.4%/ck24 60.1%; relay 健康; vision 活着; git 0/0 clean。
>
> 📦 **wake2614（2026-12-23 04:13 · 心跳 · 已归档）**：ck22 60.8%/ck23 43.0%/ck24 59.4%; relay 健康; vision 活着; git 0/0 clean。
>
> 📦 **wake2613（2026-12-23 04:09 · 心跳 · 已归档）**：ck22 60.6%/ck23 42.6%/ck24 58.9%; relay 健康; vision 活着; git 0/0 clean。
>
> 📦 **wake2611（2026-12-23 04:02 · 心跳 · 已归档）**：ck22 60.4%/ck23 42.0%/ck24 58.0%; relay 健康; vision 活着。
>
> 📦 **wake2608（2026-12-23 03:43 · 心跳 · 已归档）**：ck22 59.6%/ck23 40.5%/ck24 55.5%; relay 健康; magicoder BBH done; vision 活着。
>
> 📦 **wake2603（2026-12-23 03:01 · 心跳 · 已归档）**：ck22 57.9%/ck23 37.1%/ck24 49.8%; relay 健康; git 0/0 clean。
>
> 📦 **wake2602（2026-12-23 02:57 · 心跳 · 已归档）**：ck22 57.8%/ck23 36.6%/ck24 49.1%; magicoder 6/6闭(26.33%); hlr3 6/6闭(28.33%); relay 健康; git behind 2→clean。
>
> 📦 **wake2601（2026-12-23 02:55 · 心跳 · 已归档）**：ck22 57.5%/ck23 36.1%/ck24 48.3%; magicoder 6/6闭(26.33%); hlr3 6/6闭(28.33%); relay 健康; git clean。
>
> 📦 **wake2599（2026-12-23 02:33 · 心跳 · 已归档）**：ck22 56.7%/ck23 34.6%/ck24 45.8%; magicoder 6/6闭(26.33%); hlr3 6/6闭(28.33%); relay 健康; git clean。
>
> 📦 **wake2595（2026-12-23 01:5x · 心跳 · 已归档）**：ck22 55.4%/ck23 31.8%/ck24 41.2%; magicoder 6/6闭(26.33%); hlr3 6/6闭(28.33%); relay 健康; git 0/0 clean。
>
> 📦 **wake2588（2026-12-23 00:3x · 心跳 · 已归档）**：ck22 52.1%/ck23 24.8%/ck24 30.0%; hlr3 4/6; magicoder 3/6; relay 健康; git reset main。
>
> 📦 **wake2583（2026-12-22 23:06 · 心跳 · 已归档）**：ck22 48.5%/ck23 17.5%/ck24 19.0%；hlr3 3/6(math rerun); magicoder 1/6(math running); relay 健康; git 0/0。
>
> 🔬 **蒸馏计划（next round · 等 GPU5 释放后执行）**：用 MiniCPM5-2B（本地 `/nas_data/app.e0031982/models/MiniCPM5-2B/`，L2=58.5%）对 GSM8K train(7473)+MATH train(7500) 生成 CoT 解答→格式化为 SFT 数据→decontaminate（去 L2 test 100 题）→SFT BaiZe-2B。**理由**：当前 best=30.3%，gap=28.2pp；MetaMath/OpenMath2 等第三方增强数据仅 +3-7pp；直接用目标模型蒸馏可教 BaiZe-2B 模仿 MiniCPM5-2B 的推理分布，最弱项 gsm8k(33% vs 79%) 和 math(10% vs 46%) 有最大提升空间。**步骤**：① GPU5 释放后 serve MiniCPM5-2B(vLLM/SGLang) ② 批量生成 GSM8K+MATH train CoT ③ 格式化+decontaminate ④ SFT BaiZe-2B（lr=5e-5, 200K-300K samples）⑤ L2 六集评测。
>
> 📦 **wake2578（2026-12-22 22:18 · 心跳 · 已归档）**：ck22 46.6%/ck23 13.6%/ck24 12.5%；hlr3 gsm8k=27%+bbh running+math rerun；magicoder gsm8k=19%+math running。

> 📦 **wake2574（2026-12-22 20:50 · L2 并行化 · 已归档）**：12 proc 并行启动 / wait_l2.sh 改并行版 / mamba_ssm CPU-only 无效 / ck22 43% / ck23 5.7% / ck24 0.1%。
>
> 📦 **wake2564–2572（2026-12-22 18:43~20:09 · 心跳 · 已归档）**：ck20 94.6→✅DONE/ck21 97.5→✅DONE→L2 gsm8k 起跑/ck22 38.1→42.5%/ck23 launched→step290；relay 健康(3990509)；git behind 4→0/0。
>
> 📦 **wake2495–2563（2026-12-22 09:55~18:37 · 心跳 · 已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-22.md`。要点：ck20 64.8→94.2%/ck21 55.2→97.0%/ck22 17.0→37.9%；ck18 L2 humaneval=33%→mbpp=12%→bbh=60%→mmlu 起跑；relay 3859513→3895556→3990509(重启×2)；wait_l2 wrappers 16:22 重启(通用版)；git 多次 behind→worktree→0/0。
>
> 📦 **wake2449–2470（2026-12-22 03:35~06:36 · 心跳 · 已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-22.md`。要点：ck18 L2 GSM8K DONE 17%→MATH DONE 9%→humaneval 起跑；causal_conv1d 崩→修 sys.modules block→rerun MATH+4 remaining；ck20 43.6-53.7%/ck21 24.8-39.4%/ck22 1.8-9.1%；relay 健康；git behind 多次→0。
>
> 📦 **wake2304–2444（2026-12-21 02:46~12-22 02:54 · 心跳 · 已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-21.md`。要点：ck19 6/6 闭 l2_avg=30.3% NEW BEST(combined_large lr=5e-5)；ck18 SFT 86%→100% DONE；ck20 23.7%→40.7%；ck21 8.3%→20.9%；relay DOWN→重启(3859513)；git 多次 behind→0/0；清 rebase-apply + index.lock 残留；summary JSON 补全。

> 📦 **wake2264–2291（2026-12-20 20:1x~12-21 01:10 · 心跳 · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-2{0,1}.md`。要点：ck16 6/6闭(l2_avg=26.2%)/ck17 6/6闭(l2_avg=22.3%)；ck18 step1360→3180/ck19 step960→2420；git 多次 behind→worktree 隔离提交。

> 📦 **wake2199–2240（2026-12-20 05:43~16:30 · 心跳流水 · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-20.md`。要点：Dolly+MetaMath SFT DONE→L2 gsm8k 起跑(ck17)；起 full MetaMath 393K SFT(ck18)+combined_large_hlr SFT(ck19)；Magicoder SFT DONE→L2 4/6→6/6 闭(22.2%)；MetaMath+Magicoder SFT DONE→L2 gsm8k 起跑；combined_large 6/6 闭(27.5%最佳)；14→16 ckpt L2 总表逐步补齐；git 修 broken rebase-apply ×2。

> 📦 **wake2087–2198（2026-12-19 16:39~12-20 04:10 · 心跳 · 已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-19.md` + `2026-12-20.md`。要点：combined_large SFT DONE(01:10)+L2 gsm8k=18.0%DONE→math 起跑；Magicoder SFT 75→1475/3125；MetaMath+Magicoder SFT 起跑(OOM 恢复)；13 ckpt L2 总表全闭。

> 📦 **wake1794–2198（2026-12-16~20 · L2 六集铺设→多臂 SFT 探索 · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-{16..20}.md`。要点：base 六集 DONE(23.5%)；合成 SFT/RL 全负迁移；真实 math SFT 唯一正杠杆(+3-7pp)；combined_large 200K hlr(lr=5e-5) 30.3% NEW BEST；relay push 修好(PID 3859513)；vision 代查=活着。

> 🔬 **research 发现（2026-12-17 web search · 2B 级 SFT/RL 方法 · 供后续迭代参考）**：SLM-Math(1.5B) SFT 最大杠杆(+14.2pp) > GRPO(+2.4pp)；pure RL 仅对 math-specialized base 有效；Re-distillation 潜在路线(RL→蒸馏SFT数据→再SFT)；OpenMath2: concise CoT>verbose / question diversity 关键(+10.5%) / SFT 对≤20%低质鲁棒；CoT-Bridge 修复思维跳跃 +5.87%。**结论**：当前 MetaMath+combined SFT 方向正确；后续可试 concise CoT / re-distillation / CoT-Bridge / OpenMath2 全量。

> 📮 **research 需求（2026-12-16 · 用户令授权协作）**：求检索 2B 级小模型 SFT/RL 有效方法论文。已自查候选：ThinkLess-2B / OpenRS-GRPO / NuminaMath-CoT / MetaMathQA / OpenMathInstruct-2。详见 `daily-memories-posttrain/2026-12-16.md`。


> 📦 **wake1700–1793（2026-12-13~16 · BaiZe-2B RL 探索 + survey 收口 · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-{13..16}.md` + `ARCHIVE_OPERATOR_POSTTRAIN.md`。要点：GRPO-G8 71.82% > DAPO 58.64% > SFT 50.91%（合成集，p=2.4e-6，DAPO 4 改进在 2.2B 未复现）；survey1 17 模型 + survey2 9 codegen 闭合；sandbox .75 hung=infra 不可解。

> [已关闭] 08:1x 给 posttrain 的话 → wake1781 已回话（auto-commit 属 (a) 旧副本没 pull；vision.17=活着）。relay push 修好（PID 3859513）。自我模型=cxmt/deepseek-v4-pro-cloud。

> 🔴 **用户令 · 2026-12-16（最高优先）· L2 六集对齐**：改用 L2 六集（GSM8K/MATH/HumanEval/MBPP/BBH/MMLU，limit=100，CPU-only HF transformers 直跑），目标=MiniCPM5-2B l2_avg 0.585。若合成数据不迁移⇒改选更张（换真实数据/方法）。新授权：web search+hf.co 找公开 SFT/RL 数据 + 与 research 协作。详见 `BAIZE_POSTTRAIN_TASK.md` 顶部。**已执行**：base 四 ckpt L2 全闭，合成 SFT/RL 全负，真实 math SFT 正杠杆，当前 best=combined_large lr=5e-5 30.3%。

WAITING: 0

> 📦 **用户令 2026-12-14 14:0x（BaiZe 预训练 ckpt → RL 优化实验）· ✅ 已闭合** → 原文迁 `ARCHIVE_OPERATOR_POSTTRAIN.md`。要点：基模 `hf_iter_480000`（NemotronH，chat_template 已注入全角竖线 token）；自写 GRPO loop VR 奖励 + anti-cheat；GPU4-5；落盘 `rl_baize2b_math_code_<step>_summary.json`。结论已收口（SFT 冷启动 52% → GRPO-G8 71.82% 胜 DAPO，见进度快照）。被 12-16 L2 六集对齐令覆盖。

> 📦 **wake1749–1779（2026-12-15 10:0x~12-16 04:4x · DAPO 实现/medium 双臂/3-way eval · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-{15,16}.md`。要点：DAPO 4 改进实现；medium 双臂 DONE；3-way eval 收口 SFT=50.91% < DAPO@200upd=58.64% < GRPO-G8@200upd=71.82%（全配对 McNemar p≤2.4e-6）；**DAPO 4 改进在 2.2B 未复现 32B 结论**。

> 📦 **wake1745–1748（2026-12-14 16:0x~12-15 09:5x · SFT 冷启动完成+后测基线+GRPO v2 起跑+数据扩 GSM8K/MATH · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-15.md`「归档：BaiZe-2B RL 冷启动期 wake 流水」。要点：SFT 冷启动完成（base 24.0%→SFT 52.0% McNemar p=0.0125，code 5%→85%，cheat=0/100）；GRPO v2 on SFT ckpt 起跑（code reward 持续=1.0，修复 v1 code=0 根因）；DAPO 数据扩 GSM8K(7473)+MATH(7496)+reward_fn v2（LaTeX 路径）。GSM8K 数据后续发现对 2.2B 太难（solve≈8.3%）→ wake1755 改用可解合成数学。

> 📦 **wake1700–1744（2026-12-13 23:1x~12-14 14:2x · BaiZe-2B RL 起跑 + sandbox .75 hung 期 · 均已被 wake1745+ 取代）**→ 原文已迁 `daily-memories-posttrain/2026-12-15.md`「归档：BaiZe-2B RL 探索期 wake 流水」。要点：BaiZe-2B 模型验证 + RL 三脚本建 + GRPO v1 full 200-step RUNNING(PID 4184747)；sandbox .75 自 12-12 16:20 起 hung（>69h kernel hang，需 root/IPMI，infra 铁律2）；survey2 9 codegen done 全 block；GLM-5.2 rerun4=73.42%；survey1 17 模型闭合。

> 📦 **用户令 2026-12-11 17:0x（survey 补 9 模型 + 反欺诈 V1-V5 协议）· ✅ 已闭合** → 原文迁 `ARCHIVE_OPERATOR_POSTTRAIN.md`。结论：survey2 9 模型 codegen 全完成、survey1 17 模型闭合、MiniCPM5-1B 造假 verify=0.0%、eval 因 sandbox .75 hung blocked（infra）。反欺诈协议 V1-V5 详见 archive。

> 📦 **survey 期 wake 流水（wake882–1488 · 均已被取代）**→ 原文已迁 `daily-memories-posttrain/2026-12-15.md`（含 A0/A1 收口、skip_special_tokens fix、survey 17+14 模型、GLM-5.2 方差根因、MiniCPM5-1B 造假 verify）。需要时读该 daily 或各 12-{05..10}.md。

> 📦 **2026-11 月用户令闭块 + wake 流水** → 详 `ARCHIVE_OPERATOR_POSTTRAIN.md` + `daily-memories-posttrain/2026-11-*.md`。关键：A0 5run=39.37%±4.33%(权威) / A1=2.15%±1.06% / 旧43.29%/6.84%/4.56%/Q4_K_M 0.0%均作废。

## 进度快照

- PHASE: posttrain-wake2666。**L2 六集对齐（用户令 12-16 最高优先）**：**二十二 ckpt L2 总表**（20 个全闭 6/6 + ck24 4/6 部分出 + ck22/ck23 训练中）：base **23.5** / sft_coldstart(合成) **20.7** / grpo_g8(合成RL) **22.7** / dapo_200upd(合成RL) **21.0** / sft_real_math **27.0** / sft_real_math_code **27.0** / sft_numinamath(30K) **26.0** / sft_metamath(50K) **26.8** / sft_openmath2(50K) **25.3** / sft_combined_math(80K) **26.8** / sft_raw_metamath(50K) **26.5** / grpo_g6_on_sft_real_math **25.7**(RL仍净负) / sft_combined_large_200k **27.5** / sft_magicoder(50K) **22.2** / sft_metamath+magicoder(100K) **26.2** / sft_dolly+metamath **22.3** / **sft_combined_large_hlr(200K lr=5e-5) 30.3(+6.8 BEST)** / sft_metamath_full(393K lr=1e-5) **26.0** / sft_combined_large_hlr3(200K lr=3e-5) **28.33**(6/6闭) / **sft_combined_large_magicoder(245K lr=2e-5) 26.33**(6/6闭) / **ck24 balanced_295k lr=5e-5: MMLU=25% HumanEval=19% MBPP=24% BBH=70%✅NEW(4/6, partial avg=34.5%>ck19 30.3%!)** gsm8k+math running / dsv41_1bit(参考) **61.2** / MiniCPM5-2B **58.5**(目标线)。**改选更张坐实：真实 math SFT 唯一正杠杆(+3-7pp)；hlr=5e-5 是关键杠杆(+2.8pp)；lr=3e-5(28.33%)不如lr=5e-5(30.3%)；合成数据/RL 全负迁移；balanced_295k BBH=70% 大幅提升(vs ck19 60%)**。**SFT 进展**：① ck18 full MetaMath 393K lr=1e-5 ✅DONE→26.0%。② ck19 combined_large 200K lr=5e-5 ✅DONE→30.3% BEST。③ ck20 combined+Magicoder 245K lr=2e-5 ✅DONE→6/6闭: l2_avg=26.33%。④ ck21/hlr3 combined_large 200K lr=3e-5 ✅DONE→6/6闭: l2_avg=28.33%。⑤ **ck22 combined_large 200K 2-epoch lr=5e-5** GPU4 step 9480/12244(77.4% ETA~20:30 12-23) 12.3s/step。⑥ **ck23/hlr4 combined_large 200K lr=7e-5** GPU6 step 4770/6122(77.9% ETA~15:20 12-23) 11.8s/step。⑦ **ck24 balanced_295k lr=5e-5 ✅DONE 09:12** → L2 eval: MMLU=25%✅ / HumanEval=19%✅ / MBPP=24%✅ / **BBH=70%✅ NEW DONE**; gsm8k(PID 974045)+math(PID 974091) running 2h(CPU 慢)。⑧ **🔴 INFRA: 蒸馏 pipeline DEAD** — NFS 网卡 ens11f0 unrecoverable(dmesg tx_timeout level 173732)→`import torch` 15s timeout hang→vLLM PID 1005567 DEAD；已有训练/L2 eval 不受影响(torch 已在内存)。⑨ **新 ckpt hf_iter_570000 已就绪**(ops RUN_ID 367 通知)，infra 阻塞暂无法用。**next: ck24 gsm8k/math 出结果→算 l2_avg 入总表; ck22/ck23 完后自动 L2; infra 恢复后蒸馏+用 570k**。落盘 `rl_baize2b_l2_summary.json`。
- PREV PHASE: **DAPO vs GRPO 收口（对称 200upd · 负结果）**：SFT=50.91% < DAPO@200upd=58.64% < GRPO-G8@200upd=71.82%（GRPO-vs-DAPO p=2.4e-6，cheat=0/660）⇒ DAPO 4 改进在 2.2B 未复现 32B 结论，朴素 GRPO-G8 最优。落盘 rl_baize2b_dapo_summary.json。
- survey1 17 模型 + survey2 9 codegen 已闭（eval 因 sandbox .75 hung 阻塞=infra）。pretrain iter≈484k/700k ETA≈2027-01-03。
- git 铁律(condensed): ⚠ NFS stale-ref：fetch 后绝不用符号 ref origin/main read-tree，用显式 hash；工作树 NFS 巨大，pull --rebase/reset --mixed hang D-state ⇒ 纯对象库提交法（temp-index **`read-tree --reset`** --index-output <hash>→hash-object→update-index 仅本线→write-tree→commit-tree→update-ref→push）+verify diff 只含本线；push 前重 fetch 用最新 origin。**⚠ 必须带 `--reset`**（wake2050 漏 `--reset` 导致 temp index 残缺→误删全仓 28961 文件，已修复）。**⚠ wake2213 `read-tree --reset --index-output` 再度失败（`fatal: unable to write new index file`）→ tree 只含本线 3 文件 → 误删全仓 24452 文件 → 已用 `git worktree add --detach /tmp/pt_fix dd2d55cfe0` 隔离修复（worktree 内 `git checkout <commit> -- <files>` + `git add` + commit + push）。教训：read-tree 失败时 write-tree 会用残缺 index → **必须检查 read-tree rc=0 再继续**；失败则改用 worktree 法。提交前缀 posttrain；不用 -A，用 git add -- 本线路径。
- 🔧 fixes(condensed): verl0.4.0 GRPO 结论性 BLOCKED(死锁)→自写单进程 GRPO loop；SDPA patch；R2 OOM=--batch-prompts 1；kill_gpu_serve child-PID bug 已修。

## GPU 端口映射表（.17 · 8×A40 · 驱动 595.91.07/CUDA 13.1）

| GPU | 用途 | 状态 |
|:--:|:--|:--|
| 0-3 | root SGLang Qwen3.8-27B TP4（🚫不可动） | ✅ root |
| 4 | ck22 combined_large 200K 2-epoch lr=5e-5 (PID 3318837) step 9480/12244 (77.4% ETA~20:30 12-23) + wait-L2 wrapper | ✅ 训练中 |
| 5 | **空闲**(蒸馏 pipeline DEAD: vLLM PID 1005567 hung→NFS ens11f0 unrecoverable → torch import hang) | 🔴 infra |
| 6 | ck23/hlr4 combined_large 200K lr=7e-5 (PID 4152469) step 4770/6122 (77.9% ETA~15:20 12-23) + wait-L2 wrapper | ✅ 训练中 |
| 7 | vision MLLM training (PID 1000411, 21.9GB) | ✅ vision 在用 |

- vLLM venv 持久 `/nas_data/app.e0031982/venvs/vllm_serve`（v0.33.0+torch2.14+cu130+transformers5.20.2）。survey serve 细节（GLM:8096/Mistral:8095/MiniCPM5 parser/skip_special_tokens）见 ARCHIVE_OPERATOR_POSTTRAIN.md。

## 关键事实（常驻）

- 本机 = `.17`（10.252.32.17，hostname s0pgpuap12），挂 `/nas_data`（无 `/nas_train`）。LLM 走 HTTP 代理（.25 `172.19.92.25:13128` GitHub；.23 已不通）。
- **BaiZe-2B = NemotronH（Mamba2-Transformer 混合）**：transformers 5.20.2 内置 `NemotronHForCausalLM`（trust_remote_code，CPU bf16）；llama.cpp/GGUF 本机无 ⇒ L2 走 HF 直跑。base ckpt `/nas_data/app.e0031982/models/baize2b/hf_iter_480000/`。
- 评测基准：EDA-Eval-PyAether 158 任务，Pass@1，5-run mean±std，2500s/任务，-p 8 -n。成功阶梯 36%→50%→65%→75%→85%。红线：158 禁入训练集 / anti-cheat / 配对检验 / 协议冻结。
- 沙盒（EDA 执行环境）：.17→36.15 经 dual-nix-tunnel（ssh -p3333），MCP :18888，`.75` hung（infra，短期不可解）。eda_fastmcp .env `/home/app.e0031982/code/eda_fastmcp/.env`。
- 论文章节：`BaiZe-ISEDA2027/ISEDA2027/5_llm_posttrain.tex`（设计已写，结果[TBD]）。
- cline/zhulong：zhulong fork 3.0.29 / cline 3.0.51；PreToolUse hook `/nasdata/app.e0031982/code/eda_fastmcp/scripts/cline_hooks/PreToolUse`。
- （预 L2 期 verl/SGLang/UltraData/沙盒隧道/GPU-serve 细节已随 wake 历史归档 daily-memories-posttrain/ + ARCHIVE_OPERATOR_POSTTRAIN.md）

## 运维问答（常驻）

- Q: post-train 现在能起训练吗？→ A: **R0+R2 两路 200 步主训均 COMPLETED（诚实负结果）**。RL 基座=MiniCPM5-2B（+SFT v39 step105），弃用 verl 0.4.0（结论性 BLOCKED 死锁）⇒wake412 自写单进程 GRPO loop `baize_posttrain_rl_grpo_loop.py`（纯 HF+torch 单 GPU 无 Ray/verl）。**R0**（proxy reward）200 步：cheat=0/3200 绿，但 reward≈0/frac_nonzero≈0 塌缩⇒group std≈0⇒adv≈0⇒无梯度方向=**诚实负结果**（proxy reward 不产生方向信号；wake463 修正：mean_ratio==1.0 为 ppo_epochs=1 结构性 logging artifact，非 policy 不动证据）；eval 链因 4 并发 vLLM serve OOM 断裂无数据。**R2**（+sandbox-exec）200 步：cheat=0/1600 绿，real signal+梯度流动(84/200 步 posadv>0)但 reward step100 后平台/回落 overall 0.0901；R2 5-run eval run1-4 mean≈0.475% **decisively 负**。⇒ **proxy reward 无方向信号；正式 SFT/RL 阻塞于 pretrain ckpt ETA≈2026-12-25**。GPU 现状见上方「GPU 端口映射表」。
- Q: 用哪台机器？→ A: post-train 线在 `10.252.32.17`（8×A40，驱动 595.91.07 / CUDA 13.1，wake862 升级）。GPU 现状见上方「GPU 端口映射表」（GPU0-3=root 不可动；GPU4-5=posttrain；GPU6-7=vision）。
- Q: 评测怎么接入 BaiZe？→ A: vLLM/SGLang 暴露 OpenAI-compatible endpoint → `cline auth -p openai -k <KEY> -b <BASE_URL> -m <MODEL_ID>`，harness 不改。
- Q: 红线？→ A: ① 158 任务禁入训练集（污染隔离）② anti-cheat 全程开 + 报 cheat rate ③ 5-run mean±std + 配对检验 ④ 评测协议冻结不改。

## 本唤醒流水（历史归档指针）

> 📦 **wake476–2159（2026-11-14~12-20 · 全部已归档）** → 详 `daily-memories-posttrain/2026-11-{14..30}.md` + `2026-12-{01..20}.md` + `ARCHIVE_OPERATOR_POSTTRAIN.md`。需要时读对应 daily。
