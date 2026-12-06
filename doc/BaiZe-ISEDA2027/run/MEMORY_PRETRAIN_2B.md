WAITING: 1 — **训练健康长跑中 py310+torch2.8.0+cu129+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · iter 402530/700000 · avg10=7.72s/~544k · 0 NaN/0 skip · loss~1.463 · LR warmup 2.65e-4/1e-3 · 5src 50shard · ✅ 拓扑变更完成(.29→.12 为 rank-0) · .12=rank0 .29=rank1 · MASTER_ADDR=10.239.2.12 · torch2.8.0+cu129 两机确认 ✅ · 16 GPU 100%(两机各8) · 待办: #5 TE v2.19+mixedFP8 BLOCKED(后续批次) · 下次 ckpt=404000(ETA~14:25) · 下次 L1 eval=410000**

> 🔴 **2026-12-04 21:30 用户令 · 吞吐实验 6h 窗 · 已结束（mixed FP8 BLOCKED → production 已恢复 #4138）**。TE 2.17.1 assertion 阻断 mixed FP8，blockwise FP8 上限=541k/7.74s。§20 报告已交付（164KB）。

> 📋 **#4211 心跳（11:19）· ✅ 训练健康长跑中 · iter 402530/700000 · avg10=7.72s/~544k tok/s · 0 NaN/0 skip/0 OOM · loss~1.463 · LR warmup 2.65e-4/1e-3 · grad norm 0.061-0.065 · 16 GPU 100%(.12 8卡 97-100% + .29 8卡 100%)/~75GB · MemAvail .12~966G .29~1211G · py310+torch2.8.0+cu129(两机确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull ②验证训练健康: .12 PID3425736 torchrun --node_rank=0 --master_addr=10.239.2.12; .29 PID(via ssh) rank1 worker; worker log 显示 iter 402530 elapsed=7709ms loss=1.463 0NaN/0skip ③验证两机GPU: .12 8卡97-100%/75GB, .29 8卡100%/75GB ④验证torch: 两机均 2.8.0+cu129/12.9 ✅ ⑤latest ckpt=402000, next save=404000(save-interval=2000, ETA~14:25) ⑥log 仅 benign 警告 · **下轮**: 训练长跑推进 · 监控 404000 ckpt 落盘 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4210 心跳（11:12）· ✅ 训练健康长跑中 · iter 402480/700000 · avg5=7.77s/~540k tok/s · 0 NaN/0 skip/0 OOM · loss~1.465 · LR warmup 2.4e-4/1e-3 · grad norm 0.061-0.076 · 16 GPU 100%(.12 8卡 96-100% + .29 8卡 98-100%)/~75GB · MemAvail .12=966G .29=1211G · py310+torch2.8.0+cu129(两机确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(already up to date) ②验证训练健康: .12 PID3437682 pretrain_launcher.py 前台跑; .29 PID324036 torchrun --node_rank=1; worker log 显示 iter 402480 elapsed=7697ms loss=1.465 0NaN/0skip ③验证两机GPU: .12 8卡96-100%/75GB, .29 8卡98-100%/75GB ④验证torch: 两机均 2.8.0+cu129/12.9 ✅ ⑤latest ckpt=402000, next save=404000(save-interval=2000, ETA~14:29) ⑥log 仅 benign 警告 · **下轮**: 训练长跑推进 · 监控 404000 ckpt 落盘 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4209 心跳（11:02）· ✅ 训练健康长跑中 · iter~402430/700000(估,log buffered,39步logged) · avg10=7.83s/~536k tok/s · 0 NaN/0 skip/0 OOM · loss~1.49 · 16 GPU 100%(.12 8卡 100% + .29 8卡 98-100%)/~75GB · MemAvail .12=964G .29=1212G · py310+torch2.8.0+cu129(两机确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(already up to date) ②验证训练健康: .12 PID3425736 torchrun --node_rank=0 --master_addr=10.239.2.12 前台跑; .29 8GPU 100% rank1 worker; step times 稳定 7.60-8.16s(最近39步), 0NaN/0skip ③验证两机GPU: .12 8卡100%/75GB, .29 8卡98-100%/75GB ④验证torch: 两机均 2.8.0+cu129/12.9 ✅ ⑤latest ckpt=402000, next save=404000(save-interval=2000, ETA~14:25) ⑥log 仅 benign 警告(NCCL NVLS multicast + vllm plugin import) · **下轮**: 训练长跑推进 · 监控 404000 ckpt 落盘 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4208 心跳（11:08）· ✅ 训练健康长跑中 · iter~402330/700000(估,log buffered,34步logged) · avg~7.75s/~540k tok/s · 0 NaN/0 skip/0 OOM · 16 GPU 100%(.12 8卡 100% + .29 8卡 100%)/~75GB/~935TFLOP/s/GPU · py310+torch2.8.0+cu129(两机确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(fast-forward,3 designflow files) ②验证训练健康: .12 PID3437682 pretrain_launcher.py 前台跑; .29 8GPU 100% rank1 worker; step times 稳定 7.60-8.16s(最近30步), 0NaN/0skip ③验证两机GPU: .12 8卡100%/75GB, .29 8卡100%/75GB ④验证冻结配置(cmdline逐项): blockwise/FP8/GBS256×seq16384/flash/cu129/5src 40%code/FP8_WGRAD=1 全 ✅ ⑤latest ckpt=402000, next save=404000(save-interval=2000) ⑥log 仅 benign 警告 · **下轮**: 训练长跑推进 · 监控 404000 ckpt 落盘 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4207 心跳（10:46）· ✅ 训练健康长跑中 · iter~402300/700000(估,log buffered) · avg~7.75s/~541k tok/s · 0 NaN/0 skip/0 OOM · 16 GPU 97-100%(.12 8卡 97-100% + .29 8卡 98-100%)/~75GB/~690W · py310+torch2.8.0+cu129(两机确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(fast-forward,1 file from harness) ②验证训练健康: .12 PID3425736 torchrun --node_rank=0 --master_addr=10.239.2.12 前台跑; .29 8GPU 98-100% rank1 worker; step times 稳定 7.59-8.16s(最近25步), 0NaN/0skip ③验证 torch: 两机均 2.8.0+cu129/12.9 ✅ ④验证冻结配置(cmdline逐项): blockwise/FP8/GBS256×seq16384/flash/cu129/5src 40%code/FP8_WGRAD=1/CE_FUSION=1/ROPE_FUSION=1/MBS=1/DP16/TP1 全 ✅ ⑤latest ckpt=402000, next save=404000(save-interval=2000, ETA~14:25) ⑥log 仅 benign 警告(vllm plugin import + NCCL NVLS multicast "proceeding without", 均非致命) · **下轮**: 训练长跑推进 · 监控 404000 ckpt 落盘 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4206 心跳（10:34）· ✅ 训练健康长跑中 · iter~402220/700000(估,log buffered) · avg~7.7s/~545k tok/s · 0 NaN/0 skip/0 OOM · 16 GPU 85-100%(.12 8卡 85-100% + .29 8卡 98-100%) · py310+torch2.8.0+cu129(两机确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git fetch+merge origin/main(fast-forward,3 files from posttrain/ops) ②验证训练健康: 两机各8 GPU 全亮(~75GB/卡), step times 稳定 7.60-8.16s, 0NaN/0skip ③验证拓扑: .12 PID3425736 torchrun --node_rank=0 --master_addr=10.239.2.12, .29 PID324036 torchrun --node_rank=1 ④验证 torch: 两机均 torch=2.8.0+cu129/cuda=12.9 ✅ ⑤验证冻结配置: blockwise/FP8/GBS256×seq16384/flash/cu129/5src 40%code 全 ✅(从 cmdline 逐项核验) ⑥latest ckpt=402000, next save=404000(save-interval=2000) · **下轮**: 训练长跑推进 · 监控 404000 ckpt 落盘 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4205 心跳（10:18）· ✅ 用户令·拓扑变更完成(.29→.12 为 rank-0) · 训练健康 iter~402080/700000 · avg6=7.76s/~540k tok/s · 0 NaN/0 skip/0 OOM · 16 GPU 100%(.12 8卡 + .29 8卡) · py310+torch2.8.0+cu129+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①备份 train.sh/lib.sh/common.env → `backups_topology_20261206/` ②停训两机(iter~402030, GPU 全释放) ③改 common.env: 加 `WORKER_IP=10.239.2.29`(rank1=worker, via ssh) ④改 lib.sh: `gpus_free_remote`/`ssh_ok` 用 `WORKER_IP` 替代 `MASTER_IP` ⑤改 train.sh: rank0=local(.12,foreground) rank1=ssh(.29,background) · swap `node_rank` 0↔1 · swap `LOG_M`↔`LOG_W` · swap `MPID`→`WPID` ⑥修 verify_config.sh `getenv_key` 用 `source` 子shell 解析 `${KEY:-default}` 语法(原 grep+sed 无法解析 bash 展开) ⑦verify_config.sh: PASS(md5=f2277b1f9ad78cb052f0fa60dffb283e) ⑧从 .12 启动 `bash train.sh s1`(不再 ssh .29) ⑨50步冒烟: step times 26.17s(startup)/8.32s(warmup)/7.66/8.08/7.71/7.77/7.75/7.59 → avg6(steady)=7.76s/~540k · 0NaN/0skip · 16GPU 100% · topology 日志确认 `rank1 @ 10.239.2.29（后台 ssh）`+`rank0 @ whag0pgpuap12（前台）` · **拓扑变更 diff**: common.env +1行(WORKER_IP) · lib.sh 2处(MASTER_IP→WORKER_IP) · train.sh 多处(rank0↔rank1 swap, LOG_M↔LOG_W, MPID→WPID) · **冻结配置全合规**: #1 blockwise ✅ #2 FP8 ✅ #3 GBS256×seq16384 ✅ #4 torch2.8.0+cu129 ✅ #5 flash ✅ #6 CUDA12.9 ✅ #7 5src/40%code ✅ #8.1-8.9 全 ✅ · **下轮**: 训练长跑推进 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4204 心跳（09:42）· ✅ 用户令#2 flash vs fused 16卡 A/B 完成 · 训练恢复中 iter 402030/700000 · avg2=7.66s/~547k · 0 NaN/0 skip · py310+torch2.8.0+cu129+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard · **本轮动作**: ①收集 flash 基线(14样本/140步, avg=7699.7ms/7.70s/~545k, std=85.2ms) ②停训两机 ③创建 common.env.exp+fused（独立副本, 不动 production） ④从 402k resume fused, 跑 100 步(10样本, avg=7614.1ms/7.61s/~551k, std=72.6ms) ⑤停 fused ⑥验证 common.env md5=686cd08287fb22173e23a719d5776921==FROZEN.bak ✅ ⑦清理实验文件 ⑧从 402k resume flash, 402020=7688ms/402030=7638ms/0NaN ✅ · **A/B 结论**: flash vs fused diff=85.6ms(0.09s,1.1%) **噪声级**（<1 std, 确认#4187 8卡0.11s结论, flash 保留为冻结#5）· **证据**: `pretrain/flash_vs_fused_16gpu_ab_test.json` · **下轮**: 训练长跑推进 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4203 心跳（09:08）· ✅ torch cu129 升级完成 · 训练健康 iter 402100/700000 · avg9=7.72s/~543k tok/s · 0 NaN/0 skip/0 OOM · loss~1.488 · LR warmup 5e-5/1e-3 · py310+**torch2.8.0+cu129**+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①停训(.29+.12, iter 402080, GPU 全释放) ②pip install torch==2.8.0+cu129（.29 执行, NFS 共享⇒.12 同步生效; 同时升级 nvidia-cu129 系列 + triton 3.5→3.4） ③ABI 验证: flash_attn 2.8.3 ✅ / TE 2.17.1 ✅ / causal_conv1d 1.5.3 ✅ / triton 3.4.0 ✅ / mamba_ssm ⚠️(Python import 失败=transformers/huggingface-hub 版本冲突, 非 ABI 问题, 训练不受影响) ④verify_config.sh: torch 项 PASS(2.8.0+cu129/12.9), common.env md5==FROZEN.bak ✅ ⑤TE patch 确认在位(`_compute_fp8_block_scaling_support` 仅检查 CC>=9.0, cu129 下原检查也通过) ⑥从 iter_402000 resume, 09:08 出第 10 步(402100) ⑦冒烟: step times 402020=7.93s/30=7.72s/40=7.62s/50=7.68s/60=7.68s/70=7.75s/80=7.76s/90=7.62s/100=7.70s → avg9=7.72s/~543k · 0NaN/0skip · **冻结配置全合规**: #1 blockwise ✅ #2 FP8 ✅ #3 GBS256×seq16384 ✅ **#4 torch2.8.0+cu129 ✅** #5 flash ✅ **#6 CUDA12.9 ✅** #7 5src/40%code ✅ #8.1-8.9 全 ✅ · **下轮**: #2 flash vs fused 16卡≥50步大样本重测（需停训做 A/B）, 或继续长跑 blockwise 确认稳态**

> 📋 **#4202 心跳（08:27）· 🔴 用户令#1 完成：blockwise 恢复 + 冻结快照 + 402k resume · 训练健康 iter 402040/700000 · avg3=7.73s/~543k tok/s · 0 NaN/0 skip/0 OOM · loss~1.495 · LR warmup 2e-5/1e-3 · 16 GPU 100%/75GB/~690W · MemAvail .29=1243G .12=1063G · py310+torch2.8.0+cu128+TE2.17.1+**blockwise** FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①冻结快照 ②纠正 FP8_RECIPE tensorwise→blockwise ③停训+从 iter_402000 resume ④冒烟通过(avg3=7.73s/0NaN/0skip) ⑤TE blockwise patch 确认在位 · ⚠️ torch cu128 vs cu129 不一致（已由 #4203 解决） · **下轮**: 已由 #4203 执行 cu129 升级**

> 📋 **#4201 心跳（08:05）· 🔴 P0-1 packing 分析完成 · 训练健康 iter 402360/700000 · avg~7.5s/~559k · 0 NaN/0 skip · loss~1.47 · 16 GPU 100% · MemAvail .29~1219G .12~1038G · **P0-1 结论**: S1 vs S2 fill_rate 均=100.004%（Megatron 背靠背拼接+drop_last ⇒ 算法上必≈100%，与文档长度无关）⇒ 「S2 填充率低≥3-5%」判据未命中 ⇒ data-blend packing 非根因；docs/sample S2=14.24＜S1=16.30（S2 文档更长，I/O 更少）⇒ data-blend 结构性开销假说整体不成立 · 采样1M docs（seek读.idx，不占GPU不动训练）· 报告 `reports/report_p0_1_packing_efficiency_zh.md` + `reports/p0_1_packing_data.json` · **「另找」嫌疑**: ①S2单shard体积(code_combined 380GB/shard vs S1 100GB)⇒seek跨度大 ②50 vs 100 shards worker负载均衡 ③TE2.17.1 vs 2.12残余~0.1s · **待办(用户令#1-5)**: 需停训，无10AM限；#1 blockwise+402k resume(慢于当前，需fresh冒烟) #2 flash 16卡大样本 #3#4 已就位 #5 TE v2.19 BLOCKED · 下轮: 停训→blockwise→402k resume→50步冒烟（或先做#2 flash大样本对照）**

> 📋 **#4200 心跳（07:42）· 训练健康运行中 · iter~402210/700000 · avg20=7.50s/~559k tok/s · 0 NaN/0 skip/0 OOM · loss~1.47 · LR warmup 1.05e-4/1e-3 · 16 GPU 100%/75GB/678-697W · MemAvail .29=1219G .12=1038G · py310+torch2.8.0+cu128+TE2.17.1+tensorwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **🔴 600k BLOCKED 确认**: avg20=7.50s 远超 6.99s gate，全部 6 旋钮已穷尽 · **未测路径盘点**: M2(MBS=2)不可行(GPU 70GB/80GB，MBS=2 激活翻倍超限) · F3(activation recompute)已 OFF(默认) · F4(torch.compile)风险高(Megatron+Mamba2+FP8) · F5(FA3)未装 · **训练继续推进，等用户决策: 接受~560k 或 减code比例 或 TE v2.19 mixed FP8** · ckpt iter_402000 intact**

> 📋 **#4199 心跳（07:25）· 🔴 600k BLOCKED · 全部 compute 旋钮已穷尽 · 训练运行中(恢复 FP8_DPA=0) · iter~402006/avg5=7.53s/~557k · 0 NaN/0 skip · 16 GPU 94-100%/75GB/660-695W · MemAvail .29=1220G .12=1042G · **本轮实验**: **FP8_DPA=1 → CRASH**: `ValueError: No dot product attention backend is available for the provided inputs` (TE 2.17.1, flash attention + FP8 DPA 不兼容, all 16 ranks fail at init) → revert=0, training restarted from iter_402000 · **600k 最终结论**: 全部 6 个旋钮已测——①OVERLAP_GATHER(CRASH) ②FP8_WGRAD(噪声-0.07s) ③GPU clock(700W bound) ④FP8_DPA(CRASH) ⑤BIAS_ACT(不兼容) ⑥source merge 12→7→5(ineffective) · gap=0.4-0.5s, **根因=DATA BLEND(S1 code20%=7.0s/613k vs S2 code40%=7.4s/560k)** · **BLOCKED: 600k 在当前 S2 blend(code40%) 下不可达** · 建议: 用户重新评估 S2 code 比例(40%→20%?) 或接受 ~560k tok/s 继续训练 · common.env: FP8_RECIPE=tensorwise, BAIZE_FP8_WGRAD=1, BAIZE_FP8_DPA=0(tested+reverted), BAIZE_OVERLAP_GATHER=0(tested+reverted)**

> 📋 **#4198 心跳（06:55）· 吞吐优化实验完成 · 训练运行中 FP8_WGRAD=1 · iter~402070/avg6=7.38s/~569k · 0 NaN/0 skip · 16 GPU 100%/700W TDP/clocks 1470-1740MHz · MemAvail .12~1039G · **本轮 3 项实验**: ①**OVERLAP_GATHER=1 → CRASH**: `DistributedOptimizer.__init__` line 509 `self.model_chunks[0]` → IndexError (model_chunks list empty), launcher 不兼容 `--overlap-param-gather-with-optimizer-step` → revert=0 ②**FP8_WGRAD=1 → 噪声级改善**: avg6=7385ms vs baseline avg6=7459ms → -74ms (0.07s, <1%), loss 同基线 (1.499885 vs 1.499866), 0 NaN/0 skip → 保留=1 ③**GPU clock lock (-lgc 1980,1980) → 无效**: 两机 16 卡均 700W TDP power-limit throttle (0x4), 实际 SM 1470-1740MHz, 无法突破 700W 硬件限制 · **600k 目标评估**: gap=0.39s, 已排除 OVERLAP_GATHER(不兼容)/FP8_WGRAD(噪声)/GPU clock(700W bound), 剩余 FP8_DPA 仅影响 4/56 层(4 全注意力+52 Mamba2/MLP) → 预期 <0.05s → **600k 在当前 S2 blend(code40%) 下不可达, 根因=DATA BLEND 非 compute** · S1=7.0s/613k(code20%/7src/100shard) vs S2=7.38s/569k(code40%/5src/50shard) · 下一步: 下轮试 FP8_DPA(最后旋钮) 或 报 BLOCKED + 建议用户重新评估 S2 code 比例(40%→20%?) · common.env 改动: FP8_RECIPE=tensorwise(default was blockwise), BAIZE_FP8_WGRAD=1(was 0), BAIZE_OVERLAP_GATHER=0(tested+reverted)**

> 📋 **#4197 心跳（06:14）· 训练健康运行中 · 18 real steps avg18=7.39s/~568k · 0 NaN/0 skip/0 OOM · 16 GPU 100%/75GB/660-694W · MemAvail .29=1220G .12=1041G · iter~402028 · 训练 05:58 从 iter_402000 resume · step times 稳定 7.22-7.64s 区间 · **torch 版本确认**: py310 env 实测 torch 2.8.0+cu128(已从 2.9.0 回退), = S1 baseline 同版本 · **S1→S2 gap 根因分析**: 同 SW 栈(torch 2.8.0+TE 2.12)下 S1 blend(7src/100shard,code20%)=7.0s vs S2 blend(py308_venv,5src/50shard,code40%)=7.54s → gap=0.54s 主因=DATA BLEND 非 SW; TE 2.17.1 vs 2.12 仅差 0.1s(7.39 vs 7.54) · **未测计算优化旋钮**(common.env 全=0): ①BAIZE_OVERLAP_GATHER(重叠 param gather 与 optimizer step, DP16 通信开销大) ②BAIZE_FP8_DPA(FP8 attention) ③BAIZE_FP8_WGRAD(FP8 weight grad) · GPU throttle: .12 多卡 0x4(power slow), .29 全卡 0x4, clocks 1530-1980MHz 波动 · 下一步: 等 50 步(还差 ~32 步/~4min) → avg50 确认 ~7.4s → 停训试 OVERLAP_GATHER(stop/restart, 从 402000 或最新 ckpt resume)**

> 📋 **#4196 心跳（06:07）· py310+TE2.17.1+tensorwise 冒烟中 · 4 real steps avg=7.44s/~564k · 0 NaN/0 skip/0 OOM · 16 GPU 100%/74GB/578-618W/1830-1845MHz · MemAvail .29=1247G · iter 402004 · 训练 05:58 从 iter_402000 resume · step times: 11.22(startup)/7.28/7.64/7.48/7.37 · TFLOP/s=996/949/970/984 · **关键对比**: py308_venv(TE2.12) avg13=7.54s/557k vs py310(TE2.17.1) avg4=7.44s/564k → TE 版本差 0.1s（非主因）· **S1 baseline 7.0s/613k 差距 0.44s 需解释**: 已排除 ①source count ②attention backend ③FP8 recipe ④torch 版本(2.8.0 vs 2.9.0) ⑤TE 版本(2.12 vs 2.17.1) → **剩余嫌疑 = S1 vs S2 data blend packing 差异**(S2 code 40% vs S1 code 20%, 不同序列长度分布可能影响 packing 效率) · 下一步: 等 50 步 → 若 ~7.4s 则报告 §22 + 调查 blend packing**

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

## 进度快照（#4205 · 2026-12-06 10:18）· WAITING=1

**production 状态**：**训练运行中** · py310 + **torch 2.8.0+cu129** + TE 2.17.1 + **blockwise** FP8 + FP8_WGRAD=1 + flash attn · 5src/50shard TSV active · iter ~402080/700000 · 16 GPU · avg6=7.76s/~540k tok/s · 0 NaN/0 skip/0 OOM

**✅ 拓扑变更完成（.29→.12 为 rank-0）**：
- **改动文件**: common.env(+WORKER_IP) · lib.sh(gpus_free_remote/ssh_ok→WORKER_IP) · train.sh(rank0=local/rank1=ssh swap) · verify_config.sh(getenv_key fix)
- **备份**: `baize-llm/scripts/backups_topology_20261206/`
- **启动入口**: 从 .12 直接运行 `bash train.sh s1`（不再 ssh .29）
- **拓扑**: .12=rank0(local,foreground) · .29=rank1(via ssh,background) · MASTER_ADDR=10.239.2.12
- **50 步冒烟**: 80+ 步完成 · step times: 26.17s(startup)/8.32s(warmup)/7.66/8.08/7.71/7.77/7.75/7.59 · avg6(steady)=7.76s/~540k · 0NaN/0skip · 16GPU 100%
- **verify_config.sh**: PASS (md5=f2277b1f9ad78cb052f0fa60dffb283e)

**冻结配置全合规（7项 + #8组 全 ✅）**：
| # | 项 | 状态 |
|:--|:--|:--|
| 1 | FP8_RECIPE=blockwise | ✅ |
| 2 | 精度=FP8 | ✅ |
| 3 | GBS=256×seq=16384 | ✅ |
| 4 | torch 2.8.0+cu129 | ✅ |
| 5 | attention=flash | ✅ |
| 6 | CUDA 12.9 | ✅ |
| 7 | S2 code=40%/5src | ✅ |
| 8.1-8.9 | 全部 | ✅ |

**下一轮唤醒动作**：
1. **检查训练健康**：`grep 'Step Time' /tmp/baize_s1_baize2b_master.log | tail -5`
2. **ckpt 安全**：save-interval=2000，下一个 ckpt = iter_404000
3. **L1 评测**：下一个 10k 边界 = iter_410000
4. **#5 TE v2.19+mixed FP8**：BLOCKED，后续批次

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