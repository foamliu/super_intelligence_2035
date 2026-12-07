WAITING: 0

> 🚀 wake#2233 2026-12-07 12:50 · **P4-aug SFT 训练中（step~855/5003 ep0·loss avg10≈0.018·9.36s/step·总10006步·ETA≈2026-12-08 12:45）· 修复：杀掉孤儿重复 SFT 进程 PID 1684399（ppid=1·与主进程 1660674 同时占 GPU6 各 19GB 竞争·会导致 adapter 写入冲突）· 三进程链全健在**：
> **P4-aug SFT**：PID 1660674（R state·etimes=8703s·GPU6=31%util/19GB after orphan kill）。日志最后 flush step=850 loss=0.0060 avg10=0.0180 (850/5003 ep0·12:49)。当前≈step855。总10006步(5003×2ep)·剩余~9151步·ETA≈2026-12-08 12:45。loss 收敛良好(step1=1.47→step850 avg10=0.018)。
> **⚠️ 修复记录**：发现孤儿 SFT 进程 PID 1684399（ppid=1·无 watcher·写 /tmp/p4_aug_sft_train.log·step=700）与主 SFT PID 1660674（auto_launch 1656413 子进程·写 p4_watcher.log·step=850）同时训练，各占 GPU6 19GB=38GB。1684399 系游离重复启动（无 auto_launch 父链·无 watcher），杀掉后 GPU6 降至 19GB，主进程正常推进（800→850）。adapter 目录仍空（训练结束才保存），未受冲突。
> **p4_aug_auto_launch**：PID 1656413（S·etimes=8740s·等待 SFT 子进程完成→自动跑 eval）。
> **watcher v2**：PID 1704317（Ss·etimes=7053s·等 PID 1656413 完成后自动跑 ① P4 selective 重跑 → ② P5 code-augmented eval）。日志 `p4p5_watcher_v2.log`。
> 所有活跃令状态：① 方法论报告✅；② 三阶段 P0-P3✅全闭合；③ P4 selective 待重跑(watcher v2 接管)；④ P4-aug SFT 进行中(step~855/5003 ep0)；⑤ P5 待跑(watcher v2 接管)。
> **GPU6=SFT训练中(31%util/19GB after orphan kill)·GPU7=空闲·:30001/30003 DOWN**。loop PID 2892011 健在。共享树 behind 1·别线在途文件未碰·pull 待其提交。**WAITING: 0**。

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
| PHASE | P4-aug SFT 训练中(step~855/5003 ep0·9.36s/step·总10006步·ETA≈2026-12-08 12:45·杀掉孤儿重复进程1684399) · 三阶段(P0-P3)全闭合 ✅ |
| WAITING | 0 |
| 已完成 | 三阶段(1+2+3-P0/P1/P2/P3)✅ · 方法论报告✅ · P0 SFT 71.94% p=9.67e-23✅ · P1 −8.61pp p=0.902 负✅ · P2 r=64 −8.56pp p=2.4e-05 负✅ · P3 tool −6.11pp p=0.034 负✅ · P5 +18.75pp p=0.0118✅ · WaveView p=0.008✅ · 本地模型缓存✅ · VQA超时1200s✅ |
| 当前动作 | P4-aug SFT PID 1660674 (step~855/5003 ep0·GPU6 31%util/19GB·loss avg10≈0.018·孤儿进程1684399已杀) · p4_aug_auto_launch PID 1656413 (等SFT完→自动eval) · watcher v2 PID 1704317 (等auto_launch完→P4 selective+P5) |
| 下一步 | SFT完成→p4_aug_auto_launch自动跑P4-aug eval→watcher v2跑P4 selective重跑+P5→分析+报告 |
| 阻塞 | NFS load avg高（pretrain双机16卡·ETA≈12-25）· 共享树behind 1待别线提交 · 远期：pretrain ckpt ETA≈2026-12-25 |
| 更新 | **2026-12-07 (wake#2233)**：杀掉孤儿重复SFT进程1684399(与主进程1660674竞争GPU6各19GB)·主进程step~855/5003 ep0正常推进·ETA 12-08 12:45。三进程链全健在。 |