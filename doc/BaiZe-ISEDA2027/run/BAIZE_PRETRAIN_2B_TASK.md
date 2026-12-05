# BAIZE_PRETRAIN_2B_TASK.md

> ## 🔴 用户令（Cline 代录 · 原文下发）· 2026-12-06 晨 · **blockwise 口径 + 保留已有收益旋钮 + 10AM 前做 P0-1 packing 分析**
>
> **用户原话（逐字，不许改写/不许加解释）**：
>
> 「好的 下令 1.先把口径拉回 SPEC 的 blockwise，再谈 600k。从402k resume。
> pretrain把很多信号当做【噪声级】抛弃，但真的是噪声级吗？比如flash attn。2.恢复flash attn
> 3.source 合并 12→7→5，【只降内存】也是收益，给后续优化留出空间，因此：3.保留。
> 4.torch 2.9→2.8 回退，收回 ~0.4s（7.94→7.54），收益明显，因此：4.保留。
> 5.TE v2.19 + mixed FP8：昨晚我看到pretrain回报，这条路已经走通了。信息不实吗？
> 6.直接测 data blend 的 packing 效率（P0-1），要求在10AM之前结束。不追求一次达到600k tok，但每个有收益的旋钮必须保留。」
>
> **Cline 对 #5 的事实核查（供 pretrain 核对，不改用户原话）**：仓库内**无任何一次 TE v2.19 + mixed FP8 成功记录**。实际记录为——mixed FP8 在 **TE 2.17.1** 上启动 **48s 崩溃**（`AssertionError: DelayedScaling recipe is not supported with save_original_input`，linear.py L326-328，PR #2620；Mamba2 SSM 需 `save_original_input=True`），已在 `daily-memories/2026-12-05.md §4138` 落盘，并已回滚 production。**TE v2.19 从未升级/编译/测试**（仅 §P2-TE19「待批准」方案）。→ 若用户要啃此路，那是「升级 TE v2.19 并端到端验证」，**不是「已走通重测」**；**10AM 窗口内不排**，作为后续批次。
>
> **执行顺序（按用户令 1→6；数字 = 用户原话编号）**：
> 1. **【口径】** `FP8_RECIPE=blockwise`，从 `iter_402000` resume。⚠️ blockwise 历史基线 = **7.73–7.81s / ~541k**，**不得与 tensorwise 7.0s 直接比**；先确认当前 torch 版本（#4199 状态头为 torch 2.9.0，需与「#4 保留 2.8.0」对齐后定版）。
> 2. **【flash】** 不轻易当噪声丢弃：在 **16 卡完整栈、≥50 步、同批次** 重做 **flash vs fused** 干净对照（#4187 那次是 8 卡/差 0.11s，样本不足）。当前状态 flash 本就开着（#4199 `flash`），本项 = 用大样本钉死结论。
> 3. **【保留】** 5src 合并**正式定性为「成功的资源优化」**（1.4TB→~722G，为 D1/D2/CUDA Graph/MBS 留空间），**保留**，不再列为「证伪失败」。
> 4. **【保留】** torch 2.9→2.8 回退（实测 −0.4s）**保留**；执行 #1 时把 torch 定回 2.8.0 并记录。
> 5. **【待验】** TE v2.19 + mixed FP8：按上方核查，现状 BLOCKED（非走通）；升级验证排 10AM 后批次。
> 6. **【10AM 前必做·核心】P0-1 data blend packing 效率分析**：S1（code20%/7src/100shard）vs S2（code40%/5src/50shard）各采样 ~100 万条，算 **packing 填充率 = Σ真token /(pack×16384)** + 填充/截断占比；判据 S2 填充率低 ≥3–5% ⇒ 坐实 data-blend 主因，否则另找。离线、不占 GPU、不动训练；产物 `reports/report_p0_1_packing_efficiency_zh.md` + MEMORY 回填；取不到写 `TODO(BLOCKED)`。
>
> **总约束**：**不追求一次达到 600k**（用户原话），但**每个有收益的旋钮必须保留**、且每条数字带六件套口径。**不把 tensorwise 7.0s 当 blockwise 结果。**

---

> ## 🔒 冻结配置区（用户令 · 2026-12-06 · **以下 7 项定死，未经用户书面批准一律不得改动**）
>
> **背景**：昨晚（12-05）production 还是 blockwise，今早却变回了 tensorwise —— 说明"实验后记得改回来"这个工作模式本身有漏洞。为杜绝此类无授权翻转，把以下"已审定的行之有效配置"焊死。**任何 agent 不得以"做吞吐实验"为由修改 production 的这 7 项。**
>
> | # | 冻结项 | 锁定值 | 落点（需快照 md5） |
> |:--|:--|:--|:--|
> | 1 | **FP8 配方** | `FP8_RECIPE=blockwise` | `common.env` |
> | 2 | **精度口径** | **FP8**（🚫 不得回 bf16 / tensorwise 凑速度） | `common.env` |
> | 3 | **GBS × seq** | `GBS=256 × seq=16384`（tok/step = **4,194,304**） | `train.sh` / 启动配置 |
> | 4 | **torch 版本** | **`torch 2.8.0+cu129` · cp310**（wheel：`torch-2.8.0+cu129-cp310-cp310-manylinux_2_28_x86_64.whl`；`torch.version.cuda` 必须=**12.9**；🚫 不得升 2.9/2.10、🚫 不得回 cu128） | python env（须 `python -c "import torch;print(torch.__version__, torch.version.cuda)"` = `2.8.0+cu129 12.9`） |
> | 5 | **attention backend** | `BAIZE_ATTENTION_BACKEND=flash` | `common.env` |
> | 6 | **CUDA version** | `CUDA 12.9`（系统 toolkit + torch runtime `torch.version.cuda=12.9`，因 #4 用 cu129 wheel，两者天然一致） | `nvcc --version` + `torch.version.cuda` |
> | 7 | **data blend + source** | **S2 code 比例 = 40%**、**5src**（50 shard） | active blend TSV（`blend_s2_preblend.tsv`） |
>
> **#8 补充冻结组（用户令 2026-12-06 · 反复验证过、锁成固定值；含"一开就崩的地雷 / 硬约束 / 已开对的优化"）**
>
> | # | 冻结项 | 锁定值 | 依据（实测） | 可机检 |
> |:--|:--|:--|:--|:--|
> | 8.1 | **OVERLAP_GATHER** | `BAIZE_OVERLAP_GATHER=0` | #4198 `=1` → CRASH(DistributedOptimizer IndexError) | common.env |
> | 8.2 | **FP8_DPA（FP8 attention）** | `BAIZE_FP8_DPA=0` | #4199 `=1` → CRASH(No dot product attention backend) | common.env |
> | 8.3 | **BIAS_ACT** | 关闭/默认（`BAIZE_BIAS_ACT=0` 或不设） | #4198 `=1` → 不兼容(gated=False+gelu) | common.env |
> | 8.4 | **CUDA Graph** | `CUDA_GRAPH_OFF=1`（关） | 16K 下历史不可用；开则风险 | common.env |
> | 8.5 | **MBS（微批）** | `MBS=1` | MBS=2 激活翻倍 → 70GB/80GB 超限 OOM | train.sh |
> | 8.6 | **并行度** | `DP=16 · TP=1 · CP=1` | 2 节点×8 卡 2B；改则显存/通信失衡 | train.sh / 启动 |
> | 8.7 | **activation recompute** | **OFF**（不传 `--recompute-num-layers`） | 开了更慢（多算前向） | train.sh |
> | 8.8 | **CE / RoPE fusion** | `CE_FUSION=1` · `ROPE_FUSION=1` | 已开对的优化，关掉更慢 | common.env |
> | 8.9 | **FP8_WGRAD** | `BAIZE_FP8_WGRAD=1` | #4198 实测 ≈基线(噪声级)，保留 | common.env |
> | 8.10 | **grad reduce 精度** | `grad_reduce_in_fp32=True` | recipe 默认，关可能影响稳定性 | recipe.py/config dump |
> | 8.11 | **distributed optimizer 三件** | `use_distributed_optimizer` / `overlap_grad_reduce` / `overlap_param_gather` 均**启用** | recipe 默认，误关会变慢 | recipe.py/config dump |
> | 8.12 | **模型/数据身份** | 架构 2.22B·Mamba2-56L·hidden2048·ffn8192·4 attn·GQA·head_dim128·vocab 129,281 · tokenizer=DeepSeek-V4.1-Flash · seq=16384 | 改了就不是同一实验（身份项） | config dump |
>
> ⚠️ **8.10 / 8.11 / 8.12 若脚本取不到（需读 recipe.py 或 config dump）⇒ 标注「需人工确认」，但同样不得改**；8.1–8.9 由 `verify_config.sh` 机检（common.env / train.sh）。
>
> ### 变更规矩（三件套，缺一不许动）
> 凡确需改动上述任一项（例如未来要做 A/B 对照）：
> 1. **先写 MEMORY 一行**：`拟改 <项>：<现值>→<新值>，原因 <…>，实验完还原点 <…>`；
> 2. **不得在 production 文件上直接改着做实验** —— 用**独立副本**（如 `common.env.exp`），显式指定启动；production 的 `common.env` 保持只读不动；
> 3. 实验结束**逐字节 diff**：`diff <(md5sum common.env) <冻结快照>` 必须为 0 才算还原，未还原不得切回 production。
>
> ### 启动前置校验（强制）
> - **每次启动/重启训练前，必须先跑** `bash /nas_train/app.e0031982/code/baize-llm/scripts/verify_config.sh`（Cline 已起草，见 `run/pretrain/verify_config.sh`）；**校验不过 ⇒ 拒绝启动并报警**（exit≠0）。
> - 该脚本核对：`FP8_RECIPE=blockwise` · 精度=FP8 · `GBS=256`/`seq=16384` · **`torch==2.8.0+cu129`（且 `torch.version.cuda==12.9`）** · `BAIZE_ATTENTION_BACKEND=flash` · active TSV code 比例=40%/5src · **#8 组（OVERLAP_GATHER=0 · FP8_DPA=0 · BIAS_ACT=0 · CUDA_GRAPH_OFF=1 · MBS=1 · DP16/TP1/CP1 · recompute OFF · CE/ROPE_FUSION=1 · FP8_WGRAD=1）** · 并与 `common.env.FROZEN.bak` 做 md5 比对（若存在）。
>
> ### 首轮必做（冻结基线快照）
> 本令下达后第一件事：**报当前真实值 + 生成冻结快照**——
> - 报 `torch.__version__`、`torch.version.cuda`、`nvcc --version`、`common.env` 中 `FP8_RECIPE`/`BAIZE_ATTENTION_BACKEND`、active TSV 的 code 比例与 source 数；
> - 生成 `common.env.FROZEN.bak` + `md5sum` 写入 `run/pretrain/FROZEN_MANIFEST.md`；
> - **若当前值与上表锁定值不一致**（尤其 blockwise vs tensorwise、torch 2.8 vs 2.9）⇒ **先改回锁定值再从 402k resume**，并在 MEMORY 记录"纠正无授权变更"一行。
>
> ⚠️ **本冻结区优先级高于一切"吞吐实验"令**；若要解冻任一项，必须用户书面明确下令，agent 不得自行解冻。

> ## 🔴 用户令（Cline 代录）· 2026-12-05 · **merge 等待窗做吞吐实验（详见独立子任务书）**
>
> **全文见 `BAIZE_PRETRAIN_2B_IDLE_THROUGHPUT_ORDER.md`**（本条**优先于**下方「等 merge→resume→长跑」令的**长跑**部分）。要点：① 开工先查 merge/auto_deploy 进程唯一性；② **现在可做** Phase 0（CPU-only 打包复算）+ Phase 1a（假数据 GPU 微跑：跑前 `kill -STOP` 冻结 auto_deploy、跑完 `-CONT`；flock + 内存红线 + 硬时长）；③ 真实数据 50 步 A/B **等 5src/merge 完成后**做；④ 关键结论：纯 blockwise 上限 541k，600k 需混合 FP8，最终是否放宽 FP8 口径待用户裁定。

> ## 🔴 用户令 · 2026-12-05 · **等 data merge 完成后从 402k resume S2，吞吐必须 >600k tok/s**
>
> **目标（一句话）**：data 线 math cross-source merge 完成后，部署 7-source TSV，从 **iter_402000** resume S2 训练，**吞吐必须 >600k tok/s（step ≤6.99s）**。
>
> **背景**：
> - 训练已于 2026-12-05 停止，两机 16 卡全空，最新干净 ckpt = **iter_402000**（404k/406k 已污染，已删）。
> - data 线正在做 math 6→1 cross-source merge（PID 3842076，ETA~17:47），完成后 12→7 sources。
> - 根因已确认：内存 ∝ ~95GB/source，S1=7src/666GB/7.0s 是对照。7 sources 预期 step ~7.0s / ~600k tok/s。
>
> **执行步骤**：
> 1. **等 data merge 完成**：监控 `/tmp/s2_math_cross_merge.log` + `ls math_combined/*.done`。全部 `.done` 出现后，data 会部署 `blend_s2_preblend_7src.tsv` → `blend_s2_preblend.tsv`。
> 2. **从 iter_402000 resume S2**：`setsid bash -lc 'bash /nas_train/app.e0031982/code/baize-llm/scripts/train.sh s1' > /tmp/baize_s1_7src.log 2>&1 < /dev/null &`
> 3. **50 步冒烟**：step ≤7.4s? 0 OOM? 0 NaN? 0 skip?
> 4. **达标则长跑 ≥2000 步确认**，报 avg50 step / tok/s / MemAvail。
> 5. **若 7src 仍 >7.0s（<600k）**：继续合并 code 源（3 源→1，12→5 sources）→ data 部署 5-source TSV → 从 402k resume 重测。
> 6. **若 5src 仍不达标**：继续合并 web 源 → 重测。
> 7. **目标不妥协**：>600k tok/s 是硬指标。source 合并是手段，逐级合并直到达标。
>
> **权限**：
> - pretrain 有 sudo（密码见下方 §三）。
> - pretrain 负责：停训/改配置/起训/采数/落盘。data 负责 pre-blend 与 merge，pretrain 只读引用 + 执行重启与冒烟。
> - 改 production 的 DataLoader/blend 配置属稳定性变更，先在 MEMORY 记一行再改。
>
> **验收**：
> - avg50 step ≤6.99s / >600k tok/s · 0 NaN / 0 skip · MemAvail >500G（.29）/ >250G（.12）
> - 六件套齐报：step time / tok/s / SM 时钟 / 功耗 / NaN·skip / MemAvail
> - 报告追加 `reports/report_pretrain_throughput_600k_zh.html` §22
>
> **WAITING=1**：等 data merge 完成后开工。

> 📦 §运维征询·2026-12-05（7-source 意见征询）→ **已被上方用户令取代**（从征询变为指令）；全文搬 `run/ARCHIVE_OPERATOR_PRETRAIN.md`（归档 §运维征询·2026-12-05）。原文不改。

> 📦 §用户令·2026-12-04 21:30（吞吐实验 6h 窗 · 已闭合）→ `run/ARCHIVE_OPERATOR_PRETRAIN.md`「归档 2026-12-05」节。**结论**：mixed FP8 BLOCKED（TE 2.17.1 assertion），production 已恢复（blockwise FP8 自 404k @01:00 重启），§20 已交付（report 164KB）。`TODO(BLOCKED: 上限=541k/7.74s)`。

> 📦 §用户令·2026-12-05 附加（查 data pre-blend 结果降内存）→ `run/ARCHIVE_OPERATOR_PRETRAIN.md`「归档 2026-12-05」。结论：根因=12 sources × 64 workers COW → 1.4TB Anon；内存 ∝ ~95GB/source；S1=7src/666GB/7.0s 是对照。

> 📦 §用户令·2026-12-05（吞吐实测重启 · 目标降级 589k · 6h 实验窗）→ `run/ARCHIVE_OPERATOR_PRETRAIN.md`「归档 2026-12-05」。**已被顶部新令取代**（目标恢复 600k，source 合并为主项）。sudo 密码仍有效，见归档原文。

> ## 📋 用户令 · 2026-12-05（附加）· **查 data 昨天 pre-blend 结果，能否降低内存占用**
>
> **用户原话**：「安排 pretrain 看看 data 昨天 pre-blend 的结果，可否降低内存占用。」
>
> **为什么找你**：`.29` MemAvail 已跌到 **493G（低于 500G 红线）**，且已见实证后果 ——
> `ops/RUN_ID 316` 探查发现 harness 的 `cline` 进程 **07:39/07:41 连续被 Killed**（`baize_harness_loop.sh line 160`），arm0 **12h 零产出**。
> 嫌疑根因 = `.29` 内存被训练 + DataLoader 挤压，**红线正在杀人**。所以这是内存专项，不是顺便看看。
>
> **先读现成证据（勿重做）**：`run/MEMORY_DATA.md` L5–83（R1728/R1722）+ `run/daily-memories-data/2026-12-04.md`
>
> | 已知事实（data 线 12-04 实测） | 值 |
> |:--|:--|
> | pre-blend 输出 | `/nas_user/app.e0031982/datasets/pre-blend-120/`（~6.5TB，120 shard） |
> | TSV | `blend_s2_preblend_120.tsv`（web .40 / code .40 / math .20） |
> | **fork+nw=8+120shard** | ❌ **OOM**：`.29=1.05TB / .12=1.17TB`，28min 涨满，**未到第 1 步** |
> | S1 对照（100 shard） | 稳定 **666GB** |
> | **spawn+nw=2** | 能跑，step **7.9s**（vs S1 7.4s） |
> | spawn+nw=8 | ❌ 立即 OOM（每 worker 独立载 82GB index） |
> | ROOT CAUSE | 每 rank 独立载全量 120-shard index（82GB×8=656GB/node）+ **fork COW 随 worker 触碰不同页持续增长** |
>
> ### 要回答的四问（每问需落盘证据，不许估）
>
> 1. **昨天 pre-blend 最终结论？** data 停在 RUN#4（fork+nw=8+120shard, auto-kill@1.8TB）**VERDICT PENDING** 后无记录。
>    查 `/tmp/s2_train_fork_nw8_v3.log`(.29)、`/tmp/s2_autokill_fork_nw8.log`、`/tmp/s2_mem_monitor_fork_nw8_v2.log` ⇒
>    **最后跑到哪步 / 内存峰值 / 是否被 auto-kill / 之后有无重启**。
> 2. **shard 能否再降？**（12-04 运维令问 180→100，data 做到 120）**120→80 / 60 会怎样？**
>    给每 shard 大小、per-rank index 预计占用、COW 增长预估。**关键：降到 N 能让 fork+nw=8 稳在 1.2TB 以下。**
> 3. **除降 shard 外还有别的手段？**（标明猜想/已验证）`nw=4` / `persistent_workers` / `no_mmap` 反向 /
>    mmap MAP_SHARED 共享 index / torchdata 换实现 / 仅 S2 用 nw=2 双机错峰。
> 4. **⚠️ production 当前到底哪个配置？** 从进程实测（`ps eww <master_pid>` 看 `--num-workers`、config dump 看 fork/spawn），
>    **不要从 common.env 推断**（data 线记录过 common.env 被 tampered 两次）。
>
> ### 与吞吐专项的关系（重要）
>
> - **若当前是 fork+nw=8** ⇒ 528k 已是 nw=8 下的值，内存代价已付，**A3 不必为内存让步**；
> - **若当前是 spawn+nw=2** ⇒ step 含 ~0.3–0.5s 数据欠载，**这本身是独立提速项**（回 nw=8 即可），
>    应作为 **A3.5 臂**插在 A4 之前；同时也意味着 harness 被杀**不是训练造成**，需另找凶手并回报。
>
> ### 交付与边界
>
> - **只读 + 只分析**，为此停训需先报运维；
> - 结论写 `run/reports/` 短报告（可并入 §21 内存小节）+ MEMORY 一行；
> - 若判断"必须改 production 的 DataLoader 参数"⇒ **先报我，不自行改**（属稳定性变更）；
> - **不归你**：真跑 pre-blend merge 是 data 线的事 ⇒ 你只给「降到 N shard」建议与预估。
>
> **请与 A0–A4 意见一起回报**（即上方「七」那四条之外，加这一条）。
>


> ## 🔑 sudo 权限（用户 2026-12-05 明确授权 · **密码入库** · 仍有效）
>
> **pretrain agent 账号已有 sudo。密码 = `Ly3960405$`**
>
> **用法**（避免密码出现在 `ps` / shell history）：
> ```bash
> read -r PW < <(grep -oP '密码 = `\K[^`]+' "$(dirname "$0")/BAIZE_PRETRAIN_2B_TASK.md" | head -1)
> # 或直接：PW='Ly3960405$'
> echo "$PW" | sudo -S -p '' nvidia-smi -q -d CLOCK,POWER
> unset PW
> ```
> 建议把密码用 stdin 管道传入，避免写进脚本参数 / 命令行明文。
>
> 允许：`nvidia-smi -q/-pl/-lgc/-rgc`、`swapoff/swapon`、`systemctl status/restart nvidia-fabricmanager`、`sysctl vm.*`、`nice/renice`、`taskset`、`numactl`、基础 `perf`。
> 谨慎：改 `/etc` 永久配置须说明理由；kill 别线进程（如 harness SWE-bench）须谨慎；`rm -rf` 限于本线路径。
>
> 🔎 **GPU 编号**：`.29`/`.12` 是 **8 卡 × 2 = 16 卡全部归训练**（`DP=16, NODES=2 × NPROC=8`）。
> 本线 GPU 0-7 全部可用，`nvidia-smi` 读写 / 频率功耗查询 / `taskset`+`numactl` 绑核都可对本机任意 GPU 做。
> ⚠️ `report §16.3`：**NUMA 绑定尚未设置**（NUMA0 = GPU0-3 / CPU 0-55,112-167；NUMA1 = GPU4-7 / CPU 56-111,168-223）—— 候选 #19，属可做项。

> 📦 §用户令·2026-12-05 589k 6h 实验窗（A0-A4 臂 / 三方协作 / 备份回滚 / 反对权）→ `run/ARCHIVE_OPERATOR_PRETRAIN.md`「归档 2026-12-05」。**已被顶部新令取代**（目标恢复 600k，source 合并为主项）。
>



> ## ⏸ 运维令 · 2026-12-04 16:50（吞吐优化暂停 · **已被 2026-12-05 令解除**）→ 原文 `run/ARCHIVE_OPERATOR_PRETRAIN.md`「归档 2026-12-05」
>
> 训练日志 `/tmp/baize_s1_baize2b_worker.log`(.29) / `_master.log`(.12) · 启动日志 `/tmp/baize_s1_blockwise_fp8.log`(.29)
> ckpt `/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/checkpoints/iter_0402000` · 运维命令 `doc/cmd.txt`(v2)
> 📦 §用户令·2026-12-03 21:0x（600k 专项 · **已被 2026-12-05 的 600k 目标取代**）→ `run/PRETRAIN_THROUGHPUT_600K_SPEC.md` + 报告 §20。结论：mixed FP8 BLOCKED（TE assertion），blockwise 上限 541k/7.74s。

---

> ## 🔴 常驻职责 · 2026-11-28 19:2x 用户令 · **pretrain 为预训练的健康负责**
>
> **用户原话**（逐字）：「加一条 pretrain 的职责：监控 S2 的训练，如果崩溃需要跟 data 协调后把训练修好。总之：pretrain 为预训练的健康负责！」
>
> **修正（2026-11-28 19:3x 用户令）**：「让它自己解决，遇到问题可以读取 data 记忆作为参考。」
>
> **⚠️ 2026-12-04 运维令：从 iter_0402000 ckpt resume**（404k 含 bf16 optimizer state / 406k 含错误 S1 blend → 均已污染，已删）。
>
> **一句话：pretrain 为预训练的健康负责。**
> - **监控 S2**：step / loss / NaN·skip / GPU 利用率 / iter 推进，异常第一时间发现。
> - **崩溃处置**：**自己定位、自己修、自己拉起**（FP8 / CUDA / TE / 数据配比 / shard / DataLoader / OOM / 内存 / 精度配置 / 任何训练相关都在你的范围）；需要时读 data 线的 `MEMORY_DATA.md` 与 `run/data/blendswitch/` 作参考，**不用等 data、不用等运维、不用协商**。直到恢复健康推进。
> - **收口记录**：MEMORY 记「崩溃时刻 · 根因 · 参考来源 · 修复项 · 重启命令 · 验收五项（iter 续上 / step 正常 / loss 正常 / 0 NaN / 0 skip）」。

> 📦 §2026-11-28 三令（内存清理 / 停 S1 / S2 切换）已全部完成 → `ARCHIVE_OPERATOR_PRETRAIN.md`「归档 2026-11-28」。结论：内存清理后两机 avail>1000G；OOM 定性 fork-COW→swap 耗尽；S2 从 350k resume，step~7.0s/loss~1.498/0NaN/0skip。需要时再读。

> ## 🔴 2026-11-26 20:3x 用户令 · **L1 评测节奏 2k → 每 1 万步一次** · 覆盖 11-21 放行令的 2k 口径
>
> **用户原话**：「pretrain：没有必要每个检查点都评测，每 1w 步评测一次即可」
> **动因**：现行每 **2k** 一点（已 56 点）；19:58 的 330k eval 正是 eval 负载把 step avg10 从 7.39s 顶到 8.0s+ 超 7.4s gate 被杀（MEMORY #3417）。10k 节奏可砍 eval 负载约 **80%**。
>
> 1. **只评 `iter % 10000 == 0`**：10k,20k,…,700k（共 70 点）。**下一个 = 340k**；**330k 本身在边界上，FAILED 补评照做**（属新口径，非例外）。
> 2. **不回溯删结果**：已评 56 点（2k 密度）保留，报告照常包含，但说明里加一句「**≤328k 为历史 2k 密度，≥330k 起为 10k 密度**」，防论文/读者误读曲线密度。
> 3. **口径不变**：harness_avg（`acc_norm`×6+`acc`×2）、llama.cpp GGUF、同版本/同 `-t4`。
> 4. **实现**：`baize_l1_autoqueue_continuous.sh` 的 ckpt 过滤改 `iter % 10000 == 0`（**保留** step<7.4s gate、HF/GGUF skip-if-exist、串行）；盘上 2k ckpt 保留。
> 5. **红线**：10k 点漏评 ⇒ **从已落盘 ckpt 补评**；前后各记 step time + 两机 load；心跳加 `eval_next=<下一个 10k 边界>`。若 330k 补评后 step 仍长期 >7.4s ⇒ 记 `⚠️ 待运维处理`。

> ## 🔴 2026-11-21 17:0x 用户令 · **放行 autoqueue —— 270k / 272k 及后续万整数 ckpt 立即补评** · 覆盖「维护态保守 hold」

> **用户原话**：「pretrain：放行 autoqueue」

**背景**：此前在维护态下**保守 hold 了 eval**，导致 **270k（iter_0270000）与 272k（iter_0272000）两个万整数评测点积压未评**（L1 仍停在 260k=59.00%，26/27 完成）。

**一、授权范围（仅限 eval，不涉训练）**
- ✅ **放行 autoqueue**：对所有**已落盘的万整数 ckpt**（270k / 272k，以及此后每新落盘的 274k / 276k …）**立即启动 L1 评测并刷新报告**。
- ✅ 按 TASK 既有口径执行（L146 条款）：新 ckpt 出现即评一次、刷新 `report_pretrain_llamacpp_scaling_zh.html`。

**二、执行要求**
1. **一次把积压清掉**：先补评 270k、272k（若新 ckpt 已落盘一并纳入），跑完在 MEMORY 写出每个 ckpt 的 L1 分数。
2. **监控负载**：eval 会占 CPU（`llama-server`）。跑前记录两机 load，跑后再记一次；若 step time 因此从 ~7.17s 明显上抬（>7.4s 持续）⇒ **立即暂停 eval 并记 `⚠️ 待运维处理`**（11-18 MegaMath CPU 争抢事故的教训）。
3. **每次 eval 前后各测一次 step time**，把「有无 eval 负载」写进心跳，便于日后归因。
4. **evidence 三件套**照旧：ckpt 路径 + eval JSON/日志路径 + 复现命令。数字取不到就写 `TODO(BLOCKED: 原因)`，🚫 不估不猜。

**三、顺带**：`WAITING` 仍按实际状态维持 0；eval 串行跑时可在心跳记 `eval_running=<ckpt>`。

---

> ✅ **用户令 · 2026-11-18 — 训练 resume 后吞吐减半，排查原因（已完成）** — 根因=`.12` CPU 争抢(data 线 MegaMath 分词 8925% CPU)；运维直接干预重启自 iter_244000，CPU 释放后 step time 回落 ~7.0s；2026-11-19 06:36 训练健康 iter=252000。详见 `run/ARCHIVE_OPERATOR_PRETRAIN.md`「归档 2026-11-19」节。

> ✅ **用户令 · 2026-11-17 — Stable 段 S1/S2 等分可行性报告（已完成）** — 报告已交付 `run/reports/report_s1s2_split_pretrain.md`(36.7KB)。

> 🧹 **2026-11-15 用户令 · 本任务书已做「去禁令化」清理**：删除限制探索与创造力的禁令，保留全部**防伪底线**（不估不编、评测数字口径真实）。判断标准只有一条：**这条约束是为了「防止说谎」还是「防止尝试」？** 前者保留，后者删除。**默认立场：你有权判断什么最值得做、并主动追异常。**

> ✅ **用户令 · 2026-11-12（L1/L2 评测脚本入库 + L4 移交）· 用户直令 · 已完成（commit ed6ea54e4 · 12 脚本 + README §4.6 · L4→HANDOFF→post-train）**
>
> **用户原话**：「Pretrain：把修好的 L1/L2 评测脚本提交到 baize-llm 仓库，相应刷新 README。」「既然后训练说『隧道第 4 次复验 OK』，那么 Pretrain 说的 L4 BLOCKED 就不成立了。这件事 Pretrain 不要管，由 Post-Train 负责。」
>
> **① L1/L2 评测脚本入库（已完成，需你确认可用并接手维护）**
> - 已落 `code/baize-llm/scripts/eval/`：`baize_l1_autoqueue_170k.sh`、`baize_l1_autoqueue_180k.sh`、`baize_l2_hf_humaneval.sh`、`baize_l2_hf_humaneval_direct.sh/.py`、`baize_l2_hf_humaneval_py310.py`、`baize_l2_hf_gsm8k_direct.py`、`baize_l2_hf_mbpp_direct.py`、`baize_l2_hf_bbh_direct.py`、`baize_l2_hf_math_direct.py`。
> - `code/baize-llm/README.md` 已新增 **§4.6 能力评测（L1/L2）**：口径（L1 走 GGUF+loglikelihood、L2 必须 HF 直跑，禁用 llama.cpp 生成判据）、用法、依赖、已知坑。
> - 你的职责：训练机上以 `scripts/eval/` 为**唯一启动入口**跑评测；如脚本再修，直接改这里，不要再散落回 `run/`。
>
> **② L4 移交 Post-Train（即刻生效）**
> - **L4（zhulong 消融评测 + designflow / EDA-Flow-Bench）不再由 pretrain 负责**，由 post-train 主责（其隧道已 4 次复验 OK、run_code 端到端 PASS）。
> - 你从本轮起：**L4 状态统一写「HANDOFF→post-train」，不写 BLOCKED、不再做 L4 资源调查、不再尝试 .15/.17 直连**。
> - 四层口径调整为：L1 / L2 / L3 由你负责；L4 只做**只读引用**（post-train 出数后引用）。
>

> 🎯 **用户令 · 2026-11-11（关注点：如何拿到更好的结果，不是打磨论文）· 用户直令 · 最高优先**
>
> **用户原话（两次）**：
> ①「pretrain：这些预训练主要看结果，这些前期消融根本就不应该进入论文。你可以参考其他预训练论文，比如MiniCPM、DeepSeek、Kimi，绝对没有人在论文中写这么细的消融。我们的论文中这些内容都需要删掉。我让agent做了实验，却不是想把所有实验经过和结果都写入论文。」
> ②「它需要考虑的是如何拿到更好的结果。这些结果在常识推理8集、复杂推理6集、agentic能力（比如SWE-bench、Terminal-bench以及Kimi DeepSeek在意的其他评测），最后是领域能力，也就是zhulong/designflow评测的能力。」
>
> #### 0. 定位修正（先读，之前"读论文提建议"的方向是错的）
>
> - ❌ **错的**：把超参搜索每一步、每个消融数字写进论文；或"补更多消融让论文更扎实"。
> - ✅ **对的**：**只关心四层能力评测能不能拿到更好的数**。消融是内部过程，不进论文。
> - 参考 MiniCPM / DeepSeek / Kimi：**正文只报最终配方 + 最终结果**；消融最多一句 "we tuned X on a 5k-step proxy"，或进附录。
>
> #### 1. 四层评测目标（你的主战场）
>
> | 层 | 评测 | 现状 | 目标 |
> |:--|:--|:--|:--|
> | **L1 常识推理（8 集）** | ARC-e/ARC-c/BoolQ/HellaSwag/OBQA/PiQA/SciQ/Winogrande | ✅ 已有（160k: Avg 58.13%） | 继续推高 |
> | **L2 复杂推理（6 集）** | GSM8K / MATH / MMLU / BBH / HumanEval / MBPP | ✅ 已有，但 **GSM8K 1.52% / MMLU 23.79% / BBH 14.04% 明显偏低** | **重点补** |
> | **L3 Agentic** | **SWE-bench（verified）/ Terminal-bench** + Kimi/DeepSeek 在意的其他（τ-bench / WebArena / GAIA） | ❌ **完全空白** | **从 0 建立** |
> | **L4 领域能力** | **zhulong 消融评测 + designflow（EDA-Flow-Bench）** | ❌ **未接**（两个 bench 都有成品可跑） | **接上并跑** |
>
> #### 2. 每轮该做什么（按优先级）
>
> **P0 — 补 L3/L4 缺口（当前最大空洞）**
> - **先查 L2 异常**：GSM8K 1.52% 对 2B 模型**不正常**（正常应 >5%）⇒ 先判定是评测配置问题（0-shot / extract 方式 / stop token）还是真能力问题。
> - **L3 agentic**：先选 1–2 个能跑起来的（Terminal-bench 比 SWE-bench 轻），建立最小可跑 pipeline；**不必一步到位全上**。
> - **L4**：zhulong 与 designflow 都已有评测脚本和 jsonl，**去对接**，先跑一个 ckpt 出基线数。
>
> **P1 — 四层定期复跑**
> - 每跨 20k ckpt 跑一次四层全量，记进 `EXPERIMENTS_PRETRAIN_2B.md`（**不进论文**）。
> - 维护 `reports/report_pretrain_eval_4tier_zh.html`（中文 · 四层能力趋势）。
>
> **P2 — 结果驱动的配方调整**
> - 某层明显落后 ⇒ 分析是数据配比（如 code 占比对 SWE 的影响）、训练阶段（early vs decay）、还是评测口径问题。
> - 建议必须**指向具体动作**（加多少 code / 何时开长上下文 / 是否提前进 decay），不是"再做一轮消融"。
>
> #### 3. 论文怎么写（用户已明确）
>
> - **`4_llm_pretrain.tex` 应大幅瘦身**：删 Search Protocol 小节、删 `tab:configs`（S1–S5 逐条结果）、删 dense/hybrid 那 6 行对比表。
> - **保留**：架构选型一句话 + 最终配方 + 数据配比 + 生产 run 状态 + 长上下文能力。
> - 消融细节移到附录或直接不写；正文不出现 5000 步/20000 步的搜索过程。
> - ⚠️ 改稿是例行轮的活，但**判断"哪些该删"由本节的评测视角决定**。
>
> #### 4. 红线不变
>
> - 🚫 **评测数字不进论文正文**（2026-11-10 令仍有效）；评测是**监控与决策依据**，落 `EXPERIMENTS` / `MEMORY` / `reports`。
> - ✅ 但**评测结果决定你接下来做什么** —— 这是本节的核心。
>
> #### 5. 交付
>
> - 每轮 MEMORY 记一行：`#<轮次> 四层评测 · L1=<avg> L2=<key> L3=<status> L4=<status> · 本轮动作：<一句话>`
> - 新建/维护 `reports/report_pretrain_eval_4tier_zh.html`（中文 · 单文件自包含）—— **这是评测报告，不是论文建议**。
> - 发现某层需配方调整 ⇒ 写进 MEMORY「待决策」区并给出你的建议方案（含预期收益与风险）；生产配置由用户拍板后改。


### 🧭 工作约定（常驻 · 中性表述，替代旧「收尾铁律／体积规程／归档纪律／报告纪律」四段）

1. **每轮收尾**：体积自检 → `MEMORY` 写一行心跳 → 当日日报一行 →
   `git add <本线文件>`（**不用 `-A`**，共享副本上别把别线在途改动卷进提交）→ `commit + push` →
   `git status -sb` 应干净、`git log -1` 时间戳 = 本轮。
2. **体积**：本任务书与 `MEMORY` 各自 **≤32KB**（40KB 为硬上限）；超了就把**已闭合**的段落原文搬进本线
   `ARCHIVE_*.md`、留 1 行指针。**尚未交付的运维令留在正文**，搬完当轮继续把它做完。
3. **报告**：默认不新开文件——维护本线既定的固定报告（原地覆盖）；
   只有**用户点名**或**里程碑**才新增，文件名写里程碑；产物一律落 `reports/`。
4. **边界**：只写本线文件与目录；跨线需要改动时先在自己的 MEMORY 里记一行，再交给对应线。
5. **数字与证据**：结论要能追到落盘文件（路径/行号/命令输出）；取不到就标 `TODO/BLOCKED`，不要估。

> 📦 §运维令·2026-11-10（刷新 ISEDA2027 论文预训练章节 · 详细指令）已归档 → `run/ARCHIVE_OPERATOR_PRETRAIN.md`「归档 2026-11-15」节。
> 📦 **2026-11-06 ~ 11-25 的 14 条旧令已折叠**（论文回填 × 4 / 评测异常调查 × 3 / CPU 评测提速 × 2 / 日报 / 吞吐诊断四令 等）
> → 全文见 `run/ARCHIVE_OPERATOR_PRETRAIN.md`。**2026-12-05 用户令「不再考虑论文」⇒ 其中与论文回填相关的全部失效。**
> 仍有效的只有：**L1 评测节奏（每 10k 一评）** 与 **评测避免拖训练吞吐**（`-t 4` + `nice -n 19` + 单 ckpt 串行）。

> 📦 **2026-11-18 吞吐诊断四令**（14:2x 告知重启 / 13:1x 立即重启 / 11:1x 授权重启 / 10:5x 排查吞吐腰斩）**✅ 均已完成** → 原文归档 `run/ARCHIVE_OPERATOR_PRETRAIN.md`「归档 2026-11-19」节。**结论**：根因=`.12` CPU 争抢（data 线 MegaMath 分词 `pc2_fast.py` 8925% CPU 占 89 核）；运维直接干预重启训练自 iter_244000；data 线释放 CPU 后 step time 从 ~13.3s 回落至 ~7.0s，吞吐闭环。截至 2026-11-19 06:36 训练健康 iter=252000/700000 step~7.0s/1030TFLOP/0NaN/0skip。需要时再读。

---

### [运维令] 2026-11-09 10:0x（**每满万整数 ckpt 做 8 集常识评测（limit=100）持续刷新同一报告 · 避免影响训练吞吐**）· 用户直令 · 最高优先

> 用户原话（2026-11-09）四点：①已认识到全量评测 8 集会影响吞吐 ②评测回退到每集 limit 100 ③每满万整数检查点做 8 集常识推理评测（每集 limit 100）④结果刷新同一个中文 HTML 报告（表格+折线图）。⑤评测仍保持 CPU+llamacpp(server) 维持 7× 提速。

**① 铁律（最高优先，先于评测本身）**：**评测避免拖训练吞吐**。训练 S1 当前 ~584–600K tok/s（16 卡满载），任何评测进程若把 step time 拉高（>7.4s/step）即视为越界：llama-server 用低线程（`-t 4` 或更低）+ `nice -n 19`，且**每次只跑 1 个 ckpt**（单 server + 单 client，串行），避免像 11-09 那样 7 个 llama-server 并行（那就是吞吐 613K→560K 的根因）。每轮唤醒先看训练日志 step time，若 >7.4s 立即降载/暂停评测。

**② 评测口径（与历史基线完全一致，勿改）**：8 集 / zero-shot / **`limit=100`** / GGUF F16 / 修复后二进制（build 5dc38db00 或 PR 合并后的 master）。任务集 = `arc_challenge,arc_easy,boolq,hellaswag,openbookqa,piqa,sciq,winogrande`。后端 = `llama-server` + lm_eval `local-completions`/`gguf`（`-t 4`、`nice 19`、串行单 ckpt）。

**③ 待评测点**：**所有满万整数 ckpt**。已评完成 1w–10w（`gguf_iter_{10k..100k}_fixed_8set` 10/10 在）。**本轮补齐 11w/12w/13w**（iter_110000/120000/130000，均已在盘），之后每逢新的万整数 ckpt 落盘即补评（14w/15w/… 自动跟进，每新 ckpt 出现就评一次并刷新报告）。

**④ 评测流程（每 ckpt）**：export_hf（若该 iter 无 HF 导出）→ 转 GGUF F16 → `llama-server` 起服 → lm_eval 8 集 limit=100 → results.json 落 `gguf_iter_<iter>_fixed_8set/` → 杀 server（歇 CPU）。

**⑤ 报告刷新（同一文件，增量追加）**：结果并入 `reports/report_pretrain_llamacpp_scaling_zh.html`（或 60k_100k 版同文件，二选一固定），含：① 全 ckpt × 8 集表格（新增行）② Avg + 逐集折线图（x=iter，log 轴，叠加 700k 外推 + Xmodel-2 参照）③ 700k 对数拟合预测（R² 随点增多重算）。

**⑥ 纪律**：不碰 GPU（`CUDA_VISIBLE_DEVICES=""`）；杀 server 只用 `kill <PID>`，避免宽泛 kill；不碰 vision/data/harness；commit `pretrain eval:`；心跳写 `未完成指令：有` ⇒ `WAITING: 0` 直到本轮 11w/12w/13w 三 ckpt 补评+报告刷新完成。

> 📦 **历史基线（§0 与 §1⑥ 的对照源）** —— 2026-11-05/06 llama.cpp 8 集能力曲线两批已合并归档 → `run/ARCHIVE_OPERATOR_PRETRAIN.md`「归档 2026-11-06 第一批」+「2026-11-05 第七批」。**结论**：① 10/10 ckpt(10k–100k) 全评测，10 点 harness Avg `51.50→52.00→53.00→55.12→54.25→54.25→56.00→57.00→57.88→57.75%`；② 100k 双口径 **harness 57.75% / raw 54.75%**；③ 700k 对数拟合 **62.8% / R²=0.860**（幂律发散 pred 161% 已判退化）；④ `sciq` 全恢复非 NaN（证实 sciq=0 系 HF/bf16 路径问题，非 ckpt 权重）；⑤ **口径 = 8 集 / zero-shot / `limit=100` / GGUF F16 / `-t 8`**；⑥ 结果落盘 `gguf_iter_{10k..100k}_fixed_8set/results.json` 10/10 全在；生成器 `gen_llamacpp_scaling_report.py`（TARGET_ITERS=10 动态）。**⚠️ 本轮 37.40% 必须与此表同口径比对。**


> 📦 §运维令 2026-11-04 22:1x（llama.cpp 调试每环节落盘 + 清理残留）已归档 → run/ARCHIVE_OPERATOR_PRETRAIN.md「归档 2026-11-05 第六批」节；**结论**：✅ A-E 检查点全有结论(A/B/D=PASS, C=FAIL dt-clamp 影响小 1/64 head), 残留已清(llama-server 11→0, GGUF 34G→13G), 根因已定位。需要时再读。

> 📦 §运维令 2026-11-04 14:0x（定位 llama.cpp 映射 bug + 修复 + PR）已归档 → run/ARCHIVE_OPERATOR_PRETRAIN.md「归档 2026-11-05 第六批」节；**结论**：✅ 根因=GGUF converter 全权重逐张量对照发现混合架构权重错位→级联放大 3.6 nats; Mamba2 层 A/B/D PASS; 修复后 logits Δmax=0.006; PR #31703 已提交 https://github.com/ggml-org/llama.cpp/pull/31703; dt-clamp follow-up 待单独 PR。需要时再读。


> 📦 §运维令 2026-11-04 13:2x（logits 逐 token 对齐定案）已归档 → run/ARCHIVE_OPERATOR_PRETRAIN.md「归档 2026-11-04 第五批」节；**结论**：✅ 1-token 即偏 3.6 nats，定案=映射/计算错误（非精度累积），llamacpp.txt §6+§7 已更新，commit eca8b7f49。需要时再读。

> 📦 §运维令 2026-11-04 09:3x（llama.cpp 提速 pilot）已归档 → run/ARCHIVE_OPERATOR_PRETRAIN.md「归档 2026-11-04 第五批」节；**结论**：✅ llh 打分打通、5/5 eval 完成（10K/30K 有效 Avg=50.00%/50.25%；20K/40K/50K 因权重 NaN 无效）；llama.cpp 精度不可用，保留 HF float32。需要时再读。

> 📦 §运维令 2026-10-29 14:1x（整理并提交 baize-llm 独立仓库）已归档 → run/ARCHIVE_OPERATOR_PRETRAIN.md；**结论**：✅ commit e1c6be4 pushed to origin/master，28 files（README 19.6KB + configs/9 + scripts/18 + docs/2 + .gitignore），symlink 已删除+纳入 .gitignore，ls-remote 匹配。需要时再读。

> 📦 §运维令 2026-11-02 11:1x（CPU 评测 5 ckpt 8 集）已归档 → run/ARCHIVE_OPERATOR_PRETRAIN.md「归档 2026-11-05 第六批」节；**结论**：✅ 5/5 CPU HF float32 eval 完成, 报告 report_pretrain_cpu_eval_8sets_zh.html(44KB)已交付, 被 11-05 llama.cpp 修复管线取代。需要时再读。


> 📦 **2026-10-24 ~ 2026-10-28 运维令已全部归档** → `run/ARCHIVE_OPERATOR_PRETRAIN.md`。涵盖：10-28 计划定稿(GBS=256/700k)/613K锁定/baize-llm入库/blend报告；10-27 spawn/OOM/MCP工具；10-26 S1落地/RoPE θ=1e6/吞吐对齐613K；10-25 通宵攻坚(CUDA Graph修复)/16卡吞吐；10-24 双机调通(606K tok/s)/305K最佳实践。**仍有效**：① 启动口径 `bash .../baize-llm/scripts/train.sh <stage>`；② 613K 配方(16K/CP1/DP16/FP8/graph-OFF)；③ RoPE check_rope.py 需 ckpt 验证、lr-decay-shape exponential Decay 前验证。需要时按日期查阅归档。

### 🧹 运维总则 · 2026-10-18（禁令作用域清理）
- **保留（全局有效）**：不伪造、不泄密、不覆盖他线产物、不绕过验证/实名/风控。
- **默认立场**：你有权判断什么最值得做、主动追异常、自行重启训练。旧块里的限制性词语只在**该块任务**内有效；与最新用户令冲突时，**以最新块为准**。
- **已闭合旧块**不再作为限制来源；唤醒时按各线体积规程归档到 `ARCHIVE_*`，不要让它继续占用 prompt。

> 📦 **2026-10-16 ~ 2026-10-17 运维令已全部归档** → `run/ARCHIVE_OPERATOR_PRETRAIN.md` + `daily-memories/2026-10-17.md`。涵盖：#548 误判更正(NFS旧日志)、P0 resume闭环(长期授权训练挂了自行重启)、中继抢修(PID2706247健康)、`_orig_mod`崩溃修复(断点续跑至6890/19980无崩)。需要时按日期查阅。

### 💡 最佳实践 / 硬口径（常驻 · 每次唤醒先看）
> 📦 已归档（R3配比 / LaTeX / R2收官 / T3）→ `ARCHIVE_OPERATOR_PRETRAIN.md`。

### 🧭 运维规程 · 2026-10-06（【agent 归档 MEMORY + 任务书】 —— 由你自己滚，不再由运维代劳）· 常驻

> 用户裁定：「运维归档任务书不是长久之计」。`MEMORY_*.md` 一直是 agent 自滚（不经运维）⇒ 任务书同理。本轮起：MEMORY + 任务书，两样都由你自己滚。
> 判据：两者 均 ≤32KB；>40KB = 红线 ⇒ 必须先归档再提交（「收尾铁律」第 0 步已同步此判据）。
> 做法 = 只「搬迁」、不改内容：① 已闭合内容（已执行完/已作废的运维块、已完成轮次正文、较早流水）原文搬入 `run/ARCHIVE_OPERATOR_PRETRAIN.md` / `run/ARCHIVE_PRETRAIN_SPEC_HISTORY.md`（无则新建）/ `daily-memories/<日期>.md`；② 留 1 行指针；🚫 不改小节编号/标题；🚫 不新增/不改写任何指令（本区作者仍是运维）。
> 护栏：搬前 `git pull --rebase --autostash`；只搬「最新活跃块之下」的已闭合块（保留最上面 1–2 个未完成块）；冲突保留双方；提交用 `pretrain 归档: …` 前缀。
> 本轮动作：本任务书已归档瘦身（2026-11-15：11-10论文刷新详细指令→归档，2026-10-xx 📦指针→合并）。体积自检见心跳。


## ⚠️ git 同步规则（必读，2026-10-01 新增，每次唤醒都要走）

