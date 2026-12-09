WAITING: 0 — **🟢 训练长跑健康(iter=432011/700k·step=7.94s·loss=1.45·0NaN·16GPU全活·ckpt=432000(刚落盘)·next=434000·L1 430k ✅ Avg=56.38%·L2 430k gsm8k=1.0% math=5.0% ✅·humaneval 37/100 RUNNING(32.4%)·mbpp/bbh/mmlu pending·L2 trend:410k=18.2%→420k=21.0%·eval未拖训练·S1S2 overlap ✅4.1850%·disk 89%·ETA~2027-01-03·下轮:监控L2 humaneval 430k完成→等mbpp/bbh/mmlu·L1 432k eval启动·等440k**

> 📋 **#84100 心跳（18:01）· ✅ 监控轮·训练健康·L2 430k math ✅5.0%·humaneval运行中** · iter=431897/700k(TB@18:00·loss1.42·grad-norm0.087·lr1e-3·step=7.94s·0NaN) · .12 8×96-100%/75GB + .29 8×97-100%/75GB · ckpt=430000(13:46)·next=432000(~18:11)·next10k=440k · L1 autoqueue(PID3110126 alive·done 430k·等440k) · L2 autoqueue(PID2611414 alive·gsm8k ✅1.0%·math ✅5.0%(5/100·17:56)·humaneval 3/100 pass@1=33.3%·mbpp/bbh/mmlu pending·ETA~2-3h) · **L2 430k trend**: gsm8k 8→4→1%(↓reasoning)·math 4→4→5%(↑slight)·humaneval 18→24→?(running)·mbpp 0→2→?·bbh 57→64→?·mmlu 22→28→? · L2 Avg: 410k=18.2%→420k=21.0%→430k=TBD · L1 trend:410k=59.00%→420k=59.38%→430k=56.38% · S1S2 overlap实测=4.1850%(#5300闭合) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · 215 ckpts · **下轮**:监控L2 humaneval 430k完成→等mbpp/bbh/mmlu·等440k → 已归档

> 📋 **#83900 心跳（17:40）· ✅ 监控轮·训练健康·L2 430k math 79/100运行中** · iter=431746/700k(TB@17:39·loss1.43-1.62·grad-norm0.085·lr1e-3·step=7.94s·0NaN·loss-scale=1.0稳定) · .12 8×76-100%/75GB + .29 8×96-100%/75GB · ckpt=430000(13:46)·next=432000(~18:14)·next10k=440k · L1 autoqueue(PID3110126 alive·done 430k·等440k) · L2 autoqueue(PID2611414 alive·gsm8k ✅1.0% saved·math PID3419688 79/100·acc=2/79=2.5%·~43s/sample·OMP=2·ETA~15min math+~4h humaneval/mbpp/bbh/mmlu) · ⚠️ gsm8k趋势下降:410k=8.0%→420k=4.0%→430k=1.0%(pred多=1或540退化·S2 data shift code/math↑但gsm8k reasoning↓) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38%→430k=56.38% · S1S2 overlap实测=4.1850%(#5300闭合) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · 215 ckpts · **下轮**:监控L2 math 430k完成→报分数→等humaneval/mbpp/bbh/mmlu·等440k → 已归档

> 📦 #83800~#83100 心跳（17:11~17:36, 6轮监控心跳 iter 431544→431697·step~8.0s·0NaN·L2 math 430k 39→67/100运行中·两autoqueue存活·eval未拖训练） → 已归档

> 📋 **#82900 心跳（17:06）· ✅ 监控轮·训练健康·L2 430k math 33/100运行中** · iter=431498/700k(TB@17:06·loss1.43·grad-norm0.08·lr1e-3·step≈8.0s·0NaN) · .12 8×96-100%/75GB + .29(8卡) · ckpt=430000(13:46)·next=432000·next10k=440k · L1 autoqueue(PID3110126 alive·done 430k·等440k) · L2 autoqueue(PID2611414 alive·gsm8k ✅1.0%·math 33/100·ETA~49min+~4h) · ⚠️ gsm8k趋势下降:410k=8.0%→420k=4.0%→430k=1.0% · L2 trend:410k=18.2%→420k=21.0% · L1 trend:410k=59.00%→420k=59.38%→430k=56.38% · S1S2 overlap实测=4.1850% · disk 89% · **下轮**:监控L2 math完成→等humaneval等·等440k → 已归档

> 📋 **#82700 心跳（17:02）· ✅ 监控轮·训练健康·L2 430k math 21/100运行中** · iter=431452/700k(TB·loss1.50·step≈8.0s·0NaN) · .12 8×87-100%/75GB + .29(8卡) · ckpt=430000·next=432000·next10k=440k · L1 autoqueue alive·L2 autoqueue alive·gsm8k ✅1.0%·math 21/100 · ⚠️ gsm8k↓ · L2 trend:410k=18.2%→420k=21.0% · L1 trend:410k=59.00%→420k=59.38%→430k=56.38% · S1S2 overlap=4.1850% · disk 89% · **下轮**:监控L2 math完成→等humaneval等·等440k → 已归档

> 📋 **#82500 心跳（16:54）· ✅ 监控轮·训练健康·L2 430k math 14/100运行中** · iter≈431400/700k(master log step7.9-8.5s/858-916TFLOP/s/GPU·0NaN) · .12 8×96-100%/75GB + .29 8×92-100% · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126 alive·done 430k·等440k) · L2 autoqueue(PID2611414 alive·gsm8k ✅1.0% saved·math PID3419688 14/100·acc=0/14·~44s/sample·OMP=2·ETA~63min math+~4h humaneval/mbpp/bbh/mmlu) · ⚠️ gsm8k趋势下降:410k=8.0%→420k=4.0%→430k=1.0%(pred多=1或540退化·S2 data shift code/math↑但gsm8k reasoning↓) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38%→430k=56.38% · S1S2 overlap实测=4.1850%(#5300闭合) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:监控L2 math 430k完成→等humaneval/mbpp/bbh/mmlu·等440k

> 📋 **#82300 心跳（16:48）· ✅ 监控轮·训练健康·L2 430k math 5/100运行中** · iter=431358/700k(TB@16:46·loss1.59·grad-norm0.098·lr1e-3·step≈8.1s·0NaN) · .12 8×98-100%/75GB + .29 8×92-100% · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126 alive·done 430k·等440k) · L2 autoqueue(PID2611414 alive·gsm8k ✅1.0% saved·math PID3419688 5/100·acc=0/5·~48s/sample·OMP=2·ETA~76min math+~4h humaneval/mbpp/bbh/mmlu) · ⚠️ gsm8k趋势下降:410k=8.0%→420k=4.0%→430k=1.0%(pred多=1退化·S2 data shift code/math↑但gsm8k reasoning↓) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38%→430k=56.38% · S1S2 overlap实测=4.1850%(#5300闭合·两用户令均已执行) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:监控L2 math 430k完成→等humaneval/mbpp/bbh/mmlu·等440k

> 📋 **#81700 心跳（16:22）· ✅ 监控轮·训练健康·L2 gsm8k 83/100运行中** · iter≈431200/700k(ckpt430000@13:46·step≈8.0s·0NaN·16GPU全活 .12 8×83-95%/.29 8×71-100%) · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126 alive·done 430k·等440k) · L2 autoqueue(PID2611414·gsm8k PID2611669·83/100·acc=1/83=1.2%·~78s/sample·OMP=2·ETA~22min gsm8k+~10h 5集) · ⚠️ gsm8k趋势下降:410k=8.0%→420k=4.0%→430k≈1.2%(pred多=1退化·S2 data shift code/math↑但gsm8k reasoning↓) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38%→430k=56.38% · S1S2 overlap实测=4.1850%(#5300闭合) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:监控L2 gsm8k完成→报分数·等math等5集·等440k

> 📋 **#81300 心跳（16:14）· ✅ 监控轮·训练健康·L2 gsm8k 78/100运行中** · iter=431106/700k(TB@16:14·loss1.5222·grad-norm0.1017·lr1e-3·step≈7.97s·0NaN) · .12 8×69-100%/75GB + .29 8×92-100%/75GB · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126 alive·done 430k·等440k) · L2 autoqueue(PID2611414·gsm8k PID2611669·78/100·acc=1/78=1.3%·~77s/sample·OMP=2·pred=digits✅·ETA~28min gsm8k+~10h 5集) · ⚠️ gsm8k趋势下降:410k=8.0%→420k=4.0%→430k≈1.3%(pred多=1退化·S2 data shift code/math↑但gsm8k reasoning↓) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38%→430k=56.38% · S1S2 overlap实测=4.1850%(#5300闭合) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:监控L2 gsm8k完成→报分数·等math等5集·等440k

> 📋 **#81100 心跳（16:03）· ✅ 监控轮·训练健康·L2 gsm8k 73/100运行中** · iter=431056/700k(TB@16:03·loss1.5508·grad-norm0.0795·lr1e-3·step≈8.0s·0NaN) · .12 8×82-100%/75GB + .29 8×77-100%/75GB · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126 alive·done 430k·等440k) · L2 autoqueue(PID2611414·gsm8k PID2611669·73/100·acc=1/73=1.4%·~77s/sample·OMP=2·pred=digits✅·ETA~34min gsm8k+~10h 5集) · ⚠️ gsm8k趋势下降:410k=8.0%→420k=4.0%→430k≈1.4%(pred多=1退化·S2 data shift code/math↑但gsm8k reasoning↓) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38%→430k=56.38% · S1S2 overlap实测=4.1850%(#5300闭合) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:监控L2 gsm8k完成→报分数·等math等5集·等440k

> 📋 **#80900 心跳（15:58）· ✅ 监控轮·训练健康·L2 gsm8k 65/100运行中** · iter=430996/700k(TB@15:58·loss1.5295·grad-norm0.0935·lr1e-3·step≈8.0s·0NaN) · .12 8×97-100%/75GB + .29 8×96-100%/75GB · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126 alive·done 430k·等440k) · L2 autoqueue(PID2611414·gsm8k PID2611669·65/100·acc=1/65=1.5%·~75s/sample·OMP=2·pred=digits✅·ETA~44min gsm8k+~10h 5集) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38%→430k=56.38% · S1S2 overlap实测=4.1850%(#5300闭合) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:监控L2 gsm8k完成→报分数·等math等5集·等440k

> 📋 **#80700 心跳（15:54）· ✅ 监控轮·训练健康·L2 eval 430k gsm8k运行中** · iter≈430966/700k(master log step7.8-8.2s/885-933TFLOP/s/GPU·0NaN·ckpt=430000@13:46) · .12 8×81-100%/75GB + .29 8×96-100%/75GB · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126 alive·done 430k·等440k) · L2 autoqueue(PID2611414·gsm8k PID2611669·62/100·acc=1/62=1.6%·~75s/sample·OMP=2·pred=digits✅·ETA~47min gsm8k+~10h 5集) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38%→430k=56.38% · S1S2 overlap实测=4.1850%(#5300闭合) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:监控L2 eval 430k完成→报分数·等440k → 已归档

> 📋 **#80300 心跳（15:42）· ✅ 监控轮·训练健康·L1 eval 430k COMPLETE·L2 eval 430k gsm8k运行中** · iter=430886/700k(TB@15:42·loss1.48-1.58·grad-norm0.084-0.098·lr1e-3·step≈8.0s·0NaN) · .12 8×75-100%/75GB + .29 8×100%/75GB · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · **L1 eval 430k ✅ COMPLETE**: Avg=56.38%(acc_norm口径) · arc_ch=32%/arc_e=60%/boolq=58%/hellaswag=52%/obqa=37%/piqa=75%/sciq=80%/winogrande=57% · vs 420k=59.38% → **↓3.0pp** · 逐项:arc_ch 36→32/arc_e 63→60/sciq 87→80(主降) · S2 data shift(code40%+math20%)致语言/知识任务降·L2 code/math升(410k=18.2%→420k=21.0%) · L1 autoqueue(PID3110126 alive·done 430k·等440k) · L2 autoqueue(PID2611414·gsm8k PID2611669·53/100·acc=1.9%·~76s/sample·OMP=2·pred=digits✅·ETA~60min) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38%→430k=56.38% · S1S2 overlap实测=4.1850%(#5300闭合) · disk /nas_train 89%(24T free) · **下轮**:监控L2 eval 430k完成→报分数·等440k → 已归档

> 📋 **#80100 心跳（15:36）· ✅ 监控轮·训练健康·L1+L2 eval 430k运行中** · iter=430828/700k(TB@15:35·loss1.5293·grad-norm0.0902·lr1e-3·step≈8.0s·0NaN) · .12 8×96-100%/75GB + .29 8×97-100%/75GB · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126·gguf_lmeval_run PID3701469 105min·llama-server PID3689338 port8191 health=ok·8tasks·started@13:50:12·output dir empty=lm-eval writes at end) · L2 autoqueue(PID2611414·gsm8k PID2611669·48/100·acc=1/48=2.1%·~76s/sample·OMP=2 fix·pred=digits✅) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.1850%(#5300闭合) · disk /nas_train 89%(24T free) · **下轮**:监控L1+L2 eval 430k完成→报分数·等440k → 已归档

> 📋 **#79700 心跳（15:23）· ✅ 监控轮·训练健康·L1+L2 eval 430k运行中** · iter≈430720/700k(ckpt430000@13:46·step8.0s·master log step7.9-8.2s/888-924TFLOP/s/GPU·0NaN) · .12 8×59-100%/75GB + .29 8×98-100%/75GB · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126·gguf_lmeval_run PID3701469 95min·llama-server PID3689338 port8191 health=ok·8tasks·started@13:50:12·output dir empty=lm-eval writes at end) · L2 autoqueue(PID2611414·gsm8k PID2611669·39/100·acc=1/39=2.6%·~76s/sample·OMP=2 fix·pred=digits✅) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.1850%(#5300闭合) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:监控L1+L2 eval 430k完成→报分数·等440k → 已归档

> 📋 **#79500 心跳（15:18）· ✅ 监控轮·训练健康·L1+L2 eval 430k运行中** · iter=430689/700k(TB@15:18·loss1.49-1.63·grad-norm0.08-0.33·lr1e-3·step=8.1s·0NaN·16GPU全活) · .12 8×96-100%/75GB + .29 8×90-100%/75GB · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126·gguf_lmeval_run PID3701469 88min·llama-server PID3689338 port8191 health=ok·8tasks·started@13:50:12·output dir still empty=lm-eval writes at end) · L2 autoqueue(PID2611414·gsm8k PID2611669·31/100·acc=1/31=3.2%·~75s/sample·OMP=2 fix·pred=digits✅) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.1850%(#5300闭合) · disk /nas_train 89%(24T free)/nas_user 81%(23T free)/215 ckpts · **下轮**:监控L1+L2 eval 430k完成→报分数·等440k

> 📋 **#79300 心跳（15:11）· ✅ 监控轮·训练健康·L1+L2 eval 430k运行中** · iter≈430640/700k(worker log@14:38 iter=430390·step7.86s·loss1.52·grad0.09·0NaN·.12 master step7.83-8.19s/886-926TFLOP/s/GPU·master log active@15:10) · .12 8×88-100%/75GB + .29 8×95-100%/75GB · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126·gguf_lmeval_run PID3701469 76min·llama-server PID3689338 port8191 alive·8tasks·started@13:50:12·output dir empty=lm-eval writes at end) · L2 autoqueue(PID2611414·gsm8k PID2611669·26/100·acc=1/26=3.8%·~77s/sample·OMP=2 fix·pred=digits✅) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:监控L1+L2 eval 430k完成→报分数·等440k → 已归档

> 📋 **#79100 心跳（15:05）· ✅ 监控轮·训练健康·L1+L2 eval 430k运行中** · iter≈430500/700k(worker log@14:38 iter=430390·step7.86s·loss1.52·grad0.09·0NaN·.12 master step7.83-8.17s/887-926TFLOP/s/GPU) · .12 8×100%/75GB + .29 8×100%/75GB · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126·gguf_lmeval_run PID3701469 71min·llama-server PID3689338 port8191 alive·8tasks·started@13:50:12·output dir still empty=lm-eval writes at end) · L2 autoqueue(PID2611414·gsm8k PID2611669·21/100·acc=1/21=4.8%·~76s/sample·OMP=2 fix·pred=digits✅) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅) · disk /nas_train 89%(24T free) · **下轮**:监控L1+L2 eval 430k完成→报分数·等440k → 已归档

> 📋 **#78900 心跳（14:57）· ✅ 监控轮·训练健康·L1+L2 eval 430k运行中** · iter=430523/700k(TB@14:55·loss1.4017·grad-norm0.0871·lr1e-3·step≈8.0s·880-930TFLOP/s/GPU·0NaN) · .12 8×100%/75GB + .29 8×100%/75GB · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126·gguf_lmeval_run PID3701469 66min·llama-server PID3689338 port8191 alive·8tasks·started@13:50:12·output dir still empty=lm-eval writes at end) · L2 autoqueue(PID2611414·gsm8k PID2611669·17/100·acc=1/17=5.9%·~77s/sample·OMP=2 fix·pred=digits✅) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅) · disk /nas_train 89%(24T free) · **下轮**:监控L1+L2 eval 430k完成→报分数·等440k → 已归档

> 📋 **#78700 心跳（14:50）· ✅ 监控轮·训练健康·L1+L2 eval 430k运行中** · iter=430477/700k(TB@14:49·loss1.466·grad-norm0.080·lr1e-3·step≈8.0s·880-940TFLOP/s/GPU·0NaN) · .12 8×83-100%/75GB + .29 8×96-100%/75GB · ckpt=430000(13:46)·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126·gguf_lmeval_run PID3701469·llama-server PID3689338 port8191 healthy·slot0 busy·8tasks:arc_ch/arc_easy/boolq/hellaswag/obqa/piqa/sciq/winogrande·limit100·started@13:50:12·57min·ETA~15min) · L2 autoqueue(PID2611414·gsm8k PID2611669·10/100·~77s/sample·OMP=2 fix·pred=digits✅) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:监控L1+L2 eval 430k完成→报分数·等440k → 已归档

> 📋 **#78600 心跳（14:44）· ✅ 监控轮·训练健康·L1+L2 eval 430k运行中** · iter≈430420/700k(ckpt=430000@13:46·~57min elapsed·step≈7.9s) · .12 8×81-100%/75GB + .29 8×96-100%/75GB · ckpt=430000·next=432000(~17:30)·next10k=440k · L1 autoqueue(PID3110126·llama-server PID3689338 alive 54min·eval started@13:50:12) · L2 autoqueue(PID2611414·gsm8k PID2611669·6/100·~77s/sample·OMP=2 fix confirmed:pred=digits not None✅) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · 216 ckpts · **下轮**:监控L1+L2 eval 430k完成→报分数·等440k → 已归档

> 📋 **#78500 心跳（14:36）· ✅ 修复轮·训练健康·L2 OMP=2修复+430k重跑** · iter≈430400/700k(step≈7.9s·880-927TFLOP/s/GPU·0NaN) · 16GPU全活(.12 8×96-100%) · ckpt=430000 · **🔧 L2修复**:430k gsm8k原跑(OMP=4+tf5.17/p6_tf5)12/12全pred=None(零数字·退化输出)·独立diag(OMP=2+tf5.18)同ckpt同prompt出digits✅·A/B测试定位:OMP=4致mamba2 CPU ref fallback数值发散(430k权重触发·410k/420k未触发)·修autoqueue:OMP_NUM_THREADS=4→2+去p6_tf5(用sglang tf5.18)·kill旧autoqueue(1025597)+math child(1460917)·清430k L2 partial·重启autoqueue(PID2611414)·gsm8k重跑PID2611669首样pred=1✅ · L1 autoqueue(PID3110126·llama-server PID3689338 alive 46min) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · **口径caveat**:410k/420k用OMP=4(旧口径·未触发bug·有效)·430k+用OMP=2(新口径)·S1S2 overlap实测=4.848% · disk /nas_train 89% · **下轮**:监控L1+L2 eval 430k完成→报分数·等440k

> 📋 **#77500 心跳（13:58）· ✅ 监控轮·训练健康·L1+L2 eval 430k运行中** · iter≈430084/700k(TB@13:57·loss1.56·grad-norm0.088·step≈7.7s·0NaN) · .12 8×83-100%/75GB + .29 8×94-100%/75GB · ckpt=430000(13:46落盘)·next=432000(~4h)·next10k=440k · L1 autoqueue(PID3110126·llama-server PID3689338·eval started@13:50:12)·L2 autoqueue(PID1025597·GSM8K 3/100·~120s/sample·PID3749460) · step=7.7s(eval未拖训练✅) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · 215 ckpts · **下轮**:监控L1+L2 eval 430k完成→报分数·等440k

> 📋 **#77000 心跳（13:53）· ✅ 监控轮·训练健康·430k ckpt落盘·L1+L2 eval 430k已启动** · iter≈430044/700k(TB@13:52·loss1.45-1.57·step≈7.7s·0NaN) · .12 8×57-100%/75GB + .29 8×81-100%/75GB · ckpt=430000(13:46落盘) · L1 autoqueue(PID3110126·detected 430k·GGUF convert done@13:50·eval started@13:50:12)·L2 autoqueue(PID1025597·detected 430k·GSM8K started@13:51:14) · step=7.7s(eval未拖训练✅) · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:监控L1+L2 eval 430k完成→报分数·等440k

> 📦 #76600~#76200 心跳（13:37~13:22, 3轮监控 iter 429810→429907·step~7.9-8.1s·0NaN·两autoqueue存活等430k） → 已归档

> 📋 **#76000 心跳（13:16）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter=429767/700k(TB@13:15·loss1.48·grad-norm0.10·0NaN) · .12 8×96-100%/75GB + .29 8×94-100%/75GB · step≈7.9s · ckpt=428000(09:24)·next=430000(~13:46) → 已归档

> 📋 **#75100 心跳（12:50）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈429550/700k(TB@12:46·loss1.41-1.57·grad-norm0.08-0.09·0NaN/255500点全clean) · .12 8×100%/75GB + .29 8×96-100%/75GB · ckpt=428000(09:24)·next=430000(~13:50·~450步×7.9s)·next10k=430k · L2 autoqueue(PID1025597·alive·done 410k/420k)·L1 autoqueue(PID3110126·alive·done 420k)·等430k · L2 trend:410k=18.2%→420k=21.0%(+2.8pp) · L1 trend:410k=59.00%→420k=59.38% · S1S2 overlap实测=4.848%(理论4.85%✅) · disk /nas_train 89%(24T free)/nas_user 81%(23T free) · **下轮**:训练看护·等430k(~13:50)→L1+L2 eval → 已归档

> 📋 **#74900 心跳（12:42）· ✅ 监控轮·训练健康·两autoqueue alive等430k** · iter≈429505/700k(TB@12:39·worker log iter429150@11:54 step7.96s loss1.50 0NaN/0skip) · 0NaN(255500点全clean) · 16GPU(.12 8×95-100%/75GB + .29 8×100%/75GB) · ckpt=428000(09:24)·next=430000(~13:47) · L2 autoqueue(PID1025597)·L1 autoqueue(PID3110126)·等430k → 已归档

> 📦 #74750~#62700 心跳（12:26~08:05, ~25轮监控心跳 iter 429350→429505·step~7.8-8.1s·0NaN·两autoqueue存活等430k·eval未拖训练） → 已归档 daily-memories/2026-12-09.md

> 📦 #74100~#62700 心跳（12:13~08:05, ~15轮监控心跳·训练健康·两autoqueue存活等430k·eval未拖训练） → 已归档
> 📦 #61600~#52900 心跳（07:42~04:09, ~20轮监控心跳 iter 427700→428900·step~7.6-8.3s·0NaN·两autoqueue存活·eval未拖训练） → 已归档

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

## 进度快照（#83900 · 2026-12-09 17:40）· WAITING=0
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · iter=431746/700000(TB@17:39·loss1.43-1.62·grad-norm0.085·step=7.94s/0NaN/loss-scale=1.0) · 16GPU全活(.12 8×76-100%/.29 8×96-100%) · ckpt=430000(13:46)·next=432000(~18:14)·next10k=440k(~明日12:00) · cursor offset env verified
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html
**ETA（口径定稿 2026-12-07 用户令）**：≈ **2027-01-03** · 剩余 ~273,998 step × 7.8 s ≈ 24.7 天 · 旧口径 `2026-12-25` 作废



**L2 六集 eval（12-07令·每整万ckpt·limit=100）**：
- **@410k ✅ COMPLETE**: Avg=18.17% · gsm8k=8.0%·math=4.0%·humaneval=18.0%·mbpp=0.0%·bbh=57.0%·mmlu=22.0%
- **@420k ✅ COMPLETE@03:05**: Avg=21.0% · gsm8k=4.0%·math=4.0%·humaneval=24.0%·mbpp=2.0%·bbh=64.0%·mmlu=28.0% · vs 410k +2.83pp
- **@430k ⏳ RUNNING**: gsm8k ✅ **1.0%**(1/100·pred多=1或540退化·410k=8.0%→420k=4.0%→430k=1.0%) · math RUNNING(PID3419688@17:40·79/100·2.5%·~43s/sample·ETA~15min) · humaneval/mbpp/bbh/mmlu pending · ETA~4h(剩余5集)

**L1 eval**：L1 autoqueue(PID3110126 alive·等440k) · **410k=59.00%** · **420k=59.38%** · **@430k ✅ COMPLETE Avg=56.38%**(arc_ch=32%/arc_e=60%/boolq=58%/hellaswag=52%/obqa=37%/piqa=75%/sciq=80%/winogrande=57% · ↓3.0pp vs 420k · S2 data shift code/math↑ 语言/知识↓)

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 监控L2 math 430k完成(~18:00)→报分数→等humaneval/mbpp/bbh/mmlu(~4h)·等440k ckpt(~明日12:00)

---

> 📦 #4150~#4085（2026-12-03~05, 600k 专项 21 轮调研+P0-P4 实验+看护心跳 iter 390610→410920）→ daily-memories/2026-12-{02,03,04,05}.md
> 📦 #4084~#3904（2026-12-02~03, ~100 rounds read-only monitoring iter 390610→405560 · 390k eval 60.62% · 400k eval 60.50%）→ daily-memories/2026-12-0{2,3}.md

> 📋 **2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施** — data 线已接管 Decay 计划书维护与数据准备。pretrain 职责：S2 训练健康 + D1/D2 训练参数执行（LR/CP/eval）。数据管线由 data 负责，pretrain 只读引用。

> 📦 LR Schedule 修正讨论(#3825) + D2 packing 审阅(#3833) + D1+D2 计划书审阅(#3791) + S2切换Runbook → 已归档 daily-memories/2026