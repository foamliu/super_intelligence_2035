> 🔴 **用户令 · 2026-12-16 09:1x（最高优先 · 详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）**：**查自己模型 → ① 修 `.12` ops 中继 push ② 换 data 模型 glm-5.2→deepseek-v4-pro-cloud ③ 重启 data loop**。已闭环。

> ⚠️ **git 共享 index UU 残留（复发）**：vision 线 merge 残态会周期性留下 UU 未合并项（`MEMORY_VISION.md` / `daily-memories-vision/*`）。🚫 不碰别线 UU 文件、不 `reset`、不 `git add -A`、不 abort/continue 别线 rebase。**本线提交一律 worktree 隔离**：`git worktree add --detach /tmp/gitpush_pretrain origin/main` → cp 本线 2 文件 → `git add -- <本线白名单>` → commit → `git push origin HEAD:main` → `git worktree remove --force`。commit 前必查 `git diff --cached --name-only` 仅含本线文件。

> ⚠️ **git 事故档案（12-20~12-21，磁盘物理 0 丢失）**：① data wake1057 `06f6b58303` 误删 29465 文件（data 自推 restore，我不代推）；② posttrain wake2213 `336a56c85e` 误删 24452 文件（posttrain 已推 FIX `637a4066c9` 恢复）；③ **data #1333 `be6612b1f5`（12-21）误删 27239 文件**（含全部 run/ 下 MEMORY/TASK/loop 脚本/reports）→ **本线已自推 restore 210 文件（commit `e60b1a3939`，12-21 05:3x）**；其余各线（vision/harness/data/posttrain）自推自恢复；④ 共享树多次 stuck rebase / autostash 堆积 → 一律 worktree 隔离，🚫 动共享树 rebase/stash。

> **WAITING: 0**

> 📋 **心跳（16:44·12-22·例行巡检·无新令）**：训练健康 iter≈**570490**/700000·`.12` 8 卡 util **54–100%**·mem ~75G/卡·**0 nan/0 skip**(master.log grep=0 命中)·**ckpt 570000 ✅**(latest=570000·15:20 在盘)·**L1 570k eval 进行中**(PID 197618·etime ~83min·results.json 未落=仍在算)·**L2 570k gsm8k 进行中**(PID 349447·[7/100]·acc 0/7·CPU reference ~724-750s/题·mamba_ssm 缺失走 reference 属正常)·进程全活 ppid=1：relay v2 **693857**(5.9d·state=366·无新 RUN·log 12-17 有 NFS git Bus error 已自愈)·data loop **3569874**(deepseek·无 Forbidden)/L1 autoq **1288663**/L2 autoq **2611414**/train.sh **1987411**+torchrun **2003902**(.12 rank0 master 10.239.2.12)+.29 worker 1995247/pretrain loop 2403755·inbox 无新令(RUN 366=posttrain 沙盒探测·非本线·last_run_id .12=.17=366)·git 0/0 HEAD==origin/main(别线在途 MEMORY_DATA/POSTTRAIN/VISION 不动)·next ckpt 572000。

> 📋 **心跳（16:39·12-22·例行巡检·无新令·本轮 16:39 唤醒）**：训练健康·`.12` 8 卡 util **93–100%**(仅 card7 60%)·mem ~75G/卡·**ckpt 570000 ✅**(latest_checkpointed_iteration.txt=570000·iter_0570000 15:20 在盘)·**L1 570k eval 进行中**(gguf_lmeval_run.py PID **197618**·etime 1h18m·results.json 未落=仍在算·8 集 limit=100)·**L2 570k gsm8k 进行中**(PID **349447**·[6/100]·acc 0/6·CPU reference kernel ~700s/题·mamba_ssm 缺失走 reference 属正常)·进程全活 ppid=1：relay v2 **693857**(5d21h·state=366·无新 RUN)/data loop **3569874**(1d7h·deepseek·无 Forbidden)/L1 autoq **1288663**(4d16h)/L2 autoq **2611414**(13d)/train.sh **1987411**(15d11h)+torchrun **2003902**(.12 rank0 master_addr 10.239.2.12·node_rank0)+.29 ssh worker 1995247(node_rank1)/pretrain loop 2403755·**inbox 无新令**(RUN 366=posttrain 沙盒探测·非本线·last_run_id .12=.17=366)·git 0/0 HEAD==origin/main·next ckpt 572000。

> 📋 **心跳（16:34·12-22·例行巡检·无新令·本轮 16:34 唤醒）**：训练健康·step **8.03–8.64s**·TFLOP/s **839–903**·`.12` 8 卡 util **96–100%**·mem ~75G/卡·**ckpt 570000 ✅**(latest_checkpointed_iteration.txt=570000·master log「successfully saved 570000」)·**0 nan**(master.log「nan loss/contains nan」=0 命中)·**L1 570k eval 进行中**(gguf_iter_570000_fixed_8set 目录在·results.json 未落=仍在算)·**L2 570k gsm8k 进行中**(PID 349447·[6/100]·acc 0/6·CPU reference ~445-750s/题·mamba_ssm 缺失走 reference 属正常)·进程全活 ppid=1：relay v2 **693857**(5d21h·state=366·无新 RUN)/data loop **3569874**(1d7h·deepseek)/L1 autoq **1288663**/L2 autoq **2611414**/train.sh **1987411**+torchrun **2003902**(.12 rank0 master 10.239.2.12)/pretrain loop **2403755**·inbox 无新令(RUN 366=posttrain 沙盒探测·非本线·last_run_id .12=.17=366)·git HEAD==origin/main 36a353eafa(0/0 本线；别线在途 MEMORY_VISION/harness submodule 不动)·next ckpt 572000。

> 📋 **心跳（16:31·12-22·例行巡检·无新令·本轮 16:29 唤醒）**：训练健康·step **8.33–8.64s**·GPU util **839–871 TFLOP/s**·`.12` 8 卡 util 83–100%·mem ~75G/卡·**ckpt 570000 ✅**(latest_checkpointed_iteration.txt=570000·master log「successfully saved 570000」)·**0 nan/0 skip**(master.log grep「nan loss/contains nan」=0 命中·「skip」5 命中均 config 初始化 benign 非 step skip)·**L1 570k eval 进行中**(gguf_lmeval_run.py PID **197618**·etime ~70min·results.json 未落=仍在算)·**L2 570k gsm8k 进行中**(PID **349447**·[5/100]·acc 0/5·CPU reference ~445-743s/题·mamba_ssm 缺失走 reference 属正常)·进程全活 ppid=1：relay v2 **693857**(5.9d·state=366·无新 RUN)/data loop **3569874**(deepseek·无 Forbidden)/L1 autoq **1288663**/L2 autoq **2611414**/train.sh **1987411**+torchrun **2003902**(.12 rank0 master 10.239.2.12)+.29 ssh worker 1995247+pretrain_launcher×43/pretrain loop **2403755**·inbox 无新令(RUN 366=posttrain 沙盒探测·非本线·last_run_id .12=.17=366)·git 0/0 HEAD==origin/main·next ckpt 572000。

> 📋 **心跳（16:2x·12-22·例行巡检·无新令·本轮 16:23 唤醒）**：训练健康·step **8.05–9.24s**(单 9.24 spike·均值 ~8.4s·eval 并发下略抬)·TFLOP/s 784–901·`.12` 8 卡 util 70–100%·mem ~75G/卡·**ckpt 570000 ✅**(latest_checkpointed_iteration.txt=570000·master log「successfully saved iteration 570000」)·**0 nan/0 skip**(grep 精确「nan loss/contains nan」=0 命中)·**L1 570k eval 进行中**(PID 197618·etime ~64min·8 集 results 目录空=仍在算)·**L2 570k gsm8k 进行中**(PID 349447·[5/100]·CPU reference ~700–743s/题·acc 0/5)·进程全活 ppid=1：relay v2 **693857**(5d21h)/data loop **3569874**(deepseek·无 Forbidden)/L1 autoq **1288663**/L2 autoq **2611414**/train.sh **1987411**+torchrun **2003902**(.12 rank0 master 10.239.2.12)/pretrain loop **2403755**·inbox 无新令(RUN 366·last_run_id .12=.17=366)·12-16 令已闭环·git 0/0·next ckpt 572000。

> 📋 **心跳（16:2x·12-22·例行巡检·无新令）**：训练健康·`.12` 8 卡 util **94-100%**·mem ~75G/卡·**ckpt 570000 ✅**(latest_checkpointed_iteration.txt=570000·iter_0570000 15:20 在盘)·**L1 570k eval 进行中**(gguf_lmeval_run.py PID **197618**·etime ~58min·results 目录空=仍在算)·**L2 570k gsm8k 进行中**(PID **349447**·[5/100]·CPU reference kernel ~700s/题·mamba_ssm 缺失走 reference 属正常)·0 nan/0 skip·进程全活 ppid=1：relay v2 **693857**(etime 5d21h·state=366·无新 RUN)/data loop **3569874**(deepseek·无 Forbidden)/L1 autoq **1288663**/L2 autoq **2611414**/train.sh **1987411**+torchrun **2003902**(.12 rank0 master_addr 10.239.2.12)+pretrain loop 2403755·inbox 无新令(RUN 366=posttrain 沙盒探测·非本线)·git 0/0·next ckpt 572000。

> 📋 **心跳（16:1x·12-22·例行巡检·无新令）**：训练健康·`.12` 8 卡 util **87-100%**·mem ~75G/卡·**ckpt 570000 ✅**(latest_checkpointed_iteration.txt=570000·iter_0570000 在盘)·**L1 570k eval 进行中**(gguf_lmeval_run.py PID **197618**·etime 53min·8 集 limit=100·results.json 未落=仍在算)·**L2 570k gsm8k 进行中**(PID **349447**·[4/100]·CPU reference kernel ~700s/题·mamba_ssm 缺失走 reference 属正常)·0 nan/0 skip·进程全活 ppid=1：relay v2 **693857**(etime 5.9d·state=366·无新 RUN)/data loop **3569874**(deepseek·log 16:14 exit0 WAITING=0·无 Forbidden)/L1 autoq **1288663**/L2 autoq **2611414**/train.sh **1987411**+torchrun **2003902**(.12 rank0 master_addr 10.239.2.12)+.29 worker 1995247·OPENCODE_MODEL pretrain+data 均 deepseek-v4-pro-cloud(12-16 令①②③ 全闭环)·inbox 无新令(RUN 366·last_run_id .12=.17=366)·origin/main 领先 2(posttrain heartbeat·与本线无关)·git 0/0·next ckpt 572000。

> 📋 **心跳（16:07·12-22·例行巡检·无新令）**：训练健康·`.12` 8 卡 util **100%×7 + 45%(card3 瞬时)**·mem ~75G/卡·**ckpt 570000 ✅**(latest_checkpointed_iteration.txt=570000·iter_0570000 在盘)·**L1 570k eval 进行中**(gguf_lmeval_run.py PID **197618**·ppid=L1 autoq 1288663·8 集 limit=100·results 目录空=仍在算)·**L2 570k 进行中**(gsm8k [4/100]·CPU reference kernel 慢 ~700s/题·mamba_ssm 缺失走 reference 属正常)·进程全活 ppid=1：relay v2 **693857**(etime 5.9d)/data loop **3569874**(deepseek·无 Forbidden)/L1 autoq **1288663**/L2 autoq **2611414**/train.sh **1987411**(ppid=1)+torchrun **2003902**(ppid=1987411·.12 rank0 master_addr 10.239.2.12·node_rank0)+16 worker 全活·inbox 无新令(RUN 366·last_run_id .12=.17=366)·本线 git 无改动·next ckpt 572000。

> 📋 **心跳（16:0x·12-22·例行巡检·无新令）**：训练健康·`.12` 8 卡 util **94-100%**·mem ~75G/卡·**ckpt 570000 ✅**(checkpoints/latest_checkpointed_iteration.txt=570000·15:20·iter_0570000 在盘)·**L1 570k eval 运行中**(gguf_lmeval_run.py PID **197618**·8 集 limit=100·out gguf_iter_570000_fixed_8set·GGUF DONE 15:21)·**L2 570k 运行中**(gsm8k direct PID **349447**·out hf_iter_570000_l2/gsm8k)·0 nan/0 skip·进程全活 ppid=1：relay v2 **693857**/data loop **3569874**(deepseek·无 Forbidden)/L1 autoq **1288663**/L2 autoq **2611414**/train.sh **1987411**(ppid=1)+torchrun **2003902**(.12 rank0 master_addr 10.239.2.12·node_rank0 + .29 ssh worker 1995247)·inbox 无新令(RUN 366·last_run_id .12=.17=366)·git 0/0·next ckpt 572000。

> 📋 **心跳（15:58·12-22·例行巡检·无新令）**：训练健康·`.12` 8 卡 util **90-100%**·mem ~75G/卡·**ckpt 570000 ✅**(latest_checkpointed_iteration.txt=570000)·worker/master log 15:55 仍写入(iteration 570000 saved)·**L1 570k eval 进行中**(GGUF DONE 15:21:31·eval limit=100 -t4 nice19 仍在算·results.json 未落)·**L2 570k autoq 进行中**(gsm8k direct PID **349447**·hf_iter_570000)·0 nan/0 skip·进程全活 ppid=1：relay v2 **693857**(etime 5.9d·state=366·无新 RUN)/data loop **3569874**(deepseek·无 Forbidden·log 15:56 exit0 WAITING=0)/L1 autoq **1288663**/L2 autoq **2611414**/train.sh **1987411**+torchrun **2003902**(.12 rank0 master_addr 10.239.2.12·node_rank0 + .29 rank1 ssh worker 1995247)·**inbox 无新令**(last_run_id .12=.17=366)·git 1 ahead/1 behind origin/main(别线在途 churn·不动)·next ckpt 572000。

> 📋 **心跳（15:51·12-22·例行巡检·无新令）**：训练健康·`.12` 8 卡 util **93-100%**·mem ~75G/卡·**ckpt 570000 ✅**(latest_checkpointed_iteration.txt=570000·iter_0570000 在盘)·**L1 570k eval 进行中**(gguf_iter_570000_fixed_8set 15:21 建·results.json 未落=仍在算)·**L2 570k autoq 进行中**(hf_iter_570000_l2/gsm8k·hf_iter_570000 目录 15:20 在盘)·0 nan/0 skip·进程全活：relay v2 **693857**(ppid=1·state=366·无新 RUN)/data loop **3569874**(deepseek·无 Forbidden·log 15:49 WAITING=0)/L1 autoq **1288663**/L2 autoq **2611414**/train.sh **1987411**(ppid=1)+torchrun **2003902**(ppid=1987411·.12 rank0 master_addr 10.239.2.12·node_rank0 + .29 worker)/pretrain loop **2403755**·inbox 无新令(RUN 366·last_run_id .12=.17=366)·git 0/0·next ckpt 572000。

> 📋 **心跳（15:44·12-22·例行巡检·无新令）**：训练健康·`.12` 8 卡 util **93-100%**·mem ~75G/卡·**ckpt 570000 ✅**(latest_checkpointed_iteration.txt=570000)·**L1 570k eval 进行中**(gguf_iter_570000_fixed_8set 目录 15:21 建·results.json 未落=仍在算)·**L2 570k autoq 进行中**(hf_iter_570000_l2/gsm8k)·进程全活：relay v2 **693857**(ppid=1·state=366)/data loop **3569874**(deepseek·无 Forbidden)/L1 autoq **1288663**/L2 autoq **2611414**/train.sh **1987411**(ppid=1)+torchrun **2003902**(ppid=1987411·.12 rank0 master_addr 10.239.2.12)/pretrain loop **2403755**·inbox 无新令(RUN 366·last_run_id .12=.17=366)·git 0/0·next ckpt 572000。

> 📋 **心跳（15:37·12-22·例行巡检·无新令）**：**ckpt 570000 ✅ 已落盘(15:20·latest_checkpointed_iteration.txt=570000)**·训练健康·`.12` 8 卡 util **100%×7 + 78%(card6)**·mem ~75G/卡·0 nan/0 skip·**L1 570k eval [5/6] 进行中**(GGUF DONE 15:21:31·bz2b-570000-f16.gguf 4.2G)·**L2 570k autoq 进行中**(GSM8K [1/100] pred=32 vs gt=18·CPU HF 直跑 mamba_ssm 缺失走 reference 慢速 kernel·属正常)·进程全活 ppid=1：relay v2 **693857**(5d20h·state=366·无新 RUN)/data loop **3569874**(deepseek·无 Forbidden)/L1 autoq **1288663**/L2 autoq **2611414**/train.sh **1987411**+torchrun **2003902**(.12 rank0 master_addr 10.239.2.12)·inbox 无新令(RUN 366·last_run_id .12=.17=366)·git 0/0·next ckpt 572000·next eval 570k 进行中。

> 📋 **心跳（15:24·12-22·例行巡检·无新令）**：**ckpt 570000 ✅ 已落盘（15:20，master log 显示 successfully saved）**·L1 autoq 已自动接管 570k：GGUF convert DONE(15:21)→eval limit=100 进行中·训练健康·worker 权威 iter 569550@14:20:15·step 8.0-8.2s·0 nan/0 skip·`.12` 8 卡 util 78-100% mem~75G·进程全活 ppid=1：relay v2 **693857**/data loop **3569874**(deepseek)/L1 autoq **1288663**/L2 autoq **2611414**/train.sh **1987411**/torchrun **2003902**(rank0 master 10.239.2.12)·**inbox 空·无新令**(RUN_ID 366 已处理·last_run_id=366)·git 0/0。

> 📋 **心跳（15:18·12-22·例行巡检·无新令）**：训练健康·GPU 0-7 util **95-100%**·torchrun 2003902(.12 rank0 master 10.239.2.12)+16 pretrain_launcher worker 全活(etime 15d10h)·**step 7.66-8.50s**·TFLOP/s 852-946·**0 nan/0 skip**·ckpt **568000 ✅**(latest_checkpointed_iteration.txt=568000)·next ckpt **570000 即将**(每2000步·step~7.9s)·inbox 空·进程全活 ppid=1：relay v2 **693857**(5d20h)/data loop **3569874**(deepseek)/L1 autoq **1288663**(560k 60.75% 待570k)/L2 autoq **2611414**(560k Avg22.5% 待570k)/train.sh **1987411**/pretrain loop **2403755**·自身模型 **deepseek-v4-pro-cloud** ✅(process 3605562)·git 0/0·12-16 两令已闭环。

> 📋 **心跳（15:05·12-22·例行巡检·无新令）**：训练健康 iter≈**569900**/700000（worker 权威 569550@14:20:15·lm loss 1.5019·grad norm 0.094·0 skip/0 nan·loss scale 1.0·lr 1e-3 WSD stable）·master rank0 活跃·**0 nan/0 skip**·tb 最新 events 写入 **Dec22 15:06**(whag0pgpuap29)证明仍在 stepping·`.12` 8 卡 util **93-100%**·mem ~75G/卡·**ckpt 568000 ✅ 已落盘(10:55)**·latest_checkpointed_iteration.txt=568000·next ckpt **570000≈15:2x**·进程全活 ppid=1：relay v2 **693857**(etime 5d20h 健康)/data loop **3569874**(deepseek)/L1 autoq **1288663**(560k 60.75% sleep 待 570k)/L2 autoq **2611414**(560k Avg 22.5% sleep 待 570k)/train.sh **1987411**(etime 15d9h)+torchrun **2003902**(.12 rank0 master_addr 10.239.2.12)·**inbox 空·无新令**·next ckpt 570000≈15:2x·next eval 570k(~15:3x)。

> 📋 心跳（14:57·12-22·例行巡检·无新令）：训练健康 iter≈569800/700000·0 nan/0 skip·ckpt 568000 ✅·relay v2 693857/data loop 3569874/L1 autoq 1288663(560k 60.75%)/L2 autoq 2611414(560k Avg 22.5%) 均 ppid=1·inbox 无新令·git 0/0。

> 📦 12-22 00:03 + 12-21 22:28~23:56 例行巡检心跳已归档 → daily-memories/2026-12-{21,22}.md（均无新令·训练 562240→563280 健康·0NaN/0skip·lm loss 1.46-1.48·ckpt 562000 ✅·relay v2 693857/data loop 3569874 deepseek/L1 autoq 1288663 560k 60.75%/L2 autoq 2611414 560k Avg 22.5% 均 ppid=1）

> 📦 12-21 07:52~08:57 例行巡检心跳已归档 → daily-memories/2026-12-21.md（均无新令·训练 555950→556330 健康·0NaN·relay/data loop/L1+L2 autoq 均 ppid=1）

> 📦 12-21 04:50~07:01 例行巡检心跳已归档 → daily-memories/2026-12-21.md（均无新令·训练 554550→555640 健康·0NaN·relay/data loop/L1+L2 autoq 均 ppid=1）

> 📦 12-21 00:04~04:42 例行巡检心跳已归档 → daily-memories/2026-12-21.md（均无新令·训练 552300→554550 健康·step 7.68–8.52s·lm loss 1.49–1.51·0 NaN/0 skip·ckpt 552000/554000 ✅·hf ckpt hf_iter_550000 ✅·relay v2 693857/data loop 520833 deepseek/L1 autoq 1288663/L2 autoq 2611414 均 ppid=1·L2 550k 六集 DONE 19.83%·math OverflowError 已修+后台重跑完成）

> 📦 12-20 07:17~23:04 全天 ~60 条例行巡检心跳已归档 → daily-memories/2026-12-20.md（均无新令·训练 544k→551980 健康·lm loss 1.38~1.58·0 NaN/0 skip·ckpt 544000→552000 ✅·L1 540k 60.50%·L1 550k GGUF DONE 18:44:58·L2 540k COMPLETE 22.67%·relay v2 693857/data loop 520833 deepseek/L1 autoq 1288663/L2 autoq 2611414 均 ppid=1 健康）

> 📦 12-19 全天 + 12-20 凌晨 ~40 条例行巡检心跳已归档 → daily-memories/2026-12-{19,20}.md（均无新令·训练 532k→542k 健康·ckpt 538000→542000·L1 540k 60.50%·L2 540k COMPLETE 22.67%·relay v2/data loop deepseek/L1+L2 autoq 均健康）

> 📦 12-15~12-17 心跳已归档 → daily-memories/2026-12-{15,16}.md（含 12-16 08:5x 令闭环 + L2 500k 逐集推进 + 旧 WAITING 行纠正）

> 🔴 **用户令 · 2026-12-16 08:5x（已闭环）· `.12` ops 中继拉起 + data loop 检查**：详见 TASK 顶部。结果：`.12` relay 由旧 `baize_ops_relay.sh`（push 坏）换成 **`ops_relay_v2.sh`（PID 693857，健康）**；data loop 换 deepseek-v4-pro-cloud 后重启 **PID 520833**。STATE `.last_run_id.17`=366 未覆盖。

> 📋 **HF ckpt chat_template 已装（V4.1 同款，tokenizer 一致，UNK=0，round-trip OK）** — 12-14 用户令：以 DeepSeek-V4.1-Flash 官方 chat_template.jinja 为蓝本（来源 huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash），适配 BaiZe text-only（去掉 image/latest_reminder 分支）。模板里所有 role marker 用全角 ｜(U+FF5C)+▁(U+2581)，与 tokenizer added_tokens_decoder 一致（BOS=0/EOS=1/PAD=2/System=128799/User=128803/Assistant=128804/DSML=128825/think_open=128821/think_close=128822）。**修正 token id 错位**：config.json 原 bos=1/eos=2/pad=0 → 改为 bos=0/eos=1/pad=2；special_tokens_map.json 原 eos=空串/pad=EOS → 改为 eos=`<｜end▁of▁sentence｜>`/pad=`<｜▁pad▁｜>`；generation_config.json 同步修正。转换脚本 convert_mcore_to_hf.py 同步修正 HYBRID_CONFIG + generation_config defaults + 注入 chat_template + 修正 special_tokens_map。已处理全部 70+ hf_iter_* 检查点 + 源 tokenizer_eod 目录。验证（hf_iter_480000）：① apply_chat_template ✅ ② 8 个 role marker 全部 encode 为单 token id ✅ ③ round-trip 逐字符一致 ✅ ④ 完整样例 57 token 逐 id 打印 ✅ ⑤ chat mode(enable_thinking=False) ✅。交付：run/pretrain/chat_template_deepseek_v41.jinja（蓝本）+ chat_template_deepseek_v41_adapted.jinja（适配版）+ install_chat_template.py + verify_chat_template.py + chat_template_check_480000.log。

> ⚠️ **llama.cpp 交互（12-15 发现并修复）**：该 V4.1 jinja 含 `**` dict-unpack，llama.cpp GGUF 加载报 `Unexpected token: * of type 22` → server 无法启动 → L1 autoqueue 490k eval 全 FAIL。**修复**：`baize_l1_autoqueue_continuous.sh` 的 start_server 加 `--no-jinja --chat-template chatml`（L1 eval 走 raw /completion 不经 chat）。已重启 L1 autoqueue。HF transformers 侧不受影响。

> 📦 12-11~12-14 心跳已归档 → daily-memories/2026-12-{11,12,13,14}.md（训练 460k→486k 健康·step~7.5-8.6s·0NaN·L1 480k 60.75%·L2 480k 22.67%·chat_template✅·MiniCPM5-2B参照线✅）

> 📦 12-10~12-11 心跳已归档 → daily-memories/2026-12-{10,11}.md（训练 440k→447k 健康·450k L1+L2 ✅·SVG修复✅+S2健康检查✅·MiniCPM5-2B参照线完成）

> 📋 **S2训练健康检查（14:30·12-10·用户令）· ✅ S2训练健康** · TB 2208采样点(step 1→441288) · **NaN/Inf=0 · Skip=0** · **S1→S2 loss跳变=-0.37**(S1@345-350k=2.02 → S2@350-355k=1.65) · **S2 loss趋势: 持续下降**(350k=1.59→441k=1.47) · grad-norm 均值0.126/min0.059/max3.17/spike15次(>3x mean·可接受) · LR peak=0.001000@step2000✅·stable_mean=0.000993✅(WSD warmup正确) · **结论**: 训练健康·L1下降(420k 59.38%→440k 54.75%)属S2数据shift(code/math↑web↓)·非训练故障 · 交付: reports/s2_training_health_check_zh.html + .json + pretrain/s2_health_check.py

> 📋 **SVG修复（15:20·12-10·用户令）· ✅ 完成** · 原报告依赖CDN Chart.js→无网白板 · 改纯Python内联SVG(make_svg_line_chart) · 3图(loss/grad/lr)全部SVG化·0外部依赖 · 原地覆盖 reports/s2_training_health_check_zh.html

> 📦 12-07~12-10 心跳已归档 → daily-memories/2026-12-{07,08,09,10}.md（训练 429350→441819 健康·L1 410k=59.00%→440k=54.75%·L2 410k=18.17%→440k=20.17%·**S1/S2重叠实测闭合 4.1850%**·拓扑变更 .29→.12 rank0 ✅·flash/blockwise FP8/torch2.8+cu129 ✅·P0-1 packing=100%）

> 📋 **#5300 心跳（13:24·12-07）· ✅ S1/S2 重叠.npy文档级实测任务闭合** · 实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · 逐类web 1.14%/code 0.07%/math 18.51% · vs #4221旧52.16%→降幅48.0pp · **交付**：reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html + pretrain/measure_s1s2_overlap_npy.py

## 进度快照（#570000 · 2026-12-22 15:37）· WAITING=0
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · iter≈570xxx · 0 skip/0 nan · **ckpt 570000 ✅ 已落盘(15:20)** · **L1 570k eval 进行中(GGUF DONE 15:21)** · **L2 570k autoq 已启动(15:24)** · 拓扑核验:master_addr=10.239.2.12·.12=node_rank0·.29=node_rank1·blockwise FP8·flash·WSD lr=1e-3 · next=572000 · **@560k L1 ✅60.75% / L2 ✅COMPLETE Avg=22.5%**（gsm8k 1.0%·math 7.0%·humaneval 28.0%·mbpp 5.0%·bbh 69.0%·mmlu 25.0%）
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html
**ETA（口径定稿 2026-12-07 用户令）**：≈ **2027-01-03** · 剩余 ~148,000 step × 7.9 s ≈ 13.5 天 · 旧口径 `2026-12-25` 作废

**L1 eval**：**@560k ✅ COMPLETE Avg=60.75%** · L1 trend:410k=59.00%→420k=59.38%→430k=56.38%→440k=54.75%→450k=58.25%→460k=60.00%→470k=61.50%→480k=60.75%→490k=58.50%→500k=60.25%→510k=60.62%→520k=59.50%→530k=59.50%→540k=60.50%→**550k=60.50%→560k=60.75%** · 540k逐集: arc_c=29/arc_e=63/boolq=73/hellaswag=54/obqa=41/piqa=76/sciq=85/wino=63 · **@570k eval 进行中(GGUF DONE 15:21)**

**L2 六集 eval（12-07令·每整万ckpt·limit=100）**：
- **@410k ✅ COMPLETE**: Avg=18.17% · gsm8k=8.0%·math=4.0%·humaneval=18.0%·mbpp=0.0%·bbh=57.0%·mmlu=22.0%
- **@420k ✅ COMPLETE**: Avg=21.0% · gsm8k=4.0%·math=4.0%·humaneval=24.0%·mbpp=2.0%·bbh=64.0%·mmlu=28.0%
- **@430k ✅ COMPLETE**: Avg=18.17% · gsm8k=1.0%·math=5.0%·humaneval=21.0%·mbpp=0.0%·bbh=60.0%·mmlu=22.0%
- **@440k ✅ COMPLETE**: Avg=20.17% · gsm8k=1.0%·math=3.0%·humaneval=29.0%·mbpp=2.0%·bbh=67.0%·mmlu=19.0%
- **@450k ✅ COMPLETE**: Avg=16.67% · gsm8k=2.0%·math=5.0%·humaneval=24.0%·mbpp=0.0%·bbh=41.0%·mmlu=28.0%
- **@460k ✅ COMPLETE**: Avg=21.0% · gsm8k=7.0%·math=4.0%·humaneval=26.0%·mbpp=2.0%·bbh=60.0%·mmlu=27.0%
- **@470k ✅ COMPLETE**: Avg=20.50% · gsm8k=4.0%·math=7.0%·humaneval=21.0%·mbpp=3.0%·bbh=60.0%·mmlu=28.0%
- **@480k ✅ COMPLETE**: Avg=22.67% · gsm8k=12.0%·math=6.0%·humaneval=28.0%·mbpp=2.0%·bbh=60.0%·mmlu=28.0%
- **@490k ✅ COMPLETE**: Avg=22.83% · gsm8k=8.0%·math=4.0%·humaneval=27.0%·mbpp=0.0%·bbh=70.0%·mmlu=28.0%
- **@500k ✅ COMPLETE**: Avg=15.0% · gsm8k=5.0%·math=3.0%·humaneval=19.0%·mbpp=0.0%·bbh=37.0%·mmlu=26.0%
- **@510k ✅ COMPLETE**: Avg=20.67% · gsm8k=8.0%·math=2.0%·humaneval=31.0%·mbpp=0.0%·bbh=51.0%·mmlu=32.0%
- **@520k ✅ COMPLETE**: Avg=21.83% · gsm8k=12.0%·math=4.0%·humaneval=35.0%·mbpp=4.0%·bbh=47.0%·mmlu=29.0%
- **@530k ✅ COMPLETE**: Avg=18.67% · gsm8k=4.0%·math=4.0%·humaneval=22.0%·mbpp=2.0%·bbh=58.0%·mmlu=22.0%
- **@540k ✅ COMPLETE**: Avg=22.67% · gsm8k=3.0%·math=3.0%·humaneval=26.0%·mbpp=3.0%·bbh=71.0%·mmlu=30.0%
- **@550k ✅ COMPLETE**: Avg=19.83% · gsm8k=5.0%·math=5.0%·humaneval=26.0%·mbpp=0.0%·bbh=50.0%·mmlu=33.0%（math OverflowError 已修 + 后台重跑，01:12:23 完成自再生 l2_summary.json）
- **@560k ✅ COMPLETE**: Avg=22.5% · gsm8k=1.0%·math=7.0%·humaneval=28.0%·mbpp=5.0%·bbh=69.0%·mmlu=25.0%（mmlu done@22:27:46·六集全落盘 `lm_eval_results/hf_iter_560000_l2/`）

**MiniCPM5-2B 参照线**（12-11令·llama.cpp·limit=100）：L1 Avg=66.12% / L2 Avg=58.50% · 交付: pretrain/minicpm5_2b_l1_l2_reference.json · 报告已含参照线虚线

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 监控训练健康·ckpt 570000 ✅已落盘(15:20)·L1 570k eval [5/6] 进行中·L2 570k autoq 进行中(GSM8K)·下个 ckpt 572000·无新令·例行巡检即可
