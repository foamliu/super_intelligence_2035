# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

> [22:41] **wake3205 · 心跳 · 无新令 · 全线运行中**：relay 活(started 21:36 poll20s RUN_ID 372); hlr_sft math L2 eval RUNNING(PID 2507517 53min 慢Mamba ref kernel 无结果 gsm8k已完=32% NEGATIVE); GRPO-800upd GPU4 PID 2397477 step 222/800 reward=0~0.75 **code=0.000 持续** cheat=0/3200 ckpt200 saved 43.5s/step ETA~Dec27 05:40; code-SFT GPU5 PID 1441247 step 4800/9062(53.0%) 14.8s/step ETA~Dec27 16:20; 600k SFT GPU6 PID 1442451 step 5660/9247(61.2%) 12.5s/step ETA~Dec27 11:10; vision.17 活(GPU7 100%); ops inbox RUN_ID 372=600k ckpt 通知(只读 无动作); git up-to-date origin/main。**下一步**: 等 hlr_sft math 完→汇总 hlr_sft L2; 等 GRPO-800upd/SFT 两臂完→各自 L2 eval; ⚠️ GRPO-800upd code=0 持续→待 code-SFT 完后用含 code 格式的 SFT ckpt 重跑 RL。

> 📦 **wake3204（2026-12-26 22:36 · 心跳 · 已归档）**：relay 活; hlr_sft math RUNNING(49min); GRPO-800upd step215 code=0; code-SFT 52.7%; 600k SFT 61.0%; vision.17 活; 无新令。

> 📦 **wake3203（2026-12-26 22:31 · 心跳 · 已归档）**：relay 活; hlr_sft math RUNNING(44min); GRPO-800upd step209 code=0; code-SFT 52%; 600k SFT 60%; vision.17 活; 无新令。

> 📦 **wake3201（2026-12-26 22:10 · 心跳 · 已归档）**：relay 活; hlr_sft math RUNNING; GRPO-800upd step181 code=0; code-SFT 51.5%; 600k SFT 59.7%; vision.17 活; 无新令。

> 📦 **wake3200（2026-12-26 21:51 · 心跳 · 已归档）**：relay 清重复(杀 PID 2497120 保留 1969246); hlr_sft_400upd L2 gsm8k=32% DONE(负结果); math RUNNING; GRPO-800upd step 154/800 code=0; code-SFT 50.8%; 600k SFT 58.7%; vision.17 活; 无新令。

> 📦 **wake3199（2026-12-26 21:39 · 心跳 · 已归档）**：relay 重启 PID 2497120; grpo_gsm8k_math_400upd L2 6/6闭=33.33% NEGATIVE; hlr_sft L2 gsm8k RUNNING; GRPO-800upd step~130; code-SFT 50.2%; 600k SFT 58.1%; vision.17 活; 无新令。

> 📦 **wake3194（2026-12-26 20:10 · 心跳 · 已归档）**：relay 重启 PID 2406190; GRPO-800upd step19/800 reward=0.75; gsm8k_math L2 4/6 bbh RUNNING; hlr-sft L2 gsm8k RUNNING; code-SFT 46.2%; 600k SFT 53.4%; vision.17 活; 无新令。

> 📦 **wake3192（2026-12-26 20:10 · 心跳 · 已归档）**：relay 重启 PID 2406190; GRPO-800upd step19/800 reward=0.75; gsm8k_math L2 4/6 bbh RUNNING; hlr-sft L2 gsm8k RUNNING; code-SFT 46.2%; 600k SFT 53.4%; vision.17 活; 无新令。

> 📦 **wake3190（2026-12-26 19:28 · 心跳 · 已归档）**：GRPO-hlr-sft step387/400; gsm8k_math L2 mbpp RUNNING(3/6 done); balanced_code L2 6/6闭=33.67%; code-SFT 44.3%; 600k SFT 51.3%; relay 活; 无新令。

> 📦 **wake3188（2026-12-26 19:06 · 心跳 · 已归档）**：GRPO-hlr-sft step354/400; gsm8k_math L2 mbpp RUNNING; balanced_code L2 6/6闭=33.67%; code-SFT 43.3%; 600k SFT 50.0%; relay 活; 无新令。

> 📦 **wake3187（2026-12-26 18:52 · 心跳 · 已归档）**：GRPO-hlr-sft step344/400; gsm8k_math L2 humaneval DONE=27%→mbpp RUNNING; balanced_code L2 6/6闭=33.67%; code-SFT 42.7%; 600k SFT 49.4%; relay 活; 无新令。

> 📦 **wake3186（2026-12-26 18:48 · 心跳 · 已归档）**：GRPO-hlr-sft step338/400; gsm8k_math L2 humaneval RUNNING(1h27m); balanced_code L2 6/6闭=33.67%; code-SFT 42.4%; 600k SFT 49.2%; relay 活; 无新令。

> 📦 **wake3185（2026-12-26 18:39 · 心跳 · 已归档）**：GRPO-hlr-sft step327/400; gsm8k_math L2 humaneval RUNNING(1h19m); balanced_code L2 6/6闭=33.67%; code-SFT 42.0%; 600k SFT 48.7%; relay 活; 无新令。
> 📦 **wake3184（2026-12-26 18:29 · 心跳 · 已归档）**：GRPO-hlr-sft step313/400; gsm8k_math L2 humaneval RUNNING(1h10m); balanced_code L2 6/6闭=33.67%; code-SFT 41.7%; 600k SFT 48.2%; relay 活; 无新令。
> 📦 **wake3183（2026-12-26 18:24 · 心跳 · 已归档）**：GRPO-hlr-sft step306/400; gsm8k_math L2 humaneval RUNNING(1h05m); balanced_code L2 6/6闭=33.67%; code-SFT 41.5%; 600k SFT 48.0%; relay 活; 无新令。
> 📦 **wake3182（2026-12-26 18:09 · 心跳 · 已归档）**：GRPO-hlr-sft step295/400; gsm8k_math L2 gsm8k=40%DONE math=21%DONE humaneval RUNNING(48m); balanced_code L2 6/6闭=33.67%; code-SFT 40.8%; 600k SFT 47.2%; relay 活; 无新令。

> 📦 **wake3181（2026-12-26 17:55 · 心跳 · 已归档）**：GRPO-hlr-sft step276/400; gsm8k_math L2 gsm8k=40%DONE math=21%DONE humaneval RUNNING; balanced_code L2 6/6闭=33.67%; code-SFT 40.2%; 600k SFT 46.5%; relay 活; 无新令。

> 📦 **wake3178（2026-12-26 17:30 · 心跳 · 已归档）**：GRPO-hlr-sft step234/400; gsm8k_math L2 gsm8k=40%DONE math=21%DONE humaneval RUNNING; balanced_code L2 6/6闭=33.67%; code-SFT 38.9%; 600k SFT 44.9%; relay 活; 无新令。

> 📦 **wake3177（2026-12-26 17:18 · 心跳 · 已归档）**：GRPO-hlr-sft step227/400; gsm8k_math L2 gsm8k=40%DONE math RUNNING; balanced_code L2 6/6闭=33.67%; code-SFT 38.5%; 600k SFT 44.6%; relay 活; 无新令。

> 📦 **wake3176（2026-12-26 17:06 · 心跳 · 已归档）**：GRPO-hlr-sft step206/400; gsm8k_math L2 gsm8k=40%DONE math RUNNING(1h17m); balanced_code L2 6/6闭=33.67%; code-SFT 37.8%; 600k SFT 43.8%; relay 活; 无新令。

> 📦 **wake3174（2026-12-26 16:51 · 心跳 · 已归档）**：GRPO-hlr-sft step190/400; gsm8k_math L2 gsm8k=40%DONE math RUNNING(1h05m); balanced_code L2 6/6闭=33.67%; code-SFT 37.3%; 600k SFT 43.1%; relay 活; 无新令。

> 📦 **wake3173（2026-12-26 16:38 · 心跳 · 已归档）**：GRPO-hlr-sft step166/400; gsm8k_math L2 gsm8k=40%DONE math RUNNING; balanced_code L2 6/6闭=33.67%; code-SFT 36.5%; 600k SFT 42.2%; relay 活; 无新令。

> 📦 **wake3172（2026-12-26 16:28 · 心跳 · 已归档）**：GRPO-hlr-sft step158/400; gsm8k_math L2 gsm8k=40%DONE math RUNNING; balanced_code L2 6/6闭=33.67%; code-SFT 36.3%; 600k SFT 41.9%; relay 活; 无新令。

> 📦 **wake3171（2026-12-26 16:12 · 心跳 · 已归档）**：GRPO-hlr-sft step137/400; gsm8k_math L2 gsm8k=40%DONE math RUNNING; balanced_code L2 6/6闭=33.67%; code-SFT 35.5%; 600k SFT 41.1%; relay 活; 无新令。

> 📦 **wake3170（2026-12-26 16:03 · 心跳 · 已归档）**：GRPO-hlr-sft step125/400; gsm8k_math L2 gsm8k=39%DONE math RUNNING; balanced_code L2 6/6闭=33.67%; code-SFT 35.2%; 600k SFT 40.7%; relay 活; 无新令。
> 📦 **wake3169（2026-12-26 15:48 · 心跳 · 已归档）**：GRPO-hlr-sft step105/400; balanced_code L2 6/6闭=33.67%; gsm8k_math L2 gsm8k=39%DONE math RUNNING; code-SFT 34.5%; 600k SFT 39.9%; relay 活; 无新令。
> 📦 **wake3166（2026-12-26 15:25 · 心跳 · 已归档）**：GRPO-hlr-sft step74/400; balanced_code L2 6/6闭=33.67%(TIE best); gsm8k_math L2 gsm8k RUNNING; code-SFT 33.4%; 600k SFT 38.6%; relay 活; 无新令。
> 📦 **wake3165（2026-12-26 15:20 · 心跳 · 已归档）**：GRPO-hlr-sft step67/400; balanced_code L2 6/6闭=33.67%(TIE best); gsm8k_math L2 gsm8k RUNNING; code-SFT 33.2%; 600k SFT 38.4%; relay 活; 无新令。
> 📦 **wake3164（2026-12-26 15:15 · 心跳 · 已归档）**：GRPO-hlr-sft step59/400; balanced_code L2 6/6闭=33.67%(TIE best); gsm8k_math L2 gsm8k RUNNING; code-SFT 33.0%; 600k SFT 38.2%; relay 活; 无新令。
> 📦 **wake3163（2026-12-26 15:10 · 心跳 · 已归档）**：GRPO-hlr-sft step45/400; balanced_code L2 5/6 mmlu RUNNING; gsm8k_math L2 gsm8k RUNNING; code-SFT 32.3%; 600k SFT 37.4%; relay 活; 无新令。
> 📦 **wake3162（2026-12-26 15:10 · 心跳 · 已归档）**：GRPO-hlr-sft step32/400; balanced_code L2 5/6 mmlu RUNNING; gsm8k_math L2 gsm8k RUNNING; code-SFT 31.9%; 600k SFT 36.9%; relay 活; 无新令。

> 📦 **wake3161（2026-12-26 14:43 · 心跳 · 已归档）**：GRPO-hlr-sft step23/400; balanced_code L2 4/6 bbh RUNNING; gsm8k_math L2 gsm8k RUNNING; code-SFT 31.5%; 600k SFT 36.4%; relay 活; 无新令。

> 📦 **wake3160（2026-12-26 14:38 · 心跳 · 已归档）**：GRPO-hlr-sft step~10/400; gsm8k_math L2 gsm8k RUNNING(2h); balanced_code L2 bbh RUNNING 4/6 done; code-SFT 31.3%; 600k SFT 36.2%; relay 活; 无新令。

> 📦 **wake3159（2026-12-26 14:15 · 心跳 · 已归档）**：GRPO-hlr-sft起跑GPU4; gsm8k_math L2 gsm8k RUNNING; balanced_code L2 bbh RUNNING; code-SFT 30.0%; 600k SFT 34.6%; relay 活; 无新令。

> 📦 **wake3158（2026-12-26 14:00 · 心跳 · 已归档）**：GRPO-gsm8k_math DONE(400/400)→L2 eval起跑; balanced_code L2 4/6 done(bbh RUNNING); code-SFT 29.6%; 600k-SFT 34.1%; relay 活; 无新令。

> 📦 **wake3143~3154（2026-12-26 12:15~13:35 · 心跳 · 均已归档）**：GRPO step262→372; balanced_code L2 gsm8k=39% math=22% humaneval=22% DONE mbpp RUNNING; code-SFT 24.5→28.7%; 600k-SFT 27.7→33.1%; relay 重启+杀重复; 无新令。

> 📦 **wake3140~3142（2026-12-26 11:41~12:03 · 心跳 · 均已归档）**：GRPO step216→262; balanced_code L2 gsm8k=39% math=22% DONE humaneval RUNNING; code-SFT 23.5→24.5%; 600k-SFT 27.0→27.7%; relay 活→死→重启; 无新令。

> 📦 **wake3139（2026-12-26 11:27 · 心跳 · 已归档）**：GRPO step200/400 ckpt200 saved; balanced_code L2 gsm8k=39% math running(75min); code-SFT 22.5%; 600k-SFT 25.9%; relay 活; 无新令。

> 📦 **wake3137（2026-12-26 11:12 · 心跳 · 已归档）**：GRPO step178/400; balanced_code L2 gsm8k=39% math running(58min); code-SFT 22.2%; 600k-SFT 25.5%; relay 活; 无新令。

> 📦 **wake3136（2026-12-26 11:03 · 心跳 · 已归档）**：GRPO step165/400 ckpt150; balanced_code L2 gsm8k=39% math running(51min); code-SFT 21.4%; 600k-SFT 24.7%; relay 活; 无新令。

> 📦 **wake3135（2026-12-26 11:00 · 心跳 · 已归档）**：GRPO step155/400 ckpt150; balanced_code L2 gsm8k=39% math running(42min); code-SFT 21.4%; 600k-SFT 24.7%; relay 活; 无新令。

> 📦 **wake3132（2026-12-26 10:18 · 心跳 · 已归档）**：GRPO step105/400; balanced_code L2 gsm8k=39% math running; killed dup combined re-eval; code-SFT 19.6%; 600k-SFT 22.7%; relay 活; 无新令。

> 📦 **wake3131（2026-12-26 10:12 · 心跳 · 已归档）**：GRPO step96/400; balanced_code L2 gsm8k running; code-SFT 19.3%; 600k-SFT 22.3%; relay 活; 无新令。
> 📦 **wake3129（2026-12-26 10:30 · 心跳 · 已归档）**：GRPO-gsm8k_math step71/400; grpo_balanced_code L2 gsm8k running; code-SFT 18.4%; 600k-SFT 21.3%; relay 活; 无新令。

> 📦 **wake3127（2026-12-26 09:37 · 心跳 · 已归档）**：GRPO-gsm8k_math step52/400 ckpt50; grpo_balanced_code L2 gsm8k running; code-SFT 17.8%; 600k-SFT 20.4%; relay 活; 无新令。

> 📦 **wake3088~3126（2026-12-26 03:00~09:20 · 心跳 · 均已归档）**：GRPO-balanced-code step33→400(DONE); combined_arm L2=32.50% NEGATIVE(6/6闭); math_arm L2=32.67% NEGATIVE(6/6闭); GRPO-gsm8k_math step18→52 ckpt50 saved; 600k SFT step1→1890; code-enhanced SFT step1→1610; 33+ ckpts 6/6 全闭 best=33.67%; relay 活(372); 无新令; git pending。

> 📦 **wake3073~3088（2026-12-25 23:22 ~ 2026-12-26 03:00 · 心跳 · 均已归档）**：GRPO-on-SFT/balanced 各臂推进+L2 eval 轮跑; 600k SFT OOM→restart batch=2; code-enhanced SFT 启动; 2 GRPO-balanced gsm8k eval 持续 running; relay 活; vision.17 活; 无新令; git 多次 behind→0/0。
> 📦 **wake3072（2026-12-25 23:48 · 心跳 · 已归档）**：GRPO-on-SFT L2 v2 1/6 done(mmlu=0.25) 5/6 running; GRPO-MATH step47/200 code=0; GRPO-COMBINED step44/200 code=0; code-SFT L2 4/6 done gsm8k+math running; 600k SFT 21.8%; relay 活; vision.17 活; 无新令; git 0/0。
>
> 📦 **wake3005~3072（2026-12-25 10:35 ~ 23:42 · 心跳 · 均已归档）**：三 SFT(combined/code/570k)训练→DONE→L2 eval; GRPO-on-SFT/balanced 各臂启动+推进; 600k SFT 启动(12.2%→28.2%); code-enhanced SFT 启动; relay 活; vision.17 活; 无新令; git 多次 behind→0/0。

> 📦 **wake2944~3052（2026-12-25 01:08 ~ 19:25 · 心跳 · 均已归档）**：三 SFT(combined/code/570k)训练→DONE(combined 92%/code 97.4%/570k 98.3%)→L2 eval; 570k L2=28.0%/combined_distill L2=32.0%(均负结果); 600k SFT 启动(0→12.2%); relay 活; vision.17 活; 无新令; git 多次 behind→0/0。

> 📦 **wake2881~2943（2026-12-24 14:56~12-25 01:08 · 心跳 · 均已归档）**：三 SFT 健康(combined 40.9→68.3%/code 23.8→50.7%/570k 32.5→61.1%); relay 多次死→重启→清重复; vision.17 活; 无新令; git behind+merge冲突→0/0。

> 📦 **wake2847~2879（2026-12-24 09:35~14:4x · 心跳 · 均已归档）**：三 SFT 健康(combined 27.0→40.4%/code 9.9→23.2%/570k 18.0→32.0%); relay 活; vision.17 活; 无新令; git 0/0。

> 📦 **wake2846（2026-12-24 09:07 · 心跳 · 已归档）**：distill_glm52_3ep L2 6/6 全闭=25.67%(3ep过拟合); 三 SFT 健康(combined 25.9%/code 8.7%/570k 16.8%); 3 watcher 活; relay 活; 无新令。

> 📦 **wake2844（2026-12-24 08:5x · 心跳 · 已归档）**：三 SFT 健康; distill_glm52_3ep L2 6/6 全闭=25.67%(3ep 过拟合<1ep 26.67%); combined 25.1%/code 8.0%/570k 16.0%; 3 watcher 活; relay 健康; 无新令。

> 📦 **wake2087~2840（2026-12-19~12-24 · 心跳流水 · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-{19..24}.md`。要点：distill_glm52 3ep L2=25.67%(过拟合)；三 SFT(combined/code/570k)训练 DONE→L2 eval；ck24 balanced_295k BEST 33.0%；GLM-5.2 云蒸馏 DONE→SFT；code-enhanced SFT 启动；600k SFT 启动。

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

- PHASE: posttrain-wake3195。**L2 六集对齐（用户令 12-16 最高优先）**：**L2 总表**（33+ ckpt 已闭，关键行）：base **23.5**(gsm8k=11% math=9% humaneval=28% mbpp=2% bbh=60% mmlu=31%) / sft_coldstart(合成) **20.7** / grpo_g8(合成RL) **22.7** / dapo_200upd(合成RL) **21.0** / sft_real_math **27.0** / sft_combined_large_hlr(200K lr=2e-5) **30.3** / balanced_295k lr=5e-5 **33.0** / sft_balanced_distill_code_final **30.67** / **🏆 grpo_g8_on_sft_balanced_code_400upd: l2_avg=33.67% BEST** / grpo_math_on_balanced_200upd **32.67%** NEGATIVE / grpo_combined_on_balanced_200upd **32.50%** NEGATIVE / distill_glm52_3ep **25.67%** / sft_balanced_295k_570k **28.0**(570k base WORSE than 480k!) / dsv41_1bit(参考) **61.2** / MiniCPM5-2B **58.5**(目标线)。**改选更张坐实**：合成数据负迁移，真实 math SFT 正杠杆(+3-7pp)，GRPO-on-SFT 略有提升(33.0→33.67%)，570k base 反而更差。**进行中**：① **GRPO-800upd on balanced_295k SFT**(GPU4 PID 2397477, step68/800, 44s/step, ETA~Dec27 05:40)→测试更多RL步数。② **grpo_gsm8k_math_400upd L2**: gsm8k=40% math=21% humaneval=27% DONE bbh RUNNING(PID 2405648), mbpp DONE=17%→4/6闭。③ **grpo_hlr_sft_400upd L2**: gsm8k RUNNING(PID 2393260, 59m, no results yet)。④ **code-enhanced-290k SFT**(GPU5 PID 1441247 step4340/9062 47.9% 14.8s/step ETA~Dec27 16:15)。⑤ **600k SFT**(GPU6 PID 1442451 step5130/9247 55.5% 12.5s/step ETA~Dec27 11:00)。
- PREV PHASE: **DAPO vs GRPO 收口（对称 200upd · 负结果）**：SFT=50.91% < DAPO@200upd=58.64% < GRPO-G8@200upd=71.82%（GRPO-vs-DAPO p=2.4e-6，cheat=0/660）⇒ DAPO 4 改进在 2.2B 未复现 32B 结论，朴素 GRPO-G8 最优。落盘 rl_baize2b_dapo_summary.json。
- survey1 17 模型 + survey2 9 codegen 已闭（eval 因 sandbox .75 hung 阻塞=infra）。pretrain iter≈601k/700k ETA≈2027-01-02。
- git 铁律(condensed): ⚠ NFS stale-ref：fetch 后绝不用符号 ref origin/main read-tree，用显式 hash；工作树 NFS 巨大，pull --rebase/reset --mixed hang D-state ⇒ 纯对象库提交法（temp-index **`read-tree --reset`** --index-output <hash>→hash-object→update-index 仅本线→write-tree→commit-tree→update-ref→push）+verify diff 只含本线；push 前重 fetch 用最新 origin。**⚠ 必须带 `--reset`**（wake2050 漏 `--reset` 导致 temp index 残缺→误删全仓 28961 文件，已修复）。**⚠ wake2213 `read-tree --reset --index-output` 再度失败（`fatal: unable to write new index file`）→ tree 只含本线 3 文件 → 误删全仓 24452 文件 → 已用 `git worktree add --detach /tmp/pt_fix dd2d55cfe0` 隔离修复（worktree 内 `git checkout <commit> -- <files>` + `git add` + commit + push）。教训：read-tree 失败时 write-tree 会用残缺 index → **必须检查 read-tree rc=0 再继续**；失败则改用 worktree 法。提交前缀 posttrain；不用 -A，用 git add -- 本线路径。
- 🔧 fixes(condensed): verl0.4.0 GRPO 结论性 BLOCKED(死锁)→自写单进程 GRPO loop；SDPA patch；R2 OOM=--batch-prompts 1；kill_gpu_serve child-PID bug 已修。

## GPU 端口映射表（.17 · 8×A40 · 驱动 595.91.07/CUDA 13.1）

| GPU | 用途 | 状态 |
|:--:|:--|:--|
| 0-3 | root SGLang Qwen3.8-27B TP4（🚫不可动） | ✅ root |
| 4 | **GRPO-800upd on balanced_295k** (PID 2397477): gsm8k_math_combined, G8, 800upd. step89/800 ~44s/step ETA~Dec27 05:40 | ✅ 训练中 |
| 5 | **code-enhanced-290k SFT** (PID 1441247): sft_code_enhanced_290k.jsonl, 1ep lr=5e-5. step4400/9062(48.6%) ~14.8s/step ETA~Dec27 16:10 | ✅ 训练中 |
| 6 | **600k SFT** (PID 1442451): hf_iter_600000 + balanced_295k, lr=5e-5, 1epoch. step5190/9247(56.1%) ~12.5s/step ETA~Dec27 11:05 | ✅ 训练中 |
| 7 | vision MLLM (PID 2438769, 5382MiB, 0% util) | ✅ 活 |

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
