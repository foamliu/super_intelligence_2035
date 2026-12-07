WAITING: 0

> 🚀 wake#2205 2026-12-07 10:00 · **NFS 间歇可用·P4-aug SFT 训练已启动(慢)·P4 selective 被跳过需补跑**：
> **重大进展**：watcher PID 1609834 在 09:49 探测到 NFS 短暂恢复（torch OK），启动 P4 管线。
> - **P4 selective**：09:49 启动→NFS 再 jam（torch>90s）→ exit=1 **被跳过**。⚠️ 需后续手动补跑（`bash p4_auto_launch.sh 30008 3 6`）。
> - **P4-aug SFT**：09:50 启动→NFS OK（torch OK at 09:50:42）→ prep 跳过（CoT 已存在）→ **SFT 训练中**（PID 1615897·state=D·NFS I/O wait·已读 153MB/~2MB per 30s·GPU6 仍 0% util 未上卡）。
> - 训练进度：模型加载阶段，受 NFS jam 严重影响（预估加载需数小时）。watcher 在 P4-aug 完成后自动跑 P5。
> NFS 当前仍 jam（`timeout 30 torch import` → EXIT=124·load avg=188）。**infra 失败（铁律2）**。
> research 日报 2026-12-07 对 vision 建议：① EviPilot(2612.05163) code harness+证据回考→WaveView 增益测；② Route-then-Refine(2612.03260) 多任务先路由再适配→分报 routing/within-task acc。**记为未来方向，本轮不动**。
> **GPU6=4MiB(被P4-aug训练占用但未上卡)·GPU7=被占(Qwen2.5-Coder-14B :8095)·:30001/30003 DOWN**。loop PID 2892011 健在。**WAITING: 0**。

> 📦 wake#2204（2026-12-07 09:51·NFS jam·新watcher自启）已降级至 `daily-memories-vision/2026-12-07.md`。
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
| PHASE | P4-aug SFT 训练中(NFS慢) · P4 selective 被跳过需补跑 · watcher PID 1609834 监控中 · 三阶段(P0-P3)全闭合 ✅ |
| WAITING | 0 |
| 已完成 | 三阶段(1+2+3-P0/P1/P2/P3)✅ · 方法论报告✅ · P0 SFT 71.94% p=9.67e-23✅ · P1 −8.61pp p=0.902 负✅ · P2 r=64 −8.56pp p=2.4e-05 负✅ · P3 tool −6.11pp p=0.034 负✅ · P5 +18.75pp p=0.0118✅ · WaveView p=0.008✅ · P5(code-aug)脚本+预注册✅ |
| 当前动作 | P4-aug SFT 训练 PID 1615897 (state=D·NFS I/O wait·09:52起·模型加载中) · watcher 等其完成后自动跑 P5 |
| 下一步 | ① 等 P4-aug SFT 完成→自动 eval ② watcher 自动跑 P5 ③ 手动补跑 P4 selective ④ 分析+更新报告 |
| 阻塞 | NFS jam（load avg=188·pretrain 双机16卡饱和·ETA≈12-25）致模型加载极慢 · 远期：pretrain ckpt ETA≈2026-12-25 |
| 更新 | **2026-12-07 (wake#2205)**：NFS 间歇可用·watcher 09:49 探测恢复→P4 selective 跳过(NFS再jam)→P4-aug SFT 启动(09:52·PID 1615897·state=D·慢)·GPU6 4MiB未上卡·GPU7 被占·:30001/30003 DOWN。 |