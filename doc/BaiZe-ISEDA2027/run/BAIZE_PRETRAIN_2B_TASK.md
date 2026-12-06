# BAIZE_PRETRAIN_2B_TASK.md

> **定位**：本文件只放「现在要做什么」。历史令/旧指针/评测细节全在 `run/ARCHIVE_OPERATOR_PRETRAIN.md`。**任务是执行，不是考古。**

---

## 🚨 现在做（立即）· 用户裁定 2026-12-06

> 用户原话（逐字）：「既然pretrain说：待用户裁定。那用户的裁定就是：**立即停止训练，安装torch2.8.0+cu129**。如果"需重建全栈"，那就重建。如果pretrain干不了，那就换人。」

**动作顺序**：
1. **停训**。
2. **两机**（`.29`+`.12`）py310 装 `torch==2.8.0+cu129`（`pip install "torch==2.8.0+cu129" --index-url https://download.pytorch.org/whl/cu129`），两机都须 `torch.__version__=2.8.0+cu129` / `torch.version.cuda=12.9`。
3. flash_attn / TE 2.17.1 / mamba_ssm 不兼容就**重编重建**（该重建就重建）。
4. `FP8_RECIPE=blockwise` + 从 `iter_402000` resume。
5. 50 步冒烟（step/tok/s/0NaN/0skip），记 MEMORY。

**只有物理上做不到（wheel 装不上、编译反复失败）才算 BLOCKED**：写 `BLOCKED:<证据>` + 明确「需换人/换机器」。其余一律自己搞定，不要回来问、不要标"待裁定"。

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
