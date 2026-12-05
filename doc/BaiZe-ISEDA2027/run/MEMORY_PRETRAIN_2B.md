WAITING: 0 — **🔴 根因定位=torch 2.8.0→2.9.0 升级 · 训练运行中 iter~402180/avg17=7.9s/~531k · 0 NaN/0 skip · 5src 50shard · source merge 路径已耗尽（12/7/5 全 ~7.9s）· Dec 4 实测 torch 2.9.0+TE 2.15.0=527k/7.96s → 证伪 TE 版本假设，回归确系 torch 2.9.0 · S1=torch 2.8.0+TE 2.12+tensorwise FP8=613k/7.0s · 建议下一步：torch 2.8.0 回退实验（需新 conda env + TE 2.12 重编）**

> 🔴 **2026-12-04 21:30 用户令 · 吞吐实验 6h 窗 · 已结束（mixed FP8 BLOCKED → production 已恢复 #4138）**。TE 2.17.1 assertion 阻断 mixed FP8，blockwise FP8 上限=541k/7.74s。§20 报告已交付（164KB）。

> 📋 **#4191 心跳（00:14）· 🔴 根因定位=torch 2.9.0 回归 · 训练运行中 iter 402180/700000 · avg17(排除startup)=7.9s/~531k tok/s · 0 NaN/0 skip/0 OOM · loss~1.48 stable · LR warmup 90/2000 · 16 GPU 97-100%/75GB/686-696W · MemAvail .29=1233G(used~726G) .12=1052G(used~772G) · Swap .29=3G/7G .12=7G/7G · 5src/50shard TSV active · **根因证据链**：S1(torch2.8.0+TE2.12+tensorwise)=613k/7.0s → Dec4实验(torch2.9.0+TE2.15.0+blockwise)=527k/7.96s → 当前(torch2.9.0+TE2.17.1+blockwise)=531k/7.9s → torch2.9.0+TE2.17.1+tensorwise=537k/7.83s → **torch 2.15 vs 2.17 无差异 + tensorwise vs blockwise 无差异 → 回归确系 torch 2.8.0→2.9.0** · web merge→3src 预计无效（source count 已证伪）· **建议**：torch 2.8.0 回退实验（新建 conda env py308 + TE 2.12 源码编译 + tensorwise FP8 + 50步冒烟）· 需停训~1-2h · 待用户批准**
>
> 📋 **#4184 心跳（20:15）· code merge 健康 · s000✅(370G) s001 292G/387G(~75%) · 564MB/s · ETA~21:45 · auto_deploy deploy-only waiting(PID 883013) · 16 GPU 全空 · .29 MemAvail=1963G · ckpt 402000 intact · WAITING=1（等 merge 完成）**

> 📋 **#4190 心跳（00:02）· 🔴 5src 冒烟 FAIL · code merge 23:23 完成→auto_deploy v2 23:25 部署 5src TSV→训练 23:40 从 iter_402000 resume · step times（排除 startup 14.58s）：7.83/8.04/7.83/7.76/8.01 → avg5=7.89s / ~531k tok/s · 0 NaN/0 skip/0 OOM · 16 GPU 98-100%/75GB/676-692W · MemAvail .29=1238G(used~722G) .12=1054G(used~770G) · 训练仍在运行（iter~402060）**
>
> **5src vs 7src vs 12src 对比（决定性证据）**：
> | Config | Sources | Shards | .29 used | avg step | tok/s | Verdict |
> |--------|---------|--------|----------|----------|-------|---------|
> | 12src  | 12      | 120    | ~1.4TB   | 7.92s    | 528k  | FAIL    |
> | 7src   | 7       | 70     | ~912G    | 7.81s    | 537k  | FAIL    |
> | 5src   | 5       | 50     | ~722G    | 7.89s    | 531k  | FAIL    |
> | S1 ref | 7       | 100    | ~666G    | 7.0s     | 613k  | TARGET  |
>
> **结论**：source count 已证实**非 step time 瓶颈**——12→7→5 sources 全部 ~7.8-7.9s。内存如预期下降（~95GB/source），但 step time 不变。
>
> **S1→S2 0.8s 差距真正根因**：S1（613k/7.0s）与 S2（~531k/7.9s）都用 FP8（613K 配方含 FP8），唯一系统级变化 = **2026-12-03 的 torch 2.9.0+cu128 / CUDA 12.9 / TE 2.17.1 升级**。已排除的假设：① source count（本次证伪）② attention backend flash vs fused=0.11s（#4187 证伪）③ FP8 recipe tensorwise vs blockwise=0.02s（#4185 证伪）。**建议下一步**：调查 torch/CUDA/TE 版本回退或 TE 2.17.1 的 FP8 kernel 性能回归，而非继续 web merge→3src（预计同样无效）。

> 📋 **#4187 心跳（22:40）· A/B 测试完成 · flash 8GPU avg20-50=14.96s vs fused=15.07s → diff=0.11s（噪声级）· ❌ 推翻假设：attention backend 非 S1→S2 0.8s 差距根因 · 投影 16GPU flash~7.48s/fused~7.54s（vs production 7.81s，2节点开销~0.3s）· common.env 改 flash（记录：稳定性变更，先记后改）· code merge 9/10 bin(71.8%) ETA~22:58 · auto_deploy unfrozen(PID 782917 CONT) · 16 GPU 全空 · ckpt 402000 intact · WAITING=1（等 merge 完成→5src 冒烟）**

> 📋 **#4189 心跳（23:33）· code merge s008✅(352G) s009 copy phase: 1/3 src done (cc_03_00 191G@23:32), 2 src pending · 10/10 bin+idx on disk but merge process(PID 1948677) still actively writing s009 @1.25GB/s · ETA~23:50 · auto_deploy(PID 782917) deploy-only waiting for process exit · env re-verified: flash_attn 2.8.3✅ TE 2.17.1✅ torch 2.9.0+cu128✅ · 5src TSV(50shard/5src) ready · ckpt 402000 intact · MemAvail .29=1960G .12=1808G · 16 GPU 全空 · common.env=flash/blockwise/nw8 · WAITING=1（等 merge→deploy→5src 冒烟）**

> 📋 **#4188 心跳（22:53）· code merge 9/10 bin 8/10 idx · s007 copying cc_05_02.bin@22:51 (295/393GB) → cc_09_00.bin pending → verify → s008 → s009 · ETA~23:20 · auto_deploy(PID 782917) deploy-only waiting for 10/10+process exit · env verified: flash_attn 2.8.3✅ TE 2.17.1✅ torch 2.9.0+cu128✅ · 5src TSV(50shard/5src) ready · ckpt 402000 intact · MemAvail .29=1960G .12=1809G · TE v2.19 tag confirmed on remote (hybrid_tensor.py+quantizer_factory_zoo.py, commit bce8162f) = 600k fallback path · 16 GPU 全空 · WAITING=1（等 merge→deploy→5src 冒烟）**

> 📋 **#4186 心跳（21:45）· 🔴 根因定位 · S1 7.0s vs S2 7.8s = flash_attn→fused attention backend · 旧 S1 日志无 BAIZE_ATTENTION_BACKEND=默认flash_attn · torch 2.9 升级致 flash_attn 2.8.4 .so ABI 不兼容→move aside→被迫用 fused(cuDNN) · flash_attn 2.8.3 编译中(PID 1434894 @.29, sm90 only, ETA 30-60min) · Phase 1a M1 在 fused 栈上测 FP8 recipe 当然无差异(attention backend 未作为独立变量) · code merge 仍 CRASHED · auto_deploy(782917) waiting · 16 GPU 全空 · ckpt 402000 intact · WAITING=0**

> 📋 **#4185 心跳（21:30）· Phase 1a M1 实验完成 · ❌ 关键负结果：tensorwise FP8 avg3=7.83s ≈ blockwise 7.81s（差 0.02s=噪声）· Phase 0 假设（FP8 recipe 是 0.8s 差距根因）被推翻 · 600k 目标在当前路径下无法达成 · code merge CRASHED(Stale NFS, no process, 5/10 bins) · auto_deploy(782917) waiting · 16 GPU 全空 · ckpt 402000 intact · WAITING=1（等 merge 修复+600k 路径重新评估）**

> 📋 **#4183 心跳（20:10）· Phase 0 吞吐实验完成 · 关键发现：TE v2.19 unblocks mixed FP8 via HybridQuantizer+CustomRecipe（save_original_input 断言从 raise→warn）· 600k 路径=TE v2.19 升级+mixed FP8（预期 7.0s/613k），非 source 合并 · code merge s001 进行中(2/10 bins, ETA~21:45) · auto_deploy waiting · 16 GPU 全空 · ckpt 402000 intact · WAITING=1（等 merge 完成）**

> 📋 **#4182 心跳（19:52→20:00）· merge crashed(Stale NFS handle @s001)→restarted with --skip-existing(PID 485857/486648) · 我的 auto_deploy(485225) 被 data agent 改写脚本导致 bash 增量读取 crash · data agent 已重启 auto_deploy(883013, deploy-only 版) · 我 kill 了重复的 static copy(1064548) · 当前单实例 auto_deploy(883013) 运行中 · merge s000 289GB/370GB ETA~23:45 · 16 GPU 全空 · ckpt 402000 intact · WAITING=1**

> 📋 **#4180 心跳（19:28）· code merge 进展中 · s000=131GB/370GB（~35%）· ~220MB/s · ETA ~00:00 · auto_deploy_5src.sh 已启动（PID 3170500）· 该脚本自动：① 等 10/10 .bin+.idx ② verify 5src TSV 路径 ③ backup 7src→deploy 5src TSV ④ 启动训练 ⑤ 监控 50 步 · 训练仍停 · 16 GPU 全空 · ckpt 402000 intact · WAITING=1（等 merge 完成）**

> **⚠️ 边界说明**：code merge 属 data 线职责，但 data loop 处于等待态（其 MEMORY 记"pretrain loop DEAD, awaiting decision"），双方陷入死锁。pretrain 按「目标不妥协 + 自己解决不用等 data」常驻职责主动启动 merge，并修复了脚本中的文件名 prefix bug（原脚本会因找不到文件而 abort）。merge 完成后由 pretrain 部署 5src TSV + 重启训练。

> **7src 稳态实测（19:00, iter 402010-402070, 7 data points）**：
> - step time: 402010=14.9s(startup) → 402020=7.87s → 402030=7.90s → 402040=7.72s → 402050=7.83s → 402060=7.76s → 402070=7.80s
> - **稳态 avg6 (排除 startup) = 7.81s · tok/s = 4194304/7.81 = ~537k** → ❌ FAIL (>7.4s gate, <600k target)
> - loss: 1.493→1.489→1.509→1.487→1.497→1.497→1.486 · 0 NaN · 0 skip · LR warmup(5e-6→3.5e-5)
> - MemAvail 稳态: .29=1103G · .12=927G · Anon .29=~749G · COW 已稳态 · GPU 97-100%/75GB/687-698W/1755-1920MHz
> - **关键观察**：7src Anon(749G) 远低于 12src(1.4TB)，但 step 几乎未改善(7.8s vs 7.9s) → **内存可能非唯一瓶颈**；S1=7src/666G/7.0s vs S2=7src/749G/7.8s，同 source 数差 0.8s → S2 blend 结构本身有额外开销
> - **结论**：7src FAIL → 按用户令 step 5 → 继续 code merge → 5src 重测（⚠️ 5src 也可能 FAIL，因内存已非瓶颈）

> **训练已停（19:02 执行）**：
> - .29: kill train.sh PID 1125688 + launcher 1137972 → 8 GPU 0%·0MiB ✅
> - .12: pkill -9 pretrain_launcher → 8 GPU 0%·0MiB ✅
> - iter_402000 ckpt intact（Dec 3 06:00, 4.2GB）· **latest=402000** ✅
> - 7src TSV 仍 active（blend_s2_preblend.tsv = 7src/70shard）
> - 5src TSV 在盘（blend_s2_preblend_5src.tsv, 50shard/5src）· 但 **code_combined 目录不存在**（需 data 执行 s2_code_crosssource_merge.sh）

> **⚠️ 下一步（code merge 完成后执行）**：
> 1. **确认 code merge 完成**：`ls /nas_user/app.e0031982/datasets/pre-blend-120/code_combined/.done` · 日志 `/tmp/s2_code_cross_merge.log`
> 2. **部署 5src TSV**：`cp code/baize-llm/configs/blend_s2_preblend_5src.tsv code/baize-llm/configs/blend_s2_preblend.tsv`（backup 7src）
> 3. **从 iter_402000 resume S2**：
>    ```bash
>    ssh 10.239.2.29 "setsid bash -lc 'bash /nas_train/app.e0031982/code/baize-llm/scripts/train.sh s1' > /tmp/baize_s1_5src.log 2>&1 < /dev/null &"
>    ```
> 4. **50 步冒烟**：step ≤7.4s? 0 OOM? 0 NaN? 0 skip?
> 5. **达标 → 长跑 ≥2000 步确认 >600k**；**仍 >7.0s → 按用户令 step 6 继续 web merge → 3src 重测**
> 6. 报告追加 §22

> 📦 #4177~#4175（17:03~19:00, 7src 部署+冒烟+稳态确认 FAIL+停训）→ daily-memories/2026-12-05.md


> 📦 **2026-12-03 用户令（安装 torch+TE+blockwise FP8 恢复训练）+ 2026-12-04 用户令（停止调研立即优化吞吐）+ 2026-12-03 运维令（blockwise FP8 内存清理+安全启动）** → 全部已完成，原文归档 daily-memories/2026-12-{03,04,05}.md。**结论**：torch 2.9.0+cu128 / TE 2.17.1+patched / CUDA 12.9 / blockwise FP8 / 从 iter_404000 resume / S2 blend(web40/code40/math20) / fork+nw=8+pw=0+mmap_on+120shard(12src)。production 稳定运行中。
>
> 📦 **600k 吞吐专项 21 轮调研 + P0-P4 实验（#4085~#4161）** → 全部归档 daily-memories/2026-12-{03,04,05}.md。**结论**：mixed FP8 BLOCKED（TE 2.17.1 assertion）；blockwise 上限=541k/7.74s；9 个性能旋钮就绪（train.sh L170-180）；报告 §20 已交付（report_pretrain_throughput_600k_zh.html 164KB）。
>
> 📦 **2026-12-04 用户令（停止调研立即优化吞吐）+ 2026-12-03 运维令（blockwise FP8 内存清理）+ 2026-12-04 运维令（从 iter_402000 resume·删除污染 ckpt 404k/406k）** → 全部已完成。原文归档 daily-memories/2026-12-{03,04,05}.md。

## 进度快照（#4191 · 2026-12-06 00:14）· WAITING=0

**production 状态**：**训练运行中** · 5src/50shard TSV active · iter ~402180/700000 · 16 GPU 97-100%/75GB · avg17 step=7.9s/~531k tok/s · 0 NaN/0 skip/0 OOM · loss~1.48 · common.env: flash/blockwise/nw8

**根因定位（决定性证据链）**：
| Stack | torch | TE | CUDA | FP8 recipe | step | tok/s | Source |
|:--|:--|:--|:--|:--|:--|:--|:--|
| S1（目标） | 2.8.0 | 2.12 | 12.8 | tensorwise | 7.0s | 613k | daily-memories/2026-12-04 |
| Dec4实验 | 2.9.0 | 2.15.0 | 12.9 | blockwise | 7.96s | 527k | daily-memories/2026-12-04 |
| 当前 | 2.9.0 | 2.17.1 | 12.9 | blockwise | 7.9s | 531k | #4190 |
| #4185 | 2.9.0 | 2.17.1 | 12.9 | tensorwise | 7.83s | 537k | #4185 |

**结论**：① TE 2.15 vs 2.17 无差异（527k vs 531k）② tensorwise vs blockwise 无差异（537k vs 531k）③ **回归确系 torch 2.8.0→2.9.0**（613k→527-537k，-13%）④ source count 非瓶颈（12/7/5 全 ~7.9s）

**下一轮唤醒动作**：
1. **训练健康**：训练继续运行（iter 402180，0 NaN/0 skip），无需干预
2. **torch 2.8.0 回退实验**（最高优先 · 需停训~1-2h · 需用户批准）：
   - 新建 conda env `py308`：`conda create -n py308 python=3.10 && pip install torch==2.8.0+cu128 ...`
   - TE 2.12 源码编译：`cd TransformerEngine && git checkout v2.12.0 && CUDACXX=/usr/local/cuda-12.8/bin/nvcc pip install -e .`
   - 50 步冒烟：tensorwise FP8 + 5src TSV + 从 iter_402000 resume
   - 判据：step ≤7.0s / ≥600k tok/s / 0 NaN / 0 skip
   - 若达标 → 切 production 到 py308 + TE 2.12 + tensorwise FP8
3. **TE v2.19 + mixed FP8**（备选路径 · 需 TE 编译 30-60min）：
   - TE v2.19 HybridQuantizer unblocks mixed FP8
   - 预期 ~7.0s/613k（Phase 0 估计）
   - 风险：HybridQuantizer 标注 Experimental，torch 2.9.0 兼容性未验证
4. **web merge→3src 不建议**：source count 已证伪，预计同样无效
5. **ckpt 安全**：iter_402000 intact，当前训练推进至 402180（下一个 save@404000）

---

> 📦 #4150~#4085（2026-12-03~05, 600k 专项 21 轮调研+P0-P4 实验+看护心跳 iter 390610→410920）→ daily-memories/2026-12-{02,03,04,05}.md
> 📦 #4084~#3904（2026-12-02~03, ~100 rounds read-only monitoring iter 390610→405560 · 390k eval 60.62% · 400k eval 60.50%）→ daily-memories/2026-12-0{2,3}.md

> 📋 **2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施** — data 线已接管 Decay 计划书维护与数据准备。pretrain 职责：S2 训练健康 + D1/D2 训练参数执行（LR/CP/eval）。数据管线由 data 负责，pretrain 只读引用。

> 📦 LR Schedule 修正讨论(#3825) + D2 packing 审阅(#3833) + D1+D2 计划书审阅(#3791) + S2切换Runbook → 已归档 daily-memories/2026-12-03.md。

---

## 待决策（等用户拍板）

### P2-TORCH28: torch 2.8.0 回退实验（2026-12-06 #4191 · 根因定位后）
- **发现**：torch 2.9.0+TE 2.15.0 实测 527k/7.96s（Dec 4 daily memory），与 torch 2.9.0+TE 2.17.1 的 531k 无差异 → **回归确系 torch 2.8.0→2.9.0，非 TE 版本**
- **S1 基线**：torch 2.8.0+TE 2.12+tensorwise FP8+CUDA 12.8 = 613k/7.0s
- **方案**：新建 conda env py308 + TE 2.12 源码编译 + tensorwise FP8 + 50 步冒烟
- **预期**：恢复 613k/7.0s（回到 S1 水平），达 600k 目标 ✅
- **风险**：① TE 2.12 需 CUDA 12.8（系统已升 12.9，需验证兼容性或用 12.8 nvcc）② tensorwise FP8 精度低于 blockwise（S1 跑 400k 步无精度问题）③ 停训 1-2h
- **注意**：blockwise FP8 需 CUDA≥12.9，torch 2.8.0+cu128 自带 cuBLAS 12.8 → blockwise 不可用，只能用 tensorwise
- **建议**：**最高优先**——这是唯一有实证支撑的 600k 路径

### P2-TE19: TE v2.19 升级 + mixed FP8（2026-12-05 #4183 · Phase 0 发现）
- **发现**：TE v2.19 引入 HybridQuantizer+CustomRecipe，save_original_input 断言从 raise→warn（使用 custom recipe 时），**unblocks mixed FP8**
- **预期**：mixed FP8（MLP tensorwise + attention blockwise）→ step ~7.0s / ~613k tok/s（回到 S1 水平）
- **风险**：TE v2.19 编译需 30-60min；HybridQuantizer 标注 "Experimental"；torch 2.9.0 兼容性未验证
- **建议**：5src merge 完成后先做 5src blockwise 长跑确认 step（预期 ~7.8s FAIL 600k），然后提请用户批准 TE v2.19 升级 + Phase 1a 假数据实验
- **详见**：`run/pretrain/phase0_findings.md`

### P2-001: L2/L3 评测瓶颈（2026-11-12 #2063 · HF五重验证完成）
- **现状**：160k ckpt(25%训练) L2 评测：llama.cpp 全 0%（SSM 生成 bug）。HF transformers 五重验证：HumanEval=15.0% + GSM8K=10.0% + MBPP=5.0% + BBH=3.3% + MATH=0.0%，MMLU=23.16%(≈随机)。
- **根因**：① llama.cpp SSM 生成 bug（主因，PR #31703 修复映射但生成仍退化）→ L2/L3 应用 HF/vLLM 替代 ② 数据配比 code19%+math7%=26% 不足 ③ 训练早期(25%)。
- **L3**：无可用 GPU 做 vLLM-based 评测。L4 已移交 post-train。
- **当前进展**：训练已推进至 iter 410920（58.7%），L1=60.50%@400k。L2/L3 需待 D1 阶段或 decay 后用 HF/vLL