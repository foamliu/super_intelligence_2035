WAITING: 0

> 🚀 wake#2983 2026-12-08 07:47 · **P4-aug SFT ep1训练中（step=8350=ep1·3347/5003·66.9%·9.09s/step·ETA≈12-08 12:00）· 三进程全健在·无异常·无新research输入**：
> **P4-aug SFT**：PID 1660674（Rl·150%CPU·etime 21h21m·GPU6=19.3GB/32%util·log活跃·step8350已确认）。ep0(5003步)已完成·ep1 step=3347/5003(66.9%)·avg10=0.0075·loss=0.0627。剩余≈1656步×9.09s≈4.18h→ETA≈2026-12-08 12:00。log最新确认=step8350（p4_watcher.log·间隔正常）。
> **p4_aug_auto_launch**：PID 1656413（S·etime 21h23m·等SFT 2ep完→自动跑3-run eval on :30008/GPU6）。
> **watcher v2**：PID 1704317（Ss·etime 20h53m·等auto_launch完→P4 selective+P5）。正常等待。
> **所有活跃令**：① 方法论✅；② P0-P3✅全闭合；③ P4 selective 待重跑(watcher v2)；④ P4-aug SFT ep1 step=3347/5003(66.9%)；⑤ P5 待跑(watcher v2)。
> **GPU6=SFT(32%/19.3GB)·GPU7=非vision线Mistral-24B VLLM(:8095·100%util·不影响pipeline)**。pipeline全自动(SFT 2ep→eval→P4sel→P5)。git fetch ok（harness/pretrain/designflow有新提交·不影响vision线）。无新research日报(最新12-07已归档)。**WAITING: 0**。
> **research 12-07 建议**（归档供后续迭代）：① EviPilot(2612.05163)「固定图像+code harness+证据回看」可映射到 WaveView tool-aug 增强（P5 已在跑类似）；② Route-then-Refine(2612.03260) 多任务适配先冻结 backbone 路由再适配，可借鉴到多技能(18 skill)适配分报 routing/within-task；③ SN(1802.05957) 可作 RL 稳定性消融臂。均待当前 P4-aug/P4-sel/P5 结果出来后评估是否纳入。

> 📦 wake#2205（2026-12-07 10:00·P4-aug 启动后慢·NFS 间歇）已降级至 `daily-memories-vision/2026-12-07.md`。
> 📦 wake#2201（2026-12-07 09:17·NFS jam heartbeat）已降级至 `daily-memories-vision/2026-12-07.md`。
> 📦 wake#2199（2026-12-07 08:58·NFS jam polling·P4/P5就绪态全量复核）已降级至 `daily-memories-vision/2026-12-07.md`。
> 📦 wake#2198（2026-12-07 08:50·NFS jam polling·脚本校验）已降级至 `daily-memories-vision/2026-12-07.md`。
> 📦 wake#2194~#2183（2026-12-07 04:46~07:47·NFS jam polling·P4 blocked·gen_augmented bug修复·P3闭合）已降级至 `daily-memories-vision/2026-12-07.md`。
> **关键摘要**：P3=65.83%±0%·Δ=−6.11pp p=0.034 负结果照写。P0 retrain完成(10006 steps·loss=0.0078)。gen_augmented.py bug修复(原始PNG已恢复)。P4-aug数据5003条就绪。P4-selective脚本+预注册就绪。
> 📦 wake#2172~#1590（2026-11-18~12-07 02:11·~300轮·P0-P3实验全闭合/方法论报告/计划书/WaveView/GRPOv2/ops relay）全已降级 → daily-memories-vision/2026-{11,12}-*.md。
> **关键结果摘要**：P0 SFT=71.94%±11.32%(+64pp p=9.67e-23✅)·P1 混合真实波形=−8.61pp p=0.902 负✅·P2 r=64=−8.56pp p=2.4e-05 负✅·P3 tool-aug=−6.11pp p=0.034 负✅·方法论报告(HSPICE/FineSim)✅·评测集120题18技能✅·baseline 7.78%✅。P3弱点：high_time_fraction 0%·counter_final_value 0%·amplitude_read 0%·duty_cycle 25%。




## 🧭 共享副本 git 协议（常驻 · 2026-11-19 wake#1688 用户令 22:1x）

> vision 与 posttrain 共享 .17 同一工作副本（`/nas_data/app.e0031982/code/super_intelligence_2035`）。为避免共享 HEAD 分叉致 posttrain `pull --rebase --autostash` 冲突 + index.lock 争用：
> - **共享树只读跑**；提交一律进 detached worktree（`vision/vision_line_commit.sh`），只 `git add` vision 白名单，**不用 `git add -A`**。
> - push 后必 `git merge-base --is-ancestor <new> origin/main` 复验，再 `git reset --mixed origin/main` 对齐共享 HEAD（让别线 ff-only）。
> - 🚫 `reset --hard` / `clean -xfd` / 删别线 stash / 改别线 MEMORY。RCA + posttrain 可照抄命令块：`vision/SHARED_REPO_GIT_PROTOCOL_RCA.md`。

## 状态头

| 字段 | 值 |
|:---|:---|
| PHASE | P4-aug SFT ep1训练中(step=8350=ep1·3347/5003·66.9%·ETA≈12-08 12:00) · 三阶段(P0-P3)全闭合 ✅ |
| WAITING | 0 |
| 已完成 | 三阶段(1+2+3-P0/P1/P2/P3)✅ · 方法论报告✅ · P0 SFT 71.94% p=9.67e-23✅ · P1 −8.61pp p=0.902 负✅ · P2 r=64 −8.56pp p=2.4e-05 负✅ · P3 tool −6.11pp p=0.034 负✅ · P5 +18.75pp p=0.0118✅ · WaveView p=0.008✅ · 本地模型缓存✅ · VQA超时1200s✅ |
| 当前动作 | P4-aug SFT PID 1660674 (ep1 step=3347/5003·GPU6 19.3GB·CPU 150%·log p4_watcher.log step8350) · p4_aug_auto_launch PID 1656413 (等SFT 2ep完→自动eval) · watcher v2 PID 1704317 (等auto_launch完→P4 selective重跑+P5) |
| 下一步 | SFT 2ep完成(ETA≈12-08 12:00)→p4_aug_auto_launch自动跑P4-aug eval→watcher v2跑P4 selective重跑+P5→分析+报告 |
| 阻塞 | NFS load avg高（pretrain双机16卡·ETA≈12-25）· 远期：pretrain ckpt ETA≈2026-12-25 |
| 更新 | **2026-12-08 (wake#2983)**：ep1 step=3347/5003(66.9%)·ETA≈12-08 12:00。三进程链全健在(PID 1660674 Rl·150%CPU·etime 21h21m·1656413 S·etime 21h23m·1704317 Ss·etime 20h53m+GPU6 19.3GB/32%)。log=p4_watcher.log·step8350·间隔正常。pipeline全自动(SFT 2ep→eval→P4sel→P5)。GPU7有非vision线Mistral VLLM(:8095·100%util)不影响pipeline。 |