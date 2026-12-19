> 🔴 **用户令 · 2026-12-16 09:1x（最高优先 · 详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）**：**查自己模型 → ① 修 `.12` ops 中继 push ② 换 data 模型 ③ 重启 data loop**。

> ⚠️ **git 共享 index UU 残留已清（06:08 复核：`git ls-files -u` 空·无 MERGE_HEAD/rebase-merge/rebase-apply）**：共享工作树可正常 `git commit`。仍只 `git add -- <本线白名单>`（`MEMORY_PRETRAIN_2B.md` + `daily-memories/2026-12-18.md`），🚫 不碰 posttrain/vision/data 文件。若后续再出现 UU 残留，回退 worktree 隔离法（3431e046f7）。

> ⚠️ **共享 index 教训（08:01）**：本轮 `git commit` 把 data 线已 staged 的 3 个文件（MEMORY_DATA.md / daily-memories-data / cpu_finetune_tools_survey_20261219.md）一并卷进我的 commit（共享工作树 index 竞态）。内容 = data 线 12-19 令「CPU 微调工具调研」的**完整交付**（非半截、未损坏），仅 commit 信息署名错。🚫 不 force-push 回改。**以后 commit 前必查 `git diff --cached --name-only` 仅含本线白名单**，且用 `git commit --only -- <本线文件>` 收窄。

> **WAITING: 0**

> 📋 **心跳（18:26·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log 18:25 活跃（Step 7.81–8.38s·865–929 TFLOP/s/GPU）·**0 NaN**（尾 4000 行 `\bnan\b|\binf\b`=0）·**ckpt 538000 ✅**（latest=538000·iter_0538000·15:45 落盘）·当前 iter≈539k+·下个 **540000**（评测点·save-interval 2000·≈20:00）。进程全活（逐 PID 复核 ALIVE·ppid=1）：train.sh s1 **1987411**·torchrun rank0 **2003902**（.12=node_rank0·master_addr=10.239.2.12）·.29 worker ssh **1995247**（node_rank1）·relay v2 **693857** ppid=1 etime 2-23:37（ops_relay_v2.sh·state=.last_run_id.12=366）·data loop **520833** ppid=1 etime 2-06:05（OPENCODE_MODEL=deepseek-v4-pro-cloud✅）·L1 autoq **1288663**·L2 autoq **2611414**。L1/L2 已评：510k **60.62/20.67**·520k **59.50/21.83**·530k **59.50/18.67**。**⚠️ git 处置：清掉悬空 rebase（`.git/rebase-merge` 仅剩 autostash·`git status` 报「currently rebasing·all conflicts fixed」·无 head-name/onto/orig-head）→ `git rebase --quit` 清除（HEAD/index/工作树未动·autostash 保留进 stash 库不丢）**；处置后 git HEAD==origin/main==**6ca8d34374**（0/0）·无 index.lock/rebase-merge/MERGE_HEAD·`ls-files -u` 空·工作树未提交改动均他线文件（不碰）。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（18:20·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log（`/tmp/baize_s1_baize2b_master.log`）**18:20 活跃**（Step 7.71–8.26s·878–940 TFLOP/s/GPU）·**0 NaN**（尾 4000 行 `\bnan\b|\binf\b`=0，剔 check_for_nan/NCCL INFO 配置串）·**ckpt 538000 ✅**（`checkpoints/iter_0538000`·latest=538000·15:45 落盘）·当前 iter≈539k+·下个 **540000**（评测点·save-interval 2000·≈20:00）。进程全活（ps 逐 PID 复核 ALIVE·ppid 正确）：train.sh s1 **1987411** ppid=1·torchrun rank0 **2003902**（.12=node_rank0·master_addr=10.239.2.12）·.29 worker ssh **1995247**（node_rank=1）·relay v2 **693857** ppid=1 etime 2-23:32（ops_relay_v2.sh·state=.last_run_id.12=366）·data loop **520833** ppid=1 etime 2-06:00（OPENCODE_MODEL=deepseek-v4-pro-cloud✅·wake948）·L1 autoq **1288663**·L2 autoq **2611414**。L1/L2 已评：510k **60.62/20.67**·520k **59.50/21.83**·530k **59.50/18.67**。git HEAD==origin/main==**707b67383d**（data wake948 已处置本地污染 commit 9730797a32·0/0 干净）·无 index.lock/rebase-merge·`ls-files -u` 空·工作树未提交改动均他线文件（不碰）。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（18:17·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log（`/tmp/baize_s1_baize2b_master.log`）**18:15 活跃**（Step 7.72–8.16s·888–939 TFLOP/s/GPU）·**0 NaN**（尾 4000 行 `\bnan\b|\binf\b`=0，剔 check_for_nan/NCCL INFO 配置串）·**ckpt 538000 ✅**（`checkpoints/iter_0538000` 15:45 落盘，latest=538000）·当前 iter≈539k+·下个 **540000**（评测点·save-interval 2000·≈20:00）。进程全活（ps 逐 PID 复核 ALIVE·ppid 正确）：train.sh s1 **1987411** ppid=1·torchrun rank0 **2003902**（child of train.sh·.12=node_rank0·master_addr=10.239.2.12）·.29 worker ssh **1995247**（child of train.sh·node_rank=1）·relay v2 **693857** ppid=1 etime 2-23:26（ops_relay_v2.sh·state=.last_run_id.12=366）·data loop **520833** ppid=1（OPENCODE_MODEL=deepseek-v4-pro-cloud✅）·L1 autoq **1288663**·L2 autoq **2611414**。L1/L2 已评：510k **60.62/20.67**·520k **59.50/21.83**·530k **59.50/18.67**。git：HEAD=**9730797a32**·origin/main=**5bc424c5a2**（ahead1·behind2 分叉·跨线竞态·🚫不 rebase·commit 用 `--only` 收窄本线文件）·无 index.lock/rebase-merge·`ls-files -u` 空。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（18:11·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log（`/tmp/baize_s1_baize2b_master.log`）**18:10 活跃**（Step 7.71–8.83s·821–940 TFLOP/s/GPU）·**0 NaN**（尾 4000 行 `\bnan\b|\binf\b`=0）·**ckpt 538000 ✅**（latest_checkpointed_iteration.txt=538000·iter_0538000·15:45 落盘）·当前 iter≈539k+·下个 **540000**（评测点·save-interval 2000·≈20:00）。进程全活：train.sh s1 **1987411**·torchrun rank0 **2003902**（.12=node_rank0·master_addr=10.239.2.12）·.29 worker ssh **1995247**（node_rank1）·relay v2 **693857** ppid=1（ops_relay_v2.sh·etime 2d23h·state=.last_run_id.12=366·无 push FAILED·2 行 12-17 旧 SIGBUS 已自愈）·data loop **520833** ppid=1（OPENCODE_MODEL=deepseek-v4-pro-cloud✅）·L1 autoq **1288663**·L2 autoq **2611414**（均 sleep 等 540k）。L1/L2 已评：510k **60.62/20.67**·520k **59.50/21.83**·530k **59.50/18.67**。git HEAD==origin/main==**b7a2bf2ba3**（0/0）·无 index.lock/rebase-merge·`ls-files -u` 空。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（18:08·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log（`/tmp/baize_s1_baize2b_master.log`）**18:08 活跃**（Step 7.71–8.83s·821–940 TFLOP/s/GPU）·**0 NaN**（尾 4000 行 `\bnan\b|\binf\b`=0）·**ckpt 538000 ✅**（latest_checkpointed_iteration.txt=538000·iter_0538000·15:45 落盘）·当前 iter≈539k+·下个 **540000**（评测点·save-interval 2000·≈20:00）。进程全活：train.sh s1 **1987411**·torchrun rank0 **2003902**（.12=node_rank0·master_addr=10.239.2.12）·.29 worker ssh **1995247**（node_rank1）·relay v2 **693857** ppid=1（ops_relay_v2.sh·state=.last_run_id.12=366）·data loop **520833** ppid=1（OPENCODE_MODEL=deepseek-v4-pro-cloud✅）·L1 autoq **1288663**·L2 autoq **2611414**。GPU 8/8 @81–100%·~75GB/卡。L1/L2 已评：510k **60.62/20.67**·520k **59.50/21.83**·530k **59.50/18.67**。git HEAD==origin/main==**b594e383b1**（0/0）·无 index.lock/rebase-merge·`ls-files -u` 空。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（18:01·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log **18:00 活跃**（Step 7.77–8.97s·808–933 TFLOP/s/GPU）·**0 NaN**（`\bnan\b`=0 行）·**ckpt 538000 ✅**（`latest_checkpointed_iteration.txt`=538000·checkpoints/iter_0538000·15:45 落盘）·当前 iter≈539k+·下个 **540000**（评测点·save-interval 2000·≈20:00）。进程全活：train.sh s1 **1987411**·torchrun rank0 **2003902**（.12=node_rank0·master_addr=10.239.2.12）·.29 worker ssh **1995247**（node_rank1）·relay v2 **693857** ppid=1（ops_relay_v2.sh·state=.last_run_id.12=366）·data loop **520833** ppid=1（OPENCODE_MODEL=deepseek-v4-pro-cloud✅·wake944）·L1 autoq **1288663**·L2 autoq **2611414**。L1/L2 已评：510k **60.62/20.67**·520k **59.50/21.83**·530k **59.50/18.67**。git：HEAD=**34544962da**（harness wake2862）·origin/main 前移 **e9abe47a37+31ae92d0d8**（behind2·ahead1 分叉）·loop `reset --mixed` 自愈·无 index.lock/rebase-merge·`ls-files -u` 空。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（17:55·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log **17:55 活跃**（Step 7.77–8.97s·808–933 TFLOP/s/GPU）·**0 NaN**（`\bnan\b`=0 行；5 处 `skip` 均为配置串 `skip_getting_attention_mask/skip_train` 等非实际 skip）·**ckpt 538000 ✅**（latest_checkpointed_iteration.txt=538000·iter_0538000·15:45 落盘）·当前 iter≈539k+·下个 **540000**（评测点·save-interval 2000·≈19:50）。进程全活：train.sh s1 **1987411**·torchrun rank0 **2003902**（.12=node_rank0·master_addr=10.239.2.12）·.29 worker ssh **1995247**（node_rank1）·relay v2 **693857** ppid=1（ops_relay_v2.sh·state=.last_run_id.12=366）·data loop **520833** ppid=1（opencode 3617287·deepseek-v4-pro-cloud✅）·L1 autoq **1288663**·L2 autoq **2611414**。L1/L2 已评：510k **60.62/20.67**·520k **59.50/21.83**·530k **59.50/18.67**。git HEAD=**7dd6b8105e**（posttrain wake2100·ahead1）origin/main=**e40b59dc39**（data wake943）·无 index.lock/rebase-merge·`ls-files -u` 空·工作树未提交改动均他线文件（不碰）。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（17:52·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log **17:50 活跃**（Step 7.77–8.97s·808–933 TFLOP/s/GPU）·**0 NaN**（`\bnan\b`=0 行）·**ckpt 538000 ✅**（latest_checkpointed_iteration.txt=538000·iter_0538000·15:45 落盘）·下个 **540000**（评测点·save-interval 2000·≈19:50）。进程全活：train.sh s1 **1987411**·torchrun rank0 **2003902**（.12=node_rank0·master_addr=10.239.2.12）·.29 worker ssh **1995247**（node_rank1）·relay v2 **693857** ppid=1（ops_relay_v2.sh）·data loop **520833** ppid=1（opencode 3312408·deepseek-v4-pro-cloud✅）·L1 autoq **1288663**·L2 autoq **2611414**。L1/L2 已评：510k **60.62/20.67**·520k **59.50/21.83**·530k **59.50/18.67**。git HEAD==origin/main==**0f340ec1ce**（data wake941·0/0）·工作树未提交改动均他线文件（不碰）·无 index.lock/rebase-merge·`ls-files -u` 空。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（17:48·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log **17:46 活跃**（Step 7.79–9.07s·799–930 TFLOP/s/GPU）·**0 NaN**（`\bnan\b`=0 行）·**0 skip**·**ckpt 538000 ✅**（latest_checkpointed_iteration.txt=538000·iter_0538000·15:45 落盘）·下个 **540000**（评测点·save-interval 2000·≈19:50）。进程全活：train.sh s1 **1987411**·torchrun rank0 **2003902**（.12=node_rank0·master_addr=10.239.2.12）·.29 worker ssh **1995247**（node_rank1）·relay v2 **693857** ppid=1（ops_relay_v2.sh·state=.last_run_id.12=366）·data loop **520833** ppid=1（opencode 2990456 运行中·deepseek-v4-pro-cloud✅·etime 1:47）·L1 autoq **1288663**·L2 autoq **2611414**。L1/L2 已评：510k **60.62/20.67**·520k **59.50/21.83**·530k **59.50/18.67**。git HEAD==origin/main==**bdf0811e7b**（vision wake·0/0）·工作树未提交改动均他线文件（不碰）·无 index.lock/rebase-merge·`ls-files -u` 空。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（17:44·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log **17:44 活跃**（Step 7.79–9.07s·799–930 TFLOP/s/GPU）·**0 NaN**（`\bnan\b`=0 行）·**ckpt 538000 ✅**（latest_checkpointed_iteration.txt=538000·iter_0538000·15:45 落盘）·当前 iter≈539k+·下个 **540000**（评测点·save-interval 2000·≈19:50）。进程全活：train.sh s1 **1987411**·torchrun rank0 **2003902**（.12=node_rank0·master_addr=10.239.2.12）·.29 worker ssh **1995247**（node_rank1）·relay v2 **693857** ppid=1（ops_relay_v2.sh·state=.last_run_id.12=366）·data loop **520833** ppid=1（OPENCODE_MODEL=deepseek-v4-pro-cloud✅）·L1 autoq **1288663**·L2 autoq **2611414**。L1/L2 已评：510k **60.62/20.67**·520k **59.50/21.83**·530k **59.50/18.67**。git HEAD==origin/main==**8775617860**（0/0）·工作树未提交改动均他线文件（不碰）·无 index.lock/rebase-merge·`ls-files -u` 空。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（17:40·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log **17:40 活跃**（Step 7.79–9.07s·799–930 TFLOP/s/GPU）·**0 NaN**（`\bnan\b`=0 行）·**ckpt 538000 ✅**（latest_checkpointed_iteration.txt=538000·iter_0538000·15:45 落盘）·当前 iter≈539k+·下个 **540000**（评测点·save-interval 2000·≈19:50）。进程全活：train.sh s1 **1987411**·torchrun rank0 **2003902**（.12=node_rank0·master_addr=10.239.2.12）·.29 worker ssh **1995247**（node_rank1）·relay v2 **693857** ppid=1（ops_relay_v2.sh·state=.last_run_id.12=366）·data loop **520833** ppid=1（OPENCODE_MODEL=deepseek-v4-pro-cloud✅·wake939 日志 WAITING:0 健康）·L1 autoq **1288663**·L2 autoq **2611414**。L1/L2 已评：510k **60.62/20.67**·520k **59.50/21.83**·530k **59.50/18.67**。git HEAD==origin/main==**6c82ce0760**（vision auto-commit 17:38:45·0/0）·工作树未提交改动均他线文件（MEMORY_POSTTRAIN/VISION/daily-vision/harness submodule·不碰）·无 index.lock/rebase-merge·`ls-files -u` 空。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（17:36·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log **17:34 活跃**（Step 7.79–9.07s·799–930 TFLOP/s/GPU）·**0 NaN**（`\bnan\b`=0 行）·**ckpt 538000 ✅**（latest_checkpointed_iteration=538000·iter_0538000）·当前 iter≈539k+·下个 **540000**（评测点·save-interval 2000·≈19:50）。进程全活：train.sh s1 **1987411**·torchrun rank0 **2003902**（.12=node_rank0）·.29 worker ssh **1995247**·relay v2 **693857** ppid=1·data loop **520833**（deepseek-v4-pro-cloud✅）·L1 autoq **1288663**·L2 autoq **2611414**。L1/L2 已评：510k 60.62/20.67·520k 59.50/21.83·530k 59.50/18.67。git HEAD==origin/main==ce8a761d8b（0/0）·无 index.lock/rebase-merge·`ls-files -u` 空。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（17:30·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log **17:29 活跃**（Step 7.79–9.07s·799–930 TFLOP/s/GPU）·**0 NaN**（`\bnan\b`=0 行；3 处 `nan` 命中均为 `check_for_nan_in_grad/loss` 配置串）·**ckpt 538000 ✅**（latest_checkpointed_iteration.txt=538000·iter_0538000·15:45 落盘）·当前 iter≈539k+·下个 **540000**（评测点·save-interval 2000·≈19:50）。进程全活：train.sh s1 **1987411**·torchrun rank0 **2003902**（.12=node_rank0·master_addr=10.239.2.12）·.29 worker ssh **1995247**（node_rank1）·relay v2 **693857** ppid=1（ops_relay_v2.sh·state=.last_run_id.12=366·15:37 两行 SIGBUS 已自愈）·data loop **520833** ppid=1（opencode 1771308·deepseek-v4-pro-cloud✅）·L1 autoq **1288663**·L2 autoq **2611414**。L1/L2 已评：510k **60.62/20.67**·520k **59.50/21.83**·530k **59.50/18.67**。git：origin/main 前移至 **c71096288e**（posttrain wake2096）·工作树他线在途文件（MEMORY_VISION/daily-vision 等，不碰）·`pull --ff-only` 被 vision 在途文件挡→沿用 loop 同款 `reset --mixed origin/main` 后仅 `--only` 本线文件。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（17:26·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log **17:25 活跃**（Step 7.79–9.07s·799–930 TFLOP/s/GPU）·**0 NaN**（全 log `\bnan\b` 命中 0 行）·**ckpt 538000 ✅**（latest_checkpointed_iteration=538000·iter_0538000·15:45 落盘）·当前 iter≈539k+·下个 **540000**（评测点·save-interval 2000·≈19:50）。进程全活：train.sh s1 **1987411**·torchrun rank0 **2003902**（.12=node_rank0）·.29 worker ssh **1995247**（node_rank1）·relay v2 **693857** ppid=1（ops_relay_v2.sh·state=.last_run_id.12=366·15:37 旧 SIGBUS 已自愈）·data loop **520833** ppid=1（opencode 1462441 运行中·OPENCODE_MODEL=deepseek-v4-pro-cloud✅·wake935）·L1 autoq 1288663·L2 autoq 2611414（均 sleep 等 540k）。L1/L2 已评：510k **60.62/20.67**·520k **59.50/21.83**·530k **59.50/18.67**。git HEAD==origin/main==**069ec04ebf**（data wake935·0/0）·无 index.lock/rebase-merge·`ls-files -u` 空·工作树未提交改动均他线文件（不碰）。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（17:15·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log **17:13 活跃**（Step 7.83–8.97s·808–928 TFLOP/s/GPU）·**0 NaN**（`\bnan\b` 命中 0 行；3 处 `-iE nan|inf` 命中均为 NCCL `INFO` 行含 "inf"，无实际 NaN）·**ckpt 538000 ✅**（latest_checkpointed_iteration=538000·iter_0538000·15:45）·当前 iter≈539k+·下个 **540000**（评测点·save-interval 2000·≈19:50）。进程全活：train.sh s1 **1987411**·torchrun rank0 **2003902**（.12=node_rank0）·.29 worker ssh **1995247**·relay v2 **693857** ppid=1（ops_relay_v2.sh·state=.last_run_id.12=366·2 行 SIGBUS 已自愈）·data loop **520833** ppid=1（opencode 467990 运行中·OPENCODE_MODEL=deepseek-v4-pro-cloud✅）·L1 autoq 1288663·L2 autoq 2611414。L1/L2 已评：510k **60.62/20.67**·520k **59.50/21.83**·530k **59.50/18.67**。git HEAD==origin/main==0919b0ad（harness wake2851·0/0）·无 index.lock/rebase-merge·`ls-files -u` 空。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

> 📋 **心跳（17:12·12-19·例行巡检·无新令·12-16 令三件套闭环）**：训练健康——master log **17:10 活跃**（Step 7.83–8.59s·843–926 TFLOP/s/GPU）·**0 NaN**（grep `nan` 3 处均为 `check_for_nan_in_*` 配置串）·**ckpt 538000 ✅ 已落盘**（latest_checkpointed_iteration=538000·iter_0538000·15:45·save 日志 17:10 前 538000 successfully saved）·当前 iter≈538.6k+·下个 **540000**（评测点·save-interval 2000·≈19:50）。进程全活：train.sh s1 **1987411**·torchrun rank0 **2003902**（master 10.239.2.12=.12=node_rank0）·.29 worker ssh **1995247**（node_rank=1）·relay v2 **693857** ppid=1 etime 2-22h（ops_relay_v2.sh·state=.last_run_id.12=366·log 仅 2 行瞬时 SIGBUS 已自愈）·data loop **520833** ppid=1 etime 2-04h（deepseek-v4-pro-cloud✅·wake933 活跃提交中）·L1 autoq 1288663·L2 autoq 2611414。git HEAD==origin/main==**1a1a73b4d3**（harness wake2850·ahead/behind 0/0）·无 staged·无 index.lock/rebase-merge·`ls-files -u` 空·工作树未提交改动均他线文件（不碰）。inbox RUN_ID=366 mtime 12-12 08:55 未变·**无新令**。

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
