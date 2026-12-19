> 🔴 **用户令 · 2026-12-16 09:1x（最高优先 · 详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）**：**查自己模型 → ① 修 `.12` ops 中继 push ② 换 data 模型 ③ 重启 data loop**。

> ⚠️ **git 共享 index UU 残留已清（06:08 复核：`git ls-files -u` 空·无 MERGE_HEAD/rebase-merge/rebase-apply）**：共享工作树可正常 `git commit`。仍只 `git add -- <本线白名单>`（`MEMORY_PRETRAIN_2B.md` + `daily-memories/2026-12-18.md`），🚫 不碰 posttrain/vision/data 文件。若后续再出现 UU 残留，回退 worktree 隔离法（3431e046f7）。

> ⚠️ **共享 index 教训（08:01）**：本轮 `git commit` 把 data 线已 staged 的 3 个文件（MEMORY_DATA.md / daily-memories-data / cpu_finetune_tools_survey_20261219.md）一并卷进我的 commit（共享工作树 index 竞态）。内容 = data 线 12-19 令「CPU 微调工具调研」的**完整交付**（非半截、未损坏），仅 commit 信息署名错。🚫 不 force-push 回改。**以后 commit 前必查 `git diff --cached --name-only` 仅含本线白名单**，且用 `git commit --only -- <本线文件>` 收窄。

> **WAITING: 0**

> 📋 **心跳（01:19·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——ckpt **542000 ✅**（`latest_checkpointed_iteration.txt`=542000·下个 544000）·launcher 双机活（mamba2·blockwise FP8·flash·700000 iters·.12=node_rank0）·`.12` 8 GPU **95–100%/~75G** 全活。**L1 540k ✅60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval ✅26.0%(26/100)·mbpp 跑中 86/100 pass@1=2.3%**（后续 bbh/mmlu）。进程全活 ppid=1：train.sh **1987411**·relay v2 **693857**(ops_relay_v2.sh·仅 2 条 git fetch/reset Bus error 被 `|| return 0` 兜住·poll/push 正常)·data loop **520833**(deepseek✅·现跑 opencode 2469102)·L1 autoq **1288663**·L2 autoq **2611414**。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git 工作树仅别线文件 modified·我未触碰。

> 📋 **心跳（01:14·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——ckpt **542000 ✅**（`nemo_experiments/baize2b/checkpoints/latest_checkpointed_iteration.txt`=542000·下个 544000）·`.12` 8 GPU **73–100%/~75G** 全活。**L1 540k ✅60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval ✅26.0%(26/100)·mbpp 跑中 75/100 pass@1=2.7%**（后续 bbh/mmlu）。进程全活 ppid=1：train.sh **1987411**·relay v2 **693857**(ops_relay_v2.sh·state=.last_run_id.12=366·poll/push 正常)·data loop **520833**(deepseek✅)·L1 autoq **1288663**·L2 autoq **2611414**。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD=418979b058(vision auto-commit)·工作树仅别线文件 modified·我未触碰。

> 📋 **心跳（01:06·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——ckpt **542000 ✅**（checkpoints/latest_checkpointed_iteration.txt=542000·iter_0542000 已落盘·下个 544000）·master log step **~7.8–8.1s**（~900–930 TFLOP/s/GPU）·`.12` 8 GPU **60–100%/~75G** 全活。**L1 540k ✅60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval ✅DONE 26/100=26.0%·mbpp 跑中 56/100 pass@1=3.6%**（后续 bbh/mmlu）。进程全活 ppid=1：train.sh **1987411**·relay v2 **693857**(ops_relay_v2.sh·state=.last_run_id.12=366·poll/push 正常·仅 git fetch/reset 偶发 Bus error 被 `|| return 0` 兜住)·data loop **deepseek✅**(opencode 1045531)·L1 autoq **1288663**·L2 autoq **2611414**。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git 工作树仅别线文件 modified·我未触碰（本线走 worktree 隔离推）。

> 📋 **心跳（00:59·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——ckpt **542000 ✅**（latest_checkpointed_iteration.txt=542000·下个 544000）·launcher 双机活（mamba2·blockwise FP8·flash·700000 iters·.12=node_rank0）·`.12` 8 GPU **93–100%/~75G** 全活。**L1 540k ✅60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval ✅26.0%(26/100)·mbpp 跑中 45/100 pass@1=4.4%**（后续 bbh/mmlu）。进程全活 ppid=1：train.sh **1987411**·relay v2 **693857**(ops_relay_v2.sh·state=.last_run_id.12·仅 2 条 git fetch/reset Bus error 被 `|| return 0` 兜住·poll/push 正常)·data loop **520833**(deepseek✅)·L1 autoq **1288663**·L2 autoq **2611414**。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git **0 ahead/0 behind**（HEAD=daa4a188f9 data wake1039）·工作树仅别线文件 modified·我未触碰。

> 📋 **心跳（00:57·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——ckpt **542000 ✅ 已落盘**（00:49·checkpoints/iter_0542000·latest_checkpointed_iteration.txt=542000·下个 544000）·launcher 双机活（mamba2·blockwise FP8·flash·700000 iters·.12=node_rank0 2003902·.29=node_rank1 1995247）·`.12` 8 GPU **58–100%/~75G** 全活。**L1 540k ✅60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval ✅26.0%(26/100)·mbpp 跑中 40/100 pass@1=1/40=2.5%**（近段连 FAIL·后续 bbh/mmlu）。进程全活 ppid=1：train.sh **1987411**(12d19h)·relay v2 **693857**(ops_relay_v2.sh·3d6h)·data loop **520833**(deepseek✅·现跑 opencode 777711)·L1 autoq **1288663**·L2 autoq **2611414**。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git **0 ahead/0 behind**（HEAD=9a7df32367 data wake1038）·`git ls-files -u` 空·工作树仅别线文件 modified·我未触碰。

> 📋 **心跳（00:48·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——ckpt **542000 ✅**（`latest_checkpointed_iteration.txt`=542000·checkpoints/iter_0542000 已落盘·下个 544000）·`.12` 8 GPU **94–100%/~75G** 全活。**L1 540k ✅60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval ✅DONE 26/100=26.0%·mbpp 跑中 24/100 pass@1=4.2%**（后续 bbh/mmlu）。进程全活 ppid=1：train.sh **1987411**(scripts/train.sh s1·12d19h)·relay v2 **693857**(ops_relay_v2.sh·3d6h·state=.last_run_id.12=366)·data loop **520833**(deepseek✅·2d12h)·L1 autoq **1288663**·L2 autoq **2611414**。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git behind=1(harness 347c14b4fb·共享树 pull 被 harness 未提交 daily 文件挡·本线走 worktree 隔离推)·`git ls-files -u` 空·工作树仅别线文件 modified·我未触碰。

> 📋 **心跳（00:45·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——ckpt **540000 ✅**（checkpoints/iter_0540000 落盘·下个 542000 ~00:46）·master log step **~7.9–10.2s**（GPU ~900 TFLOP/s/GPU）·`.12` 8 GPU **93–100%/~75G** 全活。**L1 540k ✅60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval ✅DONE 26/100=26.0%（00:35:57 落盘）·mbpp 跑中 17/100 pass@1=5.9%**（后续 bbh/mmlu）。进程全活 ppid=1：train.sh **1987411**·relay v2 **693857**(ops_relay_v2.sh)·data loop **520833**(deepseek✅)·L1 autoq **1288663**·L2 autoq **2611414**。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git **0 ahead/0 behind**（HEAD==origin/main==13136a6ec0 data wake1035）·`git ls-files -u` 空·工作树仅 posttrain/vision/data 别线文件 modified·我未触碰。

> 📋 **心跳（00:42·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——host=whag0pgpuap12(.12=rank0)·ckpt **540000 ✅**（checkpoints/iter_0540000 落盘·下个 542000 ~00:46）·`.29` ssh worker 1995247(node_rank1)活·launcher 双机 mamba2/blockwise FP8/flash/700000 iters。`.12` 8 GPU **82–100%/~75G** 全活。**L1 540k ✅60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval ✅DONE 26/100=26.0%**·**mbpp 跑中 9/100 pass@1=11.1%**（后续 bbh/mmlu）。进程全活 ppid=1：train.sh **1987411**·relay v2 **693857**(ops_relay_v2.sh·3d5h·log 见 /tmp/baize_ops_relay.12.log 有 2 条 NFS Bus error 已被 `|| return 0` 兜住·poll/push 正常)·data loop **520833**(deepseek✅·2d12h)·L1 autoq **1288663**(睡等 542k)·L2 autoq **2611414**。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git **0 ahead/0 behind**·`git ls-files -u` 空·无 UU（工作树仅 posttrain/vision/data 别线文件 modified·我未触碰）。

> 📋 **心跳（00:38·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——ckpt **540000 ✅**（iter_0540000 落盘·下个 542000 ~00:46）·launcher 双机活（mamba2·blockwise FP8·flash·`--train-iters 700000`·.12=node_rank0）·`.12` 8 GPU **84–95%/~75G** 全活。**L1 540k ✅60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval ✅DONE 26/100=26.0%**（尾段连 FAIL）·**mbpp 跑中 3/100**（后续 bbh/mmlu）。进程全活 ppid=1：train.sh **1987411**·relay v2 **693857**(ops_relay_v2.sh·3d5h)·data loop **520833**(deepseek✅·2d12h)·L1 autoq **1288663**·L2 autoq **2611414**。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git **0 ahead/0 behind**·无 UU（`git ls-files -u` 空）·仅 3 个空 `index.stash.*.lock` 无害（别线文件 staged/unstaged 未触碰，本线 commit 走 `--only` 收窄）。

> 📋 **心跳（00:37·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——ckpt **540000 ✅**（20:16 落盘·下个 542000 ~00:46）·launcher 双机活（mamba2·blockwise FP8·flash·`--train-iters 700000`·.12=node_rank0）·`.12` 8 GPU **100%/~75G** 全活。**L1 540k ✅60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval 跑中 96/100 pass@1=26/96=27.1%**（尾段连 FAIL·后续 mbpp/bbh/mmlu）。进程全活 ppid=1：train.sh **1987411**·relay v2 **693857**(ops_relay_v2.sh·3d5h)·data loop **520833**(deepseek✅·2d12h)·L1 autoq **1288663**·L2 autoq **2611414**。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git **0 ahead/0 behind**·无 UU（`git ls-files -u` 空）·仅 3 个空 `index.stash.*.lock` 无害。

> 📋 **心跳（00:28·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——`latest_checkpointed_iteration.txt`=540000 ✅（checkpoints/iter_0540000 20:16 落盘·下个 542000 ~00:46）·torchrun rank0 2003902(.12=node_rank0·mamba2·blockwise FP8·flash·700000 iters)·.29 ssh worker 1995247(node_rank1)。`.12` 8 GPU **84–100%/~75G** 全活。**L1 540k ✅60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval 跑中 85/100 pass@1=26/85=30.6%**（近段连 FAIL·后续 mbpp/bbh/mmlu）。进程全活：train.sh 1987411·relay v2 **693857 ppid=1**(ops_relay_v2.sh)·data loop **520833 ppid=1**(deepseek✅)·L1 autoq 1288663·L2 autoq 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git **behind=1**(posttrain b98a50d873)/ahead=0·无 index.lock/MERGE/rebase（仅 3 个空 index.stash.*.lock·无害）。

> 📋 **心跳（00:24·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——TB 事件文件 00:24 实时写·末 iter ~541.8k/700000·step ~7.9s。ckpt **540000 ✅**（20:16 落盘·下个 542000 ~00:46）。**L1 540k ✅60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval 跑中 76/100 pass@1=34.2%**（后续 mbpp/bbh/mmlu）。`.12` 8 GPU 全活 83–100%/~75G。进程全活：train.sh 1987411·torchrun rank0 2003902(.12=node_rank0)·.29 ssh 1995247·relay v2 **693857 ppid=1**(ops_relay_v2.sh·3d5h)·data loop **520833 ppid=1**(deepseek✅·2d12h)·L1 autoq **1288663**·L2 autoq **2611414**(humaneval python 4013767)。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git 0 ahead/0 behind·无 index.lock（仅 3 个 `index.stash.*.lock` 空文件·无害）·`git ls-files -u` 空。

> 📋 **心跳（00:20·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——TB 末点 **iter 541799/700000**（lm loss 1.4909·grad-norm 0.0848·lr 1e-3 WSD·loss-scale 1.0=无 FP8 溢出·step ~7.96s·tb wall 00:20:30 实时写）。ckpt **540000 ✅**（下个 542000 ~00:46）。**L1 540k ✅ Avg=60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval 跑中 69/100 pass@1=37.7%**（后续 mbpp/bbh/mmlu）。进程全活：train.sh 1987411·torchrun rank0 2003902(.12=node_rank0)·.29 ssh worker 1995247(node_rank1)·relay v2 **693857 ppid=1**(ops_relay_v2.sh·3d5h·仅 NFS git fetch/reset 偶发 Bus error 被兜住·核心 poll/push 正常)·data loop **520833 ppid=1**(deepseek✅)·L1 autoq 1288663·L2 autoq 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD==origin/main 0 ahead/0 behind·无 index.lock/MERGE/rebase。

> 📋 **心跳（00:13·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log step **~7.8–8.1s**（~900 TFLOP/s/GPU）·末 ckpt **iter 540000 ✅ 已保存**（`successfully saved checkpoint from iteration 540000` 落盘）·下个 542000 ~00:50。**L2 540k humaneval 跑中 24/56=42.9%**（后续 mbpp/bbh/mmlu）。进程全活：train.sh 1987411·torchrun rank0 2003902(.12)·.29 ssh worker 1995247·relay v2 **693857 ppid=1**(ops_relay_v2.sh·3d5h)·data loop **520833 ppid=1**(deepseek✅ 跑 CPU 微调工具调研)·L1 autoq 1288663(睡等550k)·L2 autoq 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD==origin/main 0 ahead/0 behind·无 index.lock/MERGE/rebase。

> 📋 **心跳（00:1x·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——`pretrain_launcher.py` 多进程活（mamba2·blockwise FP8·flash·`--train-iters 700000`），master log step **~7.8–8.0s**（924 TFLOP/s/GPU），末 ckpt **iter 540000 ✅ 已保存**（下个 542000 ~00:50）。`.12` 8 卡 58–100%/~75G 全活。**进程全活**：relay v2 **693857 ppid=1**(ops_relay_v2.sh·3d5h)·data loop **520833 ppid=1**(deepseek✅·2d11h)·L1 autoq **1288663**·L2 autoq **2611414**。**12-16 令三件套闭环**：我 OPENCODE_MODEL=deepseek-v4-pro-cloud ✅·data OPENCODE_MODEL=deepseek-v4-pro-cloud ✅（`baize_data_loop.sh:30`）·relay 健康 push 正常 ✅。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD==origin/main==**65a54d04b1bf**（0 ahead/0 behind）·无 index.lock/MERGE/rebase·`git ls-files -u` 空（仅旧 `.git/index.stash.*.lock` 空文件·无害）。

> 📋 **心跳（00:04·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log 末 ckpt **iter 540000 ✅ 已保存**（下个 542000 ~00:50），worker 末行 iter 541630@23:58（lm loss 1.494·grad 0.082·lr 1e-3 WSD·loss-scale 1.0·0 skip·0 nan·step ~7.8–13s 因 L2 humaneval CPU eval 竞争偶发峰值）。**16 GPU 全活**（.12 8×100%/~75G）。ckpt **540000 ✅**（iter_0540000 + hf_iter_540000）。**L1 540k ✅ Avg=60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval 跑中 40/100 pass@1=47.5%**。进程全活：pretrain_launcher 双机(mamba2·blockwise FP8·flash·16卡)·relay v2 **693857 ppid=1**(ops_relay_v2.sh)·data loop **520833 ppid=1**(deepseek✅)·L1 autoq **1288663**·L2 autoq **2611414**。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD==origin/main==6cf78adb23（0 ahead/0 behind）。

> 📋 **心跳（23:51·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——TB `lm loss` 末点 **iter 541565/700000**（loss 1.4997·grad-norm 0.086·lr 1e-3 WSD·loss-scale 1.0=无 FP8 溢出）。ckpt **540000 ✅**（iter_0540000 20:16 + hf_iter_540000 20:21·下个 542000 ~00:4x）。**L1 540k ✅ Avg=60.50%**·**L2 540k gsm8k ✅3.0%·math ✅3.0%·humaneval 跑中 8/100**。进程全活：pretrain_launcher 双机(mamba2·blockwise FP8·flash·700000 iters·train.sh 1987411)·relay v2 **693857 ppid=1**(ops_relay_v2.sh)·data loop **520833 ppid=1**(deepseek✅)·L1 autoq **1288663**·L2 autoq **2611414**。⚠️ `.12` relay log 有 2 条 `git fetch/reset Bus error`（SIGBUS·共享 NFS mmap 偶发·被 `|| return 0` 兜住·loop 继续 poll·核心功能=直接读 NFS inbox 不受影响，我本机 git fetch/status 正常）。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git 0 ahead/0 behind（HEAD==944ceee419 vision 线最新）。

> 📋 **心跳（23:5x·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——iter_0540000 ckpt 已落盘（下个 542000 ~00:4x），pretrain_launcher 双机活（blockwise FP8·flash·WSD lr 1e-3·train-iters 700000），.12 8 卡 **81–100%/~75G** 全活。**L1 540k ✅60.50%**·**L2 540k gsm8k ✅3.0%·math 99/100 acc=3.0% 收尾**（与历史 math≈3–7% 一致）。进程全活：relay v2 **693857 ppid=1**(ops_relay_v2.sh·etime~3.2d)·data loop **520833 ppid=1**(deepseek✅·例行巡检 WAITING:0)·L1 autoq **1288663**·L2 autoq **2611414**。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD==origin/main==49d415663c（0 ahead/0 behind）；⚠️ 工作树现 posttrain/vision 线 **UU 冲突**（别线并发 merge 残留）+ 大量别线 staged/unstaged 文件——**我未触碰**，commit 走 `git commit --only` 隔离收窄本线白名单。

> 📋 **心跳（23:4x·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——TB `lm loss` 末点 **iter 541470/700000**（loss 1.5884·WSD lr 1e-3·0 skip/0 nan）。ckpt **540000 ✅**（iter_0540000 + hf_iter_540000·下个 542000）。**L1 540k ✅ Avg=60.50%**·**L2 540k math 跑中**。**16 GPU 全活**（.12 8×100%/~75G）。进程全活：torchrun rank0 2003902(.12=node_rank0·blockwise FP8·flash)·relay v2 **693857 ppid=1**(ops_relay_v2.sh, etime 3d4h)·data loop **2712290 ppid=2712276**(deepseek✅ 跑 CPU 微调工具调研, 已交付)·L1 autoq 1288663·L2 autoq 2611414。**12-16 令三件套已闭环**：我 OPENCODE_MODEL=deepseek-v4-pro-cloud ✅·data OPENCODE_MODEL 已是 deepseek-v4-pro-cloud ✅·relay v2 健康 push 正常 ✅。inbox mtime 12-12 08:55 未变·**无新令**。git 0 ahead/0 behind·无 index.lock/MERGE/rebase·`git ls-files -u` 空。

> 📋 **心跳（23:3x·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——worker 末行 flush **iter 541280/700000 @23:08:26**（lm loss 1.483·grad 0.080·lr 1e-3 WSD·0 skip·0 nan·~7.9–8.7s/iter；实估 ~541400）。ckpt **540000 ✅**（iter_0540000 + hf_iter_540000·下个 542000 ~00:50）。**L1 540k ✅ Avg=60.50%**·**L2 540k gsm8k 3.0% ✅ → math 跑中 70/100 acc≈2.9%**（与历史 math≈3–7% 一致）。**16 GPU 全活**：.12 8×84–100%/~75G + .29 8×94–100%/~75G。进程全活：train.sh 1987411·torchrun rank0 2003902(.12=node_rank0·blockwise FP8·flash)·.29 ssh 1995247(node_rank1)·relay v2 693857 ppid=1(ops_relay_v2.sh)·data loop 520833 ppid=1(deepseek✅ 跑 12-19 CPU 微调工具调研)·L1 autoq 1288663(睡等 550k)·L2 autoq 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git behind=1(仅 data 线 MEMORY_DATA.md commit 8e32def66e)/ahead=0·无 index.lock/MERGE/rebase·共享 index 空(staged=0)·commit 用 worktree 隔离收窄本线白名单。

> 📦 22:00~22:16 12-19 四连心跳已归档（例行巡检·无新令·训练 540k 健康·ckpt 540000✅·L1 540k 60.50%·L2 540k gsm8k 跑中 1.2%→2.2%·relay v2/data loop deepseek/L1+L2 autoq 均健康·12-16 令三件套闭环）→ daily-memories/2026-12-19.md

> 📦 20:52~21:0x 12-19 三连心跳已归档（例行巡检·无新令·训练 540k 健康·ckpt 540000✅·git autostash 冲突自愈·relay v2/data loop deepseek/L1+L2 autoq 均健康·12-16 令三件套闭环）→ daily-memories/2026-12-19.md

> 📦 19:02~20:10 12-19 心跳已归档（14 轮例行巡检·无新令·训练 539k→540k 健康·ckpt 540000✅20:16落盘·relay v2/data loop deepseek/L1+L2 autoq 均健康·12-16 令三件套闭环）→ daily-memories/2026-12-19.md

> 📦 17:12~18:20 12-19 心跳已归档（8 轮例行巡检·无新令·训练 538k→539k 健康·ckpt 538000✅·relay v2/data loop deepseek/L1+L2 autoq 均健康·12-16 令三件套闭环）→ daily-memories/2026-12-19.md


> 📦 15:43~02:33 12-19 心跳已归档（~50 轮例行巡检·无新令·训练 532k→538k 健康·ckpt 538000✅落盘 15:45·relay v2 / data loop deepseek / L1+L2 两 autoqueue 均健康·12-16 令三件套已闭环）→ daily-memories/2026-12-19.md

> 🔴 **用户令 · 2026-12-16 08:5x（最高优先）· `.12` 本机 ops 中继：data 不醒，改由 pretrain 检查并拉起**（详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）：① `pgrep -af baize_ops_relay.sh` 看 `.12` 本机 relay 在不在；② 不在则 `setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &` 拉起（⚠️ 同机只留一个实例，先 `pgrep -af relay` 看别线是否已起；**STATE 写死 `.last_run_id.17`=366 —— 别覆盖它**，`.12` 另有 `ops-relay[12]` 变体）；③ 顺带只读看 `.12` 上 data loop 是否活着；④ 记录到本 MEMORY 顶部 + daily。**背景**：relay 自 12-12 01:44 RUN 366 后 4 天无回执；harness 已回「健康」、posttrain 已回「进程在但 push 坏」、**data 至今无回话**。

> 📦 06:28~06:45 12-17 旧 WAITING 行已归档（含虚假「我=deepseek」「data loop deepseek」声明，本轮 09:42 已纠正）

> 📦 12-16 详细巡检心跳（06:23~09:05 共 7 轮）已归档 → daily-memories/2026-12-16.md（含 08:5x 令闭环 + L2 500k 逐集推进记录）

> 📦 06:17~01:03 12-16 心跳已归档（~25轮监控心跳 iter 499450→503k·step~7.9s·0NaN·L2 500k gsm8k→humaneval 逐集推进·已迁 daily-memories/2026-12-16.md）
> 📦 12-15 全天 + 12-16 凌晨监控心跳已归档（68 条 → daily-memories/2026-12-15.md）

> 📋 **HF ckpt chat_template 已装（V4.1 同款，tokenizer 一致，UNK=0，round-trip OK）** — 12-14 用户令：以 DeepSeek-V4.1-Flash 官方 chat_template.jinja 为蓝本（来源 huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash），适配 BaiZe text-only（去掉 image/latest_reminder 分支）。模板里所有 role marker 用全角 ｜(U+FF5C)+▁(U+2581)，与 tokenizer added_tokens_decoder 一致（BOS=0/EOS=1/PAD=2/System=128799/User=128803/Assistant=128804/DSML=128825/think_open=128821/think_close=128822）。**修正 token id 错位**：config.json 原 bos=1/eos=2/pad=0 → 改为 bos=0/eos=1/pad=2；special_tokens_map.json 原 eos=空串/pad=EOS → 改为 eos=`<｜end▁of▁sentence｜>`/pad=`<｜▁pad▁｜>`；generation_config.json 同步修正。转换脚本 convert_mcore_to_hf.py 同步修正 HYBRID_CONFIG + generation_config defaults + 注入 chat_template + 修正 special_tokens_map。已处理全部 70+ hf_iter_* 检查点 + 源 tokenizer_eod 目录。验证（hf_iter_480000）：① apply_chat_template(system+user, add_generation_prompt=True) ✅ 渲染正常 ② 8 个 role marker 全部 encode 为单 token id ✅ ③ round-trip decode(encode(rendered))==rendered ✅ 逐字符一致 ④ 完整 system+user+assistant+第二轮 user 样例 57 token 逐 id 打印 ✅ ⑤ chat mode(enable_thinking=False) ✅。交付：run/pretrain/chat_template_deepseek_v41.jinja（蓝本）+ chat_template_deepseek_v41_adapted.jinja（适配版）+ install_chat_template.py + verify_chat_template.py + chat_template_check_480000.log。

> ⚠️ **llama.cpp 交互（12-15 发现并修复）**：该 V4.1 jinja 含 `**` dict-unpack（`dict(schema.d, **{k:v})`），llama.cpp 的 GGUF 加载会报 `Unexpected token: * of type 22` → server 无法启动 → L1 autoqueue 的 490k eval 全 FAIL server timeout。**修复**：`baize_l1_autoqueue_continuous.sh` 的 start_server 加 `--no-jinja --chat-template chatml`（L1 eval 走 raw /completion 不经 chat，无副作用）。已重启 L1 autoqueue（新 PID）。HF transformers 侧 apply_chat_template 不受影响（仍满足用户令四条判据）。

> 📦 12-14 全天心跳已归档（iter 481259→486091·step~8s·0NaN·0OOM·16GPU全活·L1 480k ✅Avg=60.75%·L2 480k ✅Avg=22.67%·chat_template✅V4.1同款已装·报告含MiniCPM5-2B参照线✅·所有用户令已完成·无新ops令）

> 📦 12-13 13:08~05:03 12-14 心跳已归档（~50轮监控心跳 iter 473183→480485·step~7.5-8.6s·0NaN·ckpt 472k→480k·470k L1+L2 ✅COMPLETE·480k L1 ✅COMPLETE Avg=60.75%·两autoqueue存活·报告含MiniCPM5-2B参照线✅）

> 📦 03:03~08:18 12-13 心跳已归档（~30轮监控心跳 iter 468655→470900·step~7.8-8.0s·0NaN·ckpt 468000→470000·460k L1+L2 ✅COMPLETE·470k L1 eval 完成 Avg=61.50%·eval未拖训练）

> 📦 02:40 心跳已归档（iter 468481·step~8.0s·0NaN·ckpt=468000·460k L1+L2 ✅COMPLETE）

> 📦 01:42~01:38 心跳已归档（iter 468031→468062·step~7.9s·0NaN·ckpt=468000(✅01:38)·460k L1+L2 ✅COMPLETE·报告已刷新）

> 📦 01:03~00:35 心跳已归档（iter 467729→467800·step~7.9s·0NaN·460k L1+L2 ✅COMPLETE·报告已刷新）

> 📦 12-12 20:00~00:33 心跳已归档（~25轮监控心跳 iter 464320→467473·step~7.8-8.0s·0NaN·460k L1+L2 ✅COMPLETE·报告已刷新·ckpt 462000→466000·eval未拖训练）

> 📦 12-12 09:00~14:05 心跳已归档（iter 460316→462664·step~8s·0NaN·460k L1 完成 Avg=60.0%·460k L2 逐集完成 Avg=21.0%·报告已刷新·eval未拖训练）

> 📋 20:17~04:45 12-11 心跳已归档（训练持续健康·MiniCPM5-2B参照线完成）

> 📦 11:18 心跳已归档（iter 472454·loss avg20=1.50·0NaN·16GPU 100%·472k ckpt✅·两autoqueue存活等480k）

> 📋 10:55~04:45 12-11 心跳已归档（训练持续健康·450k L1+L2 eval 完成·SVG✅·S2健康✅）

> 📦 12-11 02:00~04:35 心跳已归档（~10轮监控心跳 iter 446474→447376·step~8s·0NaN·ckpt 446000·两autoqueue存活等450k·SVG修复✅+S2健康检查✅）

> 📦 12-10 13:05~02:12 12-11 心跳已归档（~50轮监控心跳 iter 440507→446474·step~7.9-8.3s·0NaN·ckpt 440000→446000·L1/L2 440k完成·两autoqueue存活等450k·eval未拖训练·SVG修复✅+S2健康检查✅）

> 📋 **S2训练健康检查（14:30·12-10·用户令）· ✅ S2训练健康** · TB 2208采样点(step 1→441288) · **NaN/Inf=0 · Skip=0** · **S1→S2 loss跳变=-0.37**(S1@345-350k=2.02 → S2@350-355k=1.65·S2数据更简单或分布变化) · **S2 loss趋势: 持续下降**(350k=1.59→441k=1.47·delta=-0.11) · grad-norm: 均值0.126/min0.059/max3.17/spike15次(>3x mean·可接受) · LR: peak=0.001000@step2000✅·stable_mean=0.000993✅(WSD warmup正确) · **结论**: 训练指标健康·L1下降(420k 59.38%→440k 54.75%)属S2数据shift(code/math↑web↓)导致能力迁移·非训练故障 · 交付: reports/s2_training_health_check_zh.html(148KB·**15:20改内联SVG修复白板**) + reports/s2_training_health_check.json(390KB) + pretrain/s2_health_check.py

> 📋 **SVG修复（15:20·12-10·用户令）· ✅ 完成** · 原报告依赖CDN Chart.js→无网环境白板 · 改为纯Python生成内联SVG(make_svg_line_chart: 坐标轴/标签/数据线/图例/S2标注线) · 3图(loss/grad/lr)全部SVG化·0 canvas·0 script·0外部依赖 · 原地覆盖reports/s2_training_health_check_zh.html

> 📋 **#218000 心跳（15:55·12-10）· ✅ 训练健康·iter≈441819/700k(TB step=441819·loss=1.477·grad-norm=0.087·lr=1e-3·0NaN·0OOM)** · .12 8×96-100%/75GB · L2 autoqueue(PID2611414 alive·**440k gsm8k ✅1.0%**·**math ✅3.0%**·**humaneval ✅29.0%(29/100)**·**mbpp RUNNING**(started 15:51·~100 problems·后续bbh/mmlu) · L1 autoqueue(PID3110126 alive·sleeping等442k) · **ckpt=440000(11:52落盘✅)** · next ckpt=442000(~16:15·~181步×8s≈24min) · SVG修复✅ + S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控L2 440k mbpp/bbh/mmlu完成+442k ckpt落盘→L1 eval

> 📋 **#217000 心跳（15:48·12-10）· ✅ 训练健康·iter≈441781/700k(loss=1.554·grad-norm=0.084·lr=1e-3·0NaN·0OOM)** · .12 8×58-100%/75GB · L2 autoqueue(PID2611414 alive·**440k gsm8k ✅1.0%**·**math ✅3.0%**·**humaneval RUNNING 91/100 pass@1=31.9%**·~4min剩·后续mbpp/bbh/mmlu) · L1 autoqueue(PID3110126 alive·sleeping等442k) · **ckpt=440000(11:52落盘✅)** · next ckpt=442000(~16:15) · SVG修复✅ + S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控L2 440k humaneval完成+后续mbpp/bbh/mmlu进度 → 已归档

> 📋 **#216000 心跳（15:42·12-10）· ✅ 训练健康·iter≈441700/700k(step~7.9-8.2s·0NaN·0OOM)** · .12 8×47-100%/75GB · L2 autoqueue(PID2611414 alive·**440k gsm8k ✅1.0%**·**math ✅3.0%**·**humaneval RUNNING 69/100 pass@1=40.6%**·~25s/prob·ETA~15:55·后续mbpp/bbh/mmlu) · L1 autoqueue(PID3110126 alive·sleeping等442k) · **ckpt=440000(11:52落盘✅)** · next ckpt=442000(~16:15) · SVG修复✅(reports/s2_training_health_check_zh.html 3内联SVG/0 canvas/0 CDN) · ETA~2027-01-03 · **下轮**:监控L2 440k humaneval完成+后续mbpp/bbh/mmlu进度 → 已归档

> 📋 **#215000 心跳（15:34·12-10）· ✅ 训练健康·iter≈441673/700k(TB step=441673·loss=1.4918·step~7.8s·0NaN·0OOM)** · L2 440k gsm8k=1.0%✅ math=3.0%✅ humaneval RUNNING 55/100 pass@1=43.6% · ckpt=440000 · ETA~2027-01-03 → 已归档

> 📦 **#214000~#209000 心跳（14:08~15:03·12-10, ~6轮监控心跳 iter 441035→441436·step~7.7-8.0s·0NaN·L2 440k gsm8k=1.0%✅ math RUNNING·eval未拖训练）** → 已归档

> 📦 **#205000~#201000 心跳（13:05~13:47·12-10, ~5轮监控心跳 iter 440507→440880·L1 440k ✅Avg=54.75%·L2 440k gsm8k RUNNING·eval未拖训练）** → 已归档

> 📦 **#189000~#170000 心跳（09:30~11:35·12-10, ~20轮监控心跳 iter 438930→439887·step~7.7-8.3s·0NaN·ckpt=438000·两autoqueue存活等440k·eval未拖训练）** → 已归档

> 📦 **#169000~#100100 心跳（09:24~00:11·12-10, ~70轮监控心跳 iter 434700→438930·step~7.9s·0NaN·0OOM·ckpt 434000→438000·两autoqueue存活等440k·eval未拖训练）** → 已归档 daily-memories/2026-12-10.md

> 📦 **#100000~#5180 心跳（12-09~12-07, ~150轮监控心跳 iter 429350→434700·step~7.7-8.3s·0NaN·两autoqueue存活·L1/L2 eval逐整万完成·eval未拖训练）** → 已归档 daily-memories/2026-12-{07,08,09}.md。**关键结论**：训练长跑健康·L1 410k=59.00%/420k=59.38%/430k=56.38%/440k=54.75%·L2 410k=18.17%/420k=21.0%/430k=18.17%/440k=20.17%·S1/S2重叠实测闭合(4.1850%)·拓扑变更(.29→.12 rank0)✅·flash/blockwise FP8/torch2.8+cu129✅·P0-1 packing=100%。

> 📋 **#5300 心跳（13:24·12-07）· ✅ S1/S2 重叠.npy文档级实测任务闭合** · 实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · 逐类web 1.14%/code 0.07%/math 18.51% · vs #4221旧52.16%→降幅48.0pp · **交付**：reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html(22KB) + pretrain/measure_s1s2_overlap_npy.py

## 进度快照（#542000 · 2026-12-20 01:19）· WAITING=0
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · iter≈542000/700000（latest_checkpointed_iteration=542000·下个 544000） · 拓扑核验:master_addr=10.239.2.12·.12=node_rank0·.29=node_rank1·blockwise FP8·flash·WSD lr=1e-3 · **ckpt=542000(✅已落盘)** · next=544000 · eval@540k: L1 ✅60.50% · L2 gsm8k ✅3.0% · math ✅3.0% · humaneval ✅DONE 26.0%(26/100) · mbpp 跑中 86/100 pass@1=2.3%
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html
**ETA（口径定稿 2026-12-07 用户令）**：≈ **2027-01-03** · 剩余 ~160,000 step × 7.9 s ≈ 14.6 天 · 旧口径 `2026-12-25` 作废

**L1 eval**：**@540k ✅ COMPLETE Avg=60.50%** · L1 trend:410k=59.00%→420k=59.38%→430k=56.38%→440k=54.75%→450k=58.25%→460k=60.00%→470k=61.50%→480k=60.75%→490k=58.50%→500k=60.25%→510k=60.62%→520k=59.50%→530k=59.50%→**540k=60.50%** · 540k逐集: arc_c=29/arc_e=63/boolq=73/hellaswag=54/obqa=41/piqa=76/sciq=85/wino=63 · **@550k next(下次整万 ~00:4x+)**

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

**MiniCPM5-2B 参照线**（12-11令·llama.cpp·limit=100）：L1 Avg=66.12% / L2 Avg=58.50% · 交付: pretrain/minicpm5_2b_l1_l2_reference.json · 报告已含参照线虚线

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 监控训练健康·540k L2 eval autoqueue 跑中（gsm8k/math/humaneval ✅·mbpp 86/100 跑中→bbh/mmlu）·relay v2/data loop 健康·下个 ckpt 544000 · 当前01:19 Dec20
