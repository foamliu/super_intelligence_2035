# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

> [02:05] **wake3833 · heartbeat · hlr7 step3000 6/6 DONE=32.7% · step4000 eval STARTED(2ep gsm8k running) · 2 SFT step4300 · relay up · no new orders**: loop PID3884662 活; relay v2 alive(PID4161081, last_run_id.17=384); GPU4 100%/GPU5 100%/GPU6 0%(gsm8k loading)/GPU7 96%(vision)。**hlr7 step3000 L2 6/6 DONE=32.7%**(gsm8k=34/math=23/he=17/mbpp=29/bbh=66/mmlu=27)。**2ep step3000 L2 6/6 DONE=33.3%**(gsm8k31/math23/he26/mbpp18/bbh69/mmlu33)。**step3000 完整对比**: 2ep(33.3%) > hlr7(32.7%), 2ep 更好 he(+9)/bbh(+3)/mmlu(+6), hlr7 更好 gsm8k(+3)/mbpp(+11), math 同(23)。**L2 趋势**: |step|2ep|hlr7| → 1500:31.3%/30.5% → 2000:30.5%/29.5% → 3000:33.3%/32.7%（两者 step3000 均回升但都仍低于 best balanced_295k_600k=37.5%）。**step4000 eval STARTED**: watcher PID156879 alive, 2ep gsm8k RUNNING(PID196917 @01:58 GPU6), 之后自动跑 2ep 5/6剩余→hlr7 6/6。**2 SFT healthy**: GPU4 2ep step4300/18494(23.2%) 12.6s/step ETA~Jan4 04:00; GPU5 hlr7 step4300/9247(46.5%) 12.6s/step ETA~Jan2 19:20。**inbox** RUN_ID384 TARGET:12(非.17), 无 posttrain 新令。**下轮**: 等 step4000 eval 推进; 等 hlr7 SFT done(~Jan2 19:20); 等 2ep SFT done(~Jan4); 等 700k。
> 📦 wake3832(02:10 · heartbeat · hlr7 step3000 5/6 mmlu RUNNING · 已归档): hlr7 step3000 5/6 mmlu RUNNING; 2ep step3000 6/6=33.3%; step4000 ckpts exist; watcher queued; 2 SFT step4250; relay up; no new orders。
> 📦 wake3831(02:00 · heartbeat · hlr7 step3000 4/6 bbh RUNNING · 2 SFT step4220 · 已归档): hlr7 step3000 gsm8k=34/math=23/he=17/mbpp=29, bbh RUNNING; 2ep step3000 6/6=33.3%; step4000 ckpts exist; watcher queued; 2 SFT step4220; relay up; no new orders。
> 📦 wake3830(01:50 · heartbeat · hlr7 step3000 3/6 mbpp RUNNING · 2 SFT step~4200 · 已归档): hlr7 step3000 gsm8k=34/math=23/he=17, mbpp RUNNING; 2ep step3000 6/6=33.3%; step4000 ckpts exist; watcher queued; 2 SFT step~4200; relay up; no new orders。
> 📦 wake3829(01:35 · heartbeat · hlr7 step3000 2/6 he RUNNING · 2 SFT step4160 · 已归档): hlr7 step3000 gsm8k=34/math=23/he RUNNING; 2ep step3000 6/6=33.3%; step4000 ckpts exist; watcher queued; 2 SFT step4160; relay up; no new orders。
> 📦 wake3824(00:50 · heartbeat · step3000 2ep 5/6 MMLU RUNNING · 2 SFT step3930/3950 · 已归档): step3000 2ep 5/6 MMLU RUNNING; 2 SFT step3930/3950; relay up; no new orders。
> 📦 wake3818(23:25 · hlr7 step2000 6/6 DONE=29.5% · step3000 L2 eval STARTED · 2 SFT healthy step3540/3560 · 已归档): hlr7 step2000 6/6=29.5%; step3000 eval STARTED PID50572; 2 SFT step3540/3560; relay up; no new orders。
> 📦 wake3817(23:20 · hlr7 step2000 5/6 mmlu RUNNING · 2ep step2000 6/6=30.5% · 已归档): 2 SFT healthy step3500; hlr7 5/6; step3000 watcher alive; relay up; no new orders。
> 📦 wake3805~3810(20:55~21:48 · 心跳 step2820→3030 · step2000 2ep gsm8k=26/math=22/humaneval=24 DONE mbpp RUNNING · 2 SFT healthy · 已归档): 2 SFT step2820→3030 healthy; step2000 2ep gsm8k/math/humaneval/mbpp DONE; bbh RUNNING; relay up; vision.17 活; no new orders。
> 📦 wake3804(20:49 · 心跳 step~2800 · step2000 eval gsm8k RUNNING · 2 SFT healthy · 已归档): 2 SFT step~2800 healthy; step2000 eval 2ep gsm8k generating; relay up; vision.17 活; no new orders。
> 📦 wake3802(20:3x · hlr7 step1500 6/6 DONE=30.5% · step2000 eval STARTED · 2 SFT step~2750 healthy · 已归档): 2 SFT step~2750 healthy; hlr7 step1500 6/6=30.5%; 2ep step1500 6/6=31.3%; step2000 eval STARTED; relay up; vision.17 活; no new orders。
> 📦 wake3796(19:16 · 心跳 step~2350 · 2ep step1500 L2 6/6 DONE=31.3% · hlr7 GSM8K started · 已归档): 2 SFT step~2350 healthy; 2ep step1500 6/6 DONE l2_avg=31.3%; hlr7 step1500 GSM8K STARTED; relay dedup'd; vision.17 活; no new orders。
> 📦 wake3791(17:06 · 心跳 step1720/1740 · 已归档): 2 SFT step1720/1740 healthy; load181; relay v2 up; vision.17 活; no new orders。
> 📦 wake3790(16:57 · 心跳 step1680/1700 · 已归档): 2 SFT step1680/1700 healthy; load188; relay v2 up; vision.17 活; no new orders。
> 📦 wake3789(16:5x · 心跳 step1650/1670 · 已归档): 2 SFT step1650/1670 healthy; load189; relay v2 up; vision.17 活; no new orders。
> 📦 wake3788(16:3x · 心跳 step1580/1590 · step1500 smoke BLOCKED · 已归档): 2 SFT step1580/1590 healthy; load183; step1500 ckpt 出; relay v2 up; vision.17 活; no new orders。
> 📦 wake3787(15:41 · 心跳 step1320/1330 · step1000 BLOCKED · 已归档): 2 SFT step1320/1330 healthy; load186; relay v2 up(inbox empty); vision.17 活; no new orders。
> 📦 wake3786(15:35 · 心跳 step1290/1310 · step1000 BLOCKED · 已归档): 2 SFT step1290/1310 healthy; load186; relay v2 up(inbox empty); vision.17 活; no new orders。
> 📦 wake3785(15:3x · step1200 · step500 smoke DONE · step1000 BLOCKED · 已归档): 2ep step500 GSM8K=19%(+5pp vs base 14%), hlr7=14%(=base); step1000 smoke BLOCKED load183。
> 📦 wake3784(15:1x · 心跳 step1170 · step500 GSM8K generating · 已归档): 2 SFT step1170 healthy; L2 GSM8K smoke generating; relay up; no new orders。
> 📦 wake3782(13:05 · 心跳 step570 · 已归档): 2 SFT step570 healthy; L2 GSM8K smoke generating; relay up; no new orders。
> 📦 wake3781(13:0x · L2 smoke 修复重跑 · 2 SFT step530 · 已归档): L2 smoke 修复 nice 语法 bug 后重跑；2 SFT step530 healthy。
> 📦 wake3780(12:50 · step500 ckpt · L2 smoke 起跑(瞬死) · 已归档): step500 ckpt 出；L2 smoke 因 nice 语法 bug 瞬死（本轮修复重跑）。
> 📦 wake3778(12:20 · 心跳 step380 · 已归档): 2 SFT healthy step380, relay up, no new orders。
> 📦 wake3777(12:16 · 心跳 step380 · 已归档): 2 SFT healthy step360, relay up, no new orders。
> 📦 wake3776(12:08 · 心跳 step330 · 已归档): 2 SFT healthy step330, relay up, no new orders。
> 📦 wake3775(12:05 · loop 死因查明+修复+重启 · 已归档): loop 12-31 00:06 死（LAST_PUSH 非数字→算术崩→set -u 退出）；fix commit 864e5579c4 已 push；旧 loop killed→新 loop PID3884662；relay v2 by vision；2 SFT started step300。
> 📦 wake3768~3771(10:20~11:25 · 3 L2 闭+relay 重启+心跳 · 已归档): metamath_394k final=32.5% NEG; balanced_650k final=31.8% NEG; step8000=33.3% plateau; GPU4/5 freed→2 SFT started; relay v2 by vision.
> 📦 wake3760~3767(22:40~00:05 · 心跳 · 已归档): step8000 L2 5/6→6/6(33.3%); relay 多次死→重启→去重; metamath SFT 66→71%→DONE(Dec31 09:11); balanced_650k SFT 13→18%→DONE(Jan1 02:28); 无新令。
> 📦 **wake3721~3766（2026-12-30 15:1x~23:55 · 心跳 · 已归档）**：base 600k 6/6=22.17%; base 650k 6/6=20.33%; metamath_step2000 6/6=28.5%; metamath_step6000 6/6=32.5%; metamath_step7000 6/6=33.5%; focused_150k_final 6/6=33.5%; step8000 L2 5/6→6/6; 2 SFT DONE; relay 多次死→重启→去重; loop/vision.17 活; 无新令。
> 📦 **wake3703~3727（2026-12-30 12:55~17:2x · 心跳 · 已归档）**：base 600k 6/6 DONE=22.17%; base 650k 6/6 DONE=20.33%; metamath_step2000 6/6 DONE=28.5%; metamath_step6000 6/6 DONE=32.5%; focused@1500 L2 6/6=30.17%; 2 SFT 推进(focused→4310/metamath→6120); relay 去重; loop/vision 活; 无新令。

> 📦 **wake3624~3702（2026-12-30 02:1x~12:45 · 心跳 · 已归档）**：2 SFT 健康(metamath step250→4410 / focused step190→3240); ckpt@500~@4000(metamath)+@500~@3000(focused) 落盘; L2 intermediate(focused@1500) 4/6 DONE(gsm8k=0.29/math=0.21/humaneval=0.33/mbpp=0.01, bbh+mmlu missing CPU eval died); 650k ckpt 用户令已读+确认落盘 NFS; wait_focused_then_650k_sft.sh 起(PID2200386); base 600k+650k CPU L2 eval 死→GPU6 重起(run_base_l2_gpu6.sh, mamba_ssm OK, 600k gsm8k generating); relay 活; loop/vision.17 活; 无新令。
>
> 📦 **wake3624~3692（2026-12-30 02:1x~11:15 · 心跳 · 已归档）**：2 SFT 健康(metamath step250→3820 / focused step190→2810); ckpt@500~@3500(metamath)+@500~@2500(focused) 落盘; L2 intermediate(focused@1500) GSM8K=0.29+MATH=0.21 DONE→humaneval RUNNING; 650k ckpt 用户令已读+确认落盘; wait_focused_then_650k_sft.sh 起(PID2200386); relay 活; loop/vision.17 活; 无新令。
>
> 📦 **wake3571~3623（2026-12-29 17:2x~12-30 02:1x · 心跳流水 · 均已归档）**：relay 多次死→重启→去重; metamath_394k 53.2%→78.5%(后 HUNG→01:23重启); focused_150k 10.2%→58.9%(后 HUNG→01:23重启); math_heavy 5/6→6/6 DONE(l2_avg=32.67%); metamath_200k_oh L2 6/6 DONE=35.33%(2nd best); aggregate_l2.py bug 修+symlink; l2_summary bug 修(metamath_200k_oh 27.25→35.33; minicpm5_2b_ref 3374.9→58.5); wait_l2_v3 死→v4 重建; 无新令。
>
> 📦 **wake3473~3570（2026-12-29 02:4x~17:12 · 心跳流水 · 均已归档）**：relay 多次死→重启→去重; math_heavy SFT DONE(14:10)→L2 GSM8K=32%; metamath_200k_oh SFT DONE(15:20)→L2 GSM8K RUNNING; metamath_394k 6.6%→53.2%; focused_150k started GPU4(10.2%); metamath_200k_600k L2 6/6 DONE(30.17% gsm8k=39<50k的44); magicoder L2 6/6 DONE(29.17%); combined_math_80k L2 6/6 DONE(33.0%); vision.17 活; 无新令。
>
> 📦 **wake3435~3472（2026-12-28 18:30~12-29 02:3x · 心跳 · 已归档）**：metamath_200k_600k SFT DONE(00:05)→L2 gsm8k=39%(低于50k的44%); 3 SFT 推进(magicoder DONE→L2 5/6 bbh=59%; math_heavy 44→67.8%; openhermes 31→42.6%; metamath_394k 3.7→6.6%); combined_math_80k L2 6/6 DONE(33.0% bbh=78%); relay 活/去重; vision.17 活; 无新令。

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

- PHASE: posttrain-wake3832。**L2 六集对齐（用户令 12-16 最高优先）**：**L2 总表**（57+ ckpt 已评，关键行）：base(480k) **23.5** / **base(600k) 22.17** / **base(650k) 20.33** / sft_coldstart(合成) **20.7** / grpo_g8(合成RL) **22.7** / dapo_200upd(合成RL) **21.0** / sft_real_math **27.0** / sft_combined_large_hlr **30.3** / balanced_295k lr=5e-5 **33.0** / grpo_g8_on_sft_balanced_code_400upd **33.67** / grpo_gsm8k_math_400upd **33.33%** NEG / grpo_g8_on_balanced295k_800upd **32.67%** NEG / distill_glm52_3ep **25.67%** / sft_balanced_295k_570k **28.0**(570k WORSE!) / openmath2_50k **29.7** / **🏆 sft_balanced_295k_600k: 37.5% BEST** / metamath_50k_600k **33.67%** / openhermes_50k_600k **30.33%** / combined_math_80k_600k **33.0%** / magicoder_245k **29.17%** / math_heavy_300k_600k **32.67%**(6/6) / **🥈 metamath_200k_oh_600k: 35.33%**(6/6) / metamath_200k_600k **30.17%** / metamath_394k_step2000 **28.5%** / metamath_394k_step6000 **32.5%** / metamath_394k_step7000 **33.5%** / metamath_394k_step8000 **33.3%**(6/6) / **metamath_394k final: 32.5%**(6/6 — NEGATIVE, plateaued/overfitted) / focused_150k_step1500 **30.2%** / focused_150k final **33.5%** / **balanced_295k_650k final: 31.8%**(6/6 — NEGATIVE, 650k<600k by -5.7pp) / **balanced_295k_600k_2ep step3000: 33.3%**(6/6 gsm8k31/math23/he26/mbpp18/bbh69/mmlu33 — improving 31.3→30.5→33.3) / **balanced_295k_600k_2ep step2000: 30.5%**(6/6) / **balanced_295k_600k_2ep step1500: 31.3%**(6/6) / **balanced_295k_600k_hlr7 step2000: 29.5%**(6/6) / **balanced_295k_600k_hlr7 step1500: 30.5%**(6/6) / **balanced_295k_600k_hlr7 step3000: 5/6 done**(gsm8k34/math23/he17/mbpp29/bbh66, mmlu RUNNING — partial avg=33.8%) / dsv41_1bit(参考) **61.2** / MiniCPM5-2B **58.5**(目标线)。**2ep scaling improving**: step1500=31.3→step2000=30.5→step3000=33.3(gsm8k 24→26→31, math 18→22→23)。**hlr7 scaling**: step1500=30.5→step2000=29.5→step3000 gsm8k=34%(>2ep 31%, 5/6 RUNNING)。**metamath_394k scaling confirmed plateaued**: step7000=33.5→step8000=33.3→final=32.5(decreasing)。**650k base worse than 600k for SFT**: balanced_650k=31.8 vs balanced_600k=37.5(-5.7pp)。**2 SFT running**: GPU4 2ep(lr5e-5 2epoch) step2350/18494 ETA~2.2d; GPU5 hlr7(lr7e-5 1epoch) step2360/9247 ETA~24h。**改选更张坐实**：合成数据负迁移，真实 math SFT 正杠杆，600k base > 480k(+3.8pp) > 650k(-5.7pp vs 600k)，GRPO ceiling≈33-34%。
- PREV PHASE: **DAPO vs GRPO 收口（对称 200upd · 负结果）**：SFT=50.91% < DAPO@200upd=58.64% < GRPO-G8@200upd=71.82%（GRPO-vs-DAPO p=2.4e-6，cheat=0/660）⇒ DAPO 4 改进在 2.2B 未复现 32B 结论，朴素 GRPO-G8 最优。落盘 rl_baize2b_dapo_summary.json。
- survey1 17 模型 + survey2 9 codegen 已闭（eval 因 sandbox .75 hung 阻塞=infra）。pretrain iter≈654k/700k ETA≈2027-01-02。650k ckpt 已落盘 NFS，balanced_650k SFT 已测(31.8% < 600k 37.5% = 负结果)。
- git 铁律(condensed): ⚠ NFS stale-ref：fetch 后绝不用符号 ref origin/main read-tree，用显式 hash；工作树 NFS 巨大，pull --rebase/reset --mixed hang D-state ⇒ 纯对象库提交法（temp-index **`read-tree --reset`** --index-output <hash>→hash-object→update-index 仅本线→write-tree→commit-tree→update-ref→push）+verify diff 只含本线；push 前重 fetch 用最新 origin。**⚠ 必须带 `--reset`**（wake2050 漏 `--reset` 导致 temp index 残缺→误删全仓 28961 文件，已修复）。**⚠ wake2213 `read-tree --reset --index-output` 再度失败（`fatal: unable to write new index file`）→ tree 只含本线 3 文件 → 误删全仓 24452 文件 → 已用 `git worktree add --detach /tmp/pt_fix dd2d55cfe0` 隔离修复（worktree 内 `git checkout <commit> -- <files>` + `git add` + commit + push）。教训：read-tree 失败时 write-tree 会用残缺 index → **必须检查 read-tree rc=0 再继续**；失败则改用 worktree 法。提交前缀 posttrain；不用 -A，用 git add -- 本线路径。
- 🔧 fixes(condensed): verl0.4.0 GRPO 结论性 BLOCKED(死锁)→自写单进程 GRPO loop；SDPA patch；R2 OOM=--batch-prompts 1；kill_gpu_serve child-PID bug 已修。

## GPU 端口映射表（.17 · 8×A40 · 驱动 595.91.07/CUDA 13.1）

| GPU | 用途 | 状态 |
|:--:|:--|:--|
| 0-3 | root SGLang Qwen3.8-27B TP4（🚫不可动） | ✅ root |
| 4 | **balanced_295k_600k_2ep SFT**(PID3840135, lr=5e-5, 2ep, step4250/18494) | ✅ busy |
| 5 | **balanced_295k_600k_hlr7 SFT**(PID3840136, lr=7e-5, 1ep, step4250/9247) | ✅ busy |
| 6 | **hlr7 step3000 mmlu eval**(PID193166 RUNNING); step4000 watcher PID156879 queued | ✅ busy |
| 7 | vision (95%) | ✅ vision |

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
