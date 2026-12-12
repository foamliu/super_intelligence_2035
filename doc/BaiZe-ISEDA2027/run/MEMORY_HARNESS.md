# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-12 21:02 wake1739：例行巡检(无新令)。方案A 已落地(09:25)，任务书顶部令继续重复下发无需重复执行。done arm0/1/2/3/4/5=500/422/500/500/500/500（arm2/3=zhulong-policy__*、arm4=cline-patched__*、arm5=qiming__*.json 在 predictions_ablate_arm5_* 目录，剩=arm1 78 全 django 同 repo 锁串行化尾部，合计 2922/3000）。arm1(20 medium) 当前 django-15503 长题进行中（run_single.py 活跃 ~23min + cline 子进程 2.4%CPU RSS218MB 正常，medium 长题未超 1800s），末题 django-15022 20:39:30 落盘。较上轮 arm1 持平 422（django-15503 长题进行中）。429 无新增（proxy 960/1009/522/800/918/161 未变，mtime 全未动；boost_arm1.log 429 行仍 8=09:55 spike 残留已自愈，quota-blocked 7 次累计均已计入）。ERROR=0。predict×1(3820843 ppid=1 CPU0% RSS40MB)+gw_proxy×6 存活无失控。inbox 顶部仍 RUN366(posttrain/.17)非本线新令；RUN369 留待报告阶段。下一步等 arm1(~78) 收口→eval_doubao_6x500+gen_report_6way+archive_traces_by_runtag（报告须标「分段并发」+ 单列 quota-blocked + timeout-budget 列）。WAITING:1（arm1 长跑异步，30min 轮询省 token）。 -->
<!-- ✅ 2026-12-12 20:58 wake1738：例行巡检(无新令)。方案A 已落地(09:25)，任务书顶部令继续重复下发无需重复执行。done arm0/1/2/3/4/5=500/422/500/500/500/500（arm2/3=zhulong-policy__*、arm4=cline-patched__*、arm5=qiming__*.json 在 predictions_ablate_arm5_* 目录，剩=arm1 78 全 django 同 repo 锁串行化尾部，合计 2922/3000）。arm1(20 medium) 当前 django-15503(run_single.py 活跃 ~18min，cline 2.4%CPU RSS214MB 正常，medium 长题未超 1800s)，末题 django-15022 20:39:30 落盘。较上轮 arm1 持平 422（django-15503 长题进行中）。429 无新增（proxy 960/1009/522/800/918/161 未变，mtime 全未动；boost_arm1.log 429 行仍 8、adaptive 事件 6 次全在 16:02 前已自愈，quota-blocked 7 次累计末次 19:23:54 均已计入）。ERROR=0。predict×1(3820843 ppid=1 CPU0% RSS40MB)+gw_proxy×6 存活无失控。inbox 顶部仍 RUN366(posttrain/.17)非本线新令；RUN369 留待报告阶段。下一步等 arm1(~78) 收口→eval_doubao_6x500+gen_report_6way+archive_traces_by_runtag（报告须标「分段并发」+ 单列 quota-blocked + timeout-budget 列）。WAITING:1（arm1 长跑异步，30min 轮询省 token）。 -->
<!-- ✅ 2026-12-12 20:52 wake1737：例行巡检(无新令)。方案A 已落地(09:25)，任务书顶部令继续重复下发无需重复执行。done arm0/1/2/3/4/5=500/422/500/500/500/500（arm2/3=zhulong-policy__*、arm4=cline-patched__*、arm5=qiming__*.json 在 predictions_ablate_arm5_* 目录，剩=arm1 78 全 django 同 repo 锁串行化尾部，合计 2922/3000）。arm1(20 medium) 持续产出，当前 django-15503(run_single.py 活跃 ~13min，正常，medium 长题)，末题 django-15022 20:39:30 落盘（patch 1142B wall 67.1s，~1 题/min 尾部，adaptive 已 clean ramp 到 14）。较上轮 arm1 持平 422（django-15503 长题进行中）。429 无新增（proxy 960/1009/522/800/918/161 未变，mtime 全未动；boost_arm1.log 429 自适应事件 6 次全在 16:02 前已自愈，quota-blocked 7 次累计末次 19:23:54 均已计入）。ERROR=0。predict×1(3820843 ppid=1 CPU0% RSS40MB)+gw_proxy×6 存活无失控。inbox 顶部仍 RUN366(posttrain/.17)非本线新令；RUN369 留待报告阶段。下一步等 arm1(~78) 收口→eval_doubao_6x500+gen_report_6way+archive_traces_by_runtag（报告须标「分段并发」+ 单列 quota-blocked + timeout-budget 列）。WAITING:1（arm1 长跑异步，30min 轮询省 token）。 -->
<!-- ✅ 2026-12-12 20:48 wake1736：例行巡检(无新令)。方案A 已落地(09:25)，任务书顶部令继续重复下发无需重复执行。done arm0/1/2/3/4/5=500/422/500/500/500/500（arm2/3=zhulong-policy__*、arm4=cline-patched__*、arm5=qiming__*.json 在 predictions_ablate_arm5_* 目录，剩=arm1 78 全 django 同 repo 锁串行化尾部，合计 2922/3000）。arm1(20 medium) 持续产出，当前 django-15503(cline 活跃 ~9min，3.0%CPU RSS205MB 正常)，末题 django-15022 20:39:30 落盘（patch 1142B wall 67.1s）。较上轮 arm1 持平 422（django-15503 长题进行中）。429 无新增（proxy 960/1009/522/800/918/161 未变，mtime 全未动；boost_arm1.log 429 行仍 8=09:55 spike 残留已自愈）。quota-blocked arm1=7(累计，报告阶段单列)。ERROR=0。predict×1(3820843 ppid=1 CPU0% RSS40MB)+gw_proxy×6 存活无失控。inbox 顶部仍 RUN366(posttrain/.17)非本线新令；RUN369 留待报告阶段。下一步等 arm1(~78) 收口→eval_doubao_6x500+gen_report_6way+archive_traces_by_runtag（报告须标「分段并发」+ 单列 quota-blocked + timeout-budget 列）。WAITING:1（arm1 长跑异步，30min 轮询省 token）。 -->
<!-- ✅ 2026-12-12 20:43 wake1735：例行巡检(无新令)。方案A 已落地(09:25)，任务书顶部令继续重复下发无需重复执行。done arm0/1/2/3/4/5=500/422/500/500/500/500（arm2/3=zhulong-policy__*、arm4=cline-patched__*、arm5=qiming__*.json 在 predictions_ablate_arm5_* 目录，剩=arm1 78 全 django 同 repo 锁串行化尾部，合计 2922/3000）。arm1(20 medium) 持续产出，当前 django-15503(cline 活跃 ~3min，5.3%CPU RSS201MB 正常)，末题 django-15022 20:39:30 落盘（patch 1142B wall 67.1s，~1 题/min 尾部，adaptive 已 clean ramp 到 14）。较上轮 arm1 +4(418→422)。429 无新增（proxy 960/1009/522/800/918/161 未变，mtime 全未动）。ERROR=0（最终 JSON：status:error=0、timeout=0、rc!=0=0、quota_blocked=0）。predict×1(3820843 ppid=1 CPU0% RSS40MB)+gw_proxy×6 存活无失控。inbox 顶部仍 RUN366(posttrain/.17)非本线新令；RUN369 留待报告阶段。下一步等 arm1(~78) 收口→eval_doubao_6x500+gen_report_6way+archive_traces_by_runtag（报告须标「分段并发」+ 单列 quota-blocked 瞬时事件 + timeout-budget 列）。WAITING:1（arm1 长跑异步，30min 轮询省 token）。 -->
<!-- ✅ 2026-12-12 20:37 wake1734：例行巡检(无新令)。方案A 已落地(09:25)，任务书顶部令继续重复下发无需重复执行。done arm0/1/2/3/4/5=500/418/500/500/500/500（arm2/3=zhulong-policy__*、arm4=cline-patched__*、arm5=qiming__*.json 在 predictions_ablate_arm5_* 目录，剩=arm1 82 全 django 同 repo 锁串行化尾部，合计 2918/3000）。arm1(20 medium) 持续产出，末题 django-14792 20:35:19 落盘（patch 767B wall 76.7s，~1-2 题/min 尾部，adaptive 已 ramp 到 14）。较上轮 arm1 +2(416→418)。429 无新增（proxy 960/1009/522/800/918/161 未变，mtime 全未动）。ERROR=0(status:error=0)。quota-blocked arm1=7(累计，报告阶段单列)。predict×1(3820843 ppid=1 CPU0% RSS40MB)+gw_proxy×6 存活无失控。inbox 顶部仍 RUN366(posttrain/.17)非本线新令；RUN369 留待报告阶段。下一步等 arm1(~82) 收口→eval_doubao_6x500+gen_report_6way+archive_traces_by_runtag（报告须标「分段并发」+ 单列 quota-blocked + timeout-budget 列）。WAITING:1（arm1 长跑异步，30min 轮询省 token）。 -->
<!-- ✅ 2026-12-12 20:29 wake1733：例行巡检(无新令)。方案A 已落地(09:25)，任务书顶部令继续重复下发无需重复执行。done arm0/1/2/3/4/5=500/416/500/500/500/500（arm2/3=zhulong-policy__*、arm4=cline-patched__*、arm5=qiming__*，剩=arm1 84 全 django 同 repo 锁串行化尾部，合计 2916/3000）。arm1(20 medium) 持续产出，当前 django-14787(cline 活跃 ~4min，3.5%CPU RSS201MB 正常)，末题 20:25:21 落盘（patch 1339B wall 76.5s，~1-2 题/min 尾部，adaptive 已 ramp 到 13）。较上轮 arm1 +1(415→416)。429 无新增（proxy 960/1009/522/800/918/161 未变，mtime 全未动；boost_arm1.log 429 行仍 8=09:55 那次 spike 残留，已自愈）。ERROR=0。quota-blocked arm1=7(累计，报告阶段单列)。predict×1(3820843 ppid=1 CPU0% RSS40MB)+gw_proxy×6 存活无失控。inbox 顶部仍 RUN366(posttrain/.17)非本线新令；RUN369 留待报告阶段。下一步等 arm1(~84) 收口→eval_doubao_6x500+gen_report_6way+archive_traces_by_runtag（报告须标「分段并发」+ 单列 quota-blocked + timeout-budget 列）。WAITING:1（arm1 长跑异步，30min 轮询省 token）。 -->
<!-- ✅ 2026-12-12 20:23 wake1732：例行巡检(无新令)。方案A 已落地(09:25)，任务书顶部令继续重复下发无需重复执行。done arm0/1/2/3/4/5=500/415/500/500/500/500（arm2/3=zhulong-policy__*、arm4=cline-patched__*、arm5=qiming__*.json 在 predictions_ablate_arm5_* 目录，剩=arm1 85 全 django 同 repo 锁串行化尾部，合计 2915/3000）。arm1(20 medium) 持续产出，末题 django-14765 20:21:23 落盘（patch 728B wall 50.9s，~1-2 题/min 尾部速率，adaptive 已 ramp 到 13）。较上轮 arm1 +3(412→415)。429 无新增（960/1009/522/800/918/161 未变，mtime 全未动=历史+间歇非活跃限流）。ERROR=0(status:error=0、_returncode!=0=0、_timeout=0)。quota-blocked arm1=7(累计，报告阶段单列)。predict×1(3820843 ppid=1 CPU0% RSS40MB)+gw_proxy×6 存活无失控。inbox 顶部仍 RUN366(posttrain/.17)非本线新令；RUN369 留待报告阶段。下一步等 arm1(~85) 收口→eval_doubao_6x500+gen_report_6way+archive_traces_by_runtag（报告须标「分段并发」+ 单列 quota-blocked + timeout-budget 列）。WAITING:1（arm1 长跑异步，30min 轮询省 token）。 -->
<!-- ✅ 2026-12-12 20:15 wake1730：例行巡检(无新令)。方案A 已落地(09:25)，任务书顶部令继续重复下发无需重复执行。done arm0/1/2/3/4/5=500/411/500/500/500/500（arm2/3=zhulong-policy__*、arm4=cline-patched__*、arm5=qiming__*，剩=arm1 89 全 django 同 repo 锁串行化尾部，合计 2911/3000）。arm1(20 medium) 持续产出，末题 django-14631 20:14:49 落盘（~1 题/min 尾部速率）。较上轮 arm1 +3(408→411)。429 无新增（960/1009/522/800/918/161 未变）。ERROR=0(status:error=0)。predict×1(3820843 ppid=1 CPU0% RSS40MB)+gw_proxy×6 存活无失控。inbox 顶部仍 RUN366(posttrain/.17)非本线新令；RUN369 留待报告阶段。下一步等 arm1(~89) 收口→eval_doubao_6x500+gen_report_6way+archive_traces_by_runtag（报告须标「分段并发」+ 单列 quota-blocked + timeout-budget 列）。WAITING:1（arm1 长跑异步，30min 轮询省 token）。 -->
<!-- ✅ 2026-12-12 20:10 wake1729：例行巡检(无新令)。方案A 已落地(09:25)，任务书顶部令继续重复下发无需重复执行。done arm0/1/2/3/4/5=500/408/500/500/500/500（arm2/3=zhulong-policy__*、arm4=cline-patched__*、arm5=qiming__*，剩=arm1 92 全 django 同 repo 锁串行化尾部，合计 2908/3000）。arm1(20 medium) 当前 django-14580(cline 活跃 ~36s，11%CPU RSS198MB 正常)，1 活跃 cline 子进程。较上轮 arm1 +2(406→408)：末题 django-14559 20:08 落盘（~1 题/min 尾部速率）。429 无新增（960/1009/522/800/918/161 未变）。ERROR=0(status:error=0)。predict×1(3820843 ppid=1 CPU0% RSS40MB)+gw_proxy×6 存活无失控。inbox 顶部仍 RUN366(posttrain/.17)非本线新令；RUN369 留待报告阶段。下一步等 arm1(~92) 收口→eval_doubao_6x500+gen_report_6way+archive_traces_by_runtag（报告须标「分段并发」+ 单列 quota-blocked + timeout-budget 列）。WAITING:1（arm1 长跑异步，30min 轮询省 token）。 -->
<!-- ✅ 2026-12-12 20:06 wake1728：例行巡检(无新令)。方案A 已落地(09:25)，任务书顶部令继续重复下发无需重复执行。done(zhulong__*.json 任务口径) arm0/1/2/3/4/5=500/406/500/500/500/500（arm2/3=zhulong-policy__*、arm4=cline-patched__*、arm5=qiming__*），剩=arm1 94 全 django 同 repo 锁串行化尾部，合计 2906/3000。arm1(20 medium) 当前 django-14539(cline 活跃 ~8s，43%CPU RSS253MB 正常)，1 活跃 cline 子进程。较上轮 arm1 +4(402→406)：末题 django-14534 20:05:36 落盘（~1 题/min 尾部速率）。429 无新增（960/1009/522/800/918/161 未变）。ERROR=0(status:error=0)。predict×1(3820843 ppid=1 etime~10h40m CPU0% RSS40MB)+gw_proxy×6 存活无失控。inbox 顶部仍 RUN366(posttrain/.17)非本线新令；RUN369 留待报告阶段。下一步等 arm1(~94) 收口→eval_doubao_6x500+gen_report_6way+archive_traces_by_runtag（报告须标「分段并发」+ 单列 quota-blocked + timeout-budget 列）。WAITING:1（arm1 长跑异步，30min 轮询省 token）。 -->
<!-- 📦 wake1726/wake1727 例行巡检心跳原文（done 399/402，无新令，方案A 落地后确认健康）→ daily-memories-harness/2026-12-12.md -->
<!-- ✅ 2026-12-12 19:47 wake1725：例行巡检(无新令)。方案A 已落地。done arm0/1/2/3/4/5=500/399/500/500/500/500（剩=arm1 101 django 尾部）。arm1(20 medium) 当前 django-14373(cline ~19min 正常)。arm1 持平 399（末题 14351 19:25 落盘）。429 无新增（960/1009/522/800/918/161）。ERROR=0。predict×1(3820843)+gw_proxy×6 存活。WAITING:1。 -->
<!-- ✅ 2026-12-12 19:39 wake1724：例行巡检(无新令)。任务书顶部「扩并发用户令·方案A」继续重复下发，**再次核实无需重复执行**（09:25 已落地，PID 未变）。arm0 已收口 500/500（predict 3816274 干净退出）；仅剩 arm1 predict PID 3820843（workers=20 medium）存活。
     done(zhulong__*.json 任务口径) arm0/1=500/399，arm2/3=500(zhulong-policy__*)、arm4=500(cline-patched__*)、arm5=500(qiming__*)，剩=arm1 101 全 django 同 repo 锁串行化尾部。合计 2899/3000。
     arm1(20 medium) 当前 django-14373(cline 活跃 ~11min) 1 活跃 cline 子进程(2.6%CPU RSS210MB 正常)。较上轮 arm1 持平 399（最新 19:25:27 落 django-14351）。
     proxy 429 累计 960/1009/522/800/918/161 未变（无新增 429；arm1 log mtime=02:36 尾行为 ConnectionResetError 非 429）。ERROR=0(status:error=0、_returncode!=0=0、_timeout=0)。quota_blocked arm1=15(14 已产出+1 无 patch=psf__requests-6028 报告阶段单列)。predict×1(3820843 ppid=1 CPU0% RSS40MB)+gw_proxy×6 存活无失控。inbox 顶部仍 RUN366(posttrain/.17)非本线新令；RUN369 留待报告阶段。下一步等 arm1(~101) 收口→eval_doubao_6x500+gen_report_6way+archive_traces_by_runtag（报告须标「分段并发」+ 单列 quota-blocked + timeout-budget 列）。ETA arm1≈6-8h（~2-3 题/min 尾部 + medium 长题）。WAITING:1（arm1 长跑异步，30min 轮询省 token）。 -->
<!-- ✅ 2026-12-12 19:34 wake1723：例行巡检(无新令)。任务书顶部「扩并发用户令·方案A」继续重复下发，**再次核实无需重复执行**（09:25 已落地）。⚡ **arm0 已收口 500/500**，predict PID 3816274 已干净退出（末题 django-9296 19:32:22 落盘）；仅剩 arm1 predict PID 3820843（workers=20 medium）存活。
     done(zhulong__*.json 任务口径) arm0/1 = 500/399，arm2/3=500(zhulong-policy__*)、arm4=500(cline-patched__*)、arm5=500(qiming__*，predictions_ablate_arm5_* 目录)，剩 = arm0 0 + arm1 101（逐 ID 比对全部 django 同 repo 锁串行化尾部）。合计 2899/3000。
     arm1(20 medium) 当前 django-14373(cline 活跃 ~8min) 1 个活跃 cline 子进程(3%CPU 正常)。arm0 较上轮 +3(497→500)收口、arm1 持平 399。
     proxy 429 累计 960/1009/522/800/918/161 未变（无新增 429 行；mtime 全未动：arm0=19:02 ConnectionResetError 非 429）。ERROR=0(status:error=0、_returncode!=0=0、_timeout=0)。quota_blocked arm0=11(全已产出 patch)、arm1=15(14 已产出 + 1 无 patch=psf__requests-6028，报告阶段单列；较上轮 +1=django-14349 已产出 patch)。predict×1(3820843 ppid=1 CPU0% RSS40MB)+gw_proxy×6 存活无失控。inbox 顶部仍为 RUN366(posttrain/.17)非本线新令；RUN369 留待报告阶段。下一步等 arm1(~101) 收口→eval_doubao_6x500+gen_report_6way+archive_traces_by_runtag（报告须标「分段并发」+ 单列 quota-blocked + timeout-budget 列）。
<!-- 📦 wake1712~wake1722 例行巡检心跳原文（方案A 落地后逐轮确认健康，done arm0/1 489→500 / 392→399，无新令，无新增 429，arm0 已收口）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1711 例行巡检心跳原文（done 488/391，方案A 落地后确认健康，无新令）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1700~1710 例行巡检心跳原文（方案A 落地后逐轮确认健康，done arm0/1 473→488 / 389→391，无新令）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1697 例行巡检心跳原文（done 462/386，方案A 落地后确认健康，无新令，arm0/1 均 django 尾部串行持续产出）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1699 例行巡检心跳原文（done 470/389，方案A 落地后确认健康，无新令）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1698 例行巡检心跳原文（done 467/387，方案A 落地后确认健康，无新令）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1696 例行巡检心跳原文（done 459/386，方案A 落地后确认健康，无新令，arm0/1 均 django 尾部串行持续产出）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1695 例行巡检心跳原文（done 458/382，方案A 落地后确认健康，无新令，arm0/1 均 django 尾部串行持续产出）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1694 例行巡检心跳原文（done 456/382，方案A 落地后确认健康，无新令）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1684~1693 例行巡检心跳原文（方案A 落地后逐轮确认健康，done arm0/1 448→456 / 379→382，无新令，arm1 16:02 一次 429 已自愈，无新增 proxy 429 spike）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1677~1683 例行巡检心跳原文（方案A 落地后逐轮确认健康，done 441→443/372→374，无新令，无新增 429）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1624~1676 例行巡检心跳原文（方案A 落地后逐轮确认健康，done 412→442/341→372，无新令，无新增 429）→ daily-memories-harness/2026-12-12.md -->
<!-- 🔴 2026-12-12 10:03 wake1623：方案A 已全部落地，例行巡检 + 🔴 arm1 新 429（09:55 真实限流，adaptive 已自愈，不回滚）。
     done arm0/1/2/3/4/5 = 389/312/500/500/500/500（合计 2701/3000）。arm2/3/4/5 已收口。arm0=workers14 无 429（0 adaptive/0 quota-blocked，wall 37~1437s 正常）。
     🔴 arm1（workers20）09:55:33 撞真实 429/quota → boost_arm1.log 现 [adaptive] 429 -> concurrency 20->10->5，2 题 quota-blocked（wall=1800.7/1801.1s，patch 26860B/493B 已产出但标 blocked；L377-381 会 rerun ≤2 次）。降并发后 09:56~09:58 连续 3 题 patch-produced(70-97s) ⇒ 已恢复。
     ⚠️ 口径修正：这 429 走 cline 子进程输出含「429/quota/forbidden」字样（run_verified_full.py L306-307 blocked/rate_limited 判定），非 gw_proxy 日志；/tmp/gw_proxy_arm1.log mtime=02:36 无新增 ⇒ 判 429 真源应看 boost log 的 [adaptive]+quota-blocked，proxy 日志只作辅助。
     ⚠️ 决定：不回滚 —— adaptive 已把 arm1 降到 5（低于原 8），重启回 8 反而更高更易再撞；属任务书 §六预言风险（名义并发 48→69）成真但被自适应吸收。predict×2(arm0/1 PID 3816274/3820843 ppid=1) + gw_proxy×6 存活。 -->
<!-- ⚡ 2026-12-12 09:25 扩并发完成（方案 A · 用户已批准）：
     arm1→workers 20（resume 307，pending 193）· arm0→workers 14（resume 385，pending 115）· arm5→3 shard（resume 486，pending 14）。
     新 PID（全 ppid=1）：arm5 shard0/1/2=3816074/3816075/3816076，arm0=3816274，arm1=3820843。
     🔴 429 真相（不许隐瞒）：六臂 gw_proxy 累计 429 = arm0-5=960/1009/522/800/918/161，**非 0**。
        但 arm0/arm1 proxy 日志 mtime = 12-11 20:26 / 12-12 02:36（已静默 13h/7h）；arm5 间歇（末次 09:05，~1次/15min 且 retry 后 PATCH 照出）。
        ⇒ 判「历史+间歇」非「活跃限流」，放行（重启后总并发 40 < 原 6 臂 48 已验证容量）。观察窗内 0 新增 429，若 spike 按任务书 §五回滚。
     ⚠️ arm5 原进程已死（09:05 停于 486/500，无 traceback）⇒ 3 shard 重启顺带修复；剩余 14 题**全是 sympy/sympy 同一 repo**，
        故每 shard 设独立 QIMING_WORKDIRS（..._shard{0,1,2}/workdirs）防撞 git checkout（任务书约束4 同源），3 个 sympy 工作副本隔离，已实测 3 题并行无冲突。 -->
<!-- ✅ ops RUN_ID 367（429 真伪复核）已答：查 /tmp/gw_proxy_arm{0..5}.log（唯一真源），累计非 0 但为历史+间歇，见上条。RUN_ID 369（timeout-budget）尚未做，留待报告阶段。 -->
<!-- HEALTH: 2026-12-12 09:35 观察窗验证通过（方案A 健康，无需回滚）。done arm0/1/5=388/307/499（arm2/3/4 已收口 501/501/500）。arm0 pending=115(django,workers14)、arm1 pending=193(django175+sympy18,workers20,仍最慢)、arm5 剩 1 题(shard2 已收口退出)。429 无 spike：proxy 960/1009/161 未变，arm5 仅 1 次间歇 429(09:33 sympy-24443) retry 后 PATCH 照出。墙钟正常(qiming 40-205s/arm0 95-418s)。 -->
<!-- ✅ 2026-12-12 09:41 wake1621：arm5(qiming) 500/500 收口完成（shard0 09:34:52 + shard1 09:36:31 各 merged 167，shard2 已早退 merged 166 = 500，500 个 qiming__*.json + predictions_qiming.json 聚合）。arm5 扩并发 3-shard 方案 A 全流程验证成功。剩余 arm0=388(workers14, django 112) / arm1=307(workers20, 最慢 medium)。429 仍无 spike（960/1009/522/800/918/161 全未变）。 -->
<!-- 🔴 2026-12-12 09:55 wake1622：发现 arm4 实为 **499/500（缺 django__django-15732）**，并非「已收口 500」——前几轮计数把 merged `predictions_cline-patched.json` 也当任务文件计入了。已按原 launch 配置 relaunch arm4（harness=cline-patched workers=8 port=9104 think=medium），checkpoint resume 确认 499 SKIP + 1 pending(django=1)。**09:55:01 补题完成，merged 500/500**，arm4 现已真正收口（逐 ID 比对 missing=[]）。429 六臂累计 960/1009/522/800/918/161 未变，无 spike。arm0=388(workers14)/arm1=307(workers20) 仍在跑。 -->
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
PHASE:        Phase 8 · 10臂→6臂 重启评测（run_tag=1211_doubao6x500 · 2026-12-11 用户令）
       已完成:       停 10×500 · 新增 6x500 脚本 · run_tag 加日期前缀 · canary 复验 PASS · 放 6×500 全量 · 12-10/12-11 已交付令归档 · 扩并发(方案A)arm1=20/arm0=14/arm5=3shard · arm5 收口 500/500 · arm4 补题完成(缺 django-15732 已收口 500/500) · arm0 收口 500/500
                            当前动作:    wake1739 21:02: 例行巡检。方案A 已落地（09:25），任务书顶部令继续重复下发，已再次核实无需重复执行。done arm0/1/2/3/4/5=500/422/500/500/500/500（arm2/3=zhulong-policy__*、arm4=cline-patched__*、arm5=qiming__*.json 在 predictions_ablate_arm5_* 目录，剩 = arm1 78，全 django 同 repo 锁串行化尾部，合计 2922/3000）。429 无新增（960/1009/522/800/918/161 未变）。arm1(20 medium) adaptive 已 clean ramp 到 14，当前 django-15503 长题进行中（~23min 未超时），无新增 quota/429。ERROR=0。WAITING:1（arm1 长跑异步）。
                           下一步:      等 arm1(~78) 收口 → eval_doubao_6x500.sh + gen_report_6way + archive_traces_by_runtag.py 打包 trace。报告须标「分段并发」(arm0/1/5 后半段 14/20/3shard vs 前半段 8/8/1shard) + 用逐 ID 比对复核 6 臂 done 数 + 单列 arm0/arm1 的 429/quota-blocked 题 + timeout-budget 列(RUN369)。
             阻塞:         无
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

## trace 核验（6 臂 · 1211_doubao6x500）· 用户令 22:35 —— 已交付

- **policy（6/6 OK，trace+audit 双证据，可证伪反向对照）**：arm2/3（应开）trace 只有 `run_approved_command`（全扫 424/520）、裸 shell 全 0，audit `plugin.ready` 343/351 + `run_approved_command` deny 337/405；arm0/1/4/5（应关）trace 用原生工具（run_commands/run_command/run_shell_command，rac=0）、audit=0。审计按 workdir `ablate_<arm>_1211_doubao6x500` 归臂，已排除 Dec5–10 残留。
- **thinking（参数接线正确，观测效应弱）**：进程 `--thinking` 逐臂正确（0/2=low，1/3/4=medium）；`/tmp/gw_proxy_debug.log` 请求体含 `reasoning_effort` low=21363/medium=34325 且 rewrite 后保留送上游 ⇒ 配置真生效，非上次 policy 静默失效。**但** reasoning 字符中位数无清晰分层（arm0 low=555 vs arm1 medium=514 几乎相同；arm2=247 vs arm3=358），故只判「参数层面生效」，不声称「low/medium 带来明显推理差异」。
- **arm5(qiming) thinking = BLOCKED(未记录)**：transcript/meta 只记 reasoning 内容(reasoningTokens=810)，未记 level。
- **盲区**：①thinking 行为效应被题难度/轮次/spawn_agent 混淆，需同题双档对照才可干净验证；②reasoning_effort 无法从共享 debug log 精确逐臂归因（无端口标识），靠进程命令行间接闭合；③每臂仅抽样 3 最新 case。
- 报告：`reports/report_harness_trace_verify_6arm_zh.html`（四问：怎么核/是否扎实/结果/严谨性自评与盲区）。机器证据 `/tmp/opencode/trace_verify_6arm_result.json`。

> 📦 wake1606~wake1611 / wake1596~wake1598 心跳原文（9 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1606~1611 / wake1596~1598」节

> 📦 wake1615/1617/1618/1616/1614/1613/1612 心跳原文（7 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1612~1618」节

## ETA · 6×500 predict（2026-12-11 22:32 采 · 用户令 22:15）

- **采样窗口**：300s（22:27:11→22:32:11，实测两时点计数）。**全程锚点** = predict 进程 `etimes` 最大值 = **16161s（≈269.4 min，启动至今）**。

| arm | 配置 | done/500 | 剩余 | 窗口 delta/5min | 窗口速率/min | 窗口ETA(min/墙钟) | 全程速率/min | 全程ETA(min/墙钟) |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| 0 | zhulong none low | 157 | 343 | +1 | 0.20 | 1715 / 12-12 03:07 | 0.583 | 588 / 12-12 08:21 |
| **1** | **zhulong none medium** | **98** | **402** | +1 | 0.20 | **2010 / 12-13 08:02** | **0.364** | **1105 / 12-12 16:57** |
| 2 | zhulong policy low | 323 | 177 | +3 | 0.60 | 295 / 12-12 03:27 | 1.199 | 148 / 12-12 01:00 |
| 3 | zhulong policy medium | 335 | 165 | +3 | 0.60 | 275 / 12-12 03:07 | 1.244 | 133 / 12-12 00:45 |
| 4 | cline medium | 333 | 167 | +1 | 0.20 | 835 / 12-12 12:27 | 1.236 | 135 / 12-12 00:47 |
| 5 | qiming | 107 | 393 | +2 | 0.40 | 983 / 12-12 14:55 | 0.397 | 990 / 12-12 14:56 |

- **总收口 ETA = 最慢臂 arm1**（zhulong none medium，含 spawn_agent，长会话）：**全程均速法 ≈ 1105 min（≈18.4h，12-12 16:57 前后）；窗口法（保守）≈ 2010 min（≈33.5h，12-13 08:02 前后）**。次慢 = arm5(qiming) ≈16.5h、arm0 ≈9.8h。arm2/3/4 均 ~2.2–2.5h 内收口。
- **arm1 减速确认（两法都报、取保守）**：全程 0.364/min → 近 30min（21:50=91→22:21=97）0.194/min → 窗口 0.20/min。当前 arm1 有 2 个 worker 已跑 ~24min（pytest-6202 / sympy-13615，逼近 30min timeout），预计 ~6min 内释放，随后会有一小波回补；但整体 medium thinking 慢是特性非 bug（MEMORY 多轮均标注）。
- **收口后 eval + 报告 + 归档**：eval = **容器判题**（docker `python3 -m swebench.harness.run_evaluation --max_workers 8`）。历史单臂 100 题 ≈10min（10×100 eval JSON 时间戳 01:44→02:23 四臂递增 ≈10min/臂）⇒ 500 题单臂 ≈50min，6 臂 ≈3–5h。报告 gen_report ≈分钟级；trace 归档 tar ≈10–30min。
- **假设/风险**：① 并发 workers=8（arm5 qiming=3）；② 429=0、ERROR=0、额度未撞；③ 任务难度是否后置未核（若 ID 列表后段更难，收口会慢于外推）；④ 上表 ETA **不含 eval**；⑤ `.29` 与 pretrain 16 卡共机，重 I/O 可能拖慢 harness 吞吐（未量化）。窗口法单 5min 样本噪声大，已与全程法并列并取保守值。
- **证据**：采样计数 `/tmp/eta_self_t0.txt`（22:27）/`/tmp/eta_self_t1.txt`（22:32）、`pgrep -f run_verified_full.py` etimes=16161s、predictions 目录 `predictions_ablate_{0..4,arm5}_1211_doubao6x500`。

## wake1479 22:33 · 用户令(22:15) 报 ETA —— 已交付

- **执行**：实测 300s 采样（22:27:11→22:32:11）+ 全程 etimes 锚点（16161s）双法外推，结论写入 MEMORY 顶部「## ETA」节 + 任务书回填一行 + outbox 追加一行。只读，未打断 predict。
- **总收口 = arm1（zhulong none medium）**：全程法 ≈18.4h（12-12 16:57）、窗口法保守 ≈33.5h（12-13 08:02）。次慢 arm5(qiming) ≈16.5h。arm2/3/4 ≈2.5h 内收口。
- **巡检（合并执行）**：6×500 predict 健康：done arm0-5=157/98/323/335/333/107（1353/3000）、ERROR=0、429=0。qiming arm5 存活（run_qiming_predict 145970 + bun FileField 子进程）。gw_proxy 9100-9105 UP。arm1 慢为 medium+spawn_agent 长会话特性，非 bug（2 个 worker 已 ~24min，逼近 30min timeout，~6min 内释放）。
- 无待办。WAITING:1（predict 运行中）。

## wake1482 23:2x · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 365（trace 核验令，wake1480 已交付 DONE，outbox 有 `DONE 365`）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **176/115/357/360/354/129**（合计 **1491/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1）+ 6 gw_proxy 存活。arm1（无 policy zhulong medium，含 spawn_agent）与 arm5（qiming）仍最慢（115/129），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1481 23:1x · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 365（trace 核验令，wake1480 已交付 DONE，outbox 有结论行 + `DONE 365 | 22:46:30`）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch 后 HEAD==origin/main（`cc364c9730` data heartbeat，0 ahead/0 behind，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **175/110/356/358/353/126**（合计 **1478/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0（`grep -rl '"429"'`=0）。predict×6 + run_single 多进程 + run_qiming_predict 存活，gw_proxy UP。arm1（无 policy zhulong medium，含 spawn_agent）与 arm5（qiming）仍最慢（110/126），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

> 📦 wake1478 ~ wake1471 心跳原文（8 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1471~1478」节
> 📦 wake1470 ~ wake1461 心跳原文（10 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1461~1470」节
> 📦 wake1460 ~ wake1451 心跳原文（10 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1451~1460」节

> 📦 wake1441 ~ wake1434 心跳原文（8 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1434~1441」节

> 📦 wake1433 ~ wake1419 心跳原文（空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1419~1433」节

## wake1418 18:0x · 用户令（2026-12-11 最新）· run_tag 以后必须带日期（如 1211_doubao6x500）—— 已执行并重启

- **用户令**：「告诉 harness，以后 run_tag 带上日期，比如 1211_doubao6x500」+「所有派生命名（predictions 目录 / trace 目录 / 归档 tar / 报告文件名 / eval JSON / config hash manifest）都要带日期前缀」。
- **执行**：① 5 个 6x500 脚本 `RUN_TAG` 全改 `doubao6x500`→`1211_doubao6x500`（launch/canary/eval_doubao_6x500.sh + policy_config_hash_6x500.py + gen_report_6way_doubao_pro_500.py；gen_report 的 OUT_HTML/OUT_JSON 也加日期 `report_harness_6way_doubao_pro_500_1211_doubao6x500_zh.html` / `ablation_6way_..._1211_doubao6x500_summary.json`）。② `git rm` 旧 `reports/config_hash_doubao6x500.json`（已 track），commit+push = `983e6cd38c`（harness 前缀）。③ 旧 doubao6x500 predictions 移 `swebench_verified_full/archive_doubao6x500_no_date/`（只读归档，不删）。④ canary 6 臂每臂 1 题复验（policy 未变，仅 run_tag 变）→ arm2/3 audit 有 plugin.ready + run_approved_command deny、arm4 无 audit，判据满足。
- **⚠️ 事件**：旧 doubao6x500 predict 在 17:38 因 loop `timeout -k 15` 强杀 opencode（rc=143）而连带停止（gw_proxy 也停）。本轮重启改用 `setsid bash -lc` 全脱离包装，predict 已脱离 loop 的 timeout 进程组。
- **6×500 全量已起（1211_doubao6x500）**：gw_proxy 9100-9105×6 UP；arm0-4 workers=8 + arm5 qiming=3；qiming trace 落 `qiming_arm5_sessions_1211_doubao6x500`；config hash manifest 落 `reports/config_hash_1211_doubao6x500.json`。
- 下一步：巡检进度 → predict 收口后 eval_doubao_6x500.sh + gen_report_6way + archive。WAITING:1（predict 运行中）。

## wake1417 17:3x · 用户令（2026-12-11）· 修改设定 10臂→6臂 重启评测 —— 已执行并放全量

- **用户令**：「今天如此，修改设定 10臂->6臂，重启评测」+ 6 臂新配置表。臂数 10→6：去掉 compaction 维度（basic/agentic，核验已证本数据集 0 触发无观测效应）；zhulong 从 policy×compaction×thinking=8 缩为 policy×thinking=4。
- **新 6 臂**：arm0=zhulong/none/low · arm1=zhulong/none/medium · arm2=zhulong/policy/low · arm3=zhulong/policy/medium · arm4=cline-patched/none/medium · arm5=qiming。题集不变（Verified 500，`verified_500_ids.txt`）；模型不变 doubao-seed-2.0-pro-cloud。
- **执行顺序**：① `launch_doubao_10x500.sh stop` 停 10×500（终值 arm0-9=164/158/179/154/357/312/334/325/310/96 ≈ 2389/5000，只读归档，🚫 不删）。② 新增 6 臂脚本：`launch/canary/eval_doubao_6x500.sh` + `gen_report_6way_doubao_pro_500.py` + `policy_config_hash_6x500.py`；`archive_traces_by_runtag.py` 改 glob 自动发现 arm（`cline_data_ablate_*_<tag>` / `qiming_*_sessions_<tag>`，兼容 10 臂/6 臂）。③ commit+push = `1e1bee33a6`（harness 前缀，HEAD==origin/main）。④ canary 6 臂每臂 