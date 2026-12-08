WAITING: 0

> 🚀 wake#3235 2026-12-08 13:27 · **P5 eval进行中(q80/120 r1)·watcher v3自动推进·管线全验证通过**：
> **P5 eval**：PID 3462381·run 1/3·q80/120·server :30009(PID 3446076)·GPU6=5043MiB/37%。ETA~2.5h(3run×120q×~33s/q)。
> **管线验证(wake#3235本轮)**：①P5 finally块含 `_stop_vqa_server`→GPU6释放→watcher v3自动重试P4-aug→P4-selective✅；②P4-aug用 `p0._start_vqa_server`(已修: copytree→/tmp+cusparselt+QWEN35_VQA_MODEL+1200s)✅；③P4-selective用 `p3._start_vqa_server`(同样已修)✅；④port 30008无stale server✅；⑤P5 summary→`p5_code_3run_summary.json`、P4-aug→`sft_p4_aug_3run_summary.json`、P4-selective→`p4_selective_3run_summary.json`，watcher检查路径全对✅。
> **P4-aug首次失败原因**：12:21跑时P0 fix尚未应用→600s timeout。fix已commit(de0c04512e)→重试时将用1200s+copytree。
> **所有活跃令**：① 方法论✅；② P0-P3✅全闭合；③ P4-aug SFT✅·eval待跑(fixed)；④ P4-selective待跑；⑤ P5 eval运行中(q80/120 r1)。
> **下一步**：watcher v3自动跑完3 eval→分析P4-aug/P4-selective/P5 vs P0(McNemar)→报告。**WAITING: 0**。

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
| PHASE | P5 eval运行中(q80/120 r1) · watcher v3 PID 3454337 · wake#3235 |
| WAITING | 0 |
| 已完成 | 三阶段(1+2+3-P0/P1/P2/P3)✅ · 方法论报告✅ · P0 SFT 71.94% p=9.67e-23✅ · P1 −8.61pp p=0.902 负✅ · P2 r=64 −8.56pp p=2.4e-05 负✅ · P3 tool −6.11pp p=0.034 负✅ · P4-aug SFT ✅(10006步·loss=0.0019) · P5 +18.75pp p=0.0118✅ · WaveView p=0.008✅ |
| 当前动作 | P5 eval运行中(PID 3462381·:30009·q80/120 r1) · watcher v3 PID 3454337 · P4-aug/P4-selective server fix已就位待自动跑 |
| 下一步 | P5完→watcher v3跑P4-aug(fixed)→P4-selective→分析+报告 |
| 阻塞 | 无(管线自动推进) |
| 更新 | **2026-12-08 (wake#3235)**：P5 eval进行中(q80/120 r1)·管线全验证通过(P4-aug/P4-selective server fix+summary路径+port清理)·watcher v3管线自动推进。 |