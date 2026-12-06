WAITING: 0 — **训练健康长跑中 iter~404620/700000 · avg~7.9s/~525k · 0 NaN/0 skip · loss~1.48 · LR=1e-3 · py310+torch2.8.0+cu129+TE2.17.1+blockwise FP8+flash+DPA=0 · 5src 50shard · .12=rank0 .29=rank1 · 16 GPU 97-100%/75GB · ckpt 404000 已落盘 · 下次 ckpt=406000(ETA~18:50,~1380步) · 下次 L1 eval=410000 · S1/S2 重叠实测已交付(overlap/S2=52.2%)**

> 📋 **#4233 心跳（15:52）· ✅ 训练健康长跑中 · iter 404620/700000(启动10:05,已跑5h47m,~2620步) · avg3=7.91s/~525k tok/s · 0 NaN/0 skip/0 OOM · loss~1.481 · LR=1e-3 · grad norm 0.079-0.087 · 16 GPU 97-100%(.12 8卡 97-100%/75GB/678-695W + .29 8卡 97-100%/75GB/688-699W) · py310+torch2.8.0+cu129+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(already up to date) ②验证训练健康: train.sh PID3412460; torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log iter 404620 elapsed=7985ms loss=1.4808 0NaN/0skip; master log Step Time 活跃(7.96/7.77/7.99s, ~908-933TFLOP/s/GPU) ③验证两机GPU: .12 8卡97-100%/75GB/678-695W, .29 8卡97-100%/75GB/688-699W ④latest ckpt=iter_0404000(Dec6 14:30), next save=406000(ETA~18:50, ~1380步) ⑤用户令全闭合: #1✅ #2✅ #3✅ #4✅ #5 BLOCKED #6✅ · S1/S2重叠实测已交付(#4221 overlap/S2=52.2%) · **下轮**: 训练长跑推进 · 监控 406000 ckpt 落盘 · L1 eval=410000 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4232 心跳（15:46）· ✅ 训练健康长跑中 · iter 404580/700000(启动10:05,已跑5h41m,~2580步) · avg~7.96s/~525k tok/s · 0 NaN/0 skip/0 OOM · loss~1.488 · LR=1e-3 · grad norm 0.076-0.085 · 16 GPU 88-100%(.12 8卡 97-100%/75GB/676-698W + .29 8卡 88-100%/74-75GB/615-700W) · py310+torch2.8.0+cu129+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(already up to date) ②验证训练健康: train.sh PID3412460; torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log iter 404580 elapsed=7960ms loss=1.488 0NaN/0skip; master log Step Time 活跃(7.99/7.76/8.05/7.95/8.20s, ~884-934TFLOP/s/GPU) ③验证两机GPU: .12 8卡97-100%/75GB, .29 8卡88-100%/74-75GB/615-700W(瞬间低功率已恢复) ④确认 ckpt 路径: s1.env SAVE_INTERVAL=2000, EXP_ROOT=nemo_experiments, iter_0404000 已落盘于 nemo_experiments/baize2b/checkpoints/, next=406000 ⑤用户令全闭合: #1✅ #2✅ #3✅ #4✅ #5 BLOCKED #6✅ · S1/S2重叠实测已交付(#4221 overlap/S2=52.2%) · **下轮**: 训练长跑推进 · 监控 406000 ckpt 落盘 · L1 eval=410000 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4231 心跳（15:41）· ✅ 训练健康长跑中 · iter 404540/700000(启动10:05,已跑5h36m,~2540步) · avg10=7.88s/~532k tok/s · 0 NaN/0 skip/0 OOM · loss~1.471 · LR=1e-3 · grad norm 0.077-0.086 · 16 GPU 97-100%(.12 8卡 97-100%/75GB/676-698W + .29 8卡 97-100%/75GB/682-700W) · py310+torch2.8.0+cu129+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(already up to date) ②验证训练健康: train.sh PID3412460; torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log iter 404540 elapsed=8048ms loss=1.4706 0NaN/0skip ③验证两机GPU: .12 8卡97-100%/75GB/676-698W, .29 8卡97-100%/75GB/682-700W ④latest ckpt=iter_0404000(已落盘), next save=406000(ETA~18:50, ~1460步) ⑤用户令全闭合: #1✅ #2✅ #3✅ #4✅ #5 BLOCKED #6✅ · S1/S2重叠实测已交付(#4221 overlap/S2=52.2%) · **下轮**: 训练长跑推进 · 监控 406000 ckpt 落盘 · L1 eval=410000 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4230 心跳（15:36）· ✅ 训练健康长跑中 · iter 404500/700000(启动10:05,已跑5h31m,~2450步) · avg10=7.86s/~535k tok/s · 0 NaN/0 skip/0 OOM · loss~1.478 · LR=1e-3 · grad norm 0.077-0.080 · 16 GPU 97-100%(.12 8卡 97-100%/75GB/682-695W + .29 8卡 97-100%/74-75GB/690-696W) · py310+torch2.8.0+cu129+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(fast-forward d5fed7b6→0a39e1e9, posttrain更新) ②验证训练健康: train.sh PID3412460; torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log iter 404500 elapsed=7797ms loss=1.4779 0NaN/0skip; master log Step Time 活跃(avg10=7.86s, 883-942TFLOP/s/GPU) ③验证两机GPU: .12 8卡97-100%/75GB, .29 8卡97-100%/74-75GB ④latest ckpt=iter_0404000(Dec6 14:30已落盘), next save=406000(ETA~18:45, ~1500步) ⑤用户令全闭合: #1✅ #2✅ #3✅ #4✅ #5 BLOCKED #6✅ · S1/S2重叠实测已交付(#4221 overlap/S2=52.2%) · **下轮**: 训练长跑推进 · 监控 406000 ckpt 落盘 · L1 eval=410000 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4229 心跳（15:32）· ✅ 训练健康长跑中 · iter 404470/700000(启动10:05,已跑5h27m,~2470步) · avg10~7.9s/~525k tok/s · 0 NaN/0 skip/0 OOM · loss~1.475 · LR=1e-3 · grad norm 0.081-0.089 · 16 GPU 97-100%(.12 8卡 100%/75GB/675-692W + .29 8卡 97-100%/75GB/690-704W) · py310+torch2.8.0+cu129(已确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(fast-forward c0766318→802f586f, 他线更新) ②验证训练健康: worker log iter 404470 elapsed=7903ms loss=1.4800 0NaN/0skip; master log Step Time 活跃(avg10~7.9s, ~882-948TFLOP/s/GPU) ③验证两机GPU: .12 8卡100%/75GB, .29 8卡97-100%/75GB ④latest ckpt=iter_0404000(已落盘), next save=406000(ETA~18:30, ~1530步) ⑤用户令全闭合: #1✅ #2✅ #3✅ #4✅ #5 BLOCKED #6✅ · S1/S2重叠实测已交付(#4221 overlap/S2=52.2%) · **下轮**: 训练长跑推进 · 监控 406000 ckpt 落盘 · L1 eval=410000 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4228 心跳（15:29）· ✅ 训练健康长跑中 · iter 404450/700000(启动10:05,已跑5h24m,~2450步) · avg10=7.99s/~525k tok/s · 0 NaN/0 skip/0 OOM · loss~1.475 · LR=1e-3 · grad norm 0.077-0.094 · 16 GPU 95-100%(.12 8卡 69-100%/75GB/676-697W + .29 8卡 98-100%/75GB/684-694W) · py310+torch2.8.0+cu129(已确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(already up to date) ②验证训练健康: train.sh PID3412460; master log Step Time 活跃(avg10=7.99s, ~882-940TFLOP/s/GPU); worker log iter 404450 elapsed=7817ms loss=1.4749 0NaN/0skip ③验证两机GPU: .12 8卡69-100%/75GB, .29 8卡98-100%/75GB ④验证torch: .12 py310 2.8.0+cu129/12.9 ✅ ⑤latest ckpt=iter_0404000(已落盘), next save=406000(ETA~18:50, ~1550步) ⑥用户令全闭合: #1✅ #2✅ #3✅ #4✅ #5 BLOCKED #6✅ · S1/S2重叠实测已交付(#4221 overlap/S2=52.2%) · **下轮**: 训练长跑推进 · 监控 406000 ckpt 落盘 · L1 eval=410000 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4227 心跳（15:27）· ✅ 训练健康长跑中 · iter~404430/700000(启动10:05,已跑5h22m,~2430步) · avg~7.9s/~529k tok/s · 0 NaN/0 skip/0 OOM · loss~1.48 · LR=1e-3 · 16 GPU 87-100%(.12 8卡 87-100%/75GB/646-700W + .29 8卡 98-100%/75GB/686-700W) · py310+torch2.8.0+cu129+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull ②验证训练健康: .12 torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; master log 242 Step Time entries 活跃(avg~7.9s, ~882-948TFLOP/s/GPU); worker log stale at 402090但训练活跃(GPU全满) ③验证两机GPU: .12 8卡87-100%/75GB, .29 8卡98-100%/75GB ④latest ckpt=iter_0404000(已落盘), next save=406000(ETA~18:50, ~1570步) ⑤用户令全闭合: #1✅ #2✅ #3✅ #4✅ #5 BLOCKED #6✅ · S1/S2重叠实测已交付(#4221 overlap/S2=52.2%) · **下轮**: 训练长跑推进 · 监控 406000 ckpt 落盘 · L1 eval=410000 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4226 心跳（15:22）· ✅ 训练健康长跑中 · iter 404390/700000(启动10:05,已跑5h17m,~2390步) · avg10=7.92s/~529k tok/s · 0 NaN/0 skip/0 OOM · loss~1.48 · LR=1e-3 · grad norm 0.078-0.097 · 16 GPU 83-100%(.12 8卡 84-100%/75GB + .29 8卡 83-100%/75GB)/~440-627W · py310+torch2.8.0+cu129(.12确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(already up to date) ②验证训练健康: .12 torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log iter 404390 elapsed=8218ms loss=1.4860 0NaN/0skip; master log Step Time 活跃(avg10~7.92s, ~882-948TFLOP/s/GPU) ③验证两机GPU: .12 8卡84-100%/75GB, .29 8卡83-100%/75GB ④验证torch: .12 py310 env 2.8.0+cu129/12.9 ✅ ⑤latest ckpt=iter_0404000(已落盘), next save=406000(ETA~18:50, ~1610步) ⑥用户令全闭合: #1✅ #2✅ #3✅ #4✅ #5 BLOCKED #6✅ · S1/S2重叠实测已交付(#4221) · **下轮**: 训练长跑推进 · 监控 406000 ckpt 落盘 · L1 eval=410000 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4225 心跳（15:17）· ✅ 训练健康长跑中 · iter 404360/700000(启动10:05,已跑5h12m,~2360步) · avg10=7.85s/~535k tok/s · 0 NaN/0 skip/0 OOM · loss~1.494 · LR=1e-3 · grad norm 0.078-0.097 · 16 GPU 80-100%(.12 8卡 96-100%/75GB + .29 8卡 80-100%/75GB)/~690-700W · py310+torch2.8.0+cu129(两机确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(personal-watch更新,fast-forward) ②验证训练健康: .12 torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log iter 404360 elapsed=7949ms loss=1.4938 0NaN/0skip; master log Step Time 活跃(avg10~7.85s, ~884-958TFLOP/s/GPU) ③验证两机GPU: .12 8卡96-100%/75GB, .29 8卡80-100%/75GB ④验证torch: .12 2.8.0+cu129/12.9 ✅ ⑤验证 S1/S2 重叠实测交付物齐备: reports/s1s2_overlap_measured.json(overlap/S2=52.16%/overlap/S1=8.05%) + reports/report_s1s2_overlap_measured_zh.html + pretrain/measure_s1s2_overlap.py ⑥latest ckpt=iter_0404000(已落盘), next save=406000(ETA~19:00, ~1640步) ⑦用户令全闭合: #1✅ #2✅ #3✅ #4✅ #5 BLOCKED #6✅ · S1/S2重叠实测已交付(#4221) · **下轮**: 训练长跑推进 · 监控 406000 ckpt 落盘 · L1 eval=410000 · #5 TE v2.19 BLOCKED 后续批次**

> 📋 **#4223 心跳（15:09）· ✅ 训练健康长跑中 · iter 404300/700000(启动10:05,已跑5h,~2300步) · avg~7.88s/~531k tok/s · 0 NaN/0 skip/0 OOM · loss~1.498 · LR=1e-3 · grad norm 0.080-0.090 · 16 GPU 78-100%(.12 8卡 80-100%/75GB + .29 8卡 78-100%/75GB)/~680-700W · py310+torch2.8.0+cu129(两机确认)+TE2.17.1+blockwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **本轮动作**: ①git pull(already up to date) ②验证训练健康: .12 torchrun PID3425736 --node_rank=0 --master_addr=10.239.2.12; worker log iter 404300 elapsed=7737ms loss=1.4984 0NaN/0skip; master log Step Time 活跃(avg5=7.88s, ~908-937TFLOP/s/GPU) ③验证两机GPU: .12 8卡80-100%/75GB, .29 8卡78-100%/75GB ④验证torch: .12 2.8.0+cu129/12.9 ✅ ⑤验证 S1/S2 重叠实测交付物齐备: reports/s1s2_overlap_measured.json(overlap/S2=52.16%/overlap/S1=8.05%) + reports/report_s1s2_overlap_measured_zh.html + pretrain/measure_s1s2_overlap.py ⑥latest ckpt=iter_0404000(已落盘), next save=406000(ETA~18:50, ~1700步) ⑦用户令全闭合: #1✅ #2✅ #3✅ #4✅ #5 BLOCKED #6✅ · S1/S2重叠实测已交付(#4221) · **下轮**: 训练长跑推进 · 监控 406000 ckpt 落盘 · L1 eval=410000 · #5 TE v2.19 BLOCKED 后续批次**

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

> 📋 **#4201 心跳（08:05）· 🔴 P0-1 packing 分析完成 · 训练健康 iter 402360/700000 · avg~7.5s/~559k · 0 NaN/0 skip · loss~1.47 · 16 GPU 100% · MemAvail .29~1219G .12~1038G · **P0-1 结论**: S1 vs S2 fill_rate 均=100.004%（Megatron 背靠背拼接+drop_last ⇒ 算法上必≈100%，与文档长度无关）⇒ 「S2 填充率低≥3-5%」判据未命中 ⇒ data-blend packing 非根因；docs/sample S2=14.24＜S1=16.30（S2 文档更长，I/O 更少）⇒ data-blend 结构性开销假说整体不成立 · 采样1M docs（seek读.idx，不占GPU不动训练）· 报告 `reports/report_p0_1_packing_efficiency_zh.md` + `reports/p0_1_packing_data.json` · **「另找」嫌疑**: ①S2单shard体积(code_combined 380GB/shard vs S1 100GB)⇒seek跨度大 ②50 vs 100 shards worker负载均衡 ③TE2.17.1 vs 2.12残余~0.1s · **待办(用户令#1-5)**: 需停训，无10AM限；#1 blockwise+402k resume(慢于当前，需fresh冒烟) #2 flash 16卡大样本 #3#4 已就位 #5 TE v2.19 BLOCKED · 下轮: 停训→blockwise→402k resume→50步冒烟（或先做#2 flash大样本对照）**

> 📋 **#4200 心跳（07:42）· 训练健康运行中 · iter~402210/700000 · avg20=7.50s/~559k tok/s · 0 NaN/0 skip/0 OOM · loss~1.47 · LR warmup 1.05e-4/1e-3 · 16 GPU 100%/75GB/678-697W · MemAvail .29=1219G .12=1038G · py310+torch2.8.0+cu128+TE2.17.1+tensorwise FP8+FP8_WGRAD=1+flash+DPA=0 · 5src/50shard TSV active · **🔴 600k BLOCKED 确认**: avg20=7.50s 远超 6.99s gate，全部 6 旋钮已穷尽 · **未测路径盘点**: M2(MBS=2)不可行(GPU 70GB/80GB，MBS=2 激活翻倍超限) · F3(activation recompute)已 OFF(默认) · F4(torch.compile)风险高(Megatron+Mamba2+FP8) · F5(FA3)未装 · **训练继续推进，等用户决策: 接受~560k 或 减code比例 或 TE v2.19 mixed FP8** · ckpt iter_402000 intact**

> 📋 **#4199 心跳（07:25）· 🔴 600k BLOCKED · 全部 compute 旋钮已穷尽 · 训练运行中(恢复 FP8_DPA=0) · iter~402006/avg5=7.53s/~557k · 0 NaN/0 skip · 16 GPU 94-100%/75GB/660-695W · MemAvail .29=1220G .12=1042G · **本轮实验**: **FP8_DPA=1 → CRASH**: `ValueError: No dot product attention backend is available for the provided inputs` (TE 2.17.1, flash attention + FP8 DPA 不兼容, all 16 ranks fail at init) → revert=0, training restarted from iter_402000 · **600k 最终结论**: 全部 6 个旋钮已测——①OVERLAP_GATHER(CRASH) ②FP8_WGRAD(噪声-0.07s) ③GPU clock(700W bound) ④FP8_DPA(CRASH) ⑤BIAS_ACT(不兼容) ⑥source merge 12→7→5(ineffective) · gap=0.4-0.5s, **根因=DATA BLEND(S1 code20%=7.0s/613k vs S2 code40%=7.4s/560k)** · **BLOCKED: 600k 在当前 S2 blend(code40%) 下不可达** · 建议: 用户重新评估 S2 code 比例(40%→20%?) 或接受 ~560k tok/s 继续训练 · common.env: FP8_RECIPE=tensorwise, BAIZE_FP8_WGRAD=1, BAIZE_FP8_DPA=0(tested+reverted), BAIZE_OVERLAP_GATHER=0(tested+reverted)**

> 📋 **#4198 心跳（06:55）· 吞吐优化实验完成 · 训练运行中 FP8_WGRAD=1 · iter~402070/avg6=7.38s/~569k · 0 NaN/0 skip · 16 GPU 100%/700W TDP/clocks 1470-1740MHz · MemAvail .12~1039G · **本轮 3 项实验**: ①**OVERLAP_GATHER=1 → CRASH**: `DistributedOptimizer.__init__` line 509 `self.model_chunks[0]` → IndexError (model_chunks list empty), launcher 不兼容 `--overlap-param-gather-with-optimizer-step` → revert=0 ②**FP8_WGRAD=1 → 噪声级改善**: avg6=7385ms vs baseline avg6=7459ms → -74ms (0.07s, <1%), loss 同基线 (1.499885 vs 1.499866), 0 NaN/0 skip → 保留=1 ③**GPU clock lock (-lgc 1980,1980) → 无效**: 两机 16 卡均 700W TDP power-limit throttle (0x4), 实际 SM 1470-1740MHz, 无法突破 700W 硬件限制 · **600k 目标评估**: gap=0.39s, 已排除 OVERLAP_GATHER(不兼容)/FP8_WGRAD(噪声)/GPU clock(700W bound), 剩余 FP8_DPA 仅影响 4/56 层(4 全注意力+52 Mamba2/MLP) → 预期 <0.05s → **600k 在当前 S2 blend(code40%) 下不可达, 根因=DATA BLEND 非 compute** · S1=7.0s/613k(code20%/7src/100shard) vs S2=7.38s/569k(code40%/5src/50shard) · 下一步: 下轮试 FP8_DPA(最后旋钮) 或 报 BLOCKED + 建议用户重新评估 S2 code 比例(40%→20%?) · common.env 改动: FP8_RECIPE=tensorwise(default was blockwise), BAIZE_FP8_WGRAD=1(was 0), BAIZE_OVERLAP_GATHER=0(tested+reverted)**

> 📋 **#4197 心跳（06:14）· 训练健康运行中 · 18 real steps avg18=7.39s/~568k · 0 NaN/0 skip/0 OOM · 16 GPU 100%/75GB/660-694W · MemAvail .29=1220G .12=1041G · iter~402028 · 训练 05:58 从 iter_402000 resume · step times 稳定 7.22-7.64s 区间 · **torch 版本确认**: py310 env 实测 torch 2.8.0+cu128(已从 2.9.0 回退), = S1 baseline 同版本 · **S1→S2 gap 根因分析**: 同 SW 栈(torch 2.8.0+TE 2.12)下 S1 blend(7src/100shard,code20%)=7.0s vs S2 blend(py308_venv,5src/50shard,code40%)=7.54s → gap=0.54s 主因=DATA BLEND 非 SW; TE 2.17.1 vs 2.12 仅差 0.1s(7.39 vs 7.54) · **未测计算优化旋钮**(common.env 全=0): ①BAIZE_OVERLAP_GATHER(重叠 param gather 与 optimizer step, DP16 通信开销大) ②BAIZE_FP8_DPA(FP8 attention) ③BAIZE_FP8_WGRAD(FP8 weight grad) · GPU throttle: .12 多卡 0x4(power slow), .29 全卡 0x4, clocks 1530-1980MHz 波动 · 下一步: 等 50 步(还差 ~32 步/~4min) → avg50 确认 ~7.4s → 停训试 OVERLAP_GATHER(stop/restart, 从 402000 或最新 ckpt resume)**

> 📋 **#4196 心跳（06:07）· py310+TE2.17.1+tensorwise 冒烟中 · 4 real steps avg=7.44s/~564k · 0 NaN/0 skip/0 OOM · 16 GPU 100%/74GB/578-618W/1830-1845MHz · MemAvail .29=1247G · iter 402004 · 训练 05:58 从 iter_402000 resume · step times: 11.22(startup)/7.28/7.64/7.48/7.37 · TFLOP/s=996/949/970/984 · **关键对比**: py308_venv(TE2.12) avg13=7.54s/557k vs py310(TE2.17.1) avg4=7.44s/564k → TE 版本差 0.1s（非主因）· **S1 baseline 7.0s/613k 差距 0.44s 需解释**: 已排除 ①source count ②attention backend ③FP8 recipe ④torch 版本(2.8.0 vs 2.9.0) ⑤TE 版本(2.12 vs 2.17.1) → **剩余嫌疑 = S1 vs S2 data blend packing 差异**(S2 code 40% vs S1 code 20%, 不同序列长度分布可能影响 packing 效率) · 下一步: 等 50 步 → 若 ~7.4s 则报告 §22 + 调查 blend packing**

> 📦 **#4195~#4182（2026-12-05~06, 吞吐实验+code merge+5src/7src/12src A/B+TE编译+torch回退+崩溃修复）** → 已归档 daily-memories/2026-12-{05,06}.md。**结论**：source count 非瓶颈(12→7→5全~7.8s FAIL)；S1→S2 gap=0.8s 根因=torch2.9+TE2.17.1+flash_attn ABI→已由 #4203(torch2.8.0+cu129 回退)+#4204(flash A/B 噪声级)+#4205(拓扑变更) 解决。


> 📋 **#4180 心跳（19:28）· code merge 进展中 · s000=131GB/370GB（~35%）· ~220MB/s · ETA ~00:00 · auto_deploy_5src.sh 已启动（PID 3170500）· 该脚本自动：① 等 10/10 .bin+.idx ② verify 5src TSV 路径 ③ backup 7src→deploy 5src TSV ④ 启动训练 ⑤ 监控 50 步 · 训练仍停 · 16 GPU 全空 · ckpt 402000 intact · WAITING=1（等 merge 完成）**

> **⚠️ 边界说明**：code merge 属 data 线职责，但 data loop 处于等待态（其 MEMORY 记"pretrain loop DEAD, awaiting decision"），双方陷入死锁。pretrain 按「目标不妥协 + 自己解决不用等 data」常驻职责主动启动 merge，并修复了脚本中的文件名 prefix bug（原脚本会因找不到文件而 abort）。merge 完成后由 pretrain 部署 5src TSV + 重启训练。

> **7src 稳态实测（19:00, iter 402010-402070, 7 data points）**：
> - step time: 402010=14.9s(startup) → 402020=7.87s → 402030=7.90s → 402040=7.72s → 402050=7.83s → 402060=7.76s → 402070=7.80s
> - **稳态 avg6 (排除 startup) = 7.81s · tok/s = 4194304/7.81 = ~537k** → ❌ FAIL (>7.4s gate, <600k target)
> - loss: 1.493→1.489→1.509→1.487→1.497→1.497→1.486 · 0 NaN · 0 skip · LR warmup(5e-6→3.5e-5)
> - MemAvail 稳态: .29=1103G · .12=927G · Anon .29=~749G · COW 已稳态 · GPU 97-100%/75GB/687-698W/1755-1920MHz
> - **关键观察**：7src Anon(749G) 远低于 12src(1.4TB)，但 step 几乎未改善(7.8s vs 7.9s) → **内存可能非唯一瓶颈**；S1=7src/666G/7.0s vs S2=7src/749G/7.8s，同 source 数差 0.8s → S2 blend 结构本身有额外开销
> - **结论**：7src FAIL → 按用户令 step 5 → 继续 code merge → 5src 重测（⚠️ 5src 也可能 FAIL，因内存已非瓶颈）

> **训练已停（19:02 执行）**：
> - .29: kill train.sh PID 1125688 + launcher 1137972 → 8 GPU 0%·0MiB ✅
> - .12: pkill -9 pretrain_launcher → 8 GPU 0%·0MiB ✅
> - iter_402000 ckpt intact（Dec 3 06:00, 4.2GB）· **latest=402000** ✅
> - 7src TSV 仍 active（blend_s2_preblend.tsv = 7src/70shard）
> - 5src TSV 在盘（blend_s2_preblend_5src.tsv, 50shard/5src）· 但 **code_combined 目录不存在**（需 data 执行 s2_code_crosssource_merge.sh）

> **⚠️ 下一步（code merge 完成后执行）**：
> 1. **确认 code merge 完成**：`ls /nas_user/app.e0031982/datasets/pre-blend-120/code_combined/.done` · 日志 `/tmp/s2_code_cross_merge.log`
> 2. **部署 5src TSV**：`cp code/baize-llm/configs/blend_s2_preblend_5src.tsv code/baize-llm/configs/blend_s2_preblend.tsv`（backup 7src）
> 3. **从 iter_402000 resume S2**：
>    ```bash
>    ssh 10.239.2.29 "setsid bash -lc 'bash /nas_train/app.e0031982/code/baize-llm/scripts/train.sh s1' > /tmp/baize_s1_5src.log 2>&1 < /dev/null &"
>    ```
> 4. **50 步冒烟**：step ≤7.4s? 0 OOM? 0 NaN? 0 skip?
> 5. **达标 → 长跑 ≥2000 步确认 >600k**；**仍 >7.0s → 按用户令 step 6 继续 web merge → 3src 重测**
> 6. 报告追加 §22

> 📦 #4177~#4175（17:03~19:00, 7src 部署+冒烟+稳态确认 FAIL+停训）→ daily-memories/2026-12-05.md


> 📦 **2026-12-03 用户令（安装 torch+TE+blockwise FP8 恢复训练）+ 2026-12-04 用户令（停止调研立即优化吞吐）+ 2026-12-03 运维令（blockwise FP8 内存清理+安全启动）** → 全部已完成，原文归档 daily-memories/2026-12-{03,04,05}.md。**结论**：torch 2.9.0+cu128 / TE 2.17.1+patched / CUDA 12.9 / blockwise FP8 / 从 iter_404000 resume / S2 blend(web40/code40/math20) / fork+nw=8+pw=0+mmap_on+120shard(12src)。production 稳定运行中。
>
> 📦 **600k 吞吐专项 21 轮调研 + P0-P4 实验（#4085~#4161）** → 全部归档 daily-memories/2026-12-{03,04,05}.md。**结论**：mixed FP8 BLOCKED（TE 2.17.1 assertion）；blockwise 上限=541k/7.74s；9 个性能旋钮就绪（train.sh L170-180）；报告 §20 已交付（report_pretrain_throughput_600k_zh.html 164KB）。
>
> 📦 **2026-12-04 用户令（停止调研立即优化吞吐）+ 2026-12-03 运维令（blockwise FP8 内存清理）+ 2026-12-04 运维令（从 iter_402000 resume·删除污染 ckpt 404k/406k）** → 全部已完成。原文归档 daily-memories/2026-12-{03,04,05}.md。

## 进度快照（#4230 · 2026-12-06 15:36）· WAITING=0

**production 状态**：**训练运行中** · py310 + **torch 2.8.0+cu129** + TE 2.17.1 + **blockwise** FP8 + FP8_WGRAD=1 + flash attn · 5src/50shard TSV active · iter ~404500/700000 · 16 GPU · avg10~7.86s/~535k tok/s · 0 NaN/0 skip/0 OOM

**✅ 拓扑变更完成（.29→.12 为 rank-0）**：
- **改动文件**: common.env(+WORKER_IP) · lib.sh(gpus_free_remote/ssh_ok→WORKER_IP) · train.sh(rank0=local/rank1=ssh swap) · verify_config.sh(getenv_key fix)
- **备份**: `baize-llm/scripts/backups_topology_20261206/`
- **启动入口**: 从 .12 直接运行 `bash train.sh s1`（不再 ssh .29）
- **拓扑**: .12=rank0(local,foreground) · .29=rank1(via ssh,background) · MASTER_ADDR=10.239.2.12
- **50 步冒烟**: 80+ 步完成 · step times: 26.17s(startup)/8.32s(warmup)/7.66/8.08/7.71/7.77/7.75/7.59 · avg6(steady)=7.76s/~540k · 0NaN/0skip · 16GPU 100%
- **verify_config.sh**: PASS (md5=f2277b1f9ad78cb052f0fa60dffb283e)

**冻结配置全合规（7项 + #8组 全 ✅）**：
| # | 项 | 状态 |
|:--|:--|:--|
| 1 | FP8_RECIPE=blockwise | ✅ |
| 2 | 精度=FP8 | ✅ |
| 3 | GBS=256×seq=16384 | ✅ |
| 4 | torch 2.8.0+cu129 | ✅ |
| 5 | attention=flash | ✅ |
| 6 | CUDA 12.9 | ✅ |
| 7 | S2 code=40%/5src | ✅ |
| 8.1-8.9 | 全部 | ✅ |

**下一轮唤醒动作**：
1. **检查训练健康**：`grep 'Step Time' /tmp/baize_s1_baize2b_master.log | tail -5` + `tail -5 /tmp/baize_s1_baize2b_worker.log`
2. **ckpt 安全**：save-interval=2000，下一个 ckpt = iter_406000（ETA ~18:45）
3. **L1 评测**：下一个 10k 边界 = iter_410000
4. **#5 TE v2.19+mixed FP8**：BLOCKED，后续批次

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