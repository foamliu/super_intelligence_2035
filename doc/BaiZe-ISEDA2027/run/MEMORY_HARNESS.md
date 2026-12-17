# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

> 🔴 **用户令 · 2026-12-16 08:2x（最高优先）· 本机 ops 中继：若不在 → 拉起来**（详见 `BAIZE_HARNESS_TASK.md` 顶部）：`pgrep -af baize_ops_relay.sh` 看本机 relay 在不在；不在则 `setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &` 拉起（⚠️ 同机只留一个实例，先 `pgrep -af relay` 看别的线是否已起；`STATE` 写死 `.last_run_id.17` 起前先 cat）；已在则确认健康。记录到本 MEMORY 顶部 + daily。**背景**：relay 自 12-12 01:44 RUN 366 后 4 天无回执。

WAITING: 0
ETA: (实测 2026-12-17 09:52 · 窗口 6h · T1=03:52:18 epoch1797450738 / T2=09:52:18 epoch1797472338 · 速度=两时间点有效文件数差÷6h；有效=model_patch 非空且非 infra，按落盘 mtime 归属；证据 manifests/eta_measured_20261217.json)
  deepseek1213: 收口 1d5h~1d12h / 报告 1d12h~1d19h · 瓶颈 arm5 qiming(剩78@2.2题/h) · arm0-4 剩16-57 近尾
  qwen1214:    收口 4d13h~4d13h / 报告 4d20h~4d20h · 瓶颈 arm5 qiming(剩327@3.0题/h，串行硬瓶颈) · arm0-4 剩85-159
  kimi1214:    收口 2d20h~3d7h / 报告 3d3h~3d14h · 瓶颈 arm5 qiming(剩206@3.0题/h) · arm0-4 基本已收口
  glm1214:     收口 2d10h~3d19h / 报告 2d17h~4d2h · 瓶颈 arm1(剩168@1.8/h)+arm4(剩186@2.8/h)+arm5(剩202@3.8/h)
  flash1214:   收口 2d1h~2d5h / 报告 2d8h~2d12h · 瓶颈 arm5(剩223@4.5/h)+arm0(剩128)+arm1(剩136) · arm2-4 已收口
  TB 6x89:     已收口(报告 12-14 已出 report_terminalbench_6x89_1214_doubao_tb6x89_zh.html)；enableBash 修复后重跑另计(依赖 SWE 收口)
  区间口径: 最快=max(6h,12h)题/h / 最慢=min(6h,12h)题/h(为0则退 24h)；eval+gen_report 固定≈6-7h(1211 实测 6 臂 eval 串行 09:48→15:31=5.7h)
  假设(对 ETA 方向): ①白天同事抢 key→429 降并发(1213/flash 最重)=延后，夜间爬坡=提前；②arm5 qiming 串行 1 题/次≈3题/h 是全局硬瓶颈=延后(无并发手段)；③infra 空patch 需二次 resume=延后(已计入 infra 残留)；④key 稳定=提前。逐臂有效数/剩余/速度全表见 manifests JSON。
      <!-- ✅ 2026-12-17 15:18 wake2418：例行巡检(无新令，续 wake2417)。inbox 无本线新令(RUN_ID 365/366 均非本线，只读)。ETA 用户令(12-17)已交付、RCA 已收口不动。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime ~1d00:33)。✅ 5 组 predict 全活(11 run_verified_full arm0-4 + 5 qiming arm5 + 6 adaptive watcher + ~40 gw_proxy，均 ppid=1)。0 runaway(高RSS 46.8G 全 pretrain_launcher py310 别线不碰)。内存 ~297G 可用、load ~29.8(主 pretrain)。🔧 本轮无臂退出、无 --apply+resume 动作(5 组 arm5 最新 patch mtime 15:04-15:17 正常产)。✅ adaptive(per-run_tag 实测，读 manifests JSON)：1213 cur=4(last429 14:25 风暴已回落 last_ok 15:17)、flash cur=4(11:03)、qwen cur=4(12-15)、kimi cur=4(01:17)、glm cur=4(13:58 由 1 爬回)、TB cur=4(429total=0)。📊 进度(去重 case_id，上限 500；a2/a3=zhulong-policy、a4=cline-patched、a5=qiming)：1213 500/500/500/500/500+a5=490(arm0-4 收口，仅 arm5 qiming 剩 10)、qwen 489/493/458/460/452+a5=190、kimi 500/500/500/500/500+a5=397(resume)、glm 485/409/500/494/378+a5=368(resume)、flash 471/472/500/500/500+a5=359。infra 残留沿用 wake2416。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=0。 -->
      <!-- ✅ 2026-12-17 15:16 wake2417：例行巡检(无新令，续 wake2416)。inbox 无本线新令(RUN_ID 365/366 均非本线，只读)。ETA 用户令(12-17)已交付、RCA 已收口不动。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 1d00:22)。✅ 5 组 predict 全活(11 run_verified_full arm0-4 + 5 qiming arm5 + 6 adaptive watcher + ~40 gw_proxy，均 ppid=1)。0 runaway(本线无 >10GB RSS / >800%CPU；高RSS 46G 全 pretrain_launcher py310 别线不碰)。内存 ~295G 可用、load ~28.5(主 pretrain)。🔧 本轮无臂退出、无 --apply+resume 动作(5 组 arm5 均正常产 patch)。✅ adaptive(per-run_tag 实测，读 manifests JSON)：1213 cur=4(last429 14:25 现役 429 风暴已回落，last_ok 15:12)、flash cur=4(11:03)、qwen cur=4(12-15)、kimi cur=4(01:17)、glm cur=4(13:58 由 1 爬回)、TB cur=4(429total=0)。📊 进度(去重 case_id，上限 500；a2/a3=zhulong-policy、a4=cline-patched、a5=qiming)：1213 500/500/500/500/500+a5=490(arm0-4 收口，仅 arm5 qiming 剩 10)、qwen 488/493/458/460/452+a5=190、kimi 500/500/500/500/500+a5=396(resume)、glm 485/409/500/494/378+a5=367(resume)、flash 471/471/500/500/500+a5=358。infra 空patch 残留沿用 wake2416。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=0。 -->
      <!-- ✅ 2026-12-17 15:07 wake2416：例行巡检(无新令，续 wake2415)。inbox 无本线新令(RUN_ID 365/366 均非本线，只读)。ETA 用户令(12-17)已交付、RCA 已收口不动。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 1d00:11)。✅ 5 组 predict 全活(11 run_verified_full arm0-4 + 5 qiming arm5 + 6 adaptive watcher + ~40 gw_proxy，均 ppid=1)。0 runaway(本线无 >10GB RSS / >800%CPU；高RSS 全 pretrain 别线不碰)。内存 ~244G 可用、load ~31.1(主 pretrain)。🔧 本轮无臂退出、无 --apply+resume 动作(5 组 arm5 均正常产 patch)。✅ adaptive(per-run_tag 实测，读 manifests JSON)：1213 cur=4(last429 14:25 现役 429 风暴已回落，last_ok 15:05)、flash cur=4(last429 11:03)、qwen cur=4(12-15)、kimi cur=4(01:17)、glm cur=4(13:58 由 1 爬回)、TB cur=4(429total=0)。📊 进度(去重 case_id，上限 500；a2/a3=zhulong-policy、a4=cline-patched、a5=qiming)：1213 500/500/500/500/500+a5=488(arm0-4 收口，仅 arm5 qiming 剩 12，14:25 429 风暴曾卡)、qwen 488/492/457/460/449+a5=190、kimi 500/500/500/500/500+a5=395(resume)、glm 483/406/500/492/377+a5=364(resume)、flash 469/470/500/500/500+a5=357。infra 空patch 残留(manifests rerun_queue JSON)：1213 a2=24/a3=33/a4=1、qwen 109/85/92/102/0/6、kimi a5=66、glm 35/0/0/40/0/35、flash 81/83/0/0/0/30。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=0。 -->
      <!-- ✅ 2026-12-17 15:00 wake2415：例行巡检(无新令，续 wake2414)。inbox 无本线新令(RUN_ID 365/366=.29 trace 清单 / posttrain .17 沙盒探测，均非本线只读)。ETA 用户令(12-17)已交付、RCA 已收口不动。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 1d00:06)。✅ 5 组 predict 全活(16 procs：11 run_verified_full arm0-4 + 5 qiming arm5 + 6 adaptive watcher，均 ppid=1)。0 runaway(本线无 >10GB RSS / >800%CPU；高RSS 全 pretrain 别线不碰)。内存 ~234G 可用、load ~29.3(主 pretrain)。🔧 本轮无臂退出、无 --apply+resume 动作(5 组 arm5 均正常产 patch)。✅ adaptive(per-run_tag 实测)：1213 cur=3(last429 14:25 现役 429 风暴已回落、last_ok 14:58，14:54 时 cur=2)、flash cur=4(last429 11:03)、qwen cur=4(12-15)、kimi cur=4(01:17)、glm cur=4(13:58 由 1 爬回)、TB cur=4(429total=0)。📊 进度(去重 case_id，上限 500；a2/a3=zhulong-policy、a4=cline-patched、a5=qiming)：1213 500/500/500/500/500+a5=489(arm0-4 收口，仅 arm5 剩 11)、qwen 487/492/457/459/448+a5=189、kimi 500/500/500/500/500+a5=394(resume)、glm 484/404/500/492/374+a5=364(resume)、flash 470/471/500/500/500+a5=358。infra 残留沿用 wake2392。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=0。 -->
      <!-- ✅ 2026-12-17 14:54 wake2414：例行巡检(无新令，续 wake2413)。inbox 无本线新令(RUN_ID 366=posttrain .17 沙盒链路探测，非本线，只读)。ETA 用户令(12-17)已交付、RCA 已收口不动。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 1d00:00)。✅ 5 组 predict 全活(11 run_verified_full arm0-4 + 5 qiming arm5 + 6 adaptive watcher + 41 gw_proxy，均 ppid=1)。0 runaway(本线无 >10GB RSS / >800%CPU；高RSS ~67GB 全 pretrain_launcher py310 别线不碰)。内存 ~296G 可用、load ~28.8(主 pretrain)。🔧 本轮无臂退出、无 --apply+resume 动作(5 组 arm5 均正常产 patch)。✅ adaptive(per-run_tag 实测)：1213 cur=2(last429 14:25 现役 429 风暴、watcher 已降 4→2，last_ok 14:54)、flash cur=4(11:03,14:53)、qwen cur=4(12-15,14:54)、kimi cur=4(01:17,14:53)、glm cur=4(13:58 由 1 爬回 4,14:54)、TB cur=4(429total=0)。📊 进度(去重 case_id，上限 500；a2/a3=zhulong-policy、a4=cline-patched、a5=qiming)：1213 500/500/500/500/500+a5=488(arm0-4 收口，仅 arm5 剩 12)、qwen 487/491/456/459/447+a5=189、kimi 500/500/500/500/500+a5=393(resume)、glm 481/401/500/490/372+a5=363(resume)、flash 469/470/500/500/500+a5=357。infra 残留沿用 wake2392。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=0。 -->
      <!-- ✅ 2026-12-17 14:48 wake2413：例行巡检(无新令，续 wake2412)。inbox 无本线新令(RUN_ID 365/366 均非本线，只读)。ETA 用户令(12-17)已交付、RCA 已收口不动。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime ~23h55m)。✅ 5 组 predict 全活(11 run_verified_full arm0-4 + 5 qiming arm5 + 6 adaptive watcher + 36 gw_proxy，均 ppid=1)。0 runaway(本线无 >10GB RSS / >800%CPU；高RSS ~71GB 全 pretrain py310 别线不碰)。内存 ~296G 可用、load ~31(主 pretrain)。🔧 本轮无臂退出、无 --apply+resume 动作(5 组 arm5 均正常产 patch)。✅ adaptive(per-run_tag 实测)：1213 cur=1(last429 14:25 现役 429 风暴、watcher 已降，last_ok 14:44)、flash cur=4(11:03,14:43)、qwen cur=4(12-15,14:44)、kimi cur=4(01:17,14:43)、glm cur=4(13:58 由 1 爬回 4,14:44)、TB cur=4(429total=0)。📊 进度(去重 case_id，上限 500；a2/a3=zhulong-policy、a4=cline-patched、a5=qiming)：1213 500/500/500/500/500+a5=488(arm0-4 收口，仅 arm5 剩 12)、qwen 487/491/456/459/447+a5=189、kimi 500/500/500/500/500+a5=393(resume)、glm 481/400/500/489/371+a5=361(resume)、flash 469/470/500/500/500+a5=357。infra 残留沿用 wake2392。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=0。 -->
      <!-- ✅ 2026-12-17 14:38 wake2412：例行巡检(无新令，续 wake2411)。inbox 无本线新令(RUN_ID 365/366 均非本线，只读)。ETA 用户令(12-17)已交付、RCA 已收口不动。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime ~23h45m)。✅ 5 组 predict 全活(11 run_verified_full arm0-4 + 5 qiming arm5 + 6 adaptive watcher + ~40 gw_proxy，均 ppid=1)。0 runaway(本线无 >10GB RSS / >800%CPU；高RSS 全 pretrain_launcher 别线不碰)。内存 ~297G 可用、load ~27(主 pretrain)。🔧 本轮无臂退出、无 --apply+resume 动作(glm/kimi/flash/qwen/1213 arm5 均正常产 patch)。✅ adaptive(per-run_tag 实测)：1213 cur=1(last429 14:25 现役 429 风暴、watcher 已降，last_ok 14:36)、flash cur=4(11:03)、qwen cur=4(12-15)、kimi cur=4(01:17)、glm cur=3(13:58 由 1 爬回)、TB cur=4(429total=0)。📊 进度(去重 case_id，上限 500；a2/a3=zhulong-policy、a4=cline-patched、a5=qiming)：1213 500/500/500/500/500+a5=488(arm0-4 收口，仅 arm5 剩 12)、qwen 487/490/456/459/444+a5=189、kimi 500/500/500/500/500+a5=391(resume)、glm 479/397/500/487/369+a5=361(resume)、flash 468/468/500/500/500+a5=355。infra 残留沿用 wake2392。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=0。 -->
      <!-- ✅ 2026-12-17 14:26 wake2411：例行巡检(无新令，续 wake2410)。inbox 无本线新令(RUN_ID 365/366 均非本线，只读)。ETA 用户令(12-17)已交付、RCA 已收口不动。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime ~23h32m)。✅ 5 组 predict 全活(11 run_verified_full arm0-4 + 5 qiming arm5 + 6 adaptive watcher + 40 gw_proxy，均 ppid=1)。0 runaway(本线无 >10GB RSS / >800%CPU；高RSS 全 pretrain_launcher 别线不碰)。内存 ~297G 可用、load ~27(主 pretrain)。🔧 本轮无臂退出、无 --apply+resume 动作(glm arm5 4190104 + kimi arm5 2525561 + flash arm5 3337984 + qwen arm5 2981062 正常产 patch，最新文件 mtime 14:00-14:23)。✅ adaptive(per-run_tag 实测)：1213 cur=1(last429 14:25 现役 429 风暴、watcher 已降，14:04 时 cur=4)、flash cur=4(11:03)、qwen cur=4(12-15)、kimi cur=4(01:17)、glm cur=2(13:58，由 1 爬回 2)、TB cur=4(429total=0)。📊 进度(去重 case_id；a2/a3=zhulong-policy、a4=cline-patched、a5=qiming)：1213 501/501/501/501/501+a5=489(arm0-4 收口，仅 arm5 剩 11)、qwen 486/491/455/458/442+a5=188、kimi 501/501/501/501/501+a5=392(resume)、glm 479/395/501/487/368+a5=362(resume)、flash 468/468/501/501/501+a5=356。infra 残留沿用 wake2392。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=0。 -->
      <!-- ✅ 2026-12-17 14:04 wake2410：例行巡检(无新令，续 wake2409)。inbox 无本线新令(RUN_ID 365/366=.29 trace 清单 / posttrain .17 沙盒探测，均非本线)。ETA 用户令(12-17)已交付、RCA 已收口不动。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime ~23h07m)。✅ 5 组 predict 全活(60 procs：11 run_verified_full arm0-4 + 12 qiming arm5 + 6 adaptive watcher + 38 gw_proxy，均 ppid=1)。0 runaway(本线无 >10GB RSS / >800%CPU；高RSS 全 pretrain megatron 别线不碰)。内存 ~299G 可用、load ~33(主 pretrain)。🔧 本轮无臂退出、无 --apply+resume 动作(glm arm5 resume 4190104 + kimi arm5 resume 2525561 正常产 patch)。✅ adaptive(per-run_tag 实测)：1213 cur=4(last429 09:25, last_ok 14:02, 429_total=69432)、flash cur=4(11:03, 14:02)、qwen cur=4(12-15, 14:02)、kimi cur=4(01:17, 14:02)、glm cur=1(last429 13:58 现役 429 风暴、watcher 已自动降)、TB cur=4(429total=0)。📊 进度(去重 case_id；a2/a3=zhulong-policy、a4=cline-patched、a5=qiming)：1213 500/500/500/500/500+a5=489(arm0-4 已收口，仅 arm5 剩 11)、qwen 485/489/454/457/438+a5=188、kimi 500/500/500/500/500+a5=391(resume)、glm 476/389/500/482/364+a5=361(resume)、flash 467/467/500/500/500+a5=355。infra 残留沿用 wake2392。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=0。 -->
      <!-- ✅ 2026-12-17 13:56 wake2409：例行巡检(无新令，续 wake2408)。inbox 无本线新令(RUN_ID 366=posttrain .17 沙盒探测，非本线)。ETA 用户令(12-17)已交付、RCA 已收口不动。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime ~23h02m)。✅ 5 组 predict 全活(64 procs：run_verified_full arm0-4 + 5 qiming arm5 + 6 adaptive + ~40 gw_proxy，均 ppid=1)。0 runaway(本线无 >10GB RSS / >800%CPU；高RSS 全 pretrain_launcher 别线不碰)。内存 ~300G 可用、load ~28.5(主 pretrain)。🔧 本轮无臂退出、无 --apply+resume 动作(glm arm5 resume 4190104 etime~1h20m + kimi arm5 resume 2525561 etime~1h43m 正常产 patch)。✅ adaptive(per-run_tag 实测)：1213 cur=4(last429 09:25, last_ok 13:56)、flash cur=4(11:03, 13:56)、qwen cur=4(12-15, 13:56)、kimi cur=4(01:17, 13:56)、glm cur=1(last429 13:56 现役 429 风暴、watcher 已自动降)、TB cur=4(429total=0)。📊 进度(去重 case_id；a2/a3=zhulong-policy、a4=cline-patched、a5=qiming)：1213 500/500/500/500/500+a5=489(arm0-4 已收口，仅 arm5 剩 11)、qwen 485/489/454/457/437+a5=187、kimi 500/500/500/500/500+a5=389(resume)、glm 472/389/500/482/363+a5=360(resume)、flash 466/466/500/500/500+a5=355。infra 残留沿用 wake2392。无组 6 臂全收口→不触发 eval。ERROR=0。WAITING=0。 -->
      <!-- 📦 wake2401~wake2408 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2400 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2399 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2398 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2396 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2395 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
     <!-- 📦 wake2394 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2379~wake2393 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2369~wake2378 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2357~wake2358 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2351~wake2356 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2345~wake2350 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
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
                                                                          当前动作:   例行巡检(wake2418，无新令)。✅ ETA 用户令(12-17)已于 wake2370/2371 交付+commit(a95e0c3b75 + 48dd8c8904)：5 组收口 ETA 已上 MEMORY 顶部 + manifests/eta_measured_20261217.json(逐臂两时间点实测速度)。✅ RCA 已收口不动(TB 6×89 zhulong-none 低分=harness 缺陷无命令工具，非能力失败)。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime ~1d00:33)。🔧 本轮无臂退出(5 组 arm5 最新 patch mtime 15:04-15:17 正常产)。⚠️ 1213 deepseek 14:25 现役 429 风暴已回落(adaptive cur 已回 4，last_ok 15:17)；glm cur=4(13:58 由 1 爬回)；flash cur=4(last429 11:03)。5 组 predict 全活(11 run_verified_full arm0-4 + 5 qiming arm5 + 6 adaptive watcher + ~40 gw_proxy)、0 runaway(高RSS 全 pretrain 别线)、内存 ~297G 可用、load ~29.8(主 pretrain)。
                    下一步:     任一组 6 臂收口(0 infra 残留)→scan_rerun_queue --apply→resume→eval→gen_report(4 部分精简+有效口径)。1213 arm0-4 已收口(500/500/500/500/500)，仅 arm5 qiming 剩 10 题→收口即触发该组 eval+gen_report。待自然退出臂 infra 空patch：qwen arm0-3(109/85/92/102)、glm arm0(35)/arm3(40)、flash arm0(81)/arm1(83)、kimi arm5(66)、1213 arm2(24)/arm3(33)/arm4(1) 进程退出后逐一 --apply+resume。全部 SWE-bench none 臂收口后 → 翻 fork act enableBash→true → 重跑 TB 6×89 → eval 重出数。TB infra 92 题(超时型)重跑口径待定。
                                     阻塞:         无硬阻塞。1213 deepseek 白天 429 风暴(cur=4)为进度瓶颈，夜间自然恢复。arm5 qiming 各组仍慢(qwen=190/kimi=397/glm=368/flash=359)。infra 空patch 待重跑(现扫)：1213 a2=24/a3=33/a4=1、qwen 109/85/92/102/0/6、kimi a5=66、glm 35/0/0/40/0/35、flash 81/83/0/0/0/30(glm arm1/2/4、qwen arm4、kimi arm1 已于 wake2383 --apply 清零并 resume)。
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
