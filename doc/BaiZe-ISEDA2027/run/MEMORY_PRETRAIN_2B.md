WAITING: 0 — **🟢 训练长跑健康(iter=416959/700k·loss=1.4414·0NaN·step≈7.7s(7.61-8.22)·16GPU .12 8×100%/75GB·.29 8×97-100%/75GB·ckpt=416000@07:14·next=418000~11:30·next10k=420k~15:50) · L1 autoqueue(PID3110126·19h)等420k · L2 autoqueue(PID3208789·19h)等420k · S1/S2重叠.npy已交付(4.1850%) · 12-07两条用户令均已完成 · ETA~2027-01-02 · 下轮:训练看护·等420k ckpt·L1+L2 autoqueue自动评**


> 📋 **#33300 心跳（09:19）· ✅ 监控轮·训练健康·tb活跃(09:18·1s前)·两autoqueue存活·416k ckpt已落盘** · 训练:.12 rank0 pretrain_launcher+.29 worker · iter=416959/700k(tb实测·lm loss=1.4414·0NaN·step≈7.7s(last20:7.61-8.22))·16GPU(.12 8×100%/75GB·.29 8×97-100%/75GB)·ckpt=416000(07:14)·next=418000(~11:30·1041步×7.7s≈2.2h)·next10k=420k(~15:50·3041步×7.7s≈6.5h) · **L1 410k DONE**:Avg=59.00%·L1 autoqueue(PID3110126·19h):alive·等420k · **L2 410k COMPLETE**:Avg=18.17%·L2 autoqueue(PID3208789·19h):alive·等420k · **S1/S2重叠**:4.1850%(#5300·已交付) · **12-07令状态**:①L2整万ckpt评测=410k已完成(等420k) ②S1/S2重叠实测=已完成(4.1850%) · eval未拖训练✅(step≈7.7s·CPU-only eval) · **ETA**:(700000-416959)×7.7s≈25.2天→~2027-01-02 · **下轮**:训练看护·等420k ckpt落盘·L1+L2 autoqueue自动评

> 📦 **#33200~#33150（2026-12-08 09:03~09:09, 2轮监控心跳 iter 416840→416903·step~7.8s·0NaN·两autoqueue存活·416k ckpt·eval未拖训练）** → 已归档

> 📋 **#33100 心跳（08:56）· ✅ 监控轮·训练健康·tb活跃(08:56·now)·两autoqueue存活·416k ckpt已落盘** · 训练:.12 rank0 torchrun(PID2003902)+.29 worker(ssh PID1995247·master_addr=10.239.2.12) · iter=416788/700k(tb实测·lm loss=1.5873·avg20=1.5205·grad-norm=0.0882·lr=0.001·loss-scale=1.0)·step≈8.03s(last20·wall_time)·0NaN(last1000:415791→416790)·loss-scale无下降 · 16GPU(.12 8×100%/75GB·.29 worker via ssh)·ckpt=416000(07:14)·next=418000(~11:30·1212步×8.03s≈2.7h)·next10k=420k(~15:50·3212步×8.03s≈7.2h) · **L1 410k DONE**:Avg=59.00%·L1 autoqueue(PID3110126·18.7h):alive·等420k · **L2 410k COMPLETE**:gsm8k=8.0%/math=4.0%/humaneval=18.0%/mbpp=0.0%/bbh=57.0%/mmlu=22.0%·**L2 Avg=18.17%**·L2 autoqueue(PID3208789·18.7h):alive·等420k · **S1/S2重叠**:4.1850%(#5300·已交付) · **12-07令状态**:①L2整万ckpt评测=410k已完成(等420k) ②S1/S2重叠实测=已完成(4.1850%) · eval未拖训练✅(step≈8.03s) · **ETA**:(700000-416788)×8.03s≈26.2天→~2027-01-03 · **下轮**:训练看护·等420k ckpt落盘·L1+L2 autoqueue自动评 → 已归档

> 📋 **#33000 心跳（08:48）· ✅ 监控轮·训练健康·tb活跃(08:47·5s前)·两autoqueue存活·416k ckpt已落盘** · 训练:.12 rank0 pretrain_launcher(PID2183974)+.29 worker(torchrun·master_addr=10.239.2.12) · iter=416762/700k(tb实测·lm loss=1.5723·avg20=1.5446·grad-norm avg20=0.1345·lr=0.001·loss-scale=1.0)·step≈7.82s(772步wall_time)·0NaN(last1000:397385→416762)·loss-scale无下降 · 16GPU(.12 8×74-100%/75GB·.29 8×97-100%/75GB)·ckpt=416000(07:14)·next=418000(~11:30·1238步×7.82s≈2.7h)·next10k=420k(~15:50·3238步×7.82s≈7.0h) · **L1 410k DONE**:Avg=59.00%·L1 autoqueue(PID3110126·19h):alive·等420k · **L2 410k COMPLETE**:gsm8k=8.0%/math=4.0%/humaneval=18.0%/mbpp=0.0%/bbh=57.0%/mmlu=22.0%·**L2 Avg=18.17%**·L2 autoqueue(PID3208789·19h):alive·等420k · **S1/S2重叠**:4.1850%(#5300·已交付) · **12-07令状态**:①L2整万ckpt评测=410k已完成(等420k) ②S1/S2重叠实测=已完成(4.1850%) · eval未拖训练✅(step≈7.82s) · **ETA**:(700000-416762)×7.82s≈25.6天→~2027-01-03 · **下轮**:训练看护·等420k ckpt落盘·L1+L2 autoqueue自动评 → 已归档

> 📦 **#32900~#32600（2026-12-08 08:20~08:44, 4轮监控心跳 iter 416510→416689·step~7.75-7.89s·0NaN·两autoqueue存活·416k ckpt·eval未拖训练）** → 已归档

> 📋 **#32800 心跳（08:39）· ✅ 监控轮·训练健康·tb活跃(08:39·1s前)·两autoqueue存活·416k ckpt已落盘** · 训练:.12 rank0 pretrain_launcher+torchrun(PID2003902)+.29 worker · iter=416661/700k(tb实测·lm loss=1.499·avg20=1.5264·grad-norm avg20=0.1025·lr=0.001·loss-scale=1.0)·step≈7.86s(last20·wall_time)·0NaN(last1000) · 16GPU(.12 8×96-100%/75GB·.29 worker via ssh)·ckpt=416000(07:14)·next=418000(~11:30·1339步×7.86s≈2.9h)·next10k=420k(~15:50·3339步×7.86s≈7.3h) · **L1 410k DONE**:Avg=59.00%·L1 autoqueue(PID3110126·18.4h):alive·等420k · **L2 410k COMPLETE**:gsm8k=8.0%/math=4.0%/humaneval=18.0%/mbpp=0.0%/bbh=57.0%/mmlu=22.0%·**L2 Avg=18.17%**·L2 autoqueue(PID3208789·18.4h):alive·等420k · **S1/S2重叠**:4.1850%(#5300·已交付) · **12-07令状态**:①L2整万ckpt评测=410k已完成(等420k) ②S1/S2重叠实测=已完成(4.1850%) · eval未拖训练✅(step≈7.86s) · **ETA**:(700000-416661)×7.86s≈25.1天→~2027-01-02 · **下轮**:训练看护·等420k ckpt落盘·L1+L2 autoqueue自动评 → 已归档

> 📋 **#32750 心跳（08:32）· ✅ 监控轮·训练健康·tb活跃(08:32·now)·两autoqueue存活·416k ckpt已落盘** · 训练:.12 rank0 pretrain_launcher(PID2130279)+.29 worker · iter=416630/700k(tb实测·lm loss=1.5483·avg20=1.5488·grad-norm=0.0879·lr=0.001·loss-scale=1.0)·step≈7.71s(last20)·0NaN(last1000) · 16GPU(.12 8×96-100%/75GB·.29 8×96-100%/75GB)·ckpt=416000(07:14)·next=418000(~11:25·1370步×7.71s≈2.9h)·next10k=420k(~15:45·3370步×7.71s≈7.2h) · **L1 410k DONE**:Avg=59.00%·L1 autoqueue(PID3110126·18.3h):alive·sleeping300s·等420k · **L2 410k COMPLETE**:gsm8k=8.0%/math=4.0%/humaneval=18.0%/mbpp=0.0%/bbh=57.0%/mmlu=22.0%·**L2 Avg=18.17%**·L2 autoqueue(PID3208789·18.3h):alive·sleeping300s·等420k · **S1/S2重叠**:4.1850%(#5300·已交付) · **12-07令状态**:①L2整万ckpt评测=410k已完成(等420k) ②S1/S2重叠实测=已完成(4.1850%) · eval未拖训练✅(step≈7.71s) · **ETA**:(700000-416630)×7.71s≈25.3天→~2027-01-02 · **下轮**:训练看护·等420k ckpt落盘·L1+L2 autoqueue自动评 → 已归档

> 📋 **#32700 心跳（08:27）· ✅ 监控轮·训练健康·tb活跃(08:26·now)·两autoqueue存活·416k ckpt已落盘** · 训练:.12 rank0 pretrain_launcher(PID2130279)+.29 worker · iter=416563/700k(tb实测·lm loss=1.5264·avg20=1.5465·grad-norm avg20=0.1405·lr=0.001·loss-scale=1.0)·step≈7.9s·0NaN(last1000:415564→416563) · 16GPU(.12 8×100%/75GB·.29 8×77-95%/75GB)·ckpt=416000(07:14)·next=418000(~11:40·1437步×7.9s≈3.2h)·next10k=420k(~16:00·3437步×7.9s≈7.5h) · **L1 410k DONE**:Avg=59.00%·L1 autoqueue(PID3110126·18.2h):alive·sleeping300s·等420k · **L2 410k COMPLETE**:gsm8k=8.0%/math=4.0%/humaneval=18.0%/mbpp=0.0%/bbh=57.0%/mmlu=22.0%·**L2 Avg=18.17%**·L2 autoqueue(PID3208789·18.2h):alive·sleeping300s·等420k · **S1/S2重叠**:4.1850%(#5300·已交付) · **12-07令状态**:①L2整万ckpt评测=410k已完成(等420k) ②S1/S2重叠实测=已完成(4.1850%) · eval未拖训练✅(step≈7.9s) · **ETA**:(700000-416563)×7.9s≈25.9天→~2027-01-03 · **下轮**:训练看护·等420k ckpt落盘·L1+L2 autoqueue自动评 → 已归档

> 📋 **#32650 心跳（08:23）· ✅ 监控轮·训练健康·tb活跃(08:23·now)·两autoqueue存活·416k ckpt已落盘** · 训练:.12 rank0 pretrain_launcher(PID2130279)+.29 worker · iter=416536/700k(tb实测·lm loss=1.5832·avg20=1.5197·grad=0.8624·lr=0.001·loss-scale=1.0)·step≈7.91s(last10)·0NaN(last1000) · 16GPU(.12 8×95-100%/75GB·.29 8×92-100%/75GB)·ckpt=416000(07:14)·next=418000(~11:35·1464步×7.91s≈3.2h)·next10k=420k(~15:55·3464步×7.91s≈7.6h) · **L1 410k DONE**:Avg=59.00%·L1 autoqueue(PID3110126·18h):alive·sleeping300s·等420k · **L2 410k COMPLETE**:gsm8k=8.0%/math=4.0%/humaneval=18.0%/mbpp=0.0%/bbh=57.0%/mmlu=22.0%·**L2 Avg=18.17%**·L2 autoqueue(PID3208789·18h):alive·sleeping300s·等420k · **S1/S2重叠**:4.1850%(#5300·已交付) · **12-07令状态**:①L2整万ckpt评测=410k已完成(等420k) ②S1/S2重叠实测=已完成(4.1850%) · eval未拖训练✅(step≈7.91s) · **ETA**:(700000-416536)×7.91s≈25.9天→~2027-01-03 · **下轮**:训练看护·等420k ckpt落盘·L1+L2 autoqueue自动评 → 已归档

> 📦 **#32600 心跳（08:20）· ✅ 监控轮·训练健康·worker log活跃(08:20·now)·两autoqueue存活·416k ckpt已落盘** · 训练:.12 rank0 pretrain_launcher(~35h alive)+.29 worker(torchrun PID3337202) · iter=416510/700k(worker log实测·lm loss=1.5227·step≈7.75s·lr=0.001·grad=0.081)·0NaN·0skip · 16GPU(.12 8×95-100%/75GB·.29 8×97-100%/75GB)·ckpt=416000(07:14)·next=418000(~11:30·1490步×7.75s≈3.2h)·next10k=420k(~15:50·3490步×7.75s≈7.5h) · **L1 410k DONE**:Avg=59.00%·L1 autoqueue(PID3110126):alive·sleeping300s·等420k · **L2 410k COMPLETE**:gsm8k=8.0%/math=4.0%/humaneval=18.0%/mbpp=0.0%/bbh=57.0%/mmlu=22.0%·**L2 Avg=18.17%**·L2 autoqueue(PID3208789):alive·sleeping300s·等420k · **S1/S2重叠**:4.1850%(#5300·已交付) · **12-07令状态**:①L2整万ckpt评测=410k已完成(等420k) ②S1/S2重叠实测=已完成(4.1850%) · eval未拖训练✅(step≈7.75s) · **ETA**:(700000-416510)×7.75s≈25.4天→~2027-01-02 · **下轮**:训练看护·等420k ckpt落盘·L1+L2 autoqueue自动评 → 已归档

> 📦 **#31900~#31500（2026-12-08 07:33~08:03, 4轮监控心跳 iter 416166→416378·step~7.77-7.84s·0NaN·两autoqueue存活·416k ckpt·eval未拖训练）** → 已归档

> 📋 **#30500 心跳（07:26）· ✅ 监控轮·训练健康·tb活跃(07:26·now)·两autoqueue存活·416k ckpt已落盘** · 训练:.12 rank0+.29 8×97-100% worker · iter=416092/700k(tb实测·lm loss=1.5249·avg20=1.5193·grad-norm avg20=0.0948·loss-scale=1.0·lr=0.001)·step≈7.814s(last39步)·0NaN(last1000) · 16GPU(.12 8×97-100%/75GB·.29 8×97-100%/75GB)·ckpt=416000(07:14)·next=418000(~07:43·1908步×7.81s≈4.1h?不·~244步×7.81s≈32min)·next10k=420k(~15:55·3908步×7.81s≈8.5h) · tb_logs活跃(mtime=07:25·now) · **L1 410k DONE**:Avg=59.00%·L1 autoqueue(PID3110126·17h):alive·等420k · **L2 410k COMPLETE**:gsm8k=8.0%/math=4.0%/humaneval=18.0%/mbpp=0.0%/bbh=57.0%/mmlu=22.0%·**L2 Avg=18.17%**·L2 autoqueue(PID3208789·17h):alive·等420k · **S1/S2重叠**:4.1850%(#5300·已交付) · **12-07令状态**:①L2整万ckpt评测=410k已完成(等420k) ②S1/S2重叠实测=已完成(4.1850%) · eval未拖训练✅(step≈7.81s) · **ETA**:700k-416092=283908步×7.81s≈25.7天→~2027-01-03 · **下轮**:训练看护·等420k ckpt落盘·L1+L2 autoqueue自动评

> 📦 **#30350~#29600（2026-12-08 07:00~07:15, 5轮监控心跳 iter 415883→416026·step~7.69-7.91s·0NaN·两autoqueue存活·416k ckpt落盘·eval未拖训练）** → 已归档

> 📦 **#29400~#28800（2026-12-08 06:47~07:00, 2轮监控心跳 iter 415797→415883·step~7.82-7.85s·0NaN·两autoqueue存活·eval未拖训练）** → 已归档

> 📋 **#28400 心跳（06:28）· ✅ 监控轮·训练健康·tb活跃(06:28·now)·两autoqueue存活** · 训练:pretrain_launcher PID2130279(.12 rank0·~25h alive)+.29 worker · iter=415681/700k(tb实测·loss=1.4779·grad=0.0835·lr=0.001·loss-scale=1.0)·step≈7.74s(20步采样)·0NaN(451460步·0个>100/NaN)·16GPU(.12 8×97-100%/75GB·.29 7×100%+GPU4 0%瞬态/75GB)·ckpt=414000(02:52)·next=416000(~07:08·319步×7.74s≈41min)·next10k=420k(~15:30) · tb_logs活跃(mtime=06:28·now) · **L1 410k DONE**:Avg=59.00%·L1 autoqueue(PID3110126·16h):alive·等420k · **L2 410k COMPLETE**:gsm8k=8.0%/math=4.0%/humaneval=18.0%/mbpp=0.0%/bbh=57.0%/mmlu=22.0%·**L2 Avg=18.17%**·L2 autoqueue(PID3208789·16h):alive·等420k · **S1/S2重叠**:4.1850%(#5300·已交付) · **12-07令状态**:①L2整万ckpt评测=410k已完成(等420k) ②S1/S2重叠实测=已完成(4.1850%) · eval未拖训练✅(step≈7.74s) · **ETA**:700k-415681=284319步×7.74s≈25.5天→~2027-01-02 · **下轮**:训练看护·等416k/420k ckpt·L1+L2 autoqueue自动评
> 📦 **#28200~#26200（2026-12-08 05:15~06:25, 6轮监控心跳 iter 415076→415681·step~7.64-7.92s·0NaN·两autoqueue存活·eval未拖训练）** → 已归档

> 📋 **#19000 心跳（01:45）· ✅ 监控轮·训练健康·MBPP/BBH并行运行中·ETA~02:40** · 训练:iter=413493/700k(tb确认·loss=1.5556)·step~7.8s·0NaN·16GPU(79-100%/75GB)·next=414000(~02:51) · **L2 410k**:gsm8k=8.0%·math=4.0%·humaneval=18.0%·mbpp:39/100=0%·bbh:43/100 acc=46.5%·ETA~02:40 · eval未拖训练

> 📦 **#16700~#11400（2026-12-07 20:21~00:48, 长跑看护11轮心跳 iter 411000→413200·L2 gsm8k/math/humaneval完成·mbpp启动）** → 关键结论：训练长跑健康 avg≈7.8-7.9s · 0NaN/0skip · ckpt=410000→412000(22:30) · L2 gsm8k DONE=8.0%(21:06)·math DONE=4.0%(23:19)·**humaneval DONE=18.0%(00:44)**·mbpp启动(00:44) · eval未拖训练 · overlap.npy修复(22:12·4.8483%→4.1850%)

> 📦 **#10950~#8950（2026-12-07 18:25~19:41, 长跑看护12轮心跳 iter 410120→410710·L1 410k完成·L2 gsm8k运行中）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：训练长跑健康 avg≈7.7-7.8s · 0NaN/0OOM · ckpt=410000 · L1 410k Avg=59.00%(19:38完成) · L2 gsm8k启动(18:14)·54/100(acc=3.7%)·ETA~21:08 · eval未拖训练。

> 📦 **#10950~#6500（2026-12-07 15:40~19:41, 长跑看护+L1 410k完成+L2 gsm8k启动·iter 408850→410750）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：训练长跑健康 avg≈7.7-7.8s · 0NaN/0OOM · ckpt=408000→410000(18:10落盘) · L1 410k Avg=59.00%(19:38完成) · L2 gsm8k 18:14启动·54/100(acc=3.7%) · eval未拖训练(step~7.8s vs pre-eval 8.11s) · S1/S2重叠闭合(4.1850%)。

> 📋 **#5300 心跳（13:24）· ✅ S1/S2 重叠.npy文档级实测任务闭合（用户令2026-12-07）· **动作**：用户令要求「加载实际.npy缓存，比对shuffle_index和document_index，计算真实交集」→ 新写pretrain/measure_s1s2_overlap_npy.py → 对100个共享分片逐个加载shuffle_index.npy+document_index.npy→解析S1/S2到文档ID→np.intersect1d集合交集 · **结论**：实测重叠=4.1850%(3,749,783/89.6M) · 位置级=文档级(document_index无重复·每样本映射唯一文档ID) · 45 wrapping分片 · 逐类web 1.14%/code 0.07%/math 18.51% · 逐源math_l1 62.2%/math_l3 43.0%/ufw_l1_en_hq 14.2%/en_v1_4 0.08%/code_l3 0.59% · vs #4221旧52.16%→降幅48.0pp(92.0%相对) · **vs旧runtime报告4.8483%的修正**：旧脚本用运行时日志ds_size，7个分片(3 ufw_l1_en_hq+4 ufw_zh)日志ds_size≈实际.npy值的50%→过度wrapping→594,284假阳性重叠 → 新脚本用len(shuffle_index.npy)=实际GPTDataset大小→修正为4.1850% · vs 4.85%理论值：MISMATCH(实测低0.67pp·因7分片实际不wrapping) · shuffle_index+document_index S1/S2一致性验证100% PASS · **交付**：reports/s1s2_overlap_measured_9src_cursor.json(覆盖旧版)+report_s1s2_overlap_measured_9src_cursor_zh.html(22KB)+pretrain/measure_s1s2_overlap_npy.py+pretrain/gen_overlap_report_html.py · **训练状态**：iter 407800/700000·step~7.7s·loss1.484·0NaN/0skip·16GPU(.12 8×100%/75GB)·ckpt=406000 · **下一步**：git提交+push·长跑看护·iter 408000 ckpt+canary·L1eval=410000

> 📦 **#5180~#4730（2026-12-07 09:20~12:30, 重叠实测修正+交付确认）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：S1/S2重叠实测经3次修正(0.0000%→4.8483%→4.1850%)最终定稿4.1850%(#5300) · 旧runtime 4.8483%因7分片ds_size日志值≈实际50%过度wrapping · .npy文档级实测=4.1850%(45 wrapping分片) · 训练长跑健康。

> 📦 **#5050~#4830（2026-12-07 10:18~11:50, 长跑看护7轮心跳 iter 406370→407090）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：训练长跑健康 avg≈7.6-7.7s · 0NaN/0skip · 16GPU全100%/75GB · 内存FLAT(.12~700GB/.29~885GB) · ckpt=406000 · 重叠任务已闭合(4.8483%)。

> 📦 **#4810~#4221（2026-12-06 12:37 ~ 2026-12-07 10:13, 重叠实测+长跑看护35轮心跳 iter 403140→406370）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：S1/S2重叠实测闭合(#4740·4.8483%·52 wrapping分片·vs #4221旧52.2%降幅47.3pp/90.7%相对·与data线4.85%理论MATCH) · 训练长跑健康 avg≈7.7-7.8s · 0NaN/0skip · ckpt=404000→406000 · 9src/120shard/cursor offset部署生效。

> 📦 **#4740~#4730（2026-12-07 09:20~09:44, S1/S2重叠实测修正：0.0000%→4.8483%）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：原脚本第149行未取模+第155行用shard_seq_count(156M)做wrap边界→漏检全部wrapping → 修正用运行时ds_size≈8M复现shim modulo → 4.8483%·52 wrapping分片·后#5300再修正为4.1850%。


> 📦 **#4218~#4201（2026-12-06 08:05~12:30, 12-06白天心跳+拓扑变更+flash A/B+cu129升级+P0-1 packing）** → 已归档 daily-memories/2026-12-06.md。**关键结论**：拓扑变更(.29→.12 rank0)✅ · flash vs fused=噪声级(0.09s/1.1%) · torch2.8.0+cu129升级✅ · P0-1 packing=100%证伪data-blend主因 · blockwise FP8恢复✅ · 冻结配置全合规✅。

> 📦 **#4200~#4196 + #4180 + 7src数据 + 2026-12-03~04 旧令块** → 已归档 daily-memories/2026-12-06.md。**结论**：600k BLOCKED（全部6旋钮穷尽, 根因=DATA BLEND）；P0-1 packing=100% 证伪 data-blend 主因；7src FAIL(7.81s/537k)；code merge 由 pretrain 主动启动(data loop 死锁)；torch 2.9→2.8+cu129 回退完成。

## 进度快照（#33300 · 2026-12-08 09:19）· WAITING=0
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · iter≈416959/700000 · loss=1.4414 · 0NaN · step≈7.7s · ckpt=416000(07:14)·next=418000(~11:30)·next10k=420k(~15:50) · 16GPU(.12 8×100%/75GB·.29 8×97-100%/75GB) · eval未拖训练
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令·22:12修复重跑)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json(83KB·npy_document_level) + report_..._zh.html(22KB)
**ETA（口径定稿 2026-12-07 用户令）**：≈ **2027-01-03** · 剩余 ~283,097 step × 7.8 s ≈ 25.7 天 · 旧口径 `2026-12-25` 作废（已同步 `doc/AGENTS.md` §3.4/§4.4/§8 与 posttrain/vision/data 三线 MEMORY）



**L2 六集 eval @410k（12-07令）**：**✅ 全部完成·L2 Avg=18.17%** · gsm8k=8.0% · math=4.0% · humaneval=18.0% · mbpp=0.0% · bbh=57.0%(boolean_expressions) · **mmlu=22.0%(logit-lens·22/100)** · **MMLU修复**:旧generation脚本pred=None(Mamba2 CPU退化生成)→新logit-lens脚本(读A/B/C/D logits·forward pass only·~1-2s/item·2分钟完成) · 结果落 /nas_train/.../lm_eval_results/hf_iter_410000_l2/ · **eval未拖训练✅**(step≈7.8-8.1s·CPU-only eval) · L2 autoqueue(PID3208789) sleeping·等420k ckpt(ETA~16:00)

**L1 eval**：L1 autoqueue(PID3110126) · **410k DONE@19:38:Avg=59.00%** · 已评380k=58.38%/390k=60.62%/400k=60.50%/410k=59.00% · sleeping300s·等420k ckpt(ETA≈明天16:00)

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 训练看护·等420k ckpt(~15:30)·L1+L2 autoqueue自动评(MMLU用logit-lens)

---

> 📦 #4150~#4085（2026-12-03~05, 600k 专项 21 轮调研+P0-P4 实验+看护心跳 iter 390610→410920）→ daily-memories/2026-12-{02,03,04,05}.md
> 📦 #4084~#3904（2026-12-02~03, ~100 rounds read-only monitoring iter 390610→405560 · 390k eval 60.62% · 400k eval 60.50%）→ daily-memories/2026-12-0{2,3}.md

> 📋 **2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施** — data 线已接管 Decay 计划书维护与数据准备。pretrain 职责：S2 训练健康 + D1/D2 训练参数执行（LR/CP/eval）。数据管线由 data 负责，pretrain 只读引用。

> 📦 LR Schedule 修正讨论(#3825) + D2 packing 审阅(#3833) + D1+D2 计划书审阅(#3791) + S2切换Runbook → 已归档 daily-memories/2026