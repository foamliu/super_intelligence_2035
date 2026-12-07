WAITING: 0 — **✅ S1/S2 重叠实测任务已闭合(用户令2026-12-07) · 实测重叠=4.8483%(4,344,067/89.6M) · vs #4221旧52.2%降幅47.3pp/90.7%相对 · 逐类web2.79%/code0.07%/math18.51% · 52 wrapping分片 · 4.85%理论MATCH · 交付=reports/s1s2_overlap_measured_9src_cursor.json+report_..._zh.html+pretrain/measure_s1s2_overlap_runtime.py · ⚠️可复现性注意:canonical脚本measure_s1s2_overlap_9src_cursor.py有bug(用shard_seq_count而非ds_size)·实际产出JSON的脚本是measure_s1s2_overlap_runtime.py · 训练长跑中(05:10起跑) · iter~407120/700000 · step~7.7s · 0NaN/0skip · 16GPU(.12 8×100%/.29 8×100%) · .12 MemAvail=701GB/.29 MemAvail=784GB(均FLAT) · ckpt=406000 · next ckpt=408000(ETA~13:50) · L1eval=410000(ETA~18:00)**

> 📋 **#5070 心跳（11:55）· ✅ S1/S2重叠实测任务已闭合 · 训练长跑健康 · iter~407120/700000(05:10起跑·~3120步) · step last5=7.61/7.61/7.91/7.91/7.66s avg~7.74s/~917-956TFLOP/s/GPU · 0NaN/0skip · 16GPU(.12 8×100%/75GB + .29 8×100%/75GB) · .12 MemAvail=701GB · .29 MemAvail=784GB(均FLAT) · ckpt=iter_0406000(已落盘) · next ckpt=408000(ETA~13:50·~880步×7.7s) · L1eval=410000(ETA~18:00·~2880步×7.7s=6.2h) · canary抽检=408000 · **本轮动作**: ①git pull(up to date) ②确认重叠任务交付完整(JSON+HTML·4.8483%·52wrapping分片·vs#4221对比表·含.npy shuffle+doc_id验证) ③审查交付脚本:measure_s1s2_overlap_runtime.py(runtime-faithful方法·build 179.2M BlendedDataset via C+++apply shim(dsi+offset)%ds_size+verify shuffle_index .npy+verify doc_id .npy)比#4221更严格 ④⚠️发现可复现性问题:canonical脚本measure_s1s2_overlap_9src_cursor.py有bug(line149未取模+line155用shard_seq_count而非ds_size)·实际JSON由runtime脚本产出·已在MEMORY首行标注 ⑤两机训练进程存活(.12 pretrain_launcher PID3355911等 + .29 torchrun PID3337202+workers PID3355903/07/08/11/14/18/20) ⑥master log Step Time活跃(last5=7.61-7.91s/917-956TFLOP/s/GPU) ⑦两机GPU确认(.12 8×100% + .29 8×100%) ⑧内存确认(.12 Avail701GB + .29 Avail784GB·FLAT) ⑨ckpt=iter_0406000确认完好 · **下一步**: 长跑看护·iter 408000 ckpt落盘+canary抽检·L1eval=410000·内存监控**

> 📦 **#5050~#4830（2026-12-07 10:18~11:50, 长跑看护7轮心跳 iter 406370→407090）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：训练长跑健康 avg≈7.6-7.7s · 0NaN/0skip · 16GPU全100%/75GB · 内存FLAT(.12~700GB/.29~885GB) · ckpt=406000 · 重叠任务已闭合(4.8483%)。

> 📦 **#4810~#4221（2026-12-06 12:37 ~ 2026-12-07 10:13, 重叠实测+长跑看护35轮心跳 iter 403140→406370）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：S1/S2重叠实测闭合(#4740·4.8483%·52 wrapping分片·vs #4221旧52.2%降幅47.3pp/90.7%相对·与data线4.85%理论MATCH) · 训练长跑健康 avg≈7.7-7.8s · 0NaN/0skip · ckpt=404000→406000 · 9src/120shard/cursor offset部署生效。

> 📋 **#4740 心跳（09:44）· ✅ S1/S2 重叠实测任务闭合（用户令 2026-12-07）· **动作**：#4730已交付CORRECTED版(4.8483%)，但canonical文件名(s1s2_overlap_measured_9src_cursor.json/.html)仍持旧错误0.0000%版(#4690)→用CORRECTED版覆盖canonical文件名→commit 8d595bc1ca+push · **最终结论**：实测重叠=4.8483%(4,344,085/89.6M)·52 wrapping分片·与data线4.85%理论MATCH·逐类math46.6%(math_l1 62.2%/math_l3 43.0%)/web2.79%(ufw_l1_en_hq 25.7%/ufw_zh 16.0%/en_v1_4 0.08%)/code0.13%(code_l3 0.59%)·vs #4221旧52.16%→降幅47.3pp(90.7%相对) · **交付**：reports/s1s2_overlap_measured_9src_cursor.json(=CORRECTED)+report_..._zh.html(=CORRECTED)+_CORRECTED版(backup) · **训练状态**：iter 406000/700000·16GPU(.12 100%/75GB)·ckpt=404000 · **下一步**：长跑看护·L1eval=410000(ETA~13:00)·评估4.85%重叠对训练影响·通知data线4.85%理论正确**

> 📋 **#4730 心跳（09:20）· 🔴 S1/S2 重叠实测修正 · 原报告0.0000%错误→修正=4.8483% · **发现**：原脚本measure_s1s2_overlap_9src_cursor.py第149行`dsi_adjusted+=offset`未取模+第155行用`shard_seq_count`(156M)做wrap边界，但shim(blend_hot_switch_bridge_compat.py:88)实际是`(dsi+offset)%ds_size`，ds_size=len(GPTDataset)≈8M(运行时实测) · 156M≫8M导致漏检全部wrapping · **修正方法**：从运行时日志/tmp/baize_s1_baize2b_master.log提取100个shared分片的实际ds_size+samples+offset，复现shim modulo，计算wrapping · **修正结果**：overlap=4,344,085/89.6M=4.8483%·52 wrapping分片·与data线4.85%理论一致 · 逐类：math 46.6%(math_l1 62.2%/math_l3 43.0%)·web 2.79%(ufw_l1_en_hq 25.7%/ufw_zh 16.0%/en_v1_4 0.08%)·code 0.13%(code_l3 0.59%) · vs #4221旧52.16%→降幅47.3pp(90.7%相对·非100%) · S2读BlendedDataset第二半[89.6M,179.2M)·全部52 wrapping阈值在第二半 · **注意**：canary(s2_canary_gate.py)用9src JSON(非120shard)+只查raw Bresenham+env var·不查wrapping·PASS≠零重叠 · **交付**：reports/s1s2_overlap_measured_9src_cursor_CORRECTED.json+report_...CORRECTED_zh.html+pretrain/shard_runtime_ds_sizes.txt · **训练状态**：iter 405890/700000·step~7.6s·0NaN/0skip·loss1.477·16GPU(.12 8×50-92%)·ckpt=404000·next=406000(ETA~5min) · **下一步**：git提交修正·长跑看护·通知data线4.85%理论正确·评估4.85%重叠对训练影响**


> 📦 **#4218~#4201（2026-12-06 08:05~12:30, 12-06白天心跳+拓扑变更+flash A/B+cu129升级+P0-1 packing）** → 已归档 daily-memories/2026-12-06.md。**关键结论**：拓扑变更(.29→.12 rank0)✅ · flash vs fused=噪声级(0.09s/1.1%) · torch2.8.0+cu129升级✅ · P0-1 packing=100%证伪data-blend主因 · blockwise FP8恢复✅ · 冻结配置全合规✅。

> 📦 **#4200~#4196 + #4180 + 7src数据 + 2026-12-03~04 旧令块** → 已归档 daily-memories/2026-12-06.md。**结论**：600k BLOCKED（全部6旋钮穷尽, 根因=DATA BLEND）；P0-1 packing=100% 证伪 data-blend 主因；7src FAIL(7.81s/537k)；code merge 由 pretrain 主动启动(data loop 死锁)；torch 2.9→2.8+cu129 回退完成。

## 进度快照（#5070 · 2026-12-07 11:55）· WAITING=0

**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · 05:10 起跑 · iter~407120/700000 · step~7.7s · 0NaN/0skip · ckpt=406000 · 16GPU(.12+.29 全100%/75GB)

**S1/S2 重叠实测**：**✅ 已闭合(#4740)** · 实测重叠=4.8483% · 52 wrapping分片 · vs #4221旧52.2%降幅47.3pp(90.7%相对) · 与data线4.85%理论MATCH · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html + pretrain/measure_s1s2_overlap_runtime.py · ⚠️canonical脚本measure_s1s2_overlap_9src_cursor.py有bug(不能复现)·实际用runtime脚本

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 长跑看护 · iter 408000 ckpt落盘+canary抽检 · L1eval=410000(ETA~18:00) · 内存持续监控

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
- **现状**：160k ckpt(25%训练) L2 评测：llama.cpp 全 0%（SSM 生成 bug）。HF transformers 五重验证：HumanEval=15.0% +