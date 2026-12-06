WAITING: 0 — **训练健康长跑中 iter~405570/700000 · avg=7.78s/~539k · 0 NaN/0 skip · py310+torch2.8.0+cu129+TE2.17.1+blockwise FP8+flash+DPA=0 · 5src 50shard · .12=rank0 .29=rank1 · 16 GPU(.12 83-100%/.29 98-100%)/75GB · ckpt 404000 已落盘 · 下次 ckpt=406000(ETA~18:52,~430步) · 下次 L1 eval=410000(ETA~03:28 Dec7) · S1/S2 重叠实测已交付(overlap/S2=52.2%) · MEMORY 已归档(#4234~#4223→daily)**

> 📋 **#4259 心跳（17:57）· ✅ 训练健康长跑中 · iter 405570/700000(启动10:05,已跑7h51m,~3570步) · avg=7.78s/~539k tok/s · 0 NaN/0 skip/0 OOM · loss~1.475 · grad norm 0.085 · 16 GPU(.12 8卡 83-100%/75GB + .29 8卡 98-100%/75GB) · py310+torch2.8.0+cu129/12.9(两机确认 ✅)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(already up to date) ②验证训练健康: train.sh PID3412460; torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log iter 405570 elapsed=8000ms loss=1.4625 0NaN/0skip; master log Step Time 活跃(avg12=7.78s, ~906-950TFLOP/s/GPU) ③验证两机GPU: .12 8卡83-100%/75GB, .29 8卡98-100%/75GB ④latest ckpt=iter_0404000(Dec6 14:30), next save=406000(ETA~18:52,~430步) ⑤用户令全闭合: #1✅ #2✅ #3✅ #4✅ #5 BLOCKED #6✅ · S1/S2重叠实测已交付(#4221 overlap/S2=52.2%) · **下轮**: 训练长跑推进 · 监控 406000 ckpt 落盘 · L1 eval=410000(ETA~03:28 Dec7) · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4258 心跳（17:54）· ✅ 训练健康长跑中 · iter 405550/700000(启动10:05,已跑7h49m,~3550步) · avg10=7.75s/~541k tok/s · 0 NaN/0 skip/0 OOM · loss~1.475 · grad norm 0.081 · 16 GPU(.12 8卡 97-100%/75GB + .29 8卡 97-100%/75GB) · py310+torch2.8.0+cu129/12.9(两机确认 ✅)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(fast-forward, vision MEMORY更新) ②验证训练健康: train.sh PID3412460; torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log iter 405550 elapsed=7895ms loss=1.4753 0NaN/0skip; master log Step Time 活跃(avg10=7.75s, ~918-950TFLOP/s/GPU) ③验证两机GPU: .12 8卡97-100%/75GB, .29 8卡97-100%/75GB ④验证torch: .12 2.8.0+cu129/12.9 ✅ ⑤latest ckpt=iter_0404000(Dec6 14:30), next save=406000(ETA~18:51,~450步) ⑥用户令全闭合: #1✅ #2✅ #3✅ #4✅ #5 BLOCKED #6✅ · S1/S2重叠实测已交付(#4221 overlap/S2=52.2%) · **下轮**: 训练长跑推进 · 监控 406000 ckpt 落盘 · L1 eval=410000 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4255 心跳（17:39）· ✅ 训练健康长跑中 · iter 405440/700000 · avg10=7.89s/~531k · 0 NaN/0 skip · loss~1.472 · 16 GPU(.12 75-100% + .29 98-100%)/75GB · ckpt 404000 · next=406000(ETA~18:53) · 用户令全闭合 · S1/S2重叠已交付 · **下轮**: 长跑推进·监控406000·L1 eval=410000

> 📦 **#4251~#4235（2026-12-06 15:58~17:15, 10 轮监控心跳 iter 404670→405260）** → 已归档 daily-memories/2026-12-06.md。**结论**：训练健康稳定 avg10≈7.85-8.00s/~525-535k, 0 NaN/0 skip, 16 GPU 64-100%, 拓扑 .12=rank0/.29=rank1 ✅, 冻结配置全合规 ✅, ckpt=404000 已落盘。

> 📦 **#4234~#4223（2026-12-06 15:09~15:55, 12 轮监控心跳 iter 404300→404650）** → 已归档 daily-memories/2026-12-06.md。**结论**：训练健康稳定 avg10≈7.85-8.0s/~525-535k, 0 NaN/0 skip, 16 GPU 78-100%, 拓扑 .12=rank0/.29=rank1 ✅, 冻结配置全合规 ✅。


> 📋 **#4222 心跳（15:05）· ✅ 训练健康长跑中 · iter 404270/700000(启动10:05,已跑5h,~2270步) · avg10=7.89s/~532k tok/s · 0 NaN/0 skip/0 OOM · loss~1.488 · LR=1e-3(warmup完成) · grad norm 0.08-0.22(偶发spike,无影响) · 16 GPU 97-100%(.12 8卡 96-100%/75GB + .29 8卡 97-100%/75GB)/~690-700W · py310+torch2.8.0+cu129(两机确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(stashed changes, non-pretrain files) ②验证训练健康: .12 torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log iter 404270 elapsed=7879ms loss=1.4885 0NaN/0skip; master log Step Time 活跃(avg10=7.89s, ~910-958TFLOP/s/GPU) ③验证两机GPU: .12 8卡96-100%/75GB, .29 8卡97-100%/75GB ④验证torch: .12 2.8.0+cu129/12.9 ✅ ⑤latest ckpt=iter_0404000(已落盘), next save=406000(ETA~18:50, ~1730步) ⑥用户令全闭合: #1✅ #2✅ #3✅ #4✅ #5 BLOCKED #6✅ · S1/S2重叠实测已交付(#4221) · **下轮**: 训练长跑推进 · 监控 406000 ckpt 落盘 · L1 eval=410000 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4221 心跳（14:35）· ✅ S1/S2 重叠实测完成 · 训练健康 iter~404000+ · **S1/S2 重叠实测**: overlap/S2_consumed=**52.2%**(7,210,094/13,824,000) overlap/S1_consumed=8.0% · 逐源: en_v1_4(web)=100%(SAME_SHARD+shuffle已验证) ufw_l1_en_hq(web)=48.9%(DIFFERENT_SHARD) ufw_zh(web)=100%(SAME_SHARD) code_combined(code)=27.2%(MERGED,shared=53.6%×S1_consumed=50.7%) math_combined(math)=14.1%(MERGED,shared=33.2%×S1_consumed=42.4%) · 按类别: web=96.2% code=27.2% math=14.1% · **shuffle_index 验证**: 加载 en_v1_4_pb_s000 缓存 .npy, S1(211fbab2,num_samples=7316402) vs S2(b6928f3b,num_samples=3939600), shuffle_index 8,304,861/8,304,861=100%一致, document_index 156,559,916/156,559,916=100%一致 → 相同 seed=1234+num_epochs=1→identical shuffle→S2 reads⊂S1 reads · **交付**: `reports/report_s1s2_overlap_measured_zh.html` + `reports/s1s2_overlap_measured.json` + `pretrain/measure_s1s2_overlap.py` · **结论**: 52.2% 重叠中 web 占绝大多数(96.2%), code/math 重叠低(27.2%/14.1%), 47.8% 为新数据, 建议继续训练无需补偿/重跑 · vs data 线 53.7% 估算: 差异因 data 按 12src 估算 vs 本报告按实际 5src blend+实际消费量计算 · 训练健康: 16 GPU 100%/.12 8卡 55-100%+.29 8卡 100%/75GB · ckpt 404000 已落盘 · **下轮**: 训练长跑推进 · 监控 406000 ckpt · L1 eval=410000**

> 📋 **#4220 心跳（12:37）· ✅ 训练健康长跑中 · iter 403140/700000(启动10:05,已跑152min,~1140步) · avg10=7.75s/~541k tok/s · 0 NaN/0 skip/0 OOM · loss~1.466 · LR warmup 5.7e-4/1e-3 · grad norm 0.065-0.070 · 16 GPU 100%(.12 8卡 86-100% + .29 8卡 100%)/~75GB · py310+torch2.8.0+cu129(两机确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(already up to date) ②验证训练健康: .12 torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log iter 403140 elapsed=7709ms loss=1.4658 0NaN/0skip; master log Step Time 活跃(最后10步 avg10=7.75s, ~888-955TFLOP/s/GPU) ③验证两机GPU: .12 8卡86-100%/75GB, .29 8卡100%/75GB ④验证torch: 两机均 2.8.0+cu129/12.9 ✅ ⑤latest ckpt=iter_0402000, next save=404000(ETA~14:30, ~860步) ⑥用户令6条全闭合: #1✅ #2✅(#4204 flash A/B噪声级) #3✅ #4✅ #5 BLOCKED(TE2.19从未测过) #6✅(packing填充率100%) · **下轮**: 训练长跑推进 · 监控 404000 ckpt 落盘 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4219 心跳（12:30）· ✅ 训练健康长跑中 · iter 403080/700000(启动10:05,已跑145min,~1080步) · avg10=7.80s/~538k tok/s · 0 NaN/0 skip/0 OOM · loss~1.460 · LR warmup 5.4e-4/1e-3 · grad norm 0.067 · 16 GPU 100%(.12 8卡 100% + .29 8卡 100%)/~75GB · py310+torch2.8.0+cu129(两机确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(already up to date) ②验证训练健康: .12 torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log iter 403080 elapsed=7609ms loss=1.4595 0NaN/0skip; master log Step Time 活跃(108 entries, 最后10步 avg10=7.80s, ~920-955TFLOP/s/GPU) ③验证两机GPU: .12 8卡100%/75GB, .29 8卡100%/75GB ④验证torch: 两机均 2.8.0+cu129/12.9 ✅ ⑤latest ckpt=iter_0402000, next save=404000(ETA~14:30, ~920步) ⑥grad norm spike at 402960(0.459) 一过性, 后续恢复0.067, 训练未受影响 · **下轮**: 训练长跑推进 · 监控 404000 ckpt 落盘 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4218 心跳（12:16）· ✅ 训练健康长跑中 · iter 402970/700000(启动10:05,已跑131min,~970步) · avg10=7.85s/~534k tok/s · 0 NaN/0 skip/0 OOM · loss~1.464 · LR warmup 4.85e-4/1e-3 · grad norm 0.067(注: iter402960 单步 grad norm=0.459 一过性spike, 402970即恢复0.067, 0NaN/0skip 未受影响) · 16 GPU 97-100%(.12 8卡 97-100% + .29 8卡 97-100%)/~75GB · py310+torch2.8.0+cu129(两机确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(already up to date) ②验证训练健康: .12 torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log(on .12) iter 402970 elapsed=7655ms loss=1.464 0NaN/0skip; master log Step Time 活跃(96 entries, 最后10步 avg10=7.85s, ~922-955TFLOP/s/GPU) ③验证两机GPU: .12 8卡97-100%/75GB, .29 8卡97-100%/75GB ④验证torch: 两机均 2.8.0+cu129/12.9 ✅ ⑤latest ckpt=iter_0402000, next save=404000(ETA~14:30, ~1030步) ⑥grad norm spike at 402960(0.459) 一过性, 402970恢复0.067, 训练未受影响 · **下轮**: 训练长跑推进 · 监控 404000 ckpt 落盘 · #5 TE v2.19 BLOCKED 后续批次**

> 📦 **#4217~#4212（2026-12-06 11:26~12:10, 6 轮监控心跳 iter 402580→402920）** → 已归档 daily-memories/2026-12-06.md。**结论**：训练健康稳定 avg10≈7.72-7.77s/~540-543k, 0 NaN/0 skip, 16 GPU 97-100%, 拓扑 .12=rank0/.29=rank1 ✅, 冻结配置 md5 一致 ✅。

> 🔴 **2026-12-04 21:30 用户令 · 吞吐实验 6h 窗 · 已结束（mixed FP8 BLOCKED → production 已恢复 #4138）**。TE 2.17.1 assertion 阻断 mixed FP8，blockwise FP8 上限=541k/7.74s。§20 报告已交付（164KB）。

> 📦 **#4211~#4206（2026-12-06 10:18~11:19, 6 轮监控心跳 iter 402080→402530）** → 已归档 daily-memories/2026-12-06.md。**结论**：训练健康稳定 avg10≈7.72s/~544k, 0 NaN/0 skip, 16 GPU 97-100%, 拓扑 .12=rank0/.29=rank1 ✅, 冻结配置全合规 ✅。

> 📋 **#4205 心跳（10:18）· ✅ 用户令·拓扑变更完成(.29→.12 为 rank-0) · 训练健康 iter~402080/700000 · avg6=7.76s/~540k tok/s · 0 NaN/0 skip/0 OOM · 16 GPU 100%(.12 8卡 + .29 8卡) · py310+torch2.8.0+cu129+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①备份 train.sh/lib.sh/common.env → `backups_topology_20261206/` ②停训两机(iter~402030, GPU 全释放) ③改 common.env: 加 `WORKER_IP=10.239.2.29`(rank1=worker, via ssh) ④改 lib.sh: `gpus_free_remote`/`ssh_ok` 用 `WORKER_IP` 替代 `MASTER_IP` ⑤改 train.sh: rank0=local(.12,foreground) rank1=ssh(.29,background) · swap `node_rank` 0↔1 · swap `LOG_M`↔`LOG_W` · swap `MPID`→`WPID` ⑥修 verify_config.sh `getenv_key` 用 `source` 子shell 解析 `${KEY:-default}` 语法(原 grep+sed 无法解析 bash 展开) ⑦verify_config.sh: PASS(md5=f2277b1f9ad78cb052f0fa60dffb283e) ⑧从 .12 启动 `bash train.sh s1`(不再 ssh .29) ⑨50步冒烟: step times 26.17s(startup)/8.32s(warmup)/7.66/8.08/7.71/7.77/7.75/7.59 → avg6(steady)=7.76s/~540k · 0NaN/0skip · 16GPU 100% · topology 日志确认 `rank1 @ 10.239.2.29（后台 ssh）`+`rank0 @ whag0pgpuap12（前台）` · **拓扑变更 diff**: common.env +1行(WORKER_IP) · lib.sh 2处(MASTER_IP→WORKER_IP) · train.sh 多处(rank0↔rank1 swap, LOG_M↔LOG_W, MPID→WPID) · **冻结配置全合规**: #1 blockwise ✅ #2 FP8 ✅ #3 GBS256×seq16384 ✅ #4 torch2.8.0+cu129 ✅ #5 flash ✅ #6 CUDA12.9 ✅ #7 5src/40%code ✅ #8.1-8.9 全 ✅ · **下轮**: 训练长跑推进 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4204 心跳（09:42）· ✅ 用户令#2 flash vs fused 16卡 A/B 完成 · 训练恢复中 iter 402030/700000 · avg2=7.66s/~547k · 0 NaN/0 skip · py310+torch2.8.0+cu129+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard · **本轮动作**: ①收集 flash 基线(14样本/140步, avg=7699.7ms/7.70s/~545k, std=85.2ms) ②停训两机 ③创建 common.env.exp+fused（独立副本, 不动 production） ④从 402k resume fused, 跑 100 步(10样本, avg=7614.1ms/7.61s/~551k, std=72.6ms) ⑤停 fused ⑥验证 common.env md5=686cd08287fb22173e23a719d5776921==FROZEN.bak ✅ ⑦清理实验文件 ⑧从 402k resume flash, 402020=7688ms/402030=7638ms/0NaN ✅ · **A/B 结论**: flash vs fused diff=85.6ms(0.09s,1.1%) **噪声级**（<1 std, 确认#4187 8卡0.11s结论, flash 保留为冻结#5）· **证据**: `pretrain/flash_vs_fused_16gpu_ab_test.json` · **下轮**: 训练长跑推进 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4203 心跳（09:08）· ✅ torch cu129 升级完成 · 训练健康 iter 402100/700000 · avg9=7.72s/~543k tok/s · 0 NaN/0 skip/0 OOM · loss~1.488 · LR warmup 5e-5/1e-3 · py310+**torch2.8.0+cu129**+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①停训(.29+.12, iter 402080, GPU 全释放) ②pip install torch==2.8.0+cu129（.29 执行, NFS 共享⇒.12 同步生效; 同时升级 nvidia-cu129 系列 + triton 3.5→3.4） ③ABI 验证: flash_attn 2.8.3 ✅ / TE 2.17.1 ✅ / causal_conv1d 1.5.3 ✅ / triton 3.4.0 ✅ / mamba_ssm ⚠️(Python import 失败=transformers/huggingface-hub 版本冲突, 非 ABI 问题, 训练不受影响) ④verify_config.sh: torch 项 PASS(2.8.0+cu129/12.9), common.env md5==FROZEN.bak ✅ ⑤TE patch 确认在位(`_compute_fp8_block_scaling_support` 仅检查 CC>=9.0, cu129 下原检查也通过) ⑥从 iter_402000 resume, 09:08 出第 10 步(402100) ⑦冒烟: step times 402020=7.93s/30=7.72s/40=7.62s/50=7.68s/60=7.68s/70=7.75s/80=7.76s/90=7.62s/100=7.70s → avg9=7.72s/~543k · 0NaN/0skip · **冻结配置全合规**: #1 blockwise ✅ #2 FP8 ✅ #3 GBS256×seq16384 ✅ **#4 torch2.8.0+cu129 ✅** #5 flash ✅ **#6 CUDA12.9 ✅** #7 5src/40%code ✅ #8.1-8.9 全 ✅ · **下轮**: #2 flash vs fused 16卡≥50步大样本重测（需停训做 A/B）, 或继续长跑 blockwise 确认稳态**

> 📋 **#4202 心跳（08:27）· 🔴 用户令#1 完成：blockwise 恢复 + 冻结快照 + 402k resume · 训练健康 iter 402040/700000 · avg3=7.73s/~543k tok/s · 0 NaN/0 skip/0 OOM · loss~1.495 · LR warmup 2e-5/1e-3 · 16 GPU 100%/75GB/~690W · MemAvail .29=1243G .12=1063G · py310+torch2.8.0+cu128+TE2.17.1+**blockwise** FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①冻结快照 ②纠正 FP8_RECIPE tensorwise→blockwise ③停训+从 iter_402000 resume ④冒烟通过(avg3=7.73s/0NaN/0skip) ⑤TE blockwise patch 确认在位 · ⚠️ torch cu128 vs cu129 不一致（已由 #4203 解决） · **下轮**: 已由 #4203 执行 cu129 升级**

> 📋 **#4201 心跳（08:05）· 🔴 P0-1 packing 分析完成 · 训练健康 iter 402360/700000 · avg~7.5s/~559k · 0 NaN/0 skip · loss~1.47 · 16 GPU 100% · MemAvail .29~1219G .12~1038G · **P0-1 结论**: S1 vs S2 fill_rate 均=100.004%（Megatron 背靠背拼接+drop_last ⇒ 算法上必≈100%，与文档长度无关）⇒ 「S2 填充率低≥3-5%」判据未命中 ⇒ data-blend packing 非根因 · 报告 `reports/report_p0_1_packing_efficiency_zh.md` + `reports/p0_1_packing_data.json`**

> 📦 **#4200~#4196 + #4180 + 7src数据 + 2026-12-03~04 旧令块** → 已归档 daily-memories/2026-12-06.md。**结论**：600k BLOCKED（全部6旋钮穷尽, 根因=DATA BLEND）；P0-1 packing=100% 证伪 data-blend 主因；7src FAIL(7.81s/537k)；code merge 由 pretrain 主动启动(data loop 死锁)；torch 2.9→2.8+cu129 回退完成。

## 进度快照（#4259 · 2026-12-06 17:57）· WAITING=0

**production 状态**：**训练运行中** · py310 + **torch 2.8.0+cu129** + TE 2.17.1 + **blockwise** FP8 + FP8_WGRAD=1 + flash attn · 5src/50shard TSV active · iter ~405570/700000 · 16 GPU · avg≈7.78s/~539k tok/s · 0 NaN/0 skip/0 OOM

**拓扑**: .12=rank0(local,foreground) · .29=rank1(via ssh,background) · MASTER_ADDR=10.239.2.12 · 启动入口: 从 .12 `bash train.sh s1` · 备份: `baize-llm/scripts/backups_topology_20261206/` · verify_config.sh PASS(md5=f2277b1f9ad78cb052f0fa60dffb283e)

**冻结配置全合规**: #1 blockwise ✅ #2 FP8 ✅ #3 GBS256×seq16384 ✅ #4 torch2.8.0+cu129 ✅ #5 flash ✅ #6 CUDA12.9 ✅ #7 5src/40%code ✅ #8.1-8.9 全 ✅

**下一轮**: ① 检查训练健康(master/worker log + GPU) ② ckpt=406000(ETA~18:52,~430步) ③ L1 eval=410000(ETA~03:28 Dec7) ④ #5 TE v2.19 BLOCKED 后续批次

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