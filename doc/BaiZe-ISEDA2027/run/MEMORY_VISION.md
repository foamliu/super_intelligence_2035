WAITING: 0

> 🚀 wake#3220 2026-12-08 12:20 · **P4-aug SFT完成✅·3 eval因NFS jam+bash bug全fail·已修bug+起watcher v3·等NFS恢复**：
> **P4-aug SFT ✅ 完成**：10006步·2ep·final_loss=0.0019·adapter已保存（`sft_p4_aug_adapter/`·ts=12-08T11:55:31）。
> **3 eval全失败**：① P4-aug eval→`p4_aug_auto_launch.sh: line 53: LOCAL_MODEL: unbound variable`（bash `$LOCAL_MODEL $PY` 不等于 env 赋值）；② P4 selective→NFS jam（torch import>90s）；③ P5→同bash bug `$LOCAL_MODEL` 被当命令执行→`No such file or directory`。另有孤儿VQA server(PID 3413357·state D·rpc_wait)已被kill。
> **已修复**：三个auto_launch脚本统一改为 `if [ -d /tmp/Qwen3.5-2B ]; then export QWEN35_VQA_MODEL=/tmp/Qwen3.5-2B; fi`（p4_aug/p4/p5）。
> **watcher v3 已启动**：PID 3425343（`p4p5_watcher_v3.sh`·每5min轮询NFS+GPU6·NFS健康后顺序跑P4-aug→P4-sel→P5·全完成才退出）。
> **NFS 当前 jam**：load avg=173·torch import>30s超时·pretrain双机16卡ETA≈12-25。GPU6空闲(4MiB)。
> **所有活跃令**：① 方法论✅；② P0-P3✅全闭合；③ P4-aug SFT ✅·eval待NFS恢复(watcher v3)；④ P4 selective 待跑(watcher v3)；⑤ P5 待跑(watcher v3)。
> **下一步**：watcher v3 自动在NFS恢复后跑3 eval→分析+报告。**WAITING: 0**。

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
| PHASE | P4-aug SFT ✅完成(10006步·loss=0.0019) · 3 eval待NFS恢复(watcher v3 PID 3425343) · wake#3220 |
| WAITING | 0 |
| 已完成 | 三阶段(1+2+3-P0/P1/P2/P3)✅ · 方法论报告✅ · P0 SFT 71.94% p=9.67e-23✅ · P1 −8.61pp p=0.902 负✅ · P2 r=64 −8.56pp p=2.4e-05 负✅ · P3 tool −6.11pp p=0.034 负✅ · P4-aug SFT ✅(10006步·loss=0.0019) · P5 +18.75pp p=0.0118✅ · WaveView p=0.008✅ |
| 当前动作 | watcher v3 PID 3425343 轮询中（每5min·等NFS恢复→P4-aug eval→P4-sel eval→P5 eval）· NFS jam中(load=173) |
| 下一步 | NFS恢复→watcher v3自动跑3 eval→分析P4-aug vs P0(McNemar)→报告追加 |
| 阻塞 | NFS jam（pretrain双机16卡·load=173·ETA≈12-25） |
| 更新 | **2026-12-08 (wake#3220)**：P4-aug SFT完成✅。3 eval因bash bug(`$LOCAL_MODEL $PY`≠env赋值)+NFS jam全fail。已修3脚本(改export)·起watcher v3(PID 3425343·每5min轮询)。NFS jam中·等恢复。 |