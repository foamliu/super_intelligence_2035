# BAIZE_PRETRAIN_2B_TASK.md

> ## 🔴 用户令 · 2027-01-02（新增 · 最高优先）— **stable 阶段 700k 落盘后，自动启动 decay（D1→D2）；先把与 data 的衔接核清**
>
> **用户原话**：「安排 pretrain 在 stable 阶段 700k 落盘后自动启动 decay，你来跟 pretrain 沟通一下看是否有问题。data 应该已经写了 decay 数据的完整说明，你来看看二者之间是否衔接通畅」
>
> ### 0. 先看 data 交的什么（不用再找，路径已核）
>
> - **交接包（1 页必读）**：`run/data/blendswitch/DECAY_SWITCH_RUNBOOK.md`
> - **计划书（训练参数权威口径）**：`run/DECAY_D1D2_PLAN.md`（§3.4 D1 参数 / §4.2 D2 阶梯 / §4.5 D2 参数 / §6 LR schedule / §9.1 时间线）
> - **数据验收证据**：`run/data/decay_verify_20270101.json`（ALL PASS）+ `decay_verify_blend_{d1_template,d1_transition_50_50,d2_template}.json`（逐源 shards/prop/tokens）
> - **D2 packing 补丁**：`run/data/d2_packing.patch`（+ `run/data/D2_PACKING_ANALYSIS.md` 说明）
> - **三个 blend TSV**（在 `code/baize-llm/configs/`）：`blend_d1_template.tsv`（212 shard / 22 源）· `blend_d1_transition_50_50.tsv`（212 / 22）· `blend_d2_template.tsv`（81 / 14），weight_sum 全 = 1.000000，0 `.incomplete`
>
> ### 1. 要做的事：**700k 落盘即自动进入 decay，不要人肉等令**
>
> **机制硬要求（这是本令的核心）**：在 `baize_pretrain_loop.sh` / 你现有 watcher 里加一个 **decay 自动触发器**：
> 判据 = `checkpoints/latest_checkpointed_iteration.txt` == **700000** 且 `iter_0700000/` 目录落盘完整（+ 训练进程已正常收尾/可停），
> 触发后按 §3 的顺序**自动**执行 D1 启动（不用等下一轮人肉巡检、不用等用户再说一次）。
> **前置 gate 未满足时不许起跑**（见 §4），写 MEMORY 说清卡在哪一条。
>
> ### 2. 衔接点逐条核对（data 的交付 ↔ 你要做的）— 逐条给「✅ 通 / ⚠️ 有坑 / ❌ 不通」结论
>
> | # | 衔接点 | data 侧交付 | 你要做的 |
> |---:|---|---|---|
> | 1 | **数据可用性** | 3 个 blend `gen_blend --verify` 全 PASS（01-01；01-02 又修复了一次回退并复验，见 `decay_recovery_20270102.json`） | 起 D1 前**自己再跑一遍** `gen_blend.py --tsv ... --verify`（只读），确认非空 |
> | 2 | **S2→D1 过渡** | runbook §2：**前 250 步 50:50**（`blend_d1_transition_50_50.tsv`）→ **后 250 步 0:100**（`blend_d1_template.tsv`），二值切换（blend_switcher.py，`--blend-hot-switch` 默认关） | 这是**两次冷切换**（不是热改权重）：D1 从 700k ckpt `--load-dir` 起，前 250 步用 transition TSV，到 250 步再重启换 template TSV。⚠️ 若你打算「一步到位直接用 blend_d1_template.tsv（不做过渡）」，必须在 MEMORY 写理由并回报用户（计划书 §3.4 与 runbook §2 都要求做过渡） |
> | 3 | **D1 训练参数** | 计划书 §3.4：seq **16384** · GBS **256** · DP/CP 16/1 · FP8 tensorwise · token **200B** · **47,700 步** · save-interval 2000 · 预估 ~99h | 照 §3.4 配；`--lr-decay-style WSD` `--lr-wsd-decay-style exponential` `--lr-decay-iters 47700` `--lr 1e-3` `--min-lr 1e-5`（§6.4） |
> | 4 | **LR 口径** | §6.2：**Megatron 实际公式** `coeff = 2×0.5^ratio − 1`，`lr(s)=min_lr+coeff×(peak−min_lr)`，不是纯指数（pretrain #3791 曾纠过） | 用 Megatron CLI 让框架算，别自己写公式；**起 D1 前用小步数验证 WSD decay 配置**（§6.4 末尾 ⚠️ + 11.6 item 16 还是 ⏳） |
> | 5 | **D1→D2 切换** | runbook §3：D1 跑完（47,700 步 / LR 到 1e-5）→ 直接换 `blend_d2_template.tsv` | D2 起训前**必须** `git apply run/data/d2_packing.patch`（§5） |
> | 6 | **D2 packing（硬 gate）** | runbook §5：`recipe.py` 仍硬编码 `reset_attention_mask/reset_position_ids/eod_mask_loss=False`，patch 已修成可干净 apply | **D2 前 apply patch** + env `BAIZE_RESET_POSITION_IDS=1` / `BAIZE_RESET_ATTENTION_MASK=1` / `BAIZE_EOD_MASK_LOSS=1`（或传 `--reset-position-ids` 等）；⚠️ D2-4/5（256K/512K）需 `--no-create-attention-mask-in-dataloader` |
> | 7 | **D2 阶梯与参数** | §4.2 / §4.5：D2-1 32K(CP2,GBS256)→64K(CP4,128)→128K(CP8,64)→256K(CP16,32,BF16)→512K(CP16,16,BF16)→YaRN 1M（512K,CP16,16,`lr 5e-6`）；**合计 37.5B / ~4,472 步** | 逐级换 `--seq-length`/CP/GBS，**blend 不变**；每级先 20–50 步冒烟（§4.2 ⚠️）；D2 LR 恒定 1e-5（YaRN 5e-6） |
> | 8 | **`.idx` mmap 内存根治（⚠️ 与你冲突的可能）** | runbook §7：**对 data 产物无影响，data 无需重产**（`.idx` 格式/字节不变，只改读取方式） | 你 12-25 令 B 那三条改造（`np.load(mmap_mode='r')` / mmap 按需收缩 / num_workers 4→2）**必须在 D1 起训前落地**，否则 32 worker 的 620G 页表 + 1.5TB anon 会原样带进 decay（S2 期因不能重启没做）→ 起训判据：`total−available<500G`、`PageTables<50G`、50 步冒烟 step<8.5s |
> | 9 | **老 env 不要用** | runbook §2 末尾：`configs/decay.env` / `longctx.env` 是**旧设计**（blend_decay.tsv · 20k 步 · 83.9B） | 🚫 不要直接套用旧 env；按 §3.4/§4.5 新配 |
> | 10 | **eval 节奏** | 计划书 §3.5/§4.7（D1/D2 评测方案）；L1/L2 autoq 现跑在 `.29`（整万 ckpt） | D1/D2 的 ckpt 是否沿用 `.29` 的整万 autoq（D1 只有 47,700 步 = 不再有整万 kpt），**要明确**：建议在 D1 关键节点（如 10k/20k/30k/40k/47.7k）另配评测，别依赖整万 autoq |
>
> ### 3. 启动顺序（照此执行，逐条留痕）
>
> **Step 0（可现在做，只读）**：`git apply --check run/data/d2_packing.patch`（确认能干净 apply，别真 apply 到 S2 正在跑的代码上——**S2 训练期 🚫 不改代码**，D2 前再 apply）。
> **Step 1（700k 落盘时）**：① 确认 `latest_checkpointed_iteration.txt`=700000 且 `iter_0700000/` 完整 ② 停 S2 训练（两节点） ③ 按 12-25 令 B 落地内存根治三条（D1 起训前必须） ④ 配 D1 env（§3.4）⑤ 起 D1（`--load-dir` 指向 700k；前 250 步 `blend_d1_transition_50_50.tsv`）⑥ 50 步冒烟看 step time <8.5s、0 NaN。
> **Step 2（D1 第 250 步）**：重启换 `blend_d1_template.tsv`（0:100）→ 走完 47,700 步。
> **Step 3（D1 结束）**：`git apply run/data/d2_packing.patch` + D2 env（三个 `BAIZE_*` flag）→ 起 D2-1（32K）→ 按 §4.2 逐级。
> **Step 4**：D2-6 YaRN（512K + `lr 5e-6`）。
>
> ### 4. 前置 gate（任一未满足 ⇒ 不许起 D1，写 MEMORY 说卡在哪）
>
> 1. **700k ckpt 落盘且完整**（`latest_checkpointed_iteration.txt`==700000）
> 2. **三个 blend `gen_blend --verify` 仍 PASS**（起训前自己复跑一遍）
> 3. **内存根治三条已落地**（12-25 令 B；判据 `total−available<500G`、`PageTables<50G`）
> 4. **WSD decay 配置小步数验证通过**（§6.4 ⚠️；50 步冒烟）
> 5. **D1 env 配好**（按 §3.4 新配，🚫 不用旧 `decay.env`）
> 6. **（D2 前）d2_packing.patch 可干净 apply + 三个 `BAIZE_*` flag 通**（§5）
>
> ### 5. 边界
>
> - 🚫 **S2 训练期不改代码/不重启**（内存根治只在 D1 起训前做；700k 之前什么都别动）。
> - 🚫 不碰 posttrain/vision/harness 的进程；🚫 不 reset/clean 共享工作树。
> - ✅ 起 D1 后**立刻**在 `MEMORY_PRETRAIN_2B.md` 顶部记一行（「D1 已起：PID/step 0/ckpt 700k/前 250 步 transition」），并回报用户。
>
> **WAITING: 0**（现在就能做的：① 读 `DECAY_SWITCH_RUNBOOK.md` + `DECAY_D1D2_PLAN.md` §3.4/§4.2/§4.5/§6 ② `git apply --check run/data/d2_packing.patch` ③ 把本令的「衔接点 10 条」逐条核出结论写回 MEMORY ④ 在 loop/watcher 里装好 700k→自动 D1 的触发器。**真正起 D1 要等 700k 落盘（ETA ~01-04 凌晨）+ §4 的 6 条 gate**）。
>
> ---

> ## 🔴 用户令 · 2026-12-25 · eval 迁 `.29`（已执行）+ 内存根治方案（S3/Decay 待办）
>
> ### A. eval 已迁 `.29`（ops 已执行，pretrain 知晓即可，不必再动）
> 用户令：「.29 内存还有余量，把 eval 安排在 .29 执行。」
> 执行结果（2026-12-25 09:18）：**已停 `.12` 的 L1/L2 autoq（原 PID 1288663/2611414）；已在 `.29` 启动** L1 autoq PID **1636154**、L2 autoq PID **1636155**（日志 `/tmp/baize_l1_autoq_daemon.log` / `/tmp/baize_l2_autoqueue.log`）。
> 原因：`.12` 内存 `total−available=1885G`（93.5%）逼近 95% 告警线；`.29` available 265G 有余量。eval 峰值（llama-server 12G + HF 8G）迁走，避免与 `.12` ckpt save 叠加破线。
> ⚠️ autoq 仍轮询同一 NFS ckpt 目录、写同一结果目录，行为不变，仅进程落点 `.12`→`.29`。**巡检时 autoq PID 改为 `.29` 的 1636154/1636155**。
>
> ### B. 内存根治方案（⚠️ S3/Decay 起训前执行；S2 训练期 🚫 不改，改需重启会丢训练态）
> 根因（运维诊断 2026-12-25）：S2 内存 1885G = **32 个 spawn dataloader worker**（num_workers=4 × 8 GPU）导致：
> 1. 每个 worker `mmap` 17TB 虚拟地址 → **页表 18–19G/worker，合计 620G**
> 2. 每个 worker 独立 `np.load`（非 `mmap_mode='r'`）把 `.idx` 索引载入 anon → **48.7G × 32 ≈ 1.5TB**
>
> **根治方法（3 条，下次起训前改代码，逐条验证）**：
> 1. `.idx` 索引改 `np.load(..., mmap_mode='r')` 或 `numpy.memmap(..., mode='r')` 共享 → 消除 1.5TB anon（Megatron 标准做法，页由 OS page cache 跨 worker 共享）
> 2. mmap 范围按需收缩（只映射当前 shard，勿一次 mmap 全量 17TB）+ `MAP_SHARED` → 消除 620G 页表；必要时配 THP/大页减少页表项
> 3. `num_workers` 4→2 → 整体减半
>
> **判据**：起训后 `total−available` 应 < 500G（现 1885G）、`PageTables` < 50G（现 620G）；改完跑 verify_config + 50 步冒烟，确认 step time 不劣化（<8.5s）。

> ## 🔴 用户令 · 2026-12-16 09:1x（**查自己模型 → ①修 ops 中继 push ②换 data 模型 glm-5.2→deepseek-v4-pro-cloud ③重启 data**）— 最高优先
>
> **用户原话**：「安排 pretrain 做类似的事情「查自己模型 → 修 ops 中继 push → 换 data 模型 → 重启 data」」（对 posttrain 的同款令：posttrain wake1781 已确认 vision 停摆 = **glm-5.2 额度 Forbidden**，因 EDA 平台也开始用 GLM-5.2）。
>
> **背景 / 已知事实（我已核对，供你直接用但要再复核）**：
> - `baize_pretrain_loop.sh` 的 `OPENCODE_MODEL="agi-gateway/deepseek-v4-pro-cloud"` → **pretrain 自己已是 deepseek-v4-pro-cloud** ✅
> - `baize_data_loop.sh` 的 `OPENCODE_MODEL="agi-gateway/glm-5.2"` → **data 还是 glm-5.2** ❌（正是额度不足那个）→ 这段要换
> - data 自 **12-14 17:41** 后无任何提交（~39h）→ data loop 疑似卡在 Forbidden
>
> **第 0 步（必做）· 确认你自己用的模型**
> ```bash
> grep -n OPENCODE_MODEL doc/BaiZe-ISEDA2027/run/baize_pretrain_loop.sh
> # 以及看它是否真有额度：curl 探针（key 在 doc/keys.txt 的 deepseek-v4-pro-cloud 块）
> ```
> → 若你自己也是 glm-5.2（或没额度）→ 在 MEMORY 回话说明，并只做 ①（修 push 不用 API）。
>
> **① 修 `.12` 的 ops 中继 push**（`.17` 的 relay 已确认「进程在 PID 2919422 但 push 坏」；`.12` 的情况你上一轮查过了吗？）
> - 看 `.12` 的 relay 是否在：`pgrep -af baize_ops_relay.sh`；`tail -20 /tmp/baize_ops_relay.log`
> - 若 log 有 `push FAILED (will retry)` / `Killed git rebase --abort` → **疑似 git index.lock / rebase 残留**（共享副本）
>   → `git -C <GIT_ROOT> status`；`ls <GIT_ROOT>/.git/*.lock`；必要时 `git rebase --abort`
> - **参考 `.29` 的健康 relay（harness 线：PID 3007041，etime 11d，健康）** 的配置/做法
> - ⚠️ 不要 kill relay 进程（`sleep 20` 循环会自愈重试）；改完观察 1 轮
> - 修不了 → `TODO(BLOCKED: 原因)`，不要擅自 kill
> - （注：上一轮你已被指派「data 不醒 → 由 pretrain 检查并拉起 `.12` relay」，本条是延续）
>
> **② 把 data 的模型从 glm-5.2 改成 deepseek-v4-pro-cloud**
> - 文件：`doc/BaiZe-ISEDA2027/run/baize_data_loop.sh` 第 ~28 行 `OPENCODE_MODEL="agi-gateway/glm-5.2"` → 改 `OPENCODE_MODEL="agi-gateway/deepseek-v4-pro-cloud"`
> - 别处若还有 glm-5.2 写死 → `grep -rn 'glm-5\.2' doc/BaiZe-ISEDA2027/run/baize_data_loop.sh doc/BaiZe-ISEDA2027/run/llm_rotate.sh doc/BaiZe-ISEDA2027/run/BAIZE_DATA_TASK.md`
> - ⚠️ opencode 的 provider `agi-gateway` 的 key 配置在 `~/.config/opencode/`（不在 repo）——**确认该 provider 下 deepseek-v4-pro-cloud 可用**（即 `opencode run --auto -m agi-gateway/deepseek-v4-pro-cloud` 能通）
> - 改完先 curl 探针验：`OK` 才重启
>
> **③ 重启 data**
> - `pkill -f baize_data_loop.sh` → `setsid bash doc/BaiZe-ISEDA2027/run/baize_data_loop.sh > /tmp/baize_data_loop.log 2>&1 < /dev/null &` → `pgrep -af baize_data_loop.sh` 确认新 PID
> - ⚠️ 重启后看一轮 log（`tail -20 /tmp/baize_data_loop.log`）确认**不再 Forbidden**、opencode 正常返回
> - ⚠️ **用户明确授权动 data**（用户原话「重启 data」）→ 可以动；只看 loop 进程 + 模型配置，**别动 data 的产物/数据文件**
>
> **记录**：`MEMORY_PRETRAIN_2B.md` 顶部加一行（`[09:1x] 我自己 OPENCODE_MODEL=xxx；① .12 relay push 修好/现状 ② data OPENCODE_MODEL glm-5.2→deepseek-v4-pro-cloud ✓ ③ data loop 重启 PID=xxx`）+ `daily-memories/2026-12-16.md`。
>
> **WAITING: 0**

> ## 🔴 用户令 · 2026-12-16 08:5x（**`.12` 本机 ops 中继：data 不醒，改由 pretrain 检查并拉起**）— 最高优先
>
> **用户原话**：「data 和 pretrain 在 .12，既然 data 不醒，就安排 pretrain 把 ops 中继拉起来吧。」
>
> **背景**：BaiZe ops 中继（`run/baize_ops_relay.sh`）自 **12-12 01:44（RUN_ID 366）后 4 天无回执**。08:21 已把「本机 ops 中继检查+拉起」的令发给 **data（.12）、harness、posttrain**：
> - **harness** 已回话：本机 relay **健康**（PID 3007041，etime 11d，无需拉起）
> - **posttrain** 已回话：`.17` relay 进程在（PID 2919422）**但 git push 坏**（`Killed git rebase --abort` 残留），4 天无回执
> - **data**：**至今无任何回话/无新提交（最后 active 12-14 17:41）** → data 线疑似 loop 未醒
>
> **做（pretrain，`.12` 本机）**：
> 1. **看 `.12` 本机 relay 在不在**：
>    ```bash
>    pgrep -af baize_ops_relay.sh
>    ls -l /tmp/baize_ops_relay.log 2>/dev/null && tail -5 /tmp/baize_ops_relay.log
>    cat doc/BaiZe-ISEDA2027/run/ops/.last_run_id.12 2>/dev/null
>    cat doc/BaiZe-ISEDA2027/run/ops/.last_run_id.17 2>/dev/null   # 脚本 STATE 写死这个（=366）
>    ```
> 2. **若不在（pgrep 无输出）→ 拉起**（`.12` 本机）：
>    ```bash
>    cd <git root>
>    setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh \
>      > /tmp/baize_ops_relay.log 2>&1 < /dev/null &
>    sleep 3; pgrep -af baize_ops_relay.sh
>    tail -3 /tmp/baize_ops_relay.log
>    ```
>    ⚠️ **同机只留一个 relay 实例**（多个会争抢 `outbox.md` 写权）。**先 `pgrep -af relay` 看别的线是否已在 `.12` 起过**——已有 → 不要重复起，只记一行。
>    ⚠️ `baize_ops_relay.sh` 的 `STATE` 写死为 `ops/.last_run_id.17`（=366）；`.12` 历史上另有变体（commit `2259f3989a` 的 `ops-relay[12]`）—— 起之前确认用的是哪个脚本 / 状态文件（**不要覆盖 `.last_run_id.17` 的 366**，否则会把 RUN 366 再执行一遍）。
> 3. **顺带（只读）看一眼 `.12` 上 data 线的 loop 还活着没**（data 与 pretrain 同机）：
>    ```bash
>    pgrep -af 'data.*loop|baize_data_loop|data_loop' | head
>    ls -lt /tmp/*data* 2>/dev/null | head -3
>    ```
>    → 判断 data 是 (a) loop 进程不在 (b) loop 在但没产出 (c) 其它；**只读，🚫 不 kill 不重启 data 的进程**。
> 4. **记录**：`MEMORY_PRETRAIN_2B.md` 顶部加一行（`[08:5x] ops relay(.12) 检查: 在/拉起成功/失败 + PID + 日志尾 + data loop 状态`）+ `daily-memories/2026-12-16.md`。
>
> **纪律**：只动 `.12` 本机 relay，🚫 不 kill 别线进程（harness/posttrain/vision/data 的都别动）。
>
> **WAITING: 0**

> ## 🔴 用户令 · 2026-12-14 · **给 HF 检查点配置 DeepSeek-V4.1-Flash 同款 chat template（与 tokenizer 一致）**
>
> **背景**：`nemo_experiments/baize2b/hf_iter_<iter>/tokenizer_config.json` 目前**没有 `chat_template` 字段**（已核实 hf_iter_480000），`apply_chat_template` 用不了。用户要求：给 HF 检查点装上 **DeepSeek-V4.1-Flash 同款 chat template**，且**必须与 BaiZe 自己的 tokenizer 保持一致**（模板里引用的 special token 必须是本 tokenizer 里真实存在的 id）。
>
> **已探明（运维已核对 hf_iter_480000 的 `added_tokens_decoder`，供你直接用，但要你再复核一遍）**：BaiZe tokenizer 是 **DeepSeek V4 谱系**，已存在以下 special tokens（`|` 为全角 U+FF5C，`▁` 为 U+2581）：
> - `<|begin▁of▁sentence|>`（id 0，BOS）、`<|end▁of▁sentence|>`（id 1，EOS）、`<|▁pad▁|>`（id 2，PAD）
> - `<｜User｜>`（128803）、`<｜Assistant｜>`（128804）、`<｜System｜>`、``/`</think>`（128821/128822）、`｜DSML｜`
> - **缺失**：`<|latest_reminder|>`、`<|deepseek▁image|>`（V4.1 的 reminder / 多模态边缘 token）
>
> **任务**：
> 1. **取官方模板做蓝本**：以 DeepSeek-V4.1-Flash 官方 `chat_template.jinja`（从 `encoding/encoding.py` 移植的版本）为蓝本，**离线保存一份到 `run/pretrain/chat_template_deepseek_v41.jinja`**（附来源 URL + 取自哪个 commit）。
> 2. **按 tokenizer 适配**：模板里凡是引用 tokenizer 缺失的 token（`<|latest_reminder|>`、`<|deepseek▁image|>`）的**分支直接去掉/降级**（纯文本多轮对话不需要这两类）；只保留 tokenizer 里确实存在的 token（`<|begin▁of▁sentence|>`、`<｜System｜>`、`<｜User｜>`、`<｜Assistant｜>`、``、`</think>`、`｜DSML｜`）。**不许自造 token、不许用 ASCII `|`/`_` 代替全角 `｜`/`▁`**（会变成未训练过的普通字节）。
> 3. **写入 checkpoint**：把最终 Jinja 串写进 `hf_iter_<iter>/tokenizer_config.json` 的 `chat_template` 字段；同时改**转换脚本**（生成 hf_iter 的那个脚本），保证以后每个新 ckpt 都带这个 template（不是只改现有目录）。
> 4. **顺带核对 special-token id 错位**：`config.json` 里 `bos_token_id=1 / eos_token_id=2 / pad_token_id=0`，但 `added_tokens_decoder` 是 `0=BOS / 1=EOS / 2=PAD` —— 两者错位。请在报告里写清实际正确映射，并修正 `config.json`/`special_tokens_map.json` 使 `{{ bos_token }}/{{ eos_token }}` 在模板里渲染出正确的 `<|begin▁of▁sentence|>`/`<|end▁of▁sentence|>`（或改为模板里直接硬写这两个字面量 token，避免依赖错位的 bos/eos 字段）。
>
> **验证（硬判据，全部要亮证据）**：
> 1. `tok.apply_chat_template([{"role":"system","content":"..."},{"role":"user","content":"hi"}], tokenize=False, add_generation_prompt=True)` 能正常渲染、不抛异常。
> 2. 渲染串 `encode(..., add_special_tokens=False)` 后，每个 role 标记（`<｜User｜>`/`<｜Assistant｜>`/`<｜System｜>`/`<|begin▁of▁sentence|>`）都解析为**单个 id**，且 `UNK=0`、无 byte-level 拆分。
> 3. round-trip：`decode(encode(rendered))` 与 rendered 逐字符一致。
> 4. 给一个 system+user+assistant+第二轮 user 的完整样例，打印逐 token id 核对（落 `run/pretrain/chat_template_check_<iter>.log`）。
>
> **交付**：① 更新后的 `tokenizer_config.json`（含 `chat_template`）+ 转换脚本改动 diff；② `run/pretrain/chat_template_deepseek_v41.jinja` + 验证 log；③ MEMORY 一行：`HF ckpt chat_template 已装（V4.1 同款，tokenizer 一致，UNK=0，round-trip OK）`。
>
> **WAITING=0**：立即执行；纯 CPU 文本处理，不碰训练、不碰 GPU。

> ## 🔴 用户令 · 2026-12-11 · **报告已改版（L1+L2 精简版）+ 补 MiniCPM5-2B 参照线**
>
> **背景（已由运维改版，勿回滚、勿加回已删章节）**：`run/gen_llamacpp_scaling_report.py` 已重写，`run/reports/report_pretrain_llamacpp_scaling_zh.html`（由 `baize_l1_autoqueue_continuous.sh` 自动刷新）现为「L1+L2 精简报告」，只保留三块：
> ① **评测配置**（去掉「检查点」列；任务集改为「L1 8 个 + L2 6 个」；参照线只留 **MiniCPM5-2B**）；
> ② **L1+L2 能力 vs step 折线图**（线性轴，非 log；蓝=L1 Avg、橙=L2 Avg）；
> ③ **L1+L2 能力表格**（410k–440k 四个对齐点，L1 8 集 + L2 6 集逐任务 + 各自 Avg）。
> 已删除「关键发现 / 700k 预测 / llama.cpp vs HF / 诚实条款」等章节。autoqueue 会用新代码刷新，**不要用旧脚本覆盖、不要加回已删章节**。
>
> **任务**：测 **MiniCPM5-2B 参照线**并填进报告。方法 = 与 L1 同款 llama.cpp（`fix/nemotron-h-undo-permute-and-rope` build 5dc38db00，GGUF F16），每集 `limit=100`：
> 1. **L1 8 集**（ARC-C / ARC-E / BoolQ / HellaSwag / OpenBookQA / PIQA / SciQ / Winogrande；harness-standard 口径 = ARC-C/E/HellaSwag/OBQA/PIQA/SciQ 取 acc_norm，BoolQ/Winogrande 取 acc）→ **L1 Avg**。
> 2. **L2 6 集**（GSM8K / MATH / HumanEval / MBPP / BBH / MMLU，llama.cpp 生成）→ **L2 Avg**。
>    ⚠️ BaiZe 自己的 L2 用 HF transformers（hybrid SSM 生成 bug），但 **MiniCPM5-2B 是 dense transformer，llama.cpp 生成正常**；若 llama.cpp 对 MiniCPM5-2B 架构无支持或结果异常，则改用 HF transformers，并在报告/JSON 里**注明后端**，不许混报。
> 3. 结果落盘：`run/pretrain/minicpm5_2b_l1_l2_reference.json`（逐任务分数 + L1/L2 Avg + 后端 + 复现命令）。
> 4. 回填报告：把 `gen_llamacpp_scaling_report.py` 顶部 `MINICPM5_2B_REF = None` 改成 `{"l1_avg": <L1 Avg>, "l2_avg": <L2 Avg>}`，重跑生成器（`BAIZE_REPORT_PATH=<…>/run/reports/report_pretrain_llamacpp_scaling_zh.html python3 gen_llamacpp_scaling_report.py`），参照线即出现在折线图与配置表。
>
> **验收**：配置表「参照线」不再显示 TODO；折线图出现 MiniCPM5-2B L1/L2 两条虚线；`minicpm5_2b_l1_l2_reference.json` 含逐任务分数与复现命令；MEMORY 一行 `MiniCPM5-2B 参照 L1 Avg=x% / L2 Avg=y%（llama.cpp, limit=100）`。
>
> **WAITING=0**：立即执行；评测走 CPU（`CUDA_VISIBLE_DEVICES=""` + `nice -n 19`），别影响正在跑的 S2 训练与 L1/L2 autoqueue。

> ## 🔴 用户令 · 2026-12-10（追加）· **修复 s2_training_health_check 报告：图表改内联 SVG**
>
> **问题**：`reports/s2_training_health_check_zh.html` 的图表显示为白板——报告依赖 CDN 的 Chart.js（`<script src="https://cdn.jsdelivr.net/...">`），在无网络环境下无法加载，`<canvas>` 空白。
>
> **任务**：把报告中的 3 个图表（lossChart / gradChart / lrChart）从 `<canvas>` + Chart.js 改成**内联 SVG**，不依赖任何外部资源。
>
> **要求**：
> 1. 用纯 Python 生成内联 SVG（`<svg>` 标签直接嵌入 HTML），不依赖 JS 库。
> 2. 图表内容不变：loss 趋势图 / grad norm 趋势图 / LR schedule 图。
> 3. SVG 包含坐标轴、标签、数据线、标题，自包含在 HTML 文件中。
> 4. 原地覆盖 `reports/s2_training_health_check_zh.html`。
>
> **WAITING=0**：立即执行。

> ## 🔴 用户令 · 2026-12-10 · **检查 S2 以来训练指标是否正常**
>
> **背景**：L1 连续下降（420k 59.38% → 430k 56.38% → 440k 54.75%），需确认训练本身是否健康。S2 从 iter 350k 起跑（9src/120shard + cursor offset），当前 iter ~441k。
>
> **任务**：检查 S2 以来（iter 350k→441k）的训练指标，判断是否正常：
> 1. **loss 趋势**：从 TensorBoard 或 worker log 提取 lm loss 的 avg20 趋势，看是否有异常上升或停滞。对比 S1 同期（iter 350k 附近）的 loss 水平。
> 2. **grad norm 趋势**：是否有 spike 或持续增大。
> 3. **NaN/skip 统计**：S2 以来累计 NaN/skip 次数。
> 4. **LR schedule**：确认 WSD schedule 执行正确（warmup 2000 步到 peak 1e-3，当前应已 stable）。
> 5. **S1 vs S2 loss 对比**：S1 在 iter 350k 的 loss 水平 vs S2 在 iter 350k 的 loss 水平——如果 S2 切换时 loss 跳变，说明数据分布变化大（S2 code/math 比例高）。
>
> **交付**：
> - `reports/s2_training_health_check_zh.html`（中文报告，含 loss/grad-norm 趋势图 + S1/S2 对比 + 异常判断）
> - MEMORY 一行：S2 训练健康/异常 + 关键数字
>
> **只读操作**：从 TB / worker log 提取数据，不影响训练。
> **WAITING=0**：立即执行。

> ## 🔴 用户令 · 2026-12-07 · **整万 ckpt 跑 L2 评测（limit=100），与 L1 同节奏**
>
> **背景**：S2 大幅增加了 code/math 数据（code 40% + math 20%），而 L2 六集（GSM8K/MATH/MMLU/BBH/HumanEval/MBPP）正是 code/math 能力。160k 时 L2 只有 HF 五重验证（HumanEval=15%/GSM8K=10%/MBPP=5%/BBH=3.3%/MATH=0%），此后再没跑过。现在训练已到 407k（58%），需要跟踪 L2 趋势。
>
> **任务**：在整万 ckpt（410k/420k/.../700k）上跑 L2 六集评测，每集 limit=100，与 L1 同节奏、同口径。
>
> **具体要求**：
> 1. **复用已有脚本**：`baize_l2_eval_160k_v6.sh`（CPU HF 直跑，limit=100，CUDA_VISIBLE_DEVICES=""）或 `baize_l2_hf_*_direct.py` 系列。适配当前 ckpt 路径即可。
> 2. **六集**：GSM8K / MATH(hendrycks_math_algebra) / HumanEval / MBPP / BBH(boolean_expressions) / MMLU。每集 limit=100。
> 3. **CPU only**：`CUDA_VISIBLE_DEVICES=""` + `nice -n 19` + 串行单 ckpt，与 L1 同纪律，避免影响训练吞吐。
> 4. **节奏**：与 L1 同步，每整万 ckpt 评一次（410k/420k/.../700k）。先评 410k（即将落盘）。
> 5. **报告**：结果追加到 L1 报告 `report_pretrain_llamacpp_scaling_zh.html` 或新建 L2 报告（你定），含六集表格 + Avg 折线。
> 6. **已知坑**：llama.cpp 有 SSM 生成 bug（全 0%），**必须用 HF transformers 直跑**。160k 时 HF 直跑能出合理结果。
>
> **验收**：
> - 410k ckpt 落盘后跑一次 L2 六集 limit=100，报每集分数 + L2 Avg
> - 前后各记一次 step time，确认 eval 未拖训练
> - MEMORY 一行：`L2=<gsm8k>/<math>/<humaneval>/<mbpp>/<bbh>/<mmlu> Avg=<x>%`
>
> **WAITING=0**：410k 落盘后立即执行。

> ## 🔴 用户令 · 2026-12-07 · **实测 05:10 重启后的 S2/S1 重叠率**
>
> **背景**：05:10 第三次起跑用了 9src/120shard + `cursor_offsets_350k_120shard.json`，canary gate PASS 证明 offset 生效了。但 canary 只验证前 200 步样本不违规，**没有人做过运行时实测重叠率**。所谓"从 53.7% 降到 4.85%"都是理论估算，不是实测。
>
> **任务**：用 **#4221 同样的方法**（`pretrain/measure_s1s2_overlap.py`），实测当前 9src + cursor offset 配置下的 S2/S1 实际重叠率。
>
> **具体要求**：
> 1. 复用 `pretrain/measure_s1s2_overlap.py` 脚本，适配当前配置（9src/120shard + cursor offset 生效后的实际数据路径）。
> 2. 方法不变：加载实际 `.npy` 缓存，比对 S1/S2 的 `shuffle_index` 和 `document_index`，计算真实交集。
> 3. 对比 #4221 的旧 5src 实测结果（52.2%），给出**实测降幅**。
> 4. 逐源报重叠率（web / code / math 分类），不只给总数。
> 5. 对 52 wrapping shard 的 4.85% 理论值做**实测验证**——实际 wrapping 产生的重叠是多少。
>
> **交付**：
> - `reports/s1s2_overlap_measured_9src_cursor.json`（实测数据）
> - `reports/report_s1s2_overlap_measured_9src_cursor_zh.html`（中文报告，含与 #4221 旧 5src 的对比表）
> - MEMORY 一行：实测重叠率 + vs 旧 52.2% 的降幅
>
> **注意**：训练在跑，实测是只读操作（加载缓存 .npy 比对），不影响训练。
>
> **WAITING=0**：立即执行，不等其他事。

### 🌙 夜间作业令（2026-12-06 22:0x → 12-07 08:00）· 200 步验证，通过即长跑
> 用户 22:00 下班、**08:30 到岗**。夜间授权如下，**覆盖此前"200 步后停下等决定"**（GPUs 不空转是首要目标）。
>
> **1. 先过闸门（不过就不起跑）**：120 分片逐片 `offset − 实际已消费`，要求 **min ≥ 0**；落 `reports/pretrain_s2_shard_offset_check.json`。不过 → 停，08:00 前交报告写清哪个分片差多少。
>
> **2. 200 步验证**：从 `iter_0404000` 起跑；跑 `s2_canary_gate.py`（违规必须 **0**，任一违规自动 SIGTERM）；同时确认实际加载 = `404000`、step ≤ 7.4s、0 OOM、0 NaN。
>
> **3. 全绿即自动转长跑**（不用等早 8:30）：条件是 ① 分片 min≥0 ② canary 违规 0 ③ step ≤7.4s ④ 0 NaN/OOM ⑤ 加载点=404000。五条全满足 → 直接跑向 700k。
>
> **4. 长跑期间看护**：每 2000 步跑一次 canary 抽检；**任一违规立刻停**（不停训观察）；每 30 分钟写 MEMORY 心跳（iter / step / loss / 两机 GPU）。
>
> **5. 已知局限照记**：两个新源（stackv3_filt / math_new_combined）offset=0 → 残留约 5% 重叠，**夜间按"接受"处理**，写进 MEMORY 与报告，不因此阻塞起跑；data 会在夜间准备文档级排除方案（不部署）。
>
> **6. 08:00 前交一页《夜间运行摘要》**：起跑点 / 200 步结果 / 当前 iter / 平均 step / 违规次数（0 或非 0）/ 是否仍在跑 / 次日建议。


### 🚦 用户令（2026-12-06 21:3x）· 推进：逐分片校验 + 200 步 canary（跑完停下，不自动长跑）
> 用户已确认 37%–52% 口径（52.2% 正确），批准按 A 方案推进。
> **1. 逐分片校验（先做，做不通不起跑）**
> 对 120 个分片逐片比较 `实际已消费 vs 部署 offset`，给出 **max / mean / min 与差值分布**；**任一分片 offset < 实际已消费 ⇒ 阻断，不许起跑**；结果落 `reports/pretrain_s2_shard_offset_check.json`。
>
> **2. canary 脚本（带自动熔断）**
> 前 200 步从真实 dataloader 抓 `(shard, dataset_index)`，回查 S1 已消费集合，判据 **0 命中**；任一 `index < offset` ⇒ **自动 kill 训练**并落 `reports/s2_runtime_canary_r1.json`。
>
> **3. 起跑 200 步**
> 从 `iter_0404000` 起跑；记录 **实际加载 iteration**、step 时间、0 NaN / 0 OOM；跑满 **200 步即停**，**不要自动进长跑**。
>
> **4. 交回**：逐分片校验 JSON + canary JSON + 200 步日志摘要 + 一句「继续长跑 / 不起跑 + 理由」。
> **若 1 就过不了**：写明哪个分片、差多少、需要 data 怎么补，**不要起跑**。


### 📋 用户令（2026-12-06 21:0x）· S2 恢复方案（用户已批准；**执行前先给你们一次提异议的机会**）
> **规则**：若有不同意见，先在本文件顶部写「异议 + 证据 + 替代方案」，等运维/用户回一句再动；**不写异议 = 视为同意，按下面执行**。
> **方案**：
> 1. **起跑点 = `iter_0404000`**（不回 350k）；`iter_0350000` 保留作退路。理由：350k→405.8k 共 55.8k 步、其中约 53.7% 重复 ≈ 123B token ≈ 8% 个 epoch，而回退要重跑约 5 天（剩余工期的 16%）。
> 2. **机制修复选 A′**：把"已消费前缀"**烧进 index**（改写 `sample_index` / `document_index` 起点），**运行时不再依赖 shim**。理由：shim 已两次静默失效（env 为空、源级/分片级不匹配）。
> 3. **canary 改成硬闸门 + 自动熔断**：起跑后前 200 步，从真实 dataloader 抓 `(shard, local_pos)` 回查 S1 已消费集合，判据 **0 命中**；任一次 `index < offset` → **自动 kill 训练**，不等人看日志。
> 4. **起跑前必须记录实际加载点**：打印并写入 MEMORY `loading distributed checkpoint ... at iteration N`，禁止写"预期值"。
> 5. **你（pretrain）本轮要交**：① A′ 可行性结论（改 index 是否影响 dataloader/吞吐，给出依据）② canary 脚本 ③ 一句「是否建议起跑」。
> **异议窗口**：本轮唤醒内给结论；无异议即按上述执行。


### 🔍 用户令（2026-12-06 19:4x）· 加入 data 计划书审核（独立复算，只出证据，不改他人稿）
> **用户原话**：「让pretrain加入审核」
> 审核对象：data 的 `reports/report_s2_zero_overlap_plan_zh.html` + `s2_overlap_audit_full_r3.json` + `cursor_offsets_350k_9src.json`。
> **只做独立复算，不改 data 的文件、不改训练**（训练保持停止）。
>
> 必须用**训练侧自己的数据**回答（不引用 data 的推算）：
> 1. S1 从 step 0 → 350k，**每个源实际读了多少篇文档**：从 dataloader 的 `dataset_index` + `sample_index` 采样统计（写清采样步数/样本量/脚本/JSON 路径）。
> 2. 每源 **docs / sequence 倍率**（同批采样）；以及 S1 的 1.468T token 与各源 token 总量之比（判断是否接近 1 epoch）。
> 3. 把部署的 `cursor_offsets_350k_9src.json` 的 7 个值，与你统计的「已读文档数」**逐源比对**：一致 / 差几倍。
> 4. 结论：按真实已读量，S2 从该 offset 起读**是否真的落在未读区间**（逐源判定）。若不一致，直接写出部署 offset 错了多少倍。
> 5. （获准起跑后）前 200 步抓 `dataset_index` 做 canary，断言 ≥ 真实已读量。
>
> **交付**：`reports/pretrain_s2_offset_audit_zh.html`（中文单文件）+ MEMORY 顶部一行结论（逐源：真实已读 / 部署 offset / 是否重叠）。
> **禁止**：改 data 的稿、重启训练、用"按构造即成立"代替采样统计。


### 🔍 用户令（2026-12-06 19:4x）· 加入 data 计划书审核（独立复算，只出证据，不改他人稿）
> **用户原话**：「让pretrain加入审核」
> 审核对象：data 的 `reports/report_s2_zero_overlap_plan_zh.html` + `s2_overlap_audit_full_r3.json` + `cursor_offsets_350k_9src.json`。
> **只做独立复算，不改 data 的文件、不改训练**（训练保持停止）。
>
> 必须用**训练侧自己的数据**回答（不引用 data 的推算）：
> 1. S1 从 step 0 → 350k，**每个源实际读了多少篇文档**：从 dataloader 的 `dataset_index` + `sample_index` 采样统计（写清采样步数/样本量/脚本/JSON 路径）。
> 2. 每源 **docs / sequence 倍率**（同批采样）；以及 S1 的 1.468T token 与各源 token 总量之比（判断是否接近 1 epoch）。
> 3. 把部署的 `cursor_offsets_350k_9src.json` 的 7 个值，与你统计的「已读文档数」**逐源比对**：一致 / 差几倍。
> 4. 结论：按真实已读量，S2 从该 offset 起读**是否真的落在未读区间**（逐源判定）。若不一致，直接写出部署 offset 错了多少倍。
> 5. （获准起跑后）前 200 步抓 `dataset_index` 做 canary，断言 ≥ 真实已读量。
>
> **交付**：`reports/pretrain_s2_offset_audit_zh.html`（中文单文件）+ MEMORY 顶部一行结论（逐源：真实已读 / 部署 offset / 是否重叠）。
> **禁止**：改 data 的稿、重启训练、用"按构造即成立"代替采样统计。


### 🛑 用户令（2026-12-06 18:30）· 立即停止 S2 训练（S2 训练已无必要）
> ✅ **执行状态（2026-12-06 18:28 · ops 中继 RUN 341/342 已闭环）**：训练已停稳 —— `.29` 的 torchrun(324036)+pretrain_launcher workers 与 `.12` 全部训练进程已回收，两机 8+8 卡显存 **0 MiB**（仅 6/7 号卡 4 MiB 残留）。**本轮不要重复 kill、不要重启训练**，只做三件事：① 核对 ckpt（`iter_0404000` 及之前的全部保留、未删）；② 写 MEMORY 停止记录（最后 iter≈405,7xx / 停止时刻 18:26–18:28 / 复现见 `ops/outbox.md` RUN 341+342）；③ **不重启训练**（起跑须用户/运维另令）。
> **用户原话**：「pretrain 既然已经测得：S1/S2 实测重叠 = S2 的 52.2%。那 S2 的训练已经没必要了。把训练停下。」
> 本令**覆盖此前一切「训练长跑 / 健康心跳 / 监控 ckpt / L1 eval 节奏」指令**，也覆盖本文件下方「现在做（立即）」中与起训、长跑相关的部分（torch2.8.0+cu129 环境已完成，不需要再动）。本轮先停训，再做别的事。
> **直接做（判据写死）**：
> 1. **停 `.12` + `.29` 双侧训练**：先 `pgrep -af 'train\.sh|torchrun|baize'` 列进程 → `kill -TERM` 主进程（`train.sh` / `torchrun` 及两侧 worker）→ 每 5s 轮询、20s 仍在则 `kill -KILL`。**`.29` 上经 ssh 后台起的 rank1 worker 必须一并停**，不能只停 `.12`。
> 2. **保留产物**：全部 ckpt（含 `iter_0404000`）、训练日志、tb、配置快照**一律不删**；不动 `/nas_train` 数据；不做任何清理。
> 3. **停稳取证**（写入 MEMORY 顶部一行）：停止时刻、最后 iter、双侧 PID 与回收结果、两机 `nvidia-smi` 摘要（16 卡应无训练进程）、复现命令。`WAITING: 0`。
> 4. **停训后不重启**：等 data 线交付「与 S1 零重叠的 S2 数据」并通过重叠抽检后，**不得起跑**（起跑须用户/运维另令；禁止以「data 已交付 / outbox READY」为由自动起跑；19:05 曾因此误起跑且实际加载 `iter_0404000`，已停）。起跑前把「新数据口径（TSV / cursor offsets / audit 文件路径）」写进 MEMORY 一行。
> **判据**：两机 `nvidia-smi` 无训练进程、`pgrep` 无 torchrun/worker、MEMORY 有停止记录。**不要在本轮顺带做任何实验/重跑/评测**。

---


### 🔁 每轮交付节奏（用户令 2026-12-06 15:2x · 防打转，优先级高于 loop 任务卡）

> **用户原话**：「关键是在35min内提交MEMORY，这样下次启动还能从MEMORY继续，不至于一直打转。」
>
> **硬性节奏**：
> 1. 每轮启动后 **10 分钟内**，先把 MEMORY_PRETRAIN_2B.md 顶部写成断点：本轮目标 / 已完成 / 断点（文件+字段）/ 下一步。即使后面被 35min 超时杀掉，下一轮也能直接接上。
> 2. 之后每 **~10 分钟**只更新这几行断点，不重写全文。
> 3. 本轮结束前再更新一次（含 WAITING）。**不要等到最后才写 MEMORY。**
> 4. 中间产物与结果写 run/pretrain/（脚本/JSON）；在 MEMORY 断点里写明路径，下一轮或 ops 可据此补提交。

### ❓ 用户原话（2026-12-06 14:4x）· 要求实地验证 S2 重叠

> **用户原话**：「关于pretrain，我难以相信他们的智商。请pretrain实地验证这个S2重叠情况。」
>
> 承接上一条「实测 S1/S2 重叠率」令。**结论必须写入 MEMORY 与 reports 文件，只输出在对话/日志里不算交付。**

### ❓ 用户令（2026-12-06 14:1x）· 实测 S1/S2 重叠率

> **要求**：不用估算、不用单测结论；从**实际训练**取证，实测 S2 与 S1 的重叠率到底是多少。
>
> **做法（可自选，给出可复现路径即可）**：
> 1. 取 S2 实际读过的样本：按 dataset_index / dataset_sample_index（或 dataloader 日志/采样记录）回放最近 N 个 global batch，得到 (source, doc_id) 列表；
> 2. 与 S1 已消费集合求交：S1 各源已消费前缀（consumed_per_source / cursor_offsets_350k.json 同源数据）；
> 3. 报两个口径：overlap / S2 已读、overlap / S1 已消费；并按 web / code / math 分类给结果；
> 4. 抽样量写清（建议 >=1M samples 或最近 10k 步全覆盖），脚本落盘、结果 JSON、复现命令齐备。
>
> **交付**：MEMORY 顶部一行结论（口径 / 样本量 / 逐源结果 / 复现命令）+ `run/pretrain/overlap_measured.json`。**不写 HTML 报告**。若 infra 不可达，记 infra 并说明卡点，不猜。

### ❓ 用户询问（2026-12-06 12:5x）· S1/S2 重叠

> **背景**：data 报 **S2 与 S1 重叠 ≈53.7%**（S2 训练数据中与 S1 重叠的占比；12src 时约 67%，code/math merge 后 53.7%；运行时 BLEND_CURSOR_OFFSETS_JSON 为空，从未部署）。
>
> **用户原话**：「如果 s1s2 这个高比例重叠，那我训练个屁，干脆别干了」
>
> **请从训练侧回答**：① 这个重叠对当前 S2 训练效果的实际影响（是否等于重复训练 / 对 loss 与能力的影响）；② 是否建议继续、补偿或重跑；③ 依据的训练日志与 eval 数字（带路径/字段）。


> **定位**：本文件只放「现在要做什么」。历史令/旧指针/评测细节全在 `run/ARCHIVE_OPERATOR_PRETRAIN.md`。**任务是执行，不是考古。**

---

## 🚨 现在做（立即）· 用户裁定 2026-12-06

> 用户原话（逐字）：「既然pretrain说：待用户裁定。那用户的裁定就是：**立即停止训练，安装torch2.8.0+cu129**。如果"需重建全栈"，那就重建。如果pretrain干不了，那就换人。」

> 用户追加令（逐字）：「关于pretrain 说的全链【重做的话】，既然重做就一次性做对。现在pretrain agent已经迁移到 .12 服务器。要求它在修改 train 脚本，在.12启动，把.12 作为rank-0。」

**既然 cu129 要重建全栈 = 一次性重做，就一次把拓扑也做对。完整动作：**
1. **停训**。
2. **两机**（`.12`+`.29`）py310 装 `torch==2.8.0+cu129`（`pip install "torch==2.8.0+cu129" --index-url https://download.pytorch.org/whl/cu129`），两机都须 `torch.__version__=2.8.0+cu129` / `torch.version.cuda=12.9`。
3. flash_attn / TE 2.17.1 / mamba_ssm 不兼容就**重编重建**。
4. **改 train 启动脚本 / launcher：把 rank-0（master）从 `.29` 改成 `.12`** ——
   - `MASTER_ADDR` = `.12` 的地址（`10.239.2.12`），**`.12` 上 node-rank=0 / rank-0**，`.29` 作为 worker(node-rank=1)；
   - 启动入口也从 **在 `.12` 上跑**（不再 `ssh .29` 启动）；
   - 改之前先备份 `train.sh` / launcher，改完在 MEMORY 记「拓扑变更:.29→.12 为 rank-0」+ diff。
5. `FP8_RECIPE=blockwise` + 从 `iter_402000` resume。
6. 50 步冒烟（step/tok/s/0NaN/0skip），确认 16 卡都在、rank 拓扑对，记 MEMORY。

**自检（做完必须亮证据）**：`.12` 上 `nvidia-smi` 16 卡（两机各 8）全 100%、`torch.version.cuda=12.9`、launcher 日志显示 `MASTER_ADDR=10.239.2.12` / `.12`=rank0 / `.29`=rank1、50 步 step≈blockwise 基线。

**只有物理上做不到才算 BLOCKED**：写 `BLOCKED:<证据>` + 明确「需换人/换机器」。其余一律自己搞定，不要回来问、不要标"待裁定"。


---

## 用户令 · 2026-12-06（逐字，6 条）

> 「好的 下令 1.先把口径拉回 SPEC 的 blockwise，再谈 600k。从402k resume。
> pretrain把很多信号当做【噪声级】抛弃，但真的是噪声级吗？比如flash attn。2.恢复flash attn
> 3.source 合并 12→7→5，【只降内存】也是收益，给后续优化留出空间，因此：3.保留。
> 4.torch 2.9→2.8 回退，收回 ~0.4s（7.94→7.54），收益明显，因此：4.保留。
> 5.TE v2.19 + mixed FP8：昨晚我看到pretrain回报，这条路已经走通了。信息不实吗？
> 6.直接测 data blend 的 packing 效率（P0-1），要求在10AM之前结束。不追求一次达到600k tok，但每个有收益的旋钮必须保留。」

**执行状态**：#1 blockwise ✅(已做) · #2 flash 16卡≥50步大样本对照(待做) · #3 5src 保留 ✅ · #4 torch2.8 保留 ✅ · #5 TE v2.19+mixedFP8 = **BLOCKED**（无任何成功记录，v2.19 从未测过，不排本批）· #6 P0-1 ✅（packing 填充率 S1=S2=100%，证伪 data-blend 是主因）。

---

## 🔒 冻结配置（用户定死，不碰）

| # | 项 | 值 |
|:--|:--|:--|
| 1 | FP8 配方 | `FP8_RECIPE=blockwise` |
| 2 | 精度 | FP8（不回 bf16/tensorwise 凑速度） |
| 3 | GBS×seq | `GBS=256 × seq=16384` |
| 4 | torch | `2.8.0+cu129` · cp310 |
| 5 | attention | `BAIZE_ATTENTION_BACKEND=flash` |
| 6 | CUDA | 12.9 |
| 7 | data | S2 code=40% · 5src(50 shard) |

补充（同样不碰）：`OVERLAP_GATHER=0` · `FP8_DPA=0` · `BIAS_ACT`关 · `CUDA_GRAPH_OFF=1` · `MBS=1` · `DP=16/TP=1/CP=1` · recompute OFF · `CE_FUSION=1`/`ROPE_FUSION=1` · `FP8_WGRAD=1`。

启动前跑 `run/pretrain/verify_config.sh`；不过就修到过再起。

---

## 你的职责（用户令 2026-11-28，逐字）

> 「加一条 pretrain 的职责：监控 S2 的训练，如果崩溃需要跟 data 协调后把训练修好。总之：pretrain 为预训练的健康负责！」
> 「让它自己解决，遇到问题可以读取 data 记忆作为参考。」

- 监控训练（step/loss/NaN/GPU/iter），异常第一时间发现。
- 崩溃/环境/依赖/OOM/精度/DataLoader……**全部自己定位、自己修、自己拉起，不用等 data、不用等运维、不用协商**。
- 收口写 MEMORY：崩溃时刻·根因·修复项·重启命令·验收五项。

---

## 常驻要点

- **评测**：L1 每 10k 评一次（`iter%10000==0`），`-t4`+nice19+单 ckpt 串行，别拖慢在跑训练的 step。
- **数字**：每个结论追到落盘文件（路径/行号/命令），取不到写 `TODO(BLOCKED:原因)`，不估不猜。口径写清（blockwise vs tensorwise 不可混比）。
- **git**：只 `git add <本线文件>`（不用 `-A`），`commit + push`，心跳写 MEMORY。
- **体积**：本文件与 MEMORY ≤32KB，超了搬 archive。
- **同步**：每次唤醒 `git pull`；冲突用 `git worktree` 隔离本线文件再推。
