WAITING: 1 — **🟢 训练长跑健康(iter~412060+/700k·step~7.8s·0NaN/0skip·16GPU全100%/75GB·ckpt=412000@22:30·next=414000~02:50) · L1 410k DONE@19:38:Avg=59.00%·L1 autoqueue sleeping·等420k · L2 410k:gsm8k DONE=8.0%·math DONE=4.0%·humaneval运行中(28/100·7pass=25.0%·~50s/prob·ETA~00:50)·全6集过夜完成 · eval未拖训练(16GPU全100%) · S1/S2重叠.npy已交付(4.1850%·#5300) · 12-07两令:L2@每10k=autoqueue运行(410k gsm8k✅8.0%·math✅4.0%·humaneval进行中28/100·420k+自动续)·overlap.npy=已交付 · 下轮:查humaneval是否完成→记录分数·继续等mbpp/bbh/mmlu·训练看护**

> 📋 **#15000 心跳（23:46）· ✅ 监控轮·训练健康·L2 humaneval运行中(28/100·25.0%)** · 训练:pretrain_launcher PID2011679(.12 rank0)(05:10起·18.6h)·iter~412060+/700k(ckpt412000@22:30·log56步since save·stdout缓冲)·step~7.8s(last5=7.76-7.93s·avg7.86·914-934TFLOP/s/GPU)·0NaN/0skip·16GPU(.12 8×100%/.29 8×100%·75GB)·next=414000(~02:50) · **L1 410k DONE@19:38**:Avg=59.00%·L1 autoqueue(PID3110126):sleeping300s·等420k(ETA≈明天16:00) · **L2 410k gsm8k DONE@21:06=8.0%(8/100)**·math DONE@23:19=4.0%(4/100·no_ans=5)·humaneval运行中(28/100·7pass=25.0%·~50s/prob·ETA~00:50)·PID581271·CPU bfloat16 mamba ref fallback·pipeline:gsm8k✅→math✅→humaneval(进行中)→mbpp→bbh→mmlu·全6集~10h→过夜完成 · **eval未拖训练✅**:16GPU全100%·CPU-only eval(CUDA_VISIBLE_DEVICES="") · **12-07两令状态**:L2@每10k ckpt=autoqueue运行(PID3208789·410k gsm8k✅8.0%·math✅4.0%·humaneval进行中28/100·420k+自动续)·overlap.npy实测=已交付(4.1850%·#5300) · **下轮**:查humaneval是否完成→记录分数·继续等mbpp/bbh/mmlu·查414k ckpt·训练看护

> 📋 **#14700 心跳（23:25）· ✅ 监控轮·训练健康·L2 humaneval运行中(6/100·16.7%)** · 训练:torchrun PID2003902(.12 rank0)+ssh PID1995247(.29 rank1)(05:13起·18.2h)·iter~412400/700k(ckpt412000@22:30)·step~7.8s(last20=7.62-7.99s·avg7.80·911-964TFLOP/s/GPU)·0NaN/0skip·16GPU(.12 8×97-100%/.29 8×100%·75GB)·next=414000(~03:30) · **L1 410k DONE@19:38**:Avg=59.00%·L1 autoqueue(PID3110126):sleeping300s·等420k(ETA≈明天下午) · **L2 410k gsm8k DONE@21:06=8.0%(8/100)**·math DONE@23:19=4.0%(4/100·no_ans=5)·humaneval运行中(6/100·1pass=16.7%·~50s/prob·ETA~00:42)·PID581271·CPU bfloat16 mamba ref fallback·pipeline:gsm8k✅→math✅→humaneval(进行中)→mbpp→bbh→mmlu·全6集~10h→过夜完成 · **eval未拖训练✅**:step~7.8s·GPU 16×97-100%·CPU-only eval · **12-07两令状态**:L2@每10k ckpt=autoqueue运行(410k gsm8k✅8.0%·math✅4.0%·humaneval进行中6/100·420k+自动续)·overlap.npy实测=已交付(4.1850%) · **下轮**:查humaneval是否完成→记录分数·继续等mbpp/bbh/mmlu·训练看护

> 📋 **#14600 心跳（23:08）· ✅ 监控轮·训练健康·L2 math运行中(93/100·4.3%)** · 训练:pretrain_launcher PID2011677-84(05:13起·17.9h)·iter~412300/700k(ckpt412000@22:30)·step~7.8s(last20=7.52-7.90s·avg7.79·TFLOP~918-964/GPU)·0NaN/0skip·16GPU(.12 8×70-100%/.29 8×92-100%·75GB)·next=414000(~03:30) · **L1 410k DONE@19:38**:Avg=59.00%·L1 autoqueue(PID3110126):sleeping300s·等420k(ETA≈明天下午) · **L2 410k gsm8k DONE@21:06=8.0%(8/100)**·math运行中(93/100·acc=4/93=4.3%·~73s/prob·ETA~23:16)·PID3585599·CPU bfloat16 mamba ref fallback·pipeline:gsm8k✅→math(进行中)→humaneval→mbpp→bbh→mmlu·全6集~13h→过夜完成 · **eval未拖训练✅**:step~7.8s·GPU 16×70-100%·CPU-only eval · **12-07两令状态**:L2@每10k ckpt=autoqueue运行(410k gsm8k✅8.0%·math进行中93/100·420k+自动续)·overlap.npy实测=已交付(4.1850%) · **下轮**:查math是否完成→记录math分数·继续等humaneval/mbpp/bbh/mmlu·训练看护

> 📋 **#14500 心跳（23:02）· ✅ 监控轮·训练健康·L2 math运行中(87/100·4.6%)** · 训练:pretrain_launcher PID2183975-79(05:13起·17.8h)·iter~412250/700k(ckpt412000@22:30)·step~7.8s(last3=7.84/7.78/7.77s·avg7.8·TFLOP~918-933/GPU)·0NaN/0skip·16GPU(.12 8×78-100%/.29 8×92-100%·75GB)·next=414000(~03:30) · **L1 410k DONE@19:38**:Avg=59.00%·L1 autoqueue(PID3110126):sleeping300s·等420k(ETA≈明天下午) · **L2 410k gsm8k DONE@21:06=8.0%(8/100)**·math运行中(87/100·acc=4/87=4.6%·~73s/prob·ETA~23:18)·PID3585599·CPU bfloat16 mamba ref fallback·pipeline:gsm8k✅→math(进行中)→humaneval→mbpp→bbh→mmlu·全6集~13h→过夜完成 · **eval未拖训练✅**:step~7.8s·GPU 16×92-100%·CPU-only eval · **12-07两令状态**:L2@每10k ckpt=autoqueue运行(410k gsm8k✅8.0%·math进行中87/100·420k+自动续)·overlap.npy实测=已交付(4.1850%) · **下轮**:查math是否完成→记录math分数·继续等humaneval/mbpp/bbh/mmlu·训练看护

> 📋 **#13550 心跳（22:30）· ✅ 监控轮·训练健康·412k ckpt已落盘·L2 math运行中(62/100·3.2%)** · 训练:pretrain_launcher PID2011677-84(05:10起·17h)·iter=412000/700k(ckpt412000@22:28落盘)·step~7.8-8.0s(last5=7.81-8.02s·含ckpt保存步8.11s)·0NaN(NCCL INFO误匹配·非真NaN)/0OOM·8GPU(.12 8×95-100%/75GB)·next=414000(~22:50) · **L1 410k DONE@19:38**:Avg=59.00%·L1 autoqueue(PID3110126):sleeping·等420k(ETA≈明天16:00·非10k目标跳过412/414/416/418k) · **L2 410k gsm8k DONE@21:06=8.0%(8/100)**·math运行中(62/100·acc=2/62=3.2%·~73s/prob·ETA~23:16)·PID3585599·CPU bfloat16 mamba ref fallback·pipeline:gsm8k✅→math(进行中)→humaneval→mbpp→bbh→mmlu·全6集~13h→过夜完成 · **eval未拖训练✅**:step~7.8-8.0s·GPU 8×95-100%·CPU-only eval · **12-07两令状态**:L2@每10k ckpt=autoqueue运行(410k gsm8k✅8.0%·math进行中62/100·420k+自动续)·overlap.npy实测=已交付(4.1850%) · **下轮**:查math是否完成→记录math分数·继续等humaneval/mbpp/bbh/mmlu·训练看护

> 📋 **#12900 心跳（22:08）· ✅ 监控轮+overlap修复·训练健康·L2 math运行中(48/100·0%)** · 训练:torchrun PID2011679(05:10起·17h)·iter~411800/700k(ckpt410000@18:10+~4h)·step~7.8s(last15=7.74-7.95s·avg7.85)·0NaN/0OOM·16GPU(.12 8×83-100%/75GB)·ckpt=410000·next=412000(~22:30) · **L1 410k DONE@19:38**:Avg=59.00%·L1 autoqueue(PID3110126):sleeping·等420k(ETA≈明天16:00) · **L2 410k gsm8k DONE@21:06=8.0%(8/100)**·math运行中(48/100·0%·~75s/prob·ETA~23:20)·PID3585599·CPU bfloat16 mamba ref fallback·全6集~13h→过夜完成 · step~7.8s→eval未拖训练✅(GPU 8×100%·CPU-only eval) · **overlap.npy修复**:发现reports/s1s2_overlap_measured_9src_cursor.json被17:51的runtime版(4.8483%)覆盖→重跑measure_s1s2_overlap_npy.py→恢复4.1850%(45 wrapping分片·3,749,783/89.6M)→HTML同步重生·22:12 · **12-07两令状态**:L2@每10k ckpt=autoqueue运行(410k gsm8k✅8.0%·math进行中48/100·420k+自动续)·overlap.npy实测=已交付(修复) · **下轮**:查math是否完成→记录分数·继续等humaneval/mbpp/bbh/mmlu·训练看护

> 📋 **#12480 心跳（21:45）· ✅ 纯监控轮·训练健康·L2 math运行中(25/100·0%)** · 训练:torchrun PID2011681·iter~411650/700k(ckpt410000@18:10+~3.6h)·step~7.8s(last30=7.67-8.10s·avg7.85)·0NaN/0OOM·16GPU(.12 8×96-100%/75GB)·ckpt=410000·next=412000(~22:25) · **L1 410k DONE@19:38**:Avg=59.00%·L1 autoqueue(PID3110126):sleeping·等420k(ETA≈明天16:00) · **L2 410k gsm8k DONE@21:06=8.0%(8/100)**·math运行中(25/100·0%·~85s/prob·ETA~23:30)·PID3585599·CPU bfloat16 mamba ref fallback·全6集~13h→过夜完成 · step~7.8s→eval未拖训练✅(GPU 8×96-100%·CPU-only eval) · S1/S2重叠=已闭合(#5300·4.1850%) · **12-07两令状态**:L2@每10k ckpt=autoqueue运行(410k gsm8k✅8.0%·math进行中25/100·420k+自动续)·overlap.npy实测=已交付 · **下轮**:查math是否完成→记录分数·继续等humaneval/mbpp/bbh/mmlu·训练看护
> 📋 **#12100 心跳（21:35）· ✅ 纯监控轮·训练健康·L2 math运行中(17/100·0%)** · 训练:torchrun PID2003902·iter~411600/700k(ckpt410000@18:10+~3.4h)·step~7.8s(last20=7.61-8.10s·avg7.82)·0NaN/0OOM·16GPU(.12 8×98-100%/75GB)·ckpt=410000·next=412000(~22:25) · **L1 410k DONE@19:38**:Avg=59.00%·L1 autoqueue(PID3110126):sleeping·等420k(ETA≈明天16:00) · **L2 410k gsm8k DONE@21:06=8.0%(8/100)**·math运行中(17/100·0%·~85s/prob·ETA~23:35)·CPU bfloat16 mamba ref fallback·全6集~13h→过夜完成 · step~7.8s→eval未拖训练✅(GPU 8×100%) · S1/S2重叠=已闭合(#5300·4.1850%) · **12-07两令状态**:L2@每10k ckpt=autoqueue运行(410k gsm8k✅8.0%·math进行中17/100·420k+自动续)·overlap.npy实测=已交付 · **下轮**:查math是否完成→记录分数·继续等humaneval/mbpp/bbh/mmlu·训练看护
> 📋 **#11920 心跳（21:25）· ✅ 纯监控轮·训练健康·L2 math运行中(13/100·0%)** · 训练:torchrun·iter~411500/700k·step~7.8s·0NaN/0OOM·16GPU(.12 8×100%/75GB·ckpt=410000)·next=412000(~22:25) · **L1 410k DONE@19:38**:Avg=59.00%·L1 autoqueue(PID3110126):sleeping·等420k(ETA≈明天16:00) · **L2 410k gsm8k DONE@21:06=8.0%(8/100)**·math运行中(13/100·0%·~80s/prob·ETA~23:30)·CPU bfloat16 mamba ref fallback·全6集~13h→过夜完成 · step~7.8s→eval未拖训练✅(GPU 8×100%) · S1/S2重叠=已闭合(#5300·4.1850%) · **12-07两令状态**:L2@每10k ckpt=autoqueue运行(410k gsm8k✅8.0%·math进行中13/100·420k+自动续)·overlap.npy实测=已交付 · **下轮**:查math是否完成→记录分数·继续等humaneval/mbpp/bbh/mmlu·训练看护
> 📋 **#11640 心跳（21:12）· ✅ 纯监控轮·训练健康·L2 math运行中(4/100)** · 训练:torchrun PID2183977·iter~411400/700k(410k ckpt@18:10+~3h)·step~7.8s(last=7.61-8.10s)·0NaN/0OOM·16GPU(.12 8×100%/75GB·.29 8×94-100%/75GB)·ckpt=410000·next=412000(~22:25) · **L1 410k DONE@19:38**:Avg=59.00%·L1 autoqueue(PID3110126):sleeping300s·等420k(ETA≈明天16:00) · **L2 410k gsm8k DONE@21:06=8.0%(8/100)**·math运行中(4/100·~85s/prob·ETA~23:30)·CPU bfloat16 mamba ref fallback·全6集~13h→过夜完成 · step~7.8s→eval未拖训练✅ · **git**:pulled(no conflict) · S1/S2重叠=已闭合(#5300·4.1850%) · **12-07两令状态**:L2@每10k ckpt=autoqueue运行(410k gsm8k✅8.0%·math进行中·420k+自动续)·overlap.npy实测=已交付 · **下轮**:查math是否完成→记录分数·继续等humaneval/mbpp/bbh/mmlu·训练看护

> 📋 **#11400 心跳（20:21）· ✅ 训练健康·L2 gsm8k 73/100运行中·纯监控轮** · 训练:torchrun PID2011677·iter≈411000+/700k(ckpt410000@18:10+~1000步)·step~7.8s(last20=7.68-7.96s)·0NaN/0OOM·16GPU(.12 8×96-100%/75GB)·ckpt=410000(18:10落盘)·next=412000(~22:25) · **L1 410k DONE@19:38**:Avg=59.00%·L1 autoqueue(PID3110126):sleeping300s·等420k(ETA≈明天16:00) · L2 autoqueue(PID3208789):gsm8k 73/100(acc=3/73=4.1%)·~104s/problem·CPU bfloat16 mamba ref fallback·ETA gsm8k~47min(→~21:08)·全6集~13h→过夜完成 · step~7.8s→eval未拖训练✅ · **git push**:L1 410k report+shard_offset_check committed(#11200) · S1/S2重叠=已闭合(#5300·4.1850%) · **12-07两令状态**:L2@每10k ckpt=autoqueue运行(410k gsm8k进行中·420k+自动续)·overlap.npy实测=已交付 · **下轮**:查L2 gsm8k进度·若gsm8k完成→记录分数·查420k ckpt·训练看护

> 📦 **#10950~#8950（2026-12-07 18:25~19:41, 长跑看护12轮心跳 iter 410120→410710·L1 410k完成·L2 gsm8k运行中）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：训练长跑健康 avg≈7.7-7.8s · 0NaN/0OOM · ckpt=410000 · L1 410k Avg=59.00%(19:38完成) · L2 gsm8k启动(18:14)·54/100(acc=3.7%)·ETA~21:08 · eval未拖训练。

> 📦 **#10950~#6500（2026-12-07 15:40~19:41, 长跑看护+L1 410k完成+L2 gsm8k启动·iter 408850→410750）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：训练长跑健康 avg≈7.7-7.8s · 0NaN/0OOM · ckpt=408000→410000(18:10落盘) · L1 410k Avg=59.00%(19:38完成) · L2 gsm8k 18:14启动·54/100(acc=3.7%) · eval未拖训练(step~7.8s vs pre-eval 8.11s) · S1/S2重叠闭合(4.1850%)。

> 📋 **#5300 心跳（13:24）· ✅ S1/S2 重叠.npy文档级实测任务闭合（用户令2026-12-07）· **动作**：用户令要求「加载实际.npy缓存，比对shuffle_index和document_index，计算真实交集」→ 新写pretrain/measure_s1s2_overlap_npy.py → 对100个共享分片逐个加载shuffle_index.npy+document_index.npy→解析S1/S2到文档ID→np.intersect1d集合交集 · **结论**：实测重叠=4.1850%(3,749,783/89.6M) · 位置级=文档级(document_index无重复·每样本映射唯一文档ID) · 45 wrapping分片 · 逐类web 1.14%/code 0.07%/math 18.51% · 逐源math_l1 62.2%/math_l3 43.0%/ufw_l1_en_hq 14.2%/en_v1_4 0.08%/code_l3 0.59% · vs #4221旧52.16%→降幅48.0pp(92.0%相对) · **vs旧runtime报告4.8483%的修正**：旧脚本用运行时日志ds_size，7个分片(3 ufw_l1_en_hq+4 ufw_zh)日志ds_size≈实际.npy值的50%→过度wrapping→594,284假阳性重叠 → 新脚本用len(shuffle_index.npy)=实际GPTDataset大小→修正为4.1850% · vs 4.85%理论值：MISMATCH(实测低0.67pp·因7分片实际不wrapping) · shuffle_index+document_index S1/S2一致性验证100% PASS · **交付**：reports/s1s2_overlap_measured_9src_cursor.json(覆盖旧版)+report_s1s2_overlap_measured_9src_cursor_zh.html(22KB)+pretrain/measure_s1s2_overlap_npy.py+pretrain/gen_overlap_report_html.py · **训练状态**：iter 407800/700000·step~7.7s·loss1.484·0NaN/0skip·16GPU(.12 8×100%/75GB)·ckpt=406000 · **下一步**：git提交+push·长跑看护·iter 408000 ckpt+canary·L1eval=410000

> 📦 **#5180~#4730（2026-12-07 09:20~12:30, 重叠实测修正+交付确认）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：S1/S2重叠实测经3次修正(0.0000%→4.8483%→4.1850%)最终定稿4.1850%(#5300) · 旧runtime 4.8483%因7分片ds_size日志值≈实际50%过度wrapping · .npy文档级实测=4.1850%(45 wrapping分片) · 训练长跑健康。

> 📦 **#5050~#4830（2026-12-07 10:18~11:50, 长跑看护7轮心跳 iter 406370→407090）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：训练长跑健康 avg≈7.6-7.7s · 0NaN/0skip · 16GPU全100%/75GB · 内存FLAT(.12~700GB/.29~885GB) · ckpt=406000 · 重叠任务已闭合(4.8483%)。

> 📦 **#4810~#4221（2026-12-06 12:37 ~ 2026-12-07 10:13, 重叠实测+长跑看护35轮心跳 iter 403140→406370）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：S1/S2重叠实测闭合(#4740·4.8483%·52 wrapping分片·vs #4221旧52.2%降幅47.3pp/90.7%相对·与data线4.85%理论MATCH) · 训练长跑健康 avg≈7.7-7.8s · 0NaN/0skip · ckpt=404000→406000 · 9src/120shard/cursor offset部署生效。

> 📦 **#4740~#4730（2026-12-07 09:20~09:44, S1/S2重叠实测修正：0.0000%→4.8483%）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：原脚本第149行未取模+第155行用shard_seq_count(156M)做wrap边界→漏检全部wrapping → 修正用运行时ds_size≈8M复现shim modulo → 4.8483%·52 wrapping分片·后#5300再修正为4.1850%。


> 📦 **#4218~#4201（2026-12-06 08:05~12:30, 12-06白天心跳+拓扑变更+flash A/B+cu129升级+P0-1 packing）** → 已归档 daily-memories/2026-12-06.md。**关键结论**：拓扑变更(.29→.12 rank0)✅ · flash vs fused=噪声级(0.09s/1.1%) · torch2.8.0+cu129升级✅ · P0-1 packing=100%证伪data-blend主因 · blockwise FP8恢复✅ · 冻结配置全合规✅。

> 📦 **#4200~#4196 + #4180 + 7src数据 + 2026-12-03~04 旧令块** → 已归档 daily-memories/2026-12-06.md。**结论**：600k BLOCKED（全部6旋钮穷尽, 根因=DATA BLEND）；P0-1 packing=100% 证伪 data-blend 主因；7src FAIL(7.81s/537k)；code merge 由 pretrain 主动启动(data loop 死锁)；torch 2.9→2.8+cu129 回退完成。

## 进度快照（#15000 · 2026-12-07 23:46）· WAITING=1
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · 05:10 起跑 · iter~412060+/700000 · step avg~7.8s · 0NaN/0skip · ckpt=412000(22:30落盘)·next=414000(~02:50) · 16GPU(.12 8×100%/.29 8×100%/75GB) · eval未拖训练
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令·22:12修复重跑)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json(83KB·npy_document_level) + report_..._zh.html(22KB)
**ETA（口径定稿 2026-12-07 用户令）**：≈ **2027-01-02** · 剩余 289,290 step × 7.8 s ≈ 26.1 天 · 旧口径 `2026-12-25` 作废（已同步 `doc/AGENTS.md` §3.4/§4.4/§8 与 posttrain/vision/data 三线 MEMORY）



**L2 六集 eval @410k（12-07令）**：**🟡 运行中(2/6集完成·humaneval进行中28/100·7pass=25.0%·ETA~00:50·过夜完成)** · gsm8k **DONE@21:06=8.0%(8/100)** · math **DONE@23:19=4.0%(4/100·no_ans=5)** · humaneval运行中(28/100·7pass=25.0%·~50s/prob·ETA~00:50) · L2 autoqueue(PID3208789):CPU bfloat16 mamba ref fallback · pipeline: gsm8k✅→math✅→humaneval(进行中)→mbpp→bbh→mmlu→l2_summary.json · 结果落 /nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/lm_eval_results/hf_iter_410000_l2/ · autoqueue自动续420k+ · **eval未拖训练✅**(16GPU全100%·CPU-only eval)

**L1 eval**：L1 autoqueue(PID3110126) · **410k DONE@19:38:Avg=59.00%**(arc_c37%/arc_e66%/boolq53%/hella41%55%n/obqa27%41%n/piqa78%75%n/sciq86%88%n/wino53%) · 已评380k=58.38%/390k=60.62%/400k=60.50%/410k=59.00% · sleeping300s·等420k ckpt(ETA≈明天16:00)

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 查humaneval是否完成→记录分数·继续等mbpp/bbh/mmlu·查414k ckpt(ETA~02:50)·训练长跑看护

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