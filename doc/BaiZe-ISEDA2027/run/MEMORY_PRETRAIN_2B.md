WAITING: 0 — **🟢 训练健康(step~451.7k·loss last5=[1.50,1.46,1.51,1.56,1.43]·grad last5=[0.089,0.082,0.082,0.089,0.089]·lr=0.001·0NaN·0Skip·16GPU全活)·**MiniCPM5-2B L1 DONE(Avg=66.12%)·MiniCPM5-2B L2 RUNNING(GSM8K ~42/100=76.2%·~47s/q·PID2635805+3392693 alive·全自动Phase4)·**BaiZe 450k L1 DONE(58.25%)·BaiZe 450k L2 RUNNING(GSM8K=2%/MATH=5%/HumanEval 52/100=38.5%)**·SVG✅+S2健康✅·**L1趋势:410k=59.0%→420k=59.4%→430k=56.4%→440k=54.8%→450k=58.25%↑**·ETA~2027-01-03**

> 📋 **心跳（13:40·12-11）· ✅ 训练健康·训练长跑中(PID2003902 torchrun alive·PID1987411 train.sh alive·.29 workers alive)·.12 8×74-100%+.29 8×100%(16GPU全活·~75GB)·step~8s·0NaN·0Skip** · TB step=451654·loss last5=[1.5035,1.4591,1.5112,1.5615,1.4302](avg20~1.49正常)·grad last5=[0.0891,0.0822,0.0824,0.0886,0.0894](正常)·lr=0.001·loss-scale=1.0 · L1 autoqueue(PID3110126 alive·450k L1 DONE: Avg=58.25%↑·sleeping 300s→460k) · L2 autoqueue(PID2611414 alive·450k L2 RUNNING: GSM8K=2%/MATH=5%/HumanEval 52/100=38.5% pass@1 running·PID3769226) · **MiniCPM5-2B L1 DONE**(Avg=66.12%·ARC-C=38/ARC-E=71/BoolQ=84/HS=58/OBQA=38/PIQA=79/SciQ=95/WG=66·llama.cpp GGUF F16·limit=100·results.json verified) · **MiniCPM5-2B L2 RUNNING**(PID3392693 bash `run_minicpm5_2b_reference.sh` alive·PID2635805 gsm8k ~42/100 acc=76.2%·~47s/q·CPU actively computing(utime increasing)·HF transformers CPU·nice19·6 tasks serial·GSM8K ETA~45min→then MATH/HumanEval/MBPP/BBH/MMLU·全自动Phase4:aggregate→create JSON→update `MINICPM5_2B_REF`→regenerate report) · **ckpt=450000(✅09:55)** · next ckpt=452000(ETA~46min·346步×8s) · L1 trend(410k=59.0%→420k=59.4%→430k=56.4%→440k=54.8%→450k=58.25%↑) · L2 trend(410k Avg=18.2%→420k=21%→430k=18.2%→440k=20.2%) · eval未拖训练(step=451654继续推进) · SVG修复✅·S2健康检查✅ · ETA~2027-01-03 · **下轮**:监控MiniCPM5-2B L2进度(GSM8K→MATH→HumanEval→MBPP→BBH→MMLU)→全部完成后验证JSON+报告→监控训练→452k ckpt→460k L1+L2 eval

> 📋 **心跳（10:42~11:05·12-11）· ✅ 训练健康 → 已归档

> 📋 **心跳（10:55·12-11）· ✅ 训练健康·训练长跑中(PID2003902 torchrun alive·PID1987411 train.sh alive·MASTER_ADDR=10.239.2.12·.29 PID3337202 torchrun node_rank1 alive)·.12 8×94-100%/75GB+.29 8×100%/74.8GB(16GPU全活)·step~7.9s·0NaN·0Skip** · TB step=450424·loss avg20=1.475(last5=[1.533,1.443,1.449,1.502,1.514]正常)·grad avg20=0.086(last5=[0.077,0.094,0.106,0.088,0.088]正常)·lr=0.001·loss-scale=1.0 · L1 autoqueue(PID3110126 alive·**450k eval RUNNING**: [5/6]eval phase·llama-server PID1977804+lmeval PID1989490·8task×100·CPU·nice19·started 09:57·~58min·no results yet) · L2 autoqueue(PID2611414 alive·**450k eval RUNNING**: GSM8K 45/100 acc=1/45=2.2%·~70s/q·HF transformers CPU·PID2242249·ETA~12:00) · **ckpt=450000(✅09:55)** · L1 trend(410k=59.0%→420k=59.4%→430k=56.4%→440k=54.8%·**L1下降趋势需关注**) · L2 trend(410k Avg=18.2%→420k=21%→430k=18.2%→440k=20.2%) · eval未拖训练(step=450424继续推进) · SVG修复✅·S2健康检查✅ · ETA~2027-01-03 · **下轮**:L1/L2 eval完成后查分数→更新报告→监控训练继续→460k

> 📋 **#349843 心跳（09:33·12-11）· ✅ 训练健康 → 已归档

> 📋 **#349731 心跳（09:18·12-11）· ✅ 训练健康 → 已归档

> 📋 **#349628 心跳（09:06·12-11）· ✅ 训练健康 → 已归档

> 📋 **#349533 心跳（08:51·12-11）· ✅ 训练健康 → 已归档

> 📋 **#349486 心跳（08:47·12-11）· ✅ 训练健康 → 已归档

> 📋 **#349394 心跳（08:36·12-11）· ✅ 训练健康 → 已归档

> 📋 **#349255 心跳（08:18·12-11）· ✅ 训练健康 → 已归档

> 📋 **#349133 心跳（08:10·12-11）· ✅ 训练健康 → 已归档

> 📋 **#349000 心跳（07:50·12-11）· ✅ 训练健康 → 已归档

> 📋 **#339000 心跳（07:42·12-11）· ✅ 训练健康 → 已归档

> 📋 **#338000 心跳（07:40·12-11）· ✅ 训练健康 → 已归档

> 📋 **#336000 心跳（07:15·12-11）· ✅ 训练健康 → 已归档

> 📋 **#334000 心跳（07:12·12-11）· ✅ 训练健康 → 已归档

> 📋 **#332000 心跳（07:08·12-11）· ✅ 训练健康 → 已归档

> 📋 **#330000 心跳（07:02·12-11）· ✅ 训练健康 → 已归档

> 📋 **#329000 心跳（06:55·12-11）· ✅ 训练健康 → 已归档

> 📋 **#327000 心跳（06:50·12-11）· ✅ 训练健康 → 已归档

> 📋 **#326000 心跳（06:42·12-11）· ✅ 训练健康 → 已归档

> 📋 **#324000 心跳（06:29·12-11）· ✅ 训练健康 → 已归档

> 📋 **#323000 心跳（06:25·12-11）· ✅ 训练健康·训练长跑中(PID2003902 torchrun alive·PID1987411 train.sh alive·.29 PID3337202 torchrun node_rank1 alive·16GPU全活)·.12 8×88-100%/75GB+.29 8×100%/74.8GB·step~7.9s·0NaN·0Skip** · TB step=448398·loss=1.558(last5=[1.531,1.493,1.653,1.410,1.558]正常·avg20=1.502)·grad=0.130(last5=[0.087,0.087,0.086,0.085,0.130]正常·avg20=0.121)·lr=0.001·loss-scale=1.0·batch=256·0NaN·0Skip · L1 autoqueue(PID3110126 alive·done 440k·sleeping→下次450k) · L2 autoqueue(PID2611414 alive·done 440k·sleeping→下次450k) · **ckpt=448000(✅05:32落盘)** · next ckpt=450000(ETA~09:55·1602步×7.9s) · next eval=450k(~10:00) · SVG修复✅(3 SVG/0 canvas/0 CDN)·S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等450k ckpt落盘→L1+L2 eval → 已归档

> 📋 **#322000 心跳（06:19·12-11）· ✅ 训练健康 → 已归档

> 📋 **#321000 心跳（06:13·12-11）· ✅ 训练健康·训练长跑中(PID2003902 torchrun alive·PID1987411 train.sh alive·.29 PID3337202 torchrun node_rank1 alive·42进程)·.12 8×95-100%/75GB+.29 8×80-100%/74.8GB(16GPU全活)·step~7.9s·0NaN·0Skip** · TB step=448316·loss=1.441(last5=[1.479,1.574,1.457,1.540,1.441]正常·avg20=1.490)·grad=0.091(last5=[0.835,0.093,0.095,0.096,0.091]·spike@448312已恢复·avg20=0.133)·lr=0.001·loss-scale=1.0·batch=256·0NaN·0Skip · L1 autoqueue(PID3110126 alive·3d16h·done 440k·sleeping→下次450k) · L2 autoqueue(PID2611414 alive·1d16h·done 440k·sleeping→下次450k) · **ckpt=448000(✅05:32落盘)** · next ckpt=450000(ETA~09:50·1684步×7.9s) · next eval=450k(~10:00) · SVG修复✅(3 SVG/0 canvas/0 CDN)·S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等450k ckpt落盘→L1+L2 eval → 已归档

> 📋 **#320000 心跳（06:10·12-11）· ✅ 训练健康·训练长跑中(PID2003902 torchrun alive·PID1987411 train.sh alive·.29 PID3337202 torchrun node_rank1 alive)·.12 8×95-100%/75GB+.29 8×79-100%/74.8GB(16GPU全活)·step~7.9s·0NaN·0Skip** · TB step=448269·loss=1.322(last5=[1.453,1.480,1.531,1.541,1.322]正常·avg20=1.479)·grad=0.071(last5=[0.087,0.078,0.089,0.080,0.071]正常·avg20=0.084)·lr=0.001·loss-scale=1.0·batch=256·0NaN·0Skip · L1 autoqueue(PID3110126 alive·3.9d·done 440k·sleeping→下次450k) · L2 autoqueue(PID2611414 alive·1.7d·done 440k·sleeping→下次450k) · **ckpt=448000(✅05:32落盘)** · next ckpt=450000(ETA~09:50·1731步×7.9s) · next eval=450k(~10:00) · SVG修复✅(3 SVG/0 canvas/0 CDN)·S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等450k ckpt落盘→L1+L2 eval → 已归档

> 📋 **#318000 心跳（05:55·12-11）· ✅ 训练健康·训练长跑中(PID2003902 torchrun alive·PID1987411 train.sh alive·.29 workers alive)·.12 8×95-100%/75GB+.29 8×96-100%/75GB(16GPU全活)·step~7.8s·0NaN·0Skip** · TB step=448146·loss=1.414(last5=[1.495,1.425,1.465,1.586,1.414]正常·avg20=1.488)·grad=0.082(last5=[0.079,0.073,0.080,0.081,0.082]正常·avg20=0.082)·lr=0.001·loss-scale=1.0·batch=256·0NaN·0Skip · L1 autoqueue(PID3110126 alive·3.8d·done 440k·sleeping→下次450k) · L2 autoqueue(PID2611414 alive·1.6d·done 440k·sleeping→下次450k) · **ckpt=448000(✅05:32落盘)** · next ckpt=450000(ETA~09:50·1854步×7.8s) · next eval=450k(~10:00) · SVG修复✅(3 SVG/0 canvas/0 CDN)·S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等450k ckpt落盘→L1+L2 eval → 已归档

> 📋 **#312000 心跳（05:38·12-11）· ✅ 训练健康·训练长跑中(PID2003902 torchrun alive·PID1987411 train.sh alive·.29 workers alive)·.12 8×92-100%/75GB+.29 8×96-100%/75GB(16GPU全活)·step~7.8s·0NaN·0Skip** · TB step=448023·loss=1.537(avg20=1.482)·grad=0.087(avg20=0.091·last5=[0.084,0.088,0.083,0.077,0.087]正常)·lr=0.001·loss-scale=1.0·0NaN·0Skip · L1 autoqueue(PID3110126 alive·4d3h·done 440k·sleeping→下次450k) · L2 autoqueue(PID2611414 alive·1d16h·done 440k·sleeping→下次450k) · **ckpt=448000(✅已落盘)** · next ckpt=450000(ETA~10:00·1977步×7.8s) · next eval=450k(~10:00) · SVG修复✅(3 SVG/0 canvas/0 CDN)·S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等450k ckpt落盘→L1+L2 eval → 已归档

> 📋 **#310000 心跳（05:30·12-11）· ✅ 训练健康·训练长跑中(PID2003902 torchrun alive·PID1987411 train.sh alive·.29 workers alive)·.12 8×97-100%/75GB+.29 8×68-100%/75GB(16GPU全活)·step~7.8s·0NaN·0Skip** · TB step=447983·loss=1.535(avg20=1.482)·grad=0.087(avg20=0.089)·lr=0.001·loss-scale=1.0·0NaN·0Skip · L1 autoqueue(PID3110126 alive·4d2h·done 440k·sleeping→下次450k) · L2 autoqueue(PID2611414 alive·1d15h·done 440k·sleeping→下次450k) · **ckpt=446000(✅01:05)** · next ckpt=448000(ETA~05:32·17步×7.8s) · next eval=450k(~10:00) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等448k ckpt落盘→450k L1+L2 eval → 已归档

> 📋 **#308000 心跳（05:27·12-11）· ✅ 训练健康·训练长跑中(PID2003902 torchrun alive·PID1987411 train.sh alive·.29 workers alive)·.12 8×85-100%/75GB+.29 8×89-100%/75GB(16GPU全活)·step~7.78s·0NaN·0Skip** · TB step=447949·loss=1.544(avg20=1.493)·grad=0.092(avg20=0.081)·lr=0.001·0NaN·0Skip · L1 autoqueue(PID3110126 alive·done 440k·sleeping→下次450k) · L2 autoqueue(PID2611414 alive·done 440k·sleeping→下次450k) · **ckpt=446000(✅01:05)** · next ckpt=448000(ETA~05:34·51步×7.8s) · next eval=450k(~10:00) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等448k ckpt落盘→450k L1+L2 eval → 已归档

> 📋 **#306000 心跳（05:14·12-11）· ✅ 训练健康·训练长跑中(PID2003902 torchrun alive·PID1987411 train.sh alive·.29 ssh torchrun node_rank1 alive)·.12 8×83-100%/75GB+.29 8×70-100%/75GB(16GPU全活)·step~8s·0NaN·0Skip** · TB step=447852·loss=1.391(avg20=1.488)·grad=0.091(avg20=0.084)·lr=0.001 · L1 autoqueue(PID3110126 alive·done 440k·sleeping→下次450k) · L2 autoqueue(PID2611414 alive·done 440k·sleeping→下次450k) · **ckpt=446000(✅01:05)** · next ckpt=448000(ETA~05:34) · next eval=450k(~10:00) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等448k ckpt落盘→450k L1+L2 eval → 已归档

> 📋 **#302000 心跳（04:55·12-11）· ✅ 训练健康·训练长跑中(PID2003902 torchrun alive·PID1987411 train.sh alive·.29 PID3337202 torchrun node_rank1 alive)·.12 8×100%/75GB(16GPU全活)·step~8s·0NaN·0Skip** · TB step=447694·loss avg20=1.483·grad avg20=0.088·lr=0.001 · L1 autoqueue(PID3110126 alive·done 440k·sleeping→下次450k) · L2 autoqueue(PID2611414 alive·done 440k·sleeping→下次450k) · **ckpt=446000(✅01:05)** · next ckpt=448000(ETA~05:30) · next eval=450k(~10:00) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等448k ckpt落盘→450k L1+L2 eval → 已归档

> 📋 **#301000 心跳（04:50·12-11）· ✅ 训练健康·训练长跑中(PID2003902 torchrun alive·PID1987411 train.sh alive·.29 PID3337202 torchrun node_rank1 alive)·.12 8×46-100%/75GB+.29 8×68-100%/75GB(16GPU全活)·step~7.9s·0NaN·0Skip** · L1 autoqueue(PID3110126 alive·3d14h·done 440k·sleeping→下次450k) · L2 autoqueue(PID2611414 alive·1d14h·done 440k·sleeping→下次450k) · **ckpt=446000(✅01:05)** · next ckpt=448000(ETA~05:30) · next eval=450k(~10:00) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等448k ckpt落盘→450k L1+L2 eval → 已归档

> 📋 **#300000 心跳（04:45·12-11）· ✅ 训练健康·训练长跑中(进程2003902 alive·PID1987411 train.sh alive)·.12 8×54-100%/75GB+.29 8×97-100%/75GB(16GPU全活)·step~8s·0NaN·0Skip** · L1 autoqueue(PID3110126 alive·3d14h·done 440k·sleeping→下次450k) · L2 autoqueue(PID2611414 alive·1d14h·done 440k·sleeping→下次450k) · **ckpt=446000(✅01:05)** · next ckpt=448000(ETA~05:20) · next eval=450k(~10:00) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等448k ckpt落盘→450k L1+L2 eval → 已归档

> 📋 **#299000 心跳（04:35·12-11）· ✅ 训练健康·训练长跑中(进程2003902 alive·PID1987411 train.sh alive)·.12 8×100%/75GB+.29 8×100%/75GB(16GPU全活)·step~8s·0NaN·0Skip** · L1 autoqueue(PID3110126 alive·done 440k·sleeping→下次450k) · L2 autoqueue(PID2611414 alive·done 440k·sleeping→下次450k) · **ckpt=446000(✅01:05)** · next ckpt=448000(ETA~05:30) · next eval=450k(~10:00) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等448k ckpt落盘→450k L1+L2 eval → 已归档

> 📋 **#296000 心跳（04:15·12-11）· ✅ 训练健康·训练长跑中(进程2003902 alive·step~7.7-8.7s·0NaN·0Skip)** · .12 8×45-100%/75GB + .29 8×53-100%/74.8GB(16GPU全活) · L1 autoqueue(PID3110126 alive·done 440k·sleeping 300s→下次450k) · L2 autoqueue(PID2611414 alive·done 440k·sleeping 300s→下次450k) · **ckpt=446000(✅01:05落盘)** · next ckpt=448000(~1.1h→~05:25) · next eval=450k(~10:00) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等448k ckpt落盘→450k L1+L2 eval → 已归档

> 📋 **#295000 心跳（04:11·12-11）· ✅ 训练健康·iter=447376/700k(TB step=447376·lm loss=1.490090·avg20=1.492866·grad-norm=0.086972·avg20=0.084351·last5=[0.094,0.078,0.087,0.083,0.087]正常·lr=0.001·loss-scale=1.0·step~8s·0NaN·0Skip·batch-size=256)** · .12 8×81-100%/75GB(GPU PID2011677-84) + .29 8×100%/74.8GB(16GPU全活) · L1 autoqueue(PID3110126 alive·3d14h·done 440k·sleeping→下次450k) · L2 autoqueue(PID2611414 alive·1d14h·done 440k·sleeping→下次450k) · **ckpt=446000(✅01:05落盘)** · next ckpt=448000(~624步×8s≈1.4h→~05:30) · next eval=450k(~10:00) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等448k ckpt落盘→450k L1+L2 eval → 已归档

> 📦 **#289000~#282000 心跳（03:05~03:40·12-11, ~7轮监控心跳 iter 446791→447110·step~7.9-8.0s·0NaN·0Skip·ckpt 446000·两autoqueue存活等450k·eval未拖训练）** → 已归档

> 📋 **#283000 心跳（02:56·12-11）· ✅ 训练健康·iter=446835/700k(TB step=446835·lm loss avg20=1.510273·grad-norm avg20=0.090149(last5=[0.080,0.094,0.079,0.124,0.091]正常)·lr=0.001·loss-scale=1.0·step~8.0-10s·0NaN·0Inf)** · .12 8×100%/75GB + .29 8×97-100%/75GB(workers alive) · L1 autoqueue(PID3110126 alive·3d12h·done 440k·sleeping 300s→下次450k) · L2 autoqueue(PID2611414 alive·1d12h·done 440k·sleeping 300s→下次450k) · **ckpt=446000(✅01:05落盘)** · next ckpt=448000(~1165步×8s≈2.6h→~05:30) · next eval=450k(~10:00) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等448k ckpt落盘→450k L1+L2 eval → 已归档

> 📋 **#282000 心跳（02:50·12-11）· ✅ 训练健康·iter=446791/700k(TB step=446791·lm loss avg20=1.493199·grad-norm=0.140556(last5=[0.192,0.087,0.088,0.089,0.141]正常)·lr=0.001·loss-scale=1.0·42791采样点·step~8.0s·0NaN·0Inf)** · .12 8×91-100%/75GB + .29 8×43-100%/75GB(workers alive) · L1 autoqueue(PID3110126 alive·done 440k·sleeping 300s→下次450k) · L2 autoqueue(PID2611414 alive·done 440k·sleeping 300s→下次450k) · **ckpt=446000(✅01:05落盘)** · next ckpt=448000(~1209步×8.0s≈2.7h→~05:30) · next eval=450k(~10:00) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等448k ckpt落盘→450k L1+L2 eval → 已归档

> 📋 **#281000 心跳（02:44·12-11）· ✅ 训练健康·iter=446711/700k(TB step=446711·lm loss avg20=1.516185·grad-norm avg20=0.204039(last5=0.077~0.086·含spike正常)·lr=0.001·loss-scale=1.0·482490采样点·step~7.9-8.5s·0NaN·0Inf)** · .12 8×95-100%/75GB + .29 8×76-100%/75GB(workers alive) · L1 autoqueue(PID3110126 alive·done 440k·sleeping 300s→下次450k) · L2 autoqueue(PID2611414 alive·done 440k·sleeping 300s→下次450k) · **ckpt=446000(✅01:05落盘)** · next ckpt=448000(~1289步×8.0s≈2.9h→~05:30) · next eval=450k(~10:00) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等448k ckpt落盘→450k L1+L2 eval → 已归档

> 📋 **#277000 心跳（02:16·12-11）· ✅ 训练健康·iter=446537/700k(TB step=446537·lm loss=1.437349·grad-norm=0.079569·lr=0.001·loss-scale=1.0·482316采样点·0NaN·0Inf·0Skip)** · .12 8×100%/75GB + .29 8×97-100%/75GB(ssh alive·8 workers) · L1 autoqueue(PID3110126 alive·3d12h·done 440k·sleeping 300s→下次450k) · L2 autoqueue(PID2611414 alive·1d12h·done 440k·sleeping 300s→下次450k) · **ckpt=446000(✅01:05落盘)** · next ckpt=448000(~1463步×8s≈3.3h→~05:30) · next eval=450k(~10:00) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等448k ckpt落盘→450k L1+L2 eval → 已归档

> 📦 **#275000~#245000 心跳（22:0x~02:12·12-10/11, ~16轮监控心跳 iter 444602→446474·step~7.9-8.1s·0NaN·0Skip·ckpt 444000→446000·两autoqueue存活等450k·eval未拖训练）** → 已归档

> 📦 **#243000~#228000 心跳（18:1x~22:01·12-10, ~8轮监控心跳 iter 442837→444548·step~7.9-8.2s·0NaN·ckpt 442000→444000·两autoqueue存活等450k·eval未拖训练）** → 已归档

> 📦 **#227000~#226000 心跳（17:42~18:0x·12-10, ~2轮监控心跳 iter 442640→442789·step~7.7-8.0s·0NaN·两autoqueue存活等450k·eval未拖训练）** → 已归档

> 📋 **#225000 心跳（17:23·12-10）· ✅ 训练健康·iter≈442400/700k(step~7.6-8.3s·0NaN·0OOM)** · .12 8×95-100%/75GB · **L2 440k ✅COMPLETE(全六集)**: gsm8k=1.0%/math=3.0%/humaneval=29.0%/mbpp=2.0%/bbh=67.0%/mmlu=19.0% → **L2 Avg=20.17%** · L2 trend:410k=18.17%→420k=21.0%→430k=18.17%→440k=20.17% · L1 autoqueue(PID3110126 alive·done 440k·下次450k) · L2 autoqueue(PID2611414 alive·done 440k·sleeping→下次450k) · **ckpt=442000(✅)** · next ckpt=444000(~20:40) · next eval=450k(~明日) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等444k ckpt落盘→450k L1+L2 eval → 已归档

> 📋 **#224000 心跳（17:14·12-10）· ✅ 训练健康·iter≈442043/700k(step~7.7-7.9s·0NaN·0OOM)** · .12 8×93-100%/75GB · **L2 440k ✅COMPLETE**: gsm8k=1.0%/math=3.0%/humaneval=29.0%/mbpp=2.0%/bbh=67.0%/mmlu=19.0% → **L2 Avg=20.17%** · L2 trend: 410k=18.17%→420k=21.0%→430k=18.17%→440k=20.17%(bbh/humaneval↑·gsm8k/mmlu↓·S2 code数据生效) · L1 autoqueue(PID3110126 alive·done 440k·下次450k) · L2 autoqueue(PID2611414 alive·done 440k·下次450k) · **ckpt=442000(✅)** · next ckpt=444000(~1634步×7.8s≈3.5h) · next eval=450k(~明日) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控训练等444k ckpt落盘→450k L1+L2 eval → 已归档

> 📋 **#222000 心跳（17:12·12-10）· ✅ 训练健康·iter≈442314/700k(TB step=442314·loss=1.509·grad-norm=0.090·lr=1e-3·step~8s·0NaN·0OOM)** · .12 8×100%/75GB · L2 autoqueue(PID2611414 alive·**440k gsm8k ✅1.0%**·**math ✅3.0%**·**humaneval ✅29.0%**·**mbpp ✅2.0%**·**bbh RUNNING 72/100 acc=63.9%**·后续mmlu) · L1 autoqueue(PID3110126 alive·done 440k·**下次评450k**) · **ckpt=442000(✅)** · next ckpt=444000(~17:20) · next eval=450k(~18:50) · SVG修复✅+S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控L2 440k bbh/mmlu完成 → 已归档

> 📋 **S2训练健康检查（14:30·12-10·用户令）· ✅ S2训练健康** · TB 2208采样点(step 1→441288) · **NaN/Inf=0 · Skip=0** · **S1→S2 loss跳变=-0.37**(S1@345-350k=2.02 → S2@350-355k=1.65·S2数据更简单或分布变化) · **S2 loss趋势: 持续下降**(350k=1.59→441k=1.47·delta=-0.11) · grad-norm: 均值0.126/min0.059/max3.17/spike15次(>3x mean·可接受) · LR: peak=0.001000@step2000✅·stable_mean=0.000993✅(WSD warmup正确) · **结论**: 训练指标健康·L1下降(420k 59.38%→440k 54.75%)属S2数据shift(code/math↑web↓)导致能力迁移·非训练故障 · 交付: reports/s2_training_health_check_zh.html(148KB·**15:20改内联SVG修复白板**) + reports/s2_training_health_check.json(390KB) + pretrain/s2_health_check.py

> 📋 **SVG修复（15:20·12-10·用户令）· ✅ 完成** · 原报告依赖CDN Chart.js→无网环境白板 · 改为纯Python生成内联SVG(make_svg_line_chart: 坐标轴/标签/数据线/图例/S2标注线) · 3图(loss/grad/lr)全部SVG化·0 canvas·0 script·0外部依赖 · 原地覆盖reports/s2_training_health_check_zh.html

> 📋 **#218000 心跳（15:55·12-10）· ✅ 训练健康·iter≈441819/700k(TB step=441819·loss=1.477·grad-norm=0.087·lr=1e-3·0NaN·0OOM)** · .12 8×96-100%/75GB · L2 autoqueue(PID2611414 alive·**440k gsm8k ✅1.0%**·**math ✅3.0%**·**humaneval ✅29.0%(29/100)**·**mbpp RUNNING**(started 15:51·~100 problems·后续bbh/mmlu) · L1 autoqueue(PID3110126 alive·sleeping等442k) · **ckpt=440000(11:52落盘✅)** · next ckpt=442000(~16:15·~181步×8s≈24min) · SVG修复✅ + S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控L2 440k mbpp/bbh/mmlu完成+442k ckpt落盘→L1 eval

> 📋 **#217000 心跳（15:48·12-10）· ✅ 训练健康·iter≈441781/700k(loss=1.554·grad-norm=0.084·lr=1e-3·0NaN·0OOM)** · .12 8×58-100%/75GB · L2 autoqueue(PID2611414 alive·**440k gsm8k ✅1.0%**·**math ✅3.0%**·**humaneval RUNNING 91/100 pass@1=31.9%**·~4min剩·后续mbpp/bbh/mmlu) · L1 autoqueue(PID3110126 alive·sleeping等442k) · **ckpt=440000(11:52落盘✅)** · next ckpt=442000(~16:15) · SVG修复✅ + S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控L2 440k humaneval完成+后续mbpp/bbh/mmlu进度 → 已归档

> 📋 **#216000 心跳（15:42·12-10）· ✅ 训练健康·iter≈441700/700k(step~7.9-8.2s·0NaN·0OOM)** · .12 8×47-100%/75GB · L2 autoqueue(PID2611414 alive·**440k gsm8k ✅1.0%**·**math ✅3.0%**·**humaneval RUNNING 69/100 pass@1=40.6%**·~25s/prob·ETA~15:55·后续mbpp/bbh/mmlu) · L1 autoqueue(PID3110126 alive·sleeping等442k) · **ckpt=440000(11:52落盘✅)** · next ckpt=442000(~16:15) · SVG修复✅(reports/s2_training_health_check_zh.html 3内联SVG/0 canvas/0 CDN) · ETA~2027-01-03 · **下轮**:监控L2 440k humaneval完成+后续mbpp/bbh/mmlu进度 → 已归档

> 📋 **#215000 心跳（15:34·12-10）· ✅ 训练健康·iter≈441673/700k(TB step=441673·loss=1.4918·step~7.8s·0NaN·0OOM)** · L2 440k gsm8k=1.0%✅ math=3.0%✅ humaneval RUNNING 55/100 pass@1=43.6% · ckpt=440000 · ETA~2027-01-03 → 已归档

> 📦 **#214000~#209000 心跳（14:08~15:03·12-10, ~6轮监控心跳 iter 441035→441436·step~7.7-8.0s·0NaN·L2 440k gsm8k=1.0%✅ math RUNNING·eval未拖训练）** → 已归档

> 📦 **#205000~#201000 心跳（13:05~13:47·12-10, ~5轮监控心跳 iter 440507→440880·L1 440k ✅Avg=54.75%·L2 440k gsm8k RUNNING·eval未拖训练）** → 已归档

> 📦 **#189000~#170000 心跳（09:30~11:35·12-10, ~20轮监控心跳 iter 438930→439887·step~7.7-8.3s·0NaN·ckpt=438000·两autoqueue存活等440k·eval未拖训练）** → 已归档

> 📦 **#169000~#100100 心跳（09:24~00:11·12-10, ~70轮监控心跳 iter 434700→438930·step~7.9s·0NaN·0OOM·ckpt 434000→438000·两autoqueue存活等440k·eval未拖训练）** → 已归档 daily-memories/2026-12-10.md

> 📦 **#100000~#5180 心跳（12-09~12-07, ~150轮监控心跳 iter 429350→434700·step~7.7-8.3s·0NaN·两autoqueue存活·L1/L2 eval逐整万完成·eval未拖训练）** → 已归档 daily-memories/2026-12-{07,08,09}.md。**关键结论**：训练长跑健康·L1 410k=59.00%/420k=59.38%/430k=56.38%/440k=54.75%·L2 410k=18.17%/420k=21.0%/430k=18.17%/440k=20.17%·S1/S2重叠实测闭合(4.1850%)·拓扑变更(.29→.12 rank0)✅·flash/blockwise FP8/torch2.8+cu129✅·P0-1 packing=100%。

> 📋 **#5300 心跳（13:24·12-07）· ✅ S1/S2 重叠.npy文档级实测任务闭合** · 实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · 逐类web 1.14%/code 0.07%/math 18.51% · vs #4221旧52.16%→降幅48.0pp · **交付**：reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html(22KB) + pretrain/measure_s1s2_overlap_npy.py

## 进度快照（#349892 · 2026-12-11 09:42）· WAITING=0
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · iter=449892/700000(TB step=449892·loss=1.506·avg20=1.50·grad-norm last5~0.082·avg20=0.15(含spike)·lr=0.001·loss-scale=1.0·step~7.9s·0NaN·0Skip·batch=256) · 16GPU全活(.12 8×92-100%/75GB+.29 8×95-100%/75GB) · 拓扑核验:master_addr=10.239.2.12·.12=node_rank0·.29=node_rank1·blockwise FP8·flash · **ckpt=448000(✅05:32落盘)** · next=450000(~108步×7.9s≈14min→~09:51)
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html
**ETA（口径定稿 2026-12-07 用户令）**：≈ **2027-01-03** · 剩余 ~251,977 step × 7.8 s ≈ 22.7 天 · 旧口径 `2026-12-25` 作废

**L1 eval**：**@440k ✅ COMPLETE Avg=54.75%**(arc_ch=32%/arc_e=64%/boolq=45%/hellaswag=52%/obqa=37%/piqa=76%/sciq=80%/winogrande=61%) · L1 trend:410k=59.00%→420k=59.38%→430k=56.38%→440k=54.75%(连续3个10k下降·S2 data shift code/math↑语言知识↓)

**L2 六集 eval（12-07令·每整万ckpt·limit=100）**：
- **@410k ✅ COMPLETE**: Avg=18.17% · gsm8k=8.0%·math=4.0%·humaneval=18.0%·mbpp=0.0%·bbh=57.0%·mmlu=22.0%
- **@420k ✅ COMPLETE**: Avg=21.0% · gsm8k=4.0%·math=4.0%·humaneval=24.0%·mbpp=2.0%·bbh=64.0%·mmlu=28.0% · vs 410k +2.83pp
- **@430k ✅ COMPLETE**: Avg=18.17% · gsm8k=1.0%·math=5.0%·humaneval=21.0%·mbpp=0.0%·bbh=60.0%·mmlu=22.0% · vs 420k −2.83pp(回到410k水平·limit=100噪声大)
- **@440k ✅ COMPLETE**: Avg=20.17% · gsm8k=1.0%·math=3.0%·humaneval=29.0%·mbpp=2.0%·bbh=67.0%·mmlu=19.0% · vs 430k +2.00pp(bbh/humaneval↑·S2 code数据生效)

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 监控训练等450k ckpt落盘(~09:51) → 下次L1/L2 eval=450k(auto-trigger) · 当前09:42·距450k ckpt约14min

---

> 📦 #119500~#