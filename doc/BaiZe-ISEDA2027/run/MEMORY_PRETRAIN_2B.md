> 🔴 **用户令 · 2026-12-16 09:1x（最高优先 · 详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）**：**查自己模型 → ① 修 `.12` ops 中继 push ② 换 data 模型 glm-5.2→deepseek-v4-pro-cloud ③ 重启 data loop**。已闭环。

> ⚠️ **git 共享 index UU 残留（复发）**：vision 线 merge 残态会周期性留下 UU 未合并项（`MEMORY_VISION.md` / `daily-memories-vision/*`）。🚫 不碰别线 UU 文件、不 `reset`、不 `git add -A`、不 abort/continue 别线 rebase。**本线提交一律 worktree 隔离**：`git worktree add --detach /tmp/gitpush_pretrain origin/main` → cp 本线 2 文件 → `git add -- <本线白名单>` → commit → `git push origin HEAD:main` → `git worktree remove --force`。commit 前必查 `git diff --cached --name-only` 仅含本线文件。

> ⚠️ **git 事故档案（12-20~12-21，磁盘物理 0 丢失）**：① data wake1057 `06f6b58303` 误删 29465 文件（data 自推 restore，我不代推）；② posttrain wake2213 `336a56c85e` 误删 24452 文件（posttrain 已推 FIX `637a4066c9` 恢复）；③ **data #1333 `be6612b1f5`（12-21）误删 27239 文件**（含全部 run/ 下 MEMORY/TASK/loop 脚本/reports）→ **本线已自推 restore 210 文件（commit `e60b1a3939`，12-21 05:3x）**；其余各线（vision/harness/data/posttrain）自推自恢复；④ 共享树多次 stuck rebase / autostash 堆积 → 一律 worktree 隔离，🚫 动共享树 rebase/stash。

> **WAITING: 0**

> 📋 **心跳（07:25·12-21·例行巡检·无新令）**：训练健康——**iter≈555760**（worker 权威 555640@07:09:21，~8.03s/step 外推；master log 尾 07:25 新鲜）·lm loss **1.515**·grad norm 0.086·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.71–8.66s / GPU util 837–940 TFLOP/s·两机 8+8 卡 95–100% util / ~75GB（.12/.29 均健康）·进程全活 ppid=1：relay v2 **693857**(4d12h) / data loop **520833**(deepseek·3d19h) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt **554000** ✅ 落盘·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**·⚠️ 共享树 stuck rebase（autostash 含 posttrain/vision/harness 文件，非本线）→ 按纪律不动。观察不干预。

> 📋 **心跳（07:19·12-21·例行巡检·无新令）**：训练健康——**iter=555640**（worker 权威@07:09:21，~8.03s/step；master log 尾 07:19 新鲜，外推≈555710）·lm loss **1.515**·grad norm 0.086·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.71–8.66s / GPU util 837–940 TFLOP/s·GPU 8卡 77–100% util / ~75GB·进程全活 ppid=1：relay v2 **693857**(4d12h) / data loop **520833**(deepseek·3d19h) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘（latest=554000）·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（07:13·12-21·例行巡检·无新令）**：训练健康——**iter=555640**（worker 权威@07:09:21，~8.03s/step）·lm loss **1.515**·grad norm 0.086·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.73–8.66s / GPU util 838–938 TFLOP/s·进程全活 ppid=1：relay v2 **693857**(4d12h) / data loop **520833**(deepseek·3d19h) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt **554000** ✅ 落盘（master log「successfully saved checkpoint from iteration 554000」）·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（07:09·12-21·例行巡检·无新令）**：训练健康——**iter=555580**（worker 权威@07:01:27，~7.73–8.66s/step；master/worker log 尾 07:06 新鲜）·lm loss **1.498**·grad norm 0.081·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.73–8.66s / GPU util 838–938 TFLOP/s·GPU 8卡 62–97% util / ~75GB·进程全活 ppid=1：relay v2 **693857**(4d12h) / data loop **520833**(deepseek·3d18h) / L1 autoq **1288663** / L2 autoq **2611414**·data loop push OK@07:06:39（WAITING:0）·ckpt iter_0554000 ✅（latest=554000）·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（07:01·12-21·例行巡检·无新令）**：训练健康——**iter=555580**（worker 权威@07:01:27，~7.89s/step；master log 尾 07:02 新鲜）·lm loss **1.498**·grad norm 0.081·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.75–8.24s / GPU util 880–935 TFLOP/s（8.66s 属 save/采样瞬时）·GPU 8卡 93–100% util / ~75GB·进程全活 ppid=1：relay v2 **693857** / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘（latest_checkpointed_iteration.txt=554000；0552000/0550000 俱在）·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（06:57·12-21·例行巡检·无新令）**：训练健康——**iter=555280**（worker 权威@06:21:40，~7.73s/step 外推≈555540@06:57；master log 尾 06:57 新鲜）·lm loss **1.505**·grad norm 0.094·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.73–8.08s / GPU util 897–936 TFLOP/s·GPU 8卡 100% util / ~75GB·进程全活 ppid=1：relay v2 **693857** / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘（latest=554000）·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（06:54·12-21·例行巡检·无新令）**：训练健康——**iter≈555530**（worker 权威 555280@06:21:40，~7.73–7.93s/step 外推；master/worker log mtime 06:54 新鲜）·lm loss **1.505**·grad norm 0.094·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.75–8.08s / GPU util 897–936 TFLOP/s·进程全活 ppid=1：relay v2 **693857**(4d12h) / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘（latest=554000）·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（06:48·12-21·例行巡检·无新令）**：训练健康——**iter≈555450**（worker 权威 555280@06:21:40，~7.8s/step 外推；master log 尾 06:48 新鲜）·lm loss **1.505**·grad norm 0.094·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.73–8.26s / GPU util 877–938 TFLOP/s·GPU 8卡 100% util / ~75GB·进程全活 ppid=1：relay v2 **693857**(4d11h) / data loop **520833**(deepseek·3d18h，子进程 opencode 996595 活跃) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘（latest=554000；0552000/0550000 俱在）·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（06:42·12-21·例行巡检·无新令）**：训练健康——**iter≈555430**（worker 权威 555280@06:21:40 ~7.8s/step 外推；master/worker log mtime 06:41 新鲜）·lm loss **1.505**·grad norm 0.094·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.73–8.26s / GPU util 877–938 TFLOP/s·进程全活 ppid=1：relay v2 **693857**(4d11h) / data loop **520833**(deepseek·3d18h) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘（latest_checkpointed_iteration.txt=554000）·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（06:38·12-21·例行巡检·无新令）**：训练健康——**iter≈555390**（data loop 权威 555380@06:38:02 + worker log 06:37 新鲜；~7.8s/step）·lm loss **1.505**·grad norm 0.094·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.73–8.26s / GPU util 877–938 TFLOP/s·GPU 8卡 100% util / ~75GB·进程全活 ppid=1：relay v2 **693857**(4d11h) / data loop **520833**(deepseek·3d18h) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（06:34·12-21·例行巡检·无新令）**：训练健康——**iter≈555320**（worker 权威 555280@06:21:40，~7.73s/step 外推；master log 尾 06:33 新鲜）·lm loss **1.505**·grad norm 0.094·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.73–8.26s / GPU util 877–938 TFLOP/s·进程全活 ppid=1：relay v2 **693857**(4d11h) / data loop **520833**(deepseek·3d18h) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（06:30·12-21·例行巡检·无新令）**：训练健康——**iter=555280**(worker 权威@06:21:40，~7.73s/step)·lm loss **1.505**·grad norm 0.094·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.73–8.32s / GPU util 871–937 TFLOP/s·进程全活 ppid=1：relay v2 **693857**(4d11h) / data loop **520833**(deepseek·3d18h) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘（checkpoints/iter_0554000）·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（06:26·12-21·例行巡检·无新令）**：训练健康——**iter=555280**(worker 权威@06:21:40，~7.73s/step 外推≈555310@06:26)·lm loss **1.505**·grad norm 0.094·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.73–8.32s / GPU util 871–937 TFLOP/s·GPU 8卡 88–100% util / ~75GB（GPU1 瞬时 88% 属采样）·进程全活 ppid=1：relay v2 **693857**(4d11h) / data loop **520833**(deepseek·3d18h) / L1 autoq **1288663**(3d6h) / L2 autoq **2611414**(11d15h)·ckpt iter_0554000 ✅ 落盘（latest_checkpointed_iteration.txt=554000）·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（06:24·12-21·例行巡检·无新令）**：训练健康——**iter=555280**(worker 权威@06:21:40，~7.73s/step)·lm loss **1.505**·grad norm 0.094·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.73–8.18s / GPU util 871–937 TFLOP/s·GPU 8卡 95–100% util / ~75GB·进程全活 ppid=1：relay v2 **693857**(4d11h) / data loop **520833**(deepseek·3d18h) / L1 autoq **1288663**(3d6h) / L2 autoq **2611414**(11d15h)·ckpt iter_0554000 ✅ 落盘（latest_checkpointed_iteration.txt=554000）·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（06:13·12-21·例行巡检·无新令）**：训练健康——**iter≈555210**（worker 权威 554920@05:34:17 外推 ~7.9s/step；master log 尾 06:13:48 新鲜）·lm loss **1.494**·grad norm 0.085·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.75–7.92s / GPU util 915–935 TFLOP/s·GPU 8卡 62–100% util / ~75GB（GPU1/3 瞬时波动属采样）·进程全活 ppid=1：relay v2 **693857**(4d11h) / data loop **520833**(deepseek·3d17h) / L1 autoq **1288663**(3d6h) / L2 autoq **2611414**(11d15h)·ckpt iter_0554000 ✅ 落盘（latest_checkpointed_iteration.txt=554000）·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（06:09·12-21·例行巡检·无新令）**：训练健康——**iter≈555190**（worker 权威 554920@05:34:17 外推 ~7.9s/step；master log 尾 06:09 新鲜）·lm loss **1.494**·grad norm 0.085·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.75–8.16s / GPU util 887–936 TFLOP/s·GPU 8卡 ~100% util / ~75GB·进程全活 ppid=1：relay v2 **693857**(4d11h) / data loop **520833**(deepseek·3d17h) / L1 autoq **1288663**(3d6h) / L2 autoq **2611414**(11d15h)·ckpt iter_0554000 ✅ 落盘（latest_checkpointed_iteration.txt=554000）·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（06:06·12-21·例行巡检·无新令）**：训练健康——**iter≈555160**（worker 权威 554920@05:34:17 外推 ~7.93s/step；master log 尾 06:05:51 新鲜）·lm loss **1.494**·grad norm 0.085·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.75–8.18s / GPU util 887–937 TFLOP/s·GPU 8卡 95–100% / ~75GB·进程全活 ppid=1：relay v2 **693857**(4d11h) / data loop **520833**(deepseek·3d17h) / L1 autoq **1288663**(3d6h) / L2 autoq **2611414**(11d15h)·ckpt iter_0554000 ✅ 落盘·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（06:01·12-21·例行巡检·无新令）**：训练健康——**iter≈555120**（worker 权威 554920@05:34:17 外推 ~7.9s/step；master log 尾 06:00 新鲜）·lm loss **1.494**·grad norm 0.085·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.75–8.18s / GPU util 887–936 TFLOP/s·GPU 8卡 95–100% / ~75GB·进程全活 ppid=1：relay v2 **693857** / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（05:58·12-21·例行巡检·无新令）**：训练健康——**iter≈555100**（worker 权威 554920@05:34:17 外推 ~7.9s/step；master log 尾 05:58 新鲜）·lm loss **1.494**·grad norm 0.085·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.73–8.18s / GPU util 886–937 TFLOP/s·GPU 8卡 ~100% util / ~75GB·进程全活 ppid=1：relay v2 **693857** / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（05:58·12-21·例行巡检·无新令）**：训练健康——**iter≈555090**（worker 权威 554920@05:34:17 外推 ~7.9s/step；master log 尾 05:54 新鲜）·lm loss **1.494**·grad norm 0.085·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.73–8.01s / GPU util 904–937 TFLOP/s·GPU 8卡 94–100% util / ~75GB·进程全活 ppid=1：relay v2 **693857** / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（05:52·12-21·例行巡检·无新令）**：训练健康——**iter≈555050**（worker 权威 554920@05:34 外推 ~7.9s/step；master log 尾 05:52 新鲜）·lm loss **1.494**·grad norm 0.085·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.73–8.00s / GPU util 904–937 TFLOP/s·GPU 8卡 100% util / ~75GB·进程全活 ppid=1：relay v2 **693857** / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘·hf_iter_550000 ✅·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（05:46·12-21·例行巡检·无新令）**：训练健康——**iter≈555010**（worker 权威 554920@05:34 外推 ~7.9s/step；master log 尾 05:46 新鲜）·Step Time 7.73–8.00s / GPU util 906–937 TFLOP/s·GPU 8卡 100% util / ~75GB·进程全活 ppid=1：relay v2 **693857** / data loop **520833** / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（05:43·12-21·例行巡检·无新令）**：训练健康——**iter≈554990**（554000 save@03:32:53 外推 ~7.9s/step；master log 尾 05:42 新鲜）·lm loss **1.494**·grad norm 0.085·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.72–8.13s / GPU util 892–945 TFLOP/s·GPU 8卡 95–100% util / ~75GB·进程全活 ppid=1：relay v2 **693857**(etime 4d11h) / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘·L1 550k=60.50%·L2 550k=19.83%（均 DONE，autoq 正常 skip+刷新）·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（05:39·12-21·例行巡检·无新令）**：训练健康——**iter≈554960**（worker 权威 554920@05:34:17 外推 ~7.9s/step；master log 尾 05:38 新鲜）·lm loss **1.494**·grad norm 0.085·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.67–8.13s / GPU util 892–945 TFLOP/s·GPU 8卡 100% util / ~75GB·进程全活：relay v2 **693857** / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 已保存(554000 落盘)·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（05:35·12-21·例行巡检·无新令）**：训练健康——**iter=554920**（worker 权威@05:34:17，~7.9s/step；master log 尾 05:35 新鲜）·lm loss **1.494**·grad norm 0.085·loss scale 1.0·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.67–8.13s / GPU util 892–945 TFLOP/s·GPU 8卡 ~100% util / ~75GB·进程全活 ppid=1：relay v2 **693857**(etime 4d11h) / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（05:2x·12-21·例行巡检 + git 事故恢复）**：训练健康——**iter≈554823**（worker 权威 554550@04:45:31，~8.16s/step 外推；master log 尾 05:21 新鲜）·lm loss **1.502**·grad norm 0.093·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.67–8.04s / GPU util 901–945 TFLOP/s·GPU 8卡 ~100% util / ~75GB·进程全活 ppid=1：relay v2 **693857** / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·ckpt iter_0554000 ✅ 落盘·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**·**⚠️ 发现 data #1333 误删 27k 文件 → 本线已自推 restore 210 文件（worktree 隔离 commit `e60b1a3939`）**。

> 📋 **心跳（05:13·12-21·例行巡检·无新令）**：训练健康——**iter≈554750**（外推；worker summary 行仍停在 554550@04:45:31，master step time 7.67–8.46s 连续刷新、log mtime 05:13 新鲜）（ckpt 554000 ✅ 落盘）·lm loss **1.502**·grad norm 0.093·**0 NaN / 0 skip**·lr 1e-3·GPU 8卡 100% util / ~75GB·进程全活 ppid=1：relay v2 **693857**(etime 4d10h) / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（05:08·12-21·例行巡检·无新令）**：训练健康——**iter=554550**(worker 权威@04:45:31，~8.16s/step；master log 尾 05:07 新鲜，持续推进)（ckpt 554000 ✅ 落盘，最新 iter_0554000）·lm loss **1.502**·grad norm 0.093·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.59–8.46s / GPU util 856–956 TFLOP/s·GPU 8卡 100% util / ~75GB·进程全活 ppid=1：relay v2 **693857**(etime 4d10h) / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（05:05·12-21·例行巡检·无新令）**：训练健康——**iter=554550**(worker 权威@04:45:31，~8.16s/step)（ckpt 554000 ✅ 落盘，最新保存@554000）·lm loss **1.502**·grad norm 0.093·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.59–8.46s / GPU util 856–956 TFLOP/s（master log 尾 05:05 新鲜）·GPU 8卡 100% util / ~75GB·进程全活 ppid=1：relay v2 **693857**(etime 4d10h) / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（05:00·12-21·例行巡检·无新令）**：训练健康——**iter=554550**(worker 权威@04:45:31，~8.16s/step)（ckpt 554000 ✅ 落盘）·lm loss **1.502**·grad norm 0.093·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.59–8.44s / GPU util 858–956 TFLOP/s（master log 尾 04:57 新鲜）·GPU 8卡 100% util / ~75GB·进程全活 ppid=1：relay v2 **693857**(etime 4d10h) / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（04:54·12-21·例行巡检·无新令）**：训练健康——**iter=554550**(worker 权威@04:45:31，~8.16s/step)（ckpt 554000 ✅ 落盘）·lm loss **1.502**·grad norm 0.093·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.59–8.44s / GPU util 858–956 TFLOP/s（master log 尾 04:53 新鲜）·GPU 8卡 100% util / ~75GB·进程全活 ppid=1：relay v2 **693857**(etime 4d10h) / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

> 📋 **心跳（04:50·12-21·例行巡检·无新令）**：训练健康——**iter=554550**(worker 权威@04:45:31，~8.16s/step)（ckpt 554000 ✅ 落盘）·lm loss **1.502**·loss scale 1.0·grad norm 0.093·**0 NaN / 0 skip**·lr 1e-3·Step Time 7.59–8.44s / GPU util 858–956 TFLOP/s·GPU 8卡 100% util / ~75GB·进程全活 ppid=1：relay v2 **693857** / data loop **520833**(deepseek) / L1 autoq **1288663** / L2 autoq **2611414**·inbox mtime 12-12 08:55 未变·RUN_ID 366 已闭环·**无新令**·next ckpt **556000≈08:00**·next eval **560k≈16:40**。观察不干预。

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

## 进度快照（#555580 · 2026-12-21 07:09）· WAITING=0
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · iter=555580/700000(@07:01:27 worker 权威) · master Step Time 7.73–8.32s · latest_checkpointed_iteration=554000(@03:32:53) · 拓扑核验:master_addr=10.239.2.12·.12=node_rank0·.29=node_rank1·blockwise FP8·flash·WSD lr=1e-3 · **ckpt=554000(✅)** · next=556000 · eval@550k: L1 ✅60.50% · **L2 ✅COMPLETE Avg=19.83%**（gsm8k 5.0%·math 5.0%·humaneval 26.0%·mbpp 0.0%·bbh 50.0%·mmlu 33.0%）
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html
**ETA（口径定稿 2026-12-07 用户令）**：≈ **2027-01-03** · 剩余 ~148,000 step × 7.9 s ≈ 13.5 天 · 旧口径 `2026-12-25` 作废

**L1 eval**：**@550k ✅ COMPLETE Avg=60.50%** · L1 trend:410k=59.00%→420k=59.38%→430k=56.38%→440k=54.75%→450k=58.25%→460k=60.00%→470k=61.50%→480k=60.75%→490k=58.50%→500k=60.25%→510k=60.62%→520k=59.50%→530k=59.50%→540k=60.50%→**550k=60.50%** · 540k逐集: arc_c=29/arc_e=63/boolq=73/hellaswag=54/obqa=41/piqa=76/sciq=85/wino=63 · **@560k next(下次整万 ~03:3x+)**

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

**MiniCPM5-2B 参照线**（12-11令·llama.cpp·limit=100）：L1 Avg=66.12% / L2 Avg=58.50% · 交付: pretrain/minicpm5_2b_l1_l2_reference.json · 报告已含参照线虚线

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 监控训练健康·ckpt 554000 ✅已落盘·下个 ckpt 556000(≈08:00 12-21)·L1/L2 下个整万点 = 560k(≈16:40 12-21 落盘后)
