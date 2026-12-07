WAITING: 0 — **🟢 训练长跑健康(iter≈409780/700k·step avg~7.75s·0NaN/0OOM·16GPU(.12 8×97-100%/75GB)·ckpt=408000·410k ETA~18:10·差~220步≈28min) · L1+L2 autoqueue alive(PID3110126/3208789·polling300s·L1已评380k=58.38%/390k=60.62%/400k=60.50%·L2等hf_iter_410000·CPU-only·limit=100) · S1/S2重叠.npy实测已闭合(4.1850%) · 两令:L2=等410k autoqueue就绪(自主)·overlap=已闭合(#5300) · 410k未落盘·下轮继续查→autoqueue自动eval**

> 📋 **#8050 心跳（17:42）· ✅ 全线正常·等待410k ckpt(ETA~18:10·~28min) · 训练存活(torchrun PID2003902·05:10起·12.5h·node_rank=0 MASTER_ADDR=10.239.2.12)·step last5=7.71/7.75/7.70/7.65/7.83s(avg~7.75s·稳定·~935TFLOP/s)·0NaN/0OOM·0实际skip(5条skip匹配均为config字符串)·16GPU(.12 8×97-100%/75GB)·ckpt=408000·iter≈409780(578 StepTime prints×10+404000起跑点) · L1 autoqueue(PID3110126·alive·3.5h·polling300s·已评380k=58.38%/390k=60.62%/400k=60.50%·等410k·pipeline:mcore→HF→GGUF→L1eval) · L2 autoqueue(PID3208789·alive·3.5h·polling300s·等hf_iter_410000/model.safetensors·6脚本pipeline已验·limit=100·CPU-only·HF transformers·nice19) · 12-07两令:L2@410k=autoqueue就绪等ckpt·overlap.npy=已闭合(#5300·4.1850%) · canary:前200步gate已PASS · 410k ETA=(410000-409780)×7.75≈1705s≈28min≈18:10 · 下轮继续查410k落盘→autoqueue自动eval→收集L2结果→MEMORY一行`L2=<gsm8k>/<math>/<humaneval>/<mbpp>/<bbh>/<mmlu> Avg=<x>%`**

> 📋 **#7850 心跳（17:24）· ✅ 全线正常·等待410k ckpt(ETA~18:08·~44min) · 训练存活(torchrun PID2003902·05:10起·node_rank=0 MASTER_ADDR=10.239.2.12·.29 worker PID1489892 alive)·step last10=7.97/7.67/7.91/7.94/7.83/7.77/7.81/7.80/7.87/7.83s(avg~7.8s·稳定·~930TFLOP/s)·0NaN/0OOM·16GPU(.12 8×92-100%/75GB)·ckpt=408000·iter≈409660(166 StepTime prints since 408k save ×10=1660步+408000) · L1 autoqueue(PID3110126·alive·polling300s·已评380k=58.38%/390k=60.62%/400k=60.50%·等410k·pipeline:mcore→HF→GGUF→L1eval) · L2 autoqueue(PID3208789·alive·polling300s·等hf_iter_410000·6脚本pipeline就绪·limit=100·CPU-only·HF transformers·nice19) · 12-07两令:L2@410k=autoqueue就绪等ckpt·overlap.npy=已闭合(#5300·4.1850%) · canary:前200步gate已PASS · 410k ETA=(410000-409660)×7.8≈2650s≈44min≈18:08 · 下轮继续查410k落盘→autoqueue自动eval**

> 📋 **#7680 心跳（17:10）· ✅ 全线正常·等待410k ckpt(ETA~18:05·~54min) · 训练存活(05:10起·node_rank=0 MASTER_ADDR=10.239.2.12)·step last10=7.58/7.73/7.65/7.78/7.95/7.51/7.71/7.62/7.83/7.72s(avg~7.71s·稳定·~935TFLOP/s)·0NaN/0OOM·16GPU(.12 8×68-94%/75GB)·ckpt=408000·iter≈409580(从log步数估算) · L1 autoqueue(PID3110126·alive·已评380k=58.38%/390k=60.62%/400k=60.50%) · L2 autoqueue(PID3208789·alive·polling300s·等hf_iter_410000) · 12-07两令:L2@410k=autoqueue就绪等ckpt·overlap.npy=已闭合(#5300·4.1850%·文件已修复) · canary:前200步gate已PASS · 410k未落盘·下轮继续查→autoqueue自动eval**

> 📋 **#7600 心跳（17:01）· ✅ 全线正常·修复overlap文件误覆盖 · 训练存活(torchrun PID2003902·node_rank=0 MASTER_ADDR=10.239.2.12·05:10起·~11.8h)·step last10=7.75/7.93/7.75/7.70/7.74/7.90/7.81/7.65/7.58/7.73s(avg~7.75s·稳定·~935TFLOP/s)·0NaN/0OOM·16GPU(.12 8×97-100%/75GB)·ckpt=408000(13:49)·iter≈409500 · L1 autoqueue(PID3110126·alive·已评380k=58.38%/390k=60.62%/400k=60.50%) · L2 autoqueue(PID3208789·alive·polling300s·等hf_iter_410000·6脚本pipeline已验·limit=100·CPU-only·nice19·sglang-env·torch2.9.1+transformers5.18.0) · **修复**:vision commit c1dc4140(16:21)误覆盖pretrain overlap JSON/HTML(把.npy版4.1850%覆写回runtime-faithful版4.8483%)→从b184c6ca64恢复→commit d2c61d6a7f+push · 410k ETA≈(410000-409500)×7.7≈3850s≈64min≈18:05 · 12-07两令状态:L2@410k=autoqueue就绪等ckpt·overlap.npy=已闭合(#5300·4.1850%·文件已修复) · canary:前200步gate已PASS(05:10起跑) · 下轮继续查410k是否落盘→L1+L2 autoqueue自动eval**

> 📋 **#6750 心跳（16:03）· ✅ 全线正常·等待410k ckpt(ETA~18:10·~2h) · 训练存活·step last10=7.67-8.01s(avg~7.85s·稳定)·0NaN/0skip·16GPU(.12 8×97-100%/75GB·920TFLOP/s)·ckpt=408000(13:49落盘)·iter≈409024 · L1 autoqueue(PID3110126·alive·已评380k/390k/400k) · L2 autoqueue(PID3208789·alive·等hf_iter_410000) · 410k ETA≈18:10 · 无异常·下轮继续查410k是否落盘→autoqueue自动eval**

> 📋 **#6650 心跳（15:54）· ✅ 全线正常·等待410k ckpt(ETA~18:10) · 训练存活·step avg~7.8s·0NaN/0skip·16GPU全100%/75GB·ckpt=408000·iter~408940 · L1+L2 autoqueue均alive polling300s · 无异常·下轮继续查410k是否落盘**

> 📋 **#6500 心跳（15:40）· ✅ 全线正常·等待410k ckpt · **训练**：torchrun(PID2003902·05:10起·node_rank=0 MASTER_ADDR=10.239.2.12)+8 workers(.12)+8 workers(.29)·iter~408850·step avg~7.86s·0NaN/0skip·16GPU(.12 8×97-100%/75GB)·ckpt=408000 · **L1 autoqueue**(PID3110126)：已评380k(58.38%)/390k(60.62%)/400k(60.50%)·等410k · **L2 autoqueue**(PID3208789)：检测hf_iter_410000→自动跑L2六集(limit=100·CPU-only·HF transformers) · **S1/S2重叠**：✅闭合(#5300·.npy实测4.1850%·vs旧52.16%降幅48.0pp) · **下一步**：410k落盘(~18:10)→L1+L2 autoqueue自动eval→收集L2结果→MEMORY一行`L2=<gsm8k>/<math>/<humaneval>/<mbpp>/<bbh>/<mmlu> Avg=<x>%`

> 📋 **#5300 心跳（13:24）· ✅ S1/S2 重叠.npy文档级实测任务闭合（用户令2026-12-07）· **动作**：用户令要求「加载实际.npy缓存，比对shuffle_index和document_index，计算真实交集」→ 新写pretrain/measure_s1s2_overlap_npy.py → 对100个共享分片逐个加载shuffle_index.npy+document_index.npy→解析S1/S2到文档ID→np.intersect1d集合交集 · **结论**：实测重叠=4.1850%(3,749,783/89.6M) · 位置级=文档级(document_index无重复·每样本映射唯一文档ID) · 45 wrapping分片 · 逐类web 1.14%/code 0.07%/math 18.51% · 逐源math_l1 62.2%/math_l3 43.0%/ufw_l1_en_hq 14.2%/en_v1_4 0.08%/code_l3 0.59% · vs #4221旧52.16%→降幅48.0pp(92.0%相对) · **vs旧runtime报告4.8483%的修正**：旧脚本用运行时日志ds_size，7个分片(3 ufw_l1_en_hq+4 ufw_zh)日志ds_size≈实际.npy值的50%→过度wrapping→594,284假阳性重叠 → 新脚本用len(shuffle_index.npy)=实际GPTDataset大小→修正为4.1850% · vs 4.85%理论值：MISMATCH(实测低0.67pp·因7分片实际不wrapping) · shuffle_index+document_index S1/S2一致性验证100% PASS · **交付**：reports/s1s2_overlap_measured_9src_cursor.json(覆盖旧版)+report_s1s2_overlap_measured_9src_cursor_zh.html(22KB)+pretrain/measure_s1s2_overlap_npy.py+pretrain/gen_overlap_report_html.py · **训练状态**：iter 407800/700000·step~7.7s·loss1.484·0NaN/0skip·16GPU(.12 8×100%/75GB)·ckpt=406000 · **下一步**：git提交+push·长跑看护·iter 408000 ckpt+canary·L1eval=410000

> 📋 **#5180 心跳（12:30）· ✅ S1/S2重叠实测任务已闭合(交付确认) · 训练长跑健康 · iter~407380/700000(05:10起跑·~3380步) · step last5=7.64/7.75/7.69/7.58/7.75s(avg~7.7s·稳定)/~940TFLOP/s/GPU · 0NaN/0skip · 16GPU(.12 8×97-100%/75GB) · ckpt=iter_0406000(09:30落盘) · next ckpt=408000(ETA~14:00·~620步×7.7s) · L1eval=410000(ETA~16:30·~2620步×7.7s) · **本轮动作**: ①git pull(up-to-date) ②重叠任务交付确认:reports/s1s2_overlap_measured_9src_cursor.json(4.8483%·含52 wrapping分片逐条+逐类web2.79%/code0.07%/math18.5%+4.85%理论MATCH)+report_..._zh.html+commit 49cc8bccd9 ③训练健康检查:进程存活·.12 8GPU全97-100%/75GB·step活跃7.7s·日志活跃·0NaN/0skip·ckpt=406000 · **下一步**: 长跑看护·iter 408000 ckpt落盘+canary抽检·L1eval=410000·内存监控**

> 📦 **#5050~#4830（2026-12-07 10:18~11:50, 长跑看护7轮心跳 iter 406370→407090）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：训练长跑健康 avg≈7.6-7.7s · 0NaN/0skip · 16GPU全100%/75GB · 内存FLAT(.12~700GB/.29~885GB) · ckpt=406000 · 重叠任务已闭合(4.8483%)。

> 📦 **#4810~#4221（2026-12-06 12:37 ~ 2026-12-07 10:13, 重叠实测+长跑看护35轮心跳 iter 403140→406370）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：S1/S2重叠实测闭合(#4740·4.8483%·52 wrapping分片·vs #4221旧52.2%降幅47.3pp/90.7%相对·与data线4.85%理论MATCH) · 训练长跑健康 avg≈7.7-7.8s · 0NaN/0skip · ckpt=404000→406000 · 9src/120shard/cursor offset部署生效。

> 📋 **#4740 心跳（09:44）· ✅ S1/S2 重叠实测任务闭合（用户令 2026-12-07）· **动作**：#4730已交付CORRECTED版(4.8483%)，但canonical文件名(s1s2_overlap_measured_9src_cursor.json/.html)仍持旧错误0.0000%版(#4690)→用CORRECTED版覆盖canonical文件名→commit 8d595bc1ca+push · **最终结论**：实测重叠=4.8483%(4,344,085/89.6M)·52 wrapping分片·与data线4.85%理论MATCH·逐类math46.6%(math_l1 62.2%/math_l3 43.0%)/web2.79%(ufw_l1_en_hq 25.7%/ufw_zh 16.0%/en_v1_4 0.08%)/code0.13%(code_l3 0.59%)·vs #4221旧52.16%→降幅47.3pp(90.7%相对) · **交付**：reports/s1s2_overlap_measured_9src_cursor.json(=CORRECTED)+report_..._zh.html(=CORRECTED)+_CORRECTED版(backup) · **训练状态**：iter 406000/700000·16GPU(.12 100%/75GB)·ckpt=404000 · **下一步**：长跑看护·L1eval=410000(ETA~13:00)·评估4.85%重叠对训练影响·通知data线4.85%理论正确**

> 📋 **#4730 心跳（09:20）· 🔴 S1/S2 重叠实测修正 · 原报告0.0000%错误→修正=4.8483% · **发现**：原脚本measure_s1s2_overlap_9src_cursor.py第149行`dsi_adjusted+=offset`未取模+第155行用`shard_seq_count`(156M)做wrap边界，但shim(blend_hot_switch_bridge_compat.py:88)实际是`(dsi+offset)%ds_size`，ds_size=len(GPTDataset)≈8M(运行时实测) · 156M≫8M导致漏检全部wrapping · **修正方法**：从运行时日志/tmp/baize_s1_baize2b_master.log提取100个shared分片的实际ds_size+samples+offset，复现shim modulo，计算wrapping · **修正结果**：overlap=4,344,085/89.6M=4.8483%·52 wrapping分片·与data线4.85%理论一致 · 逐类：math 46.6%(math_l1 62.2%/math_l3 43.0%)·web 2.79%(ufw_l1_en_hq 25.7%/ufw_zh 16.0%/en_v1_4 0.08%)·code 0.13%(code_l3 0.59%) · vs #4221旧52.16%→降幅47.3pp(90.7%相对·非100%) · S2读BlendedDataset第二半[89.6M,179.2M)·全部52 wrapping阈值在第二半 · **注意**：canary(s2_canary_gate.py)用9src JSON(非120shard)+只查raw Bresenham+env var·不查wrapping·PASS≠零重叠 · **交付**：reports/s1s2_overlap_measured_9src_cursor_CORRECTED.json+report_...CORRECTED_zh.html+pretrain/shard_runtime_ds_sizes.txt · **训练状态**：iter 405890/700000·step~7.6s·0NaN/0skip·loss1.477·16GPU(.12 8×50-92%)·ckpt=404000·next=406000(ETA~5min) · **下一步**：git提交修正·长跑看护·通知data线4.85%理论正确·评估4.85%重叠对训练影响**


> 📦 **#4218~#4201（2026-12-06 08:05~12:30, 12-06白天心跳+拓扑变更+flash A/B+cu129升级+P0-1 packing）** → 已归档 daily-memories/2026-12-06.md。**关键结论**：拓扑变更(.29→.12 rank0)✅ · flash vs fused=噪声级(0.09s/1.1%) · torch2.8.0+cu129升级✅ · P0-1 packing=100%证伪data-blend主因 · blockwise FP8恢复✅ · 冻结配置全合规✅。

> 📦 **#4200~#4196 + #4180 + 7src数据 + 2026-12-03~04 旧令块** → 已归档 daily-memories/2026-12-06.md。**结论**：600k BLOCKED（全部6旋钮穷尽, 根因=DATA BLEND）；P0-1 packing=100% 证伪 data-blend 主因；7src FAIL(7.81s/537k)；code merge 由 pretrain 主动启动(data loop 死锁)；torch 2.9→2.8+cu129 回退完成。

## 进度快照（#7800 · 2026-12-07 17:19）· WAITING=0
## 进度快照（#8050 · 2026-12-07 17:42）· WAITING=0
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · 05:10 起跑 · iter~409600/700000 · step avg~7.77s · 0NaN/0OOM · ckpt=408000 · 16GPU(.12 8×100%/75GB) · 410k ETA~18:10
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · 05:10 起跑 · iter≈409780/700000 · step avg~7.75s · 0NaN/0OOM · ckpt=408000 · 16GPU(.12 8×97-100%/.29 8×100%/75GB) · 410k ETA~18:10
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html + pretrain/measure_s1s2_overlap_npy.py

**L2 六集 eval @410k**：**🟡 autoqueue等待中** · L1 autoqueue(PID3110126)+L2 autoqueue(PID3208789)均alive·polling300s · 等410k ckpt落盘(ETA~18:10) · L1自动mcore→HF(hf_iter_410000)→GGUF→L1eval · L2检测HF后自动跑六集(GSM8K/MATH/HumanEval/MBPP/BBH/MMLU·limit=100·CPU-only·HF transformers·nice19) · 脚本已审验正确(pipeline依赖链验证)

**L1 eval**：L1 autoqueue continuous已启动(PID3110126) · 10k间隔 · 410k ckpt落盘后自动eval

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 410k ckpt落盘→L1+L2 autoqueue自动eval · 训练长跑看护 · canary抽检@410k · L2结果收集+MEMORY一行`L2=<gsm8k>/<math>/<humaneval>/<mbpp>/<bbh>/<mmlu> Avg=<x>%`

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