> 🔴 **用户令 · 2026-12-16 09:1x（最高优先 · 详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）**：**查自己模型 → ① 修 `.12` ops 中继 push ② 换 data 模型 glm-5.2→deepseek-v4-pro-cloud ③ 重启 data loop**。已闭环。

> ⚠️ **git 共享 index UU 残留（复发）**：vision 线 merge 残态会周期性留下 UU 未合并项（`MEMORY_VISION.md` / `daily-memories-vision/*`）。🚫 不碰别线 UU 文件、不 `reset`、不 `git add -A`、不 abort/continue 别线 rebase。**本线提交一律 worktree 隔离**：`git worktree add --detach /tmp/gitpush_pretrain origin/main` → cp 本线 2 文件 → `git add -- <本线白名单>` → commit → `git push origin HEAD:main` → `git worktree remove --force`。commit 前必查 `git diff --cached --name-only` 仅含本线文件。

> ⚠️ **git 事故档案（12-20~12-21，磁盘物理 0 丢失）**：① data wake1057 `06f6b58303` 误删 29465 文件（data 自推 restore，我不代推）；② posttrain wake2213 `336a56c85e` 误删 24452 文件（posttrain 已推 FIX `637a4066c9` 恢复）；③ **data #1333 `be6612b1f5`（12-21）误删 27239 文件**（含全部 run/ 下 MEMORY/TASK/loop 脚本/reports）→ **本线已自推 restore 210 文件（commit `e60b1a3939`，12-21 05:3x）**；其余各线（vision/harness/data/posttrain）自推自恢复；④ 共享树多次 stuck rebase / autostash 堆积 → 一律 worktree 隔离，🚫 动共享树 rebase/stash。

> **WAITING: 0**

> 📋 **心跳（04:33·12-24·例行巡检·无新令）**：训练健康·**0 nan/0 skip**（worker 末条 `iteration 586350/700000`@04:05:05·lm loss 1.4692·grad norm 0.091·LR 1.0e-3 WSD stable·master log 04:32 持续写 Step Time 7.77-8.50s·GPU 853-933 TFLOP/s/GPU）·**ckpt 586000 ✅ 已落盘@03:20**（`latest_checkpointed_iteration.txt`=586000·iter_0586000·下个 588000 ETA ~3.3h）·**iter ≈ 586560**（口径 8.0s/步·586350@04:05 后推 ~210 步）·hf_iter_580000 ✅（最新·滞后 1 ckpt）·L1 580k ✅ Avg=61.0% / L2 580k ✅ AVG=19.5%（L1/L2 autoq sleeping 待 590k 边界·距 590k ~3440 步≈7.6h）·进程全活 ppid=1：relay v2 693857(7.4d)/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411→torchrun 2003902(.12 rank0)+.29 worker 1995247·model pretrain+data 均 deepseek-v4-pro-cloud ✅·inbox 无新令（mtime 12-12 08:55·RUN 366·last_run_id.12=.17=366）·git 本地 behind 2（harness/data 别线提交）🚫不碰。

> 📋 **心跳（04:27·12-24·例行巡检·无新令）**：训练健康·**0 nan/0 skip**（worker 末条 `iteration 586350/700000`@04:05:05·lm loss 1.4692·grad norm 0.091·LR 1.0e-3 WSD stable·master log 04:26 持续写 Step Time 7.78-8.50s·GPU 853-932 TFLOP/s/GPU·tail 无 nan/skip 实际事件）·**ckpt 586000 ✅ 已落盘@03:20**（`latest_checkpointed_iteration.txt`=586000·iter_0586000·下个 588000 ETA ~3.3h）·**iter ≈ 586520**（口径 8.0s/步·586350@04:05 后推 ~170 步）·hf_iter_580000 ✅（最新·滞后 1 ckpt）·L1 580k ✅ Avg=61.0% / L2 580k ✅ AVG=19.5%（L1/L2 autoq sleeping 待 590k 边界·距 590k ~3480 步≈7.7h）·进程全活 ppid=1：relay v2 693857(7.4d)/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411→torchrun 2003902(.12 rank0)+.29 worker 1995247·model pretrain+data 均 deepseek-v4-pro-cloud ✅·inbox 无新令（mtime 12-12 08:55·RUN 366·last_run_id.12=.17=366）·git HEAD==origin/main 3a3494be26 ✅（0/0·无 pretrain 文件在途）🚫不碰。

> 📋 **心跳（04:22·12-24·例行巡检·无新令）**：训练健康·**0 nan/0 skip**（worker 末条 `iteration 586350/700000`@04:05:05·lm loss 1.4692·grad norm 0.091·LR 1.0e-3 WSD stable·master log 04:22 持续写 Step Time 7.78-8.50s·GPU 853-932 TFLOP/s/GPU·tail 无 nan/skip 实际事件）·**ckpt 586000 ✅ 已落盘@03:18**（`latest_checkpointed_iteration.txt`=586000·iter_0586000·下个 588000 ETA ~3.4h）·**iter ≈ 586460**（口径 8.0s/步·586350@04:05 后推 ~110 步）·hf_iter_580000 ✅（最新·滞后 1 ckpt）·L1 580k ✅ Avg=61.0% / L2 580k ✅ AVG=19.5%（L1/L2 autoq sleeping 待 590k 边界·距 590k ~3540 步≈7.9h）·进程全活 ppid=1：relay v2 693857(7.4d)/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411→torchrun 2003902(.12 rank0)+.29 worker 1995247·model pretrain+data 均 deepseek-v4-pro-cloud ✅·inbox 无新令（mtime 12-12 08:55·RUN 366·last_run_id.12=.17=366）·git HEAD==origin/main 94418b16be ✅（0/0·无 pretrain 文件在途）🚫不碰。

> 📋 **心跳（04:17·12-24·例行巡检·无新令）**：训练健康·**0 nan/0 skip**（worker 末条 `iteration 586350/700000`@04:05:05·lm loss 1.4692·grad norm 0.091·LR 1.0e-3 WSD stable·master log 04:16 持续写 Step Time 7.78-8.50s·GPU 853-932 TFLOP/s/GPU·tail-400 无 nan/skip 实际事件）·**ckpt 586000 ✅ 已落盘@03:20**（`latest_checkpointed_iteration.txt`=586000·iter_0586000·下个 588000 ETA ~3.5h）·**iter ≈ 586440**（口径 8.0s/步·586350@04:05 后推 ~90 步）·hf_iter_580000 ✅（最新·滞后 1 ckpt）·L1 580k ✅ Avg=61.0% / L2 580k ✅ AVG=19.5%（L1/L2 autoq sleeping 待 590k 边界·距 590k ~3560 步≈8h）·进程全活 ppid=1：relay v2 693857/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411→torchrun 2003902(.12 rank0)+.29 worker 1995247·model pretrain+data 均 deepseek-v4-pro-cloud ✅·inbox 无新令（mtime 12-12 08:55·RUN 366·last_run_id.12=.17=366）·git HEAD==origin/main ✅（0/0·无 pretrain 文件在途）🚫不碰。

> 📋 **心跳（04:12·12-24·例行巡检·无新令）**：训练健康·**0 nan/0 skip**（worker 末条 `iteration 586350/700000`@04:05:05·lm loss 1.4692·grad norm 0.091·LR 1.0e-3 WSD stable·master log 04:10 持续写 Step Time 7.65-8.52s·GPU 851-948 TFLOP/s/GPU）·**ckpt 586000 ✅ 已落盘@03:18**（`latest_checkpointed_iteration.txt`=586000·iter_0586000·下个 588000 ETA ~4.2h）·**iter ≈ 586390**（口径 8.0s/步）·hf_iter_580000 ✅（最新·滞后 1 ckpt）·L1 580k ✅ Avg=61.0% / L2 580k ✅ AVG=19.5%（autoq sleeping 待 590k 边界·距 590k ~3610 步≈8h）·进程全活 ppid=1：relay v2 693857(7.4d)/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411→torchrun 2003902(.12 rank0)+.29 worker 1995247·GPU .12 8卡 95-100%/75GB·model pretrain+data 均 deepseek-v4-pro-cloud ✅·inbox 无新令（mtime 12-12 08:55·RUN 366·last_run_id.12=.17=366）·git HEAD==origin/main 025abb0a63 ✅（0/0·无 pretrain 文件在途）🚫不碰。

> 📋 **心跳（04:06·12-24·例行巡检·无新令）**：训练健康·**0 nan/0 skip**（worker 末条 `iteration 586350/700000`@04:05:05·lm loss 1.469·grad norm 0.091·LR 1.0e-3 WSD stable·master log 持续写 Step Time 7.65-8.52s·GPU 851-948 TFLOP/s/GPU）·**ckpt 586000 ✅ 已落盘**（`latest_checkpointed_iteration.txt`=586000·iter_0586000·下个 588000 ETA ~4.2h）·hf_iter_580000 ✅（最新·滞后 1 ckpt）·L1 580k ✅ Avg=61.0% / L2 580k ✅ AVG=19.5%（L1/L2 autoq sleeping 待 590k 边界·当前 586350 距 590k ~3650 步≈8h）·进程全活 ppid=1：relay v2 693857/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411→torchrun 2003902(.12 rank0)+.29 worker 1995247·model pretrain+data 均 deepseek-v4-pro-cloud ✅·inbox 无新令（mtime 12-12 08:55·RUN 366·last_run_id.12=.17=366）·git HEAD==origin/main b49503b93d ✅（0/0·无 pretrain 文件在途）🚫不碰·⚠️ 观察：relay v2 log 有 2 处历史 `Bus error (core dumped)`（git fetch/reset·12-17/12-19·进程仍活 ppid=1·记待观察）。

> 📋 **心跳（03:58·12-24·例行巡检·无新令）**：训练健康·**0 nan/0 skip**（master log 03:56 持续写 Step Time 7.82-8.52s·GPU 851-927 TFLOP/s/GPU·tail-400 无 nan/skip/error 实际事件）·**ckpt 586000 ✅ 已落盘@03:20**（`checkpoints/latest_checkpointed_iteration.txt`=586000·iter_0586000·下个 588000 ETA ~4.2h）·**iter ≈ 586310**（口径 8.0s/步·worker 末条 585640@02:29:30 后推 ~670 步）·hf_iter_580000 ✅·L1 580k ✅ Avg=61.0% / L2 580k ✅ AVG=19.5%（L1/L2 autoq sleeping 待 590k 边界）·进程全活 ppid=1：relay v2 693857/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411→torchrun 2003902(.12 rank0)+.29 worker 1995247·GPU .12 8卡 100%(卡6 75%)/75GB·model pretrain+data 均 deepseek-v4-pro-cloud ✅·inbox 无新令（mtime 12-12 08:55·RUN 366·last_run_id.12=.17=366）·git HEAD==origin/main 72e5a442dc ✅（本地改动均为别线在途，无 pretrain 文件）🚫不碰。

> 📋 **心跳（03:54·12-24·例行巡检·无新令）**：训练健康·**0 nan/0 skip**（master log 03:54 持续写 Step Time 7.82-8.39s·GPU 863-927 TFLOP/s/GPU·tail-400 无任何 nan/skip 实际事件·仅配置字符串）·**ckpt 586000 ✅ 已落盘@03:20**（`latest_checkpointed_iteration.txt`=586000·iter_0586000·下个 588000 ETA ~4.3h）·**iter ≈ 586280**（worker 末条 585640@02:29:30 后推 ~640 步·口径 8.0s/步）·hf_iter_580000 ✅·L1 580k ✅ Avg=61.0% / L2 580k ✅ AVG=19.5%（L1/L2 autoq sleeping 待 590k 边界）·进程全活 ppid=1：relay v2 693857/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411→torchrun 2003902(.12 rank0)+.29 worker 1995247·GPU .12 8卡 93-100%/75GB·model pretrain+data 均 deepseek-v4-pro-cloud ✅·inbox 无新令（mtime 12-12 08:55·RUN 366·last_run_id.12=.17=366）·git HEAD==origin/main f68b417ec1 ✅（本地改动均为别线在途 posttrain/vision/harness，无 pretrain 文件）🚫不碰。

> 📋 **心跳（03:50·12-24·例行巡检·无新令）**：训练健康·**0 nan/0 skip**（master log 03:50 持续写 Step Time 7.65-8.52s·GPU 851-948 TFLOP/s/GPU·`successfully saved checkpoint 586000` 已确认·nan/skip 仅配置字符串 check_for_nan_in_grad/window_attn_skip_freq·无实际事件）·**ckpt 586000 ✅ 已落盘@03:20**（`latest_checkpointed_iteration.txt`=586000·iter_0586000·下个 588000 ETA ~4.4h）·**iter ≈ 586250**（口径 8.0s/步·586200@03:43 后推 ~50 步）·hf_iter_580000 ✅·L1 580k ✅ Avg=61.0% / L2 580k ✅ AVG=19.5%（L1/L2 autoq sleeping 待 590k 边界）·进程全活 ppid=1：relay v2 693857/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411→torchrun 2003902(.12 rank0)+.29 worker 1995247·GPU .12 8卡 100%/75GB·model pretrain+data 均 deepseek-v4-pro-cloud ✅·inbox 无新令（mtime 12-12 08:55·RUN 366·last_run_id.12=.17=366）·git HEAD==origin/main 97a21ae163 ✅（无 pretrain 文件在途）🚫不碰。

> 📋 **心跳（03:43·12-24·例行巡检·无新令）**：训练健康·**0 nan/0 skip**（master log 03:44 持续写 Step Time 7.65-8.52s·GPU 851-948 TFLOP/s/GPU·`successfully saved checkpoint 586000` 已确认·nan/skip 仅配置字符串 check_for_nan_in_grad/window_attn_skip_freq·无实际事件）·**ckpt 586000 ✅ 已落盘@03:20**（`latest_checkpointed_iteration.txt`=586000·iter_0586000·下个 588000 ETA ~4.4h）·**iter ≈ 586200**（口径 8.0s/步·worker 末条 585640@02:29:30 后推 ~560 步）·hf_iter_580000 ✅·L1 580k ✅ Avg=61.0% / L2 580k ✅ AVG=19.5%（L1/L2 autoq sleeping 待 590k 边界）·进程全活 ppid=1：relay v2 693857/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411→torchrun 2003902(.12 rank0)+.29 worker 1995247·GPU .12 8卡 100%/75GB·model pretrain+data 均 deepseek-v4-pro-cloud ✅·inbox 无新令（mtime 12-12 08:55·RUN 366·last_run_id.12=.17=366）·git HEAD==origin/main f8379855 ✅（无 pretrain 文件在途）🚫不碰。

> 📋 **心跳（03:39·12-24·例行巡检·无新令）**：训练健康·**0 nan/0 skip**（master log 03:36 持续写 Step Time 7.65-8.19s·GPU 885-948 TFLOP/s/GPU·`successfully saved checkpoint 586000` 已确认·nan/skip 仅配置字符串·无实际事件）·**ckpt 586000 ✅ 已落盘@03:20**（`latest_checkpointed_iteration.txt`=586000·iter_0586000·下个 588000 ETA ~4.4h）·**iter ≈ 586150**（口径 7.9s/步）·hf_iter_580000 ✅·L1 580k ✅ Avg=61.0% / L2 580k ✅ AVG=19.5%（L1/L2 autoq sleeping 待 590k 边界）·进程全活 ppid=1：relay v2 693857(7.4d)/data loop 3569874 deepseek✅/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411→torchrun 2003902(.12 rank0)+.29 worker 活跃·**GPU .12 8卡 100%/75GB·.29 8卡 94-100%/75GB**·model pretrain+data 均 deepseek-v4-pro-cloud ✅·inbox 无新令（mtime 12-12 08:55·RUN 366·last_run_id.12=.17=366）·git HEAD==origin/main 1194808e2a ✅（无 pretrain 文件在途）🚫不碰。

> 📦 03:28·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 03:24·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 03:15·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 03:0x·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 02:53·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 02:45·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 02:41·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 02:28·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 02:24·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 02:17·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 02:02·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 02:07·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 02:14·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 01:46·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 01:41·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 01:34·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 01:28·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 01:22·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 01:18·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 01:14·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 00:48·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 00:45·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 00:32·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 00:28·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 00:25·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 00:00·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 12-23 23:56 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 23:46 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 23:37 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 23:26 + 23:22 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 23:15 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 22:45 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 22:55 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📋 **心跳（23:09·12-23·例行巡检·无新令）**：训练健康·**0 nan/0 skip**（master log 23:08 持续写 Step Time 7.68-8.72s·GPU 831-944 TFLOP/s/GPU·日志 8 处 nan/skip 均为配置字符串 skipping initialization/check_for_nan_in_grad 等·无实际事件）·**iter ≈ 584125**（584000 save 22:53 后继续·口径 7.85s/步）·**ckpt 584000 ✅ 已落盘**（`latest_checkpointed_iteration.txt`=584000·iter_0584000·successfully saved checkpoint 584000·下个 586000 ETA ~4.3h）·**L1 580k ✅ Avg=61.0%**·**L2 580k ✅ 六集全 DONE AVG=19.5%**（L1/L2 下轮 590k 边界·autoq sleeping 待命）·hf ckpt hf_iter_580000 ✅·进程全活 ppid=1：relay v2 693857(7d)/data loop 3569874 deepseek✅(子 opencode 347903 本轮刚唤醒)/pretrain loop 2403755/L1 autoq 1288663/L2 autoq 2611414/train.sh 1987411(torchrun rank0 2003902 .12 + .29 ssh worker 1995247)·GPU .12 8卡全 100%/75GB·inbox 无新令（mtime 12-12 08:55·RUN 366·last_run_id.12=.17=366）·本地未提交均为别线在途（posttrain/vision/harness 等）🚫不碰。

> 📦 12-23 23:02 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 22:33 例行巡检心跳已归档 → daily-memories/2026-12-23.md
> 📦 12-23 22:17 例行巡检心跳已归档 → daily-memories/2026-12-23.md
> 📦 12-23 22:13 例行巡检心跳已归档 → daily-memories/2026-12-23.md
> 📦 12-23 22:0x 例行巡检心跳已归档 → daily-memories/2026-12-23.md
> 📦 12-23 21:31 例行巡检心跳已归档 → daily-memories/2026-12-23.md
> 📦 12-23 21:28 例行巡检心跳已归档 → daily-memories/2026-12-23.md
> 📦 12-23 20:54 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 20:41 + 20:27 + 20:22 + 20:17 + 20:08 + 19:57 + 19:45 + 19:4x + 19:3x + 19:2x + 19:1x + 19:0x + 18:5x + 18:44 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 18:39 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 18:26 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 17:53 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 17:37 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 17:16 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 16:53 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 16:42 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 16:37 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 16:33 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 16:28 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 16:23 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 15:5x 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 15:3x 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 15:1x 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 15:13 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 15:0x 例行巡检心跳已归档 → daily-memories/2026-12-23.md

> 📦 12-23 14:5x 例行巡检心跳已归档 → daily-memories/2026-12-23.md（无新令·训练健康 580180·0 nan/0 skip·ckpt 580000 ✅·L1 580k GGUF DONE 14:06 eval 进行中·L2 570k DONE AVG 21.50%·全进程 ppid=1 健康）

> 📦 12-23 14:0x 例行巡检心跳已归档 → daily-memories/2026-12-23.md（无新令·训练健康 579730·0 nan/0 skip·master log 写 step 到 14:02·ckpt 578000 ✅·580000 save 触发中·L1 570k 58.75%·L2 570k gsm8k✅2.0%·math✅2.0%·humaneval✅29.0% DONE·mbpp 80/100 0% 进行中·全进程 ppid=1 健康）
> 📦 12-23 12:2x~13:3x 例行巡检心跳已归档 → daily-memories/2026-12-23.md（均无新令·训练健康 579040→579730·0 nan/0 skip·ckpt 578000 ✅·L1 570k 58.75%·L2 570k gsm8k✅2.0%·math✅2.0%·humaneval 2/100→29/100 DONE·全进程 ppid=1 健康）

> 📦 12-23 10:25~08:46 例行巡检心跳已归档 → daily-memories/2026-12-23.md（均无新令·训练健康 577080→578390·0 nan/0 skip·ckpt 578000 ✅·L1 570k 58.75%·L2 570k gsm8k 91→99/100→DONE 2.0%·全进程 ppid=1 健康）






> 📦 12-23 05:08~08:37 例行巡检心跳已归档 → daily-memories/2026-12-23.md（均无新令·训练健康 576310→577080·0 nan/0 skip·lm loss 1.46-1.48·step 7.7-8.5s·ckpt 576000 ✅·L1 570k 58.75%·L2 570k gsm8k 77→85/100 推进中·relay v2 693857/data loop 3569874 deepseek/L1 autoq 1288663/L2 autoq 2611414/train.sh+torchrun(.12 rank0)+.29 worker 全活 ppid=1）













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

## 进度快照（#586000 已落盘 · 2026-12-24 04:06）· WAITING=0
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · iter≈**586350**(step 7.65-8.52s) · 0 skip/0 nan · **ckpt 586000 ✅ 已落盘(03:20·checkpoints/iter_0586000)** · **L1 580k eval ✅ COMPLETE Avg=61.0%** · **L2 580k autoq ✅ 六集全 DONE AVG=19.5%：gsm8k 5.0% · math 8.0% · humaneval 20.0% · mbpp 0.0% · bbh 56.0% · mmlu 28.0%** · 拓扑核验:master_addr=10.239.2.12·.12=node_rank0·.29=node_rank1·blockwise FP8·flash·WSD lr=1e-3 · next=588000（ETA ~4.2h） · **@570k L2 ✅COMPLETE Avg=21.50%**
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html
**ETA（口径定稿 2026-12-07 用户令）**：≈ **2027-01-03** · 剩余 ~148,000 step × 7.9 s ≈ 13.5 天 · 旧口径 `2026-12-25` 作废

**L1 eval**：**@580k ✅ COMPLETE(15:32:26) Avg=61.0%** · L1 trend:410k=59.00%→420k=59.38%→430k=56.38%→440k=54.75%→450k=58.25%→460k=60.00%→470k=61.50%→480k=60.75%→490k=58.50%→500k=60.25%→510k=60.62%→520k=59.50%→530k=59.50%→540k=60.50%→550k=60.50%→560k=60.75%→570k=58.75%→**580k=61.0%** · 580k逐集: arc_c=34/arc_e=68/boolq=67/hellaswag=53/obqa=40/piqa=76/sciq=87/wino=63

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
- **@570k ✅ COMPLETE**: Avg=21.50% · gsm8k=2.0%·math=2.0%·humaneval=29.0%·mbpp=0.0%·bbh=66.0%·mmlu=30.0%
- **@580k ✅ COMPLETE**: Avg=19.5% · gsm8k=5.0%·math=8.0%·humaneval=20.0%·mbpp=0.0%·bbh=56.0%·mmlu=28.0%（六集全 DONE@20:10 落盘 `lm_eval_results/hf_iter_580000_l2/`）

**MiniCPM5-2B 参照线**（12-11令·llama.cpp·limit=100）：L1 Avg=66.12% / L2 Avg=58.50% · 交付: pretrain/minicpm5_2b_l1_l2_reference.json · 报告已含参照线虚线

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 监控训练健康·iter≈586200·ckpt 586000 ✅已落盘·L1 580k ✅ Avg=61.0%·L2 580k ✅六集全 DONE AVG=19.5%·下个 ckpt 588000（ETA ~4.4h）（L1/L2 下轮 590k 边界）·无新令·例行巡检即可·git 本线走 worktree 隔离提交
