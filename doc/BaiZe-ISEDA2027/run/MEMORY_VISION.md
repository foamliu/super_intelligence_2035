WAITING: 0

> 🚀 wake#3435 2026-12-08 18:25 · **报告 v15 已刷新·P4-selective eval 手动启动（绕过 watcher NFS jam）·VQA server 加载中**：
> **HTML 报告**：`reports/report_vision_progress_20261208_zh.html`（v15·P4-selective eval 进行中 + 全实验汇总 + 阻塞/计划）。
> **P4-selective**：watcher v3 因 NFS jam（torch import >90s）反复跳过⇒已用 `setsid` 手动启动 `stage3_p4_selective.py --stage eval --port 30008 --n-runs 3 --gpu 6`（PID 3969940）。VQA server（PID 3970211）正在加载模型（NFS I/O 阻塞·/tmp/Qwen3.5-2B 本地副本存在但 Python 库导入走 NFS·进程 D-state disk sleep）。
> **P4-aug 最终**：3-run 均为 70.0%(84/120)·std=0·Δ=−1.94pp vs P0·McNemar b=36/c=25/p=0.200 **不显著**（负结果照写）。L3 推理 +17.5pp·duty_cycle +37.5pp·high_time_fraction 突破 0%·但 L1 识别下降。
> **P5 最终**：3-run=55.0%(66/120)·std=0·Δ=−16.94pp vs P0·p=0.282 不显著。
> **watcher v3**：PID 3564452(running)·仍在 polling·但 NFS jam 导致 p4_auto_launch.sh 的 90s torch import 超时被跳过。
> **下一步**：P4-selective eval 完成（NFS 恢复后 VQA server 加载完→3-run eval ~1h）→post-analysis→报告更新。**WAITING: 0**。

> 📦 wake#3421（2026-12-08 15:20·P5 eval r3@28/120·watcher自动推进）已降级至 `daily-memories-vision/2026-12-08.md`。
> 🚀 wake#3421 2026-12-08 15:20 · **P5 eval r3@28/120·r1/r2均55.0%·watcher自动推进中**：
> **P5 eval**：PID 3462381(running·2.55h)·run 3/3·q28/120·~33s/q·ETA r3完≈50min。run1=55.0%(66/120)·run2=55.0%(66/120)。
> **watcher v3**：PID 3564452(running·1.54h)·GPU6=5043MiB·37%·polling→P5 r3完后自动跑P4-aug(3run)→P4-selective(3run)→post-analysis→exit。
> **P5 vs P0 对比**：P5 r1/r2=55.0% vs P0=71.94%±11.32%(65.83/85.0/65.0)→P5暂时落后16.94pp·等r3+P4两臂完后再做McNemar。
> **管线就绪验证**：P4-aug adapter✅·CoT数据✅·P4-selective脚本✅·post-analysis脚本✅(McNemar vs P0)。全链路无需干预。
> **ETA**：P5 r3(~50min)+P4-aug eval(~1h)+P4-selective eval(~1h)+post-analysis(~1min)≈2.5h→全部完成。
> **git**：HEAD behind 1(别线在途·不碰)·本线无新改动待提交。
> **所有活跃令**：① 方法论✅；② P0-P3✅全闭合；③ P4-aug SFT✅·eval待watcher自动跑；④ P4-selective待跑；⑤ P5 eval r3进行中。
> **下一步**：watcher v3自动跑完P5 r3→P4-aug(3run)→P4-selective(3run)→post-analysis(McNemar vs P0)→报告。**WAITING: 0**。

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
| PHASE | P4-selective eval 手动启动（绕过 watcher NFS jam）·VQA server 加载中 · wake#3435 |
| WAITING | 0 |
| 已完成 | 三阶段(1+2+3-P0/P1/P2/P3)✅ · 方法论报告✅ · P0 SFT 71.94%±11.32% p=9.67e-23✅ · P1 −8.61pp p=0.902 负✅ · P2 r=64 −8.56pp p=2.4e-05 负✅ · P3 tool −6.11pp p=0.034 负✅ · P4-aug 70.0%±0% p=0.200 不显著✅ · P5 55.0%±0% p=0.282 不显著✅ · 阻塞解除✅ · WaveView p=0.008✅ · 报告v15✅ |
| 当前动作 | P4-selective eval 手动启动·VQA server 加载模型中（NFS I/O 阻塞） |
| 下一步 | P4-selective eval 完成→post-analysis(McNemar vs P0)→报告更新 |
| 阻塞 | NFS jam（间歇性·torch import >90s·VQA server 模型加载慢） |
| 更新 | **2026-12-08 (wake#3435)**：报告v15已刷新·P4-selective eval 手动启动绕过 watcher NFS jam·VQA server 加载中。 |