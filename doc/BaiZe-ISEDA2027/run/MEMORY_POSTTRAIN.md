# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

> [01:3x] **wake3346 · 心跳+L2 eval 重启+relay 去重+git 修复**: relay 2副本→kill新(3701680)留旧(3605103 ops_relay_v2.sh); git rebase-apply 残留→rm -rf 修复; **magicoder_245k SFT** GPU4 step3650/7684(47.5% 14.0s/step ETA~15.6h); **combined_math_80k_600k SFT** GPU5 step410/2524(16.2% 10.7s/step ETA~6.3h); 3 SFT DONE(metamath_50k_600k/openhermes_50k_600k/openmath2_50k) 但 wait scripts 全死→L2 evals 部分失败(空 results dir); **重启 13 个 missing L2 evals**(metamath 5 + openhermes 6 + openmath2 2) via `l2_eval_20261216/run_l2_missing.sh` PID running; **balanced_295k_600k 6/6 DONE**=l2_avg=37.5%=BEST; **code_enhanced_290k 6/6 DONE**=28.0%; **openmath2_50k** 4/6(gsm8k34/math11/humaneval35/mbpp3 bbh+mmlu restarting); **metamath_50k_600k** 1/6(gsm8k44 math+humaneval+mbpp+bbh+mmlu restarting); **openhermes_50k_600k** 0/6(all restarting); target=58.5%(MiniCPM5-2B); GPU4=99% GPU5=100%; **vision.17 活**(loop PID1848345 4+天, MEMORY mtime 01:15); inbox 无新 posttrain 令(RUN_ID374→.29 harness).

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

> 📦 **wake3344（2026-12-28 00:4x · 心跳 · 已归档）**：relay 活(3605103); magicoder 44.6%; combined_math 4.8%; 3 L2 evals running; balanced_600k 6/6=37.5% BEST; code_enhanced 6/6=28.0%; openmath2 4/6; metamath 1/6; vision.17 活; 无新令。

> 📦 **wake3341（2026-12-27 23:5x · 心跳 · 已归档）**：relay 活(3605103); 2 SFT running(magicoder 41.5%/openhermes 99.9%~30s); metamath SFT DONE; 2 L2 evals running(metamath gsm8k/openmath2 mbpp); code_enhanced 6/6=28.0%; balanced_600k 6/6=37.5% BEST; openmath2 3/6; 4 wait scripts; vision.17 活; 无新令。

> 📦 **wake3340（2026-12-27 23:3x · 心跳 · 已归档）**：relay 活(3605103); 2 SFT running(magicoder 40%/openhermes 97.3% ETA~11min); metamath SFT DONE; 2 L2 evals running(metamath gsm8k/openmath2 mbpp); code_enhanced 6/6=28.0%; balanced_600k 6/6=37.5% BEST; openmath2 3/6; 4 wait scripts; vision.17 活; 无新令。

> 📦 **wake3338（2026-12-27 23:1x · 心跳 · 已归档）**：relay 活(3605103); 2 SFT running(magicoder 39.4%/openhermes 90.9%); metamath SFT 仍跑; 2 L2 evals running(metamath gsm8k/openmath2 mbpp); code_enhanced 6/6=28.0%; balanced_600k 6/6=37.5% BEST; openmath2 3/6; 5 wait scripts; vision.17 活; 无新令。

> 📦 **wake3334（2026-12-27 22:1x · 心跳 · 已归档）**：relay 活(1969246); 3 SFT running(magicoder 36.4%/openhermes 78.1%/metamath 84.5%); 2 L2 evals running(openmath2 humaneval/code_enhanced bbh); code_enhanced 4/6 done(gsm8k=31%/math=21%/humaneval=12%/mbpp=10%); openmath2 2/6 done(gsm8k=34%/math=11%); best L2=37.5%; vision.17 活; 无新令。

> 📦 **wake3333（2026-12-27 22:0x · 心跳 · 已归档）**：relay 活(1969246); 3 SFT running(magicoder 35.6%/openhermes 74.9%/metamath 79.4%); 2 L2 evals running(openmath2 humaneval/code_enhanced bbh); code_enhanced 4/6 done(gsm8k=31%/math=21%/humaneval=12%/mbpp=10%); openmath2 2/6 done(gsm8k=34%/math=11%); best L2=37.5%; vision.17 活; 无新令。

> 📦 **wake3332（2026-12-27 21:5x · 心跳 · 已归档）**：relay 活(1969246); 3 SFT running(magicoder 35.0%/openhermes 71.7%/metamath 74.3%); 2 L2 evals running(openmath2 humaneval NEW/code_enhanced mbpp); openmath2 gsm8k=34% math=11% DONE; code_enhanced 3/6 done(gsm8k=31%/math=21%/humaneval=12%); best L2=37.5%; vision.17 活; 无新令。

> 📦 **wake3330（2026-12-27 21:31 · 心跳+relay 重启 · 已归档）**：relay 死→重启(PID 3561892 ops_relay_v2.sh); 3 SFT running(magicoder 33.7%/openhermes 65.9%/metamath 65.3%); 2 L2 evals running; code_enhanced gsm8k=31% math=21% humaneval=12% DONE; openmath2 gsm8k=34% DONE; best L2=37.5%; vision.17 活; 无新令。

> 📦 **wake3326（2026-12-27 20:4x · 心跳 · 已归档）**：relay-17 活; 3 SFT running(magicoder 31.1%/openhermes 55.1%/metamath 47.4%); 2 L2 evals running; openmath2 gsm8k=34% DONE; best L2=37.5%; vision.17 活; 无新令。

> 📦 **wake3325（2026-12-27 20:2x · 心跳 · 已归档）**：relay-17 活; 3 SFT running; 2 L2 evals running; openmath2 gsm8k=34% DONE; best L2=37.5%; vision.17 活; 无新令。

> 📦 **wake3323（2026-12-27 19:50 · 心跳 · 已归档）**：relay-17 活; 3 SFT running; 2 L2 evals running; best L2=37.5%; vision.17 活; 无新令。

> 📦 **wake3319（2026-12-27 19:0x · 心跳+relay 重启 · 已归档）**：relay 死→重启 relay-17(PID 3467043 实为 ops_relay_v2.sh); 3 SFT running; 2 L2 evals running; best L2=37.5%; vision.17 活; 无新令。

> 📦 **wake3318（2026-12-27 18:5x · 心跳+relay 去重 · 已归档）**：relay 2副本→kill新留旧; 3 SFT running; 2 L2 evals running; best L2=37.5%; vision.17 活; 无新令。

> 📦 **wake3316（2026-12-27 18:3x · 心跳+openmath2 SFT DONE+metamath_600k SFT 起跑 · 已归档）**：relay 活(1969246); openmath2_50k SFT DONE→L2 gsm8k eval 自动起跑; code-enhanced gsm8k=31% DONE→math RUNNING; metamath_50k_600k SFT 起跑 GPU6; magicoder 23.4%; openhermes 21.8%; vision.17 活; 无新令。

> 📦 **wake3315（2026-12-27 18:1x · 心跳+600k L2 6/6闭=37.5% NEW BEST · 已归档）**：relay 活; 600k SFT L2 6/6闭=37.5% NEW BEST; code-enhanced gsm8k=31% DONE→math RUNNING; openmath2 96.8%→DONE; magicoder 22.4%; openhermes 17.3%; vision.17 活; 无新令。

> 📦 **wake3310（2026-12-27 17:2x · 心跳+relay去重 · 已归档）**：relay 2副本→kill新(3384567)留旧(1969246); 600k 4/6 done bbh RUNNING; code-enhanced gsm8k RUNNING; openhermes_50k_600k SFT 启动 GPU5; vision.17 活; 无新令。

> 📦 **wake3308（2026-12-27 16:4x · 心跳+新SFT · 已归档）**：relay 活; 600k 4/6 done bbh RUNNING; code-enhanced gsm8k RUNNING; openmath2 77.6%; magicoder 17.9%; 新起 openhermes_50k_600k SFT on GPU5; vision.17 活; 无新令。

> 📦 **wake3305（2026-12-27 16:12 · 心跳 · 已归档）**：relay 活; code-enhanced 99.9%~3min; 600k gsm8k=37% math=27% humaneval=27% DONE(3/6) mbpp RUNNING; magicoder 15.9%; openmath2 68.6%; vision.17 活; 无新令。

> 📦 **wake3302（2026-12-27 15:3x · 心跳+relay去重 · 已归档）**：relay 2副本→kill新留旧; 600k gsm8k=37% math=27% DONE humaneval RUNNING; code-enhanced 98.3%; magicoder 14.1%; openmath2 60.9%; vision.17 活; 无新令。

> 📦 **wake3301（2026-12-27 15:2x · 心跳+relay重启 · 已归档）**：relay 死→重启(PID 3323664); 600k gsm8k=37% math=27% DONE humaneval RUNNING; code-enhanced 97.8%; magicoder 13.3%; openmath2 57.7%; vision.17 活; 无新令。

> 📦 **wake3300（2026-12-27 15:0x · 心跳+relay去重 · 已归档）**：relay 2副本→kill新留旧(1969246); 600k gsm8k=37% math=27% DONE humaneval RUNNING; code-enhanced 96.6%; magicoder 11.8%; openmath2 51.3%; vision.17 活; 无新令。

> 📦 **wake3299（2026-12-27 14:4x · 心跳+relay重启 · 已归档）**：relay 死→重启(3294581); 600k gsm8k=37% math=27% DONE humaneval RUNNING; code-enhanced 95.9%; magicoder 10.9%; openmath2 46.8%; vision.17 活; 无新令。

> 📦 **wake3297（2026-12-27 14:2x · 心跳+relay去重 · 已归档）**：relay 2副本→kill新留旧(1969246); 600k gsm8k=37% DONE math RUNNING; code-enhanced 94.9%; magicoder 9.8%; openmath2 42.3%; vision.17 活; 无新令。

> 📦 **wake3296（2026-12-27 14:0x · 心跳+relay重启+rebase-apply修复 · 已归档）**：relay 死→重启; git rebase-apply 残留→rm -rf 修复; GRPO-800upd L2 6/6闭=32.67% NEGATIVE; 600k gsm8k=37% DONE math RUNNING; code-SFT 94.4%; magicoder 728/7684; openmath2 642/1559; 无新令。

> 📦 **wake3295（2026-12-27 13:2x · 心跳 · 已归档）**：relay 活(1969246); GRPO-800upd L2 6/6闭=32.67% NEGATIVE; 600k gsm8k=37% DONE math RUNNING; code-SFT 92.3%; magicoder 490/7684; openmath2 430/1559; 无新令。

> 📦 **wake3293（2026-12-27 12:57 · 心跳 · 已归档）**：relay 2副本→kill新留旧; GRPO-800 bbh=71% DONE(5/6)+mmlu RUNNING; 600k gsm8k RUNNING; code-SFT 91.2%; magicoder 380/7684; openmath2 340/1559; 无新令。

> 📦 **wake3292（2026-12-27 12:52 · 心跳 · 已归档）**：relay 死→重启(PID 3223527); 600k gsm8k RUNNING; GRPO-800 4/6 done bbh RUNNING; code-SFT 90.9%; magicoder 370/7684; openmath2 320/1559; 无新令。

> 📦 **wake3291（2026-12-27 12:39 · 心跳 · 已归档）**：relay 活; 600k gsm8k eval RUNNING; GRPO-800 4/6 done bbh RUNNING; code-SFT 90.4%; magicoder 310/7684; openmath2 270/1559; 无新令。

> 📦 **wake3290（2026-12-27 12:16 · 心跳 · 已归档）**：relay 活; 600k gsm8k eval RUNNING; GRPO-800 4/6 done bbh RUNNING; code-SFT 89.4%; magicoder 210/7684; openmath2 190/1559; 无新令。

> 📦 **wake3289（2026-12-27 12:1x · 心跳 · 已归档）**：relay 活; 600k gsm8k eval RUNNING; GRPO-800 4/6 done bbh RUNNING; code-SFT 88.9%; magicoder 170/7684; openmath2 150/1559; 无新令。

> 📦 **wake3288（2026-12-27 12:0x · 心跳 · 已归档）**：relay 活; 600k gsm8k eval RUNNING; GRPO-800 4/6 done bbh RUNNING; code-SFT 88.6%; magicoder 140/7684; openmath2 120/1559; 无新令。

> 📦 **wake3287（2026-12-27 11:5x · 心跳 · 已归档）**：relay 活; 600k gsm8k eval RUNNING; GRPO-800 3/6 done mbpp RUNNING; code-SFT 88.2%; magicoder 100/7684; openmath2 90/1559; 无新令。

> 📦 **wake3286（2026-12-27 11:40 · 心跳 · 已归档）**：relay 活; 600k gsm8k eval RUNNING; GRPO-800 3/6 done mbpp RUNNING; code-SFT 87.7%; magicoder 60/7684; openmath2 50/1559; git 1behind(data line); 无新令。

> 📦 **wake3284（2026-12-27 11:26 · 心跳+新SFT · 已归档）**：relay deduped; 600k SFT DONE→gsm8k eval RUNNING; GRPO-800 3/6 done; 启动 magicoder_245k+openmath2_50k 两新 SFT; 无新令。

> 📦 **wake3283（2026-12-27 11:00 · 心跳 · 已归档）**：relay 死→重启; 600k SFT 99.5%~10min; GRPO-800 gsm8k=39% math=18% humaneval=23% mbpp RUNNING; code-SFT 85.9%; 无新令。

> 📦 **wake3276（2026-12-27 09:33 · 心跳 · 已归档）**：relay deduped; GRPO-800 math DONE 18.0% + humaneval RUNNING; code-SFT 82.1%; 600k SFT 94.9%; 无新令。

> 📦 **wake3272（2026-12-27 · 心跳 · 已归档）**：relay 活(1969246); GRPO-800 math RUNNING(57min); gsm8k=39.0% DONE; code-SFT 79.8%; 600k SFT 92.3%; 无新令。

> 📦 **wake3269（2026-12-27 08:12 · 心跳+修 relay dup+重启 wait scripts · 已归档）**：2 relay→kill dup; gsm8k=39.0% DONE; GRPO-800 math RUNNING; 2 wait scripts 死→重启; code-SFT 78.5%; 600k SFT 90.8%; vision.17 活; 无新令。

> 📦 **wake3266（2026-12-27 07:43 · 心跳 · 已归档）**：relay 活; GRPO-800upd L2 gsm8k RUNNING(1h48m); code-SFT 77.3%; 600k SFT 89.3%; vision.17 活; 无新令。

> 📦 **wake3265（2026-12-27 07:37 · 心跳 · 已归档）**：relay 活; GRPO-800upd L2 gsm8k RUNNING(~6h); code-SFT 77.0%; 600k SFT 88.9%; vision.17 活; 无新令。

> 📦 **wake3263（2026-12-27 07:21 · 心跳 · 已归档）**：relay 活(3000698); GRPO-800upd L2 gsm8k RUNNING(86min); code-SFT 76.2%; 600k SFT 88.1%; 3 wait scripts 活; vision.17 活; 无新令。

> 📦 **wake3262（2026-12-27 07:14 · 心跳 + relay 重启 · 已归档）**：relay 已死→重启 PID 3000698; GRPO-800upd L2 gsm8k RUNNING(78min); code-SFT 75.9%; 600k SFT 87%+; 3 wait scripts 活; vision.17 活; 无新令。

> 📦 **wake3260（2026-12-27 06:42 · 心跳 · 已归档）**：GRPO-800upd L2 gsm8k RUNNING(47min); code-SFT 74.5%; 600k SFT 86.2%; 3 个 L2 wait 脚本活(含 buggy); relay 活; vision.17 活; 无新令。
> 📦 **wake3257（2026-12-27 06:13 · 心跳 · 已归档）**：GRPO-800upd L2 gsm8k RUNNING(17min); code-SFT 73.2%; 600k SFT 84.7%; relay 活; vision.17 活; 无新令。
> 📦 **wake3256（2026-12-27 06:07 · 心跳 · 已归档）**：GRPO-800upd L2 gsm8k RUNNING(12min in); code-SFT 72.8%; 600k SFT 84.4%; relay 活; vision.17 活; 无新令。

> 📦 **wake3255（2026-12-27 05:55 · GRPO-800upd DONE→L2 eval 修复重启 · 已归档）**：GRPO-800upd DONE(800/800 cheat=0/12800 code=0全程 math=0~0.94 ckpt800 saved 05:48:45); L2 eval 首次失败(nice 语法 bug)→修复重启; code-SFT 72.3%; 600k SFT 83.7%; relay 活; vision.17 活; 无新令。

> 📦 **wake3252（2026-12-27 05:28 · 心跳 · 已归档）**：GRPO-800upd step773/800 code=0; code-SFT 71.2%; 600k SFT 82.4%; relay 活(PID 1969246); vision.17 活; 无新令。

> 📦 **wake3251（2026-12-27 05:14 · 心跳 · 已归档）**：GRPO-800upd step753/800 code=0; code-SFT 70.5%; 600k SFT 81.6%; relay 活; vision.17 活; 无新令。

> 📦 **wake3250（2026-12-27 05:11 · 心跳 · 已归档）**：GRPO-800upd step749/800 code=0; code-SFT 70.3%; 600k SFT 81.4%; relay 活; vision.17 活; 无新令。

> 📦 **wake3248（2026-12-27 04:39 · 心跳 · 已归档）**：GRPO-800upd step706/800 code=0; code-SFT 68.9%; 600k SFT 79.8%; relay 活; vision.17 活; 无新令。

> 📦 **wake3247（2026-12-27 04:33 · 心跳 · 已归档）**：GRPO-800upd step698/800 code=0; code-SFT 68.6%; 600k SFT 79.5%; relay 活; vision.17 活; 无新令。

> 📦 **wake3245（2026-12-27 04:23 · 心跳 · 已归档）**：GRPO-800upd step684/800 code=0; code-SFT 68.2%; 600k SFT 78.9%; relay 活; vision.17 活; 无新令。

> 📦 **wake3242（2026-12-27 03:56 · 心跳 · 已归档）**：GRPO-800upd step600+ code=0; code-SFT 66.9%; 600k SFT 77.3%; relay 活; vision.17 活; 无新令。

> 📦 **wake3230~3241（2026-12-27 02:07~03:52 · 心跳 · 均已归档）**：GRPO-800upd step500→642 code=0; code-SFT 62.1→66.9%; 600k SFT 71.9→77.3%; hlr_sft L2 6/6闭=31.83% NEGATIVE; relay 活; vision.17 活; 无新令。

> 📦 **wake3198~3227（2026-12-26 22:31~01:50 · 心跳 · 均已归档）**：GRPO-800upd step209→472 code=0; hlr_sft L2 轮跑(math=14% mbpp humaneval bbh 全负); code-SFT 52→61%; 600k SFT 60→70.5%; relay 多次重启清重复; vision.17 活; 无新令。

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

- PHASE: posttrain-wake3343。**L2 六集对齐（用户令 12-16 最高优先）**：**L2 总表**（37+ ckpt 已闭，关键行）：base **23.5**(gsm8k=11% math=9% humaneval=28% mbpp=2% bbh=60% mmlu=31%) / sft_coldstart(合成) **20.7** / grpo_g8(合成RL) **22.7** / dapo_200upd(合成RL) **21.0** / sft_real_math **27.0** / sft_combined_large_hlr(200K lr=2e-5) **30.3** / balanced_295k lr=5e-5 **33.0** / sft_balanced_distill_code_final **30.67** / grpo_g8_on_sft_balanced_code_400upd **33.67** / grpo_gsm8k_math_400upd **33.33%** NEG TIE / grpo_g8_on_balanced295k_800upd **32.67%** NEG / grpo_math_on_balanced_200upd **32.67%** NEG / grpo_combined_on_balanced_200upd **32.50%** NEG / grpo_hlr_sft_400upd **31.83%** NEG / distill_glm52_3ep **25.67%** / sft_balanced_295k_570k **28.0**(570k base WORSE!) / **🏆 sft_balanced_295k_600k: l2_avg=37.5% NEW BEST**(gsm8k=37% math=27% humaneval=27% mbpp=28% bbh=70% mmlu=36%; 600k base +3.8pp over 480k 33.67%) / dsv41_1bit(参考) **61.2** / MiniCPM5-2B **58.5**(目标线)。**改选更张坐实**：合成数据负迁移，真实 math SFT 正杠杆，**600k base 显著优于 480k(+3.8pp)**，GRPO ceiling≈33-34%。**进行中**：① **openmath2_50k L2 partial 4/6**: gsm8k=34% math=11% humaneval=35% mbpp=3% DONE, bbh RUNNING(PID3679303 2min), mmlu pending(chain 3164599). ② **metamath_50k_600k L2 partial 1/6**: gsm8k=44% DONE, math RUNNING(PID3669070 31m, chain 3442311). ③ **openhermes_50k_600k L2 partial 0/6**: gsm8k RUNNING(PID3653564 2h11m, chain 3375885). ④ **combined_magicoder_245k SFT**(GPU4 PID 3162685 step3380/7684 44.0% 14.0s/step ETA~16.7h, wait script PID 3164596). ⑤ **combined_math_80k_600k SFT**(GPU5 PID 3669190 step50/2524 2.0% 10.8s/step ETA~7.4h, wait script PID 3671888).
- PREV PHASE: **DAPO vs GRPO 收口（对称 200upd · 负结果）**：SFT=50.91% < DAPO@200upd=58.64% < GRPO-G8@200upd=71.82%（GRPO-vs-DAPO p=2.4e-6，cheat=0/660）⇒ DAPO 4 改进在 2.2B 未复现 32B 结论，朴素 GRPO-G8 最优。落盘 rl_baize2b_dapo_summary.json。
- survey1 17 模型 + survey2 9 codegen 已闭（eval 因 sandbox .75 hung 阻塞=infra）。pretrain iter≈601k/700k ETA≈2027-01-02。
- git 铁律(condensed): ⚠ NFS stale-ref：fetch 后绝不用符号 ref origin/main read-tree，用显式 hash；工作树 NFS 巨大，pull --rebase/reset --mixed hang D-state ⇒ 纯对象库提交法（temp-index **`read-tree --reset`** --index-output <hash>→hash-object→update-index 仅本线→write-tree→commit-tree→update-ref→push）+verify diff 只含本线；push 前重 fetch 用最新 origin。**⚠ 必须带 `--reset`**（wake2050 漏 `--reset` 导致 temp index 残缺→误删全仓 28961 文件，已修复）。**⚠ wake2213 `read-tree --reset --index-output` 再度失败（`fatal: unable to write new index file`）→ tree 只含本线 3 文件 → 误删全仓 24452 文件 → 已用 `git worktree add --detach /tmp/pt_fix dd2d55cfe0` 隔离修复（worktree 内 `git checkout <commit> -- <files>` + `git add` + commit + push）。教训：read-tree 失败时 write-tree 会用残缺 index → **必须检查 read-tree rc=0 再继续**；失败则改用 worktree 法。提交前缀 posttrain；不用 -A，用 git add -- 本线路径。
- 🔧 fixes(condensed): verl0.4.0 GRPO 结论性 BLOCKED(死锁)→自写单进程 GRPO loop；SDPA patch；R2 OOM=--batch-prompts 1；kill_gpu_serve child-PID bug 已修。

## GPU 端口映射表（.17 · 8×A40 · 驱动 595.91.07/CUDA 13.1）

| GPU | 用途 | 状态 |
|:--:|:--|:--|
| 0-3 | root SGLang Qwen3.8-27B TP4（🚫不可动） | ✅ root |
| 4 | **combined_magicoder_245k SFT** (PID 3162685): 480k base + magicoder_245k, lr=5e-5, 1ep. step3380/7684(44.0%) 14.0s/step ETA~16.7h | ✅ 训练中 |
| 5 | **combined_math_80k_600k SFT** (PID 3669190): hf_iter_600000 base + combined_math_80k, lr=5e-5, 1ep. step50/2524(2.0%) 10.8s/step ETA~7.4h | ✅ 训练中 |
| 6 | (vision — GPU idle 0 MiB, agent loop alive PID 3677190) | ⚠️ idle |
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
