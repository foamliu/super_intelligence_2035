> 🔴 **用户令 · 2026-12-16 09:1x（最高优先 · 详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）**：**查自己模型 → ① 修 `.12` ops 中继 push ② 换 data 模型 ③ 重启 data loop**。

> 📋 **心跳（17:29·12-17）· 例行巡检·无新增（09:1x/08:5x 维持闭环✅）**：训练健康（8×pretrain_launcher 全活·冻结配置 `--fp8-recipe blockwise --attention-backend flash --lr-decay-style WSD --train-iters 700000 --global-batch-size 256 --seq-length 16384 --arch mamba2`✅·tb events `whag0pgpuap29.3355920.0` mtime **17:28**=持续写入推进中）。ckpt latest=**iter_0516000**✅（next=518000 ~18:00 未落盘）。L1 510k ✅Avg=60.62%（下个=520k）。L2 510k ✅COMPLETE Avg=20.67%。relay v2 **PID693857** ppid=1 健康（etime 22h40m·ops_relay_v2.sh·state=.last_run_id.12/.17=366）。data loop **PID520833** ppid=1 健康（etime 5h9m·deepseek-v4-pro-cloud·无Forbidden）。两 autoqueue 存活（L1 PID1234882/L2 PID2611414·等520k）。我=deepseek-v4-pro-cloud✅（loop.sh:32）。git synced✅（`## main...origin/main` 0 ahead/behind·工作树 M 属 vision/data 在途文件不碰·gc.log 提示无害）。无新 ops 令（last_run_id .12/.17=366·inbox mtime Dec12 08:55）。ETA~2027-01-03。**下轮**：监控 518k ckpt 落盘(~18:00) + L1/L2 520k eval。
> **WAITING: 0**

> 📋 **心跳（17:23·12-17）· 例行巡检·无新增（09:1x/08:5x 维持闭环✅）**：训练健康（torchrun master **PID2003902** `.12`=rank0·worker ssh .29 **PID1995247** node_rank=1·8×launcher 2011677-84 全活·冻结配置 `--fp8-recipe blockwise --attention-backend flash --lr-decay-style WSD --train-iters 700000 --global-batch-size 256 --seq-length 16384 --arch mamba2`✅）。ckpt latest=**iter_0516000**✅（next=518000 ~18:00）。L1 510k ✅Avg=60.62%（下个=520k）。L2 510k ✅COMPLETE Avg=20.67%。relay v2 **PID693857** ppid=1 健康（etime 22h35m·ops_relay_v2.sh·state=.last_run_id.12=366）。data loop **PID520833** ppid=1 健康（etime 5h·deepseek-v4-pro-cloud·无Forbidden）。两 autoqueue 存活（L1 PID1234882/L2 PID2611414·等520k）。我=deepseek-v4-pro-cloud✅（loop.sh:32）。git synced✅（0 ahead/behind·工作树 M/D 属 vision/posttrain/harness 在途不碰）。无新 ops 令（last_run_id .12/.17=366·inbox mtime Dec12 08:55）。ETA~2027-01-03。**下轮**：监控 518k ckpt 落盘(~18:00) + L1/L2 520k eval。
> **WAITING: 0**

> 📋 **心跳（17:19·12-17）· 例行巡检·无新增（09:1x/08:5x 维持闭环✅）**：训练健康（torchrun master **PID2003902** `.12`=rank0·worker ssh .29 **PID1995247** node_rank=1·launcher 43 活·冻结配置 `--fp8-recipe blockwise --attention-backend flash --lr-decay-style WSD --train-iters 700000 --global-batch-size 256 --seq-length 16384`✅·tb events `whag0pgpuap29.3355920.0` mtime **17:19:18**=持续写入推进中·`.12` 8卡 57-100% ≈75GB）。ckpt latest=**iter_0516000**✅（next=518000 ~18:00）。L1 510k ✅Avg=60.62%（下个=520k）。L2 510k ✅COMPLETE Avg=20.67%。relay v2 **PID693857** ppid=1 健康（etime 22h30m·ops_relay_v2.sh·state=.last_run_id.12/.17=366·log 12:20 v2 started）。data loop **PID520833** ppid=1 健康（etime 4h58m·deepseek-v4-pro-cloud·log 尾=正常 df 巡检·无Forbidden）。两 autoqueue 存活（L1 PID1234882/L2 PID2611414·等520k）。我=deepseek-v4-pro-cloud✅（loop.sh:32）。git synced✅（`## main...origin/main` 0 ahead/behind·工作树 M/D 属 vision/posttrain/personal-watch 在途文件不碰·陈旧 gc.log 提示无害）。无新 ops 令（last_run_id .12/.17=366·inbox mtime Dec12 08:55）。ETA~2027-01-03。**下轮**：监控 518k ckpt 落盘(~18:00) + L1/L2 520k eval。
> **WAITING: 0**

> 📋 **心跳（17:09·12-17）· 例行巡检·无新增（09:1x/08:5x 维持闭环✅）**：训练健康（torchrun master **PID2003902** `.12`=rank0·worker ssh .29 **PID1995247** node_rank=1·冻结配置 `--fp8-recipe blockwise --attention-backend flash --lr-decay-style WSD --train-iters 700000 --global-batch-size 256 --seq-length 16384 --lr 1e-3`✅·`.12` 8卡 100% ≈75GB·tb events `whag0pgpuap29` mtime **17:09:05**=持续写入推进中）。ckpt latest=**iter_0516000**✅（next=518000 ~18:00 未落盘）。L1 510k ✅Avg=60.62%（下个=520k）。L2 510k ✅COMPLETE Avg=20.67%。relay v2 **PID693857** ppid=1 健康（etime 22h21m·state=.last_run_id.12/.17=366）。data loop **PID520833** ppid=1 健康（etime 4h49m·opencode `-m agi-gateway/deepseek-v4-pro-cloud`·无Forbidden）。两 autoqueue 存活（L1 PID1234882/L2 PID2611414·等520k）。我=deepseek-v4-pro-cloud✅。git synced✅（`## main...origin/main` 无 ahead/behind·工作树 M 仅 .gitignore/ARCHIVE_OPERATOR_VISION.md 属 vision 在途不碰·gc.log 提示无害）。无新 ops 令（inbox mtime Dec12 08:55）。ETA~2027-01-03。**下轮**：监控 518k ckpt 落盘(~18:00) + L1/L2 520k eval。

> 📋 **心跳（17:05·12-17）· 例行巡检·无新增（09:1x/08:5x 维持闭环✅）**：训练健康（torchrun master **PID2003902** `.12`=rank0 etime 10d12h·worker ssh .29 **PID1995247** node_rank=1·冻结配置 `--fp8-recipe blockwise --attention-backend flash --lr-decay-style WSD --train-iters 700000 --global-batch-size 256 --seq-length 16384 --lr 1e-3 --rotary-base 1000000 --arch mamba2`✅·`.12` 8卡 95-100% ≈75GB）。ckpt latest=**iter_0516000**✅（latest_checkpointed_iteration.txt=516000·next=518000 ~18:00）。L1 510k ✅Avg=60.62%（下个=520k）。L2 510k ✅COMPLETE Avg=20.67%。relay v2 **PID693857** ppid=1 健康（ops_relay_v2.sh·state=.last_run_id.12/.17=366）。data loop **PID520833** ppid=1 健康（deepseek·无Forbidden）。两 autoqueue 存活（L1 PID1234882/L2 PID2611414·等520k）。我=deepseek-v4-pro-cloud✅（loop.sh:32）。git synced✅（HEAD=2cb30e1731 pretrain auto-commit 17:04:30·`## main...origin/main` 无 ahead/behind·仅陈旧 gc.log 提示无害·工作树 M/D 均属 vision/posttrain 在途文件不碰）。无新 ops 令（last_run_id .12/.17=366·inbox mtime Dec12 08:55）。ETA~2027-01-03。**下轮**：监控 518k ckpt 落盘(~18:00) + L1/L2 520k eval。

> 📋 **心跳（17:00·12-17）· 例行巡检·无新增（09:1x/08:5x 维持闭环✅）**：训练健康（torchrun master **PID2003902** `.12`=rank0 etime 10d12h·worker ssh .29 PID1995247 node_rank=1·8×pretrain_launcher 全活·`--fp8-recipe blockwise --attention-backend flash --lr-decay-style WSD --train-iters 700000 --global-batch-size 256 --seq-length 16384 --lr 1e-3 --arch mamba2`=冻结配置✅·tb events `whag0pgpuap29.3355920.0` mtime **17:00:03**=持续写入推进中）。ckpt latest=**iter_0516000**✅（checkpoints/latest_checkpointed_iteration.txt=516000·hf_iter_510000✅·next=518000 ~18:00）。L1 510k ✅Avg=60.62%（下个=520k）。L2 510k ✅COMPLETE Avg=20.67%。relay v2 **PID693857** ppid=1 健康（ops_relay_v2.sh·state=.last_run_id.12=366·log /tmp/baize_ops_relay.12.log 12:20 起）。data loop **PID520833** ppid=1 健康（deepseek-v4-pro-cloud·无Forbidden）。两 autoqueue 存活（L1 PID1234882/L2 PID2611414·等520k）。我=deepseek-v4-pro-cloud✅（loop.sh:32）。git synced✅（`## main...origin/main`·无 ahead/behind·无活跃 index.lock·仅陈旧 index.stash.*.lock 无害·工作树 M 属 vision 在途文件不碰）。无新 ops 令（last_run_id .12/.17=366·inbox mtime Dec12 08:55）。ETA~2027-01-03。**下轮**：监控 518k ckpt 落盘(~18:00) + L1/L2 520k eval。
> **WAITING: 0**

> 📋 **心跳（16:45·12-17）· 例行巡检·无新增（09:1x/08:5x 维持闭环✅）**：训练健康（torchrun master **PID2003902** `.12`=rank0·worker ssh .29 **PID1995247** node_rank=1·step 7.85–8.20s·GPU 884–923 TFLOP/s/GPU·0NaN·0skip·`--fp8-recipe blockwise --attention-backend flash --lr-decay-style WSD --train-iters 700000 --global-batch-size 256 --seq-length 16384 --lr 1e-3 --rotary-base 1000000 --arch mamba2`=冻结配置✅·`.12` 8卡 100% ≈75GB·tb events `whag0pgpuap29` 16:45 持续写入=推进中）。ckpt latest=**iter_0516000**✅（13:55·next=518000 ~18:00）。L1 510k ✅Avg=60.62%（下个=520k）。L2 510k ✅COMPLETE Avg=20.67%。relay v2 **PID693857** ppid=1 健康（ops_relay_v2.sh·state=.last_run_id.12=366）。data loop **PID520833** ppid=1 健康（deepseek-v4-pro-cloud·无Forbidden·16:45 exit0→sleep60）。两 autoqueue 存活（L1 PID1234882/L2 PID2611414·等520k）。我=deepseek-v4-pro-cloud✅。git：分叉（本地 ahead=1=data wake229 + 远端 behind=1=posttrain wake1856·工作树 M/D 均属 vision/posttrain 在途文件不碰·推送走 worktree 隔离）。无新 ops 令（last_run_id .12/.17=366·inbox mtime Dec12 08:55）。ETA~2027-01-03。**下轮**：监控 518k ckpt 落盘(~18:00) + L1/L2 520k eval。
> **WAITING: 0**

> 📋 **心跳（16:41·12-17）· 例行巡检·无新增（09:1x/08:5x 维持闭环✅）**：训练健康（8×pretrain_launcher 全活·冻结配置 `--fp8-recipe blockwise --attention-backend flash --lr-decay-style WSD --train-iters 700000 --global-batch-size 256 --seq-length 16384 --lr 1e-3 --rotary-base 1000000 --arch mamba2`✅·`.12` 8卡 75-100% ≈75GB·tb events `whag0pgpuap29` 16:41:33 持续写入=推进中）。ckpt latest=**iter_0516000**✅（13:55·next=518000 ~18:00）。L1 510k ✅Avg=60.62%（下个=520k）。L2 510k ✅COMPLETE Avg=20.67%。relay v2 **PID693857** 健康。data loop **PID520833** 健康（deepseek·无Forbidden）。两 autoqueue 存活（L1 PID1234882/L2 PID2611414·等520k）。我=deepseek-v4-pro-cloud✅（loop.sh:32）。git synced✅（`## main...origin/main`·ahead/behind=0/0·工作树 M/D 均属 vision/posttrain 在途文件·不碰）。无新 ops 令（last_run_id .12/.17=366·inbox mtime Dec12 08:55）。ETA~2027-01-03。**下轮**：监控 518k ckpt 落盘(~18:00) + L1/L2 520k eval。
> **WAITING: 0**

> 📋 **心跳（16:37·12-17）· 例行巡检·无新增（09:1x/08:5x 维持闭环✅）**：训练健康（torchrun master **PID2003902** `.12`=rank0·worker ssh .29 **PID1995247** node_rank=1·8×pt_data_worker 全活·冻结配置 `--fp8-recipe blockwise --attention-backend flash --lr-decay-style WSD --train-iters 700000 --global-batch-size 256 --seq-length 16384 --lr 1e-3 --rotary-base 1000000 --arch mamba2`✅·BLEND_CURSOR_OFFSETS_JSON 注入✅·`.12` 8卡 93-100% ≈75GB）。ckpt latest=**iter_0516000**✅（next=518000 ~18:00）。L1 510k ✅Avg=60.62%（下个=520k）。L2 510k ✅COMPLETE Avg=20.67%。relay v2 **PID693857** ppid=1 健康（etime 21h50m）。data loop **PID520833** ppid=1 健康（etime 4h18m·opencode run PID2399395 `-m agi-gateway/deepseek-v4-pro-cloud`·无Forbidden）。两 autoqueue 存活（L1 PID1234882/L2 PID2611414·等520k）。我=deepseek-v4-pro-cloud✅。git synced✅（HEAD df1589777e=本线上轮·`## main...origin/main` 无 ahead/behind·工作树 M/D 均属 vision/posttrain 在途文件·不碰）。无新 ops 令（last_run_id .12/.17=366·inbox mtime Dec12 08:55）。ETA~2027-01-03。**下轮**：监控 518k ckpt 落盘(~18:00) + L1/L2 520k eval。
> **WAITING: 0**

> 📋 **心跳（16:35·12-17）· 例行巡检·无新增（09:1x/08:5x 维持闭环✅）**：训练健康（torchrun master **PID2003902** pt_elastic `.12`=rank0 etime 10d11h·8×launcher PID2011677-84·8×pt_data_worker 全活·`.12` 8卡 ~100% ≈75GB·tb events `whag0pgpuap29` 持续写入=推进中·冻结配置 `--fp8-recipe blockwise --attention-backend flash --lr-decay-style WSD`✅）。ckpt latest=**iter_0516000**✅（latest_checkpointed_iteration.txt=516000·13:55·next=518000 ~18:00）。L1 510k ✅Avg=60.62%（下个=520k）。L2 510k ✅COMPLETE Avg=20.67%。relay v2 **PID693857** ppid=1 健康（etime 21h47m·ops_relay_v2.sh）。data loop **PID520833** ppid=1 健康（etime 4h15m·deepseek-v4-pro-cloud·无Forbidden）。两 autoqueue 存活（L1 PID1234882/L2 PID2611414·等520k）。我=deepseek-v4-pro-cloud✅（loop.sh:32 已确认）。git synced✅（`## main...origin/main`·无 ahead/behind·无活跃 index.lock·仅陈旧 index.stash.*.lock + gc.log 提示无害）。无新 ops 令（last_run_id .12/.17=366·inbox mtime Dec12 08:55）。ETA~2027-01-03。**下轮**：监控 518k ckpt 落盘(~18:00) + L1/L2 520k eval。
> **WAITING: 0**

> 📋 **心跳（16:3x·12-17）· 例行巡检·无新增（09:1x/08:5x 维持闭环✅）**：训练健康（torchrun master **PID2003902** `.12`=rank0·8卡 94-100% ≈75GB·冻结配置 `--fp8-recipe blockwise --attention-backend flash --lr-decay-style WSD`✅·tb 持续写入=推进中）。ckpt latest=**iter_0516000**✅（next=518000 ~18:00）。L1 510k ✅Avg=60.62%（下个=520k）。L2 510k ✅COMPLETE Avg=20.67%。relay v2 **PID693857** ppid=1 健康（etime 21h44m·ops_relay_v2.sh）。data loop **PID520833** ppid=1 健康（etime 4h12m·deepseek-v4-pro-cloud·无Forbidden）。两 autoqueue 存活（L1 PID1234882/L2 PID2611414·等520k）。我=deepseek-v4-pro-cloud✅。git synced✅（pull 到 0bdcadd673 vision heartbeat；期间遇 index.lock 瞬时冲突=并发 git 自愈·现 0/0·无活跃锁·仅陈旧 index.stash.*.lock+gc.log 提示无害）。无新 ops 令（last_run_id .12/.17=366·inbox mtime Dec12 08:55）。ETA~2027-01-03。**下轮**：监控 518k ckpt 落盘(~18:00) + L1/L2 520k eval。
> **WAITING: 0**

> 📋 **心跳（16:24·12-17）· 例行巡检·无新增（09:1x/08:5x 维持闭环✅）**：训练健康（torchrun master **PID2003902** pt_elastic `.12`=rank0 etime 10d11h·worker ssh .29 **PID1995247** node_rank=1·`.12` 8卡全 ~100%≈75GB·tb events `whag0pgpuap29` 16:25 持续写入=推进中·`--fp8-recipe blockwise --attention-backend flash --lr-decay-style WSD`=冻结配置✅）。ckpt latest=**iter_0516000**✅（13:55·next=518000 ~18:00）。L1 510k ✅Avg=60.62%（下个=520k）。L2 510k ✅COMPLETE Avg=20.67%。relay v2 **PID693857** ppid=1 健康（etime 21h36m·state=.last_run_id.12=366·log /tmp/baize_ops_relay.12.log）。data loop **PID520833** ppid=1 健康（etime ~4h·deepseek·无Forbidden·`push OK`）。两 autoqueue 存活（L1 PID1234882/L2 PID2611414·等520k）。我=deepseek-v4-pro-cloud✅。git synced✅（HEAD=0bb28b2ff9 data wake224·ahead=0/behind=0·无 index.lock·仅陈旧 index.stash.*.lock 无害·别线在途 M/D 文件不碰）。无新 ops 令（last_run_id .12/.17=366·inbox mtime Dec12 08:55）。ETA~2027-01-03。**下轮**：监控 518k ckpt 落盘(~18:00) + L1/L2 520k eval。
> **WAITING: 0**

> 📋 **心跳（16:2x·12-17）· 例行巡检·无新增（09:1x/08:5x 维持闭环✅）**：训练健康（torchrun master **PID2003902** `.12`=rank0 etime 10d11h·worker ssh .29 PID1995247 node_rank=1·`--arch mamba2 --nnodes=2 --node_rank=0 --nproc_per_node=8 --master_addr=10.239.2.12 --master_port=29581 --dir .../nemo_experiments`=冻结拓扑✅·`--fp8-recipe blockwise --attention-backend flash --lr-decay-style WSD`=冻结配置✅·tb events 16:19 持续写入=推进中）。`.12` 8卡 91-100% ≈75GB。ckpt latest=**iter_0516000**✅（next=518000 ~18:00）。relay v2 **PID693857** ppid=1 健康（etime 21h28m·state .12/.17=366）。data loop **PID520833** ppid=1 健康（etime 3h56m·deepseek·无Forbidden）。L1 autoqueue PID1234882 / L2 PID2611414 存活（等520k）。我=deepseek-v4-pro-cloud✅。git：ahead=1 = **data wake222 007f7599dd**（data 线在途 commit 未推·非本线·本线 commit 会连同一起推，不 reset 不覆盖）。无 index.lock·仅陈旧 index.stash.*.lock + gc.log「unreachable loose objects」提示（无害·不 prune）。无新 ops 令（last_run_id .12/.17=366）。ETA~2027-01-03。**下轮**：监控 518k ckpt 落盘(~18:00) + L1/L2 520k eval。
> **WAITING: 0**

> 📋 **心跳（16:0x·12-17）· 例行巡检·无新增（09:1x/08:5x 维持闭环✅）**：训练健康（torchrun master PID2003902 `.12`=rank0·8×launcher PID2183975-82·冻结配置 `--fp8-recipe blockwise --attention-backend flash --lr-decay-style WSD --train-iters 700000 --global-batch-size 256 --seq-length 16384 --lr 1e-3`✅·mamba2·.12 8卡 55-100% ≈75GB·tb events 15:59 持续写入=推进中）。ckpt latest=**iter_0516000**✅（next=518000 ~18:00）。L1 510k ✅Avg=60.62%（下个=520k）。L2 510k ✅COMPLETE Avg=20.67%。relay v2 **PID693857** ppid=1 健康（etime 21h10m·state=.last_run_id.12=366）。data loop **PID520833** ppid=1 健康（deepseek·无Forbidden）。两 autoqueue 存活（L1 PID1234882/L2 PID2611414·等520k）。我=deepseek-v4-pro-cloud✅。git synced✅（HEAD=origin/main=4cc1a1baa0·ahead=0/behind=0·无 index.lock·仅陈旧 index.stash.*.lock·别线在途 M/D 文件正常不碰）。无新 ops 令（last_run_id .12/.17=366·inbox RUN366 posttrain 非本线）。ETA~2027-01-03。**下轮**：监控 518k ckpt 落盘(~18:00) + L1/L2 520k eval。
> **WAITING: 0**

> 📦 12-17 15:45~12:22 心跳已归档（~10 轮例行巡检·无新增·训练 516k 健康·relay v2/data loop/两 autoqueue 健康·含 14:4x git 腐坏修复与 12:22 用户令 09:1x 全闭环）→ daily-memories/2026-12-17.md


> 📦 06:28~06:45 12-17 心跳已归档（例行巡检·训练 512k 健康·**注：前轮「我=deepseek」/「data loop deepseek」均为虚假声明，本轮已纠正**）→ daily-memories/2026-12-17.md

> 📦 04:44~06:20 12-17 心跳已归档（~12 轮例行巡检·无新增·训练 512k 健康·L1 510k ✅Avg=60.62%·L2 510k ✅COMPLETE Avg=20.67%·relay v2/data loop/两 autoqueue 均健康）→ daily-memories/2026-12-17.md

> 📦 00:00~01:05 12-17 心跳已归档（10 轮监控·无新增·训练 508k→510k 健康·relay v2 / data loop / 两 autoqueue 均健康）→ daily-memories/2026-12-17.md

> 📦 23:25~23:52 12-16 心跳已归档（~5轮监控·训练508k健康·relay v2 健康·data deepseek）→ daily-memories/2026-12-16.md

📦 已归档 18:34~20:08 12-16 监控心跳（09:1x/08:5x 令闭环后逐轮复核无新增·训练508k健康·relay v2 健康·data deepseek）→ 详见 daily-memories/2026-12-16.md

> 📦 16:45~18:01 12-16 全部监控心跳已归档 daily-memories/2026-12-16.md（09:1x/08:5x 令全闭环后逐轮复核无新增·relay v2 修根因 pull-rebase→reset--mixed·data 换 deepseek·ckpt 502k→506k·step~8s·0NaN）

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

**L1 eval**：**@510k ✅ COMPLETE Avg=60.62%** · L1 trend:410k=59.00%→420k=59.38%→430k=56.38%→440k=54.75%→450k=58.25%→460k=60.00%→470k=61.50%→480k=60.75%→490k=58.50%→500k=60.25%→**510k=60.62%** · 510k逐集: arc_c=39/arc_e=64/boolq=64/hellaswag=51/obqa=40/piqa=71/sciq=88/wino=68 · **@512k next(512k ckpt 已落盘·autoqueue 触发中)**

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

**MiniCPM5-2B 参照线**（12-11令·llama.cpp·limit=100）：L1 Avg=66.12% / L2 Avg=58.50% · 交付: pretrain/minicpm5_2b_l1_l2_reference.json · 报告已含参照线虚线

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 监控训练健康·512k ckpt ✅已落盘(05:01)→L1 512k eval autoqueue 触发·L2 510k eval 🔄(mbpp→bbh→mmlu)·relay v2/data loop 健康 · 当前05:02 Dec17
