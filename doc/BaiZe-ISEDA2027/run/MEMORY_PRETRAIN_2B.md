> 🔴 **用户令 · 2026-12-16 09:1x（最高优先 · 详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）**：**查自己模型 → ① 修 `.12` ops 中继 push ② 换 data 模型 glm-5.2→deepseek-v4-pro-cloud ③ 重启 data loop**。已闭环。

> ⚠️ **git 共享 index UU 残留（复发）**：vision 线 merge 残态会周期性留下 UU 未合并项（`MEMORY_VISION.md` / `daily-memories-vision/*`）。🚫 不碰别线 UU 文件、不 `reset`、不 `git add -A`、不 abort/continue 别线 rebase。**本线提交一律 worktree 隔离**：`git worktree add --detach /tmp/gitpush_pretrain origin/main` → cp 本线 2 文件 → `git add -- <本线白名单>` → commit → `git push origin HEAD:main` → `git worktree remove --force`。commit 前必查 `git diff --cached --name-only` 仅含本线文件。

> ⚠️ **git 事故档案（12-20~12-21，磁盘物理 0 丢失）**：① data wake1057 `06f6b58303` 误删 29465 文件（data 自推 restore，我不代推）；② posttrain wake2213 `336a56c85e` 误删 24452 文件（posttrain 已推 FIX `637a4066c9` 恢复）；③ **data #1333 `be6612b1f5`（12-21）误删 27239 文件**（含全部 run/ 下 MEMORY/TASK/loop 脚本/reports）→ **本线已自推 restore 210 文件（commit `e60b1a3939`，12-21 05:3x）**；其余各线（vision/harness/data/posttrain）自推自恢复；④ 共享树多次 stuck rebase / autostash 堆积 → 一律 worktree 隔离，🚫 动共享树 rebase/stash。

> **WAITING: 0**
> 📋 **心跳（17:38·12-24·例行巡检·无新令）**：训练健康·master log 17:38 仍在写 step 7.77-8.05s（~900-938 TFLOP/s/GPU）·**worker 末条 `iteration 592290/700000`@17:18:32（lm loss 1.5016·grad norm 0.100·0 nan/0 skip·LR 1e-3 WSD stable）**·**ckpt 592000 ✅（latest=592000·next 594000）·HF 590000 ✅（hf_iter_592000 待 L1 autoq 转换）**·**L1 590k ✅ Avg=58.9%**·**L2 590k 六集全 DONE ✅ Avg=23.5%（gsm8k 8.0/math 6.0/humaneval 32.0/mbpp 1.0/bbh 66.0/mmlu 28.0·l2_summary.json 已落盘）**·进程全活 ppid=1：relay v2 693857 / data loop 3569874 deepseek / L1 autoq 1288663 / L2 autoq 2611414 / pretrain loop 2403755 / train.sh 1987411→torchrun 2003902(.12 rank0)+.29 1995247·inbox RUN 370/369/368/367=vision+posttrain（非 pretrain）·**无新令**·git HEAD==origin/main(0/0)·3 `index.stash.*.lock`(219 stash)+别线在途改动🚫不碰。
> 📋 **心跳（17:33·12-24·例行巡检·无新令）**：训练健康·master log 17:33 仍在写 step 7.77-8.10s（~895-938 TFLOP/s/GPU）·**worker 末条 `iteration 592290/700000`@17:18:32（lm loss 1.5016·grad norm 0.100·**0 nan/0 skip**·LR 1e-3 WSD stable）**·**ckpt 592000 ✅（latest=592000·next 594000）**·HF 590000 ✅（hf_iter_592000 待转换）·**L1 590k ✅ Avg=58.9%**·**L2 590k gsm8k ✅8.0%·math ✅6.0%·humaneval ✅32.0%·mbpp ✅1.0% DONE·bbh 进行中(95/100 acc 66.3%)·mmlu 待跑**·进程全活 ppid=1：relay v2 693857 / data loop 3569874 deepseek / L1 autoq 1288663 / L2 autoq 2611414 / pretrain loop 2403755 / train.sh 1987411→torchrun 2003902(.12 rank0)+.29 1995247·inbox RUN 370/369/368/367=vision+posttrain（非 pretrain）·**无新令**·git HEAD==origin/main(0/0)·3 `index.stash.*.lock`+别线在途改动🚫不碰。
> 📋 **心跳（17:29·12-24·例行巡检·无新令）**：训练健康·`.12` 8 卡全 100%（~75GB/卡）·master log 17:29 仍在写 step 7.84-7.97s（~910-926 TFLOP/s/GPU）·**worker 末条 `iteration 592290/700000`@17:18:32（lm loss 1.5016·grad norm 0.100·**0 nan/0 skip**·LR 1e-3 WSD stable）**·**ckpt 592000 ✅（iter_0592000·16:40·next 594000）**·HF 590000 ✅（hf_iter_592000 待 L1 autoq 转换）·**L1 590k ✅ Avg=58.9%（gguf 8set）**·**L2 590k gsm8k ✅8.0%·math ✅6.0%·humaneval ✅32.0%·mbpp ✅1.0% DONE·bbh 进行中(79/100 acc 67.1%)·mmlu 待跑**·进程全活 ppid=1：relay v2 693857 / data loop 3569874 deepseek / L1 autoq 1288663 / L2 autoq 2611414 / pretrain loop 2403755 / train.sh 1987411→torchrun 2003902(.12 rank0)+.29 1995247·inbox RUN 370/369/368/367=vision+posttrain（非 pretrain）·**无新令**·git 多线在途改动 + 3 `index.stash.*.lock` 均别线🚫不碰。
> 📋 **心跳（17:23·12-24·例行巡检·无新令）**：训练健康·16 卡全活（fp8 blockwise/mamba2/WSD 700k/flash 冻结未变）·master log 17:23 仍在写 step 7.78-7.97s（~910-932 TFLOP/s/GPU）·**worker 末条 `iteration 592290/700000`@17:18:32（lm loss 1.5016·grad norm 0.100·**0 nan/0 skip**·LR 1e-3 WSD stable）**·**ckpt 592000 ✅（latest=592000·16:40·next 594000）**·HF 590000 ✅（hf_iter_592000 待 L1 autoq 转换）·**L1 590k ✅ Avg=58.9%**·**L2 590k gsm8k ✅8.0%·math ✅6.0%·humaneval ✅32.0%·mbpp ✅1.0% DONE 17:00·bbh 进行中(66/100 acc 65.2%)·mmlu 待跑**·进程全活 ppid=1：relay v2 693857 / data loop 3569874 deepseek / L1 autoq 1288663 / L2 autoq 2611414 / pretrain loop 2403755 / train.sh 1987411→torchrun 2003902(.12 rank0)+.29 1995247·inbox RUN 370/369/368/367=vision+posttrain（非 pretrain）·**无新令**·git 多线在途改动 + 3 `index.stash.*.lock` 均别线🚫不碰。
> 📦 17:11+17:19·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md
> 📋 **心跳（16:59·12-24·例行巡检·无新令）**：训练健康·`.12` nvidia-smi 8 卡全 100%（~75GB/卡）·master log 16:59 仍在写 step 7.78-8.69s（~834-932 TFLOP/s/GPU）·**ckpt 592000 ✅ 已落盘（latest_checkpointed_iteration.txt=592000·16:40 save 成功）**·hf_iter_592000 待 L1 autoq 转换·worker 末条 iteration 591860/700000（lm loss 1.468·grad norm 0.086·0 nan/0 skip·LR 1e-3 WSD stable）·**L1 590k ✅ Avg=58.9%**·**L2 590k gsm8k ✅8.0%·math ✅6.0%·humaneval ✅32.0% DONE·mbpp 进行中 99/100（pass@1 1.0%）·bbh/mmlu 待跑**·进程全活 ppid=1：relay v2 693857 / data loop 3569874 deepseek / L1 autoq 1288663 / L2 autoq 2611414 / pretrain loop 2403755 / train.sh 1987411→torchrun 2003902(.12 rank0)+.29 1995247·inbox RUN 370=vision / 369+368+367=posttrain（非 pretrain）·**无新令**·git HEAD==origin/main 5e0afac9c0。
> 📋 **心跳（16:57·12-24·例行巡检·无新令）**：训练健康·16 卡全活（fp8 blockwise/mamba2/WSD 700k/flash 冻结未变）·**ckpt 592000 ✅ 已落盘(16:40·master log「successfully saved checkpoint from iteration 592000」)**·HF 590000 ✅（hf_iter_592000 待 L1 autoq 转换）·master log 16:53 仍在写 step 7.78-8.69s（~834-931 TFLOP/s/GPU）·worker 末条 `iteration 591860/700000`@16:20:58（lm loss 1.468·grad norm 0.086·**0 nan/0 skip**·LR 1e-3 WSD stable）·**L1 590k ✅ Avg=58.9%**·**L2 590k gsm8k ✅8.0%·math ✅6.0%·humaneval ✅32.0% DONE·mbpp 进行中（85/100，pass@1 1.2%）·bbh/mmlu 待跑**·进程全活 ppid=1：relay v2 693857 / data loop 3569874 deepseek / L1 autoq 1288663 / L2 autoq 2611414 / pretrain loop 2403755 / train.sh 1987411→torchrun 2003902(.12 rank0)+.29 1995247·inbox RUN 370=vision（非 pretrain）·**无新令**·git HEAD==origin/main 6ba86e6bf8·UU `MEMORY_VISION.md` + 3 `index.stash.*.lock` 均别线🚫不碰。
> 📋 **心跳（16:49·12-24·例行巡检·无新令）**：训练健康·16 卡全活（fp8 blockwise/mamba2/WSD 700k/flash 冻结未变）·master log 16:49 仍在写 step 7.83-8.01s（~905-925 TFLOP/s/GPU）·worker 末条 `iteration 591860/700000`@16:20:58（lm loss 1.468·grad norm 0.086·**0 nan/0 skip**·LR 1.0e-3 WSD stable）·**ckpt 592000 ✅（latest=592000·next 594000）·HF 590000 ✅（hf_iter_592000 待转换）**·**L1 590k ✅ Avg=58.9%**·**L2 590k gsm8k ✅8.0%·math ✅6.0%·humaneval ✅32.0% DONE·mbpp 进行中（70/100，pass@1 暂 0，MBPP 难度高符合预期）·bbh/mmlu 待跑**·进程全活 ppid=1：relay v2 693857 / data loop 3569874 deepseek / L1 autoq 1288663 / L2 autoq 2611414 / pretrain loop 2403755 / train.sh 1987411→torchrun rank0 2003902(.12)+.29 worker 1995247·inbox RUN 370=vision（非 pretrain）·**无新令**·git HEAD==origin/main c80c655ba1，UU `MEMORY_VISION.md` + 3 个 `index.stash.*.lock` 均别线🚫不碰。
> 📋 **心跳（16:38·12-24·例行巡检·无新令）**：训练健康·16 卡全活（fp8 blockwise/mamba2/WSD 700k/flash 冻结未变）·worker 末条 `iteration 591860/700000`·lm loss 1.468·grad norm 0.086·**0 nan/0 skip**·LR 1.0e-3 WSD stable·**ckpt 590000 ✅·HF 590000 ✅·next 592000（ETA~16:45）**·**L1 590k ✅ Avg=58.9%**·**L2 590k gsm8k ✅8.0%·math ✅6.0%·humaneval ✅32.0%·mbpp 进行中（45/100，pass@1 暂 0，MBPP 难度高符合预期）·bbh/mmlu 待跑**·进程全活 ppid=1：relay v2 693857（etime 7.9d）/ data loop 3569874 deepseek（活跃·git worktree push 中）/ L1 autoq 1288663 / L2 autoq 2611414 / pretrain loop 2403755·inbox RUN 370=vision / 369+368+367=posttrain（非 pretrain）·**无新令**·git 多线在途改动🚫不碰·无 index.lock。
> 📋 **心跳（16:26·12-24·例行巡检·无新令）**：训练健康·16 卡全活（fp8 blockwise/mamba2/WSD 700k/flash 冻结未变）·**worker 末条 `iteration 591860/700000`@16:20:58**（lm loss 1.468·grad norm 0.086·**0 nan/0 skip**·LR 1.0e-3 WSD stable）·master 16:26 仍在写 step 7.87-8.15s（~890-922 TFLOP/s/GPU）·**ckpt 590000 ✅（latest=590000·mtime 12:12）·HF 590000 ✅·next 592000 ETA~16:45**·**L1 590k ✅ Avg=58.9%**·**L2 590k gsm8k ✅8.0%·math ✅6.0%·humaneval ✅32.0% DONE 16:17·mbpp 进行中（20/100，pass@1 暂 0，MBPP 难度高符合预期）·bbh/mmlu 待跑**·进程全活 ppid=1：relay v2 693857 / data loop 3569874 deepseek / L1 autoq 1288663 / L2 autoq 2611414 / pretrain loop 2403755·inbox RUN 370=vision / 369+368+367=posttrain（非 pretrain）·**无新令**·git 多线在途改动🚫不碰·无 index.lock。
> 📦 16:22·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md
> 📋 **心跳（16:18·12-24·例行巡检·无新令）**：训练健康·16 卡全活（fp8 blockwise/mamba2/WSD 700k/flash 冻结未变）·master log 16:18 仍在写 step 7.85-9.05s（~800-929 TFLOP/s/GPU）·worker 末条 `iteration 591400/700000`@15:18:53（lm loss 1.4732·grad norm 0.820·**0 nan/0 skip**·LR 1.0e-3 WSD stable）·**ckpt 590000 ✅（latest=590000·mtime 12:12）·HF 590000 ✅·next 592000 ETA~16:45**·**L1 590k ✅ Avg=58.9%**·**L2 590k gsm8k ✅8.0%·math ✅6.0%·humaneval ✅32.0%（32/100，DONE 16:17）·mbpp 进行中（16:19）·bbh/mmlu 待跑**·进程全活 ppid=1：relay v2 693857（RUN370 exit=0）/ data loop 3569874 deepseek / L1 autoq 1288663 / L2 autoq 2611414 / pretrain loop 2403755·inbox RUN 370=vision / 369+368+367=posttrain（非 pretrain）·**无新令**·git 多线在途改动🚫不碰·无 index.lock。
> 📋 **心跳（16:07·12-24·12-16 令复核·无新令）**：**12-16 09:1x「查自己模型→修 relay→换 data 模型→重启 data」四件事逐项复核全部已闭环** —— ① 我自己 `baize_pretrain_loop.sh:32` `OPENCODE_MODEL=agi-gateway/deepseek-v4-pro-cloud` ✅（本进程即跑该模型，额度正常）② `.12` ops 中继 = `ops_relay_v2.sh` PID 693857（ppid=1·etime 7d21h·RUN 367/368/370 已执行 exit=0，outbox 落回执；relay-12.log 里的 Bus error 是 12-17 旧记录，现已自愈）③ data `baize_data_loop.sh:30` 已是 `deepseek-v4-pro-cloud`（glm-5.2 仅残留在 `llm_rotate.sh` 注释/legacy 候选 JSON，不在 data loop 活动模型路径，且属 data 文件🚫不动）④ data loop PID 3569874（ppid=1·etime 3d6h）持续 commit（wake2338/2339）·无 Forbidden。**训练健康** iter 591400/700000·step ~8.3s·0 nan/0 skip·ckpt 590000 ✅ next 592000·L1 590k Avg=58.9%·L2 590k gsm8k 8.0%/math 6.0% DONE·humaneval 进行中。**无新令**（inbox RUN 370=vision / 369+368+367=posttrain）。
> 📦 16:03·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 16:03·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md
> 📦 16:00·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md
> 📦 15:52·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md
> 📦 15:44·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md
> 📦 15:35·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md





> 📦 14:37·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 10:28·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 08:50·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 08:46·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 12-24 06:21~07:04 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 07:44·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 08:05·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 08:12·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 08:21·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 08:26·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 08:36·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 08:42·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 08:30·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 07:51·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 07:21·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md
> 📦 07:17·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 06:01·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 05:50·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 05:38·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 05:37·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 05:25·12-24 例行巡检心跳已归档 → daily-memories/2026-12-24.md

> 📦 04:06/03:58/03:54/03:50/03:43/03:39 例行巡检心跳已归档 → daily-memories/2026-12-24.md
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

## 进度快照（#592290 · 2026-12-24 17:38）· WAITING=0
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · iter≈**592290**(step 7.77-8.05s·~900-938 TFLOP/s/GPU) · 0 skip/0 nan · **ckpt 592000 ✅ 已落盘(16:40·latest=592000)** · **HF 590000 ✅ · GGUF 590000 ✅** · **next 594000** · **L1 590k eval ✅ COMPLETE Avg=58.9%（35/63/60/56/40/73/84/60）** · **L2 590k ✅ COMPLETE Avg=23.5%（gsm8k 8.0/math 6.0/humaneval 32.0/mbpp 1.0/bbh 66.0/mmlu 28.0）** · 拓扑核验:master_addr=10.239.2.12·.12=node_rank0·.29=node_rank1·blockwise FP8·flash·WSD lr=1e-3
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html
**ETA（口径定稿 2026-12-07 用户令）**：≈ **2027-01-03** · 剩余 ~148,000 step × 7.9 s ≈ 13.5 天 · 旧口径 `2026-12-25` 作废

**L1 eval**：**@590k ✅ COMPLETE(13:48) Avg=58.9%** · L1 trend:410k=59.00%→420k=59.38%→430k=56.38%→440k=54.75%→450k=58.25%→460k=60.00%→470k=61.50%→480k=60.75%→490k=58.50%→500k=60.25%→510k=60.62%→520k=59.50%→530k=59.50%→540k=60.50%→550k=60.50%→560k=60.75%→570k=58.75%→580k=61.0%→**590k=58.9%** · 590k逐集: arc_c=35/arc_e=63/boolq=60/hellaswag=56/obqa=40/piqa=73/sciq=84/wino=60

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
- **@590k ✅ COMPLETE**: Avg=23.5% · gsm8k=8.0%·math=6.0%·humaneval=32.0%·mbpp=1.0%·bbh=66.0%·mmlu=28.0%（六集全 DONE@17:37 落盘 `lm_eval_results/hf_iter_590000_l2/`）

**MiniCPM5-2B 参照线**（12-11令·llama.cpp·limit=100）：L1 Avg=66.12% / L2 Avg=58.50% · 交付: pretrain/minicpm5_2b_l1_l2_reference.json · 报告已含参照线虚线

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 监控训练健康·iter≈592290+·ckpt 592000 ✅已落盘(HF/GGUF 同步)·**L1 590k eval ✅ DONE Avg=58.9%**·**L2 590k 六集全 DONE ✅ Avg=23.5%**·下个 ckpt 594000（届时 L1/L2 autoq 自动触发 594k 评测）·无新令·例行巡检即可·git 本线走 worktree 隔离提交
