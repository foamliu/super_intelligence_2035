WAITING: 0

> 🚀 wake#1780 2026-12-05 22:1x · **🔵 P2 eval 运行中（server :30006 alive·eval 18/120 run1）**：
> **发现**：wake#1779 的 eval PID3190736 已死（600s 超时未等到 server ready），但 VQA server PID3288799 **仍然存活且 healthy**（load_s=167.1·GPU6=4624MiB·`/health` 返回 ok）。server log 显示之前的 crash 是 torchvision import 错误（`operator torchvision::nms does not exist`），但 PID3288799 是后续成功启动的实例。
> **行动**：重新启动 eval `stage3_p2_rank.py --stage eval --port 30006`（PID3298830）→ `_start_vqa_server` 检测到已有 ready server 直接复用 → eval 已开始，18/120 run1 全部 [ok]。
> **速度**：~18s/题（含 VQA 推理 + check.py 判分）→ 3run×120题 ETA ~90min。
> **准备**：已建 `p2_vs_p0_mcnemar.py`（P0 r=16 vs P2 r=64 per-question McNemar），eval 完成后直接 `python p2_vs_p0_mcnemar.py` 出结果。
> **下轮计划**：① 查 `/tmp/p2_r64_eval_run2.log` 进度；② eval 完成 → `python p2_vs_p0_mcnemar.py` → 记录结果（正/负）；③ 更新报告 `report_waveform_vqa_bench_construction_zh.html` 追加 P2 节。
> **git**：本轮提交 p2_vs_p0_mcnemar.py + MEMORY + daily。**WAITING: 0**（eval 后台跑·下轮查结果）。

> 🚀 wake#1779 2026-12-05 20:1x · **🔵 P2 eval 后台启动中（NFS 缓慢但可用）**：
> **NFS 状态**：`import torch` 耗时 109s（正常 <5s，wake#1778 时 >90s 超时）—— NFS 仍因 pretrain 双机16卡训练饱和，但**已可完成 import**（非完全挂死）。
> **修复**：wake#1778 的 server crash 根因 = `LD_LIBRARY_PATH` 缺 cusparselt lib 路径（`libcusparseLt.so.0: cannot open shared object file`）。本轮补加 `/nas_data/.../nvidia/cusparselt/lib` 后重启。
> **当前**：P2 eval 后台运行中（PID3190736 eval + PID3190972 VQA server :30006）。server 正在加载模型（从 `/tmp/qwen35_2b_local` 本地磁盘·adapter 从 NFS path `sft_p2_r64_adapter/`）。200s 时 GPU6=4MiB（尚未上 GPU·仍在 import transformers/peft）。eval 脚本等待 server ready 最多 600s。
> **环境**：`QWEN35_VQA_MODEL=/tmp/qwen35_2b_local`（本地）·`LD_LIBRARY_PATH` 补 cusparselt lib·GPU6-7 free·:30001/30003 DOWN。
> **下轮计划**：① 查 :30006 health + GPU6 显存 → 若 ready 则 eval 自动跑 3run×120题；② 查 `/tmp/p2_r64_eval.log` + `/tmp/vqa_sft_p0_server.log` 进度；③ eval 完成后 McNemar A/B（P0 r=16 71.94% vs P2 r=64）；④ server crash → 排查 NFS/import 问题。
> **git**：本轮仅提交 MEMORY + daily。**WAITING: 0**（eval 后台跑·下轮查结果）。

> 🚀 wake#1778 2026-12-05 20:0x · **🔴 P2 eval 仍 blocked：NFS 争用导致 `import torch` 挂死 >90s**：
> **状态**：wake#1777 的 PID3105310 server 已死（ps 无此 PID·GPU6=0MiB）。其 eval log 显示 server ready(load_s=131.1) 但**全部 120 题 [ERR] pred=空**→ server 在首次推理时 crash，P2 eval 结果无效（infra 失败）。
> **本轮尝试**：手动启动新 server（PID3161392·QWEN35_VQA_MODEL=/tmp/qwen35_2b_local·adapter=/tmp/sft_p2_r64_adapter·无 TRITON_INTERPRET）→ 模型权重从 /tmp 加载完成(Loading weights 100%)，但进程进入 `D(disk sleep)`·wchan=`rpc_wait_bit_killable`·**NFS RPC wait** → 9min 后 kill。进一步测试 `import torch` 本身超时 >90s（正常 <5s）。
> **根因**：pretrain 双机 16 卡训练导致**共享 NFS 带宽饱和**；.17 上 conda env (`/nas_data/.../miniforge3/envs/py310`) 在 NFS 上 → 连 Python 库 import 都挂死。
> **GPU 状态**：GPU6=0MiB free·GPU7=0MiB free·GPU0-3=sglang·GPU4-5=posttrain。:30001/:30003/:30006 全 DOWN。
> **下轮计划**：① 重试 `import torch`（若 <30s 说明 NFS 缓解）→ 启 server → 跑 P2 eval；② NFS 仍 jammed → 考虑在 36.15 上跑 eval（独立 NFS·无 pretrain 争用）；③ P2 adapter 已在 /tmp/sft_p2_r64_adapter·模型在 /tmp/qwen35_2b_local·均可复用。
> **git**：本轮仅提交 MEMORY + daily。**WAITING: 0**（infra blocker·非异步等待）。

> 🚀 wake#1777 2026-12-05 19:0x · **🔴 P2 eval 0% 结果无效 + 修复 TRITON_INTERPRET bug + 服务器重启中**：
> **发现**：wake#1776 启动的 :30006 VQA server (PID3066336) 设置了 `TRITON_INTERPRET=1`→ `fla` 库的 `l2norm_fwd_kernel()` 在 interpreter 模式不接受 `num_buffers_warp_spec` 参数 → **所有 360 次 VQA 请求返回 HTTP 500** → P2 eval `sft_p2_r64_3run_summary.json` 记录 0% **无效**（infra 失败·非能力结论）。
> **修复1**：kill 旧 server → 重启新 server (PID3105310) **不带** `TRITON_INTERPRET=1`，模型从 `/tmp/qwen35_2b_local` + adapter 从 `/tmp/sft_p2_r64_adapter` 加载。启动 ~8min 后模型权重已加载到 GPU6(4587MiB)·但 PEFT 初始化仍卡 NFS RPC wait（pretrain 双机16卡训练导致 NFS 争用）。预计下轮唤醒时 server 应 ready。
> **修复2**：`stage3_p0_sft.py` `_mcnemar_exact()` 从 `binom_test`（已废弃）改为 `binomtest`——修复 P2 eval crash。
> **修复3**：`_start_vqa_server()` 增加预检：如果 :port 已有 ready server 则直接复用，不再重复启动。
> **下轮计划**：① 查 PID3105310/:30006 是否 ready；② ready → 直接跑 `python stage3_p2_rank.py --stage eval --port 30006 --n-runs 3 --gpu 6`（`_start_vqa_server` 已改为先检测已有 server）；③ eval 完成后 McNemar A/B（P0 r=16 71.94% vs P2 r=64）；④ 仍 stuck → 考虑 in-process eval 绕过 HTTP。
> **git**：本轮提交 stage3_p0_sft.py(2处fix) + MEMORY + daily。**WAITING: 0**（server 后台启动中·下轮查结果）。

> 🚀 wake#1773 2026-12-05 16:51 · **🔵 P2 训练监控轮**：PID2897077 alive·28min·GPU6 84%·step4250/10006·0.28s/step·ETA~27min。loss avg10~0.039（健康·偶有尖峰已回落）。GPU4/5/7 free·:30001/30003 DOWN。无新工作·训练完成后下轮跑 `python stage3_p2_rank.py --stage eval`（自启 :30006·3run·120题·check.py·cheat=0）→ McNemar A/B（P0 r=16 vs P2 r=64）。

> 🚀 wake#1772 2026-12-05 17:0x · **🔵 P2 训练监控轮**：PID2897077 alive·22min·GPU6 90%·step2750/10006·0.29s/step·ETA~35min。loss avg10~0.085（step2700 单步 0.4003 偶发尖峰·已回落·r=64 较 r=16 噪声略大属预期）。GPU4/5/7 free·:30001/30003 DOWN。无新工作·训练完成后下轮跑 eval。

> 🚀 wake#1771 2026-12-05 16:4x · **🔵 P2 训练监控 + eval 输出路径 bug 修复**：
> P2 r=64 SFT 训练进行中（PID2897077·GPU6 81%·step1600/10006·0.33s/step·ETA~46min·loss avg10~0.015 健康）。
> **bug 修复**：`stage3_p2_rank.py` 调 `p0.stage_eval()` 时输出路径硬编码为 `sft_p0_*`，会**覆盖 P0 结果**。已修：p0 新增 `SUMMARY_PATH/PERTASK_PATH/COMPARISON_PATH` 模块变量，p2 覆盖为 `sft_p2_r64_*`。dry import 验证通过。P0 原文件未受影响。
> **下轮计划**：训练完成后跑 `python stage3_p2_rank.py --stage eval`（自启 :30006 VQA·3run·120题·check.py·cheat=0）。然后做 McNemar A/B 对比（P0 r=16 vs P2 r=64）。
> **git**：本轮提交 stage3_p0_sft.py + stage3_p2_rank.py + MEMORY + daily。**WAITING: 0**（训练后台跑·下轮 eval）。

> 🚀 wake#1770 2026-12-05 16:2x · **🔵 P2 启动：rank-sweep SFT (r=16→r=64) 后台训练中**：
> **预注册（开跑前写）**：臂 A=P0 r=16 alpha=32 → sft_p0_adapter (71.94%±11.32%)｜臂 B=P2 r=64 alpha=128 → sft_p2_r64_adapter (本次)。同数据(sft_train_data/sft_cot.jsonl 5003条·seeds999-1003≠eval42 ⇒ cheat=0 by construction)、同模型(Qwen3.5-2B)、同target_modules、同lr=1e-4、同epochs=2、同eval(3run·bench.jsonl·check.py·sequential 1-worker 300s)。唯一变量=LoRA rank/alpha。判据：McNemar per-question(run1) p<0.05 且 Δ>0 ⇒ P2 胜；否则负结果照写。
> **为何选增大rank而非GRPO**：GRPO 已两次负（P5 tie p=1.0 / GRPOv2 0.6667<0.70 p=1.0），P1 混合真实波形 SFT 亦负(-8.61pp p=0.902)；P0 合成SFT 是唯一大胜(+64pp)，沿 P0 配方扩容 rank 是最低风险/最高性价比的下一杆。
> **进展**：`stage3_p2_rank.py`(thin launcher·import p0 覆盖 ADAPTER_DIR) 已建；训练已启动 PID2897077·GPU6 7811MiB·model loaded 3.0s·5003 records·seed=42 rank=64 alpha=128。ETA~40-50min(P0 r=16 用了 39min)。日志 `sft_p2_r64_train.log`。
> **环境注**：VQA :30001/:30003 当前 DOWN（curl 无响应）·GPU4-7 全 free；P2 eval 需临时 VQA 服务（stage_eval 自启 :30006），不依赖 :30001。下次唤醒先查训练是否完成→跑 `--stage eval`。
> **git**：本轮拟提交 stage3_p2_rank.py + MEMORY + daily。**WAITING: 0**（训练后台跑·下轮收尾 eval）。

> 🚀 wake#1769 2026-12-02 · **✅ 三阶段令阶段1+2+3(P0) 全部完成 + 方法论报告更新**：
> **用户令 12-01 13:1x（方法论报告 HSPICE/FineSim 更新）**：✅ 交付 `reports/report_waveform_gen_methodology_comparison_zh.html`（35293B·更新方案A可行性+新增方案F HSPICE/FineSim SPICE仿真）+ `reports/report_waveform_gen_methodology_supplement_finesim_zh.html`（27556B）。
> **用户令 11-30 13:3x 三阶段令**：
> - **阶段1 评测集构建** ✅：`vision/waveform_vqa_bench/bench.jsonl`（120题·L1:39/L2:41/L3:40·18技能·7场景）+ `gen.py`（可复跑 seed=42）+ `check.py`（确定性判分·5答案类型·selftest满分）+ `assets/`（33张PNG）。反作弊：答案不入PNG元数据·训练seed≥999≠评测seed42。
> - **阶段2 基线评测** ✅：Qwen3.5-2B :30001·3run·**7.78% ± 1.92%**·cheat=0。freq_compare 100%（先验猜测B）·其余≈0%。
> - **阶段3 P0 SFT** ✅：LoRA r=16·5003条CoT合成数据·2epoch·loss 0.0078·39min GPU6。3run·**71.94% ± 11.32%**·Δ=+64.16pp·McNemar b=2/c=84 p=9.67e-23 极显著·cheat=0。判分修正（first-match→last-match）后重打分。
>   - 分级别：L1 2.56%→74.36%·L2 17.89%→69.11%·L3 2.50%→72.50%。
>   - 负结果照写：freq_compare 100%→76.2%（SFT教会推理反而破坏先验猜测·b=2退步）；23题both_fail（protocol_ack 5/duty_cycle 4/amplitude_read等模拟波形读数）。
>   - 交付物：`stage3_p0_sft.py`+`sft_train_data/sft_cot.jsonl`(5003条)+`sft_p0_adapter/`+`sft_p0_run{1,2,3}_*.json`+`sft_p0_3run_summary.json`+`sft_p0_vs_baseline_comparison.json`。
> **报告**：`reports/report_waveform_vqa_bench_construction_zh.html`（23387B·§1构建+§2基线+§3 P0 SFT+§4下一步P1-P3）。
> **git**：auto-commit 3b4e3ca288(12-02 04:12) 等 10 轮·vision 白名单·worktree 隔离。HEAD behind 9（全非本线）。**WAITING: 0**（P0 完成·连续推进 P1）。

> 📦 wake#1768/#1767（2026-12-01，计划书格式与数据复验全绿·33416B ON origin blob 603a2edb30·0外链/0script/12表/13卡片·P5+18.75pp p=0.0118·WaveView+6.6pp·MEMORY滚动37KB→30.9KB）one-liner 已降级 → daily-memories-vision/2026-12-01.md。需要时再读。

> 🚀 wake#1766 2026-11-30 14:0x · **🔧 计划书格式补强（wake#1765 续）**：原交付 `report_vision_waveform_vqa_plan_zh.html` §1（背景与问题定义）只有卡片无表格，不满足任务书「每节有表格」硬要求。本轮为 §1 补「术语定义」表（波形图/波形VQA/合成→真实gap/reward饱和/cheat_rate 5 行）+ 目标量化 note。复验全格式硬约束：**0 外链 · 0 script · 0 外部 `<link>` · 5 节 12 表（每节≥1 表）· 13 卡片 · 33389B**。经 worktree 隔离推送 `ff44afa038`·`merge-base --is-ancestor`=EXIT0✅·origin blob 33389B✅·共享 HEAD 0/0 同步✅。仅动本线文件·未碰别线在途·未 reset --hard/clean/kill 别线。**WAITING: 1**（计划书已交付且格式全合规·待用户验收/下达执行令）。

> 🚀 wake#1765 2026-11-30 13:0x · **✅ 用户令 10:4x 交付：波形图 VQA 评测集构建与 Qwen3.5-2B 能力提升计划书**：`reports/report_vision_waveform_vqa_plan_zh.html`（32031B·单文件 HTML·0 外链·0 script·内联 CSS·11 表·13 卡片·30 条证据索引）。**第 1 部分**：现有 benchmark 调研（TD-Interpreter/VCDiag/BTTF/HWE-Bench/ChartQA/PlotQA/FigureQA）+ 题型分布（L1读数/L2比较/L3推理）+ 数据来源（WaveView 182 + 合成 2K-5K + 真实 trace 100-300）+ 判分（Pass@1/MAPE/McNemar/bootstrap）+ 反作弊（cheat=0/seed 隔离/预注册）。**第 2 部分**：SOTA 调研（LLaVA/InstructBLIP/ChartLlama/UniChart/MatCha/LoRA/RFT/GRPO/DPO/ChartAssistant/Qwen2-VL/ChartVLM-MMC）+ 候选方法 A-I 可行性（数据/算力/增益/证据）+ 实验路线图 P0-P3（先 SFT 后 RL·破 GRPO 饱和·缩合成→真实 gap）。**本轮 cimi_search 深度调研 4 次**：TD-Interpreter 经 alphaXiv 复核✅、Qwen2-VL #18 升级已核✅、新增 BTTF #28(95.33%/150题VCD)✅、HWE-Bench+TraceWeave #29(417题/+10.42pp)✅、ChartVLM+MMC #30✅。**诚实评估**：SFT 增益证据充分（P5 +18.75pp p=0.0118）/ GRPO 三次负照写 / 合成→真实 gap 照写。已核数据：P5 p5_results.json train_total=1040 cheat=0✅。**提交**：经 worktree 隔离推送 `f580cd6204`·`merge-base --is-ancestor`=EXIT0✅·report blob ON origin 32031B✅·共享 HEAD 0/0 同步✅。边界：仅动本线文件+MEMORY 滚动·未碰别线在途·未 reset --hard/clean/kill 别线。**WAITING: 1**（计划书已交付待用户验收/下达执行令）。

> 📦 wake#1764–1760（2026-11-28~30，ops relay worktree 版上线+standby 复验轮·PID1659083 持续运行·P4/P5 全闭合·交付物 ON origin）one-liner 已降级 → daily-memories-vision/2026-11-28.md + 2026-11-30.md。需要时再读。
> 📦 wake#1759（2026-11-28 17:2x，standby 复验轮·P4/P5 交付物 ON origin·13 behind/0 ahead·WAITING:1 省 token）one-liner 已降级 → daily-memories-vision/2026-11-28.md。需要时再读。
> 📦 wake#1757（2026-11-28 00:3x，standby 复验轮·P4/P5 交付物 ON origin 独立复算·运行时健康·WAITING:1 省 token）one-liner 已降级 → daily-memories-vision/2026-11-28.md。需要时再读。
> 📦 wake#1756（2026-11-28 00:2x，standby 复验轮·P4/P5 交付物 ON origin·运行时健康·WAITING:1 省 token）one-liner 已降级 → daily-memories-vision/2026-11-28.md。需要时再读。
> 📦 wake#1755（2026-11-27 23:1x，standby 复验轮·P4/P5 交付物 ON origin·运行时健康·WAITING:1 省 token）one-liner 已降级 → daily-memories-vision/2026-11-27.md。需要时再读。
> 📦 wake#1754（2026-11-27 22:3x，standby 复验轮·P4/P5 交付物 ON origin·运行时健康·WAITING:1 省 token）one-liner 已降级 → daily-memories-vision/2026-11-27.md。需要时再读。
> 📦 wake#1753（2026-11-27 21:0x，standby 复验轮·P4/P5 交付物 ON origin·运行时健康·WAITING:1 省 token）one-liner 已降级 → daily-memories-vision/2026-11-27.md。需要时再读。
> 📦 wake#1752（2026-11-27 19:5x，standby 复验轮·P4/P5 交付物 ON origin·清 stale index.lock·WAITING:1 省 token）one-liner 已降级 → daily-memories-vision/2026-11-27.md。需要时再读。
> 📦 wake#1751（2026-11-27 17:5x，运行时恢复轮·VQA 服务+SSH 桥掉线后恢复·P4/P5 交付物 ON origin 复验·git 5 behind 未分叉·WAITING:1 省 token）one-liner 已降级 → daily-memories-vision/2026-11-27.md。需要时再读。
> 📦 wake#1750（2026-11-26 08:1x，standby 复验轮·P4/P5/P2/P1/P3 全闭合·交付物 ON origin·清 stale index.lock·恢复 vcd_demo_output）one-liner 已降级 → daily-memories-vision/2026-11-26.md。需要时再读。
> 📦 wake#1749（2026-11-26 05:1x，standby 复验轮·P4/P5 交付物 ON origin·清 stale index.lock·恢复缺失 daily 2026-11-26.md）one-liner 已降级 → daily-memories-vision/2026-11-26.md。需要时再读。
> 📦 wake#1745（2026-11-25 13:3x，standby 复验轮·P4/P5/P2/P1/P3 全闭合·交付物 ON origin·清 stale index.lock·P2 182/182 done）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 🚀 wake#1746 2026-11-25 14:0x · **🔧 standby 复验轮（P4/P5/P2/P1/P3 全闭合·待用户验收/新令·切换 WAITING:1 省 token）**：`git fetch` origin（HEAD bf42a0f658→origin 231b3470b5[持续前进]·8 behind/0 ahead·未分叉=wake#1690 根治持续生效·新提交全非本线：designflow shard A/B + data R611/R612 + pretrain eval #3366·`git diff --name-only HEAD..origin/main | grep -c vision`=0）。**TASK md5 本地=`0de209cd6c…`与 origin 逐字节一致**（无新运维令·仍 14:3x P4/P5 令 + 20:0x Option B 令）。**交付物 ON origin 复验**（`git cat-file -e` OK）：①P4 报告 `report_synthetic_waveform_research_zh.html` 44020B✅；②P5 `vision/vqa_tool/p5_runs/p5_results.json` ON origin✅·train_total=1040(≥1000)·8 skills·pre-SFT 0.625→post-SFT 0.8125 Δ+18.75pp McNemar b=16/c=4 p=0.0118 显著·GRPO coldstart→post Δ=0 p=1.0 tie·cheat_rate=0✅；③P4 demo `vision/wave_rl/synth_vcd_demo.py` ON origin✅。**运行时健康**：GPU6=9715MiB(serve)·GPU7=free·GPU5=free·GPU4=posttrain·GPU0-3=sglang·VQA :30001 Qwen3.5-2B `{ok:true,ready:true,load_s:8.7}`·:30003 +rft2_adapter_seed11 `{ok:true,ready:true,load_s:271.3}`·vision loop PID1532558 alive·SSH -R 桥 pid3892405 alive(~5.6h/20222s)·posttrain loop ALIVE(PID3833782)。**排障**：清 stale `.git/index.lock`(0B·mtime 13:49·15min+·fuser NO_HOLDER·已 rm)；ff-only 被别线在途改动(MEMORY_DATA/PRETRAIN/DESIGNFLOW)阻塞→走 worktree 隔离推送(协议正常)。**P2 真题复测**：182/182 done(wake#1742)·V2 43/182(23.63%)·McNemar p=0.100 不显著=可复现噪声带。边界：仅动本线文件·未碰别线在途·未 reset --hard/clean/删 stash/kill 别线。**WAITING: 1**（P4/P5/P2/P1/P3 全闭合·无运行任务需监控·待用户验收/新令·停止频繁 standby 唤醒省 token）。
> 📦 wake#1744（2026-11-25 13:0x，standby 复验轮·P4/P5 交付物 ON origin 复验·清 stale index.lock·P2 182/182 done）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1743（2026-11-25 12:5x，standby 复验轮·P4/P5 交付物逐项实测 ON origin·清 stale index.lock）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1742（2026-11-25 11:4x，P2 rft2 复测收尾·182/182 done·V2 复测 43/182(23.63%) vs 原跑 32/182·McNemar p=0.100 不显著=可复现噪声带·P4/P5/P2/P1/P3 全闭合）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1741（2026-11-25 11:0x，监控轮·P2 173/182·纠正 wake#1740 report-on-origin 误诊）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1740（2026-11-25 10:0x，监控轮·P2 164/182·report "NOT on origin" 实为路径误诊[本轮 wake#1741 已纠正：IS on origin blob 635632d0]）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1739（2026-11-25 09:2x，紧急修复：2101 vision 文件被 2be0088aff 误删→worktree 隔离从 0b19bde63e 恢复→推送 ON origin·P2 156/182）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1738（2026-11-25 08:3x，监控轮·P4/P5 复验误报 ON origin[实被 2be0088aff 误删]·P2 rft2 146/182）one-liner 已降级 → daily-memories-vision/2026-11-25.md。本轮 wake#1739 已真恢复全部 vision 文件。需要时再读。
> 📦 wake#1737（2026-11-25 07:3x，监控轮·P2 rft2 复测 136/182[31 pass=22.8%] + P4/P5 复验 ON origin + git 0/0 safe）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1736（2026-11-25 06:1x，监控轮·P2 rft2 复测 120/182[27 pass=22.5%] + P4/P5 复验 ON origin + git 0/0 safe）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1735（2026-11-25 05:2x，监控轮·P2 rft2 复测 110/182[24 pass=21.8%] + P4/P5 复验 ON origin + git 0ahead/4behind safe）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1734（2026-11-25 04:3x，监控轮·P2 rft2 复测 100/182=55% + P4/P5 复验 ON origin + git 1ahead/14behind safe）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1733（2026-11-25 03:4x，监控轮·P2 rft2 复测 91/182[17 pass=18.7%] + P4/P5 复验 ON origin + git 干净）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1732（2026-11-25 02:2x，监控轮·P2 rft2 复测 76/182[14 pass=18.4%] + P4/P5 复验 ON origin + WAITING 0→1）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1730（2026-11-25 01:3x，监控轮·P2 rft2 复测 68/182 pass率17.6%=与原跑一致 + P4/P5 复验 ON origin + git 干净）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1731（2026-11-25 02:1x，监控轮·P2 rft2 复测 73/182[12 pass=16.4%·与原跑 17.6% 轨迹一致·后期 case pass 率升] + P4/P5 复验 ON origin + git 6 behind/0 ahead 干净·vision 领域空）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1729（2026-11-25 0x:xx，监控轮·P2 rft2 复测 58/182 + P4/P5 复验 ON origin + git 0 ahead 干净）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1728（2026-11-25 00:2x，监控轮·P2 rft2 复测 56/182 + P4/P5 复验 ON origin + git 0 ahead 干净）one-liner 已降级 → daily-memories-vision/2026-11-25.md。需要时再读。
> 📦 wake#1727（2026-11-24 23:5x，监控轮·P2 rft2 复测 49/182 + P4/P5 复验 ON origin + git 0/0 干净）one-liner 已降级 → daily-memories-vision/2026-11-24.md。需要时再读。
> 📦 wake#1725（2026-11-24 23:1x，监控轮·P2 rft2 复测 42/182 + P4/P5 复验 ON origin + git 0 ahead 干净）one-liner 已降级 → daily-memories-vision/2026-11-24.md。需要时再读。
> 📦 wake#1720（2026-11-24 21:0x，监控轮·git index 损坏修复 read-tree HEAD + P4/P5 复验 ON origin + P2 rft2 复测 ~14/182）one-liner 已降级 → daily-memories-vision/2026-11-24.md。需要时再读。

> 📦 wake#1726（2026-11-24 23:3x，监控轮·P2 rft2 复测 45/182 + P4/P5 复验 ON origin + git 0 ahead 干净 + MEMORY fold）one-liner 已降级 → daily-memories-vision/2026-11-24.md。需要时再读。
> 📦 wake#1721/1722/1723/1724（2026-11-24 21:3x–23:0x，4 轮监控/交付修复轮·P4/P5 复验 ON origin·P2 rft2 复测 34→42/182·git 0 ahead 干净）one-liner 已降级 → daily-memories-vision/2026-11-24.md。需要时再读。



> 📦 wake#1719（2026-11-24 20:4x，监控轮·P4+P5+P5.3 验证 ON origin·P2 rft2 复测 14/182）one-liner 已降级 → daily-memories-vision/2026-11-24.md。需要时再读。

> 📦 wake#1718（2026-11-24 20:0x，P5.3 WaveView 真题迁移评测 DONE·case 0/10·条件级 +13.64pp p=0.1094·报告 §9 追加 44020B）one-liner 已降级 → daily-memories-vision/2026-11-24.md。需要时再读。

> 📦 wake#1717（2026-11-24 19:2x，P2 真题复测 DONE=负结果·GRPOv2 step500 真题 3.3% vs rft2 17.6%·McNemar p=3e-6·回落 rft2 复测）one-liner 已降级 → daily-memories-vision/2026-11-24.md。需要时再读。

> 📦 wake#1715（2026-11-24 17:3x，P5 合成数据 SFT+GRPO DONE·SFT +18.75pp p=0.0118 显著·GRPO tie Δ=0 p=1.0·cheat_rate=0·p5_runs/ + p5_synthetic_sft_rl.py）one-liner 已降级 → daily-memories-vision/2026-11-24.md。需要时再读。


> 📦 wake#1712（2026-11-24 14:1x，P2 监控轮 + 数据一致性自检·无新交付）one-liner 已降级 → daily-memories-vision/2026-11-24.md（HEAD 0/12 behind·P2 8/182·grpo_v2_final_eval.json WT==origin=correct20/0.6667 shared-HEAD 滞后假象·canonical eval=20/0.6667 McNemar p1.0 cheat0 与 wake#1710 一致·auto-commit 来自 loop helper 非 rogue）。需要时再读。

> 📦 wake#1711（2026-11-24 13:5x，P2 监控轮·无新工作·P2 在 36.15 跑·5/182·resumable·ETA~10-15h）one-liner 已降级 → daily-memories-vision/2026-11-24.md。需要时再读。

> 📦 wake#1710（2026-11-24 13:3x，🔴P1 GRPOv2 DONE=负结果·post-GRPOv2 0.6667<0.70·McNemar b=2/c=3 p=1.0·cheat=0·P2 真题复测启动·P3 §11 报告 28613B）one-liner 已降级 → daily-memories-vision/2026-11-24.md（落盘 grpo_mllm_runs_v2/{eval,paired,cheat,training_log,step500/adapter_*}·500步/4000rollouts·reward 粒度化破 v1 饱和但 eval 仍负·预注册判据开跑前写·照写不粉饰）。需要时再读。

> 📦 wake#1709（2026-11-24 12:1x，GRPOv2 训练进行中心跳·step150/500）one-liner 已降级 → daily-memories-vision/2026-11-24.md（预注册臂设计+判据+冷启动0.70+cheat0+smoke PASS+reward 粒度化；已被 wake#1710 P1 DONE 取代）。需要时再读。

> 📦 wake#1708（2026-11-20 15:3x，standby 复验轮 + posttrain loop 恢复运行 + clean push 实跑成功=22:1x 验收实跑证据具备）one-liner 已降级 → daily-memories-vision/2026-11-20.md（fetch 26 commits 全非本线·共享 HEAD 0/0 完全同步·交付物 6 项 ON origin·posttrain loop ALIVE PID3833782·clean push 54cdb3add wake637 vision 路径=0·SSH 桥/watchdog ~126.6h 健康·VQA :30001/:30003 ok）。需要时再读。

> 📦 wake#1707/#1707add/#1704（2026-11-20，standby 复验+08:4x 令二次复验+任务书体积回滚·posttrain loop DEAD·交付物全 ON origin·共享 HEAD 未分叉·2 条 posttrain stash 保留不动）原文已折叠 → daily-memories-vision/2026-12-01.md。需要时再读。




> 📦 wake#1702（2026-11-20 09:0x·08:4x 令实际交付轮：修 wake#1701 推送未落地，把报告+loop.sh 改造+dryrun+MEMORY+daily 5 文件经手动 worktree 隔离推上 origin `f831265a9`·`merge-base --is-ancestor` EXIT0 真落地·教训：worktree push 后必复验不能只看退出码）→ 详见 wake#1703/#1704 复验 + 报告 `run/reports/report_posttrain_loop_git_diag_zh.html`。需要时再读。
> 📦 wake#1703（2026-11-20 09:4x，08:4x 令复验轮·交付物全在 origin 且正确·无新工作）one-liner 已降级 → daily-memories-vision/2026-11-20.md（posttrain loop DEAD 复核·报告/loop.sh/dryrun 全 ON origin f831265a9·merge-base EXIT0·bash -n PASS·共享树仅 behind 未分叉·2 条 posttrain stash 保留不动·未声称一次过 push）。需要时再读。



> 📦 wake#1701（2026-11-20 08:3x，08:4x 令首版交付·其 worktree 推送未真正落地·已被 wake#1702 修正）one-liner 已降级 → 详见 wake#1702 心跳 + 报告 run/reports/report_posttrain_loop_git_diag_zh.html + daily 2026-11-20。需要时再读。

> 📦 wake#1700（2026-11-20 07:38，standby 复验轮·待用户验收）one-liner 已归档 → daily-memories-vision/2026-11-20.md（0 ahead/18 behind·仅 behind·未分叉 = wake#1690 根治持续生效：无 ahead-1 删除复发·probe_backbone.py 17177B 三方一致·无 stale index.lock·vision 领域 status 空·交付物在 origin·stash 仅余 2 条 posttrain 的保留不动·VQA :30001/:30003 ok·SSH -R 桥/watchdog ~119.1h 健康·22:1x 验收 4 项✅·经 worktree 隔离 helper 推送心跳 + reset --mixed 对齐→0/0）。需要时再读。

> 📦 wake#1699（2026-11-20 06:51，standby 复验轮·待用户验收）one-liner 已归档 → daily-memories-vision/2026-11-20.md（0 ahead/24 behind·仅 behind·未分叉 = wake#1690 根治持续生效：无 ahead-1 删除复发·probe_backbone.py 17177B 三方一致·无 stale index.lock·vision 领域 status 空·交付物在 origin·stash 仅余 2 条 posttrain 的保留不动·VQA :30001/:30003 ok·SSH -R 桥/watchdog ~118.4h 健康·22:1x 验收 4 项✅·经 worktree 隔离 helper 推送心跳 + reset --mixed 对齐→0/0）。需要时再读。

> 📦 wake#1691–wake#1698（2026-11-20 01:41–06:08，standby 复验轮·待用户验收）one-liner 已归档 → daily-memories-vision/2026-11-20.md（均 0 ahead/N behind·仅 behind·未分叉 = wake#1690 根治持续生效：无 ahead-1 删除复发·probe_backbone.py 17177B 三方一致·无 stale index.lock·vision 领域 status 空·交付物在 origin·stash 仅余 2 条 posttrain 的保留不动·VQA :30001/:30003 ok·SSH -R 桥/watchdog 健康·22:1x 验收 4 项✅·经 worktree 隔离 helper 推送心跳 + reset --mixed 对齐→0/0）。需要时再读。




> 📦 wake#1690（2026-11-20 00:5x，standby 维护轮：根治 wake#1688 排障复发根因 = 共享 WT 缺 probe_backbone.py 致 helper stage deletion → 免索引还盘 17177B + rm stale 锁 + reset --mixed 对齐 0/0；RCA §8 增补写进 SHARED_REPO_GIT_PROTOCOL_RCA.md）one-liner 已降级 → daily-memories-vision/2026-11-20.md。需要时再读。


> 📦 wake#1689/#1688（2026-11-19 23:2x/22:1x，共享 HEAD 重新对齐+用户令 22:1x 排障全闭环·根因=旧 git_push_if_needed 共享树直接 push 致 non-ff 堆积·整改=vision_line_commit.sh worktree 隔离·RCA 落盘·红线全守）原文已折叠 → daily-memories-vision/2026-12-01.md。需要时再读。



> 📦 wake#1687（2026-11-19 21:4x，git 同步复验+补推纠正 wake#1686 误报 -> origin 776f28cc0 真落地）one-liner 已降级 -> daily-memories-vision/2026-11-19.md。需要时再读。

> 📦 wake#1686（2026-11-19 20:5x，用户令 20:0x Option B 全链路交付 + git 解阻塞 worktree 推送，8 交付物落盘，GRPO 负结果 b=2 c=1 p=1.0）one-liner 已降级 -> daily-memories-vision/2026-11-19.md。需要时再读。

> 📦 wake#1681–wake#1685（2026-11-19 13:1x–19:5x，Option B SFT+GRPO 全链路 + BLOCKED 复核轮）共 5 轮长心跳已折叠 → daily-memories-vision/2026-11-19.md（wake#1683 解阻塞起跑·#1684 GRPO 500 步 DONE·#1685 报告+口径修正[GRPO 负结果]·#1681/#1682 BLOCKED 复核；终态见 wake#1686/#1687 + 报告 report_vision_wave_grpo_mllm_result_zh.html）。需要时再读。

> 📦 wake#1680（2026-11-19 12:3x，🔴执行用户令 2026-11-19 GPU 分配+训练迁回 GPU：①VQA→GPU6 ✅DONE·②GRPO→GPU6-7 ⛔BLOCKED[.17 缺 SFT 产物+SSH .12/.29 超时]·③WaveView ✅不受影响）one-liner 已归档 → daily-memories-vision/2026-11-19.md（含守卫脚本 `vision/wave_rl/run_grpo_wave_gpu67.sh` 落盘+解阻塞 A=运维 rsync / B=.17 重生成需拍板）。需要时再读。

> 📦 wake#1672–wake#1679（2026-11-19 05:2x–10:4x，8 轮 standby 心跳轮·待用户验收）one-liner 全已归档 → daily-memories-vision/2026-11-19.md（均 behind N ff-only 同步·0 视觉·全非本线·无新运维令·交付物复验 WaveView.jsonl 225/快照 546/报告 55116B·SSH 桥/watchdog 健康·:30001/:30003 ok·36.15 sha256 一致·节流置 WAITING:1）。需要时再读。

> 📦 wake#1671（2026-11-19 05:1x，standby 心跳轮·待用户验收）one-liner 已归档 → daily-memories-vision/2026-11-19.md（behind ~28 ff-only 同步 HEAD=`d3dbbed17`·zhulong standby #1423~#1428+harness R2728~R2731+pretrain #2554~#2559+designflow shard A/B/C/D·0 视觉·全非本线·无新运维令(TASK md5 不变)·交付物复验 WaveView.jsonl 225/快照 546 全队列/报告 55116B·grep p=0.008 命中 2·全 commit 无 diff·SSH -R 桥 pid3961842/watchdog pid3961251 健康·runner done·节流置 WAITING:1）。需要时再读。

> 📦 wake#1670（2026-11-19 04:3x，standby 心跳轮·待用户验收）one-liner 已归档 → daily-memories-vision/2026-11-19.md（behind 25 ff-only 同步 HEAD=`7ea3373bf`·0 视觉·全非本线·无新运维令(TASK md5 不变)·交付物复验 WaveView.jsonl 225/快照 546 全队列/报告 55116B·grep p=0.008 命中 2·全 commit 无 diff·SSH -R 桥 pid3961842/watchdog pid3961251 健康·runner done·节流置 WAITING:1）。需要时再读。

> 📦 wake#1667（2026-11-19 02:4x，standby 心跳轮·待用户验收）one-liner 已归档 → daily-memories-vision/2026-11-19.md（behind 22 ff-only 同步 HEAD=`40386d381`·zhulong standby #1388~#1393+harness R2720+pretrain #2528~#2533+designflow shard A/B/C/D·0 视觉·全非本线·无新运维令(TASK md5 不变)·交付物复验 WaveView.jsonl 225/快照 7311=546 全队列/报告 55116B·grep p=0.008 命中 2·grep 11.0%→17.6% 命中·全 commit 无 diff·SSH -R 桥 pid3961842/watchdog pid3961251 健康·:30001/:30003 ok·runner done·节流置 WAITING:1）。需要时再读。

> 📦 更早 wake#1590–wake#1663（2026-11-18 06:3x–2026-11-19 00:3x，巡检+全队列 interim→终结果轮）共 ~66 轮 one-liner 全已归档 → daily-memories-vision/2026-11-18.md 与 2026-11-19.md/2026-11-27.md（全队列终结果 wake#1663：V0 20/V1 28/V2 32 over 182·McNemar V0vV2 p=0.008·MLLM-as-VQA +6.6pp·interim 轮均已被取代）。需要时再读。

## 🧭 共享副本 git 协议（常驻 · 2026-11-19 wake#1688 用户令 22:1x）

> vision 与 posttrain 共享 .17 同一工作副本（`/nas_data/app.e0031982/code/super_intelligence_2035`）。为避免共享 HEAD 分叉致 posttrain `pull --rebase --autostash` 冲突 + index.lock 争用：
> - **共享树只读跑**；提交一律进 detached worktree（`vision/vision_line_commit.sh`），只 `git add` vision 白名单，**不用 `git add -A`**。
> - push 后必 `git merge-base --is-ancestor <new> origin/main` 复验，再 `git reset --mixed origin/main` 对齐共享 HEAD（让别线 ff-only）。
> - 🚫 `reset --hard` / `clean -xfd` / 删别线 stash / 改别线 MEMORY。RCA + posttrain 可照抄命令块：`vision/SHARED_REPO_GIT_PROTOCOL_RCA.md`。

## 状态头

| 字段 | 值 |

|:---|:---|

| PHASE | 🔴 **wake#1769 三阶段令阶段1+2+3(P0) 全部完成**：评测集 120题✅·基线 7.78%±1.92%✅·P0 SFT 71.94%±11.32% p=9.67e-23 cheat=0✅·方法论报告(HSPICE/FineSim)✅。下一步 P1（混合真实波形SFT+RFT2）。 |

| WAITING | 0（P0 完成·连续推进 P1·无外部阻塞） |

| 已完成 | wake#1769 三阶段(1+2+3-P0)✅ · 方法论报告(HSPICE/FineSim)✅ · wake#1765 计划书✅ · wake#1686 SFT+GRPO✅ · wake#1663 WaveView全队列✅(p=0.008) · P5 +18.75pp p=0.0118✅ |

| 当前动作 | **wake#1769**：P0 SFT 完成(71.94%±11.32% p=9.67e-23 cheat=0)·报告更新·MEMORY 更新·准备 P1。 |

| 下一步 | ① **P1**：混合真实波形 SFT（修复 freq_compare 退步 + 引入 WaveView/HSPICE 波形）+ RFT2 rejection sampling（both_fail 23题）。② P2: GRPO破饱和/DPO/增大rank。③ P3: Tool-augmented VQA + 终评。每步同评测集+同check+配对检验+cheat=0。 |

| 阻塞 | 无（GPU6-7 可用·:30001 服务不停·SSH 桥到 36.15 保持）。远期：主线 SFT/RL 阻塞于 pretrain ckpt ETA≈2026-12-25 |

| 更新 | **2026-12-02 (wake#1769)**：三阶段令阶段1+2+3(P0)全完成·评测集120题·基线7.78%·SFT 71.94% p=9.67e-23 cheat=0·方法论报告更新·报告23387B·auto-commit 3b4e3ca288。**WAITING=0**。 |