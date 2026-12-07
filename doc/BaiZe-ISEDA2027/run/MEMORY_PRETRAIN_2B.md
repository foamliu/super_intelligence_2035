WAITING: 0 — **✅ S1/S2 重叠实测任务已闭合(用户令2026-12-07) · 实测重叠=4.8483%(4,344,067/89.6M) · vs #4221旧52.2%降幅47.3pp/90.7%相对 · 逐类web2.79%/code0.07%/math18.51% · 52 wrapping分片 · 4.85%理论MATCH · 交付=reports/s1s2_overlap_measured_9src_cursor.json+report_..._zh.html+pretrain/measure_s1s2_overlap_runtime.py · 训练长跑中(05:10起跑) · iter~407090/700000 · step~7.6s · 0NaN/0skip · 16GPU(.12 8×100%/.29 8×100%) · .12 MemAvail=698GB(FLAT) · ckpt=406000 · next ckpt=408000(ETA~13:50) · L1eval=410000(ETA~18:00)**

> 📋 **#5050 心跳（11:50）· ✅ S1/S2重叠实测任务已闭合 · 训练长跑健康 · iter~407090/700000(05:10起跑·~3090步) · step last3=7690/7660/7580ms avg~7.64s/~943-956TFLOP/s/GPU · 0NaN/0skip · 16GPU(.12 8×100%/75GB) · .12 MemAvail=698GB(FLAT) · ckpt=iter_0406000(已落盘) · next ckpt=408000(ETA~13:50·~910步×7.6s) · L1eval=410000(ETA~18:00) · canary抽检=408000 · **本轮动作**: ①git pull(up to date) ②确认重叠任务交付完整(JSON 45KB+HTML 18KB·4.8483%·52wrapping分片·vs#4221对比表) ③训练进程存活(.12 pretrain_launcher PID2011678-82) ④master log Step Time活跃(last3=7.58-7.69s/943-956TFLOP/s/GPU) ⑤GPU 8×100%/75GB ⑥ckpt=iter_0406000确认完好 · **下一步**: 长跑看护·iter 408000 ckpt落盘+canary抽检·L1eval=410000·内存监控**

> 📋 **#5030 心跳（11:47）· ✅ S1/S2重叠实测任务已闭合 · 训练长跑健康 · iter 407060/700000(05:10起跑·~3060步) · step last5=7628/7661/7772/7647/7691ms avg~7.68s/~927-972TFLOP/s/GPU · 0NaN/0skip · loss~1.481-1.489(stable~1.485) · grad_norm0.080-0.103 · LR=1e-3 · 16GPU(.12 8×97-100%/75GB + .29 8×97-100%/75GB) · .12 MemAvail=704GB · .29 MemAvail=885GB(均FLAT) · ckpt=iter_0406000(已落盘) · next ckpt=408000(ETA~14:00·~940步×7.7s) · L1eval=410000(ETA~18:00·~2940步×7.7s=6.3h) · canary抽检=408000 · **本轮动作**: ①git pull(up to date) ②两机训练进程存活(.12 pretrain_launcher PID2011678-82 + .29 worker) ③worker log: iter407060 elapsed=7691ms loss=1.4845 0NaN/0skip grad_norm0.103 ④master log Step Time活跃(last10=7.46-7.82s/927-972TFLOP/s/GPU) ⑤两机GPU确认(.12 8×97-100% + .29 8×97-100%) ⑥内存确认(.12 Avail704GB + .29 Avail885GB·FLAT) ⑦ckpt=iter_0406000确认完好 ⑧重叠任务交付确认完整(JSON 45KB+HTML 18KB·4.8483%·52wrapping分片·vs#4221对比表) · **下一步**: 长跑看护·iter 408000 ckpt落盘+canary抽检·L1eval=410000·内存监控**

> 📋 **#5010 心跳（11:42）· ✅ S1/S2重叠实测任务已闭合 · 训练长跑健康 · iter 407020/700000(05:10起跑·~3020步) · step last3=7630.7/7685.6/7628.0ms avg~7.65s/~930-952TFLOP/s/GPU · 0NaN/0skip · loss~1.479-1.489 · grad_norm 0.080-0.107 · LR=1e-3 · 16GPU · ckpt=iter_0406000 · next ckpt=408000(ETA~13:40·~980步×7.7s) · L1eval=410000(ETA~18:00) · **本轮动作**: ①git pull(up to date) ②训练进程存活(.12 pretrain_launcher PID2130279/80/90/325/368) ③master log Step Time活跃(last5=7.63-7.82s/927-955TFLOP/s/GPU) ④worker log: iter407020 elapsed=7628ms loss=1.4889 0NaN/0skip grad_norm0.080 ⑤ckpt=iter_0406000确认完好 ⑥重叠任务交付完整(JSON 45KB+HTML 18KB·4.8483%·52wrapping分片·vs#4221对比表·逐源+逐类+理论验证全齐) · **下一步**: 长跑看护·iter 408000 ckpt落盘+canary抽检·L1eval=410000·内存监控**

> 📋 **#4990 心跳（11:38）· ✅ S1/S2重叠实测任务已闭合 · 训练长跑健康 · iter~407040/700000(05:10起跑·~3040步) · step last5=7.76/7.71/7.82/7.74/7.82s avg~7.77s/~927-941TFLOP/s/GPU · 0NaN/0skip · 16GPU(.12 8×100%/75GB) · MemAvail=722GB(FLAT) · ckpt=iter_0406000 · next ckpt=408000(ETA~13:10·~960步×7.7s) · L1eval=410000(ETA~16:00) · **本轮动作**: ①git pull(up to date) ②训练进程存活(.12 torchrun PID2003902+pretrain_launcher PID2011677-78) ③master log Step Time活跃(last5=7.62-7.82s/927-971TFLOP/s/GPU) ④GPU 8×100%/75GB ⑤ckpt=iter_0406000确认完好 · **下一步**: 长跑看护·iter 408000 ckpt落盘+canary抽检·L1eval=410000·内存监控**

> 📋 **#4970 心跳（11:34）· ✅ S1/S2重叠实测任务已闭合 · 训练长跑健康 · iter 406960/700000 · step last3=7705/7818/7737ms avg~7.75s · 0NaN/0skip · loss~1.490 · grad_norm0.085-0.092 · LR=1e-3 · 16GPU(.12 8×100%/75GB) · ckpt=406000 · next ckpt=408000(ETA~13:30) · L1eval=410000(ETA~17:30) · **本轮动作**: ①git pull ②验证重叠任务交付完整(JSON 45KB+HTML 18KB·4.8483%·52wrapping分片·vs#4221对比表·逐源+逐类+理论验证全齐) ③训练进程存活(.12 torchrun PID2003902+workers) ④worker log: iter406960 elapsed=7737ms loss=1.4949 0NaN/0skip grad_norm0.085 ⑤GPU 8×100%/75GB · **下一步**: 长跑看护·iter 408000 ckpt落盘+canary抽检·L1eval=410000·内存监控**

> 📋 **#4870 心跳（10:33）· ✅ 训练长跑健康 · S1/S2重叠实测任务已闭合(#4740·4.8483%·交付JSON+HTML+MEMORY全就位) · iter 406480/700000(05:10起跑·~2480步) · step last5=7608/7784/7640/7703/7608/7892/8141ms avg~7.74s/~919-953TFLOP/s/GPU · 0NaN/0skip(worker log iter406440-406480连续5行均0/0) · loss~1.478-1.497(stable~1.489) · grad norm 0.083-0.094(406460 spike=0.342·已恢复) · LR=1e-3 · 16GPU(.12 8×97-100%/75GB + .29 8×97-100%/75GB) · .12 MemAvail=698GB · .29 MemAvail=888GB(均FLAT) · ckpt=iter_0406000(已落盘) · next ckpt=408000(ETA~13:50·~1520步×7.7s) · L1eval=410000(ETA~18:00·~3520步×7.7s=7.5h) · **本轮动作**: ①git pull(up to date) ②确认重叠任务交付完整(JSON+HTML·4.8483%·52wrapping分片·vs#4221对比·逐类web2.79%/code0.13%/math46.6%) ③两机训练进程存活(.12 4×pretrain_launcher PID2183975-78 + .29 torchrun PID3337202+workers) ④worker log: iter406480 elapsed=8141ms loss=1.4829 0NaN/0skip grad_norm0.083 ⑤master log Step Time活跃(last10=7.60-8.14s/891-954TFLOP/s/GPU) ⑥两机GPU确认(.12 8×97-100% + .29 8×97-100%) ⑦内存确认(.12 Avail698GB + .29 Avail888GB·FLAT) ⑧ckpt=iter_0406000确认完好 · **下一步**: 长跑看护·iter 408000 ckpt落盘+canary抽检·L1eval=410000·内存持续监控**

> 📋 **#4850 心跳（10:22）· ✅ 训练长跑健康 · S1/S2重叠实测任务已闭合(#4740·4.8483%·交付JSON+HTML+MEMORY全就位) · iter 406400/700000(05:10起跑·~2400步) · step last5=7739/7678/7801/7605/7763ms avg~7.72s/~915-956TFLOP/s/GPU · 0NaN/0skip(worker log iter406360-406400连续5行均0/0) · loss~1.483-1.490(stable~1.486) · grad norm 0.083-0.100 · LR=1e-3(warmup完成) · 16GPU(.12 8×97-100%/75GB + .29 8×82-100%/75GB) · .12 MemAvail=699GB · .29 MemAvail=890GB(均FLAT稳态) · ckpt=iter_0406000(已落盘) · next ckpt=408000(ETA~13:45·~1600步×7.7s) · L1eval=410000(ETA~18:00·~3600步×7.7s=7.7h) · **本轮动作**: ①git pull(up to date) ②确认两机训练进程存活(.12 pretrain_launcher PID2011680-83 + .29 ssh worker) ③worker log: iter406400 elapsed=7763ms loss=1.4888 0NaN/0skip grad_norm0.089 lr1e-3 ④master log Step Time活跃(last5=7.60-7.80s/934-956TFLOP/s/GPU) ⑤两机GPU确认(.12 97-100% + .29 82-100%) ⑥内存确认(.12 Avail699GB + .29 Avail890GB·FLAT) ⑦0NaN/0skip(连续5行0/0) ⑧ckpt=iter_0406000确认完好 ⑨重叠任务交付确认(canonical JSON+HTML已就位·4.8483%·含#4221对比表+逐源+52wrapping分片) · **下一步**: 长跑看护·iter 408000 ckpt落盘+canary抽检·L1eval=410000·内存持续监控**

> 📋 **#4830 心跳（10:18）· ✅ 训练长跑健康 · iter 406370/700000 · step avg~7.73s · 0NaN/0skip · 16GPU(.12 96-100%+.29 96-100%) · .12 Avail700GB/.29 Avail891GB(FLAT) · ckpt=406000 · 重叠任务已闭合(#4740·4.8483%) · **下一步**: 长跑看护·iter 408000 ckpt·L1eval=410000·内存监控**

> 📦 **#4810~#4221（2026-12-06 12:37 ~ 2026-12-07 10:13, 重叠实测+长跑看护35轮心跳 iter 403140→406370）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：S1/S2重叠实测闭合(#4740·4.8483%·52 wrapping分片·vs #4221旧52.2%降幅47.3pp/90.7%相对·与data线4.85%理论MATCH) · 训练长跑健康 avg≈7.7-7.8s · 0NaN/0skip · ckpt=404000→406000 · 9src/120shard/cursor offset部署生效。

> 📋 **#4740 心跳（09:44）· ✅ S1/S2 重叠实测任务闭合（用户令 2026-12-07）· **动作**：#4730已交付CORRECTED版(4.8483%)，但canonical文件名(s1s2_overlap_measured_9src_cursor.json/.html)仍持旧错误0.0000%版(#4690)→用CORRECTED版覆盖canonical文件名→commit 8d595bc1ca+push · **最终结论**：实测重叠=4.8483%(4,344,085/89.6M)·52 wrapping分片·与data线4.85%理论MATCH·逐类math46.6%(math_l1 62.2%/math_l3 43.0%)/web2.79%(ufw_l1_en_hq 25.7%/ufw_zh 16.0%/en_v1_4 0.08%)/code0.13%(code_l3 0.59%)·vs #4221旧52.16%→降幅47.3pp(90.7%相对) · **交付**：reports/s1s2_overlap_measured_9src_cursor.json(=CORRECTED)+report_..._zh.html(=CORRECTED)+_CORRECTED版(backup) · **训练状态**：iter 406000/700000·16GPU(.12 100%/75GB)·ckpt=404000 · **下一步**：长跑看护·L1eval=410000(ETA~13:00)·评估4.85%重叠对训练影响·通知data线4.85%理论正确**

> 📋 **#4730 心跳（09:20）· 🔴 S1/S2 重叠实测修正 · 原报告0.0000%错误→修正=4.8483% · **发现**：原脚本measure_s1s2_overlap_9src_cursor.py第149行`dsi_adjusted+=offset`未取模+第155行用`shard_seq_count`(156M)做wrap边界，但shim(blend_hot_switch_bridge_compat.py:88)实际是`(dsi+offset)%ds_size`，ds_size=len(GPTDataset)≈8M(运行时实测) · 156M≫8M导致漏检全部wrapping · **修正方法**：从运行时日志/tmp/baize_s1_baize2b_master.log提取100个shared分片的实际ds_size+samples+offset，复现shim modulo，计算wrapping · **修正结果**：overlap=4,344,085/89.6M=4.8483%·52 wrapping分片·与data线4.85%理论一致 · 逐类：math 46.6%(math_l1 62.2%/math_l3 43.0%)·web 2.79%(ufw_l1_en_hq 25.7%/ufw_zh 16.0%/en_v1_4 0.08%)·code 0.13%(code_l3 0.59%) · vs #4221旧52.16%→降幅47.3pp(90.7%相对·非100%) · S2读BlendedDataset第二半[89.6M,179.2M)·全部52 wrapping阈值在第二半 · **注意**：canary(s2_canary_gate.py)用9src JSON(非120shard)+只查raw Bresenham+env var·不查wrapping·PASS≠零重叠 · **交付**：reports/s1s2_overlap_measured_9src_cursor_CORRECTED.json+report_...CORRECTED_zh.html+pretrain/shard_runtime_ds_sizes.txt · **训练状态**：iter 405890/700000·step~7.6s·0NaN/0skip·loss1.477·16GPU(.12 8×50-92%)·ckpt=404000·next=406000(ETA~5min) · **下一步**：git提交修正·长跑看护·通知data线4.85%理论正确·评估4.85%重叠对训练影响**


> 📦 **#4218~#4201（2026-12-06 08:05~12:30, 12-06白天心跳+拓扑变更+flash A/B+cu129升级+P0-1 packing）** → 已归档 daily-memories/2026-12-06.md。**关键结论**：拓扑变更(.29→.12 rank0)✅ · flash vs fused=噪声级(0.09s/1.1%) · torch2.8.0+cu129升级✅ · P0-1 packing=100%证伪data-blend主因 · blockwise FP8恢复✅ · 冻结配置全合规✅。

> 📦 **#4200~#4196 + #4180 + 7src数据 + 2026-12-03~04 旧令块** → 已归档 daily-memories/2026-12-06.md。**结论**：600k BLOCKED（全部6旋钮穷尽, 根因=DATA BLEND）；P0-1 packing=100% 证伪 data-blend 主因；7src FAIL(7.81s/537k)；code merge 由 pretrain 主动启动(data loop 死锁)；torch 2.9→2.8+cu129 回退完成。

## 进度快照（#4870 · 2026-12-07 10:33）· WAITING=0

**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · 05:10 起跑 · iter 406480/700000 · step~7.7s · 0NaN/0skip · ckpt=406000

**S1/S2 重叠实测**：**✅ 已闭合(#4740)** · 实测重叠=4.8483% · 52 wrapping分片 · vs #4221旧52.2%降幅47.3pp(90.7%相对) · 与data线4.85%理论MATCH · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html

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
- **现状**：160k ckpt(25%训练) L2 评测：llama.cpp 全 0%（SSM 生成 bug）。HF transformers 五重验证：HumanEval=15.0% + GSM8K=10.0% + MBPP=5.0% + BBH=3.3% + MATH=0.0%，MMLU=23.16%(≈随机)。
- **根因**：① llama.cpp SSM 生成 bug（主因，PR #31703 修复映射但生成仍退化）→ L2/L3 应用 HF/vLLM 替代 ② 数据配比 code19%+math7%=26% 不足 ③ 训练早期(25%)。
- **L3**：无可用 GPU 做 vLLM-based 评测。L4 已移交 post-train。
- **当前进展**：训练已推进至 iter 410920（58.7%），L1=60.50%@400k。L2/L3 需待 D1 阶段或 decay 后用 HF/vLL                                                                                                                                                                                                                                                                                                                           