# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

> [20:33] **wake3747 · 心跳**: relay(PID2404094,5h12m)/loop(PID1883074)活。**focused_150k_final L2 GPU6**: 5/6 DONE(gsm8k=35%+math=23%+humaneval=38%+mbpp=0%+bbh=73%), **mmlu RUNNING**(PID2607687 7min in, model loading, GPU6 0% util)。**metamath_394k SFT**(GPU5 PID1845471 step~7000/12311=57% ckpt@7000@19:33 9.3s/step ETA~09:15 12-31)。**balanced_295k_650k SFT**(GPU4 PID2508678 step~550/9247=6% ckpt@500@19:51 12.5s/step ETA~02:00 Jan2)。wait_gpu6(PID2530242)/wait_focused_then_650k(PID2200386)活。vision.17 活(GPU7 PID2323962 MLLM stage1.5 w/650k LLM)。inbox 无 posttrain 新令(RUN_ID374→.29 harness)。git 0/0。**下轮**: focused mmlu完成(6/6)→等metamath_394k SFT done(~09:15 12-31)→metamath_394k final L2 on GPU6; 650k SFT ~02:00 Jan2。650k用户令执行中(balanced_295k_650k SFT on GPU4 + vision已切650k)。
> [20:27] **wake3746 · 心跳**: relay(PID2404094,5h05m)/loop(PID1883074)活。**focused_150k_final L2 GPU6**: gsm8k=35%+math=23%+humaneval=38%+mbpp=0%+**bbh=73% DONE**(results.json 20:26) → **mmlu RUNNING**(PID2607687 started 20:26, model loading)。**metamath_394k SFT**(GPU5 PID1845471 step~7000/12311=57% ckpt@7000@19:33 9.3s/step ETA~09:15 12-31)。**balanced_295k_650k SFT**(GPU4 PID2508678 step~500/9247=5.4% ckpt@500@19:51 12.5s/step ETA~02:00 Jan2)。wait_gpu6(PID2530242: focused mmlu→等metamath SFT done→metamath_394k final L2)/wait_focused_then_650k(PID2200386)活。vision.17 活(GPU7 PID2323962 MLLM stage1.5 w/650k LLM)。inbox 无 posttrain 新令(RUN_ID374→.29 harness)。**下轮**: focused mmlu完成(6/6)→等metamath_394k SFT done(~09:15 12-31)→metamath_394k final L2 on GPU6; 650k SFT ~02:00 Jan2。650k用户令执行中(balanced_295k_650k SFT on GPU4 + vision已切650k)。
> [20:22] **wake3745 · 心跳**: relay(PID2404094,5h)/loop(PID1883074)活。**focused_150k_final L2 GPU6**: gsm8k=35%+math=23%+humaneval=38%+mbpp=0% DONE, **bbh RUNNING**(PID2598180 ~9min in, model loaded generating), mmlu待跑。**metamath_394k SFT**(GPU5 PID1845471 step7310/12311=59.4% loss=0.05~0.23 9.3s/step ckpt@7000@19:33 ETA~09:15 12-31)。**balanced_295k_650k SFT**(GPU4 PID2508678 step640/9247=6.9% loss=0.3~1.0 12.6s/step ckpt@500@19:51 ETA~02:00 Jan1)。wait_gpu6(PID2530242: focused bbh→mmlu→等metamath SFT done→metamath_394k final L2)/wait_focused_then_650k(PID2200386)活。vision.17 活(GPU7 PID2581937 MLLM stage1.5 w/650k LLM)。inbox 无 posttrain 新令。git pull --rebase --autostash clean。**下轮**: focused bbh→mmlu完成(6/6)→等metamath_394k SFT done(~09:15 12-31)→metamath_394k final L2 on GPU6; 650k SFT ~02:00 Jan1。650k用户令执行中(balanced_295k_650k SFT on GPU4 + vision已切650k)。
> [20:15] **wake3744 · 心跳**: relay(PID2404094,4h52m)/loop(PID1883074)活。**focused_150k_final L2 GPU6**: gsm8k=35%+math=23%+humaneval=38%+**mbpp=0% DONE**, **bbh RUNNING**(PID2598180 started 20:12), mmlu待跑。**metamath_394k SFT**(GPU5 PID1845471 step~7150/12311=58.1% ckpt@7000@19:33 9.3s/step ETA~09:15 12-31)。**balanced_295k_650k SFT**(GPU4 PID2508678 step~570/9247=6.2% ckpt@500@19:51 12.5s/step ETA~02:00 Jan1)。wait_gpu6(PID2530242: focused bbh→mmlu→等metamath SFT done→metamath_394k final L2)/wait_focused_then_650k(PID2200386)活。vision.17 活(GPU7 PID2323962 MLLM stage1.5 w/650k LLM)。inbox 无 posttrain 新令(RUN_ID374→.29 harness)。git pull --rebase --autostash冲突(别线文件in stash@{0}, 本线文件clean)。**下轮**: focused bbh→mmlu完成(6/6)→等metamath_394k SFT done(~09:15 12-31)→metamath_394k final L2 on GPU6; 650k SFT ~02:00 Jan1。650k用户令执行中(balanced_295k_650k SFT on GPU4 + vision已切650k)。
> [19:48] **wake3742 · 心跳**: relay(PID2404094)/loop(PID1883074)活。**focused_150k_final L2 GPU6**: gsm8k=35% DONE, math=23% DONE, humaneval RUNNING(PID2572359 model loaded 19:36, generating)。**metamath_394k SFT**(GPU5 PID1845471 step7090/12311=57.6% loss=0.41 9.3s/step ckpt@7000 saved 19:33 ETA~09:10 12-31)。**balanced_295k_650k SFT**(GPU4 PID2508678 step480/9247=5.2% loss=0.22 12.5s/step ckpt@500 imminent ETA~02:15 Jan1)。wait_gpu6(PID2530242)/wait_focused_then_650k(PID2200386)活。vision.17 活(GPU7 PID2323962 MLLM stage1.5 **已用650k LLM** `--llm_path hf_iter_650000`, MEMORY mtime 19:39)。inbox 无 posttrain 新令(RUN_ID374给.29 harness)。git 0/0。**下轮**: focused humaneval完成→mbpp→bbh→mmlu(全6集)→等metamath_394k SFT done(~09:10 12-31)→metamath_394k final L2 on GPU6; 650k SFT ~02:15 Jan1。650k用户令执行中(balanced_295k_650k SFT on GPU4 + vision已切650k)。
> [19:41] **wake3741 · 心跳**: relay(PID2404094)/loop(PID1883074)活。**focused_150k_final L2 GPU6**: gsm8k=35% DONE, math=23% DONE, humaneval RUNNING(PID2572359 model loaded 19:36, ~10min eval)。**metamath_394k SFT**(GPU5 PID1845471 ckpt@7000 saved 19:33, step~7050/12311=57.3% 9.3s/step ETA~09:18 12-31)。**balanced_295k_650k SFT**(GPU4 PID2508678 step~500/9247=5.4% 12.5s/step, ckpt@500 saving, ETA~02:00 Jan2)。wait_gpu6(PID2530242)/wait_focused_then_650k(PID2200386)活。vision.17 活(GPU7 PID2323962 MLLM stage1.5 **已用650k LLM** `--llm_path hf_iter_650000`)。inbox 无 posttrain 新令(RUN_ID374给.29 harness)。git 0/0。**下轮**: focused humaneval完成→mbpp→bbh→mmlu(全6集)→等metamath_394k SFT done(~09:18 12-31)→metamath_394k final L2 on GPU6; 650k SFT ~02:00 Jan2。650k用户令执行中(balanced_295k_650k SFT on GPU4 + vision已切650k)。
> [19:33] **wake3740 · 心跳**: relay(PID2404094)/loop(PID1883074)活。**focused_150k_final L2 GPU6**: gsm8k=35% DONE, math=23% DONE, humaneval RUNNING(PID2572359 5min model loading)。**杀CPU竞争evals**(PID2550728 math+2574860 humaneval+wait_l2_v4.sh PID1867676,与GPU6 pipeline同outdir竞争,已kill)。**metamath_394k SFT**(GPU5 PID1845471 step6990/12311=56.8% loss=0.26 9.3s/step ETA~09:15 12-31, ckpt@6500 saved)。**balanced_295k_650k SFT**(GPU4 PID2508678 step410/9247=4.4% loss=0.26 12.5s/step ETA~02:00 Jan2)。wait_gpu6(PID2530242)/wait_focused_then_650k(PID2200386)活。vision.17 活(GPU7)。inbox 无 posttrain 新令(RUN_ID374给.29 harness)。**下轮**: focused humaneval完成→mbpp→bbh→mmlu(全6集)→等metamath_394k SFT done(~09:15 12-31)→metamath_394k final L2 on GPU6; 650k SFT ~02:00 Jan2。
> [19:26] **wake3739 · 心跳**: relay(PID2404094)/loop(PID1883074)活。**focused_150k_final L2 GPU6 math RUNNING**(PID2561066 12min in, gsm8k DONE=35%)。**metamath_394k SFT**(GPU5 PID1845471 step6950/12311=56.4% loss=0.107 9.3s/step ETA~09:15 12-31, ckpt@6500 saved)。**balanced_295k_650k SFT**(GPU4 PID2508678 step380/9247=4.1% loss=0.355 12.5s/step ETA~02:00 Jan2)。3 wait scripts活(2530242/1867676/2200386)。vision.17 活(GPU7 PID2323962 MLLM stage1.5)。inbox 无 posttrain 新令(RUN_ID374给harness/.29)。**下轮**: focused_150k_final math完成→humaneval→mbpp→bbh→mmlu(全6集)→等metamath_394k SFT done(~09:15 12-31)→metamath_394k final L2 on GPU6; 650k SFT ~02:00 Jan2。
> [19:14] **wake3737 · 心跳**: relay/loop活; focused_150k_final gsm8k DONE=35%, math RUNNING GPU6; metamath_394k step6850/55.6% ETA~09:15 12-31; balanced_650k step310/3.4% ETA~02:00 Jan2; 3 wait scripts活; vision活; 无新令。
> [19:0x] **wake3735 · 心跳+metamath_step6000 6/6闭**: relay(PID2404094)/loop(PID1883074)活。**metamath_step6000 L2 6/6 DONE**=avg **32.5%**(gsm8k=47/math=23/humaneval=28/mbpp=2/bbh=61/mmlu=34)✅。**focused_150k_final L2 GPU6 gsm8k RUNNING**(PID2548487 via wait_gpu6 script PID2530242, 3min model loading, gpu6脚本内部设CUDA_VISIBLE_DEVICES=6✅)。杀CPU版gsm8k(PID2509665,与GPU6版同outdir竞争)。**metamath_394k SFT**(GPU5 PID1845471 step6760/12311=55% 9.3s/step ETA~09:15 12-31)。**balanced_295k_650k SFT**(GPU4 PID2508678 step240/9247=2.6% 12.5s/step ETA~02:15 Jan1)。wait_gpu6_focused_metamath(PID2530242,将跑focused全6集→等metamath_394k SFT done→跑metamath_394k final L2)/wait_focused_then_650k(PID2200386)/wait_l2_v4(PID1867676)活✅。vision.17 活(GPU7 MLLM stage1.5)。inbox 无 posttrain 新令(RUN_ID374给harness/.29)。git 0/0。**下轮**: focused_150k_final 6/6完成→等metamath_394k SFT done(~09:15 12-31)→GPU5 free+metamath_394k final L2 on GPU6; 650k SFT 进行中(~02:15 Jan1)。
> 📦 wake3733(18:27): relay/loop活; metamath@6560=53%; 650k SFT step~100; metamath_step6000 3/6 mbpp RUNNING; focused CPU gsm8k RUNNING; vision 活; 无新令。
> 📦 wake3732(18:16): relay/loop活; 650k SFT step~70; metamath_394k step~6120=50%; metamath_step6000 L2 3/6(gsm8k47/math23/humaneval28) mbpp RUNNING; focused L2 CPU gsm8k RUNNING; vision 活; 无新令。
> 📦 wake3730(17:45): focused DONE@17:55; 650k SFT started@17:56; metamath_step6000 gsm8k=47%+math=23% DONE humaneval RUNNING; vision 活; 无新令。
> 📦 wake3729(17:4x): relay/loop活; focused@4610/metamath@6260; metamath_step6000 L2 gsm8k=47% DONE NEW BEST, math RUNNING; vision.17 活; 无新令。
> 📦 wake3728(17:3x): relay/loop活; focused@4560/metamath@6180; metamath_step6000 L2 gsm8k RUNNING; relay/loop/vision 活; 无新令。
> 📦 wake3727(17:2x): relay/loop活; focused@4510/metamath@6120; base 650k 6/6 DONE=20.33%; metamath_step2000 6/6 DONE=28.5%; metamath_step6000 L2 STARTED GPU6 gsm8k generating; relay/loop/vision 活; 无新令。
> 📦 wake3726(17:1x): relay/loop活; focused@4310/metamath@5860; base 650k 6/6 DONE=20.33%; metamath_step2000 3/6(gsm8k35/math10/mbpp2)→6/6 DONE=28.5%(he24/bbh68/mmlu32 补完); relay/loop/vision 活; 无新令。
> 📦 wake3725(16:52): relay/loop活; focused@4310/metamath@5860; base 650k 5/6(mmlu RUNNING→6/6 DONE=20.33%); metamath_step2000 3/6(gsm8k35/math10/mbpp2); relay/loop/vision 活; 无新令。
> 📦 wake3721(15:5x): relay/loop活; focused@4000/metamath@5500; base 600k 6/6 DONE=22.17%; base 650k 5/6(mmlu RUNNING); metamath_step2000 gsm8k=35 math RUNNING; relay/loop/vision 活; 无新令。
> 📦 wake3720(15:3x): relay 去重/loop活; focused@4000/metamath@5440; base 600k 6/6 DONE avg=22.17%; base 650k 4/6(bbh RUNNING); metamath_step2000 gsm8k=35 math RUNNING; relay/loop/vision 活; 无新令。
> 📦 wake3718(15:1x): focused@3910/metamath@5310; base 600k bbh CPU rerun 1h11m RUNNING; base 650k 3/6 DONE(gsm8k=12/math=4/humaneval=24) mbpp RUNNING; metamath_step2000 math eval started; relay/loop/vision 活; 无新令。
> 📦 wake3717(15:0x): focused@3850/metamath@5240; base 650k gsm8k=12.0%+math=4.0% DONE humaneval RUNNING; base 600k bbh CPU rerun 3h17m; metamath_step2000 math eval started; relay/loop/vision 活; 无新令。
> 📦 wake3716(15:0x): focused@3830/metamath@5210; base 650k gsm8k=12.0%+math=4.0% DONE humaneval RUNNING; base 600k bbh CPU rerun 55min; metamath_step2000 gsm8k eval RUNNING; relay/loop/vision 活; 无新令。
> 📦 wake3715(14:5x): focused@3790/metamath@5150; base 600k bbh CPU rerun 45min; base 650k gsm8k=12.0% DONE math RUNNING; relay/loop/vision 活; 无新令。
> 📦 wake3714(14:3x): focused@3740/metamath@5090; base 600k 5/6 DONE(bbh CPU rerun); base 650k gsm8k=12.0% DONE math RUNNING GPU6; relay/loop/vision 活; 无新令。
> 📦 wake3713(15:0x): focused@3500/metamath@5000; base 600k 5/6 DONE avg=15.2%(bbh CPU rerun); base 650k gsm8k RUNNING GPU6; relay/loop/vision 活; 无新令。
> 📦 wake3712(14:2x): focused@3500/metamath@4760; base 600k 5/6 DONE avg=15.2%(bbh CPU rerun); base 650k gsm8k STARTED GPU6; relay/loop/vision 活; 无新令。
> 📦 wake3710(13:55): focused@3500/metamath@4760; base 600k 3/6(gsm8k14/math1/humaneval30) mbpp RUNNING; focused@1500 L2 6/6=30.17% COMPLETE; vision 活; 无新令。
> 📦 wake3708(13:42): focused@3450/metamath@4690; base 600k humaneval=30% DONE mbpp RUNNING; focused@1500 bbh=0.67 DONE mmlu RUNNING; vision 活; 无新令。
> 📦 wake3707(13:33): relay 去重(kill 副本 2316480); focused@3410/metamath@4650; base 600k gsm8k=14%+math=1% DONE humaneval RUNNING; bbh focused_step1500 RUNNING; vision 活; 无新令。
> 📦 wake3703~3704(12:55~13:0x): 650k 确认落盘; focused@3000→3330/metamath@4000→4540; focused@1500 L2 4/6(gsm8k=0.29/math=0.21/humaneval=0.33/mbpp=0.01); base 600k gsm8k=14.0% DONE math RUNNING; relay/loop/vision 活; 无新令; git 0/0。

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

- PHASE: posttrain-wake3739。**L2 六集对齐（用户令 12-16 最高优先）**：**L2 总表**（52 ckpt 已评，关键行）：base(480k) **23.5** / **base(600k) 22.17** / **base(650k) 20.33** / sft_coldstart(合成) **20.7** / grpo_g8(合成RL) **22.7** / dapo_200upd(合成RL) **21.0** / sft_real_math **27.0** / sft_combined_large_hlr **30.3** / balanced_295k lr=5e-5 **33.0** / grpo_g8_on_sft_balanced_code_400upd **33.67** / grpo_gsm8k_math_400upd **33.33%** NEG / grpo_g8_on_balanced295k_800upd **32.67%** NEG / distill_glm52_3ep **25.67%** / sft_balanced_295k_570k **28.0**(570k WORSE!) / openmath2_50k **29.7** / **🏆 sft_balanced_295k_600k: 37.5% BEST** / metamath_50k_600k **33.67%** / openhermes_50k_600k **30.33%** / combined_math_80k_600k **33.0%** / magicoder_245k **29.17%** / math_heavy_300k_600k **32.67%**(6/6) / **🥈 metamath_200k_oh_600k: 35.33%**(6/6) / metamath_200k_600k **30.17%** / metamath_394k_step2000 **28.5%**(6/6) / metamath_394k_step6000: **6/6 DONE avg=32.5%** gsm8k=**47%**(NEW BEST 单集!) math=**23%** humaneval=**28%** mbpp=**2%** bbh=**61%** mmlu=**34%** / focused_150k_step1500 **30.2%**(6/6) / **focused_150k final: gsm8k=35%+math=23%+humaneval=38%+mbpp=0%+bbh=73% DONE, mmlu RUNNING GPU6** / dsv41_1bit(参考) **61.2** / MiniCPM5-2B **58.5**(目标线)。**metamath_394k scaling 坐实**：step2000 gsm8k=35/math=10 → step6000 gsm8k=**47**/math=**23**/bbh=61（更多 metamath 步数 = 更好，推翻"200k<50k 反效果"——是 step 不够而非数据量反效果；step6000 partial avg≈32.2% > step2000 28.5%）。**650k balanced_295k SFT running**(GPU4 step310/9247=3.4% ETA~02:00 Jan2, 用户令 650k vs 600k 对比)。**metamath_394k SFT running**(GPU5 step6850/12311=55.6% ETA~09:15 12-31)。**改选更张坐实**：合成数据负迁移，真实 math SFT 正杠杆，600k base > 480k(+3.8pp)，650k base < 600k(-1.84pp)，GRPO ceiling≈33-34%，metamath_394k 正向 scaling(step2000→6000: gsm8k 35→47, math 10→23)。
- PREV PHASE: **DAPO vs GRPO 收口（对称 200upd · 负结果）**：SFT=50.91% < DAPO@200upd=58.64% < GRPO-G8@200upd=71.82%（GRPO-vs-DAPO p=2.4e-6，cheat=0/660）⇒ DAPO 4 改进在 2.2B 未复现 32B 结论，朴素 GRPO-G8 最优。落盘 rl_baize2b_dapo_summary.json。
- survey1 17 模型 + survey2 9 codegen 已闭（eval 因 sandbox .75 hung 阻塞=infra）。pretrain iter≈654k/700k ETA≈2027-01-02。650k ckpt 已落盘 NFS 可用。
- git 铁律(condensed): ⚠ NFS stale-ref：fetch 后绝不用符号 ref origin/main read-tree，用显式 hash；工作树 NFS 巨大，pull --rebase/reset --mixed hang D-state ⇒ 纯对象库提交法（temp-index **`read-tree --reset`** --index-output <hash>→hash-object→update-index 仅本线→write-tree→commit-tree→update-ref→push）+verify diff 只含本线；push 前重 fetch 用最新 origin。**⚠ 必须带 `--reset`**（wake2050 漏 `--reset` 导致 temp index 残缺→误删全仓 28961 文件，已修复）。**⚠ wake2213 `read-tree --reset --index-output` 再度失败（`fatal: unable to write new index file`）→ tree 只含本线 3 文件 → 误删全仓 24452 文件 → 已用 `git worktree add --detach /tmp/pt_fix dd2d55cfe0` 隔离修复（worktree 内 `git checkout <commit> -- <files>` + `git add` + commit + push）。教训：read-tree 失败时 write-tree 会用残缺 index → **必须检查 read-tree rc=0 再继续**；失败则改用 worktree 法。提交前缀 posttrain；不用 -A，用 git add -- 本线路径。
- 🔧 fixes(condensed): verl0.4.0 GRPO 结论性 BLOCKED(死锁)→自写单进程 GRPO loop；SDPA patch；R2 OOM=--batch-prompts 1；kill_gpu_serve child-PID bug 已修。

## GPU 端口映射表（.17 · 8×A40 · 驱动 595.91.07/CUDA 13.1）

| GPU | 用途 | 状态 |
|:--:|:--|:--|
| 0-3 | root SGLang Qwen3.8-27B TP4（🚫不可动） | ✅ root |
| 4 | **balanced_295k_650k SFT** (PID 2508678): 650k base + 295k balanced, lr=5e-5 bs=2 ga=16, 1ep, --save-freq 500. step380/9247=4.1% 12.5s/step started 17:56 ETA~02:00 Jan2. **用户令 650k vs 600k 对比** | ✅ running |
| 5 | **metamath_394k_600k SFT** (PID 1845471): 600k base + 394k full metamath, lr=5e-5 bs=2 ga=16, 1ep, --save-freq 500. step6950/12311=56.4% ckpt@6500 saved 9.3s/step ETA~09:15 12-31 | ✅ running |
| 6 | **focused_150k_final L2 GPU6**: 5/6 DONE(gsm8k=35/math=23/humaneval=38/mbpp=0/bbh=73), **mmlu RUNNING**(PID2607687). wait_gpu6(PID2530242) 跑完全6集→等metamath_394k SFT done→跑metamath_394k final L2 | ✅ eval |
| 7 | vision MLLM stage1.5 训练(PID2323962, 32G, w/650k LLM, step35750/59000=60.6% ETA~21:45) | ✅ vision |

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
