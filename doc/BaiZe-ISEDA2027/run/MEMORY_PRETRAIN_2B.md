> 🔴 **用户令 · 2026-12-16 09:1x（最高优先 · 详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）**：**查自己模型 → ① 修 `.12` ops 中继 push ② 换 data 模型 glm-5.2→deepseek-v4-pro-cloud ③ 重启 data loop**。已闭环。

> ⚠️ **git 共享 index UU 残留（复发）**：vision 线 merge 残态会周期性留下 UU 未合并项（`MEMORY_VISION.md` / `daily-memories-vision/*`）。🚫 不碰别线 UU 文件、不 `reset`、不 `git add -A`、不 abort/continue 别线 rebase。**本线提交一律 worktree 隔离**：`git worktree add --detach /tmp/gitpush_pretrain origin/main` → cp 本线 2 文件 → `git add -- <本线白名单>` → commit → `git push origin HEAD:main` → `git worktree remove --force`。commit 前必查 `git diff --cached --name-only` 仅含本线文件。

> ⚠️ **git 事故档案（12-20~12-21，磁盘物理 0 丢失）**：① data wake1057 `06f6b58303` 误删 29465 文件（data 自推 restore，我不代推）；② posttrain wake2213 `336a56c85e` 误删 24452 文件（posttrain 已推 FIX `637a4066c9` 恢复）；③ **data #1333 `be6612b1f5`（12-21）误删 27239 文件**（含全部 run/ 下 MEMORY/TASK/loop 脚本/reports）→ **本线已自推 restore 210 文件（commit `e60b1a3939`，12-21 05:3x）**；其余各线（vision/harness/data/posttrain）自推自恢复；④ 共享树多次 stuck rebase / autostash 堆积 → 一律 worktree 隔离，🚫 动共享树 rebase/stash。

> **WAITING: 0**

> 📋 **心跳（09:46·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0·lr 1e-3·consumed 147732480·master log Step Time 活跃到 09:45·7.80-8.25s·GPU 878-929 TFLOP/s/GPU)·batch 256·当前 iter≈**5783xx**(577080@07:30 后持续 ~8s/step 推算 ~5783xx)·**ckpt 578000 ✅ 已落盘**(latest_checkpointed_iteration.txt=578000·iter_0578000 在盘 09:45)·next 580000·L1 570k ✅ COMPLETE Avg=58.75%(autoq sleeping 等 580k·skip already evaluated)·L2 570k gsm8k **[96/100] acc 2.1%**(CPU ~680-742s/题·pred 恒退化=560k 同款·非新故障·run.log mtime 09:39)·进程全活 ppid=1：relay v2 693857(6d14h·state=366·健康)/data loop 3569874 deepseek✅(config 行30)/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无新令(mtime 12-12 08:55 未变·RUN 366 已 SKIP)·git HEAD==origin/main 0/0·别线在途文件不碰(MEMORY_DATA/POSTTRAIN/VISION 均他线 M/D)。

> 📋 **心跳（09:5x·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0·master log Step Time 活跃到 09:40·7.84-8.25s·GPU 878-925 TFLOP/s/GPU)·batch 256·当前 iter≈**5782xx**(577080@07:30 后持续 ~8s/step 推算 ~5782xx)·**ckpt 578000 ✅ 已落盘**(latest_checkpointed_iteration.txt=578000·iter_0578000 在盘)·next 580000·L1 570k ✅ COMPLETE Avg=58.75%(autoq sleeping 300s 等 580k·skip already evaluated)·L2 570k gsm8k **[96/100] acc 2.1%**(CPU ~680-750s/题·pred 恒退化=560k 同款·非新故障·autoq.log 活跃 09:40)·进程全活 ppid=1：relay v2 693857(6d14h·state=366·健康)/data loop 3569874 deepseek✅(config 行30)/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无新令(mtime 12-12 08:55 未变·RUN 366 已 SKIP)·git HEAD==origin/main 0/0·别线在途文件不碰(MEMORY_POSTTRAIN/VISION/HARNESS 均他线 M/D)。

> 📋 **心跳（09:4x·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0·lr 1e-3·consumed 147732480·master log Step Time 活跃到 09:31·7.84-8.33s·GPU 870-924 TFLOP/s/GPU)·batch 256·当前 iter≈**5781xx**(577080@07:30 后持续 ~8s/step 推算 ~5781xx)·**ckpt 578000 ✅ 已落盘**(latest_checkpointed_iteration.txt=578000·iter_0578000 在盘 09:3x)·next 580000·L1 570k ✅ COMPLETE Avg=58.75%(autoq sleeping 300s 等 580k·skip already evaluated)·L2 570k gsm8k **[95/100] acc 2.1%**(CPU ~680-750s/题·pred 恒退化=560k 同款·非新故障·autoq.log 活跃 09:31)·进程全活 ppid=1：relay v2 693857(6d14h·state=366·健康)/data loop 3569874 deepseek✅(config 行30)/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无新令(mtime 12-12 08:55 未变·RUN 366 已 SKIP)·git HEAD==origin/main 0/0·别线在途文件不碰(MEMORY_POSTTRAIN/VISION/HARNESS 均他线 M/D)。

> 📋 **心跳（09:3x·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0·lr 1e-3·consumed 147732480·master log Step Time 活跃到 09:25·7.84-8.27s·GPU 877-924 TFLOP/s/GPU)·batch 256·当前 iter≈**5780xx**(577080@07:30 后持续 ~8s/step 推算 ~5780xx)·**ckpt 576000 ✅ 已落盘**(/nas_train/.../checkpoints/latest_checkpointed_iteration.txt=576000·iter_0576000 在盘)·next 578000·L1 570k ✅ COMPLETE Avg=58.75%(autoq sleeping 300s 等 580k·skip already evaluated)·L2 570k gsm8k **[94/100] acc 2.1%**(CPU ~480-750s/题·pred 恒退化=560k 同款·非新故障·autoq.log 活跃)·进程全活 ppid=1：relay v2 693857(6d14h·state=366·健康)/data loop 3569874 deepseek✅(config 行30)/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无新令(mtime 12-12 08:55 未变·RUN 366 已 SKIP)·git HEAD==origin/main 0/0·别线在途文件不碰(MEMORY_POSTTRAIN/VISION/HARNESS 均他线 M/D)。

> 📋 **心跳（09:2x·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0·master log Step Time 活跃到 09:22 持续 stepping·7.84-8.30s·GPU 873-925 TFLOP/s/GPU)·batch 256·当前 iter≈**5780xx**(577080@07:30 后持续 ~8.2s/step 推算 ~5779xx)·**ckpt 576000 ✅ 已落盘**(/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/checkpoints/latest_checkpointed_iteration.txt=576000·iter_0576000 在盘)·next 578000(即将落盘)·.12 8卡全 95-100% ~75GB·L1 570k ✅ COMPLETE Avg=58.75%(autoq 等 580k·sleeping 300s·skip already evaluated)·L2 570k gsm8k **[94/100] acc 2.1%**(CPU ~480-750s/题·pred 恒退化=560k 同款·非新故障·autoq.log 活跃)·进程全活 ppid=1：relay v2 693857(6d14h·state=366·健康)/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无新令(mtime 12-12 08:55 未变·RUN 366 已 SKIP)·git HEAD==origin/main 0/0·别线在途文件不碰(MEMORY_POSTTRAIN/VISION/HARNESS 均他线 M/D)。

> 📋 **心跳（09:1x·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0·master log Step Time 活跃到 09:12·7.78-8.36s·GPU 867-932 TFLOP/s/GPU)·batch 256·当前 iter≈**5780xx**(577080@07:30 后持续 stepping·master/worker log mtime 09:12)·**ckpt 576000 ✅ 已落盘**(latest_checkpointed_iteration.txt=576000·iter_0576000 在盘 05:05)·next 578000·L1 570k ✅ COMPLETE Avg=58.75%(autoq 等 580k·sleeping 300s·skip already evaluated)·L2 570k gsm8k **[93/100] acc 2.2%**(CPU ~480-750s/题·pred 恒退化=560k 同款·非新故障·autoq.log 活跃 09:05)·进程全活 ppid=1：relay v2 693857(6d14h·state=366·健康)/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无新令(mtime 12-12 08:55 未变·RUN 366 已 SKIP)·git HEAD==origin/main 0/0·别线在途文件不碰。

> 📋 **心跳（09:07·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0·lr 1e-3·consumed 147732480·master log Step Time 活跃到 09:07·7.78-8.36s·GPU 867-932 TFLOP/s/GPU)·batch 256·当前 iter≈**5778xx**(577080@07:30 后持续 stepping)·**ckpt 576000 ✅ 已落盘**(latest_checkpointed_iteration.txt=576000·iter_0576000 在盘 05:05)·next 578000·L1 570k ✅ COMPLETE Avg=58.75%(autoq 等 580k)·L2 570k gsm8k **[93/100] acc 2.2%**(CPU ~480-750s/题·pred 恒退化=560k 同款·非新故障·autoq.log 活跃 09:05·推进中)·进程全活 ppid=1：relay v2 693857(6d14h·state=366·健康)/data loop 3569874 deepseek✅(config 行30)/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无新令(mtime 12-12 08:55 未变·RUN 366 已 SKIP)·git HEAD==origin/main 3b19519cb 0/0·别线在途文件不碰(MEMORY_POSTTRAIN/VISION 等 M/D 均他线)。

> 📋 **心跳（09:02·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0·master log Step Time 活跃到 08:59·7.71-8.38s·GPU 865-940 TFLOP/s/GPU)·batch 256·当前 iter≈**5778xx**(577080@07:30 后持续 stepping·master/worker log mtime 08:59)·**ckpt 576000 ✅ 已落盘**(latest_checkpointed=576000·iter_0576000 在盘 05:05)·next 578000·L1 570k ✅ COMPLETE Avg=58.75%(autoq 等 580k)·L2 570k gsm8k **[92/100] acc 2.2%**(CPU ~482-813s/题·pred 恒退化=560k 同款·非新故障·autoq.log 活跃 08:53)·进程全活 ppid=1：relay v2 693857(6d14h·state=366·健康)/data loop 3569874 deepseek✅(config 行30)/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无新令(mtime 12-12 08:55 未变·RUN 366 已 SKIP)·git HEAD==origin/main 4c74d2e5 0/0·无 index.lock(3 陈旧 stash.lock 不碰)·别线在途文件不碰。

> 📋 **心跳（08:55·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0·master log Step Time 活跃到 08:55·7.71-8.29s·GPU 880-941 TFLOP/s/GPU)·batch 256·当前 iter≈**5778xx**·**ckpt 576000 ✅ 已落盘**(latest_checkpointed=576000)·next 578000·L1 570k ✅ COMPLETE Avg=58.75%(autoq 等 580k)·L2 570k gsm8k **[92/100] acc 2.2%**(CPU ~480-750s/题·pred 恒退化=560k 同款·非新故障·run.log 活跃)·进程全活 ppid=1：relay v2 693857(健康)/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master)+.29 ssh worker·inbox 无新令(mtime 12-12 08:55 未变·RUN 366 已 SKIP)·git HEAD==origin/main fd0cd320 0/0·别线在途文件不碰。

> 📋 **心跳（08:5x·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0·master log Step Time 活跃到 08:49·7.91-8.29s·GPU 875-917 TFLOP/s/GPU)·batch 256·当前 iter≈**5778xx**(577080@07:30 后持续 stepping)·**ckpt 576000 ✅ 已落盘**(checkpoints/latest_checkpointed_iteration.txt=576000·iter_0576000@05:05)·next 578000·L1 570k ✅ COMPLETE Avg=58.75%(autoq 等 580k)·L2 570k gsm8k **[91/100] acc 2.2%**(CPU ~480-750s/题·pred 恒退化=560k 同款·非新故障·run.log 活跃 08:40·推进中)·进程全活 ppid=1：relay v2 693857(健康)/data loop 3569874 deepseek✅(config 行30)/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无新令(mtime 12-12 08:55 未变·RUN 366 已 SKIP)·git HEAD==origin/main e9076ca6 0/0·别线在途文件不碰。

> 📋 **心跳（08:46·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lr 1.000000E-03·consumed 147732480·master log Step Time 活跃到 08:44·7.83-8.46s·GPU 857-925 TFLOP/s/GPU)·batch 256·.12 8卡全 100% ~75GB·**ckpt 576000 ✅ 已落盘**(latest_checkpointed=576000)·next 578000·L1 570k ✅ COMPLETE Avg=58.75%(autoq 等 580k)·L2 570k gsm8k 推进中(pred 恒退化=560k 同款·非新故障)·进程全活 ppid=1：relay v2 693857(6d14h·state=366·健康)/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无新令(mtime 12-12 08:55 未变·RUN 366 已 SKIP)·git fetch 干净 HEAD=origin/main·别线在途文件不碰。

> 📋 **心跳（08:37·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0·master log Step Time 活跃到 08:37·7.83-8.38s·GPU 865-925 TFLOP/s/GPU)·batch 256·当前 iter≈**5776xx**·**ckpt 576000 ✅ 已落盘**(latest_checkpointed=576000·iter_0576000 在盘)·next 578000·L1 570k ✅ COMPLETE Avg=58.75%(autoq 等 580k)·L2 570k gsm8k **[90/100] acc 2.2%**(CPU ~480-813s/题·pred 恒退化=560k 同款·非新故障·推进中)·进程全活 ppid=1：relay v2 693857/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无新令(inbox mtime 12-12 08:55 未变·RUN 366 已 SKIP)·git HEAD=origin/main 0/0。

> 📋 **心跳（08:30·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0·master log Step Time 活跃到 08:28)·step 7.83-8.46s·GPU 857-926 TFLOP/s/GPU·batch 256·当前 iter≈**5775xx**(577080@07:30 后持续 stepping)·**ckpt 576000 ✅ 已落盘**(latest_checkpointed=576000·iter_0576000 在盘)·next 578000·L1 570k ✅ COMPLETE Avg=58.75%(autoq 等 580k)·L2 570k gsm8k **[90/100] acc 2.2%**(CPU ~480-813s/题·pred 恒退化=560k 同款·非新故障·推进中·run.log mtime 08:28)·进程全活 ppid=1：relay v2 693857(6d13h·state=366·健康)/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无 .12 新令(inbox mtime 12-12 08:55 未变·RUN 366=.17 已 SKIP)·git HEAD=origin/main 0 behind/0 ahead·别线在途文件不碰(worktree 隔离提交)。

> 📋 **心跳（08:13·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0·master/worker log mtime 08:13 持续 stepping)·step 7.83-8.31s·GPU 872-926 TFLOP/s/GPU·batch 256·当前 iter≈**5774xx**(577080@07:30 后持续 stepping)·**ckpt 576000 ✅ 已落盘**(latest_checkpointed=576000·iter_0576000 在盘)·next 578000·L1 570k ✅ COMPLETE Avg=58.75%(autoq 等 580k)·L2 570k gsm8k **[88/100] acc 2.3%**(CPU ~660-770s/题·pred 恒退化=560k 同款·非新故障·推进中·run.log mtime 08:08)·进程全活 ppid=1：relay v2 693857(6d13h·state=366·健康)/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无 .12 新令(inbox mtime 12-12 08:55 未变·RUN 366=.17 已 SKIP)·git HEAD=origin/main 0 behind·无 UU/无 index.lock(别线在途文件不碰)。

> 📋 **心跳（08:0x·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0)·step 7.83-8.31s·GPU 872-925 TFLOP/s/GPU·batch 256·当前 iter≈**5774xx**(577080@07:30 后持续 stepping·master log Step Time 活跃到 08:05)·**ckpt 576000 ✅ 已落盘**(latest_checkpointed=576000)·next 578000·L1 570k ✅ COMPLETE Avg=58.75%(autoq 等 580k)·L2 570k gsm8k **[87/100] acc 2.3%**(CPU ~658-790s/题·pred 恒退化=560k 同款·非新故障·推进中)·进程全活 ppid=1：relay v2 693857/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无 .12 新令(inbox mtime 12-12 08:55 未变)·git HEAD=origin/main 0 behind/0 ahead·无 UU/无 index.lock(别线在途文件不碰)。

> 📋 **心跳（07:58·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**(worker log 07:30:47 iter 577080/700000·lm loss 1.4637·grad norm 0.089·skipped=0·nan=0·worker log mtime 07:58 活跃)·step 7.83-8.37s·GPU 866-926 TFLOP/s/GPU·.12 8卡全 100% ~75GB·batch 256·当前 iter≈**5773xx**(577080@07:30 后持续 stepping·master log mtime 07:58)·**ckpt 576000 ✅ 已落盘**(latest_checkpointed=576000·iter_0576000/0574000/0572000/0570000 在盘)·next 578000·L1 570k ✅ COMPLETE Avg=58.75%(autoq 等 580k·sleeping 300s)·L2 570k gsm8k **[87/100] acc 2.3%**(CPU ~658-790s/题·pred 恒退化=560k 同款·非新故障·推进中)·进程全活 ppid=1：relay v2 693857(6d15h·state=366·健康)/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411+torchrun rank0 2003902(.12 master 10.239.2.12)+.29 ssh worker 1995247·inbox 无 .12 新令(inbox mtime 12-12 08:55 未变·RUN 366 已 SKIP)·git HEAD=origin/main 0 behind/0 ahead·无 UU/无 index.lock(3 陈旧 stash.lock 不碰·别线在途文件不碰)。

> 📦 12-23 05:08~07:43 例行巡检心跳已归档 → daily-memories/2026-12-23.md（均无新令·训练健康 576310→577080·0 nan/0 skip·lm loss 1.46-1.48·step 7.7-8.5s·ckpt 576000 ✅·L1 570k 58.75%·L2 570k gsm8k 77→85/100 推进中·relay v2 693857/data loop 3569874 deepseek/L1 autoq 1288663/L2 autoq 2611414/train.sh+torchrun(.12 rank0)+.29 worker 全活 ppid=1）













> 📦 12-22 23:52 心跳已归档（见 daily-memories/2026-12-22.md 尾部；本轮 00:0x 续上）

> 📦 12-22 20:32~23:14 例行巡检心跳已归档 → daily-memories/2026-12-22.md（均无新令·训练健康·worker 末次 572750·0 nan/0 skip·ckpt 572000 ✅·L1 570k 58.75%·L2 570k gsm8k 推进中·relay/data/autoq 全活 ppid=1）

> 📦 12-22 14:57~17:35 例行巡检心跳已归档 → daily-memories/2026-12-22.md（均无新令·训练健康 iter 569xxx→570490(末次日志)→~570970 推算·0 nan/0 skip·ckpt 570000 ✅·L1 570k eval ✅ COMPLETE Avg=58.75%·L2 570k gsm8k 进行中·relay/data/autoq 全活 ppid=1）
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

## 进度快照（#580000 待落盘 · 2026-12-23 09:34）· WAITING=0
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · iter≈**5781xx**(worker log 07:30:47 iter 577080·master log Step Time 活跃到 09:31·step 7.84-8.33s) · 0 skip/0 nan · lm loss 1.4637 · grad norm 0.089 · **ckpt 578000 ✅ 已落盘(latest_checkpointed_iteration.txt=578000·iter_0578000 在盘 09:3x)** · **L1 570k eval ✅ COMPLETE Avg=58.75%** · **L2 570k autoq 进行中(gsm8k [95/100] acc 2.1%·pred恒退化=560k同款·非新故障)** · 拓扑核验:master_addr=10.239.2.12·.12=node_rank0·.29=node_rank1·blockwise FP8·flash·WSD lr=1e-3 · next=580000 · **@560k L1 ✅60.75% / L2 ✅COMPLETE Avg=22.5%**（gsm8k 1.0%·math 7.0%·humaneval 28.0%·mbpp 5.0%·bbh 69.0%·mmlu 25.0%）
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html
**ETA（口径定稿 2026-12-07 用户令）**：≈ **2027-01-03** · 剩余 ~148,000 step × 7.9 s ≈ 13.5 天 · 旧口径 `2026-12-25` 作废

**L1 eval**：**@570k ✅ COMPLETE(17:29) Avg=58.75%** · L1 trend:410k=59.00%→420k=59.38%→430k=56.38%→440k=54.75%→450k=58.25%→460k=60.00%→470k=61.50%→480k=60.75%→490k=58.50%→500k=60.25%→510k=60.62%→520k=59.50%→530k=59.50%→540k=60.50%→550k=60.50%→560k=60.75%→**570k=58.75%** · 570k逐集: arc_c=32/arc_e=63/boolq=64/hellaswag=52/obqa=40/piqa=76/sciq=85/wino=58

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

**下一步**: 监控训练健康·ckpt 578000 ✅已落盘·L1 570k ✅COMPLETE Avg=58.75%·L2 570k autoq 进行中(gsm8k [95/100]·pred恒退化=560k同款·非新故障)·下个 ckpt 580000·L1 580k 待 autoq 触发(等 580k 落盘)·无新令·例行巡检即可·git 本线走 worktree 隔离提交
