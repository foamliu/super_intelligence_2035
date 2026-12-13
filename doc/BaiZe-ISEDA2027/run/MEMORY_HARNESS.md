# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-13 10:05 wake1850：例行巡检(无新令；方案A 早已落地无需重做)。eval 健康推进——arm0 已收口(resolved=290/500=58.0%, failed=210, infra=0)。arm1(zhulong none medium) eval 运行中：已判 230/500(report.json 计数，较 wake1849 的 152 前进 78，速率~13/min，当前 django 段)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_1 django 实例)。run_evaluation(3427891 ppid=3427888, rss~309MB/cpu3.7% 健康, etime 17:34)。predict 进程全退(3000/3000 收口)。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值，mtime 12-11/12-12)。CPU/内存：eval 侧 docker 低占用无失控；高 CPU/RSS 全 pretrain 非本线。git behind/ahead=0/0。ERROR=0。下一步：eval 继续 arm1→2→3→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 09:55 wake1849：例行巡检(无新令；方案A 早已落地无需重做)。arm0 eval 已收口(resolved=290/500=58.0%, infra=0)。arm1(zhulong none medium) eval 运行中(09:48:33 起，8 workers，django 段)：已判 152/500 实例(logs/evaluation/...ablate_1...report.json 计数)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_1 django 实例)。run_evaluation(3427891 ppid=3427888, rss~283MB/cpu3.6% 健康)。predict 进程全退(3000/3000 收口)。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：eval 侧 docker 低占用(单容器 0-64%CPU/≤148MiB)无失控；高 CPU/RSS 全 pretrain(torchrun 树 33559xx)非本线。git behind/ahead=0/0。ERROR=0。下一步：eval 继续 arm1→2→3→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 09:50 wake1848：例行巡检(无新令；方案A 早已落地无需重做)。里程碑——arm0 eval 已收口：resolved=290 failed=210 infra=0 rc=0（Pass@1=58.0%）。arm1(zhulong none medium) eval 已起跑(09:48:33，8 workers，当前判 astropy 段)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_1 astropy 实例)。run_evaluation 进程(3427888 ppid=2850661, rss~201MB/cpu8.6% 健康, etime~37s)。predict 进程全退(3000/3000 收口)。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：eval 侧 docker 低占用无失控；高 CPU/RSS 全 pretrain 非本线。git behind/ahead=0/0。ERROR=0。下一步：eval 继续 arm1→2→3→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 09:15 wake1847：例行巡检(无新令；方案A 早已落地无需重做)。eval 健康推进——arm0(zhulong none low) 容器判题 8 workers 并行，已判 359/500 实例(run_instance.log 计数，较 wake1846 的 287 前进 72，速率~11/min)，已推进到 pytest/scikit-learn 段。docker ps 8 个 sweb.eval.* 容器活跃(当前 pytest-8399/7982/7571/7521/7490/7432 + scikit-learn-10844/10297)。run_evaluation(2850776, max_workers=8, timeout=1800, etime~33min, rss~283MB/cpu2.9%)。predict 进程全退(3000/3000 收口)。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：eval 侧 run_evaluation rss~283MB/cpu2.9% 健康，docker 低占用无失控；高 CPU/RSS 全 pretrain 非本线。git behind/ahead=0/0。ERROR=0。下一步：eval 6 臂顺序判题(arm0 预计~09:30 收口，后 arm1→2→3→4→5)，全部完成后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 09:08 wake1846：例行巡检(无新令；方案A 早已落地无需重做)。eval 健康推进——arm0(zhulong none low) 容器判题 8 workers 并行，已判 287/500 实例(zhulong-doubao-seed-2.0-pro-cloud 目录 287，较 wake1845 的 259 前进 28，已推进到 matplotlib 段末，速率~11/min)。docker ps 8 个 sweb.eval.* 容器活跃(当前 matplotlib-24627/26208/26113/26291/26342/26466 + seaborn-3069/3187)。run_evaluation(2850776, max_workers=8, timeout=1800, etime~25min)。predict 进程全退(3000/3000 收口)。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：eval 侧 run_evaluation rss~277MB/cpu3% 健康，docker pytest/testbed 低占用无失控；高 CPU/RSS 全 pretrain 非本线。git behind/ahead=0/0。ERROR=0。下一步：eval 6 臂顺序判题(arm0 预计~09:27 收口，后 arm1→2→3→4→5)，全部完成后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 09:05 wake1844：例行巡检(无新令；方案A 早已落地无需重做)。eval 健康推进——arm0(zhulong none low) 容器判题 8 workers 并行中，docker ps 8 个 sweb.eval.django__* 容器活跃(已推进到 django-13297，较 wake1843 django-10097 明显前进)，run_evaluation(2850776, max_workers=8, timeout=1800, etime ~23min) 跑 500 题。predict 进程全退(3000/3000 收口)。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：eval 侧 run_evaluation rss=296MB/cpu3.8% 健康，docker 低占用无失控；高 CPU/RSS 全 pretrain(3355903 torchrun worker 树)非本线。git behind/ahead=0/0。ERROR=0。下一步：eval 3-5h 异步，等 arm0→1→2→3→4→5 依次判题完 → gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 08:48 wake1843：例行巡检(无新令)。eval 健康推进中——arm0(zhulong none low) 容器判题 8 workers 并行，docker ps 见 8 个 sweb.eval.django__* 容器活跃(django-10097 已 2min，其余刚起)，run_evaluation(2850776, max_workers=8, timeout=1800) 正在跑 500 题。predict 进程全退(3000/3000 已收口)。429 无新增：proxy 960/1009/522/800/918/161 未变(mtime 全 12-11/12-12 历史值)。CPU/内存：eval 侧 docker 低占用无失控；高 CPU/RSS 全 pretrain 非本线。git behind/ahead=0/0。ERROR=0。下一步：eval 3-5h 异步，等 arm0→1→2→3→4→5 依次判题完 → gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- 🔴 2026-12-13 08:45 wake1842：里程碑——6 臂 predict 全部收口(3000/3000) + 启动 eval 被 preflight 拦下(arm2/3 astropy-12907 缺 policy audit) + 已定位并重跑。
     done arm0/1/2/3/4/5 = 500/500/500/500/500/500（arm1 最后 3 题 django 已收口，进程 3820843 已退出）。predict 进程已全退(predict×0)。
     启动 eval_doubao_6x500.sh → preflight ABORT：arm2/arm3 plugin.ready=499 < case_count=500（各缺 1 题 policy audit）。
     定位：缺题 = astropy__astropy-12907（两臂同缺），是 12-11 17:56 新鲜 run 首题（冷启动），有合法 patch（arm2 wall112.9s / arm3 wall94.6s，_returncode=0，非 quota/timeout）但无 trace 目录也无 /tmp/zhulong_policy_* 审计。
     修复：原 pred 归档至 swebench_verified_full/archive_astropy12907_missing_policy_20261213/；relaunch arm2(workers=2,think=low,9102,PID=2644034) + arm3(workers=2,think=medium,9103,PID=2644035)，checkpoint resume pending=1（仅 astropy-12907）。
     429 无新增（proxy 960/1009/522/800/918/161 未变）。CPU/内存低占用无失控。git behind/ahead=0/0。ERROR=0。
     rerun 已收口（~70s，patch 2347B/2223B，新 audit /tmp/zhulong_policy_2644588/2644482 含 plugin.ready），preflight 复跑 ALL PASS（arm2 deny=432 / arm3 deny=542，run_commands_allow=0）。
     ✅ eval_doubao_6x500.sh 已重启（PID=2850661，08:42 preflight PASS + config hash 核验 + arm0 eval 起跑 500 题 workers=8）。eval 3-5h 异步。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 08:22 wake1841：例行巡检(无新令；方案A 已落地无需重做)。done arm0/1/2/3/4/5=500/497/500/500/500/500（剩=arm1 3 全 django：17087 在跑 + 7530/9296 待跑，同 repo 锁尾串行，合计 2997/3000，较 wake1840 +0）。arm1(20 medium) 进程 3820843 ppid=1 存活(etime 23.0h)；当前 django-17087(run_single 3804326 + bun 3804330 活跃，medium，etime ~26min 逼近 1800s 超时，bun 2.1%CPU/219MB)。boost_arm1.log 末条 07:56:32 patch-produced(wall=144.2s)。429 无新增：proxy 960/1009/522/800/918/161 未变(mtime 全 12-11/12-12 历史值)。CPU/内存：predict×1(3820843)+run_single(3804326)+bun(2.1%CPU/219MB)+gw_proxy×6 低占用无失控；高 CPU/RSS 全 pretrain 非本线。git behind/ahead=0/0。ERROR=0。下一步等 arm1(3 django) 收口→eval_doubao_6x500+gen_report_6way+archive。WAITING:1（arm1 长跑异步）。 -->
<!-- ✅ 2026-12-13 08:18 wake1840：例行巡检(无新令；方案A 已落地无需重做)。done arm0/1/2/3/4/5=500/497/500/500/500/500（剩=arm1 3 全 django：17087 在跑 + 7530/9296 待跑，同 repo 锁尾串行，合计 2997/3000，较 wake1839 +0）。arm1(20 medium) 进程 3820843 ppid=1 存活(etime 22.9h)；当前 django-17087(run_single 3804326 + bun 3804330 活跃，medium，etime ~22min 未超 1800s，bun 2.1%CPU/217MB)。boost_arm1.log 末条 07:56:32 patch-produced(wall=144.2s)。429 无新增：proxy 960/1009/522/800/918/161 未变(mtime 全 12-11/12-12 历史值)。CPU/内存：predict×1(3820843)+run_single(3804326)+bun(2.1%CPU/217MB)+gw_proxy×6 低占用无失控；高 CPU/RSS 全 pretrain 非本线。git behind/ahead=0/0。ERROR=0。下一步等 arm1(3 django) 收口→eval_doubao_6x500+gen_report_6way+archive。WAITING:1（arm1 长跑异步）。 -->
<!-- ✅ 2026-12-13 08:08 wake1839：例行巡检(无新令；方案A 已落地无需重做)。done arm0/1/2/3/4/5=500/497/500/500/500/500（剩=arm1 3 全 django：17087 在跑 + 7530/9296 待跑，同 repo 锁尾串行，合计 2997/3000，较 wake1838 +0）。arm1(20 medium) 进程 3820843 ppid=1 存活(etime 22.7h)；当前 django-17087(run_single 3804326 + bun 3804330 活跃，medium，etime ~13min 未超 1800s，bun 2.4%CPU/211MB)。boost_arm1.log 末条 07:56:32 patch-produced(wall=144.2s)。429 无新增：proxy 960/1009/522/800/918/161 未变(mtime 全 12-11/12-12 历史值)。CPU/内存：predict×1(3820843)+run_single(3804326)+bun(2.4%CPU/211MB)+gw_proxy×6 低占用无失控；高 CPU/RSS 全 pretrain 非本线。git behind/ahead=0/0。ERROR=0。下一步等 arm1(3 django) 收口→eval_doubao_6x500+gen_report_6way+archive。WAITING:1（arm1 长跑异步）。 -->
<!-- ✅ 2026-12-13 07:59 wake1838：例行巡检(无新令；方案A 已落地无需重做)。done arm0/1/2/3/4/5=500/497/500/500/500/500（剩=arm1 3 全 django：17087 在跑 + 7530/9296 待跑，同 repo 锁尾串行，合计 2997/3000，较 wake1837 +4）。arm1(20 medium) 进程 3820843 ppid=1 存活(etime 22.6h)；当前 django-17087(run_single 3804326，medium，etime ~2min 未超 1800s，bun 6.9%CPU)。boost_arm1.log 末条 07:56:32 patch-produced(wall=144.2s)，07:51~07:56 连续 4 题产出无停滞。429 无新增：proxy 960/1009/522/800/918/161 未变(mtime 全 12-11/12-12 历史值)。CPU/内存：predict×1(3820843)+run_single(3804326)+bun(6.9%CPU/194MB)+gw_proxy×6 低占用无失控；高 CPU/RSS 全 pretrain 非本线。git behind/ahead=0/0。ERROR=0。下一步等 arm1(3 django) 收口→eval_doubao_6x500+gen_report_6way+archive。WAITING:1（arm1 长跑异步）。 -->
<!-- ✅ 2026-12-13 07:51 wake1837：例行巡检(无新令；方案A 已落地无需重做)。done arm0/1/2/3/4/5=500/493/500/500/500/500（剩=arm1 7 全 django 同 repo 锁尾串行，合计 2993/3000，较 wake1836 +0）。arm1(20 medium) 进程 3820843 ppid=1 存活(etime 22:25)；当前 django-16938(run_single 2496336 活跃，medium，etime 12:29 未超 1800s)。boost_arm1.log 末条 07:51:00 patch-produced(wall=762.5s)；07:35:31 有 1 题撞 wall=1800.8s 但已产出 patch(1631B)，adaptive 已 clean ramp→concurrency 11→12 恢复。429 无新增：proxy 960/1009/522/800/918/161 未变(mtime 全 12-11/12-12 历史值)。CPU/内存：predict×1(3820843)+run_single(2496336)+gw_proxy×6 低占用无失控；高 CPU/RSS 全 pretrain 非本线。git behind/ahead=0/0。ERROR=0。下一步等 arm1(7 django) 收口→eval_doubao_6x500+gen_report_6way+archive。WAITING:1（arm1 长跑异步）。 -->
<!-- ✅ 2026-12-13 07:42 wake1836：例行巡检(无新令；方案A 已落地无需重做)。done arm0/1/2/3/4/5=500/493/500/500/500/500（剩=arm1 7 全 django 同 repo 锁尾串行，合计 2993/3000，较 wake1835 +0）。arm1(20 medium) 进程 3820843 ppid=1 存活(etime 22:17)；当前 django-16938(run_single 2496336 + bun 2496948 活跃，medium，etime 04:39 未超 1800s，bun 3.3%CPU)。boost_arm1.log 末条 07:38:14 patch-produced(wall=84.3s)。429 无新增：proxy 960/1009/522/800/918/161 未变(mtime 全 12-11/12-12 历史值)。CPU/内存：predict×1(3820843)+run_single(2496336)+bun(3.3%CPU)+gw_proxy×6 低占用无失控；高 CPU/RSS 全 pretrain 非本线。git behind/ahead=0/0(已 pull 至 origin/main)。ERROR=0。下一步等 arm1(7) 收口→eval_doubao_6x500+gen_report_6way+archive。WAITING:1（arm1 长跑异步）。 -->
<!-- 📦 wake1830~wake1835 例行巡检心跳原文（done arm1 490→493，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1824~wake1829 例行巡检心跳原文（done arm1 485→489，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1820~wake1823 例行巡检心跳原文（done arm1 484→485，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1818~wake1819 例行巡检心跳原文（done arm1 484，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1817 例行巡检心跳原文（done arm1 482，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1816 例行巡检心跳原文（done arm1 482，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1815 例行巡检心跳原文（done arm1 482，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1814 例行巡检心跳原文（done arm1 482，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1811~wake1813 例行巡检心跳原文（done arm1 481→481，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1805~wake1810 例行巡检心跳原文（done arm1 473→481，django 尾串行，无新令，03:30/04:17 两次间歇 429 已自愈）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1803~wake1804 例行巡检心跳原文 → daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1796~wake1802 例行巡检心跳原文 → daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1787~wake1795 例行巡检心跳原文 → daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1784~wake1786 例行巡检心跳原文（done arm1 453，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1765~wake1783 例行巡检心跳原文（done arm1 436→453，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1757~wake1764 例行巡检心跳原文（方案A 已落地复核，done arm1 433→436，django 尾串行缓慢无进展，无新令，无新增 429）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1748~wake1756 例行巡检心跳原文（方案A 已落地复核，done arm0/1 428→433，arm1 django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1747 例行巡检心跳原文（done 500/428，arm1 django 尾部串行，无新令）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1746 例行巡检心跳原文（done 500/426，arm1 django 尾部串行，无新令）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1745 例行巡检心跳原文（方案A 已落地复核，done 500/426，arm1 django 尾部串行）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1739~wake1743 例行巡检心跳原文（done arm0/1 422→426，无新令，无新增 429，arm1 django 尾部串行）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1728~wake1738 例行巡检心跳原文（方案A 落地后逐轮确认健康，done arm0/1 406→422，无新令，无新增 429）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1726/wake1727 例行巡检心跳原文（done 399/402，无新令，方案A 落地后确认健康）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1723~wake1725 例行巡检心跳原文（arm0 收口 500/500，done arm1 399，quota_blocked arm0=11/arm1=15 全已产出 patch 除 psf__requests-6028，无新令，无新增 429）→ daily-memories-harness/2026-12-12.md（已归档） -->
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
PHASE:        Phase 8 · 10臂→6臂 重启评测（run_tag=1211_doubao6x500 · 2026-12-11 用户令）
       已完成:       停 10×500 · 新增 6x500 脚本 · run_tag 加日期前缀 · canary 复验 PASS · 放 6×500 全量 · 12-10/12-11 已交付令归档 · 扩并发(方案A)arm1=20/arm0=14/arm5=3shard · arm5 收口 500/500 · arm4 补题完成 · arm0 收口 500/500 · arm1 收口 500/500（6 臂 3000/3000 全收口）
           当前动作:    wake1850 10:05: arm0 eval 已收口(290/500=58.0%, infra=0)；arm1 eval 运行中(8 workers, django 段, 已判 230/500)。predict 3000/3000 全收口。429 无新增。无新令。
           下一步:      等 eval 6 臂全部收口(eval_ablate_{0..4,5}_1211_doubao6x500_*.json) → gen_report_6way_doubao_pro_500.py + archive_traces_by_runtag.py 打包 trace。报告须标「分段并发」(arm0/1/5 后半段 14/20/3shard vs 前半段 8/8/1shard) + 逐 ID 复核 + 单列 429/quota-blocked 题 + timeout-budget 列(RUN369)。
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