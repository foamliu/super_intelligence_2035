# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

> 🔴 **用户令 · 2026-12-16 08:2x（最高优先）· 本机 ops 中继：若不在 → 拉起来**（详见 `BAIZE_HARNESS_TASK.md` 顶部）：`pgrep -af baize_ops_relay.sh` 看本机 relay 在不在；不在则 `setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &` 拉起（⚠️ 同机只留一个实例，先 `pgrep -af relay` 看别的线是否已起；`STATE` 写死 `.last_run_id.17` 起前先 cat）；已在则确认健康。记录到本 MEMORY 顶部 + daily。**背景**：relay 自 12-12 01:44 RUN 366 后 4 天无回执。

WAITING: 1
<!-- ✅ 2026-12-17 04:48 wake2353：例行巡检(无新令，续 wake2352)。inbox 无本线新令(last_run_id=366=posttrain/.17 只读探测，非本线)。✅ 本机 ops relay 健康(PID 4104252, ppid=1)。✅ 5 组 predict 全活(19 run_verified_full + 5 qiming + 6 adaptive + 38 gw_proxy)。✅ 5 resume pid(3041263/4/5 + 3041266/7)全 ALIVE。0 runaway、内存 ~298G 可用、load ~31(主 pretrain)。✅ adaptive(per-run_tag)：1213 cur=2(429total 67447, last429 04:25)、flash cur=1(last429 04:45 现役 429)、glm cur=4、kimi cur=9、qwen cur=10 clean、TB cur=10(429total=0)。🔧 本轮无新臂自然退出，无新 --apply+resume 动作。📊 arm0-4 文件数：1213 499/460/424/500/458、qwen 453/455/424/423/486、kimi 501/462/501/489/499、glm 303/476/401/309/477、flash 403/396/501/501/501；arm5 qiming 1213=497/qwen=160/kimi=331/glm=306/flash=318。infra 空patch残留(scan 现扫)：1213 44/0/0/79/0/14、qwen 109/85/92/102/85/3、kimi 0/1/0/0/0/55、glm 0/151/0/0/175/29、flash 65/67/0/0/0/26。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=1(5 组 predict + 5 resume 运行中)。 -->
<!-- ✅ 2026-12-17 04:39 wake2352：例行巡检(无新令，续 wake2351)。inbox 无本线新令(last_run_id=366=posttrain/.17 只读探测，非本线)。✅ 本机 ops relay 健康(PID 4104252, ppid=1)。✅ 5 组 predict 全活(19 run_verified_full + 5 qiming + 6 adaptive + 40 gw_proxy)。0 runaway(高RSS>50GB 全 pretrain_launcher 别线不碰)。内存 ~299G 可用、load ~30(主 pretrain)。✅ adaptive(per-run_tag)：1213 cur=1(last429 04:25)、qwen=10、kimi=9、glm=3(last429 03:58)、flash=1(last429 04:30)、TB=10(429total=0)。🔧 本轮主动动作：5 个已退出臂 infra 空patch → scan_rerun_queue --apply + env resume：① 1213 arm1(41)/arm2(78)/arm4(44)→删 163，resume pid 3041263/4/5(workers=1 serial，deepseek 夜晨 429 回退)；② glm arm0(198)/arm3(192)→删 390，resume pid 3041266/7(workers=4 parallel)。5 新 pid 全 ALIVE，log 显示 pending=41/78/44/198/192 正常重跑。📊 arm0-4 文件数：1213 496/501/501/499/501、qwen 452/454/423/423/484、kimi 501/459/501/486/499、glm 501/475/396/501/474、flash 401/394/501/501/501；arm5 qiming 1213=497/qwen=159/kimi=330/glm=306/flash=318。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=1(5 组 predict + 5 resume 运行中)。 -->
<!-- ✅ 2026-12-17 04:26 wake2351：例行巡检(无新令，续 wake2350)。inbox 无本线新令(last_run_id=366=posttrain/.17 只读探测，非本线)。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 13h31m)。✅ 5 组 predict 全活(17 run_verified_full + 16 qiming + 7 adaptive + 40 gw_proxy，ppid=1)。0 runaway(高RSS>50GB 全 pretrain_launcher 别线不碰、本线无高CPU)。内存 ~299G 可用、load ~30(主 pretrain)。✅ adaptive(per-run_tag)：1213 cur=1(last429 04:25)、qwen=10(clean)、kimi=9(last429 01:17)、glm=2(last429 03:58)、flash=1(last429 04:26)、TB doubao=10(429total=0)。📊 prediction 文件数(arm0-4)：1213 494/501/501/499/501、qwen 452/454/423/423/483、kimi 501/455/501/486/499、glm 501/475/396/501/474、flash 400/393/501/501/501；arm5 qiming 1213=497/qwen=159/kimi=328/glm=304/flash=316。本轮无臂自然退出，无新 --apply+resume 动作(上轮已补 1213 arm0+flash arm4)。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=1(5 组 predict + 2 resume 运行中)。 -->
<!-- ✅ 2026-12-17 01:48 wake2350：例行巡检(无新令，续 wake2349)。inbox 无本线新令(RUN366=posttrain/.17 只读探测，非本线)。✅ 本机 ops relay 健康(PID 4104252, ppid=1)。✅ 5 组 predict 全活。🔧 本轮主动动作：补齐 2 个已退出臂的 infra 空patch —— ① 1213 arm0(zhulong low) 01:20 自然收口 merged 500/500，59 infra 空patch 滞留 → scan_rerun_queue --apply 删 59 → env resume(pid 1996176, port 9100, think low)，log 已产出 patch(最大 186KB)；② flash arm4(cline-patched) 12-16 11:34 收口，8 infra 空patch → --apply 删 8 → env resume(pid 2534599, port 9144)，log 显示 pending=8(serial) 正常重跑并产 patch。⚠️ 事故复盘：首轮 resume 误用 `source /proc/<pid>/environ`(LS_COLORS/PROMPT_COMMAND 含特殊字符)致 env 部分生效、进程以错误 PRED_SUBDIR=predictions 起跑(1937664)，已 kill 进程组并清理其写进 predictions/ 的 21 个错误空patch 文件；改用 `env VAR=... cmd` 显式传参无此问题。剩余：qwen 各臂/glm arm0/1/3/4/flash arm0/1/1213 arm2/3/4 的 predict 进程仍在跑(未退出)，其 infra 空patch 待自然退出后再 --apply+resume。无组 6 臂全收口→本轮不触发 eval。ERROR=0。WAITING=1(5 组 predict + 2 resume 运行中)。 -->
<!-- ✅ 2026-12-17 01:22 wake2349：例行巡检(无新令，续 wake2348)。✅ 主动补齐 6 个已退出臂的 infra 空patch(scan_rerun_queue --apply + 手工 resume)：kimi arm1(115)/arm3(80)、glm arm2(183)、flash arm2(70)/arm3(67)、1213 arm1(55)，共 ~570 空patch 已重跑中(6 新 run_verified_full 已起)。✅ ops relay 健康(PID 4104252)。✅ 5 组 predict 全活(20 run_verified_full + 5 qiming + 6 adaptive + 36 gw_proxy)。adaptive 全 clean(1213/flash/qwen/kimi/glm=10、TB=10)。内存 ~296G 可用、load ~32。剩余 flash arm4(cline-patched, 8 infra) 待下轮(不同 harness 需 cline env)。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-17 00:55 wake2348：例行巡检(无新令，续 wake2347)。inbox 无本线新令(RUN366=posttrain/.17 只读探测，非本线)。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 10h01m)。✅ 5 组 predict 全活(18 run_verified_full + 5 qiming arm5 + 7 adaptive watcher + 40 gw_proxy，ppid=1)。0 runaway(高RSS>50GB 全 pretrain_launcher 别线不碰、本线无高CPU)。内存 ~304G 可用、load ~30(主 pretrain)。✅ adaptive：1213 current=9 爬坡中(mode=off、last_429 23:25、last_ok 00:56)、flash/qwen/kimi/glm=10 clean、TB=10(429total=0)。📊 infra 空patch待重跑队列(scan_rerun_queue 现扫)：1213 59/55/55/56/34/12；qwen 109/85/92/102/84/3；kimi 0/115/0/80/0/38；glm 198/151/183/192/175/25；flash 60/59/70/67/8/20。prediction 文件数(arm0-4)：1213 494/500/466/467/476、qwen 436/440/408/411/459、kimi 498/491/500/485/498、glm 492/459/498/494/461、flash 377/367/500/500/500；arm5 qiming 1213=496/qwen=148/kimi=311/glm=292/flash=297。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-17 00:49 wake2347：例行巡检(无新令，续 wake2346)。inbox 无本线新令(RUN365/366=posttrain/.17 只读探测，非本线)。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 9h55m)。✅ 5 组 predict 全活(17 run_verified_full + 5 qiming arm5 + 6 adaptive watcher + 40 gw_proxy，ppid=1)。0 runaway(高RSS>50GB 全 pretrain_launcher 别线不碰、本线无高CPU)。内存 ~304G 可用、load ~30(主 pretrain)。✅ adaptive：1213 current=8 爬坡中(mode=off、last_429 23:25、last_ok 00:49)、flash/qwen/kimi/glm=10 clean、TB=10(429total=0)。📊 prediction 文件数(arm0-4)：1213 495/501/464/467/476、qwen 436/440/408/411/460、kimi 499/492/501/486/499、glm 490/458/499/493/460、flash 376/368/501/501/501；arm5 qiming 1213=497/qwen=148/kimi=311/glm=291/flash=297。infra 待重跑队列沿用 wake2346。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-17 00:39 wake2346：例行巡检(无新令，续 wake2345)。inbox 无本线新令(RUN365/366=posttrain/.17/.29 只读探测，非本线)。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 9h+)。✅ 5 组 predict 全活(17 run_verified_full + 5 qiming arm5 + 6 adaptive watcher + 40 gw_proxy，ppid=1)。0 runaway(高RSS>50GB 全 pretrain_launcher 别线不碰、本线无高CPU)。内存 ~305G 可用、load ~34(主 pretrain)。✅ adaptive：1213 current=7 爬坡中(mode=off、last_429 23:25:48、last_ok 00:39:00)、flash/qwen/kimi/glm=10 clean、TB=10(429total=0)。📊 infra 空patch待重跑队列(scan_rerun_queue)：1213 59/55/55/56/34/12；qwen 109/85/92/102/84/3；kimi 0/115/0/80/0/38；glm 198/151/183/192/175/25；flash 60/59/70/67/8/20。prediction 文件数(arm0-4)：1213 494/496/464/467/476、qwen 435/440/408/410/460、kimi 499/492/501/486/499、glm 489/458/499/493/459、flash 376/367/501/501/501；arm5 qiming 1213=497/qwen=146/kimi=308/glm=291/flash=297。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-17 00:28 wake2345：例行巡检(无新令，续 wake2344)。inbox 无本线新令(RUN366=posttrain/.17 非本线，.last_run_id.17=366)。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 9h+)。✅ 5 组 predict 全活(17 run_verified_full + 5 qiming arm5 + 6 adaptive watcher + 40 gw_proxy，ppid=1)。0 runaway(高RSS>50GB 全 pretrain_launcher 别线不碰、本线无高CPU)。内存 ~305G 可用、load ~30(主 pretrain)。✅ adaptive：1213 current=6 爬坡中(mode=off、last_429 23:25:48、last_ok 00:27:58)、flash/qwen/kimi/glm=10 clean、TB=10(429total=0)。📊 进度(有效=非空patch+infra=空patch待重跑)：1213 有效 366/381/363/353/348/399 + infra 59/55/55/56/34/12；qwen 214/217/265/272/297/143 + 109/85/92/102/84/3；kimi 485/328/496/379/473/271 + 0/115/0/80/0/37；glm 267/277/286/279/269/265 + 198/151/183/192/175/25；flash 305/290/418/412/483/237 + 60/59/70/67/8/20。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- 📦 wake2344 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2342 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2341 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2340 心跳原文（例行巡检）→ daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2315~wake2339 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake222~wake2314 心跳原文 ×140 条（例行巡检/已归档）→ daily-memories-harness/2026-12-15 与 2026-12-16.md -->
<!-- 📦 wake2121 归档 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake1851~wake2120 心跳原文 ×12 条（例行巡检/已归档）→ daily-memories-harness/2026-12-13 与 2026-12-14 与 2026-12-15 与 2026-12-16.md -->
<!-- 📦 方案A 落地详情原文（wake1623/⚡扩并发/ops RUN_ID 367/HEALTH/wake1621/wake1622）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-13 wake1845」节。核心结论：方案A 落地成功，arm1=20/arm0=14/arm5=3shard，六臂 gw_proxy 累计 429=960/1009/522/800/918/161（历史+间歇，非活跃限流），arm1 09:55 一次真实限流被 adaptive 吸收未回滚。-->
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
```
PHASE:        Phase 10 · 五组并发评测并行：(A) deepseek-v4-pro SWE-bench 6×500（1213_deepseek6x500 运行中）· (B) qwen3.8-27b / kimi-k2.6 / glm-5.2 / deepseek-v4-flash 4 组 SWE-bench 6×500 已放量 · (C) TB doubao 6×89 已放全量（1214_doubao_tb6x89）
               已完成:       (A) 1211_doubao6x500 保全 PRESERVED · deepseek 6×500 canary/preflight/全量起跑 · gen_report 模型身份核验节 · quota 多轮枯竭+隔离+resume · 429 自适应回退三件套落地(adaptive_429_watcher.py / scan_rerun_queue.py / per-run_tag 状态)。(B) 报告精简规范(6way/10way 4 部分，54b62672a0 + 156272ba0c) · experiment_registry 更新 · 通用 launch_swebench_6x500_any_model.sh + launch/eval_terminalbench 脚本 + 4 harbor adapter 落地 · 修复 launch 脚本 PORT_BASE/RUN_TAG 参数错位 bug · 4 组 SWE-bench canary 全过 + 500 放量 · TB 6×89 全量放行 · 模型身份核验 5 key 全 HTTP 200 无回退。✅ TB 计数 bug 修复(2026-12-14 最新令)：count_tb_progress.py 去重计数(只认全量轮 task_name) + status/eval 脚本只认全量轮 task_name 去重 + SWE-bench arm×case_id 去重复核(文件数==去重 case_id，无虚高)，判据 dedup/valid ≤89、SWE-bench ≤500。
               当前动作:   例行巡检(wake2353)。✅ RCA 已收口不动(TB 6×89 zhulong-none 低分=harness 缺陷无命令工具，非能力失败)。✅ 本机 ops relay 健康(PID 4104252)。✅ 5 组 predict 全活 + 5 resume(1213 arm1/2/4 + glm arm0/3，pid 3041263/4/5 + 3041266/7)全 ALIVE。0 runaway、内存 ~298G 可用、load ~31(主 pretrain)。adaptive 正常回退(1213 cur=2/flash cur=1/glm cur=4 夜晨 429，qwen/kimi/TB clean 高位)。本轮无新臂自然退出，无新 --apply+resume 动作。
             下一步:     任一组 6 臂收口(0 infra 残留)→scan_rerun_queue --apply→resume→eval→gen_report(4 部分精简+有效口径)。待自然退出臂的 infra 空patch：qwen 各臂(109/85/92/102/85)/glm arm1(151)/arm4(175)/flash arm0(62)/arm1(65)/1213 arm0(44)/arm3(79) 进程退出后逐一 --apply+resume。1213：arm0-4 收口 + arm5 qiming 收口→eval→gen_report。全部 SWE-bench none 臂收口后 → 翻 fork act enableBash→true → 重跑 TB 6×89 → eval 重出数。TB infra 92 题(超时型)重跑口径待定。
             阻塞:         无硬阻塞。arm5 qiming 各组仍慢(qwen=160/kimi=331/glm=306/flash=318 为进度瓶颈)。infra 空patch 待重跑(现扫)：1213 arm0(44)/arm3(79)/arm5(14)、qwen 各臂(109/85/92/102/85)、glm arm1(151)/arm4(175)、flash arm0(65)/arm1(67)、kimi arm5(55)；对应 predict 进程仍在跑、未退出，待自然退出后 --apply+resume。
            ERROR_COUNT:  0
```

> 📦 wake1517~wake1539 心跳原文（23 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1517~1536 / wake1537~1539」节
> 📦 wake1540~wake1545 心跳原文（6 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1540~1545」节

> 📦 wake1546~wake1555 心跳原文（9 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1546~1555」节

> 📦 wake1511~wake1516 心跳原文（6 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1511~1516」节

> 📦 wake1510~wake1502 心跳原文（9 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1502~1510」节

> 📦 wake1501 心跳原文（空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1501」节
> 📦 wake1500~wake1496 心跳原文（5 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1496~1500」节

> 📦 wake1495~wake1485 心跳原文（11 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1485~1495」节

> 📦 wake1484~wake1483 心跳原文（2 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1483~1484」节

> 📦 wake1556~wake1557 心跳原文（2 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1556~1557」节
> 📦 wake1558~wake1559 心跳原文（2 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1558~1559」节

> 📦 wake1560~wake1563 心跳原文（4 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1560~1563」节

> 📦 wake1564 心跳原文 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1560~1563」节

> 📦 wake1575~wake1596 心跳原文（22 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1575~1596」节

> 📦 已闭合历史段（trace 核验 6 臂 / ETA 预测 / wake1482·1481 / wake1418·1417 = 6 臂重启与 run_tag 日期前缀交付）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-13 wake1876」节。

<!-- 📦 wake 心跳原文 ×1 条（例行巡检/已归档）→ daily-memories-harness/2026-12-13.md -->
