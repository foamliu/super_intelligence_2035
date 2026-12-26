# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

> [18:52] **wake3187 · 心跳 · GRPO-hlr-sft step344/400 · gsm8k_math L2 humaneval DONE=27%→mbpp RUNNING · balanced_code L2 6/6闭=33.67%(TIE best) · code-SFT 42.7% · 600k SFT 49.4% · relay 活 · 无新令**：① **GRPO-on-hlr-SFT** GPU4 PID 2088592 step344/400 reward=0.44 math=0.44 code=0.0(persistent) ~43s/step ETA~19:57 cheat=0 ckpt300 saved。② **grpo_balanced_code_400upd L2 6/6 DONE** l2_avg=33.67%(TIE best)。③ **GRPO-gsm8k_math_400upd L2** gsm8k=40%DONE math=21%DONE humaneval=27%DONE(NEW) mbpp RUNNING(PID 2337443) 2/6 pending(bbh/mmlu)。④ **code-enhanced-290k SFT** GPU5 PID 1441247 step3870/9062(42.7%) loss=0.27-0.83 14.8s/step ETA~Dec27 17:00。⑤ **600k SFT** GPU6 PID 1442451 step4570/9247(49.4%) loss=0.13-0.82 12.5s/step ETA~Dec27 11:30。⑥ relay 活(PID 1969246, RUN_ID=372), ops inbox 无新令。⑦ GPU: 0-3 root idle, 4=GRPO(80%), 5=code-SFT(100%), 6=600k-SFT(100%), 7=vision(0%)。⑧ **L2总表**: best=33.67%(balanced_code TIE), base=23.5%, 目标58.5%。⑨ gsm8k_math arm 3/6 done avg=29.3%(partial)。**下一步**: 等mbpp完→起bbh/mmlu; 等GRPO-hlr-sft完(~19:57)→起L2 eval; SFT两臂Dec27完→起L2 eval。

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

> [08:20] **wake2840 · 心跳 · 三 SFT 健康(combined 23.8%/code 6.6%/570k 14.5%) · distill_glm52_3ep L2 4/6 done 2/6 running(gsm8k+math ~2.6h) · relay 3990509 活 · vision.17 活 · 无新令 · git 0/0**：① distill_glm52_3ep L2 gsm8k(PID 2899142)+math(PID 2899143) 仍 running ~2.6h wall 99%CPU mamba ref impl slow 应近完成。4/6 DONE: mmlu=28.0%, bbh=59.0%, humaneval=34.0%, mbpp=5.0%。② GPU4 balanced_distill_combined step2300/9667(23.8%) loss~0.25-0.71 14.3s/step ETA~29h。③ GPU5 code-SFT step650/9800(6.6%) loss~0.33-0.61 14.3s/step ETA~36h。④ GPU6 570k SFT(restart2) step1340/9247(14.5%) loss~0.37-0.40 14.3s/step ETA~31h。⑤ 4 watcher 活(2740797/2740933/2741364/2743356)。⑥ relay PID 3990509 活(RUN_ID=368 已执行); ops inbox 无新令。⑦ GPU0-3 root idle, GPU4/5/6 100%, GPU7 idle。**下一步**: 等 gsm8k+math 完→出 3ep l2_avg；三 SFT 继续跑→完各自 L2 eval。
> 📦 **wake2838（2026-12-24 08:03 · 心跳 · 已归档）**：三 SFT 健康; distill_glm52_3ep L2 4/6 done 2/6 running; combined 23.1%; code-SFT 5.9%; 570k 13.8%; 4 watcher 活; relay 健康; 无新令。
> 📦 **wake2837（2026-12-24 07:51 · 心跳 · 已归档）**：三 SFT 健康; distill_glm52_3ep L2 2/6 done 4/6 running; combined 22.5%; code-SFT 5.4%; 570k 13.3%; 4 watcher 活; relay 健康; 无新令。
> 📦 **wake2835（2026-12-24 07:29 · 心跳 · 已归档）**：三 SFT 健康; distill_glm52_3ep L2 1/6 done(mmlu=28%) 5/6 running; combined 21.5%; code-SFT 4.5%; 570k 12.2%; 4 watcher 活; relay 健康; 无新令。
> 📦 **wake2829–2834（2026-12-24 07:00~07:26 · 心跳 · 已归档）**：三 SFT 健康; distill_glm52_3ep L2 1/6 done(mmlu=28%) 5/6 running; combined 20.3→21.5%; code-SFT 3.2→4.5%; 570k 10.9→12.2%; 4 watcher 活; relay 健康; 无新令。
> 📦 **wake2825–2828（2026-12-24 06:07~06:55 · 心跳 · 已归档）**：三 SFT 健康; distill_glm52_3ep L2 1/6 done 5/6 running; combined 18→20%; code-SFT 2.4→3.1%; 570k 8.5→10.8%; 4 watcher 活; relay 健康; 无新令。
> 📦 **wake2823（2026-12-24 05:53 · 心跳 · 已归档）**：distill_glm52_3ep DONE→L2 running(~10min); code-SFT step20; combined 17.3%; 570k 7.8%; 4 watcher 活; relay 健康; vision.17 活着; 无新令。
> 📦 **wake2822（2026-12-24 05:50 · 心跳 · 已归档）**：distill_glm52_3ep DONE→L2 running; code-SFT started; combined 17.2%; 570k 7.7%; 4 watcher 活; relay 健康; 无新令。
> 📦 **wake2821（2026-12-24 05:45 · 心跳 · 已归档）**：distill_glm52_3ep DONE→L2 running; code-SFT started; combined 17.1%; 570k 7.5%; 4 watcher 活; relay 健康; 无新令。
> 📦 **wake2819（2026-12-24 05:29 · 心跳 · 已归档）**：三 SFT 健康; distill_glm52_3ep 95.2%; combined 16.5%; 570k 6.8%; 4 watcher 活; relay 健康; 无新令。
> 📦 **wake2818（2026-12-24 05:1x · 心跳 · 已归档）**：三 SFT 健康; distill_glm52_3ep 92%→95%; combined 16%; 570k 6.4%; 4 watcher 活; relay 健康; 无新令。
> 📦 **wake2793–2817（2026-12-24 03:1x~05:1x · 心跳 · 已归档）**：三 SFT 健康; distill_glm52 L2 6/6 全闭 l2_avg=26.67%(低于 best 33.0%); 杀重复 relay; 无新令。
> 📦 **wake2788（2026-12-24 02:49 · 心跳 · 已归档）**：三 SFT 健康; distill_glm52 L2 4/6 DONE(+humaneval=0.25+mbpp=0.03); relay 报健康(实际将死); 无新令。
> 📦 **wake2787（2026-12-24 02:42 · 心跳 · 已归档）**：三 SFT 健康; distill_glm52 L2 2/6 DONE(mmlu=0.33,bbh=0.62) 4/6 CPU running; relay 健康; 无新令。
> 📦 **wake2771–2784（2026-12-24 01:05~02:27 · 已归档）**：code distill DONE(427 verified)+combined dataset READY(313K)；distill_glm52 L2 mmlu=0.33+bbh=0.62 DONE(2/6); 3ep SFT GPU5 step20→430；570k step2180→2700；combined step330→850；relay 健康；code-SFT watcher 已起；wake2776 worktree 隔离提交；wake2777 stash 误回滚→手动修复；wake2778~2784 心跳无新令。
> 📦 **wake2764–2768（2026-12-24 00:02~00:30 · 心跳 · 已归档）**：三 SFT 并行启动；distill_glm52 推进至 DONE；relay 健康；git 0/0。
> 📦 **wake2704–2752（2026-12-23 17:39~22:47 · 心跳流水 · 均已归档）**：ck22 92.9→DONE→L2 6并跑→6/6闭=30.33%(2ep≈1ep); 蒸馏 24→99.5%; 570k 8.7→18.8%; hlr4 6/6闭=28.5%(lr7e-5平台); relay 健康 RUN_ID 368; git rebase 残留→merge 修复。
>
> 📦 **wake2668（2026-12-23 11:42 · ck24 新 BEST 33.0% · 已归档）**：ck22 78.5%/ck23 80.2%; ck24 balanced_295k 6/6 全闭 l2_avg=33.0% NEW BEST; infra down; relay push FAILED; git 0/0。
>
> 📦 **wake2666（2026-12-23 11:12 · 心跳 · 已归档）**：ck22 77.4%/ck23 77.9%; ck24 BBH=70% DONE; gsm8k+math running; infra down; relay 健康; git 0/0。
>
> 📦 **wake2583–2665（2026-12-22 23:06 ~ 12-23 11:03 · 心跳流水 · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-23.md`。要点：ck22 48.5→77.4%/ck23 17.5→76.8%/ck24 19.0→97.6%→DONE→L2 eval 起; ck24 BBH=70% DONE; magicoder 6/6闭(26.33%)/hlr3 6/6闭(28.33%); relay 健康; infra down 持续; git 多次 behind→0。
>
> 🔬 **GLM-5.2 云蒸馏→SFT（DONE distill · SFT RUNNING GPU5 · PID 2191843）**：用 **GLM-5.2 cloud**（强模型 L2≈61%，非 MiniCPM5-2B）对 GSM8K train(7473)+MATH train(7500) 生成 CoT 解答→格式化为 SFT 数据→decontaminate→SFT BaiZe-2B。**理由**：当前 best=33.0%，gap=25.5pp；从同级 2B 蒸馏无意义，须用更强 teacher（用户令 RUN_ID 368 确认此路线）。**蒸馏 DONE**：`distill_cloud_strong.py` 产出 `sft_distill_glm52.jsonl`（13446 samples，22:51 完成）。**SFT RUNNING**：PID 2191843，GPU5，step20/420 loss~0.5 14s/step ETA~98min，完后 watcher 自动 L2 eval。pipeline `wait_distill_then_sft_l2.sh`。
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

- PHASE: posttrain-wake3184。**L2 六集对齐（用户令 12-16 最高优先）**：**L2 总表**（33+ ckpt 已闭，关键行）：base **23.5**(gsm8k=11% math=9% humaneval=28% mbpp=2% bbh=60% mmlu=31%) / sft_coldstart(合成) **20.7** / grpo_g8(合成RL) **22.7** / dapo_200upd(合成RL) **21.0** / sft_real_math **27.0** / sft_combined_large_hlr(200K lr=2e-5) **30.3** / ck24 balanced_295k lr=5e-5 **33.0** / sft_balanced_distill_code_final **30.67** / **🏆 grpo_g8_on_sft_200upd(balanced_code_400upd): l2_avg=33.67% BEST** / grpo_math_on_balanced_200upd **32.67%** NEGATIVE / grpo_combined_on_balanced_200upd **32.50%** NEGATIVE / distill_glm52_3ep **25.67%** / dsv41_1bit(参考) **61.2** / MiniCPM5-2B **58.5**(目标线)。**改选更张坐实**：合成数据负迁移，真实 math SFT 正杠杆(+3-7pp)，GRPO-on-SFT 略有提升(33.0→33.67%)。**进行中**：① **GRPO-hlr-sft step313/400**(GPU4 PID 2088592, code=0 persistent, math reward 0-0.94, ETA~19:31)→watcher自动L2。② **grpo_gsm8k_math_400upd L2**: gsm8k=40% math=21% DONE humaneval RUNNING 3/6 pending, watcher活。③ **code-enhanced-290k SFT**(GPU5 step3780/9062 41.7% ETA~Dec27 16:10)。④ **600k SFT**(GPU6 step4460/9247 48.2% ETA~Dec27 11:00)。
- PREV PHASE: **DAPO vs GRPO 收口（对称 200upd · 负结果）**：SFT=50.91% < DAPO@200upd=58.64% < GRPO-G8@200upd=71.82%（GRPO-vs-DAPO p=2.4e-6，cheat=0/660）⇒ DAPO 4 改进在 2.2B 未复现 32B 结论，朴素 GRPO-G8 最优。落盘 rl_baize2b_dapo_summary.json。
- survey1 17 模型 + survey2 9 codegen 已闭（eval 因 sandbox .75 hung 阻塞=infra）。pretrain iter≈601k/700k ETA≈2027-01-02。
- git 铁律(condensed): ⚠ NFS stale-ref：fetch 后绝不用符号 ref origin/main read-tree，用显式 hash；工作树 NFS 巨大，pull --rebase/reset --mixed hang D-state ⇒ 纯对象库提交法（temp-index **`read-tree --reset`** --index-output <hash>→hash-object→update-index 仅本线→write-tree→commit-tree→update-ref→push）+verify diff 只含本线；push 前重 fetch 用最新 origin。**⚠ 必须带 `--reset`**（wake2050 漏 `--reset` 导致 temp index 残缺→误删全仓 28961 文件，已修复）。**⚠ wake2213 `read-tree --reset --index-output` 再度失败（`fatal: unable to write new index file`）→ tree 只含本线 3 文件 → 误删全仓 24452 文件 → 已用 `git worktree add --detach /tmp/pt_fix dd2d55cfe0` 隔离修复（worktree 内 `git checkout <commit> -- <files>` + `git add` + commit + push）。教训：read-tree 失败时 write-tree 会用残缺 index → **必须检查 read-tree rc=0 再继续**；失败则改用 worktree 法。提交前缀 posttrain；不用 -A，用 git add -- 本线路径。
- 🔧 fixes(condensed): verl0.4.0 GRPO 结论性 BLOCKED(死锁)→自写单进程 GRPO loop；SDPA patch；R2 OOM=--batch-prompts 1；kill_gpu_serve child-PID bug 已修。

## GPU 端口映射表（.17 · 8×A40 · 驱动 595.91.07/CUDA 13.1）

| GPU | 用途 | 状态 |
|:--:|:--|:--|
| 0-3 | root SGLang Qwen3.8-27B TP4（🚫不可动） | ✅ root |
| 4 | **GRPO-hlr-sft** (PID 2088592): gsm8k_math_combined, G8, 400upd. step313/400 ~43s/step ETA~19:31 | ✅ 训练中 |
| 5 | **code-enhanced-290k SFT** (PID 1441247): sft_code_enhanced_290k.jsonl, 1ep lr=5e-5. step3780/9062(41.7%) ~14.8s/step ETA~Dec27 16:10 | ✅ 训练中 |
| 6 | **600k SFT** (PID 1442451): hf_iter_600000 + balanced_295k, lr=5e-5, 1epoch. step4460/9247(48.2%) ~12.5s/step ETA~Dec27 11:00 | ✅ 训练中 |
| 7 | vision MLLM 600k rice stage1 training (PID 2244034) | ✅ 训练中 |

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
