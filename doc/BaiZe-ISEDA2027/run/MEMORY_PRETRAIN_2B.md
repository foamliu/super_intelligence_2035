WAITING: 0 — **🟢 训练长跑健康(iter≈429350/700k·step≈7.86s·0NaN·0skip·16GPU全活(.12 7卡100%+GPU0瞬0/.29 95-100%)·ckpt=428000(09:24)·next=430000(~13:46)·next10k=430k·L1 420k=59.38%·L2 420k=21.0%(gsm8k4/math4/he24/mbpp2/bbh64/mmlu28)·L1autoqueue(.12 PID3110126 1d22h)+L2autoqueue(.12 PID1025597 10h44m)alive等430k·.29 torchrun alive·disk 24T(89%)·cursor offset verified·S1S2 overlap实测4.848%·ETA~2027-01-03(24.7d)·下轮:训练看护·等430k(~13:46)→L1+L2 eval**

> 📋 **#74350 心跳（12:20）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈429350/700k(step 7.71-8.04s avg~7.86s·~923TFLOP/s/GPU·0NaN·0skip·16GPU全活.12 8卡75GB[7卡100%·GPU0瞬0%]/.29 8卡75GB 95-100%) · torchrun PID2003902 rank0(master_addr=10.239.2.12)·train.sh PID1987411(etime 2d07h07m)·.29 pretrain_launcher alive(41 procs) · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json verified · ckpt=428000(09:24·save-interval=2000)·next=430000(~13:46·ETA~1h26m)·next10k=430k · L2 autoqueue(PID1025597·alive 10h44m·skip 410k/420k done)·L1 autoqueue(PID3110126·alive 1d22h·done 420k)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅·vs旧52.2%↓90.7%) · canary r1 PASS(12-08 15:25·overlap 4.185%实测确认offset生效) · eval未拖训练✅ · NCCL NVLS warnings=harmless · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:训练看护·等430k(~13:46)→L1+L2 eval

> 📋 **#74100 心跳（12:13）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈429290/700k(step 7.71-8.04s avg~7.86s·~923TFLOP/s/GPU·0NaN·0skip·16GPU全活.12 8卡96-100%/.29 8卡98-100%) · torchrun PID2003902 rank0(master_addr=10.239.2.12)·train.sh PID1987411(etime 2d07h)·.29 torchrun PID3337202 alive · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json verified · ckpt=428000(09:24·save-interval=2000)·next=430000(~13:46·ETA~1h33m)·next10k=430k · L2 autoqueue(PID1025597·alive 10h35m)·L1 autoqueue(PID3110126·alive 1d22h)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅·vs旧52.2%↓90.7%) · canary r1 PASS(12-08 15:25·overlap 4.185%实测确认offset生效) · eval未拖训练✅ · NCCL NVLS warnings=harmless · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:训练看护·等430k(~13:46)→L1+L2 eval → 已归档

> 📋 **#73700 心跳（12:05）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈429230/700k(step 7.78-8.04s avg~7.85s·~922TFLOP/s/GPU·0NaN·0skip·16GPU全活.12 8卡94-100%/.29 8卡0-100%[GPU0瞬0余97-100]) · torchrun PID2003902 rank0(master_addr=10.239.2.12)·train.sh PID1987411(etime 2d06h55m)·.29 torchrun alive · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json verified · ckpt=428000(09:24·save-interval=2000)·next=430000(~13:45·ETA~1h40m)·next10k=430k · L2 autoqueue(PID1025597·alive 10h27m)·L1 autoqueue(PID3110126·alive 1d21h53m)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅·vs旧52.2%↓90.7%) · eval未拖训练✅ · NCCL NVLS warnings=harmless · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:训练看护·等430k(~13:45)→L1+L2 eval → 已归档

> 📋 **#73400 心跳（11:51）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈429130/700k(step 7.74-7.96s avg~7.85s·~925TFLOP/s/GPU·0NaN·0skip·16GPU全活.12 8卡92-100%/.29 8卡100%) · torchrun PID2003902 rank0(master_addr=10.239.2.12)·train.sh PID1987411(etime 2d06h44m)·.29 torchrun PID3337202 alive · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json verified(on torchrun env) · ckpt=428000(09:24·save-interval=2000)·next=430000(~13:45·ETA~1h54m)·next10k=430k · L2 autoqueue(PID1025597·alive)·L1 autoqueue(PID3110126·alive)·等430k · L2 trend:410k=18.17%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅·vs旧52.2%↓90.7%) · eval未拖训练✅ · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:训练看护·等430k(~13:45)→L1+L2 eval → 已归档

> 📋 **#73260 心跳（11:48）· ✅ 监控轮·训练健康·清理.29 stale L1 dup** · iter≈429100/700k(step 7.68-8.10s avg~7.85s·0NaN·0skip·16GPU全活) · 清理:.29 stale L1 autoqueue dup(PID266505·4d6h)已kill · 两autoqueue alive等430k · eval未拖训练✅ → 已归档

> 📋 **#73100 心跳（11:40）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈429040/700k(step~7.85s·0NaN·0skip·16GPU全活) · 两autoqueue alive等430k · eval未拖训练✅ → 已归档

> 📋 **#72950 心跳（11:34）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈429030/700k(step~7.85s·0NaN·0skip·16GPU全活) · 两autoqueue alive等430k · eval未拖训练✅ → 已归档

> 📋 **#72700 心跳（11:30）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈429000/700k(step 7.68-7.88s avg~7.79s·~931TFLOP/s/GPU·0NaN·0skip·16GPU全活) · ckpt=428000(09:24)·next=430000(~13:42) · 两autoqueue alive等430k · eval未拖训练✅ → 已归档

> 📋 **#72400 心跳（11:25）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈428925/700k(step 7.60-8.10s avg~7.85s·~925TFLOP/s/GPU·0NaN·0skip·16GPU全活) · ckpt=428000(09:24)·next=430000(~13:46) · eval未拖训练✅ → 已归档

> 📋 **#72100 心跳（11:16）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈428880/700k(step 7.60-8.33s avg~7.85s·~925TFLOP/s/GPU·0NaN·0skip·16GPU全活.12 8卡97-100%/.29 8卡96-100%) · ckpt=428000(09:24)·next=430000(~13:50) · eval未拖训练✅ → 已归档

> 📋 **#71230 心跳（10:53）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈428680/700k(step 7.65-8.33s avg~7.86s·~920TFLOP/s/GPU·0NaN·0skip·16GPU全活.12 8卡98-100%/.29 8卡83-93%) · train.sh PID1987411(etime 2d05:41m)·torchrun PID2003902 rank0(master_addr=.12) · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json verified · ckpt=428000(09:24)·next=430000(~13:48·ETA~2.9h)·next10k=430k · L2 autoqueue(PID1025597·alive 9h14m·skip 410k/420k done)·L1 autoqueue(PID3110126·alive 1d20h40m·done 420k)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅·vs旧52.2%↓90.7%) · eval未拖训练✅ · NCCL NVLS warnings=harmless · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:训练看护·等430k(~13:48)→L1+L2 eval → 已归档

> 📋 **#70970 心跳（10:48）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈428640/700k(step~7.88s·0NaN·0skip·16GPU全活.12 8卡88-100%/.29 8卡14-100%) · train.sh PID1987411(etime 2d05h38m)·torchrun PID2003902 rank0(master_addr=.12) · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json verified · ckpt=428000(09:24)·next=430000(~13:47·ETA~3h)·next10k=430k · L2 autoqueue(PID1025597·alive 9h10m·skip 410k/420k done)·L1 autoqueue(PID3110126·alive 1d20h37m·done 420k)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅·vs旧52.2%↓90.7%) · eval未拖训练✅ · NCCL NVLS warnings=harmless · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:训练看护·等430k(~13:47)→L1+L2 eval → 已归档

> 📋 **#70700 心跳（10:44）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈428610/700k(step~7.85s·0NaN·0skip·16GPU全活.12 8卡100%/.29 8卡100%) · train.sh PID1987411·torchrun PID2003902 rank0(master_addr=.12) · ckpt=428000(09:24)·next=430000(~13:47)·等430k · eval未拖训练✅ → 已归档

> 📋 **#70440 心跳（10:39）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈428570/700k(step~7.85s·0NaN·16GPU全活.12 8卡70-100%/.29 8卡96-100%) · train.sh PID1987411(etime 2d05h29m)·torchrun PID2003902 rank0(master_addr=.12) · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json verified · ckpt=428000(09:24)·next=430000(~13:45·ETA~3.1h)·next10k=430k · L2 autoqueue(PID1025597·alive 9h01m·skip 410k/420k done)·L1 autoqueue(PID3110126·alive 1d20h27m·done 420k)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅·vs旧52.2%↓90.7%) · eval未拖训练✅ · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:训练看护·等430k(~13:45)→L1+L2 eval → 已归档

> 📋 **#70200 心跳（10:36）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈428530/700k(step~7.85s·0NaN·16GPU全活.12 8卡96-100%/.29 8卡97-100%) · ckpt=428000(09:24)·next=430000(~13:45) · L2 autoqueue alive·L1 autoqueue alive·等430k · eval未拖训练✅ → 已归档

> 📋 **#69900 心跳（10:24）· ✅ 监控轮·训练健康·两autoqueue alive等430k** → 已归档

> 📋 #69600 心跳（10:18）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档
> 📋 #69300 心跳（10:12）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📋 **#69000 心跳（10:02）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈428290/700k(step 7.61-8.27s avg~7.8s·~930TFLOP/s/GPU·16GPU全活.12 8卡97-100%) · train.sh PID1987411(etime 2d04h)·torchrun PID2003902 rank0 · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json verified · ckpt=428000(09:24)·next=430000(~13:40·ETA~3.6h)·next10k=430k · L2 autoqueue(PID1025597·alive 8h24m)·L1 autoqueue(PID3110126·alive 1d19h51m)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅·vs旧52.2%↓90.7%·web2.79%/code0.07%/math18.51%) · eval未拖训练✅ · NCCL NVLS warnings=harmless · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:训练看护·等430k(~13:40)→L1+L2 eval → 已归档

> 📋 **#68700 心跳（09:58）** → 已归档

> 📋 **#68400 心跳（09:52）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈428215/700k(step 7.63-8.06s avg~7.8s·~930TFLOP/s/GPU·16GPU全活.12 8卡95-100%) · train.sh PID1987411·torchrun PID2003902 rank0 · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json verified · ckpt=428000(09:24)·next=430000(~13:50·ETA~4h)·next10k=430k · L2 autoqueue(PID1025597·alive 8h13m)·L1 autoqueue(PID3110126·alive 1d19h40m)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · eval未拖训练✅ · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:训练看护·等430k(~13:50)→L1+L2 eval

> 📋 **#68100 心跳（09:44）· ✅ 监控轮·训练健康·两autoqueue alive等430k** → 已归档

> 📋 **#67800 心跳（09:37）· ✅ 监控轮·训练健康·两autoqueue alive等430k** → 已归档

> 📋 **#67500 心跳（09:28）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈428200/700k(step 7.61-8.61s avg~7.9s·~920TFLOP/s/GPU·16GPU全活.12 8卡96-100%/.29 8卡82-100%) · train.sh PID1987411(etime 2d04h)·torchrun PID2003902 rank0 · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json verified · ckpt=428000(09:23)·next=430000(~13:30)·next10k=430k · L2 autoqueue(PID1025597·alive 7h49m)·L1 autoqueue(PID3110126·alive 1d19h)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · eval未拖训练✅ · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:训练看护·等430k(~13:30)→L1+L2 eval → 已归档

> 📋 **#67800 心跳（09:33）· ✅ 监控轮·训练健康·两autoqueue alive等430k** → 已归档

> 📋 #67200 心跳（09:18）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📋 #66900 心跳（09:13）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📋 #66000 心跳（09:00）· ✅ 监控轮 iter≈427840·step~7.9s·两autoqueue存活等430k → 已归档

> 📋 #65700~#65400 心跳（08:52~08:57，监控轮 iter≈427700~427800·step~7.9s·0NaN·两autoqueue存活等430k） → 已归档

> 📋 **#65100 心跳（08:48）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter=427680/700k(loss~1.499·0NaN·16GPU全活.12 96-100%·ckpt=426000·next=428000~09:25·next10k=430k~13:50) · L2 autoqueue(PID1025597·alive 7h07m)·L1 autoqueue(PID3110126·alive 1d18h) · disk 24T(89%) · **下轮**:训练看护·等430k(~13:50)→L1+L2 eval → 已归档

> 📦 #64800 心跳（08:42）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档 · 16GPU全活(.12 8卡96-100%·.29 8卡97-100%) · train.sh PID1987411(etime 2d03h31m)·torchrun PID2003902 rank0 · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json 已验证 · ckpt=426000·next=428000(~09:25)·next10k=430k(~13:50) · L2 autoqueue(PID1025597·alive)·L1 autoqueue(PID3110126·alive)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · eval未拖训练✅ · disk 24T(89%) · **下轮**:训练看护·等430k(~13:50)→L1+L2 eval

> 📋 **#63900 心跳（08:28）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈428000/700k(step 7.82-8.28s·0NaN·920TFLOP/s/GPU) · 16GPU全活(.12 8卡100%·.29 8卡95-100%) · train.sh PID1987411(etime 2d03h)·torchrun PID2003902 rank0 · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json 已验证 · ckpt=426000(05:01)·next=428000(即将落盘~09:25)·next10k=430k(~14:00) · L2 autoqueue(PID1025597·alive 06h50m)·L1 autoqueue(PID3110126·alive 1d18h)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · eval未拖训练✅ · disk 24T(89%) · **下轮**:训练看护·等430k(~14:00)→L1+L2 eval → 已归档

> 📋 **#63600 心跳（08:21）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈427900/700k(step 7.89s avg·0NaN·loss~1.50) · 16GPU全活(.12 8卡42-100%·.29 8卡91-100%) · train.sh PID1987411(etime 2d03h)·torchrun PID2003902 rank0 · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json 已验证 · ckpt=426000(05:01)·next=428000(~09:25)·next10k=430k(~14:00) · L2 autoqueue(PID1025597·alive)·L1 autoqueue(PID3110126·alive)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · eval未拖训练✅ · disk 24T(89%) · **下轮**:训练看护·等430k(~14:00)→L1+L2 eval → 已归档

> 📋 **#63300 心跳（08:16）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈427700/700k(step 7.71-8.02s·0NaN·loss~1.50) · 16GPU全活(.12 8卡88-100%·.29 8卡95-100%) · train.sh PID1987411(etime 2d03h)·torchrun PID2003902 rank0 · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json 已验证 · ckpt=426000(05:01)·next=428000(~09:25)·next10k=430k(~14:00) · L2 autoqueue(PID1025597·alive 06h38m)·L1 autoqueue(PID3110126·alive 1d18h)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · eval未拖训练✅ · disk 24T(89%) · **下轮**:训练看护·等430k(~14:00)→L1+L2 eval → 已归档

> 📋 **#62900 心跳（08:08）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈427500/700k(master.log step 7.65-8.20s·0NaN·~917TFLOP/s/GPU) · 16GPU全活(.12 8卡49-100%) · train.sh PID1987411·torchrun PID2003902 rank0 · BLEND_CURSOR_OFFSETS_JSON=cursor_offsets_350k_120shard.json 已验证 · ckpt=426000(05:01)·next=428000(~09:25)·next10k=430k(~14:00) · L2 autoqueue(PID1025597·alive)·L1 autoqueue(PID3110126·alive)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · eval未拖训练✅ · disk 24T(89%) · **下轮**:训练看护·等430k(~14:00)→L1+L2 eval → 已归档

> 📦 #62700 心跳（08:05）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档
> 📦 #61600 心跳（07:42）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #61300 心跳（07:37）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #60700 心跳（07:30）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #60500 心跳（07:25）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #60300 心跳（07:23）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档
> 📦 #59900 心跳（07:15）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #59700 心跳（07:10）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #59500 心跳（07:08）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #58600 心跳（06:50）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #58200 心跳（06:41）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #58000 心跳（06:37）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档
> 📦 #57600 心跳（06:31）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #57400 心跳（06:29）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #56900 心跳（06:22）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #56700 心跳（06:19）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #56600 心跳（06:17）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #56500 心跳（06:18）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #56000 心跳（06:00）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #55900 心跳（05:55）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档
> 📦 #55700 心跳（05:51）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档
> 📦 #55500 心跳（05:46）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档
> 📦 #55400 心跳（05:41）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #55300 心跳（05:38）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档
> 📦 #55000 心跳（05:29）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #54800 心跳（05:22）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #54700 心跳（05:14）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #54500 心跳（05:06）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #54400 心跳（05:03）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #54300 心跳（04:57）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #54200 心跳（04:52）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #54100 心跳（04:48）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #54000~#53900 心跳（04:38~04:42, 监控轮 iter 426000·step~7.8s·0NaN·两autoqueue存活） → 已归档

> 📦 #53800~#53400 心跳（04:23~04:34, 监控轮 iter 425800→426000·step~7.6-8.0s·0NaN·两autoqueue存活） → 已归档

> 📦 #53100 心跳（04:16）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #53400 心跳（04:23）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #53100 心跳（04:16）· ✅ 监控轮·训练健康·两autoqueue alive等430k → 已归档

> 📦 #52900 心跳（04:09·监控轮·训练健康·两autoqueue alive等430k·step~7.9s·0NaN·16GPU全活） → 已归档

> 📦 **#51600~#49000（02:20~01:01, ~14轮监控心跳 iter 424174→424770·step~7.6-8.5s·0NaN·L2 420k bbh修复重跑+mmlu并行运行·两autoqueue存活·eval未拖训练）** → 已归档

> 📦 **#47600~#43400（00:05~12-08 19:12, ~40轮监控心跳 iter 421473→423740·step~7.6-8.3s·0NaN·L2 420k gsm8k/math/humaneval/mbpp依次完成·两autoqueue存活·eval未拖训练）** → 已归档 daily-memories/2026-12-08.md

> 📦 **#43300~#26200（12-08 18:29~12-07 10:22, ~50轮监控心跳 iter 415076→421127·step~7.6-8.0s·0NaN·两autoqueue存活·420k ckpt落盘·L1+L2 eval启动·eval未拖训练）** → 已归档

> 📦 **#34400~#26200（05:15~10:22, ~30轮监控心跳 iter 415076→417443·step~7.6-8.0s·0NaN·两autoqueue存活·414k/416k ckpt·eval未拖训练）** → 已归档

> 📦 **#19000（01:45·iter=413493·L2 410k mbpp/bbh运行中·eval未拖训练）** → 已归档

> 📦 **#16700~#11400（2026-12-07 20:21~00:48, 11轮心跳 iter 411000→413200·L2 gsm8k/math/humaneval完成·mbpp启动）** → 已归档

> 📦 **#10950~#6500（2026-12-07 15:40~19:41, 长跑看护+L1 410k完成+L2 gsm8k启动·iter 408850→410750）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：训练长跑健康·L1 410k Avg=59.00%·L2 gsm8k启动·S1/S2重叠闭合(4.1850%)。

> 📋 **#5300 心跳（13:24·12-07）· ✅ S1/S2 重叠.npy文档级实测任务闭合** · 实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · 逐类web 1.14%/code 0.07%/math 18.51% · vs #4221旧52.16%→降幅48.0pp · **交付**：reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html(22KB) + pretrain/measure_s1s2_overlap_npy.py

> 📦 **#5180~#4221（2026-12-06~07, 重叠实测+长跑看护~40轮 iter 403140→407090）** → 已归档 daily-memories/2026-12-07.md。**关键结论**：S1/S2重叠实测闭合(4.1850%)·训练长跑健康·9src/120shard/cursor offset部署生效。

> 📦 **#4218~#4196（2026-12-06, 拓扑变更+flash A/B+cu129升级+P0-1 packing）** → 已归档 daily-memories/2026-12-06.md。**结论**：拓扑变更(.29→.12 rank0)✅ · flash vs fused=噪声级 · torch2.8.0+cu129✅ · P0-1 packing=100% · blockwise FP8✅。

> 📦 **#4200~#4085（2026-12-03~05, 600k专项21轮 iter 390610→410920）** → 已归档 daily-memories/2026-12-{02,03,04,05}.md。**结论**：600k BLOCKED(根因=DATA BLEND)·P0-1 packing=100%证伪data-blend主因·torch 2.9→2.8+cu129回退完成。

## 进度快照（#70200 · 2026-12-09 10:36）· WAITING=0
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · iter≈428530/700000(10:36) · step≈7.85s(7.61-8.33s) · 0NaN · 16GPU全活(.12 8卡96-100%/.29 8卡97-100%) · ckpt=428000·next=430000(~13:45)·next10k=430k · cursor offset env verified in torchrun process
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html
**ETA（口径定稿 2026-12-07 用户令）**：≈ **2027-01-03** · 剩余 ~273,998 step × 7.8 s ≈ 24.7 天 · 旧口径 `2026-12-25` 作废



**L2 六集 eval（12-07令·每整万ckpt·limit=100）**：
- **@410k ✅ COMPLETE**: Avg=18.17% · gsm8k=8.0%·math=4.0%·humaneval=18.0%·mbpp=0.0%·bbh=57.0%·mmlu=22.0%
- **@420k ✅ COMPLETE@03:05**: Avg=21.0% · gsm8k=4.0%·math=4.0%·humaneval=24.0%·mbpp=2.0%·bbh=64.0%·mmlu=28.0% · vs 410k +2.83pp(bbh 57→64·humaneval 18→24) · l2_summary.json已落盘
- L2 autoqueue(PID1025597) alive·sleeping等430k

**L1 eval**：L1 autoqueue(PID3110126) · **410k=59.00%** · **420k=59.38%** · 已评380k=58.38%/390k=60.62%/400k=60.50%/410k=59.00%/420k=59.38% · L1 autoqueue alive·sleeping·next eval=430k(~13:30)

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 训练看护·等430k ckpt(~13:50)→L1+L2 eval启动

---

> 📦 #4150~#4085（2026-12-03~05, 600k 专项 21 轮调研+P0-P4 实验+看护心跳 iter 390610→410920）→ daily-memories/2026-12-{02,03,04,05}.md
> 📦 #4084~#3904（2026-12-02~03, ~100 rounds read-only monitoring iter 390610→405560 · 390k eval 60.62% · 400k eval 60.50%）→ daily-memories/2026-12-0{2,3}.md

> 📋 **2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施** — data 线已接管 Decay 计划书维护与数据准备。pretrain 职责：S2 训练健康 + D1/D2 训练参数执行（LR/CP/eval）。数据管线由 data 负责，pretrain 只读引用。

> 📦 LR Schedule 修正讨论(#3825) + D2 packing 审阅(#3833) + D1+D2 计划书审阅(#3791) + S2切换Runbook → 已归档 daily-memories/2026