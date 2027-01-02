WAITING: 1
> 📋 心跳（02:35·01-03·例行巡检·全绿 ✅）：① 训练健康 ckpt **690000✅**（master.log `successfully saved ... 690000`）→ 692000 途中 · step 7.8–8.1s · TFLOP/s 898–927 · NaN=0（grep `inf` 命中全为 `NCCL INFO` 字样，非数值告警）② **Step0 复验**：`git apply --check d2_packing.patch` 对**训练仓 `/nas_train/app.e0031982/code/BaiZe-ISEDA2027`**（⚠️不是 `baize-llm`）= **PASS** ✅ · recipe.py:378-380 仍 `reset_attention_mask/position_ids/eod_mask_loss=False`（S2 态，D2 前再真 apply）③ 触发器 ACTIVE（loop **1082842** 单实例 · `decay_700k_ready()`=latest==700000+common.pt · marker ABSENT）④ relay v2 **693857** 活 ⑤ 16 卡全跑（.12 8卡 93-100% · ~75G/卡）⑥ **gate① 未满足（690000≠700000）→ D1 不起**（剩 ~10k 步×~8s≈22h → 700k ETA ~01-04 凌晨）⑦ `.12` 内存紧（available 22G）属 S2 固有，D1 起训前根治三条落地。维持 WAITING:1 等 700k。
> 📋 心跳（02:29·01-03·例行巡检·全绿 ✅）：① 训练健康 master.log 写至 02:29·step ~8.0s·TFLOP/s 878–918·真实 NaN/skip=0 ② ckpt **690000✅**（`latest_checkpointed_iteration.txt`=690000，master.log `successfully saved ... 690000`）→ 692000 途中 · `iter_0700000/` ABSENT（正确）③ 触发器 ACTIVE（loop **1082842** 单实例 · `decay_700k_ready()` 判据=latest==700000+`iter_0700000/common.pt` · marker ABSENT）④ relay v2 **693857** 活 ⑤ inbox 无新本线令（顶部 RUN 384=harness 只读诊断 TARGET:12）⑥ 16 卡全跑（.12 94-100% + .29 100% · ~75G/卡）⑦ **gate① 未满足（690000≠700000）→ D1 不起**（剩 ~8k 步×~8s≈18h → 700k ETA ~01-04 凌晨）。LR 口径#4 硬坑（recipe `lr_wsd_decay_style="linear"` + launcher 无 `--lr-wsd-decay-style` CLI）已坐实，D1 起训前必须改。维持 WAITING:1 等 700k（触发器自管 D1 起跑）。
> 📋 心跳（02:25·01-03·例行巡检·全绿 ✅）：① 训练健康 ckpt **690000✅**（master.log `successfully saved checkpoint from iteration 690000`）→ 692000 途中 · step ~8.2s · 真实 NaN/skip=0 ② 触发器 ACTIVE（loop **1082842** 单实例 ppid=1·etime 17:41 · `decay_700k_ready()` 判据=latest==700000+iter_0700000/common.pt · marker ABSENT）③ relay v2 **693857** 活（ppid=1）④ inbox 无新本线令（RUN 384 TARGET:12 = harness 只读诊断，已由 .12 relay 消费）⑤ 16 卡全跑 ⑥ **gate① 未满足（690000≠700000）→ D1 不起**（剩 ~10k 步×~8.2s≈23h → 700k ETA ~01-04 凌晨）。**本轮复核坐实 LR 口径 #4 硬坑**：`mamba2_hybrid_2b/recipe.py:37/237 lr_wsd_decay_style="linear"` + `pretrain_launcher.py` **无** `--lr-wsd-decay-style` CLI（仅 `--lr-decay-style` WSD/cosine）⇒ D1 照 §6.4 写 `--lr-wsd-decay-style exponential` 会被忽略跑成 **linear** 衰减。**D1 起训前必须**（S2 期🚫不动代码）：给 launcher 加 `--lr-wsd-decay-style` arg 并透传 recipe（或改 recipe 默认 exponential）+ 小步数验证（gate④）。维持 WAITING:1 等 700k（触发器自管 D1 起跑）。
> 📋 心跳（02:14·01-03·例行巡检·全绿 ✅）：① 训练健康 master.log 写至 02:14·step 7.85–8.40s≈8.2s·TFLOP/s 858–923·真实 NaN/skip=0（`grep nan` 3 命中均为 config 字样 `check_for_nan_in_grad`/`check_for_nan_in_loss`，非运行时告警）② ckpt **690000** 已落盘（last saved=690000）·`iter_0690000/` 完整·`iter_0700000/` ABSENT ③ **触发器 ACTIVE**：loop **1082842** 单实例（ppid=1·etime 17:34）·`decay_700k_ready()` 判据=latest==700000+iter_0700000/common.pt·marker ABSENT（正确）④ relay v2 活 PID **693857**（ppid=1）⑤ inbox 无新本线令（顶部 RUN 384=harness 只读诊断 TARGET:12）⑥ 16 卡全跑（.12 8卡 95-100% + .29 8卡 100%）⑦ **gate① 未满足（690000≠700000）→ D1 不起**（剩 ~10k 步×~8.2s ≈ 23h → 700k ETA ~01-04 凌晨）。维持 WAITING:1 等 700k（触发器自管 D1 起跑，不需人肉）。
> 📦 02:12 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 02:0x 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 01:58 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 01:53 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 01:50 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 01:45 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 01:40 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 01:36 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 01:26 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 01:21 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 01:15 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 00:48 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 00:31 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 00:2x 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 00:13 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 00:07 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 00:02 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-03.md
> 📦 23:56 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 23:52/23:45 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md（全绿·无新令·gate① 未满足·维持 WAITING:1）
> 📦 23:38 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 23:33 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 23:11/23:18 两段例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 23:00 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 22:52 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 22:49 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 22:31 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 22:12 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 21:59 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 21:4x 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 21:14–21:30 三段例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 21:0x 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 20:52 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 20:49 及 20:14–20:4x 六段例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 20:08/20:0x 两段例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 19:54 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 19:39 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 19:01 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 18:53 例行巡检心跳已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 18:08–18:49 八段例行巡检心跳（全绿·无新令·decay 触发器在线·gate①未满足）已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 16:56–17:44 八段例行巡检心跳（全绿·无新令·decay 触发器在线·gate①未满足·含 LR 口径#4 坑坐实）已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 16:51 及此前 01-02 全部例行巡检心跳（全绿·无新令·decay 触发器在线·gate①未满足·维持 WAITING:1）已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 13:3x–14:22 十二段例行巡检心跳（全绿·无新令·decay 触发器在线·gate①未满足·维持 WAITING:1）已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 今日 09:2x–13:06 例行巡检心跳（9 段·全绿·无新令·含 d2_packing 修复确认）已归档 → daily-memories-pretrain/2027-01-02.md
> 📦 01-02 日间 11:0x–12:12 例行巡检心跳（15 段·全绿·无新令）已归档 → daily-memories/2027-01-02.md
> 📦 01-02 日间 10 段例行巡检心跳（09:2x–10:50·全绿·无新令）已归档 → daily-memories/2027-01-02.md
### ✅ 衔接点 10 条核对结论（01-02 令 · 本轮已逐条核清）
1. **数据可用性 ✅**：3 blend verify ALL PASS（`data/decay_verify_20270101.json`=ALL PASS + `data/decay_recovery_20270102.json` 复验 PASS）。TSV 在活跃训练仓 `/nas_train/app.e0031982/code/baize-llm/configs/`（d1_template 22源/212shard、d1_transition 22源/212shard、d2_template 14源/81shard，0 `.incomplete`）；⚠️ 另有 `.../super_intelligence_2035/code/baize-llm` 是 Dec-21 快照勿用。起 D1 前自己再跑 `gen_blend.py --tsv ... --verify`。
2. **S2→D1 过渡 ✅**：前 250 步 transition(50:50)→后 250 步 template(0:100)，两次冷切换（非热改权重）。按计划书做过渡，不一步到位。
3. **D1 参数 ✅**：seq16384/GBS256/DP16/CP1/FP8 tensorwise/200B/47700步/save2000。⚠️ 与 S2 现跑（blockwise/min-lr 1e-4）不同：D1=tensorwise + min-lr 1e-5，配 env 时改。
4. **LR 口径 ⚠️（本轮实测核清，有硬坑）**：Megatron core 的 WSD 调度器**已支持** `lr_wsd_decay_style="exponential"`，公式 `coeff=2×0.5^ratio−1`（`Xmodel-2.5-code/megatron/core/optimizer_param_scheduler.py:175-176`，与计划书 §6.2 一致）✅。**但坑**：`pretrain_launcher.py` **没有** `--lr-wsd-decay-style` CLI 参数（仅 `--lr-decay-style` choices=[WSD,cosine] + `--min-lr`/`--lr-decay-iters`），且 `mamba2_hybrid_2b/recipe.py` 的 `lr_wsd_decay_style` 默认 `"linear"`（recipe.py:37/237），launcher 也不把它透传给 `create_pretraining_config`（pretrain_launcher.py:169-172 只传 min_lr/lr_decay_iters/lr_decay_style）。⇒ **D1 若按 §6.4 直接写 `--lr-wsd-decay-style exponential` 会被忽略，实际跑成 linear 衰减**。**D1 起训前必须**（S2 期🚫不动代码）：给 `pretrain_launcher.py` 加 `--lr-wsd-decay-style` arg 并透传 recipe，或把 recipe 默认改 exponential；改完小步数验证（11.6 item16）。
5. **D1→D2 切换 ✅**：D1 结束（47700/LR 1e-5）换 blend_d2_template.tsv；D2 前 apply d2_packing.patch。
6. **D2 packing 硬 gate ✅（11:3x 已修 patch 并验证）**：原 patch 语法 bug（`if any(...)` 插进 `dict(...)` 构造器内部 → `SyntaxError`）已修复——if 块移到 `)` 之后（对齐 `rotary_base` guard 模式），用 HEAD 干净 worktree `git diff` 重生成。**验证**：`git apply --check` 对活跃训练仓 **PASS** + /tmp 隔离 apply+py_compile 两文件 **OK**。⚠️ 训练仓 recipe.py/pretrain_launcher.py 有未提交 FP8 custom 改动，D2 前 apply 后须最终 py_compile 复核（与 FP8 改动共存）。三 flag（`--reset-position-ids/--reset-attention-mask/--eod-mask-loss`）已就位。
7. **D2 阶梯 ✅**：32K(CP2,GBS256)→64K(CP4,128)→128K(CP8,64)→256K(CP16,32,BF16)→512K(CP16,16,BF16)→YaRN1M(512K,CP16,16,lr5e-6)，合计37.5B/~4472步；blend 不变；每级 20-50 步冒烟。
8. **`.idx` mmap 内存根治 ⚠️**：data 产物无影响（无需重产）；但 12-25 令 B 三条（np.load mmap_mode='r'/mmap 按需收缩/num_workers 4→2）**D1 起训前必须落地**，判据 total−available<500G/PageTables<50G。⚠️ 训练仓 recipe.py 已有 `path_to_cache`(BAIZE_INDEX_CACHE_DIR) 改动，起 D1 前核对是否属内存根治一部分。
9. **老 env 🚫 ✅**：decay.env/longctx.env 旧设计（blend_decay.tsv/20k/83.9B）不用，按 §3.4/§4.5 新配。
10. **eval 节奏 ⚠️**：D1 仅 47700 步；`.29` 整万 autoq 可触发 10k/20k/30k/40k（整万），但 47.7k 终点需单独全量 L1+L2+L3 评测，别只依赖整万 autoq。
> 📦 08:40–09:04 五段例行巡检心跳（全绿·无新令·含 loop 重启/double-loop 修复）已归档 → daily-memories/2027-01-02.md
> 🔴 **01-02 用户令（新增 · 最高优先）· 700k 落盘后自动启动 decay（D1→D2）**：在 loop/watcher 里装**自动触发器**（判据 `latest_checkpointed_iteration.txt`==700000 + `iter_0700000/` 完整）。**起 D1 前 6 条 gate（任一不满足不许起）**：① 700k ckpt 完整 ② 三 blend `gen_blend --verify` 仍 PASS ③ **内存根治三条已落地**（12-25 令 B，判据 `total−available<500G`/`PageTables<50G`）④ WSD decay 配置小步数验证通过 ⑤ D1 env 按 §3.4 新配（🚫 不用旧 `decay.env`）⑥（D2 前）`d2_packing.patch` 可干净 apply + 三个 `BAIZE_*` flag 通。**衔接依据**：`run/data/blendswitch/DECAY_SWITCH_RUNBOOK.md`（data 交付）+ `run/DECAY_D1D2_PLAN.md`（§3.4 D1=200B/47700 步/16K/GBS256 · §4.2 D2 阶梯 · §4.5 · §6 LR · §9.1）— data 侧 3 blend 全 PASS（01-01，01-02 修复回退后复验）、S2→D1 前 250 步 50:50 → 后 250 步 0:100、D2 前须 apply d2_packing.patch、`.idx` mmap 对 data 产物无影响。**衔接点 10 条逐条核对结论写回本 MEMORY**。详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部 01-02 令（含 Step 0~4 启动顺序）。
> 📋 **心跳（08:26·01-02·decay 衔接已核清·训练健康✅·ckpt 682000✅→684000 途中）**：**01-02 decay 令推进**：① Step0 `git apply --check run/data/d2_packing.patch` 在训练仓 `/nas_train/.../BaiZe-ISEDA2027` = **PASS**（recipe.py:378-380 三开关仍 False，D2 前再真 apply）② **decay 自动触发器已装进 `baize_pretrain_loop.sh`**（`decay_700k_ready()` 判据=latest_checkpointed_iteration.txt==700000 + iter_0700000/common.pt 就位，命中写 marker + 向 opencode 注入 D1 启动令）③ **修复 git 误扫回滚**：01-02 decay 令曾被陈旧副本从共享树 TASK/MEMORY/daily 整块回滚 → 本轮 `git checkout origin/main` 已恢复。训练未崩·train.sh 起于 12-07 05:10·master.log 仍写·step ~8.4s·TFLOP/s ~850 ✅·真实 NaN=0·ckpt 682000✅·iter ~683k→684000（next ETA ~10:45·700000 ETA ~01-04 凌晨）·16 卡全跑·L1/L2 autoq 活（`.29`）·relay v2 活（693857）·**L1 680000=59.62%·L2 680000=20.17%✅ COMPLETE**·`.12` 内存 tight 无 OOM·内存根治 B 待 D1 起训前（S2 期不动）·git 本线走 worktree 隔离提交
> 📦 01-02 凌晨 00:15–02:47 例行巡检心跳已归档 → daily-memories/2027-01-02.md（无新令·训练健康·ckpt 678000✅→680000✅·L1/L2 680000 评测进行中）
> 📦 21:13 及 01-01 全天例行巡检心跳已归档 → daily-memories/2027-01-01.md（无新令·训练健康·ckpt 678000✅→680000 途中·L1/L2 670000 59.75%/18.17%）
> ⚠️ **git 误扫事故（15:31 已修复）**：本轮 daily-memories 提交（`dd2c69fcb7`）在共享树 `git commit` 时把 vision 的 stale `MEMORY_VISION.md`（Step9000）卷入，回滚了 vision 15:29 的 Step10900 更新。已用 worktree 隔离 `7d2a603102` 恢复至 `c089f552d6`。**教训：本线任何 commit 一律走 worktree 隔离，🚫 不在共享树直接 `git commit`（会 sweep 索引里别线 stale 文件）。**
> ⚠️ **共享树 git 观察（只读·未动）**：`.git/rebase-merge/autostash`（Yang Liu 19:19·含 vision/posttrain/research 文件）为别线 `pull --rebase --autostash` 残留、无 head-name/onto（corrupted 态）；本轮 `git status` 两次不一致（首查报 rebase、复查 up-to-date）→ 别线 relay/auto-commit 仍在并发碰共享树。**本线照旧 worktree 隔离提交，不碰共享树 rebase/stash/别线 UU。**
> 🔴 **用户令 · 2026-12-25 · eval 迁 `.29`（已执行）+ 内存根治方案（S3/Decay 待办）**：**A. eval 已迁 `.29` ✅**（ops 09:18 停 `.12` autoq 旧 1288663/2611414，在 `.29` 启动 L1 autoq PID **1636154**、L2 autoq PID **1636155**，日志 `/tmp/baize_l1_autoq_daemon.log` / `/tmp/baize_l2_autoqueue.log`）。**⚠️ 我上轮（09:33）误在 `.12` 重启了 autoq（3280500/3280502）→ 已发现并 kill（本巡 09:45）**，现 autoq 只在 `.29`。**B. 内存根治（S3/Decay 起训前执行，S2 训练期 🚫 不改代码）**：根因=32 spawn worker（num_workers=4×8GPU）→ ①mmap 17TB 虚拟地址→页表 620G ②每 worker 独立 np.load .idx→48.7G×32≈1.5TB anon。三条改法（下次起训前逐条验证）：①`.idx` 改 `np.load(mmap_mode='r')`/memmap 共享 ②mmap 按需收缩+MAP_SHARED ③num_workers 4→2。判据：起训后 total−available<500G（现 1885G）、PageTables<50G（现 620G），50 步冒烟 step<8.5s。**现 PageTables=650921252 kB≈620G，仍高但属 S2 训练固有（32 worker），S2 期不动。**
> 🔴 **用户令 · 2026-12-16 09:1x（最高优先 · 详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）**：**查自己模型 → ① 修 `.12` ops 中继 push ② 换 data 模型 glm-5.2→deepseek-v4-pro-cloud ③ 重启 data loop**。已闭环。
> ⚠️ **git 共享 index UU 残留（复发）**：vision 线 merge 残态会周期性留下 UU 未合并项（`MEMORY_VISION.md` / `daily-memories-vision/*`）。🚫 不碰别线 UU 文件、不 `reset`、不 `git add -A`、不 abort/continue 别线 rebase。**本线提交一律 worktree 隔离**：`git worktree add --detach /tmp/gitpush_pretrain origin/main` → cp 本线 2 文件 → `git add -- <本线白名单>` → commit → `git push origin HEAD:main` → `git worktree remove --force`。commit 前必查 `git diff --cached --name-only` 仅含本线文件。
> ⚠️ **git 事故档案（12-20~12-21，磁盘物理 0 丢失）**：① data wake1057 `06f6b58303` 误删 29465 文件（data 自推 restore，我不代推）；② posttrain wake2213 `336a56c85e` 误删 24452 文件（posttrain 已推 FIX `637a4066c9` 恢复）；③ **data #1333 `be6612b1f5`（12-21）误删 27239 文件**（含全部 run/ 下 MEMORY/TASK/loop 脚本/reports）→ **本线已自推 restore 210 文件（commit `e60b1a3939`，12-21 05:3x）**；其余各线（vision/harness/data/posttrain）自推自恢复；④ 共享树多次 stuck rebase / autostash 堆积 → 一律 worktree 隔离，🚫 动共享树 rebase/stash。
> ⚠️ **git 事故（12-25 18:57 · research r549 `12250d7d3e` 误扫本线）**：research auto-commit 用陈旧副本把本线 MEMORY 心跳回滚到 17:57、删 daily-memories 18:08~18:50 四段。本线 18:53 已自推恢复（commit `352f083dc3`）。教训：跨线 `git add -A` 仍复发 → 本线保持 worktree 隔离 + commit 前 `git diff --cached --name-only` 只含本线白名单。
> 🔴 **用户令 · 2026-12-16 08:5x（已闭环）· `.12` ops 中继拉起 + data loop 检查**：详见 TASK 顶部。结果：`.12` relay 由旧 `baize_ops_relay.sh`（push 坏）换成 **`ops_relay_v2.sh`（PID 693857，健康）**；data loop 换 deepseek-v4-pro-cloud 后重启 **PID 520833**。STATE `.last_run_id.17`=366 未覆盖。
> 📋 **HF ckpt chat_template 已装（V4.1 同款，tokenizer 一致，UNK=0，round-trip OK）** — 12-14 用户令：以 DeepSeek-V4.1-Flash 官方 chat_template.jinja 为蓝本（来源 huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash），适配 BaiZe text-only（去掉 image/latest_reminder 分支）。模板里所有 role marker 用全角 ｜(U+FF5C)+▁(U+2581)，与 tokenizer added_tokens_decoder 一致（BOS=0/EOS=1/PAD=2/System=128799/User=128803/Assistant=128804/DSML=128825/think_open=128821/think_close=128822）。**修正 token id 错位**：config.json 原 bos=1/eos=2/pad=0 → 改为 bos=0/eos=1/pad=2；special_tokens_map.json 原 eos=空串/pad=EOS → 改为 eos=`<｜end▁of▁sentence｜>`/pad=`<｜▁pad▁｜>`；generation_config.json 同步修正。转换脚本 convert_mcore_to_hf.py 同步修正 HYBRID_CONFIG + generation_config defaults + 注入 chat_template + 修正 special_tokens_map。已处理全部 70+ hf_iter_* 检查点 + 源 tokenizer_eod 目录。验证（hf_iter_480000）：① apply_chat_template ✅ ② 8 个 role marker 全部 encode 为单 token id ✅ ③ round-trip 逐字符一致 ✅ ④ 完整样例 57 token 逐 id 打印 ✅ ⑤ chat mode(enable_thinking=False) ✅。交付：run/pretrain/chat_template_deepseek_v41.jinja（蓝本）+ chat_template_deepseek_v41_adapted.jinja（适配版）+ install_chat_template.py + verify_chat_template.py + chat_template_check_480000.log。
> ⚠️ **llama.cpp 交互（12-15 发现并修复）**：该 V4.1 jinja 含 `**` dict-unpack，llama.cpp GGUF 加载报 `Unexpected token: * of type 22` → server 无法启动 → L1 autoqueue 490k eval 全 FAIL。**修复**：`baize_l1_autoqueue_continuous.sh` 的 start_server 加 `--no-jinja --chat-template chatml`（L1 eval 走 raw /completion 不经 chat）。已重启 L1 autoqueue。HF transformers 侧不受影响。
> 📋 **S2训练健康检查（14:30·12-10·用户令）· ✅ S2训练健康** · TB 2208采样点(step 1→441288) · **NaN/Inf=0 · Skip=0** · **S1→S2 loss跳变=-0.37**(S1@345-350k=2.02 → S2@350-355k=1.65) · **S2 loss趋势: 持续下降**(350k=1.59→441k=1.47) · grad-norm 均值0.126/min0.059/max3.17/spike15次(>3x mean·可接受) · LR peak=0.001000@step2000✅·stable_mean=0.000993✅(WSD warmup正确) · **结论**: 训练健康·L1下降(420k 59.38%→440k 54.75%)属S2数据shift(code/math↑web↓)·非训练故障 · 交付: reports/s2_training_health_check_zh.html + .json + pretrain/s2_health_check.py
> 📋 **SVG修复（15:20·12-10·用户令）· ✅ 完成** · 原报告依赖CDN Chart.js→无网白板 · 改纯Python内联SVG(make_svg_line_chart) · 3图(loss/grad/lr)全部SVG化·0外部依赖 · 原地覆盖 reports/s2_training_health_check_zh.html
> 📋 **#5300 心跳（13:24·12-07）· ✅ S1/S2 重叠.npy文档级实测任务闭合** · 实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · 逐类web 1.14%/code 0.07%/math 18.51% · vs #4221旧52.16%→降幅48.0pp · **交付**：reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html + pretrain/measure_s1s2_overlap_npy.py
## 进度快照（#684k 落盘 · 2027-01-02 11:52 巡检）· WAITING=1（训练 running）

**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · 当前 iter=**~685xxx →686000 途中**·ckpt **684000✅ 已落盘 →next 686000 ·700000（ETA ~2027-01-04 凌晨）**（master.log=/tmp/baize_s1_baize2b_master.log 仍写 11:47·step 近段 **8.17–8.82s≈8.4s**·TFLOP/s 822–888·真实 NaN=0·两机 16 卡全跑 `.12`=rank0（8 卡 100%·显存~75G/卡）+ `.29`=rank1）· **raw ckpt 最新=684000 ✅（master.log `successfully saved checkpoint from iteration 684000`）** · **L1 660000=60.87% / 670000=59.75% / 680000=59.62%** · **L2 660000=20.0% / 670000=18.17% / 680000=20.17% ✅ COMPLETE**（GSM8K 6.0% / MATH 6.0% / humaneval 25.0% / mbpp 0.0% / bbh 62.0% / mmlu 22.0%） · 拓扑核验:blockwise FP8·flash·WSD lr=1e-3·seq16384·GBS256·train-iters 700000 · **⚠️ eval 在 `.29`（`.12` 无 autoq ✅）；`.29` autoq 活（L1 97594/97595 + L2 142834/142835）；内存根治待 S3/Decay 令 B，S2 期不动**
> ⚠️ **loop 修复（01-01 10:08）**：relay RUN380 已重启 loop（PID 3848902），但重启时 worktree `baize_pretrain_loop.sh` 缺 LAST_PUSH 数字校验 fix（relay 执行块只 grep 未 checkout）→ 本线已 `git checkout origin/main -- baize_pretrain_loop.sh` 恢复 fix（commit 2a68645731）。运行中 loop 实例 pre-fix 但安全（last_push 已清、恒写 epoch）。
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html
**ETA（口径定稿 2026-12-07 用户令 · 12-30 03:57 刷新）**：≈ **2027-01-03 下午 / 晚** · 剩余 ~48,000 step × ~7.9 s ≈ 4.4 天（iter ~650000 / 700k）· 旧口径 `2026-12-25` 作废
**L1 eval**：**@680k ✅ COMPLETE Avg=59.63%** · L1 trend:410k=59.00%→420k=59.38%→430k=56.38%→440k=54.75%→450k=58.25%→460k=60.00%→470k=61.50%→480k=60.75%→490k=58.50%→500k=60.25%→510k=60.62%→520k=59.50%→530k=59.50%→540k=60.50%→550k=60.50%→560k=60.75%→570k=58.75%→580k=61.0%→590k=58.9%→600k=61.13%→620k=56.88%→630k=59.88%→640k=59.25%→650k=61.75%→**660k=60.87%**→**670k=59.75%**→**680k=59.63%** · 680k逐集: arc_c=33/arc_e=64/boolq=62/hellaswag=56/obqa=36/piqa=76/sciq=87/wino=63（gguf llama.cpp·`gguf_iter_680000_fixed_8set/results.json`）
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
- **@600k ✅ COMPLETE**: Avg=22.33% · gsm8k=14.0%·math=1.0%·humaneval=31.0%·mbpp=4.0%·bbh=56.0%·mmlu=28.0%（六集全 DONE@16:41 落盘 `lm_eval_results/hf_iter_600000_l2/`）
- **@610k ✅ COMPLETE**: Avg=13.67% · gsm8k=4.0%·math=5.0%·humaneval=33.0%·mbpp=0.0%·bbh=18.0%·mmlu=22.0%（六集全 DONE@14:13:29 落盘 `lm_eval_results/hf_iter_610000_l2/`）
- **@620k ✅ COMPLETE**: Avg=12.83% · gsm8k=2.0%·math=6.0%·humaneval=24.0%·mbpp=0.0%·bbh=18.0%·mmlu=27.0%（六集全 DONE@12:04 落盘 `lm_eval_results/hf_iter_620000_l2/l2_summary.json`；⚠️ gsm8k 终值 2.0% 覆盖上轮预读 4.0%）
 - **@630k ✅ COMPLETE**: Avg=25.83% · gsm8k=9.0%·math=6.0%·humaneval=30.0%·mbpp=2.0%·bbh=77.0%·mmlu=31.0%（六集全 DONE@11:53 落盘 `lm_eval_results/hf_iter_630000_l2/`；mmlu=logit_lens_5shot 31/100）
- **@650k ✅ COMPLETE**: Avg=20.50% · gsm8k=10.0%·math=4.0%·humaneval=24.0%·mbpp=4.0%·bbh=55.0%·mmlu=26.0%（六集全 DONE@09:16:54 落盘 `lm_eval_results/hf_iter_650000_l2/l2_summary.json`）
   - **@640k ✅ COMPLETE**: Avg=20.5% · gsm8k=6.0%·math=4.0%·humaneval=22.0%·mbpp=1.0%·bbh=60.0%·mmlu=30.0%（六集全 DONE@10:56 落盘 `lm_eval_results/hf_iter_640000_l2/l2_summary.json`）
- **@660k ✅ COMPLETE**: Avg=20.0% · gsm8k=8.0%·math=3.0%·humaneval=22.0%·mbpp=2.0%·bbh=55.0%·mmlu=30.0%（六集全落盘 `lm_eval_results/hf_iter_660000_l2/l2_summary.json`）
- **@670k ✅ COMPLETE**: Avg=18.17% · gsm8k=7.0%·math=5.0%·humaneval=26.0%·mbpp=1.0%·bbh=44.0%·mmlu=26.0%（六集全落盘 `lm_eval_results/hf_iter_670000_l2/l2_summary.json`）
- **@680k ✅ COMPLETE**: Avg=20.17% · gsm8k=6.0%·math=6.0%·humaneval=25.0%·mbpp=0.0%·bbh=62.0%·mmlu=22.0%（六集全落盘 `lm_eval_results/hf_iter_680000_l2/l2_summary.json`）
**MiniCPM5-2B 参照线**（12-11令·llama.cpp·limit=100）：L1 Avg=66.12% / L2 Avg=58.50% · 交付: pretrain/minicpm5_2b_l1_l2_reference.json · 报告已含参照线虚线
**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20
**下一步**: 监控训练健康·iter=~683xxx 推进中（next ckpt 684000 ETA ~10:45，~8.4s/步）·**L1 680000=59.62%✅；L2 680000=20.17%✅ COMPLETE**·**decay 自动触发器已装（loop 需重启生效，见下）**·**内存根治（D1 起训前改 dataloader 代码 3 条 + num_workers 4→2）为下一阶段待办，S2 期不动**·**700k 落盘（ETA ~01-04 凌晨）→ 自动 D1（先过 6 条 gate）**·git 本线走 worktree 隔离提交（共享树有别线 UU/rebase/autostash 残留，不碰）
