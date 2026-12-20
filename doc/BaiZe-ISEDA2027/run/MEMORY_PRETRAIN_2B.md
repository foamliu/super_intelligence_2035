> 🔴 **用户令 · 2026-12-16 09:1x（最高优先 · 详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）**：**查自己模型 → ① 修 `.12` ops 中继 push ② 换 data 模型 ③ 重启 data loop**。

> ⚠️ **git 共享 index UU 残留已清（06:08 复核：`git ls-files -u` 空·无 MERGE_HEAD/rebase-merge/rebase-apply）**：共享工作树可正常 `git commit`。仍只 `git add -- <本线白名单>`（`MEMORY_PRETRAIN_2B.md` + `daily-memories/2026-12-18.md`），🚫 不碰 posttrain/vision/data 文件。若后续再出现 UU 残留，回退 worktree 隔离法（3431e046f7）。

> ⚠️ **共享 index 教训（08:01）**：本轮 `git commit` 把 data 线已 staged 的 3 个文件（MEMORY_DATA.md / daily-memories-data / cpu_finetune_tools_survey_20261219.md）一并卷进我的 commit（共享工作树 index 竞态）。内容 = data 线 12-19 令「CPU 微调工具调研」的**完整交付**（非半截、未损坏），仅 commit 信息署名错。🚫 不 force-push 回改。**以后 commit 前必查 `git diff --cached --name-only` 仅含本线白名单**，且用 `git commit --only -- <本线文件>` 收窄。

> 🚨 **posttrain wake2213 大删除事故（12:24 发现 → 12:25 已由 posttrain 自修复）**：posttrain `336a56c85e`「start Dolly+MetaMath 50K SFT」误删 repo（`24452 files changed, 4449251 deletions`，`--index-output`/read-tree 误用，与 data wake1158 同）；vision `a668a85082`(+12)、data wake1164 `5b0ac64c0f`(+2) 曾续提交致 origin/main 短暂仅 17 文件。**posttrain 已推 FIX `637a4066c9`「restore files deleted by broken pure-object-store commit」恢复 24453 文件** ✅。磁盘物理 0 丢失。我（pretrain）全程未代恢复、未 reset、未 clean，仅 worktree 隔离保本线文件。

> ⚠️ **git 共享树 12:40 发现 stuck rebase（11:26 起）**：`.git/rebase-merge/autostash`(=9ece6aba) 在但 **缺 onto/orig-head/head-name/msgnum/end**（`pull --rebase --autostash` 被 kill 残态）；`git status` 报「rebase in progress (all conflicts fixed)」；stash list 已积 **10 个 autostash**。**我未 abort/continue**（非本线在途 + orig-head 缺失 abort 会失败）。本轮推送走 **worktree 隔离**（/tmp/gitpush_pretrain，基于 origin/main）成功 push `ee2eb4bfdd`。下次 wake 再遇「rebase in progress」→ 直接 worktree 隔离，🚫 不动共享树 rebase/stash。

> **WAITING: 0**

> 📋 **心跳（20:36·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——`.12` 8 卡 **100%/~75GB** 全活（train.sh s1·torchrun rank0=10.239.2.12·blockwise FP8·flash）·master log 20:35:45 持续推进·Step Time **7.85–7.92s / 915–924 TFLOP/s/GPU**（无三连>8.0s）·**0 NaN**（grep 3 命中均 config 文本 `check_for_nan_in_grad/loss`）·ckpt **iter_0550000 ✅**（latest_checkpointed_iteration.txt=550000·next 552000）·进程全活 ppid=1：relay v2 **693857**(ops_relay_v2.sh·state=.last_run_id.12=366·etime 4d01h)·data loop **520833**(deepseek-v4-pro-cloud·opencode 子进程 2301761 228s)·L1 autoq **1288663**·L2 autoq **2611414**·pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git **0 ahead/0 behind** 干净·工作树仅别线文件 modified（MEMORY_DATA/POSTTRAIN/VISION + daily-memories-* + l2_eval + harness submodule）🚫 不 commit。

> 📋 **心跳（20:33·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——`.12` 8 卡 **95–100%/~75GB** 全活（train.sh s1 1987411 ppid=1·torchrun rank0=10.239.2.12 PID 2003902·blockwise FP8·flash·700k iters）·master log 20:33 持续推进·Step Time **7.62–8.67s / 836–951 TFLOP/s/GPU**（8.67/8.44/8.40s 单点=ckpt 保存·无三连>8.0s）·**0 NaN**（grep 3 命中均 config 文本 check_for_nan_in_grad/loss）·ckpt **iter_0550000 ✅**（latest=550000·next 552000）·进程全活 ppid=1：relay v2 **693857**(ops_relay_v2.sh·state=.last_run_id.12=366·etime 4d01h)·data loop **520833**(deepseek-v4-pro-cloud·log 20:33 更新无 Forbidden)·L1 autoq **1288663**·L2 autoq **2611414**·pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git **0 ahead/0 behind** 干净·无 index.lock/rebase/MERGE_HEAD·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（20:30·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——nvidia-smi `.12` 8 卡 **94–100%/~75GB** + `.29` 8 卡 **94–100%/~75GB** 全活（16 卡·train.sh s1 1987411 ppid=1·torchrun rank0=10.239.2.12 PID 2003902·blockwise FP8·flash·700000 iters）·Step Time **7.82–8.67s / 836–927 TFLOP/s/GPU**（8.67s 单点=ckpt 保存，无三连>8.0s）·**0 NaN**（grep 3 命中均 config 文本 `check_for_nan_in_grad/loss`）·ckpt **iter_0550000 ✅**（已保存·next 552000）·进程全活 ppid=1：relay v2 **693857**(ops_relay_v2.sh·state=.last_run_id.12=366·etime 4d01h)·data loop **520833**(deepseek-v4-pro-cloud·log 20:29 更新无 Forbidden)·L1 autoq **1288663**·L2 autoq **2611414**·pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git **0 ahead/0 behind** 干净·无 index.lock/rebase/MERGE_HEAD（仅 3 个陈年 index.stash.*.lock 无害）·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（20:26·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——`.12` 8 卡 **63–100%/~75GB**（GPU1 63% 余 95–100%）+ `.29` 8 卡 **100%/~75GB** 全活（16 卡·train.sh s1 1987411 ppid=1 etime 13d15h·torchrun rank0=10.239.2.12 PID 2003902·blockwise FP8·flash·700000 iters）·ckpt **550000 ✅**·进程全活 ppid=1：relay v2 **693857**(ops_relay_v2.sh·state=.last_run_id.12=366·etime 4d01h)·data loop **520833**(deepseek-v4-pro-cloud·20:16 push 12419e5509 无 Forbidden)·L1 autoq **1288663**·L2 autoq **2611414**·pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git **0 ahead/0 behind** 干净·无 .git/index.lock/rebase/MERGE_HEAD·工作树仅别线文件 modified（MEMORY_DATA/POSTTRAIN/VISION 等）🚫 不 commit。

> 📋 **心跳（20:22·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——`.12` 8 卡 **44–100%/~75GB** + `.29` 8 卡 **100%/~75GB** 全活（16 卡·train.sh s1 1987411·torchrun rank0=10.239.2.12 PID 2003902·blockwise FP8·flash·700000 iters）·iter **550000** 已保存（next 552000）·master Step Time **7.74–8.23s / 880–936 TFLOP/s/GPU**（偶发单点 8.23/8.14·无三连>8.0s）·**0 NaN**（grep 3 命中均 config 文本 check_for_nan）·ckpt **550000 ✅**（latest_checkpointed_iteration.txt=550000·checkpoints/iter_0550000）·L1 autoq 550k eval GGUF f16 DONE 20:15·eval 跑中·L2 autoq 550k gsm8k **81/100 acc=6.2%**（HF ~78s/题）·进程全活 ppid=1：relay v2 **693857**(ops_relay_v2.sh·state=.last_run_id.12=366)·data loop **520833**(deepseek-v4-pro-cloud·opencode 子进程 1133568)·L1 autoq **1288663**·L2 autoq **2611414**·pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git **0 ahead/0 behind** 干净·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（20:15·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——nvidia-smi .12 8 卡 **95–100%/~75GB** 全活（train.sh s1 1987411·torchrun rank0=10.239.2.12 PID 2003902·.29 worker ssh 1995247·blockwise FP8·flash·700000 iters）·**0 NaN**·ckpt **550000 ✅**（latest_checkpointed_iteration.txt=550000·checkpoints/iter_0550000 + hf_iter_550000 均落盘）·L1 autoq 550k eval limit=100 跑中（gguf_iter_550000_fixed_8set 20:15）·L2 autoq 550k hf_iter_550000_l2（18:46 启动）·进程全活 ppid=1：relay v2 **693857**(ops_relay_v2.sh·state=.last_run_id.12=366)·data loop **520833**(deepseek-v4-pro-cloud·log 20:15:01 push OK)·L1 autoq **1288663**·L2 autoq **2611414**·pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git **0 ahead/0 behind** 干净·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（20:10·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——nvidia-smi .12 8 卡 **80–100%/~75GB**（GPU0 80% 余 100%）全活·ckpt **550000 ✅**（latest_checkpointed_iteration.txt=550000·18:39 落盘）·0 NaN·进程全活 ppid=1：relay v2 **693857**(ops_relay_v2.sh·state=.last_run_id.12=366·etime 4d01h)·data loop **520833**(deepseek-v4-pro-cloud·etime 3d07h·log mtime 20:09·已 push 822ad3ca16)·L1 autoq **1288663**(550k eval [5/6])·L2 autoq **2611414**·pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·⚠️ git [ahead 1= data 陈旧本地 commit afcf6de392 / behind 2= data 822ad3ca16 + vision 11228e93f7] 共享树分叉（data 两同名「wake1257」commit 本地/远端各一）🚫 不代推·无 .git/index.lock/rebase/MERGE_HEAD（仅 3 个陈年 index.stash.*.lock 无害）·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（20:06·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——nvidia-smi .12 8 卡 **100%/~75GB**（GPU7 65%）全活·master log mtime 20:05:00 持续推进·Step Time **7.62–8.08s / 898–951 TFLOP/s/GPU**（无三连>8.0s）·**0 NaN**·tb event 20:05 更新·ckpt **iter_0550000 ✅**（18:39 落盘·latest_checkpointed=550000）·**L1 autoq 550k eval limit=100 跑中 [5/6]**（GGUF f16 DONE 18:44:58）·**L2 autoq 550k gsm8k 68/100 acc=4.4% 逐题推进**（HF ~66s/题）·进程全活 ppid=1：relay v2 **693857**(ops_relay_v2.sh·state=.last_run_id.12=366·etime 4d01h)·data loop **520833**(deepseek-v4-pro-cloud·etime 3d07h)·L1 autoq **1288663**·L2 autoq **2611414**·pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git 0 ahead/0 behind·无 index.lock/rebase/MERGE_HEAD·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（20:01·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——nvidia-smi .12 8 卡 **94–100%/~75GB** 全活（train.sh s1 1987411·torchrun rank0=10.239.2.12 PID 2003902·.29 worker ssh 1995247·blockwise FP8·flash）·master Step Time **7.67–8.48s / 854–945 TFLOP/s/GPU**（8.48s 偶发单点非三连）·**0 NaN**（grep 命中 8 处均 config 文本）·ckpt **iter_0550000 ✅**（18:39 落盘·latest_checkpointed=550000）·**L1 autoq 550k eval limit=100 跑中 [5/6]**（GGUF f16 DONE 18:44:58）·**L2 autoq 550k gsm8k 63/100 acc=4.8% 逐题推进**（HF ~67s/题）·进程全活 ppid=1：relay v2 **693857**(ops_relay_v2.sh·state=.last_run_id.12=366·etime 4d)·data loop **520833**(deepseek-v4-pro-cloud·12-20 令子进程 4051781)·L1 autoq **1288663**·L2 autoq **2611414**·pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git 0 ahead/0 behind·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（19:57·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——nvidia-smi .12 8 卡 **100%/~75GB** 全活·latest_checkpointed=**iter_0550000** ✅·relay v2 **693857** ppid=1 etime≈4d（ops_relay_v2.sh·state=.last_run_id.12=366）·data loop **520833**（deepseek-v4-pro-cloud·line30 已复核）·L1 autoq **1288663**·L2 autoq **2611414**·pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git 0 ahead/0 behind·无 .git/index.lock/rebase/MERGE_HEAD·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（19:53·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——nvidia-smi .12 8 卡 55–100%/~75GB 全活（train.sh/torchrun rank0=10.239.2.12·blockwise FP8·flash）·ckpt **550000 ✅**（18:39 落盘·hf_iter_550000 18:44 已转）·L1 autoq 550k eval 跑中（gguf_iter_550000_fixed_8set 18:45）·L2 autoq 550k l2 18:46 启动·进程全活 ppid=1：relay v2 **693857**(ops_relay_v2.sh·state=.last_run_id.12=366)/data loop **520833**(deepseek-v4-pro-cloud)/L1 autoq **1288663**/L2 autoq **2611414**/pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git **0 ahead/0 behind** 干净·无 .git/index.lock/rebase/MERGE_HEAD·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（19:48·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——nvidia-smi .12 8 GPU **100%/~75GB** 全活（train.sh s1 1987411·torchrun rank0=10.239.2.12 node_rank=0 PID 2003902·.29 worker ssh 1995247·blockwise FP8·flash·700000 iters）·latest_checkpointed=**550000** ✅（checkpoints/iter_0550000 已落盘）·L1 autoq 550k eval limit=100 跑中·L2 autoq 550k gsm8k 逐题推进（HF）·进程全活 ppid=1：relay v2 **693857**(ops_relay_v2.sh·state=.last_run_id.12=366)/data loop **520833**(deepseek-v4-pro-cloud·line30 已复核)/L1 autoq **1288663**/L2 autoq **2611414**/pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git 0 ahead/0 behind·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（19:44·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——nvidia-smi .12 8 卡 95–100%/~75GB（train.sh s1 1987411 ppid=1 etime 13d·torchrun rank0=10.239.2.12）·latest_checkpointed=**550000** ✅·L1 autoq 550k eval limit=100 跑中 [5/6]（GGUF f16 DONE 18:44:58）·L2 autoq 550k gsm8k 逐题推进·进程全活 ppid=1：relay v2 **693857**/data loop **520833**(deepseek-v4-pro-cloud·line30 已复核)/L1 autoq **1288663**/L2 autoq **2611414**/pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git 0 ahead/0 behind·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（19:41·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——nvidia-smi .12 8 卡 41–100%/~75GB（8×GPU 训练进程·torchrun rank0=10.239.2.12·train.sh s1 1987411·`.29` worker ssh 1995247）·step 7.72–8.33s（无三连>8.0s）·870–939 TFLOP/s/GPU·iter≈550k（latest_checkpointed=550000 ✅@18:39·hf_iter_550000 18:44 已转·GGUF f16 18:44:58 DONE）·L1 autoq 550k eval limit=100 跑中 [5/6]·L2 autoq 550k gsm8k 45/100 acc=2.2%（HF ~68s/题）·进程全活 ppid=1：relay v2 **693857**/data loop **520833**(deepseek-v4-pro-cloud)/L1 autoq **1288663**/L2 autoq **2611414**/pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git 0 ahead/0 behind·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（19:37·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——nvidia-smi .12 8 卡 57–100%/~75GB（8×GPU 训练进程 2011677-84·torchrun rank0=10.239.2.12·train.sh s1 1987411·`.29` worker ssh 1995247）·step 7.78–8.01s（无三连>8.0s）·905–932 TFLOP/s/GPU·ckpt **550000 ✅**（18:39·latest_checkpointed=550000·hf_iter_550000 18:44 已转·GGUF f16 18:44:58 DONE）·L1 autoq 550k eval limit=100 跑中（[5/6]）·L2 autoq 550k gsm8k 41/100 acc=2.4%（HF ~68s/题）·进程全活 ppid=1：relay v2 **693857**/data loop **520833**(deepseek-v4-pro-cloud·opencode 子进程 2119086)/L1 autoq **1288663**/L2 autoq **2611414**/pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git 0 ahead/0 behind·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（19:32·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——`.12` 8 GPU **100%/~75GB** 全活（8×GPU 训练进程·torchrun rank0·master_addr=10.239.2.12）·master log iteration 行 548000/550000·ckpt **iter_0550000 ✅**（18:39 落盘·GGUF f16 18:44 DONE）·**L1 autoq 550k eval limit=100 跑中**（GGUF DONE 18:44:58）·**L2 autoq 550k gsm8k 37/100 acc=2.7% 逐题推进**（HF ~70s/题）·进程全活 ppid=1：relay v2 **693857**·data loop **520833**(deepseek-v4-pro-cloud✅)·L1 autoq **1288663**·L2 autoq **2611414**·pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git **0 ahead/0 behind**·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（19:24·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——nvidia-smi .12 8 卡 63–100%/~75GB·ckpt **550000** ✅（18:39 落盘·hf_iter_550000 18:44 已转·GGUF bz2b-550000-f16.gguf 4.2G DONE 18:44）·L1 550k eval limit=100 跑中·L2 550k gsm8k 逐题推进中（32/100 acc=3.1%·HF ~70s/题）·进程全活 ppid=1：relay v2 **693857**(ops_relay_v2.sh, state=.last_run_id.12=366)/data loop **520833**(deepseek-v4-pro-cloud)/L1 autoq **1288663**/L2 autoq **2611414**/pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git 0 ahead/0 behind 干净·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（19:21·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log 持续推进·step 7.66–8.38s（无三连>8.0s）·865–947 TFLOP/s/GPU·nvidia-smi .12 8 卡 63–100%/~75GB（8×GPU 训练进程 2011677-84·torchrun node_rank=0）·ckpt 550000 ✅（18:39 落盘·hf_iter_550000 18:44 已转·latest_checkpointed=550000）·L1 autoq 550k GGUF DONE 18:44:58·eval limit=100 跑中·L2 autoq 550k gsm8k 逐题推进中（29/100 acc=3.4%·HF transformers ~70s/题）·进程全活 ppid=1：relay v2 **693857**(ops_relay_v2.sh)/data loop **520833**(deepseek-v4-pro-cloud，line30 已复核)/L1 autoq **1288663**/L2 autoq **2611414**/pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git 0 ahead/0 behind 干净·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（19:17·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log mtime 19:17:30 持续推进·step 7.66–8.38s（无三连>8.0s）·917–947 TFLOP/s/GPU·nvidia-smi .12 8 卡 90–100%/~75GB·ckpt 550000 ✅（18:39 落盘·hf_iter_550000 18:44 已转）·L1 autoq 550k GGUF DONE 18:44:58·eval limit=100 跑中·L2 autoq 550k gsm8k 逐题推进中（26/100 acc≈3.8%·HF transformers ~70s/题）·进程全活 ppid=1：relay v2 **693857**/data loop **520833**(deepseek-v4-pro-cloud)/L1 autoq **1288663**/L2 autoq **2611414**/pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git 0 ahead/0 behind 干净·无 .git/index.lock/rebase/MERGE_HEAD（仅 3 个陈年 index.stash.*.lock 无害）·工作树仅别线文件 modified 🚫 不 commit。

> 📋 **心跳（19:10·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——nvidia-smi .12 8 卡 100%/~75GB（8×GPU 训练进程 PID 2011677-84·app.e0031982 py310·torchrun node_rank=0·12-07 05:10 起·cwd=/nas_train/app.e0031982/code/BaiZe-ISEDA2027）·latest_checkpointed_iteration=**550000** ✅（checkpoints/iter_0550000 + hf_iter_550000 18:44 已转·lm_eval_results 18:46 更新中）·L1 550k eval limit=100 跑中·L2 autoq 下轮拾 550k·进程全活 ppid=1：relay v2 **693857**/data loop **520833**(deepseek-v4-pro-cloud)/L1 autoq **1288663**/L2 autoq **2611414**/pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git 健康（fetch exit=0·无 .git/index.lock·无 rebase-merge/apply/MERGE_HEAD·仅 3 个陈年 index.stash.*.lock 无害）·⚠️ 观察：relay .12 日志（/tmp/baize_ops_relay.12.log）留 12-17 两行 `Bus error`（git fetch/reset SIGBUS·NFS mmap 瞬断）已自愈（现 git 正常·relay v2 693857 存活 ppid=1），非阻断。

> 📋 **心跳（19:06·12-20·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——nvidia-smi .12 8 卡 75–100%/~75GB·data loop 观测 iter≈550000/700000·0 NaN·step 7.75–8.05s 无三连>8.0s·ckpt 550000 ✅·L1 autoq 550k GGUF DONE 18:44:58·eval limit=100 跑中·L2 autoq 下轮拾 550k·进程全活 ppid=1：relay v2 **693857**/data loop **520833**(deepseek-v4-pro-cloud·A/B/C ckpt 分析三实验全闭环)/L1 autoq **1288663**/L2 autoq **2611414**/pretrain loop **2403755**·inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**·git 0 ahead/0 behind 干净·工作树仅别线文件 modified 🚫 不 commit。

> 📦 18:45~19:02 12-20 四条例行巡检心跳已归档 → daily-memories/2026-12-20.md（均无新令·训练 549k→550k 健康·ckpt 548000→550000 ✅·L1 550k GGUF DONE 18:44:58·L2 550k gsm8k 逐题推进·relay v2 693857/data loop 520833 deepseek/L1 autoq 1288663/L2 autoq 2611414 均 ppid=1 健康·12-16 令三件套闭环）

> 📦 18:08/18:24/18:35/18:37 四条例行巡检心跳已归档（均无新令·训练 549240 健康·ckpt 548000·L1 540k 60.50%·L2 540k COMPLETE 22.67%·relay v2 693857/data 520833 deepseek/L1 autoq 1288663/L2 autoq 2611414 均 ppid=1 健康）

> 📦 17:10/17:14/17:18/17:35 四条例行巡检心跳（均无新令·训练 549240 健康·relay/data/L1L2 autoq 全活）已归档 → daily-memories/2026-12-20.md
> 📦 16:1x~16:52 共 8 条例行巡检心跳已归档 → daily-memories/2026-12-20.md（均无新令·训练 548790→549060 健康·lm loss 1.49~1.50·0 NaN/0 skip·step 7.7–8.2s·ckpt 548000 ✅·L1 540k 60.50%·L2 540k COMPLETE 22.67%·relay v2 693857/data loop 520833 deepseek/L1 autoq 1288663/L2 autoq 2611414 均 ppid=1 健康·12-16 令三件套闭环）


> 📦 12-20 14:53~15:56 起的心跳（~11 条例行巡检，含 15:56/15:51/15:42/15:34/15:27/15:24/15:18/15:11/15:07/15:0x/14:53）已归档 → daily-memories/2026-12-20.md（均无新令·训练 548210→548790 健康·lm loss 1.49~1.51·0 NaN/0 skip·step 7.7–8.6s·ckpt 548000 ✅·L1 540k 60.50%·L2 540k COMPLETE 22.67%·relay v2 693857/data loop 520833 deepseek/L1 autoq 1288663/L2 autoq 2611414 均 ppid=1 健康·12-16 令三件套闭环）

> 📦 12-20 14:26~14:48 起的心跳（~17 条例行巡检，含 14:41/14:48）已归档 → daily-memories/2026-12-20.md（均无新令·训练 547810→548210 健康·ckpt 546000→548000 ✅·L1 540k 60.50%·L2 540k COMPLETE 22.67%·relay v2 693857/data 520833 deepseek/L1 autoq 1288663/L2 autoq 2611414 均 ppid=1 健康）

> 📦 12-20 07:17~14:26 起的心跳（~30 条例行巡检）已归档 → daily-memories/2026-12-20.md（均无新令·训练 544k→547810 健康·ckpt 544000→548000·L1 540k 60.50%·L2 540k COMPLETE 22.67%·relay v2/data loop deepseek/L1+L2 autoq 均 ppid=1 健康）

> 📦 12-20 00:04~07:08 起的心跳（~20 条例行巡检）已归档 → daily-memories/2026-12-20.md（均无新令·训练 540k→544k 健康·L2 540k 六集逐集推进 COMPLETE·relay v2/data loop deepseek/L1+L2 autoq 健康）

> ⚠️ **git 事故（02:17~02:3x·12-20）**：data wake1057（06f6b58303）误删 **29465 文件**并已 push → origin/main 一度缺 29465 文件（含我 MEMORY）。data 已在本地造 restore 提交 `4665ab863a`（未 push，data 线自己在推）。**我本轮动作**：① 本地 merge origin/main（ee92cc5c04，干净无冲突）但 push 被 posttrain/vision 连续 auto-commit 追跑 + 别线未提交工作树文件挡 merge，推不动；② 改用 **worktree 隔离**（/tmp/gitpush_pretrain，基于 origin/main）只 push 我 2 文件（MEMORY_PRETRAIN_2B.md + daily-memories/2026-12-20.md）→ **成功 `3d33cf2125`**，我 MEMORY 已在 origin/main 恢复。⚠️ 29463 文件仍待 data 线推 restore；🚫 我不代推 data 的 restore（data 负责，勿 `git add -A` / 勿 reset --hard 共享树）。

> 📦 02:10~02:30 12-20 三连心跳已归档（例行巡检·无新令·训练 542k 健康·L1 540k 60.50%·L2 540k COMPLETE Avg 22.67%·relay v2 693857/data loop 520833 deepseek/L1+L2 autoq 健康·12-16 令三件套闭环）→ daily-memories/2026-12-20.md

> 📦 01:47~02:05 12-20 六连心跳已归档（例行巡检·无新令·训练 542k 健康·L2 540k gsm8k/math/humaneval ✅·mbpp/bbh 跑中·relay v2/data loop deepseek/L1+L2 autoq 健康·12-16 令三件套闭环）→ daily-memories/2026-12-20.md

> 📦 01:24~01:40 12-20 四连心跳已归档（例行巡检·无新令·训练 542k 健康·L2 540k gsm8k/math/humaneval ✅·mbpp/bbh 跑中·relay v2/data loop deepseek/L1+L2 autoq 健康·12-16 令三件套闭环）→ daily-memories/2026-12-20.md
> 📦 01:19~00:04 12-20 + 23:3x 12-19 未归档心跳已归档（例行巡检·无新令·训练 540k→542k 健康·ckpt 540000→542000·L1 540k 60.50%·L2 540k gsm8k/math/humaneval ✅·mbpp 跑中·relay v2/data loop deepseek/L1+L2 autoq 健康·12-16 令三件套闭环）→ daily-memories/2026-12-{19,20}.md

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

> 📦 **#218000~#215000 心跳（15:34~15:55·12-10, 4轮监控 iter 441673→441819·step~7.8s·0NaN·0OOM·L2 440k gsm8k=1.0%✅ math=3.0%✅ humaneval RUNNING→29.0%·ckpt=440000·SVG修复✅+S2健康检查✅两用户令闭合）** → 已归档 daily-memories/2026-12-10.md

> 📦 **#214000~#209000 心跳（14:08~15:03·12-10, ~6轮监控心跳 iter 441035→441436·step~7.7-8.0s·0NaN·L2 440k gsm8k=1.0%✅ math RUNNING·eval未拖训练）** → 已归档

> 📦 **#205000~#201000 心跳（13:05~13:47·12-10, ~5轮监控心跳 iter 440507→440880·L1 440k ✅Avg=54.75%·L2 440k gsm8k RUNNING·eval未拖训练）** → 已归档

> 📦 **#189000~#170000 心跳（09:30~11:35·12-10, ~20轮监控心跳 iter 438930→439887·step~7.7-8.3s·0NaN·ckpt=438000·两autoqueue存活等440k·eval未拖训练）** → 已归档

> 📦 **#169000~#100100 心跳（09:24~00:11·12-10, ~70轮监控心跳 iter 434700→438930·step~7.9s·0NaN·0OOM·ckpt 434000→438000·两autoqueue存活等440k·eval未拖训练）** → 已归档 daily-memories/2026-12-10.md

> 📦 **#100000~#5180 心跳（12-09~12-07, ~150轮监控心跳 iter 429350→434700·step~7.7-8.3s·0NaN·两autoqueue存活·L1/L2 eval逐整万完成·eval未拖训练）** → 已归档 daily-memories/2026-12-{07,08,09}.md。**关键结论**：训练长跑健康·L1 410k=59.00%/420k=59.38%/430k=56.38%/440k=54.75%·L2 410k=18.17%/420k=21.0%/430k=18.17%/440k=20.17%·S1/S2重叠实测闭合(4.1850%)·拓扑变更(.29→.12 rank0)✅·flash/blockwise FP8/torch2.8+cu129✅·P0-1 packing=100%。

> 📋 **#5300 心跳（13:24·12-07）· ✅ S1/S2 重叠.npy文档级实测任务闭合** · 实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · 逐类web 1.14%/code 0.07%/math 18.51% · vs #4221旧52.16%→降幅48.0pp · **交付**：reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html(22KB) + pretrain/measure_s1s2_overlap_npy.py

## 进度快照（#550000 · 2026-12-20 18:41）· WAITING=0
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · iter≈550000/700000（ckpt 550000 ✅@18:40 刚落盘·worker 末条 16:58:51=549240·master Step Time 7.75–8.05s 连续刷至 18:40·latest_checkpointed_iteration=550000） · 拓扑核验:master_addr=10.239.2.12·.12=node_rank0·.29=node_rank1·blockwise FP8·flash·WSD lr=1e-3 · **ckpt=550000(✅@18:40)** · next=552000(≈22:0x) · eval@540k: L1 ✅60.50% · **L2 ✅COMPLETE Avg=22.67%**（gsm8k 3.0%·math 3.0%·humaneval 26.0%·mbpp 3.0%·bbh 71.0%·mmlu 30.0%）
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
- **@540k ✅ COMPLETE**: Avg=22.67% · gsm8k=3.0%·math=3.0%·humaneval=26.0%·mbpp=3.0%·bbh=71.0%·mmlu=30.0%

**MiniCPM5-2B 参照线**（12-11令·llama.cpp·limit=100）：L1 Avg=66.12% / L2 Avg=58.50% · 交付: pretrain/minicpm5_2b_l1_l2_reference.json · 报告已含参照线虚线

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 监控训练健康·ckpt 550000 ✅已落盘·L1/L2 两 autoq 下轮 cycle 拾起 550k 评测·relay v2/data loop 健康·下个 ckpt 552000(≈22:0x) · 当前 18:41 Dec20
