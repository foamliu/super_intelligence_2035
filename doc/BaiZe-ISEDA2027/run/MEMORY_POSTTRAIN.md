# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

> [14:1x] **wake3412 · 心跳**: relay 活(PID110461 RUN_ID374 @13:19 etimes~48min); 3 SFT 健康(magicoder GPU4 step6900/7684=89.8% loss0.22 13.9s ETA~3.0h→~17:10 / metamath GPU5 step2340/6250=37.4% loss0.14 9.3s ETA~10.1h→12-29 00:15 / math_heavy GPU6 step3390/10507=32.3% loss0.17 12.1s ETA~23.9h→12-29 14:00); combined_math_80k_600k L2: gsm8k=31% math=17% humaneval=37% mbpp=3% **bbh=78%(NEW BEST)** DONE(5/6), **mmlu RUNNING**(PID137461 ~15min, prev PID3671888 已退出); **vision.17 活**(loop PID1848345, MEMORY mtime 13:59); inbox 无新 posttrain 令(mtime 12-27 18:51); disk /nas_data 89%. 无新令·纯心跳.
>
> [13:5x] **wake3411 · 心跳**: relay 活(PID110461 RUN_ID374 @13:19); 3 SFT 健康(magicoder GPU4 step6830/7684=88.9% loss0.27 13.9s ETA~3.3h→~17:10 / metamath GPU5 step2240/6250=35.8% loss0.16 9.3s ETA~10.4h→12-29 00:15 / math_heavy GPU6 step3310/10507=31.5% loss0.68 12.1s ETA~24.2h→12-29 14:00); combined_math_80k_600k L2: gsm8k=31% math=17% humaneval=37% mbpp=3% **bbh=78%(NEW BEST! prev best 71%)** DONE(5/6), **mmlu RUNNING**(PID3671888 just started @13:49); **vision.17 活**(loop PID1848345, MEMORY mtime 12:53); inbox 无新 posttrain 令(mtime 12-27 18:51); disk /nas_data 89%. 无新令·纯心跳.
>
> [13:4x] **wake3410 · 心跳**: relay 活(PID110461 RUN_ID374 @13:19); 3 SFT 健康(magicoder GPU4 step6780/7684=88.2% loss0.48 13.9s ETA~3.5h→~17:10 / metamath GPU5 step2160/6250=34.6% loss0.16 9.3s ETA~10.6h→12-29 00:15 / math_heavy GPU6 step3260/10507=31.0% loss0.31 12.1s ETA~24.3h→12-29 14:00); combined_math_80k_600k L2: gsm8k=31% math=17% humaneval=37% mbpp=3% DONE(4/6), **bbh RUNNING**(PID91344 etime~2h24m CPU slow no mamba_ssm), wait PID3671888 chains mmlu; **vision.17 活**(loop PID1848345, MEMORY mtime 12:53); inbox 无新 posttrain 令(mtime 12-27 18:51); disk /nas_data 89%. 无新令·纯心跳.
>
> [13:3x] **wake3409 · 心跳**: relay 活(PID110461 RUN_ID374 @13:19); 3 SFT 健康(magicoder GPU4 step6730/7684=87.5% loss0.33 13.9s ETA~3.7h→~17:10 / metamath GPU5 step2070/6250=33.1% loss0.26 9.3s ETA~10.8h→12-29 00:20 / math_heavy GPU6 step3190/10507=30.3% loss0.22 12.1s ETA~24.6h→12-29 14:00); combined_math_80k_600k L2: gsm8k=31% math=17% humaneval=37% mbpp=3% DONE(4/6), **bbh RUNNING**(PID91344 etime29min CPU slow), wait PID3671888(13.1h alive) chains mmlu; **vision.17 活**(loop PID1848345, MEMORY mtime 12:53); inbox 无新 posttrain 令(mtime 12-27 18:51); disk /nas_data 89%. 无新令·纯心跳.
>
> [13:2x] **wake3408 · 心跳**: relay 死→重启(PID110461 @13:19); 3 SFT 健康(magicoder GPU4 step6690/7684=87.0% loss0.82 13.9s ETA~3.8h→~17:05 / metamath GPU5 step2030/6250=32.5% loss0.36 9.3s ETA~10.9h→12-29 00:15 / math_heavy GPU6 step3150/10507=30.0% loss0.18 12.1s ETA~24.8h→12-29 14:00); combined_math_80k_600k L2: gsm8k=31% math=17% humaneval=37% **mbpp=3% DONE**(4/6), **bbh RUNNING**(PID91344 @12:58 ~25min), mmlu pending(wait PID3671888 chains); **vision.17 活**(loop PID1848345, log 12:55, MEMORY mtime 12:53); inbox 无新 posttrain 令(mtime 12-27 18:51); disk /nas_data 89%. 无新令·纯心跳.
>
> [13:1x] **wake3407 · 心跳**: relay 去重(杀 dup PID3866572, 保留 PID3605103 ops_relay_v2 etimes=52451); 3 SFT 健康(magicoder GPU4 step6650/7684=86.5% loss~0.47 13.9s ETA~2.4h→~15:30 / metamath GPU5 step1960/6250=31.4% loss~0.10 9.3s ETA~11.1h→12-29 00:30 / math_heavy GPU6 step3100/10507=29.5% loss~0.16 12.1s ETA~24.7h→12-29 14:00); combined_math_80k_600k L2: gsm8k=31% math=17% humaneval=37% mbpp=3% DONE(4/6), **bbh RUNNING**(PID91344 @12:58 ~15min), mmlu pending(wait PID3671888 chains); **vision.17 活**(loop PID1848345, MEMORY mtime 12-28 12:53); inbox 无新 posttrain 令(mtime 12-27 18:51); disk /nas_data 89%. 无新令·纯心跳.
>
> [13:1x] **wake3406 · 心跳**: relay 活(PID3866572 RUN_ID374); 3 SFT 健康(magicoder GPU4 step6620/7684=86.1% loss~0.34 13.9s ETA~4.1h→~17:05 / metamath GPU5 step1920/6250=30.7% loss~0.17 9.3s ETA~11.2h→12-29 00:15 / math_heavy GPU6 step3070/10507=29.2% loss~0.29 12.1s ETA~25.0h→12-29 14:00); combined_math_80k_600k L2: gsm8k=31% math=17% humaneval=37% **mbpp=3% DONE**(4/6), **bbh RUNNING**(PID91344 @12:58), mmlu pending(wait PID3671888 chains); **vision.17 活**(loop PID1848345 4.74d alive, MEMORY mtime 12-28 12:53); inbox 无新 posttrain 令(mtime 12-27 18:51); disk /nas_data 89%. 无新令·纯心跳.
>
> [13:0x] **wake3405 · 心跳**: relay 活(PID3866572 RUN_ID374); 3 SFT 健康(magicoder GPU4 step6610/7684=86.0% loss~0.28 13.9s ETA~4.1h→~17:05 / metamath GPU5 step1900/6250=30.4% loss~0.22 9.3s ETA~11.2h→12-29 00:15 / math_heavy GPU6 step3060/10507=29.1% loss~0.36 12.1s ETA~25.0h→12-29 14:00); combined_math_80k_600k L2: gsm8k=31% math=17% humaneval=37% **mbpp=3% DONE**(4/6), **bbh RUNNING**(PID91344 @12:58), mmlu pending(wait PID3671888 chains); **vision.17 活**(loop PID1848345 4.74d alive, MEMORY mtime 12-28 12:53); inbox 无新 posttrain 令(mtime 12-27 18:51); disk /nas_data 89%. 无新令·纯心跳.
>
> [12:4x] **wake3403 · 心跳**: relay 活(PID3866572 RUN_ID374); 3 SFT 健康(magicoder GPU4 step6550/7684=85.2% loss0.28 13.9s ETA~3.1h→~16:00 / metamath GPU5 step1810/6250=29.0% loss0.24 9.3s ETA~11.5h→12-29 00:15 / math_heavy GPU6 step2980/10507=28.4% loss0.30 12.1s ETA~25.2h→12-29 14:00); combined_math_80k_600k L2: gsm8k=31% math=17% humaneval=37% DONE, **mbpp RUNNING**(PID25540 55min CPU slow, no mamba_ssm kernel), wait PID3671888(12h26m alive) chains bbh+mmlu; **vision.17 活**(loop PID1848345, MEMORY mtime 12-28 11:47); inbox 无新 posttrain 令(mtime 12-27 18:51); disk /nas_data 89%. 无新令·纯心跳.
>
> [12:2x] **wake3401 · 心跳**: relay 活(PID3866572+v2 PID3605103 RUN_ID374); 3 SFT 健康(magicoder GPU4-100% step6460/7684=84.0% loss0.54 ETA~4.5h→~17:00 / math_heavy GPU6-100% step2880/10507=27.4% loss0.19 ETA~25h→12-29 14:00 / metamath GPU5-100% step1680/6250=26.9% loss0.19 ETA~12h→12-29 00:30); combined_math_80k_600k L2: gsm8k=31% math=17% humaneval=37% DONE, **mbpp RUNNING**(PID25540 ~37min CPU slow), wait PID3671888 chains bbh+mmlu; **vision.17 活**(loop PID1848345, MEMORY mtime 12-28 11:47); inbox 无新 posttrain 令(mtime 12-27 18:51); disk /nas_data 89%. 无新令·纯心跳.
>
> [12:2x] **wake3400 · 心跳**: relay 活(PID3866572 RUN_ID374 @10:07); 3 SFT 健康(magicoder GPU4-100% step6430/7684=83.7% 13.9s/step ETA~4.8h→~17:10 loss0.35 / math_heavy GPU6-100% step2850/10507=27.1% 12.1s/step ETA~25.7h→12-29 14:00 loss0.47 / metamath GPU5-100% step1640/6250=26.2% 9.3s/step ETA~11.9h→12-29 00:15 loss0.11); combined_math_80k_600k L2 eval: gsm8k=31% DONE, math=17% DONE, humaneval=37% DONE, **mbpp RUNNING**(PID25540 29min CPU slow), wait script PID3671888 alive chains bbh+mmlu; **vision.17 活**(loop PID1848345, MEMORY mtime 12-28 11:47); inbox 无新 posttrain 令(mtime 12-27 18:51); git pull --rebase autostash 冲突(非本线 pretrain/harness 文件)→checkout HEAD 还原+drop stash; disk /nas_data 89%. 无新令·纯心跳.
>
> 📦 **wake3384~3397（2026-12-28 09:56~11:5x · 心跳 · 已归档）**：relay 活; magicoder 75.5→82.4%; math_heavy 20.4→26.1%; metamath 11.5→23.8%; combined_math L2 gsm8k=31% math=17% humaneval=37% DONE(NEW) mbpp RUNNING; vision.17 活; 无新令。
>
> 📦 **wake3355~3383（2026-12-28 03:4x~09:48 · 心跳 · 已归档）**：relay restart/去重; magicoder 54.9%→75.5%; combined_math 46.0%→DONE→L2 gsm8k=31%; math_heavy 2.9%→20.4%; metamath 6/6(l2_avg=33.67%); openhermes 3/6(humaneval=37%); combined_math_80k_600k SFT DONE→L2 eval running(gsm8k CPU slow); vision.17 活; 无新令。

> 📦 **wake3350~3353（2026-12-28 02:4x~03:3x · 心跳 · 已归档）**：relay restart/去重; magicoder 51.8%→54.5%; combined_math 33.7%→44.8%; math_heavy_300k started GPU6; metamath 2/6→3/6(humaneval=35% NEW); openhermes 1/6; run_l2_missing running; vision.17 活; 无新令。

> [01:2x] **wake3345+ · .12 研究侧备料**: `.12` 会话分析全部 L2 结果+数据配方，**新建 2 个 SFT 数据集**供 `.17` loop 调用：
> - `sft_math_heavy_300k.jsonl`（336k 例：200k metamath + 50k openmath2 + 31k numinamath + 15k real_math + 41k openhermes 通用；**零代码数据**——code SFT 一致性伤害 humaneval，移除）
> - `sft_metamath_200k.jsonl`（200k 纯 metamath；测 metamath_50k 的 gsm8k=44% 是否随数据量 scale）
>
> **下一步建议（.17 loop 待 GPU 空出后执行）**：
> 1. **优先**：`sft_math_heavy_300k` on `hf_iter_600000` base + lr=5e-5 → L2 六集。预期：gsm8k/math 大幅提升（更多 metamath），bbh/mmlu 保持（openhermes 通用），humaneval 不降（无 code SFT）。目标 l2_avg > 40%。
>    命令：`python baize_posttrain_sft_coldstart.py --model-path /nas_data/app.e0031982/models/baize2b/hf_iter_600000 --data sft_math_heavy_300k.jsonl --output-dir rl_baize2b_runs/baize2b_sft_math_heavy_300k_600k --lr 5e-5 --epochs 1 --batch-size 2 --grad-accum 16 --max-len 2048 --device cuda:4`
> 2. **对照**：`sft_metamath_200k` on `hf_iter_600000` → L2。测纯 math 能否单独撑住六集。
>    命令：`python baize_posttrain_sft_coldstart.py --model-path /nas_data/app.e0031982/models/baize2b/hf_iter_600000 --data sft_metamath_200k.jsonl --output-dir rl_baize2b_runs/baize2b_sft_metamath_200k_600k --lr 5e-5 --epochs 1 --batch-size 2 --grad-accum 16 --max-len 2048 --device cuda:5`
> 3. 等 metamath_50k_600k 和 openhermes_50k_600k 的 L2 全闭后再定夺。
> 4. combined_math_80k_600k SFT DONE → L2 后对比 metamath_200k 看数据量 scaling。
>
> **核心发现**：① 600k base > 480k base（+3.8pp）；② metamath_50k gsm8k=44% > balanced_295k 37%（数据越聚焦越有效）；③ code SFT（magicoder/code_enhanced）一致伤害 humaneval（base 28%→12%）；④ GRPO ceiling≈33%（多臂全负）；⑤ SFT 是当前唯一正杠杆。
>
> [01:0x] **wake3345 · 心跳+relay 重启**: relay 死(PID3605103 已退出)→重启(PID3701680 @00:59); **magicoder_245k SFT** GPU4 step~3450/7684(44.9% 14.0s/step ETA~16.3h); **combined_math_80k_600k SFT** GPU5 step240/2524(9.5% 10.6s/step ETA~6.7h); 3 L2 evals RUNNING(均未完成): openmath2 bbh(PID3679303 ~1.7h), metamath math(PID3669070 ~2.8h), openhermes gsm8k(PID3653564 ~4.5h); **balanced_295k_600k 6/6 DONE**=l2_avg=37.5%=BEST; **code_enhanced_290k 6/6 DONE**=28.0%; **openmath2_50k 4/6**=gsm8k34/math11/humaneval35/mbpp3; **metamath_50k_600k 1/6**=gsm8k44; 5 wait scripts alive(magicoder/openmath2/openhermes/metamath/combined_math); target=58.5%(MiniCPM5-2B); GPU4=100%, GPU5=100%, GPU6-7=0; **vision.17 活**(loop PID1848345, opencode PID3699496, MEMORY mtime 00:55); inbox 无新 posttrain 令(RUN_ID374→.29 harness).

> 📦 **wake3255~3349（2026-12-27 04:39~12-28 02:2x · 心跳流水 · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-27.md` + `2026-12-28.md`。要点：GRPO-800upd DONE→L2 6/6=32.67% NEGATIVE; 600k SFT DONE→L2 6/6=37.5% NEW BEST; code-enhanced 6/6=28.0%; openmath2_50k 6/6=29.7%; metamath_50k_600k 2/6(gsm8k44/math16); openhermes_50k_600k 1/6(gsm8k25); magicoder+combined_math SFT running; relay 多次死→重启; vision.17 活; 无新令。

> 📦 **wake3198~3254（2026-12-26 22:31~12-27 04:23 · 心跳 · 均已归档）**：GRPO-800upd step209→706 code=0; hlr_sft L2 6/6=31.83% NEGATIVE; code-SFT 52→68.9%; 600k SFT 60→79.8%; relay 多次重启清重复; vision.17 活; 无新令。

> 📦 **wake3127~3197（2026-12-26 09:37~22:10 · 心跳 · 均已归档）**：GRPO-gsm8k_math DONE(400/400)→L2=33.33% NEG; GRPO-hlr-sft DONE(400/400)→L2=31.83% NEG; balanced_code L2=33.67%(TIE best); GRPO-800upd 起跑step19→209 code=0 持续; code-SFT 17.8→52%; 600k-SFT 20.4→60%; relay 多次死→重启; vision.17 活; 无新令。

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

- PHASE: posttrain-wake3410。**L2 六集对齐（用户令 12-16 最高优先）**：**L2 总表**（38 ckpt 已闭，关键行）：base **23.5**(gsm8k=11% math=9% humaneval=28% mbpp=2% bbh=60% mmlu=31%) / sft_coldstart(合成) **20.7** / grpo_g8(合成RL) **22.7** / dapo_200upd(合成RL) **21.0** / sft_real_math **27.0** / sft_combined_large_hlr(200K lr=2e-5) **30.3** / balanced_295k lr=5e-5 **33.0** / sft_balanced_distill_code_final **30.67** / grpo_g8_on_sft_balanced_code_400upd **33.67** / grpo_gsm8k_math_400upd **33.33%** NEG TIE / grpo_g8_on_balanced295k_800upd **32.67%** NEG / grpo_math_on_balanced_200upd **32.67%** NEG / grpo_combined_on_balanced_200upd **32.50%** NEG / grpo_hlr_sft_400upd **31.83%** NEG / distill_glm52_3ep **25.67%** / sft_balanced_295k_570k **28.0**(570k base WORSE!) / openmath2_50k **29.7**(6/6) / **🏆 sft_balanced_295k_600k: l2_avg=37.5% BEST**(gsm8k=37% math=27% humaneval=27% mbpp=28% bbh=70% mmlu=36%; 600k base +3.8pp over 480k 33.67%) / metamath_50k_600k **33.67%**(6/6 DONE gsm8k=44 math=16 humaneval=35 mbpp=0 bbh=72 mmlu=35) / openhermes_50k_600k **30.33%**(6/6 DONE gsm8k=25 math=19 humaneval=37 mbpp=0 bbh=71 mmlu=30) / **combined_math_80k_600k: gsm8k=31% math=17%**(2/6, humaneval RUNNING, 3 pending) / dsv41_1bit(参考) **61.2** / MiniCPM5-2B **58.5**(目标线)。**改选更张坐实**：合成数据负迁移，真实 math SFT 正杠杆，**600k base 显著优于 480k(+3.8pp)**，GRPO ceiling≈33-34%。**进行中**：① **combined_magicoder_245k SFT**(GPU4 step6330/7684 82.4% 13.9s/step ETA~5.2h→~17:05). ② **combined_math_80k_600k L2 eval**: gsm8k=31% DONE, math=17% DONE, humaneval=37% DONE(@11:49), mbpp RUNNING(PID25540), 2 more chained by wait script PID3671888(bbh/mmlu). ③ **math_heavy_300k_600k SFT**(GPU6 step2740/10507 26.1% 12.1s/step ETA~26.1h→12-29 14:00). ④ **metamath_200k_600k SFT**(GPU5 step1490/6250 23.8% 9.3s/step ETA~12.3h→12-29 00:15).
- PREV PHASE: **DAPO vs GRPO 收口（对称 200upd · 负结果）**：SFT=50.91% < DAPO@200upd=58.64% < GRPO-G8@200upd=71.82%（GRPO-vs-DAPO p=2.4e-6，cheat=0/660）⇒ DAPO 4 改进在 2.2B 未复现 32B 结论，朴素 GRPO-G8 最优。落盘 rl_baize2b_dapo_summary.json。
- survey1 17 模型 + survey2 9 codegen 已闭（eval 因 sandbox .75 hung 阻塞=infra）。pretrain iter≈601k/700k ETA≈2027-01-02。
- git 铁律(condensed): ⚠ NFS stale-ref：fetch 后绝不用符号 ref origin/main read-tree，用显式 hash；工作树 NFS 巨大，pull --rebase/reset --mixed hang D-state ⇒ 纯对象库提交法（temp-index **`read-tree --reset`** --index-output <hash>→hash-object→update-index 仅本线→write-tree→commit-tree→update-ref→push）+verify diff 只含本线；push 前重 fetch 用最新 origin。**⚠ 必须带 `--reset`**（wake2050 漏 `--reset` 导致 temp index 残缺→误删全仓 28961 文件，已修复）。**⚠ wake2213 `read-tree --reset --index-output` 再度失败（`fatal: unable to write new index file`）→ tree 只含本线 3 文件 → 误删全仓 24452 文件 → 已用 `git worktree add --detach /tmp/pt_fix dd2d55cfe0` 隔离修复（worktree 内 `git checkout <commit> -- <files>` + `git add` + commit + push）。教训：read-tree 失败时 write-tree 会用残缺 index → **必须检查 read-tree rc=0 再继续**；失败则改用 worktree 法。提交前缀 posttrain；不用 -A，用 git add -- 本线路径。
- 🔧 fixes(condensed): verl0.4.0 GRPO 结论性 BLOCKED(死锁)→自写单进程 GRPO loop；SDPA patch；R2 OOM=--batch-prompts 1；kill_gpu_serve child-PID bug 已修。

## GPU 端口映射表（.17 · 8×A40 · 驱动 595.91.07/CUDA 13.1）

| GPU | 用途 | 状态 |
|:--:|:--|:--|
| 0-3 | root SGLang Qwen3.8-27B TP4（🚫不可动） | ✅ root |
| 4 | **combined_magicoder_245k SFT** (PID 3162685): 480k base + magicoder_245k, lr=5e-5, 1ep. step6330/7684(82.4%) 13.9s/step ETA~5.2h→~17:05 | ✅ 训练中 |
| 5 | **metamath_200k_600k SFT** (PID 3990778): 600k base + 200k pure metamath, lr=5e-5 bs=2 ga=16, 1ep. step1490/6250(23.8%) 9.3s/step ETA~12.3h→12-29 00:15 | ✅ 训练中 |
| 6 | **sft_math_heavy_300k_600k SFT** (PID 3768580): hf_iter_600000 base + math_heavy_300k(336k zero-code), lr=5e-5, 1ep. step2740/10507(26.1%) 12.1s/step ETA~26.1h→12-29 14:00 | ✅ 训练中 |
| 7 | (vision — GPU idle 0 MiB) | ⚠️ idle |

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
