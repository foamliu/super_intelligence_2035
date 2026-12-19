# harness 429 复核 + timeout 1800/2400 口径核实（2026-12-12 用户令产物）

> 本文件是 §MEMORY_HARNESS.md 顶部两条注释块的**独立副本**，防止 merge 冲突导致内容丢失。
> 待 data 线 merge 收尾后，可与 MEMORY_HARNESS.md 核对一致性后删除。

<!-- 🔴 TODO 2026-12-12 用户令（harness 下次唤醒**立即执行**）：执行 ops **RUN_ID 367**（run/ops/inbox.md）——复核本轮 1211_doubao6x500 的 429 是否真的为 0。
     必须查 /tmp/gw_proxy_arm{0..5}.log（唯一真源），**不许**用 predictions JSON 里 grep '"429"' 下结论：
     (a) 成功请求不写 proxy 日志、只有 429 写；(b) 429 会 retry 5 次，重试成功后 predictions 里看不到 429（12-06 重试成功率 67.3%）。
     前科：2026-12-06 曾报「0 429」实为查错日志（9090 而非 9100），真实首次 429 率 8.7%（见 daily-memories-harness/2026-12-08.md §429 矛盾排查）。
     执行后：结果（每臂 429 行数 / 首429率 / 是否造成空 patch）写回本文件并纠正此前所有「429=0」表述；不许沿用未核验的 0。 -->
<!-- HEALTH: 2026-12-12 08:18: wake1609 空闲巡检(无新令，6×500 predict 运行中)。done arm0-5=375/302/501/501/500/472(2651/3000)，全 .json、0 .error、status:error=0、429 命中 57 文件均系 token 计数非限流。arm2/3/4 已收口(501/501/500)。剩余 arm0=375(zhulong none low，+1)/arm1=302(zhulong none medium 最慢，+0，2 worker 在途)/arm5=472(qiming，+1)。predict×3 存活(arm0 113812/arm1 280506/arm5 145970 qiming，全 ppid=1)+run_single worker(在途<1800s timeout)，CPU≤0.1% RSS≤47MB 远离阈值(高 RSS 系 pretrain torchrun)。无旧 doubao10x500 孤儿。inbox 最新 RUN_ID 366=posttrain(.17)沙盒链路探测(非 harness 线，outbox 已 DONE 366)。无待办。WAITING:1。 -->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1)、arm8 误带 policy(轴2)。run3/run1/run2 policy 结论作废已加 INVALID 水印。RCA: reports/report_harness_policy_config_rca_zh.html（B1-B5 VERIFIED；B6 追溯式 PARTIAL） -->
<!-- 🟡 2026-12-12 用户令 · timeout 口径核实（1800s vs 2400s）— 结论：保持 1800s，影响可控
一、web search 核实（「SWE-bench Verified 超时=2400s」需纠正为准确口径）
  1800s = SWE-bench 官方 swebench/harness/run_evaluation.py 的 --timeout default=1_800（help 原文「Timeout for running tests for each instance」）；
          同文件 SWEBENCH_DOCKER_TIMEOUT default=1800；AgentCompass evaluation_timeout_seconds 默认 1800。⇒ 属官方规定，但是【评测阶段】不是 agent 推理阶段。
  2400s = AgentCompass 的 mini-SWE-agent harness 的 tool_timeout_seconds 默认 2400（= 单条终端命令时限）；OpenHands 同项 1800；
          evaluation_timeout_seconds: 2400 只出现在自定义示例。⇒ 不是 SWE-bench 官方规定，且与本线 --timeout 1800（整题墙钟）不是同一维度。
  ⇒ 澄清：SWE-bench 官方从未规定 agent 推理时长；官方只规定 eval 时长（默认 1800s）。我们的 1800s 与官方 eval 默认一致，不是违规。
二、影响范围（本仓实测）
  run_verified_full.py L41 TIMEOUT_RUN=1800 / L257 timeout=TIMEOUT_RUN+120 ⇒ 1920s 硬杀；L281 not timed_out ⇒ 超时不 rerun，但被杀时未落 pred_out ⇒ patch=0。
  ARCHIVE L2963 django-11333 1800.4s wall 已产出 3613B patch；L3126 astropy-7671 39945B patch wall=1800s ⇒ 大量题贴着 1800s 完成（2400s 唯一受益场景）。
  ARCHIVE L1619 cline 500 题超时卡死 18 题 = 18/500 = 3.6%（上限）；ARCHIVE L6364 1861 预测中 empty_patch=14=0.75%，全 _wall_s>10s=能力型空答，仅 2 个与 rate_limit/quota 相关。
三、结论：影响可控 ⇒ 本轮 1211_doubao6x500 保持 1800s 跑完
  改 2400s 增益上限 ≤3.6% 且多数踩线题已产出；真正撞墙丢 patch ≤0.75% 且多为能力型空答 ⇒ 对 6 臂相对排序影响可忽略。
  中途改会让 6 臂前后不一致（自造口径漂移），代价 > 收益。官方 eval 默认同为 1800s。
  执行动作：报告中把 wall>=1790 的题单列一列（标 timeout-budget），从能力结论中剥离（铁律2 infra≠能力）。下一轮是否改 2400s 由用户令决定。 -->
