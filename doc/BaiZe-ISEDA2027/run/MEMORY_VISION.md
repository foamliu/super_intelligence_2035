WAITING: 0

> 🚀 wake#2206 2026-12-07 10:10 · **P4-aug SFT 因 GPU OOM 失败(已修)·watcher 已重启·等 NFS 恢复自动重跑**：
> **P4-aug SFT 训练失败根因**：`stage_sft()` 用 `device="cuda"`(=cuda:0) 加载模型到 GPU0，而非 `--gpu 6` 指定的 GPU6 → `CUDA OOM`（GPU0 被别线占满 42.87GiB）。
> **修复**：① `p4_aug_auto_launch.sh` SFT 步骤加 `CUDA_VISIBLE_DEVICES=$GPU` 前缀 → `cuda:0` 映射到物理 GPU6；② `p5_auto_launch.sh` NFS 检查 timeout 30s→180s（与 watcher 一致）。
> **watcher 已重启**：PID 1635668（ppid=1·10:10 起）·每 5min 轮询 NFS·恢复后自动跑 P4 selective→P4-aug SFT+eval→P5。
> 所有活跃令状态：① 方法论报告✅；② 三阶段 P0-P3✅全闭合；③ P4+P5 等 NFS 恢复·watcher 自动触发（已修 GPU bug）。
> NFS 当前仍 jam（`timeout 30 torch import` → EXIT=124·load avg=188）。**infra 失败（铁律2）**。
> **GPU6=free(0MiB)·GPU7=被占(Qwen2.5-Coder-14B :8095)·:30001/30003 DOWN**。loop PID 2892011 健在。**WAITING: 0**。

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
| PHASE | P4-aug GPU bug 已修 · watcher PID 1635668 等 NFS 恢复自动重跑 · 三阶段(P0-P3)全闭合 ✅ |
| WAITING | 0 |
| 已完成 | 三阶段(1+2+3-P0/P1/P2/P3)✅ · 方法论报告✅ · P0 SFT 71.94% p=9.67e-23✅ · P1 −8.61pp p=0.902 负✅ · P2 r=64 −8.56pp p=2.4e-05 负✅ · P3 tool −6.11pp p=0.034 负✅ · P5 +18.75pp p=0.0118✅ · WaveView p=0.008✅ · P5(code-aug)脚本+预注册✅ |
| 当前动作 | watcher PID 1635668 (ppid=1·10:10起) 每 5min 轮询 NFS · 恢复后自动 P4 selective→P4-aug(已修CUDA_VISIBLE_DEVICES)→P5 |
| 下一步 | NFS 恢复 → watcher 自动跑 ① P4 selective eval ② P4-aug SFT+eval ③ P5 code-aug eval → 分析+更新报告 |
| 阻塞 | NFS jam（load avg=188·pretrain 双机16卡饱和·ETA≈12-25）· 远期：pretrain ckpt ETA≈2026-12-25 |
| 更新 | **2026-12-07 (wake#2206)**：P4-aug SFT 因 GPU OOM 失败(device=cuda→GPU0)→已修(CUDA_VISIBLE_DEVICES)·P5 timeout 30→180s·watcher 重启 PID 1635668·NFS 仍 jam。 |