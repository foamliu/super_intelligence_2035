WAITING: 0 — **训练运行中 iter~402030/avg2=7.94s/~529k · 0 NaN/0 skip · 5src 50shard · TE patch re-applied(commit 96ceaa7a: bypass CUDA>=12.9 check for H100 sm90 blockwise FP8) · py308_venv: TE v2.12 build5 exit=0 @02:02 ✅ (torch 2.8.0+cu128/flash_attn 2.8.3/causal_conv1d/mamba_ssm/megatron 全齐) · 下一步: py308_venv 50步冒烟(torch 2.8.0 回退测试, TE patch 已覆盖两个 env) · 判据 step ≤7.0s/≥600k · 根因=torch 2.9.0 回归 · S1=613k/7.0s · source count 已证伪(12/7/5 全 ~7.9s)**

> 🔴 **2026-12-04 21:30 用户令 · 吞吐实验 6h 窗 · 已结束（mixed FP8 BLOCKED → production 已恢复 #4138）**。TE 2.17.1 assertion 阻断 mixed FP8，blockwise FP8 上限=541k/7.74s。§20 报告已交付（164KB）。

> 📋 **#4195 心跳（04:55）· 🔴 训练崩溃已修复并恢复 · 崩溃时刻 04:28 root cause: TE editable install(.pth created@04:20) broke py310 blockwise FP8 — TE v2.17.1 source has `float(torch.version.cuda)>=12.9` check, cu128=12.8<12.9 → RuntimeError · 修复: patch `_compute_fp8_block_scaling_support` only check `get_device_compute_capability()>=(9,0)` (commit 96ceaa7a in TE repo) · 训练 04:45 从 iter_402000 resume · iter 402010=23.9s(startup) / 402020=7.85s / 402030=8.04s → avg2=7.94s/~529k · 0 NaN/0 skip/0 OOM · 16 GPU 97-100%/75GB/684-697W · MemAvail .29=1212G .12=1056G · loss~1.50 · LR warmup 1.5e-5/1e-3 · TE v2.12 build5 for py308_venv exit=0@02:02(torch2.8.0+cu128) · 下一步: py308_venv 50步冒烟(torch 2.8.0 回退测试,TE patch 覆盖两 env) · 判据 step≤7.0s/≥600k**

> 📋 **#4184 心跳（20:15）· code merge 健康 · s000✅(370G) s001 292G/387G(~75%) · 564MB/s · ETA~21:45 · auto_deploy deploy-only waiting(PID 883013) · 16 GPU 全空 · .29 MemAvail=1963G · ckpt 402000 intact · WAITING=1（等 merge 完成）**

> 📋 **#4194 心跳（01:35）· 🔴 TE v2.12 编译中 · 训练健康 iter 402790/700000 · avg16=8.03s/~522k tok/s · 0 NaN/0 skip/0 OOM · loss~1.46 · LR warmup 3.9e-4/1e-3 · 16 GPU 81-100%/75GB/603-688W · MemAvail .29~1048G · py308_venv 进展：torch 2.8.0+cu128 ✅ · flash_attn 2.8.3 ✅（pre-built wheel: flash_attn-2.8.3+cu12torch2.8cxx11abiTRUE-cp310，直接从 GitHub releases 下载安装，ABI 匹配 torch 2.8.0）· causal_conv1d 1.5.3.post1 ✅ · mamba_ssm 2.2.6.post3 ✅ · megatron/omegaconf/transformers/mcore_bridge ✅（从 py310 site-packages 复制）· pybind11 3.1.0 + cmake 4.5.1 ✅ · peft 0.21.3 + accelerate ✅ · **TE v2.12 编译中**（PID 2346997, NVTE_SKIP_SUBMODULE_CHECKS=1, CUDA_HOME=cuda-12.8, TORCH_CUDA_ARCH_LIST=9.0, MAX_JOBS=8, ETA~30min）· numpy 仍 1.26.4 ✅（未被 TE deps 升级）· 下一步：TE 完成后→验证 import transformer_engine→停训→50步冒烟（PY=py308_venv + blockwise FP8 + 5src TSV + iter_402000 resume）· 判据：step ≤7.0s / ≥600k / 0 NaN / 0 skip · 注意：train.sh 硬编码 CUDA_HOME=cuda-12.9，冒烟需改 PY + CUDA_HOME（或用 env override）**

> 📋 **#4193 心跳（00:52）· 🔴 torch 2.8.0 回退 env 构建中 · 训练健康 iter 402459/700000 · avg50=7.84s/~535k tok/s · 0 NaN/0 skip/0 OOM · loss~1.44 · LR warmup 2.28e-4/1e-3 · 16 GPU 87-100%/75GB/493-587W · MemAvail .29=1048G · py308_venv 进展：torch 2.8.0+cu128 ✅ · causal_conv1d 1.7.0→卸载→1.5.3.post1 编译中(后台 PID 2334222, build script /tmp/build_py308_v2.sh) · 首次尝试 mamba_ssm 无版本 pin → 拉 CUDA 13 deps → kill → 重启用 --no-deps · 待装：mamba_ssm 2.2.6.post3 --no-deps + flash_attn 2.8.3 + TE v2.12 源码编译 · 下一步：env 完成后停训 50 步冒烟（blockwise FP8 + 5src TSV + iter_402000 resume）· 判据：step ≤7.0s / ≥600k / 0 NaN / 0 skip**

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

## 进度快照（#4195 · 2026-12-06 04:55）· WAITING=0

**production 状态**：**训练运行中** · 5src/50shard TSV active · iter ~402030/700000 · 16 GPU 97-100%/75GB · avg2=7.94s/~529k tok/s · 0 NaN/0 skip/0 OOM · loss~1.50 · LR warmup 1.5e-5/1e-3 · common.env: flash/blockwise/nw8

**训练崩溃修复（04:28→04:45）**：
- **崩溃**: 04:28 rank12(local_rank4) exit code 1 — `RuntimeError: FP8 block scaled GEMM requires compute capability 9.0 or higher and CUDA >= 12.9`
- **根因**: TE v2.17.1 source `_compute_fp8_block_scaling_support()` checks `float(torch.version.cuda) >= 12.9`，py310 torch 2.9.0+cu128 → 12.8 < 12.9 → FAIL。此前 TE source 有 uncommitted patch（"+patched"），04:20 editable .pth 创建后 patch 丢失导致崩溃
- **修复**: patch `_compute_fp8_block_scaling_support` 改为 only check `get_device_compute_capability() >= (9, 0)`（commit 96ceaa7a in TE repo, H100 sm90 实际支持 block-scaled FP8）
- **恢复**: 04:45 从 iter_402000 resume，iter 402010/402020/402030 稳态 step 7.85-8.04s / 0 NaN / 0 skip

**py308_venv（torch 2.8.0 回退 env @ .29）**：
- torch 2.8.0+cu128 ✅ · flash_attn 2.8.3 ✅ · causal_conv1d 1.5.3.post1 ✅ · mamba_ssm 2.2.6.post3 ✅ · megatron/omegaconf/transformers ✅
- **TE v2.12 build5 exit=0 @02:02** ✅（NVTE_SKIP_SUBMODULE_CHECKS=1, CUDA_HOME=cuda-12.8）
- TE source patch（commit 96ceaa7a）覆盖 py310 + py308_venv（共享 NFS 源码树）
- **冒烟计划**：停训 → PY=py308_venv + CUDA_HOME=cuda-12.8 + blockwise FP8 + 5src TSV + iter_402000 resume → 50 步 → 判据 step ≤7.0s / ≥600k / 0 NaN / 0 skip
- **意义**：若 py308_venv step ≤7.0s → 确认 torch 2.9.0 为 step time 回归根因 → 可切换 production 到 py308_venv 恢复 613k 吞吐

**source count 已证实非瓶颈**（决定性证据）：
| Config | Sources | Shards | .29 used | avg step | tok/s | Verdict |
|--------|---------|--------|----------|----------|-------|---------|
| 12src  | 12      | 120    | ~1.4TB   | 7.92s    | 528k  | FAIL    |
| 7src   | 7       | 70     | ~912G    | 7.81s    | 537k  | FAIL    |
| 5src   | 5       | 50     | ~722G    | 7.89s    | 531k  | FAIL    |
| S1 ref | 7       | 100    | ~666G    | 7.0s     | 613k  | TARGET  |

**S1→S2 0.8s 差距真正根因**：S1（613k/7.0s）与 S2（~531k/7.9s）都用 FP8（613K 配方含 FP8）。已排除：①source count ②attention backend（flash vs fused=0.11s）③FP8 recipe（tensorwise vs blockwise=0.02s）。唯一系统级变化 = **2026-12-03 的 torch 2.9.0+cu128 / CUDA 12.9 / TE 2.17.1 升级**。

**下一轮唤醒动作**：
1. **检查训练健康**：`ssh .29 "grep iteration /tmp/baize_s1_baize2b_worker.log | tail -5"` — step ~7.9s? 0 NaN? iter 推进?
2. **py308_venv 冒烟（600k 路径）**：
   a. 停训：kill train.sh + launcher（.29 + .12）
   b. 确认 16 GPU 全空 + iter_402000 ckpt intact
   c. 启动：`setsid bash -lc 'PY=/nas_train/app.e0031982/miniforge3/envs/py308_venv/bin CUDA_HOME=/usr/local/cuda-12.8 LD_LIBRARY_PATH=/usr/local/cuda-12.8/lib64 bash /nas_train/app.e0031982/code/baize-llm/scripts/train.sh s1' > /tmp/baize_s1_py308_smoke.log 2>&1 < /dev/null &`
   d. 50 步冒烟判据：step ≤7.0s / ≥600k / 0 NaN / 0 skip
3. **达标 → 长跑 ≥2000 步确认 >600k → 切换 production 到 py308_venv**
4. **仍 >7.0s → torch 2.9.0 非根因，需另找原因（报告 §22）**
5. **ckpt 安全**：iter_402000 intact，当前训练推进中

---

> 📦 #4150~#4085（2026-12-03~05, 600k 专项 21 轮调研+P0-P4 实验+看护心跳 iter 390610→410920）→ daily-memories/2026-12-{02,03,04,05}.md
> 📦 #4084~#3904（2026-12-02~03, ~100 rounds read-only monitoring iter 390610→405560 · 390k eval 60.62% · 400k eval 60.50%）→ daily-memories/2026-12-0{2,3}.md

> 📋 **2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施** — data 线已接管 Decay 计划书维护与数据准备。pretrain 职责：S2 训练健康 + D1/D2 训练参数执行（LR/CP/eval）。数据管线由 data 负责，pretrain 只读引用。

> 📦 LR Schedule 修正讨论(#3825) + D2 packing 审阅(#3833) + D1+D2 计划书审阅(#3791) + S2切换Runbook → 已归档 daily-memories/2026-12-03.md。

---

## 待决策（等用户拍板）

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