# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

> [14:53] **wake3554 · 心跳**: relay 110461 活(1d01h). math_heavy L2 GSM8K eval RUNNING(PID 1439143, 39min, 无 results.json yet, CPU-only). GPU4 `metamath_200k_oh` step7650/7812(98.0%, loss~0.30) ETA~27min→~15:19; GPU5 `metamath_394k` step5600/12311(45.5%, loss~0.17) ETA~17h→12-30~08:00; GPU6 idle(math_heavy SFT DONE 14:10). 3 wait scripts 活(593346/745880/3840749). vision.17 活(opencode PID1461753, loop PID1848345, MEMORY_VISION mtime 13:35). best=balanced_295k_600k=37.5%/target=58.5%. inbox 无新 posttrain 令(last=374→.29 harness). git rebase-apply 残留已清理+pull OK. **下轮计划**: 等 math_heavy GSM8K 完成→继续 5 集; 等 metamath_200k_oh SFT 完成→L2.
>
> 📦 **wake3553（2026-12-29 14:43 · 心跳 · 已归档）**: relay 活(误判死→重启→去重). math_heavy L2 GSM8K RUNNING. metamath_200k_oh 97.2%. metamath_394k 45.0%. 3 wait scripts 活. vision.17 活. 无新令。
>
> 📦 **wake3551（2026-12-29 14:29 · 心跳 · 已归档）**: relay 活. math_heavy L2 GSM8K RUNNING. metamath_200k_oh 96.1%. metamath_394k 44.3%. 3 wait scripts 活. vision.17 活. 无新令。
>
> 📦 **wake3550（2026-12-29 14:20 · 心跳 · 已归档）**: relay 活. math_heavy SFT DONE→L2 gsm8k RUNNING. 杀重复 eval. metamath_200k_oh 95.3%. metamath_394k 43.6%. vision.17 活. 无新令。
>
> 📦 **wake3548（2026-12-29 14:02 · 心跳 · 已归档）**: relay 去重. 3 SFT 健康. wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3547（2026-12-29 13:50 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3546（2026-12-29 13:35 · 心跳 · 已归档）**: relay 死→重启. 3 SFT 健康. wait_3sft_then_l2_v2 重启. vision.17 活. inbox 无新令。
>
> 📦 **wake3544（2026-12-29 13:24 · 心跳 · 已归档）**: relay 活. 3 SFT 健康(math_heavy 97.8%/metamath_200k_oh 91.1%/metamath_394k 40.7%). wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3541（2026-12-29 13:0x · 心跳 · 已归档）**: relay 活. 3 SFT 健康. wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3540（2026-12-29 12:53 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3539（2026-12-29 13:00 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3538（2026-12-29 12:45 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3537（2026-12-29 12:30 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3535（2026-12-29 12:14 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3534（2026-12-29 12:04 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3531（2026-12-29 11:43 · 心跳 · 已归档）**: relay 去重. 3 SFT 健康. 3 wait scripts 活(旧). vision.17 活. inbox 无新令。
>
> 📦 **wake3530（2026-12-29 11:34 · 心跳 · 已归档）**: relay 死→重启(dup). 3 SFT 健康. 3 wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3528（2026-12-29 11:18 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. 3 wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3527（2026-12-29 11:07 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. 3 wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3525（2026-12-29 10:40 · 心跳 · 已归档）**: relay 误判死→重启(1307102 已退出, 110461 一直活). 3 SFT 健康. 3 wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3524（2026-12-29 10:3x · 心跳 · 已归档）**: relay 活(PID110461). 3 SFT 健康. 3 wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3522（2026-12-29 10:2x · 心跳 · 已归档）**: relay 活. 3 SFT 健康. 3 wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3519（2026-12-29 09:52 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. 3 wait scripts 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3516（2026-12-29 09:27 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. vision.17 活. inbox 无新令。
>
> 📦 **wake3515（2026-12-29 09:22 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. vision.17 活. inbox 无新令。
>
> 📦 **wake3514（2026-12-29 09:16 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. vision.17 活. inbox 无新令。
>
> 📦 **wake3513（2026-12-29 09:00 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. vision.17 活. inbox 无新令。
>
> 📦 **wake3510（2026-12-29 08:50 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. vision.17 活. inbox 无新令。
>
> 📦 **wake3509（2026-12-29 08:35 · 心跳 · 已归档）**: relay 活. 3 SFT 健康. metamath_200k L2 6/6 DONE(30.17%). vision.17 活. inbox 无新令。
>
> 📦 **wake3508（2026-12-29 08:25 · 心跳 · 已归档）**: relay 去重. 3 SFT 健康. metamath_200k L2 6/6 DONE(30.17%). vision.17 活. inbox 无新令。
>
> 📦 **wake3507（2026-12-29 08:18 · 心跳 · 已归档）**: relay 死→重启(dup). 3 SFT 健康. metamath_200k L2 6/6 DONE(30.17%). vision.17 活. inbox 无新令。
>
> 📦 **wake3505（2026-12-29 07:57 · 心跳 · 已归档）**: relay 活. metamath_200k L2 6/6 DONE(30.17%). 3 SFT 健康. vision.17 活. inbox 无新令。
>
> 📦 **wake3502（2026-12-29 07:25 · 心跳 · 已归档）**: relay 活. metamath_200k L2 5/6 DONE, mmlu RUNNING. 3 SFT 健康. vision.17 活. inbox 无新令。
>
> 📦 **wake3499（2026-12-29 06:55 · 心跳 · 已归档）**: relay 死→重启. metamath_200k L2 4/6 DONE bbh RUNNING. 3 SFT 健康. vision.17 活. inbox 无新令。
>
> 📦 **wake3498（2026-12-29 06:42 · 心跳 · 已归档）**: relay 活. metamath_200k L2 4/6 DONE bbh RUNNING. 3 SFT 健康. vision.17 活. inbox 无新令。
>
> 📦 **wake3496（2026-12-29 06:25 · 心跳 · 已归档）**: relay 活. metamath_200k L2 4/6 DONE bbh RUNNING(dup procs). 3 SFT 健康. vision.17 活. inbox 无新令。
>
> 📦 **wake3495（2026-12-29 06:05 · 心跳 · 已归档）**: relay 去重. metamath_200k L2 3/6 DONE mbpp RUNNING. 3 SFT 健康. vision.17 活. inbox 无新令。
>
> 📦 **wake3493（2026-12-29 05:48 · 心跳 · 已归档）**: relay 去重(kill dup 991202, keep 110461). metamath_200k L2 3/6 DONE mbpp RUNNING. 3 SFT 健康. vision.17 活. inbox 无新令。
>
> 📦 **wake3490（2026-12-29 05:17 · 心跳 · 已归档）**: relay 活. metamath_200k L2 3/6 DONE mbpp RUNNING. 3 SFT 健康. vision.17 活. inbox 无新令。
>
> 📦 **wake3489（2026-12-29 05:11 · 心跳 · 已归档）**: relay 活. metamath_200k L2 3/6 DONE mbpp RUNNING. 3 SFT 健康. vision.17 活. inbox 无新令。
>
> 📦 **wake3483（2026-12-29 04:12 · 心跳 · 已归档）**: relay 去重(kill dup 918760, keep 110461). metamath_200k L2 gsm8k=39 DONE math=16 DONE humaneval RUNNING. 3 SFT 健康. watcher 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3481（2026-12-29 03:55 · 心跳 · 已归档）**: relay 活. metamath_200k L2 gsm8k=39 DONE math=16 DONE humaneval RUNNING. 3 SFT 健康. watcher 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3480（2026-12-29 03:50 · 心跳 · 已归档）**: relay 活. metamath_200k L2 gsm8k=39 DONE math=16 DONE humaneval RUNNING. 3 SFT 健康. watcher 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3479（2026-12-29 03:42 · 心跳 · 已归档）**: relay 死→重启(PID918760). metamath_200k L2 gsm8k=39 DONE math=16 DONE humaneval RUNNING. 3 SFT 健康. watcher 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3478（2026-12-29 03:26 · 心跳 · 已归档）**: relay 活(PID110461). metamath_200k L2 gsm8k=39 DONE math=16 DONE. humaneval RUNNING. 3 SFT 健康. watcher 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3477（2026-12-29 03:20 · 心跳 · 已归档）**: relay 活. metamath_200k L2 gsm8k=39 DONE MATH RUNNING. 3 SFT 健康. watcher 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3476（2026-12-29 03:16 · 心跳 · 已归档）**: relay 活. metamath_200k L2 gsm8k=39 DONE MATH RUNNING. 3 SFT 健康. 4 watcher 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3475（2026-12-29 03:09 · 心跳 · 已归档）**: relay 活(PID110461). metamath_200k L2 gsm8k=39 DONE MATH RUNNING. 3 SFT 健康. 4 watcher 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3474（2026-12-29 02:59 · 心跳 · 已归档）**: relay 去重(kill dup 854905, keep 110461). metamath_200k L2 gsm8k=39 DONE MATH RUNNING. 3 SFT 健康. 4 watcher 活. vision.17 活. inbox 无新令。
>
> 📦 **wake3473（2026-12-29 02:4x · 心跳 · 已归档）**: relay 活(PID854905). metamath_200k_600k L2: gsm8k=39% DONE, MATH RUNNING. 杀重复 MATH eval(PID856664 孤儿副本). 3 SFT 健康. 3 watcher 活. vision.17 活. inbox 无新令。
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

- PHASE: posttrain-wake3482。**L2 六集对齐（用户令 12-16 最高优先）**：**L2 总表**（43 ckpt 已闭，关键行）：base **23.5**(gsm8k=11% math=9% humaneval=28% mbpp=2% bbh=60% mmlu=31%) / sft_coldstart(合成) **20.7** / grpo_g8(合成RL) **22.7** / dapo_200upd(合成RL) **21.0** / sft_real_math **27.0** / sft_combined_large_hlr(200K lr=2e-5) **30.3** / balanced_295k lr=5e-5 **33.0** / sft_balanced_distill_code_final **30.67** / grpo_g8_on_sft_balanced_code_400upd **33.67** / grpo_gsm8k_math_400upd **33.33%** NEG TIE / grpo_g8_on_balanced295k_800upd **32.67%** NEG / grpo_math_on_balanced_200upd **32.67%** NEG / grpo_combined_on_balanced_200upd **32.50%** NEG / grpo_hlr_sft_400upd **31.83%** NEG / distill_glm52_3ep **25.67%** / sft_balanced_295k_570k **28.0**(570k base WORSE!) / openmath2_50k **29.7**(6/6) / **🏆 sft_balanced_295k_600k: l2_avg=37.5% BEST**(gsm8k=37% math=27% humaneval=27% mbpp=28% bbh=70% mmlu=36%; 600k base +3.8pp over 480k 33.67%) / metamath_50k_600k **33.67%**(6/6 gsm8k=44 math=16 humaneval=35 mbpp=0 bbh=72 mmlu=35) / openhermes_50k_600k **30.33%**(6/6 gsm8k=25 math=19 humaneval=37 mbpp=0 bbh=71 mmlu=30) / combined_math_80k_600k **33.0%**(6/6 gsm8k=31% math=17% humaneval=37% mbpp=3% bbh=78% mmlu=32%) / magicoder_245k **29.17%**(6/6 gsm8k=33% math=14% humaneval=17% mbpp=26% bbh=59% mmlu=26%; pure code SFT 伤 humaneval base28→17) / **metamath_200k_600k L2 6/6 DONE**(l2_avg=30.17%; gsm8k=39% < metamath_50k 44%⇒更多数据反降! math=16%=持平50k; humaneval=31% mbpp=3% bbh=63% mmlu=29%) / dsv41_1bit(参考) **61.2** / MiniCPM5-2B **58.5**(目标线)。**改选更张坐实**：合成数据负迁移，真实 math SFT 正杠杆，**600k base 显著优于 480k(+3.8pp)**，GRPO ceiling≈33-34%，**metamath scaling 反效果(50k→200k gsm8k 44→39%)**，**pure code SFT(magicoder_245k) l2_avg=29.17% 低于 balanced_295k 37.5%**。**进行中**：① metamath_200k_600k L2 6/6 DONE(l2_avg=30.17%). ② **metamath_394k_600k SFT**(GPU5 PID744405 step2780/12311=22.6% 9.1s/step ETA~24h→12-30~07:40). ③ **math_heavy_300k_600k SFT**(GPU6 step8600/10507=81.8% 12.1s/step ETA~6.4h→~14:05). ④ **metamath_200k_openhermes_50k_600k SFT**(GPU4 PID338548 step4960/7812=63.5% 10.1s/step ETA~8.0h→~15:17). ④ **metamath_200k_openhermes_50k_600k SFT**(GPU4 PID338548 step3820/7812=48.9% 10.1s/step ETA~11h→~15:10). ④ **metamath_200k_openhermes_50k_600k SFT**(GPU4 step3330/7812=42.6% 10.1s/step ETA~12.5h→~15:15).
- PREV PHASE: **DAPO vs GRPO 收口（对称 200upd · 负结果）**：SFT=50.91% < DAPO@200upd=58.64% < GRPO-G8@200upd=71.82%（GRPO-vs-DAPO p=2.4e-6，cheat=0/660）⇒ DAPO 4 改进在 2.2B 未复现 32B 结论，朴素 GRPO-G8 最优。落盘 rl_baize2b_dapo_summary.json。
- survey1 17 模型 + survey2 9 codegen 已闭（eval 因 sandbox .75 hung 阻塞=infra）。pretrain iter≈601k/700k ETA≈2027-01-02。
- git 铁律(condensed): ⚠ NFS stale-ref：fetch 后绝不用符号 ref origin/main read-tree，用显式 hash；工作树 NFS 巨大，pull --rebase/reset --mixed hang D-state ⇒ 纯对象库提交法（temp-index **`read-tree --reset`** --index-output <hash>→hash-object→update-index 仅本线→write-tree→commit-tree→update-ref→push）+verify diff 只含本线；push 前重 fetch 用最新 origin。**⚠ 必须带 `--reset`**（wake2050 漏 `--reset` 导致 temp index 残缺→误删全仓 28961 文件，已修复）。**⚠ wake2213 `read-tree --reset --index-output` 再度失败（`fatal: unable to write new index file`）→ tree 只含本线 3 文件 → 误删全仓 24452 文件 → 已用 `git worktree add --detach /tmp/pt_fix dd2d55cfe0` 隔离修复（worktree 内 `git checkout <commit> -- <files>` + `git add` + commit + push）。教训：read-tree 失败时 write-tree 会用残缺 index → **必须检查 read-tree rc=0 再继续**；失败则改用 worktree 法。提交前缀 posttrain；不用 -A，用 git add -- 本线路径。
- 🔧 fixes(condensed): verl0.4.0 GRPO 结论性 BLOCKED(死锁)→自写单进程 GRPO loop；SDPA patch；R2 OOM=--batch-prompts 1；kill_gpu_serve child-PID bug 已修。

## GPU 端口映射表（.17 · 8×A40 · 驱动 595.91.07/CUDA 13.1）

| GPU | 用途 | 状态 |
|:--:|:--|:--|
| 0-3 | root SGLang Qwen3.8-27B TP4（🚫不可动） | ✅ root |
| 4 | **metamath_200k_openhermes_50k_600k SFT** (PID 338548): 600k base + 250k(200k metamath+50k openhermes), lr=5e-5 bs=2 ga=16, 1ep. step7590/7812(97.2%) loss~0.30 10.1s/step ETA~37min→~15:19 | ✅ 训练中 |
| 5 | **metamath_394k_600k SFT** (PID 744405): 600k base + 394k full metamath, lr=5e-5 bs=2 ga=16, 1ep. step5540/12311(45.0%) loss~0.17 9.1s/step ETA~17h→12-30~07:50 | ✅ 训练中 |
| 6 | math_heavy_300k_600k SFT **DONE** (14:10) → L2 GSM8K eval RUNNING (PID 1439143, CPU-only) | ✅ eval 中 |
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
