# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-13 14:36 wake1874：例行巡检(无新令；方案A 早已落地交付，无需重做)。arm5(qiming) eval 运行中(末臂)：report.json 已判 259/500(resolved=134/failed=125/infra=0，14:14:22 起约 21min，速率 ~13/min，ETA ~19min，当前 django 段 8 workers)。arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%)/arm4=326(65.2%) 已收口(eval_doubao_6x500_launch.log 权威：arm0-4 各 resolved 记录齐)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_arm5 django 16819/16801/16667/16662/16661/16642/16631/16612 实例，正常轮换)。run_evaluation(2224218 driver rss~658MB/cpu3.7% 健康，parent sh 2224217，eval_doubao_6x500.sh ppid=1 2850661 etime 5h54m)。CPU/内存：高 CPU/RSS 全 pretrain 非本线；本线 eval django 判题正常无失控。inbox 无新令(最新 RUN 366=posttrain 沙盒探测、365=.29 trace，harness 367/368/369 已交付)。git behind/ahead=0/0(脏文件全 submodule+别线 report_pretrain+code/ untracked，本线无待提交)。ERROR=0。下一步：等 arm5 收口(eval_doubao_6x500_launch.log 出现「arm5 (qiming) resolved=N」)→ eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive_traces_by_runtag.py 打包 trace；报告须标「分段并发」+ timeout-budget 列 + 单列 429/quota-blocked 题(RUN369)。WAITING:1（eval running，末臂 arm5）。 -->
<!-- ✅ 2026-12-13 14:26 wake1873：例行巡检(无新令；方案A 早已落地交付，无需重做)。arm5(qiming) eval 运行中(末臂)：report.json 已判 180/491(~37%，resolved=93/failed=87，14:14:22 起约 12min，django 段 8 workers，速率 ~15/min 较 wake1872 提速)。arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%)/arm4=326(65.2%) 已收口。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_arm5 django 14315/14311/14238/14170/14155/14140/14351/14349 实例，正常轮换)。run_evaluation(2224218 driver rss~647MB/cpu3.8% 健康，parent sh 2224217，eval_doubao_6x500.sh ppid=1 2850661 etime 5h44m)。CPU/内存：高 CPU/RSS 全 pretrain 非本线；本线 eval django 判题正常无失控。inbox 无新令(最新 RUN 366=posttrain 沙盒探测、365=.29 trace，harness 367/368/369 已交付)。git behind1(designflow shard B 非本线)，本线无待提交(脏文件全 submodule+别线 report_pretrain+code/ untracked)。ERROR=0。下一步：等 arm5 收口(eval_doubao_6x500.log 出现「arm5 (qiming) resolved=N」)→ eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive_traces_by_runtag.py 打包 trace；报告须标「分段并发」+ timeout-budget 列 + 单列 429/quota-blocked 题(RUN369)。WAITING:1（eval running，末臂 arm5）。 -->
<!-- ✅ 2026-12-13 14:22 wake1872：例行巡检(无新令；方案A 早已落地交付，无需重做)。arm5(qiming) eval 运行中(末臂)：已判 ~87/491(~18%)，14:14:22 起约 8min，速率 ~5.8s/it，ETA ~38min，astropy 22 题已过→django 段(当前 13028/13023/13012/12965/12858 等活跃实例)。arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%)/arm4=326(65.2%) 已收口(eval_doubao_6x500.log 权威)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。docker ps 7 个 sweb.eval.* 容器活跃(ablate_arm5 django 实例)。run_evaluation(2224218 driver rss~622MB/cpu3.9% 健康，eval_doubao_6x500.sh ppid=1 2850661 etime 5h40m)。CPU/内存：高 CPU/RSS 全 pretrain 非本线；本线 eval 容器 django 判题正常无失控。inbox 无新令(最新 RUN 325 posttrain 非本线，harness 367/368/369 已交付)。git ahead1(pretrain auto-commit 非本线)，本线无待提交(脏文件全 submodule+别线 report_pretrain+code/ untracked)。ERROR=0。下一步：等 arm5 收口(eval_doubao_6x500.log 出现「arm5 (qiming) resolved=N」)→ eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive_traces_by_runtag.py 打包 trace；报告须标「分段并发」+ timeout-budget 列 + 单列 429/quota-blocked 题(RUN369)。WAITING:1（eval running，末臂 arm5）。 -->
<!-- ✅ 2026-12-13 14:16 wake1871：例行巡检(无新令；方案A 早已落地交付，无需重做)。里程碑：arm4(cline-patched none medium) eval 已收口(resolved=326/500=65.2%, failed=174, infra=0, rc=0，14:14:19 完成，eval_doubao_6x500.log 权威)。arm5(qiming) eval 已起(14:14:22，末臂)：merge 500 predictions，其中 9 条空 patch(django-12754/matplotlib-22719/psf__requests-1724/1766/6028/xarray-7393/scikit-10908/sympy-15349/20590，属 quota/timeout 界case)⇒ 实跑 491 实例，当前 astropy 段 8 workers，docker 8 个 sweb.eval.* 容器活跃。已收口汇总：arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%)/arm4=326(65.2%)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 CPU/RSS 全 pretrain_launcher(~21GB×多) 非本线；本线 eval 容器 gcc 编译(cc1)判题正常无失控。inbox 最新 RUN_ID 366=posttrain 非本线无新令(harness 367/368/369 已交付)。git ahead 1(pretrain auto-commit cad3dc8a0e 非本线)，本线无待提交(脏文件全 submodule+别线 report_pretrain+code/ untracked)。ERROR=0。下一步：arm5(qiming) 是末臂，收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive_traces_by_runtag.py 打包 trace；报告须标「分段并发」+ timeout-budget 列 + 单列 429/quota-blocked 题。WAITING:1（eval running，末臂 arm5）。 -->
<!-- ✅ 2026-12-13 13:36 wake1869：例行巡检(无新令；方案A 早已落地交付，无需重做)。eval 健康推进——arm4(cline-patched none medium) eval 运行中：已判 290/500(report.json 权威计数，resolved=194/failed=96/infra=0，13:07:58 起跑约 28min，当前 psf__requests+matplotlib 段，8 workers，速率 ~10/min)。arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%) 已收口(eval_ablate_*.json 权威)。docker ps 7 个 sweb.eval.* 容器活跃(ablate_4 psf__requests/matplotlib 实例)。run_evaluation(1470054 worker rss~322MB/cpu3.3% 健康，driver 1470028)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 CPU/RSS 全 pretrain_launcher(~22GB×多) 非本线；本线 eval 容器 pytest(3575643 xarray 测试) 判题正常无失控。inbox 最新 RUN_ID 366=posttrain 非本线无新令(harness 367/368/369 已交付)。git 无本线待提交(脏文件全 submodule+别线 report_pretrain+code/ 下 untracked)。ERROR=0。下一步：eval 继续 arm4(psf__requests/matplotlib 尾→xarray/pylint/pytest/scikit/sphinx/sympy 其余段)→5(qiming) 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 13:27 wake1868：例行巡检(无新令；方案A 早已落地交付，无需重做)。eval 健康推进——arm4(cline-patched none medium) eval 运行中：已判 252/500(report.json 计数，resolved=172/failed=80，13:07:58 起跑约 19min，django 尾段 217 题已过，astropy 22 题已过，matplotlib 尚未开始，8 workers，速率 ~13/min)。arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%) 已收口(eval_ablate_*.json 权威)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_4 django 实例)。run_evaluation(1470054 worker rss~318MB/cpu3.6% 健康，driver 1470028)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 CPU/RSS 全 pretrain 非本线；本线 eval 容器 pytest 判题正常无失控。inbox 最新 RUN_ID 366=posttrain 非本线无新令(harness 367/368/369 已交付)。git 无本线待提交(脏文件全 submodule+别线 report_pretrain+code/ 下 untracked)。ERROR=0。下一步：eval 继续 arm4(matplotlib 尾段 ~28 题→pydata/pylint/pytest/scikit/sphinx/sympy 其余段)→5(qiming) 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 13:19 wake1867：例行巡检(无新令；方案A 早已落地交付，无需重做)。eval 健康推进——arm4(cline-patched none medium) eval 运行中：已判 154/500(日志 evaluation/verified_full_ablate_4_1211_doubao6x500_cline-patched 下 report.json 计数，resolved=100/failed=54，13:07:58 起跑约 11min，当前 django 段，8 workers)。arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%) 已收口(eval_doubao_6x500.log 权威)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_4 django 实例)。run_evaluation(1470028, rss~40MB/cpu0.0% driver 健康；worker 1470054 in docker rss~310MB/cpu3.6%)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 CPU/RSS 全 pretrain 非本线；本线 eval 容器 pytest 判题正常无失控。inbox 最新 RUN_ID 366=posttrain 非本线无新令(harness 367/368/369 已交付)。git 无本线待提交(脏文件全 submodule+别线 report_pretrain)。ERROR=0。下一步：eval 继续 arm4(cline-patched 全 500)→5(qiming) 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 13:15 wake1866：例行巡检(无新令；方案A 早已落地交付，无需重做)。eval 健康推进——arm4(cline-patched none medium) eval 运行中：已判 72/500(report.json 计数，13:07:58 起跑约 7min，astropy 22 题已过，当前 django 段，8 workers，速率 ~10/min)。arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%) 已收口(eval_doubao_6x500.log 权威)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_4 django 实例)。run_evaluation(1470054, rss~269MB/cpu3.4% 健康)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 CPU/RSS 全 pretrain 非本线；本线 eval 容器 pytest 判题正常无失控。inbox 最新 RUN_ID 366=posttrain 非本线无新令(harness 367/368/369 已交付)。git 无本线待提交(脏文件全 submodule+别线)。ERROR=0。下一步：eval 继续 arm4(cline-patched 全 500)→5(qiming) 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 13:07 wake1865：例行巡检(无新令；方案A 早已落地交付，无需重做)。里程碑：arm3(zhulong-policy medium) eval 已收口(resolved=317/500=63.4%, failed=183, infra=0, rc=0，13:07:57 完成，eval_doubao_6x500.log 权威)。arm4(cline-patched none medium) eval 刚起(13:07:58，8 workers，当前 astropy 段)。已收口汇总：arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 CPU/RSS 全 pretrain_launcher(~22GB×多, 130-141%) 非本线；本线 eval 容器 astropy 判题正常无失控。inbox 最新 RUN_ID 328=pretrain 非本线无新令。git ahead 1(合并 commit 850190c9bc 涉 designflow 非本线)。ERROR=0。下一步：eval 继续 arm4(cline-patched 全 500)→5(qiming) 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 12:38 wake1864：例行巡检(无新令；方案A 早已落地交付，无需重做)。eval 健康推进——arm3(zhulong-policy medium) eval 运行中：report.json 已判 395/500(较 wake1863 的 314 前进 81，resolved=258/failed=137，12:01:08 起跑约 37min，当前 scikit-learn 尾→sphinx-doc 段，8 workers)。arm0(290/500=58.0%)/arm1(314/500=62.8%)/arm2(305/500=61.0%) 已收口(eval_doubao_6x500.log 权威)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_3 sphinx-doc/scikit-learn 实例)。run_evaluation(721748 driver rss~41MB cpu0.0% 健康；worker 721817 docker 内)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 CPU/RSS 全 pretrain_launcher 非本线；本线 eval 容器无失控。inbox 最新 RUN_ID 366=posttrain 非本线无新令(harness 367/368/369 已交付)。git 未 pull(本轮无远程变更需拉)，behind/ahead=0/0(仅 submodule 脏+别线 ?? 文件，无本线待提交)。ERROR=0。下一步：eval 继续 arm3(sphinx-doc 尾+sympy ~105 题)→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 12:32 wake1863：例行巡检(无新令；方案A 早已落地交付，无需重做)。eval 健康推进——arm3(zhulong-policy medium) eval 运行中：report.json 已判 314/500(较 wake1862 的 284 前进 30，resolved=206/failed=108，12:01:08 起跑约 31min，当前 matplotlib 段，8 workers，速率 ~10/min)。arm0(290/500=58.0%)/arm1(314/500=62.8%)/arm2(305/500=61.0%) 已收口(eval_doubao_6x500.log 权威)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_3 matplotlib 实例，pip install/编译 pytest 属判题执行正常)。run_evaluation(721748, rss~41MB cpu0.0% 健康 driver 进程；worker 在 docker 内 721817 rss~328MB)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 CPU/RSS 全 pretrain_launcher 非本线；本线 eval 容器无失控。inbox 最新 RUN_ID 366=posttrain 非本线无新令(harness 367/368/369 已交付)。git 已 pull(behind 1→0)，behind/ahead=0/0(仅 submodule 脏+别线 ?? 文件，无本线待提交)。ERROR=0。下一步：eval 继续 arm3(matplotlib 尾+scikit-learn+sphinx+sympy ~186 题)→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 12:26 wake1862：例行巡检(无新令；方案A 早已落地交付，无需重做)。eval 健康推进——arm3(zhulong-policy medium) eval 运行中：实例目录 284/500(较 wake1861 的 267 前进 17，12:01:08 起跑约 25min，当前 matplotlib 段，8 workers，matplotlib 题重编译慢属正常)。arm0(290/500=58.0%)/arm1(314/500=62.8%)/arm2(305/500=61.0%) 已收口(eval_doubao_6x500.log 权威)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_3 matplotlib 实例，pip install/编译 pytest 属判题执行正常)。run_evaluation(721748, rss~41MB cpu0.0% 健康，driver 进程；worker 在 docker 内)。predict 3000/3000 全退收口(arm0-4 各 501 json + arm5 qiming 501)。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 CPU/RSS 全 pretrain_launcher(~22GB×多, 127%/126%) 非本线；本线 eval 容器无失控。inbox 最新 RUN_ID 366=posttrain 非本线无新令(harness 367/368/369 已交付)。git fetch 后 behind/ahead=0/0(仅 submodule 脏+别线 ?? 文件，无本线待提交)。ERROR=0。下一步：eval 继续 arm3(matplotlib 尾+scikit-learn+sphinx+sympy ~216 题)→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 12:21 wake1861：例行巡检(无新令；方案A 早已落地交付，无需重做)。eval 健康推进——arm3(zhulong-policy medium) eval 运行中：实例目录 267/500(较 wake1860 的 145 前进 122，12:01:08 起跑约 20min，当前 matplotlib 段，8 workers，速率 ~13/min)。arm0(290/500=58.0%)/arm1(314/500=62.8%)/arm2(305/500=61.0%) 已收口(eval_doubao_6x500.log 权威)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_3 matplotlib 实例)。run_evaluation(721817, rss~328MB cpu3.3% 健康, etime~20min)。predict 3000/3000 全退收口(六臂各 500/500)。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 CPU/RSS 全 pretrain_launcher(~22GB×多) 非本线；本线 eval 容器 pytest(925%/363% in docker) 属判题执行正常无失控。inbox 最新 RUN_ID 366=posttrain 非本线(harness 367/368/369 已交付)。git behind/ahead=0/0(仅 submodule 脏+别线 ?? 文件，无本线待提交)。ERROR=0。下一步：eval 继续 arm3(matplotlib 尾+scikit-learn+sphinx+sympy ~233 题)→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 12:07 wake1859：例行巡检(无新令；方案A 早已落地交付)。里程碑：arm2(zhulong-policy low) eval 已收口(resolved=305/500=61.0%, failed=195, infra=0, rc=0，12:01:07 完成)。arm3(zhulong-policy medium) eval 运行中(12:01:08 起跑约 6min，当前 django 段，8 workers)。已收口汇总：arm0=290/500(58.0%)、arm1=314/500(62.8%)、arm2=305/500(61.0%)(eval_doubao_6x500.log 权威)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_3 django 实例)。run_evaluation(721748) 健康(rss~273MB/cpu3.2%)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 CPU/RSS 全 pretrain_launcher(~22GB×多) 非本线；本线 eval 容器 pytest 正常无失控。inbox 最新 RUN_ID 366=posttrain，已 DONE，非本线无新令(RUN 325/326/327 均为 .17/.12/.29 posttrain)。git behind/ahead=0/0(仅 submodule 脏+别线 ?? 文件)。ERROR=0。下一步：eval 继续 arm3→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 11:29 wake1858：例行巡检(无新令；方案A 早已落地交付)。eval 健康推进——arm2(zhulong-policy low) eval 运行中：实例目录 374/500(较 wake1857 的 293 前进 81，当前 pylint-dev/pydata 段，8 workers，10:54:27 起跑约 35min)。arm0(290/500=58.0%)/arm1(314/500=62.8%) 已收口(reports/eval_ablate_0/1_1211_doubao6x500_zhulong.json 权威：resolved=290/314, failed=210/186, infra=0)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_2 pylint/pydata 段)。run_evaluation(4125262) 健康。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 RSS 全 pretrain_launcher(~75GB) 非本线；本线 eval 容器 pytest 正常无失控。inbox 最新 RUN_ID 366=posttrain，已 DONE，非本线无新令。git behind/ahead=0/0(仅 submodule 脏+别线 ?? 文件)。ERROR=0。下一步：eval 继续 arm2→3→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 11:22 wake1857：例行巡检(无新令；方案A 早已落地交付)。eval 健康推进——arm2(zhulong-policy low) eval 运行中：实例目录 293/500(logs/evaluation/verified_full_ablate_2_1211_doubao6x500_zhulong-policy/zhulong-policy-doubao-seed-2.0-pro-cloud/ 子目录计数，较 wake1856 的 284 前进，当前 matplotlib 尾段→scikit-learn，8 workers)。arm0(290/500=58.0%, results.json)/arm1(314/500=62.8%) 已收口。docker ps 8 个 sweb.eval.* 容器活跃(ablate_2)。run_evaluation(4125536, rss~426MB/cpu5.5% 健康, etime~27min)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存无失控(高 RSS 全 pretrain 非本线)。inbox 最新 RUN_ID 366=posttrain，已 DONE 366，非本线无新令。git 已 pull(posttrain heartbeat 0056ac8ee3 不涉本线)，behind/ahead=0/0。ERROR=0。下一步：eval 继续 arm2(scikit-learn+sphinx+sympy)→3→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 11:18 wake1856：例行巡检(无新令；方案A 早已落地交付)。eval 健康推进——arm2(zhulong-policy low) eval 运行中：已判 263/500(日志 evaluation/verified_full_ablate_2.../zhulong-policy-.../ 子目录 .json 计数，10:54:27 起跑约 22min，当前 matplotlib 段，速率 ~12/min，剩余 ~237 题约 20min 收口)。arm0(290/500=58.0%)/arm1(314/500=62.8%) 已收口(eval_doubao_6x500.log 可追)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_2 matplotlib 实例)。run_evaluation(4125536, rss~478MB/cpu6.7% 健康)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存无失控(高 RSS 全 pretrain 非本线)。inbox 最新 RUN_ID 366=posttrain(.17)沙盒探测，已 DONE 366，非本线无新令。git 干净(仅 submodule 脏+别线 ?? 文件，无本线待提交)。ERROR=0。下一步：eval 继续 arm2(matplotlib 尾+scikit-learn+sphinx+sympy)→3→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 11:09 wake1855：例行巡检(无新令；本任务卡 12-12 扩并发用户令=方案A 早已落地交付，无需重做)。eval 健康推进——arm2(zhulong-policy low) eval 运行中：已判 199/500(resolved=127, failed=72, report.json 计数，10:54:27 起跑约 15min，当前 django 段)。arm0(290/500=58.0%)/arm1(314/500=62.8%) 已收口。docker ps 8 个 sweb.eval.* 容器活跃(ablate_2 django 实例)。run_evaluation(4125536, rss~376MB/cpu3.9% 健康)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 CPU/RSS 全 pretrain(pt_data_worker 70GB / pretrain_launcher ~22GB) 非本线；本线 eval 低占用无失控。git behind/ahead=0/0。ERROR=0。下一步：eval 继续 arm2→3→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 11:03 wake1854：例行巡检(无新令)。eval 健康推进——arm2(zhulong-policy low) eval 运行中：已判 93/500(report.json 计数，10:54:27 起跑约 8min，速率 ~12/min)。arm0(290/500=58.0%)/arm1(314/500=62.8%) 已收口。docker ps 8 个 sweb.eval.* 容器活跃(ablate_2 django 段)。run_evaluation(4125262, rss~93MB/cpu0.2% 健康)。predict 3000/3000 全退。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 CPU/RSS 全 pretrain_launcher.py(~22GB/140%) 非本线；本线 eval 低占用无失控。git 已 pull(designflow shard C 归档，不涉本线)，behind/ahead=0/0。ERROR=0。下一步：eval 继续 arm2→3→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 10:56 wake1853：例行巡检(无新令，方案A 早已落地无需重做)。里程碑：arm1 eval 已收口(resolved=314/500=62.8%, failed=186, infra=0, rc=0，10:54:25 完成，eval_doubao_6x500.log 可追)。arm2(zhulong-policy low) eval 刚起(10:54:27，8 workers)。arm0 已收口(290/500=58.0%)。predict 3000/3000 全退收口。docker ps 8 个 sweb.eval.* 活跃(ablate_2 起步)。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存无失控(eval 侧 docker 低占用；高 CPU/RSS 全 pretrain 非本线)。git behind/ahead=0/0。ERROR=0。下一步：eval 继续 arm2→3→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- ✅ 2026-12-13 10:22 wake1852：例行巡检(无新令，方案A 早已落地无需重做)。eval 健康推进——arm0 已收口(290/500=58.0%, resolved=290, failed=210, infra=0)。arm1(zhulong none medium) eval 运行中：已判 366/500(日志 evaluation/.../report.json 计数，较 wake1851 的 267 前进 99，当前 scikit-learn 段，8 workers，09:48:33 起跑约 34min)。docker ps 8 个 sweb.eval.* 容器活跃。run_evaluation(3427891 ppid=3427890, rss~300MB/cpu2.9% 健康, etime ~34min)。predict 全退(3000/3000 收口)。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：eval 侧 docker 低占用无失控；高 CPU/RSS 全 pretrain(pt_data_worker 70GB / python3.10)，非本线。git 已 pull(behind 1→0，designflow 提交不涉本线)，behind/ahead=0/0。ERROR=0。下一步：eval 继续 arm1(scikit-learn 尾 + sphinx + sympy 约 134 题)→2→3→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- 📦 wake1836~wake1850 例行巡检心跳原文（done 全收口 / eval arm0→arm1 推进 / wake1842 preflight 拦下+修复重跑 里程碑，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- ✅ 2026-12-13 10:12 wake1851：例行巡检(无新令；方案A 早已落地无需重做)。eval 健康推进——arm0 已收口(290/500=58.0%, failed=210, infra=0, rc=0)。arm1(zhulong none medium) eval 运行中：已判 267/500(report.json 计数，较 wake1850 的 230 前进 37，当前 matplotlib 段，8 workers)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_1 matplotlib 实例)。run_evaluation(3427891 ppid=3427888, rss~306MB/cpu3.4% 健康, etime 21:4x)。predict 进程全退(3000/3000 收口)。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：eval 侧 docker 低占用无失控；高 CPU/RSS 全 pretrain 非本线。git behind/ahead=0/0。ERROR=0。下一步：eval 继续 arm1→2→3→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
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
         已完成:       停 10×500 · 新增 6x500 脚本 · run_tag 加日期前缀 · canary 复验 PASS · 放 6×500 全量 · 12-10/12-11 已交付令归档 · 扩并发(方案A)arm1=20/arm0=14/arm5=3shard · arm5 收口 500/500 · arm4 补题完成 · arm0 收口 500/500 · arm1 收口 500/500（6 臂 3000/3000 全收口）· eval arm0 收口(290/500=58.0%) · eval arm1 收口(314/500=62.8%) · eval arm2 收口(305/500=61.0%) · eval arm3 收口(317/500=63.4%) · eval arm4 收口(326/500=65.2%)
             当前动作:    wake1873 14:26: arm5(qiming) eval 运行中(末臂，14:14:22 起，9 条空 patch→实跑 491 实例，report.json 180/491=37%，resolved=93/failed=87，django 段 8 workers)。arm0/1/2/3/4 已收口(290/314/305/317/326)。predict 3000/3000 全退。429 无新增。无新令。
             下一步:      等 arm5 收口(eval_doubao_6x500.log 出现「arm5 (qiming) resolved=N」) → gen_report_6way_doubao_pro_500.py + archive_traces_by_runtag.py 打包 trace。报告须标「分段并发」(arm0/1/5 后半段 14/20/3shard vs 前半段 8/8/1shard) + 逐 ID 复核 + 单列 429/quota-blocked 题 + timeout-budget 列(RUN369)。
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