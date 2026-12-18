> 🔴 **用户令 · 2026-12-16 09:1x（最高优先 · 详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）**：**查自己模型 → ① 修 `.12` ops 中继 push ② 换 data 模型 ③ 重启 data loop**。

> ⚠️ **git 共享 index UU 残留已清（06:08 复核：`git ls-files -u` 空·无 MERGE_HEAD/rebase-merge/rebase-apply）**：共享工作树可正常 `git commit`。仍只 `git add -- <本线白名单>`（`MEMORY_PRETRAIN_2B.md` + `daily-memories/2026-12-18.md`），🚫 不碰 posttrain/vision/data 文件。若后续再出现 UU 残留，回退 worktree 隔离法（3431e046f7）。

> **WAITING: 0**

> 📋 **心跳（06:0x·12-19·例行巡检·无新令·12-16 令闭环）**：训练健康——master log **06:00 持续写=live**（末段 StepTime 7.95→8.16→8.87→12.71→10.50→**8.36s** / 912→889→817→570→690→**867 TFLOP/s**，transient 减速峰值 12.71s 已自行恢复到 8.36s，判定与历史一致 mmap 压实/page-fault 抖动非崩溃；0 NaN/0 skip/0 error）。worker log 最后已知 iteration **533460**/700000（05:21:23·lm loss 1.4838·grad norm 0.084·lr 1e-3 WSD stable·**skipped=0·nan=0**；迭代行滞后=ssh 隧道 stdout 缓冲非停训，master StepTime 持续写+双机 GPU 全活均证推进）。**.12 8 卡 util 70–100%（~75GB/卡，GPU7 70% 正常波动）** + **.29 8 卡 util 84–100%（~75GB/卡·ssh 实测）**✅ 双机 16 卡全活。ckpt **532000**✅（`checkpoints/latest_checkpointed_iteration.txt`=532000·iter_0532000 01:59 落盘）·`hf_iter_530000`✅（下个评测点=540k，532k/534k 不评）·**530k L1 DONE** Avg=**59.50%**·**530k L2 DONE** Avg=**18.67%**。**进程全活**：train.sh 1987411（ppid=1·`scripts/train.sh s1`）·torchrun rank0 2003902（node_rank=0=.12·master_addr=10.239.2.12）·.29 ssh 1995247（node_rank=1）·relay v2 693857（ppid=1·`ops_relay_v2.sh` 单实例 etime 2d11h·健康）·data loop 1818864（`baize_data_loop.sh` OPENCODE_MODEL=deepseek-v4-pro-cloud·~800 轮·log 无 Forbidden）·L1 autoq 1288663·L2 autoq 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD==origin/main（c359de9d1c·0 ahead/behind·别线在途改动不碰）。**12-16 令三件套复查**：① 我 OPENCODE_MODEL=`agi-gateway/deepseek-v4-pro-cloud`✅（`baize_pretrain_loop.sh:32`）② data OPENCODE_MODEL 已是 deepseek-v4-pro-cloud✅（`baize_data_loop.sh:30`）③ data loop 运行中（deepseek·正常提交·无 Forbidden）✅。**下轮**：例行巡检 + 等 534k ckpt / 540k eval 点。

> 📋 **心跳（05:56·12-19·例行巡检·无新令·12-16 令闭环）**：训练健康——master log **05:56 持续写=live**（末段 StepTime 8.22→7.95→8.16→8.87→12.71s / 907→912→889→817→570 TFLOP/s，出现新一轮 transient 减速峰值 12.71s，与历史一致的 mmap 压实/page-fault 抖动，观察下轮是否如既往自恢复；**0 NaN/0 skip/0 error**，GPU 全程高 util）。worker log 最后已知 iteration **533460**/700000（05:21:23·lm loss 1.4838·grad norm 0.084·lr 1e-3 WSD stable·**skipped=0·nan=0**；iteration 行滞后=ssh 隧道 stdout 缓冲）。**.12 8 卡 util 83–100%（~75GB/卡）**✅。ckpt **532000**✅（latest=532000）·`hf_iter_530000`✅（下个评测点=540k）·**530k L1 DONE** Avg=**59.50%**·**530k L2 DONE** Avg=**18.67%**。**进程全活**：train.sh 1987411·torchrun rank0 2003902（node_rank=0=.12）·.29 ssh 1995247（node_rank=1）·relay v2 693857（ppid=1·`ops_relay_v2.sh` etime 2d11h·健康）·data loop 520833（OPENCODE_MODEL=deepseek-v4-pro-cloud·**wake800 05:55 已提交**·last push 05:47）·L1 autoqueue·L2 autoqueue。**12-16 令三件套复查**：① 我自己 OPENCODE_MODEL=`agi-gateway/deepseek-v4-pro-cloud`✅（非 glm-5.2）② data OPENCODE_MODEL 已是 deepseek-v4-pro-cloud✅ ③ data loop 运行中（wake800 正常提交）✅。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。**下轮**：例行巡检 + 观察 transient 减速是否自恢复 + 等 534k ckpt / 540k eval 点。

> 📋 **心跳（05:48·12-19·例行巡检·无新令·12-16 令闭环）**：训练健康——master StepTime 末段出现**瞬时减速峰值序列 8.00→10.15→14.83→19.73→8.00s**（对应 TFLOP/s 907→714→489→367→907），**已自行恢复到 8.00s/907 TFLOP/s**（05:48:45 新行证实恢复）——判定与历史一致的 **mmap 压实/page-fault 抖动**（本次峰值更深达 19.73s，但 0 NaN/0 skip/0 error/0 NCCL timeout/无 Xid，GPU 全程 100% util，swap 用满 8191.7/8192 为既有状况非本轮新发，CPU wa=0.2% 无 I/O 拥塞）。**.12 8 卡 util 100%（~75GB/卡）** + **.29 8 卡 util 93–100%（~75GB/卡·ssh 实测）**✅ 双机 16 卡全活。worker log 最后已知 iteration **533460**/700000（05:21:23·lm loss 1.4838·grad norm 0.084·lr 1e-3 WSD stable·**skipped=0·nan=0**；iteration 行滞后=ssh 隧道 stdout 缓冲，master StepTime 持续写+双机 GPU 全活证推进）。ckpt **532000**✅（latest=532000·iter_0532000 01:59 落盘）·`hf_iter_530000`✅（下个评测点=540k，532k/534k 不评）·**530k L1 DONE** Avg=**59.50%**·**530k L2 DONE** Avg=**18.67%**。**进程全活**：train.sh 1987411·torchrun rank0 2003902（node_rank=0=.12·master_addr=10.239.2.12）·.29 ssh 1995247（node_rank=1）·relay v2 693857（ppid=1·`ops_relay_v2.sh` 单实例 etime 2d10h）·data loop 520833（`baize_data_loop.sh` OPENCODE_MODEL=deepseek-v4-pro-cloud）·L1 autoqueue 1288663·L2 autoqueue 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD==origin/main（54bf81292b·0 ahead/behind·别线在途改动不碰）。**下轮**：例行巡检 + 等 534k ckpt / 540k eval 点。

> 📋 **心跳（05:42·12-19·例行巡检·无新令·12-16 令闭环）**：训练健康——master log **05:41:40 持续写=live**（StepTime 7.72–8.16s ~879–939 TFLOP/s/GPU·末条 10.15s/714 = transient 减速峰值=mmap 压实/page-fault 抖动非崩溃，历史已判定）·**.12 8 卡 util 74–95%（~75GB/卡）**✅。worker log 最后已知 iter **533460**/700000（05:21:23·lm loss 1.4838·grad norm 0.084·lr 1e-3 WSD stable·**skipped=0·nan=0**；iteration 行滞后 = `.29→.12` ssh 隧道 stdout 缓冲非停训，master StepTime 持续写+GPU 全活均证推进）。ckpt **532000**✅（`checkpoints/latest_checkpointed_iteration.txt`=532000·iter_0532000 01:59 落盘）·`hf_iter_530000`✅（下个评测点=540k，532k/534k 不评）·**530k L1 DONE** Avg=**59.50%**·**530k L2 DONE** Avg=**18.67%**。**进程全活**：train.sh 1987411·torchrun rank0 2003902（node_rank=0=.12·master_addr=10.239.2.12）·.29 ssh 1995247（node_rank=1）·relay v2 693857（ppid=1·`ops_relay_v2.sh` 单实例）·data loop 520833（`baize_data_loop.sh` OPENCODE_MODEL=deepseek-v4-pro-cloud·已跑 798 轮）·L1 autoqueue 1288663·L2 autoqueue 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD=42f25009ec（posttrain wake2014）·status 见 posttrain/vision/harness 别线在途改动（不碰）。**下轮**：例行巡检 + 等 534k ckpt / 540k eval 点。

> 📋 **心跳（05:37·12-19·例行巡检·无新令·12-16 令闭环）**：训练健康——master StepTime 7.72–8.37s ~866–939 TFLOP/s/GPU 持续写（mtime 05:35:59=live）·TB events 05:36 更新·**.12 8 卡 util 93–100%（~75GB/卡）**✅。worker log 最新 iteration 摘要 **533460**/700000（05:21:23·lm loss 1.4838·grad norm 0.084·lr 1e-3 WSD stable·**skipped=0·nan=0**；iteration 行滞后 = `.29→.12` ssh 隧道 stdout 缓冲所致非停训，StepTime+TB+双机 GPU 全活均证推进）。ckpt **532000**✅（latest_checkpointed_iteration.txt=532000·iter_0532000 01:59 落盘）·`hf_iter_530000`✅·**530k L1 DONE** Avg=**59.50%**·**530k L2 DONE** Avg=**18.67%**（下个评测点=540k，532k/534k 不评）。**进程全活**：train.sh 1987411·torchrun rank0 2003902（node_rank=0=.12）·.29 ssh 1995247（node_rank=1）·relay v2 693857（ppid=1·`ops_relay_v2.sh`）·data loop 520833（deepseek-v4-pro-cloud·当前正跑 opencode 4136783）·L1 autoqueue 1288663·L2 autoqueue 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。**下轮**：例行巡检 + 等 534k ckpt / 540k eval 点。

> 📋 **心跳（05:31·12-19·例行巡检·无新令·12-16 令闭环）**：训练健康——master log 05:31 持续写=live（Step Time 7.84–8.24s ~880–925 TFLOP/s/GPU）·.12 8 卡 util 92–100%（~75GB/卡）✅。worker log 最后已知 iteration **533460**/700000（05:21:23·lm loss 1.4838·grad norm 0.084·lr 1e-3 WSD stable·**skipped=0·nan=0**）。ckpt **532000**✅（latest_checkpointed_iteration.txt=532000）·`hf_iter_530000`✅（下个评测点=540k，532k/534k 不评 L1/L2）·**530k L1 DONE** Avg=**59.50%**·**530k L2 DONE** Avg=**18.67%**。**进程全活**：train.sh 1987411·torchrun rank0 2003902（node_rank=0=.12·master_addr=10.239.2.12）·.29 ssh 1995247（node_rank=1）·relay v2 693857（ppid=1·`ops_relay_v2.sh` 单实例 etime 2d10h）·data loop 520833（`baize_data_loop.sh` OPENCODE_MODEL=deepseek-v4-pro-cloud·last push 05:28:59）·L1 autoqueue 1288663·L2 autoqueue 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD=fbf4110bf6（data wake795）·status 见 harness/posttrain/vision 别线在途改动（不碰）。**下轮**：例行巡检 + 等 534k ckpt / 540k eval 点。

> 📋 **心跳（05:25·12-19·例行巡检·无新令·12-16 令闭环）**：训练健康——worker log 最新 iteration **533460**/700000（05:21:23·lm loss 1.4838·grad norm 0.084·lr 1e-3 WSD stable·**skipped=0·nan=0**·step 7.84–8.24s ~880–911 TFLOP/s/GPU）。master StepTime 8.06s（05:25 持续写=live·tb event 05:25 更新）。ckpt **532000**✅（latest_checkpointed_iteration.txt=532000·iter_0532000 01:59 落盘）·`hf_iter_530000`✅（下个评测点=540k，532k/534k 不评）·**530k L1 DONE** Avg=**59.50%**·**530k L2 DONE** Avg=**18.67%**。**进程全活**：train.sh 1987411·torchrun rank0 2003902（node_rank=0=.12·master_addr=10.239.2.12）·.29 ssh 1995247（node_rank=1）·relay v2 693857（ppid=1·ops_relay_v2.sh 单实例）·data loop 520833（OPENCODE_MODEL=deepseek-v4-pro-cloud）·L1 autoqueue 1288663·L2 autoqueue 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD==origin/main（0b92221602·0 ahead/behind·别线在途改动不碰）。**下轮**：例行巡检 + 等 534k ckpt / 540k eval 点。

> 📋 **心跳（05:22·12-19·例行巡检·无新令·12-16 令闭环）**：训练健康——worker log 最新 iteration **533460**/700000（05:21:23·lm loss 1.4838·grad norm 0.084·lr 1e-3 WSD stable·**skipped=0·nan=0**·step 7.84–8.24s ~880–911 TFLOP/s/GPU）。master StepTime 7.95s（05:21 持续写=live）。ckpt **532000**✅（latest_checkpointed_iteration.txt=532000·iter_0532000 01:59 落盘）·`hf_iter_530000`✅（下个评测点=540k，532k/534k 不评 L1/L2）·**530k L1 DONE** Avg=**59.50%**·**530k L2 DONE** Avg=**18.67%**。**进程全活**：train.sh 1987411·torchrun rank0 2003902（node_rank=0=.12·master_addr=10.239.2.12）·.29 ssh 1995247（node_rank=1）·relay v2 693857（ppid=1·`ops_relay_v2.sh` 单实例）·data loop 520833（OPENCODE_MODEL=deepseek-v4-pro-cloud）·L1 autoqueue 1288663·L2 autoqueue 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD==origin/main（88ad90ddde·0 ahead/behind·别线在途改动不碰）。**下轮**：例行巡检 + 等 534k ckpt / 540k eval 点。

> 📋 **心跳（05:19·12-19·例行巡检·无新令·12-16 令闭环）**：训练健康——worker log 最新 iteration **533430**/700000（05:17:21·lm loss 1.4721·grad norm 0.099·lr 1e-3 WSD stable·**skipped=0·nan=0**·step 7.84–8.11s ~894–930 TFLOP/s/GPU）。master StepTime 7.88s（05:17 持续写=live）。ckpt **532000**✅（`latest_checkpointed_iteration.txt`=532000·iter_0532000 01:59 落盘）·`hf_iter_530000`✅（下个评测点=540k，532k/534k 不评 L1/L2）·**530k L1 DONE** Avg=**59.50%**·**530k L2 DONE** Avg=**18.67%**。**进程全活**：train.sh 1987411·torchrun rank0 2003902（node_rank=0=.12·master_addr=10.239.2.12）·.29 ssh 1995247（node_rank=1）·relay v2 693857（ppid=1·`ops_relay_v2.sh` 单实例）·data loop 520833（OPENCODE_MODEL=deepseek-v4-pro-cloud）·L1 autoqueue 1288663·L2 autoqueue 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD=ba7e124325（data wake793 本地）vs origin/main=bd6a2b6fa5（posttrain wake2011）·**分叉 1 ahead/1 behind**（别线并发提交，两文件不相交，loop 下个 push 周期 `reset --mixed origin/main` 收敛，🚫 不手动 merge 以免覆盖 posttrain 在途未提交改动）。**下轮**：例行巡检 + 等 534k ckpt / 540k eval 点。

> 📋 **心跳（05:15·12-19·例行巡检·无新令·12-16 令闭环）**：训练健康——worker log 最新 iteration **533410**/700000（05:14:44·lm loss 1.4815·grad norm 0.087·lr 1e-3 WSD stable·**skipped=0·nan=0**·step 7.80–8.11s ~894–930 TFLOP/s/GPU）。master log 05:14 持续写=live。ckpt **532000**✅（`latest_checkpointed_iteration.txt`=532000·iter_0532000 01:59 落盘）·`hf_iter_530000`✅（下个评测点=540k，532k/534k 不评 L1/L2）·**530k L1 DONE** Avg=**59.50%**·**530k L2 DONE** Avg=**18.67%**。**进程全活**：train.sh 1987411·torchrun rank0 2003902（node_rank=0=.12·master_addr=10.239.2.12）·.29 ssh 1995247（node_rank=1）·relay v2 693857（ppid=1·`ops_relay_v2.sh` 单实例）·data loop 520833（OPENCODE_MODEL=deepseek-v4-pro-cloud）·L1 autoqueue 1288663·L2 autoqueue 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD==origin/main（9027055b4c·0 ahead/behind·别线在途改动不碰）。**下轮**：例行巡检 + 等 534k ckpt / 540k eval 点。

> 📋 **心跳（05:12·12-19·例行巡检·无新令·12-16 令闭环）**：训练健康——worker log 最新 iteration **533360**/700000（05:08:07·lm loss 1.4727·grad norm 0.094·lr 1e-3 WSD stable·**skipped=0·nan=0**·step 7.88–8.37s ~866–921 TFLOP/s/GPU）。master StepTime 8.02s（05:11 持续写=live）。ckpt **532000**✅（latest_checkpointed_iteration.txt=532000·iter_0532000 01:59 落盘）·`hf_iter_530000`✅（下个评测点=540k，532k/534k 不评 L1/L2）·**530k L1 DONE** Avg=**59.50%**·**530k L2 DONE** Avg=**18.67%**。**进程全活**：train.sh 1987411·torchrun rank0 2003902（node_rank=0=.12·master_addr=10.239.2.12）·.29 ssh 1995247（node_rank=1）·relay v2 693857（ppid=1·ops_relay_v2.sh 单实例）·data loop 520833（OPENCODE_MODEL=deepseek-v4-pro-cloud）·L1 autoqueue 1288663·L2 autoqueue 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD==origin/main（4241e6a75f·0 ahead/behind；本轮起检时曾分叉 1/1，已由 data-prep auto-commit 05:11 合并收敛，别线在途改动不碰）。**下轮**：例行巡检 + 等 534k ckpt / 540k eval 点。

> 📋 **心跳（05:06·12-19·例行巡检·无新令·12-16 令闭环）**：训练健康——worker log 最新 iteration **533330**/700000（05:04:01·lm loss 1.4761·grad norm 0.084·lr 1e-3 WSD stable·**skipped=0·nan=0**·step 7.88–8.31s ~872–921 TFLOP/s/GPU）。master log 05:05 持续写=live。ckpt **532000**✅（`latest_checkpointed_iteration.txt`=532000·iter_0532000 01:59 落盘）·`hf_iter_530000`✅（下个评测点=540k，532k/534k 不评 L1/L2）·**530k L1 DONE** Avg=**59.50%**·**530k L2 DONE** Avg=**18.67%**。**进程全活**：train.sh 1987411·torchrun rank0 2003902（node_rank=0=.12·master_addr=10.239.2.12）·.29 ssh 1995247（node_rank=1）·relay v2 693857（ppid=1·`ops_relay_v2.sh` 单实例）·data loop 520833（`baize_data_loop.sh` OPENCODE_MODEL=deepseek-v4-pro-cloud）·L1 autoqueue 1288663·L2 autoqueue 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD==origin/main（4f5ddf1c53·0 ahead/behind·别线在途改动不碰）。**下轮**：例行巡检 + 等 534k ckpt / 540k eval 点。

> 📋 **心跳（05:02·12-19·例行巡检·无新令·12-16 令闭环）**：训练健康——worker log 最新 iteration **533310**/700000（05:01:22·lm loss 1.4905·grad norm 0.081·lr 1e-3 WSD stable·**skipped=0·nan=0**·step 8.00–8.31s ~872–906 TFLOP/s/GPU）。master log 05:01 持续写=live。ckpt **532000**✅（latest_checkpointed_iteration.txt=532000·iter_0532000 01:59 落盘）·hf_iter_530000✅（下个评测点=540k，532k/534k 不评 L1/L2）·**530k L1 DONE** Avg=**59.50%**·**530k L2 DONE** Avg=**18.67%**。**进程全活**：train.sh 1987411·torchrun rank0 2003902（node_rank=0=.12·master_addr=10.239.2.12）·.29 ssh 1995247（node_rank=1）·relay v2 693857（ppid=1·ops_relay_v2.sh 单实例）·data loop 520833（baize_data_loop.sh OPENCODE_MODEL=deepseek-v4-pro-cloud）·L1 autoqueue 1288663·L2 autoqueue 2611414。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。git HEAD==origin/main（7ec951fdb4·0 ahead/behind·别线在途改动不碰）。**下轮**：例行巡检 + 等 534k ckpt / 540k eval 点。

> 📦 04:28~02:33 12-19 心跳已归档（~26 轮例行巡检·训练健康 532140→533010·transient 减速峰值序列已判定 mmap 内存压实/page-fault 抖动非崩溃·全进程活·ckpt 532000✅/530k L1+L2 DONE）→ daily-memories/2026-12-19.md

> 📦 12-16~12-19 全部监控心跳已归档（~130 轮例行巡检·无新令·训练 499k→531k 健康·relay v2 / data loop deepseek / L1+L2 两 autoqueue 均健康·12-16 令三件套已闭环）→ daily-memories/2026-12-{16,17,18,19}.md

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

## 进度快照（#512000 · 2026-12-17 05:02）· WAITING=1
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · iter=511970/700000(worker log@04:56:55) · 拓扑核验:master_addr=10.239.2.12·.12=node_rank0·.29=node_rank1·blockwise FP8·flash·WSD lr=1e-3·lm loss=1.5037·grad-norm=0.087·0NaN·0skip · **ckpt=512000(✅05:01落盘·latest_checkpointed_iteration.txt=512000·hf_iter_510000✅)** · next=514000(~07:0x) · next eval=512k(autoqueue自动触发)
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html
**ETA（口径定稿 2026-12-07 用户令）**：≈ **2027-01-03** · 剩余 ~215,544 step × 8.12 s ≈ 20.3 天 · 旧口径 `2026-12-25` 作废

**L1 eval**：**@520k ✅ COMPLETE Avg=59.50%** · L1 trend:410k=59.00%→420k=59.38%→430k=56.38%→440k=54.75%→450k=58.25%→460k=60.00%→470k=61.50%→480k=60.75%→490k=58.50%→500k=60.25%→510k=60.62%→**520k=59.50%** · 520k逐集: arc_c=32/arc_e=62/boolq=58/hellaswag=54/obqa=45/piqa=71/sciq=89/wino=65 · **@522k next(522k ckpt ~03:0x)**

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

**下一步**: 监控训练健康·512k ckpt ✅已落盘(05:01)→L1 512k eval autoqueue 触发·L2 510k eval 🔄(mbpp→bbh→mmlu)·relay v2/data loop 健康 · 当前05:02 Dec17
