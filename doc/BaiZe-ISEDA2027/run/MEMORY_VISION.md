WAITING: 0

> 🚀 wake#2315 2026-12-07 16:56 · **P4-aug SFT 训练中（step=2400/5003 ep0·loss avg10=0.0293·9.38s/step·总10006步(2ep)·ETA≈2026-12-08 12:45）· 三进程链全健在**：
> **P4-aug SFT**：PID 1660674（Rl·etimes=390min·GPU6=32%util/19GB）。最后 step=2400 loss=0.0297 avg10=0.0293 (2400/5003 ep0)。剩余~7606步(全10006)·ETA≈2026-12-08 12:45。loss 收敛良好(avg10 0.004~0.075波动，整体下降趋稳)。日志写入 p4_watcher.log。本地模型缓存 /tmp/Qwen3.5-2B 就绪。
> **p4_aug_auto_launch**：PID 1656413（S·etimes=390min·等SFT完→自动跑3-run eval on :30008）。
> **watcher v2**：PID 1704317（Ss·etimes=360min·等auto_launch完→P4 selective+P5）。正常等待。
> 所有活跃令：① 方法论✅；② P0-P3✅全闭合；③ P4 selective 待重跑(watcher v2)；④ P4-aug SFT step=2400/5003 ep0；⑤ P5 待跑(watcher v2)。
> **GPU6=SFT(32%/19GB)·GPU7=空闲**。loop PID 2892011 健在。git fetch OK（behind 4·harness/pretrain提交·不影响vision）。research 日报 12-07 含 EviPilot(2612.05163·固定图+code harness+证据回看→WaveView P6+)/Route-then-Refine(2612.03260·多任务路由适配)+SN作者回信(1802.05957·1次幂迭代足够) 可作 P6+ 参考。**WAITING: 0**。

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
| PHASE | P4-aug SFT 训练中(step=2400/5003 ep0·9.38s/step·总10006步2ep·ETA≈2026-12-08 12:45) · 三阶段(P0-P3)全闭合 ✅ |
| WAITING | 0 |
| 已完成 | 三阶段(1+2+3-P0/P1/P2/P3)✅ · 方法论报告✅ · P0 SFT 71.94% p=9.67e-23✅ · P1 −8.61pp p=0.902 负✅ · P2 r=64 −8.56pp p=2.4e-05 负✅ · P3 tool −6.11pp p=0.034 负✅ · P5 +18.75pp p=0.0118✅ · WaveView p=0.008✅ · 本地模型缓存✅ · VQA超时1200s✅ |
| 当前动作 | P4-aug SFT PID 1660674 (step=2400/5003 ep0·GPU6 32%util/19GB·loss avg10=0.0293) · p4_aug_auto_launch PID 1656413 (等SFT完→自动eval) · watcher v2 PID 1704317 (等auto_launch完→P4 selective重跑+P5) |
| 下一步 | SFT完成→p4_aug_auto_launch自动跑P4-aug eval→watcher v2跑P4 selective重跑+P5→分析+报告 |
| 阻塞 | NFS load avg高（pretrain双机16卡·ETA≈12-25）· git behind 4(harness/pretrain提交·不影响vision) · 远期：pretrain ckpt ETA≈2026-12-25 |
| 更新 | **2026-12-07 (wake#2315)**：step=2400/5003 ep0·loss avg10=0.0293·ETA≈12-08 12:45。三进程链全健在。git fetch OK(behind 4·harness/pretrain提交·不影响vision)。research 日报 12-07 含 EviPilot(2612.05163·固定图+code harness+证据回看→WaveView P6+)/Route-then-Refine(2612.03260·多任务路由适配)+SN作者回信(1802.05957·1次幂迭代足够) 可作 P6+ 参考。pipeline全自动(SFT→eval→P4sel→P5)。GPU7空闲。 |