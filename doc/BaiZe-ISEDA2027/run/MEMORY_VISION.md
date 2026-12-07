WAITING: 0

> 🚀 wake#2208 2026-12-07 10:2x · **P4-aug SFT 训练中（NFS 仍慢但可工作）· 本地模型缓存已就位·VQA 超时 600→1200s**：
> **本轮改进**：① 模型本地缓存 `/tmp/Qwen3.5-2B`(4.3G) 已复制完成；② 所有 launch 脚本（p4_auto/p4_aug_auto/p5_auto）更新为检测到本地副本时自动设 `QWEN35_VQA_MODEL=/tmp/Qwen3.5-2B`；③ `stage3_p3_tool.py:_start_vqa_server` 超时 600s→1200s + 本地模型路径注入。
> **P4 selective 本轮失败**：VQA server 在 600s 内未就绪（NFS jam 导致模型初始化极慢，state=D）→ 已 kill 僵尸 VQA 进程（PID 1639374）释放 GPU6。
> **P4-aug SFT 进行中**：PID 1660674（state=D·NFS I/O wait·从 NFS 加载模型中·GPU6 仍 0MiB）。watcher PID 1635668 健在。
> **预期**：当前 SFT 从 NFS 加载（慢但最终会完成）；后续 eval/P5/下轮 P4 均会用本地缓存（快）。
> 所有活跃令状态：① 方法论报告✅；② 三阶段 P0-P3✅全闭合；③ P4 selective 首次失败(VQA timeout)·待重试；④ P4-aug SFT 进行中；⑤ P5 待跑。
> **infra**：NFS 仍 jam（load avg≈185·pretrain 双机16卡）· **infra 失败（铁律2）**。
> **GPU6=free(0MiB·SFT 加载中)·GPU7=被占(Qwen2.5-Coder :8095)·:30001/30003 DOWN**。loop PID 2892011 健在。**WAITING: 0**。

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
| PHASE | P4-aug SFT 训练中(NFS慢但可工作) · 本地模型缓存就位 · VQA 超时 600→1200s · 三阶段(P0-P3)全闭合 ✅ |
| WAITING | 0 |
| 已完成 | 三阶段(1+2+3-P0/P1/P2/P3)✅ · 方法论报告✅ · P0 SFT 71.94% p=9.67e-23✅ · P1 −8.61pp p=0.902 负✅ · P2 r=64 −8.56pp p=2.4e-05 负✅ · P3 tool −6.11pp p=0.034 负✅ · P5 +18.75pp p=0.0118✅ · WaveView p=0.008✅ · P5(code-aug)脚本+预注册✅ · 本地模型缓存✅ |
| 当前动作 | P4-aug SFT PID 1660674 (NFS慢加载中) · watcher PID 1635668 · 后续 eval/P5/下轮 P4 均用本地缓存 |
| 下一步 | SFT 完成 → watcher 自动跑 P4-aug eval → P5 → 下轮 P4 selective(本地缓存+1200s超时) → 分析+更新报告 |
| 阻塞 | NFS 仍 jam（load avg≈185·pretrain 双机16卡饱和·ETA≈12-25）· 远期：pretrain ckpt ETA≈2026-12-25 |
| 更新 | **2026-12-07 (wake#2208)**：本地模型缓存4.3G✅·launch脚本全更新(local model)·VQA超时600→1200s·P4 selective失败(VQA timeout)待重试·P4-aug SFT进行中。 |