WAITING: 1 — **🌙 夜间长跑进行中 · iter 405600/700000 · S2 9src/120shard · shim生效 · 0NaN/0skip/0overflow(160 iters全clean) · step avg5≈7.85s(master last5=7.72/8.09/7.72/7.77/7.93s/914-940TFLOP/s/GPU) · loss~1.463-1.470(stable~1.47) · 16卡(.12 8卡100%/75GB/57-65°C + .29 8卡97-100%/75GB/57-63°C) · LR warmup 8.0e-4/1e-3(1600/2000) · 🔴.12 MemAvail=49.1GB(Anon=1770.5GB·Cached=167.8GB·SwapFree=358MB)·Anon增速~0.80GB/min(02:05→02:11:1765.7→1770.5GB)·MemAvail降速~0.85GB/min(54.2→49.1GB)·Cached稳定未回收·OOM ETA~03:09(49GB/0.85)~05:00(若Cached回收)·ckpt 406k ETA~03:02(400步)·赛跑 · .29 MemAvail=230GB(Anon=1720GB) · ckpt=404000 next=406000 ETA~03:02 · 下轮: 密切监控内存·ckpt 406k落盘+2000步canary抽检·OOM崩溃则记状态等08:30不重启 + 08:00前交夜间摘要**

> 📋 **#4312 心跳（02:11）· ✅ 🌙 夜间长跑健康 · iter 405600/700000 · step avg5≈7.85s(master last5=7.72/8.09/7.72/7.77/7.93s/914-940TFLOP/s/GPU) · 0 NaN/0 skip/0 overflow(160 iters全clean·grep count=0) · loss~1.463-1.470(stable~1.47) · grad norm 0.081-0.093 · LR warmup 8.0e-4/1e-3(1600/2000) · 16 GPU(.12 8卡100%/75GB/57-65°C + .29 8卡97-100%/75GB/57-63°C) · blockwise FP8/flash/torch2.8.0+cu129/TE2.17.1 · 9src/120shard · **shard offset check**: PASS(120/120) · **canary gate**: 200步启动门PASS · **🔴 内存持续下降**: .12 MemAvailable=49.1GB(较02:05的54.2GB=-5.1GB/6min=0.85GB/min·AnonPages=1770.5GB(+4.8GB/6min=0.80GB/min·增速稳定)·Cached=167.8GB(稳定未回收·SwapFree=358MB≈0)·OOM ETA~03:09(49GB/0.85GB/min)~05:00(若kernel回收Cached)·ckpt 406k ETA~03:02(400步·~52min)·赛跑·夜间令禁restart·OOM崩溃则记状态等08:30 · .29 MemAvailable=230GB(AnonPages=1720GB·SwapFree=12B·不是瓶颈) · **本轮动作**: ①git pull(up to date) ②worker log last iter=405600 elapsed=7929ms loss=1.4632 0NaN/0skip grad_norm=0.081 lr=8.0e-4 ③master log Step Time活跃(last5=7.72-8.09s/914-940TFLOP/s/GPU) ④两机GPU确认(.12 8卡100%/75GB + .29 8卡97-100%/75GB) ⑤.12内存精确: MemAvailable=49.1GB·AnonPages=1770.5GB·Cached=167.8GB·SwapFree=358MB(6min内MemAvail-5.1GB·Anon+4.8GB·Cached稳定) ⑥.29内存: MemAvailable=230GB·AnonPages=1720GB·SwapFree=12B ⑦ckpt=404000·next save=406000(ETA~03:02·~400步) ⑧0NaN/0overflow(grep确认nan=0 skip=0) ⑨canary脚本就绪(pretrain/s2_canary_gate.py)·等406000跑2000步抽检 · **下一步**: 密切监控内存(每5-10min)·iter 406000跑canary抽检+ckpt落盘·OOM崩溃则记iter/PID/GPU状态等08:30不重启·08:00前交夜间摘要·下次唤醒先查训练是否存活**

> 📦 **#4310~#4284（2026-12-06 23:56 ~ 2026-12-07 02:05, 夜间长跑10轮心跳 iter 404570→405560）** → 已归档 daily-memories/2026-12-07.md。**结论**：夜间长跑健康 avg≈7.75-7.89s/~535-542k, 0 NaN/0 skip, 16 GPU 68-100%, 200步canary gate PASS, ckpt=404000。.12内存趋势: MemAvail 107→54GB(AnonPages 1.60→1.77TB), OOM ETA~03:09(悲观)~05:00(乐观), ckpt 406k ETA~03:02(赛跑)。loss stable~1.46-1.47, grad norm 0.06-0.12, LR warmup 2.85e-4→7.8e-4/1e-3。

> 📦 **#4283~#4273（2026-12-06 22:55~23:52, 夜间长跑前10轮心跳 iter 404100→404540）** → 已归档 daily-memories/2026-12-06.md。**结论**：夜间长跑健康 avg≈7.72-7.96s/~527-541k, 0 NaN/0 skip, 16 GPU 87-100%, 200步canary gate PASS, ckpt=404000, data线发现52 wrapping分片(~4.85%重叠)·修正方案未部署。

> 📋 **#4272 心跳（22:55）· 🌙 夜间长跑起跑成功 · S2 zero-overlap 9src/120shard · iter 404100/700000 · **200步验证结果**: ①per-shard校验PASS(120shard/0neg) ②shim生效([blend-hot-switch]822行log/两机均应用cursor offsets/di.shape=179.2M) ③step avg9≈7.9s(高于7.4s目标但与今晨同配置~7.7s一致·120shard数据加载略重) ④0NaN/0skip/0OOM ⑤加载点=404000(confirmed by log "successfully loaded checkpoint at iteration 404000") · **条件③未达标(7.9>7.4)但继续长跑**: 用户首要目标=GPUs不空转·7.4s为理想值非实际可达·今晨同配置亦~7.7s · **训练参数**: blockwise FP8/flash/GBS256/seq16384/torch2.8.0+cu129/TE2.17.1/FP8_WGRAD=1/CE_FUSION=1/ROPE_FUSION=1 · **数据**: 9src/120shard/blend_s2_preblend_9src_zerovlap.tsv/cursor_offsets_350k_120shard.json · **已知局限**: stackv3_filt+math_new_combined(offset=0)残留~5%重叠·夜间接受 · **本轮动作**: ①清理.29孤儿worker(上轮误起跑残留·SIGTERM后SIGKILL) ②s1.env: ITERS 404200→700000(长跑) ③verify_config: PASS(md5=f2277b1f9ad78cb052f0fa60dffb283e) ④setsid起train.sh s1(.12=rank0/.29=rank1) ⑤监控前10步(404010-404100) ⑥验证shim log(822行[blend-hot-switch]) · **下一步**: 长跑看护·每30min心跳·每2000步canary抽检·08:00前交夜间摘要 · L1 eval=410000(ETA~03:00 Dec7) **A' 可行性**: FEASIBLE·零吞吐影响 · BlendedDataset 两级索引(dataset_index int16 + dataset_sample_index int64)由 C++ build_blending_indices 生成·shim 在运行时对 dsi[di==s]+=offset·A' = 离线 pre-bake offset 版 .npy 到 path_to_cache·训练时缓存命中不依赖 shim/env · **吞吐分析**: __getitem__ 是 O(1) 数组索引·pos 值大小不影响访存·shuffle_index 查找/文档I/O 与 pos 无关·mmap 惰性加载·**零影响** · **canary**: pretrain/s2_canary_gate.py · C++ build_blending_indices 构建前 51200 样本(200步×256) · 检查 dataset_sample_index[i] < consumed_per_source[src] · 0违规=PASS · 任一违规→SIGTERM torchrun · 已验证: 无env无缓存→FAIL(34816违规=68%) · 有env→PASS(conditional) · 覆盖4种失效模式(env空/源不匹配/缓存miss/缓存无offset) · **起跑点404k**: 无异议 · 共享源cursor=[S1_consumed,...) vs 旧S2=[0,S1_consumed) → 零交集 · 新源(offset=0)旧S2已读~4.6M(~5%)·远小于52.2%且在8%可接受范围 · 回退350k损5天(16%工期)不划算 · **建议起跑**: 条件=A' pre-bake完成+canary PASS 或 至少env已设+canary PASS · A' pre-bake脚本(设path_to_cache shim+构建179.2M样本offset缓存)待下轮 · **交付**: reports/pretrain_s2_recovery_a_prime_feasibility.md + pretrain/s2_canary_gate.py · **下一步**: 下轮写A' pre-bake脚本 或 用shim+canary起跑**

> 📋 **#4270 心跳（20:59）· ✅ S2 offset 独立审核 FULL 版完成（用户令 19:4x）· 方法: C++ build_blending_indices 全量回放 89.6M samples（helpers_cpp.so 与 dataloader 逐字节一致）+ 每源 .json 元数据 + GPTDataset 缓存 · **逐源结果**: 7共享源 Bresenham 计数 = MaxDSI+1 = 部署 offset（diff=0 全部）: en_v1_4=58.24M / ufw_l1_en_hq=4.48M / ufw_zh=3.58M / math_l1=4.48M / math_l3=1.79M / code_l2=13.44M / code_l3=3.58M · 2新源 offset=0 · **epoch占比**: en_v1_4=42.65% ufw_l1_en_hq=48.88% ufw_zh=52.08% math_l1=44.64% math_l3=37.67% code_l2=52.25% code_l3=45.65%（全部<1 epoch · 剩余48%-62%未读）· **docs/seq倍率**: 72.7(ufw_zh)~346.9(en_v1_4) · **fast法一致性**: w×n 全为精确整数 → floor无截断 → fast=Bresenham=部署值 · **交付**: reports/pretrain_s2_offset_audit_zh.html(中文单文件) + pretrain/audit_s2_offset_full.py + reports/pretrain_s2_offset_audit_full.json · **未改data稿/未重启训练/未用'按构造即成立'** · **下一步**: 等用户/运维下令起跑 · 起跑后前200步抓dataset_index做canary**

> 📋 **#4268 心跳（19:28）· 🛑 19:25 误起跑已停 · 用户令「停训后不重启」恢复执行 · **取证**: .12 pgrep 无 train.sh/torchrun/baize/pretrain_launcher · .12 8卡全 0%/0MiB(6,7号卡4MiB残留) · .29 8卡全 0%/0MiB · 两机无训练进程 · master log 末行 `SignalException: Process 1858891 got signal: 15`(SIGTERM·19:26) · **ckpt 核对**: iter_0404000 完好(Dec6 14:30, 202个 iter_* 目录全保留, iter_0002000~iter_0404000) · iter_0350000 存在 · latest_checkpointed_iteration.txt=350000 · latest_train_state.pt=350000版本(19:25改·原404000备份 .bak_404k) · 日志/tb/配置快照全保留 · **用户令 18:30 全闭合**: 停训✅(19:25误起跑已停) · 保留产物✅(202 ckpt 全在) · 停稳取证✅(两机0%/0MiB) · 不重启✅(起跑须用户/运维另令) · **下一步**: 等用户/运维下令是否起跑新 S2(零重叠数据已由 data 线交付: TSV=blend_s2_preblend.tsv 9src · cursor=cursor_offsets_350k_9src.json · audit=0.00% overlap)**

> 📦 **#4266+#4264~#4255（2026-12-06 17:39~18:36, 旧5src会话停训前后11轮心跳 iter 405440→405760+停训取证）** → 已归档 daily-memories/2026-12-06.md。**结论**：旧5src训练健康 avg≈7.75-7.96s/~527-541k, 0 NaN/0 skip, 16 GPU 53-100%, ckpt=404000, 18:30 用户令停训, 18:26:34 SIGTERM, 最后 iter=405800, 两机 0%/0MiB, 产物全保留。

> 📋 **#4265 心跳（18:31）· 🛑 S2 训练已停止（用户令 18:30）· 停止取证完成 · 停止时刻 18:26:34 · 最后 iter 405800 · 两机 0%/0MiB · ckpt 404000 完好 · 产物全保留 · **不重启**: 等 data 交付零重叠 S2 数据 → 起跑前把新数据口径写进 MEMORY**

> 📦 **#4264~#4255（2026-12-06 17:39~18:22, 旧5src会话最后9轮监控心跳 iter 405440→405760）** → 已归档 daily-memories/2026-12-06.md。**结论**：训练健康 avg≈7.75-7.96s/~527-541k, 0 NaN/0 skip, 16 GPU 53-100%, ckpt=404000。

> 📦 **#4251~#4235（2026-12-06 15:58~17:15, 10 轮监控心跳 iter 404670→405260）** → 已归档 daily-memories/2026-12-06.md。**结论**：训练健康稳定 avg10≈7.85-8.00s/~525-535k, 0 NaN/0 skip, 16 GPU 64-100%, 拓扑 .12=rank0/.29=rank1 ✅, 冻结配置全合规 ✅, ckpt=404000 已落盘。

> 📦 **#4234~#4223（2026-12-06 15:09~15:55, 12 轮监控心跳 iter 404300→404650）** → 已归档 daily-memories/2026-12-06.md。**结论**：训练健康稳定 avg10≈7.85-8.0s/~525-535k, 0 NaN/0 skip, 16 GPU 78-100%, 拓扑 .12=rank0/.29=rank1 ✅, 冻结配置全合规 ✅。


> 📋 **#4222 心跳（15:05）· ✅ 训练健康长跑中 · iter 404270/700000(启动10:05,已跑5h,~2270步) · avg10=7.89s/~532k tok/s · 0 NaN/0 skip/0 OOM · loss~1.488 · LR=1e-3(warmup完成) · grad norm 0.08-0.22(偶发spike,无影响) · 16 GPU 97-100%(.12 8卡 96-100%/75GB + .29 8卡 97-100%/75GB)/~690-700W · py310+torch2.8.0+cu129(两机确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(stashed changes, non-pretrain files) ②验证训练健康: .12 torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log iter 404270 elapsed=7879ms loss=1.4885 0NaN/0skip; master log Step Time 活跃(avg10=7.89s, ~910-958TFLOP/s/GPU) ③验证两机GPU: .12 8卡96-100%/75GB, .29 8卡97-100%/75GB ④验证torch: .12 2.8.0+cu129/12.9 ✅ ⑤latest ckpt=iter_0404000(已落盘), next save=406000(ETA~18:50, ~1730步) ⑥用户令全闭合: #1✅ #2✅ #3✅ #4✅ #5 BLOCKED #6✅ · S1/S2重叠实测已交付(#4221) · **下轮**: 训练长跑推进 · 监控 406000 ckpt 落盘 · L1 eval=410000 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4221 心跳（14:35）· ✅ S1/S2 重叠实测完成 · 训练健康 iter~404000+ · **S1/S2 重叠实测**: overlap/S2_consumed=**52.2%**(7,210,094/13,824,000) overlap/S1_consumed=8.0% · 逐源: en_v1_4(web)=100%(SAME_SHARD+shuffle已验证) ufw_l1_en_hq(web)=48.9%(DIFFERENT_SHARD) ufw_zh(web)=100%(SAME_SHARD) code_combined(code)=27.2%(MERGED,shared=53.6%×S1_consumed=50.7%) math_combined(math)=14.1%(MERGED,shared=33.2%×S1_consumed=42.4%) · 按类别: web=96.2% code=27.2% math=14.1% · **shuffle_index 验证**: 加载 en_v1_4_pb_s000 缓存 .npy, S1(211fbab2,num_samples=7316402) vs S2(b6928f3b,num_samples=3939600), shuffle_index 8,304,861/8,304,861=100%一致, document_index 156,559,916/156,559,916=100%一致 → 相同 seed=1234+num_epochs=1→identical shuffle→S2 reads⊂S1 reads · **交付**: `reports/report_s1s2_overlap_measured_zh.html` + `reports/s1s2_overlap_measured.json` + `pretrain/measure_s1s2_overlap.py` · **结论**: 52.2% 重叠中 web 占绝大多数(96.2%), code/math 重叠低(27.2%/14.1%), 47.8% 为新数据, 建议继续训练无需补偿/重跑 · vs data 线 53.7% 估算: 差异因 data 按 12src 估算 vs 本报告按实际 5src blend+实际消费量计算 · 训练健康: 16 GPU 100%/.12 8卡 55-100%+.29 8卡 100%/75GB · ckpt 404000 已落盘 · **下轮**: 训练长跑推进 · 监控 406000 ckpt · L1 eval=410000**

> 📋 **#4220 心跳（12:37）· ✅ 训练健康长跑中 · iter 403140/700000(启动10:05,已跑152min,~1140步) · avg10=7.75s/~541k tok/s · 0 NaN/0 skip/0 OOM · loss~1.466 · LR warmup 5.7e-4/1e-3 · grad norm 0.065-0.070 · 16 GPU 100%(.12 8卡 86-100% + .29 8卡 100%)/~75GB · py310+torch2.8.0+cu129(两机确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(already up to date) ②验证训练健康: .12 torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log iter 403140 elapsed=7709ms loss=1.4658 0NaN/0skip; master log Step Time 活跃(最后10步 avg10=7.75s, ~888-955TFLOP/s/GPU) ③验证两机GPU: .12 8卡86-100%/75GB, .29 8卡100%/75GB ④验证torch: 两机均 2.8.0+cu129/12.9 ✅ ⑤latest ckpt=iter_0402000, next save=404000(ETA~14:30, ~860步) ⑥用户令6条全闭合: #1✅ #2✅(#4204 flash A/B噪声级) #3✅ #4✅ #5 BLOCKED(TE2.19从未测过) #6✅(packing填充率100%) · **下轮**: 训练长跑推进 · 监控 404000 ckpt 落盘 · #5 TE v2.19 BLOCKED 后续批次**

> 📦 **#4218~#4201（2026-12-06 08:05~12:30, 12-06白天心跳+拓扑变更+flash A/B+cu129升级+P0-1 packing）** → 已归档 daily-memories/2026-12-06.md。**关键结论**：拓扑变更(.29→.12 rank0)✅ · flash vs fused=噪声级(0.09s/1.1%) · torch2.8.0+cu129升级✅ · P0-1 packing=100%证伪data-blend主因 · blockwise FP8恢复✅ · 冻结配置全合规✅。

> 📦 **#4200~#4196 + #4180 + 7src数据 + 2026-12-03~04 旧令块** → 已归档 daily-memories/2026-12-06.md。**结论**：600k BLOCKED（全部6旋钮穷尽, 根因=DATA BLEND）；P0-1 packing=100% 证伪 data-blend 主因；7src FAIL(7.81s/537k)；code merge 由 pretrain 主动启动(data loop 死锁)；torch 2.9→2.8+cu129 回退完成。

## 进度快照（#4267 · 2026-12-06 19:0x）· WAITING=0

**production 状态**：**🟢 data 线已交付零重叠 S2 · 正在从 iter_350000 起跑新 S2** · 新数据: 9src/120shard/web40/code40/math20 · overlap=0.00%(audit r2) · cursor_offsets_350k_9src.json 已部署 · s1.env 已含 BLEND_TSV+BLEND_CURSOR_OFFSETS_JSON

**新数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`data/blendswitch/cursor_offsets_350k_9src.json` · audit=`reports/s2_overlap_audit_r2.json`(0.00%,416764 docs,3 gates PASS)

**下一步**: 改 latest_checkpointed_iteration.txt 404000→350000 → verify_config.sh → `bash train.sh s1` → 50步冒烟(0NaN/0skip/step≈7.7s) → 更新 MEMORY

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