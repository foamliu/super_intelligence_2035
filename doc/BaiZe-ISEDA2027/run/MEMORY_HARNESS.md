# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-13 17:1x wake1885：例行巡检(无新令)。6×500 predict 健康推进 ~30min：done arm0=10/arm1=9/arm2=9/arm3=8/arm4=8/arm5=1(qiming 单 shard 串行，astropy-12907 完成，astropy-13033 进行中)。全部 bun 进程 -m deepseek-v4-pro-cloud(无回退 doubao/glm)，6 个 predict driver 低 CPU/RSS 无失控。⚠️ 429 继续上涨：arm0=634/arm1=567/arm2=669/arm3=639/arm4=656/arm5=95(wake1884 为 548/503/566/536/552/76，deepseek key 限流持续收紧)，gw_proxy retry 自愈、patch 正常产出，按 §2.2 不放大并发(默认 8 workers)。⚠️ 观察：arm0 多题 wall=1800.0~1800.5s 贴 timeout 边界(deepseek thinking 较 doubao 慢，但 patch 仍在 1800s checkpoint 落盘，与 doubao 轮 timeout 分析口径一致)。arm5 qiming 单 shard(--num-shards 1)串行，ETA 长(~125h @~15min/题)，如需加速须用户令(方案A 式扩 shard)。inbox 无新令(RUN 366=posttrain 非本线)。git 本线无待提交(脏文件全 submodule+别线)。ERROR=0。下一步：等 6 臂 predict 收口 → eval_deepseek_6x500.sh → gen_report(已含模型身份核验节) → trace 归档。WAITING:1(predict running)。 -->
<!-- ✅ 2026-12-13 17:1x wake1884：例行巡检(无新令)。6×500 predict 健康推进 ~26min：done arm0=5/arm1=4/arm2=3/arm3=2/arm4=2/arm5=0。arm5(qiming) 串行 shard0/1 正在跑 astropy-13033(transcript/meta/session.log 持续更新，qiming CLI 进程 4109044 活跃)。30 个 bun 进程全部 -m deepseek-v4-pro-cloud(无回退 doubao/glm)，6 个 predict driver 低 CPU/RSS(~28-31MB) 无失控。⚠️ 429 继续上涨：arm0=548/arm1=503/arm2=566/arm3=536/arm4=552/arm5=76(wake1883 为 451/416/462/427/441/59，deepseek key 限流明显收紧)，gw_proxy retry 自愈、patch 仍正常产出，按 §2.2 不放大并发(默认 8 workers)如实观察。inbox 无新令(.last_run_id=366=posttrain 非本线)。git 本线无待提交(脏文件全 submodule+别线)。ERROR=0。下一步：等 6 臂 predict 收口 → eval_deepseek_6x500.sh → gen_report(已含模型身份核验节) → trace 归档。WAITING:1(predict running)。 -->
<!-- ✅ 2026-12-13 17:02 wake1883：例行巡检(无新令)。6×500 predict 健康推进：done arm0=5/arm1=3/arm2=3/arm3=2/arm4=1/arm5=1(canary+早期，16:35 起跑 ~27min)。arm0 log 连续产出 patch-produced(764s/897s)/no-patch(767s/422s) 无卡死；arm5 qiming 串行 shard0/1 正在跑 astropy-13033。39 个 bun 进程全部 -m deepseek-v4-pro-cloud(无回退)，6 个 predict driver 低 CPU/RSS(28-30MB) 无失控，bun worker 峰值 cpu2.7%/rss~190MB 正常。⚠️ 429 继续上涨：arm0=451/arm1=416/arm2=462/arm3=427/arm4=441/arm5=59(wake1882 为 334/309/343/310/324/41，deepseek key 限流明显收紧)，gw_proxy retry 自愈、patch 仍正常产出，按 §2.2 不放大并发(默认 8 workers)如实观察。inbox 无新令(RUN 366=posttrain 非本线)。git behind/ahead=0/0 本线无待提交(脏文件全 submodule)。ERROR=0。下一步：等 6 臂 predict 收口 → eval_deepseek_6x500.sh → gen_report(已含模型身份核验节) → trace 归档。WAITING:1(predict running)。 -->
<!-- ✅ 2026-12-13 16:50 wake1882：例行巡检(无新令)。6×500 predict 健康推进：done arm0=4/arm1=1/arm2=2/arm3=2/arm4=1/arm5=1(早期，每题墙钟~12-15min，16:35 起跑 15min 正常)。arm0 log 连续产出 patch-produced(764s/897s)/no-patch(767s) 无卡死。40 个 bun 进程全部 -m deepseek-v4-pro-cloud(无回退 doubao/glm)。6 个 predict driver 进程低 CPU/RSS(27-29MB) 无失控。⚠️ 429 累计上涨：arm0=334/arm1=309/arm2=343/arm3=310/arm4=324/arm5=41(wake1881 为 149/132/155/134/145/20，~5min 翻倍，deepseek key 限流较 doubao 更紧)，但 gw_proxy retry 自愈、patch 仍正常产出，按 §2.2 不放大并发(默认 8 workers)如实观察。inbox 无新令(RUN 366=posttrain 非本线)。git 本线无待提交。ERROR=0。下一步：等 6 臂 predict 收口 → eval_deepseek_6x500.sh → gen_report(已含模型身份核验节) → trace 归档。WAITING:1(predict running)。 -->
<!-- ✅ 2026-12-13 16:45 wake1881：例行巡检+补报告「模型身份核验」节(§2.3 遗留 TODO)。① 给 gen_report_6way_doubao_pro_500.py 新增 scan_model_identity() + HTML/JSON 节：arm0-4 读 trace globalState.json.actModeOpenAiModelId、arm5 读 session meta.json.model，每臂抽≥3 trace 核验=deepseek-v4-pro-cloud，回退即 MISMATCH。已单测函数：arm0-4 各 8-9 样本全 OK(deepseek-v4-pro-cloud)，arm5 当前 2 样本(早，eval 时满 500)。② 6×500 predict 健康运行中(10min+)：6 臂 bun 进程均 -m deepseek-v4-pro-cloud(无回退)，arm0 resume loaded 1/pending 499，arm5 qiming 499 pending shard0/1，done 计数 arm0=2/arm1=2/arm2=3/arm3=2/arm4=2 增长中，CPU/RSS 无失控。③ 429 观察(deepseek 轮新值)：arm0=149/arm1=132/arm2=155/arm3=134/arm4=145/arm5=20，gw_proxy retry 自愈，按 §2.2 不放大并发(默认 8 workers)。④ commit 546bf27153 已 push。下一步：等 predict 收口→eval_deepseek_6x500.sh→gen_report(已含模型身份核验节)自动生成。ERROR=0。
<!-- 🔴 2026-12-13 16:38 wake1880：用户令·换模型复跑(deepseek-v4-pro-cloud 6×500)启动完成。
① 保全核验：verify_preserve_1211_doubao6x500.py 输出 VERDICT=PRESERVED（修了脚本 bug：qiming_sessions 计数只查顶层、实为 per-case 子目录 1002 json；改为 os.walk 递归后全通过）。manifest 落 reports/preservation_1211_doubao6x500.json；trace tar 140.2MB sha256 前缀 f3a52662 与 MEMORY 一致。
② key 就位：providers.json 原只有 doubao(72 位 key, gateway agi-gateway.cxmt.com/cloud/v1)；实测同 key 调 deepseek-v4-pro-cloud 得 HTTP 200（backend deepseek-v4-pro-260813）；已加 providers.json[deepseek] 条目(model=deepseek-v4-pro-cloud 同 key 同网关)，不入库。
③ canary 6 臂各 1 题全过：arm0/2/3/4/5 分别产出 patch(1478/1503/1660/1419/1833B)，arm1(medium 慢 1577s) 产出 1655B。身份核验全过：arm0-4 modelInfo.id=deepseek-v4-pro-cloud(cline -m deepseek-v4-pro-cloud / prediction model_name_or_path=zhulong|zhulong-policy|cline-deepseek-v4-pro-cloud)，arm5 meta model=deepseek-v4-pro-cloud；无回退 doubao/glm。policy audit：arm2 deny=1/arm3 deny=4 均 plugin.ready=1，arm4 无 audit(0)。
④ preflight ALL PASS(arm2/3 policy 有 deny、arm4 无 policy)。config hash manifest reports/config_hash_1213_deepseek6x500.json：model=deepseek-v4-pro-cloud run_tag=1213_deepseek6x500 ✓。
⑤ 全量 6×500 已起跑(16:35)：arm0-4 workers=8、arm5 qiming shard 0/1，6 臂均 resume loaded 1 existing(跳过 canary 题)，pending 499/500 交叠 12 repos。⚠️ 429 观察：canary 期间已有 429(arm1=16/arm3=16/arm5=3 等，gw_proxy retry 自愈)；按 §2.2 不放大并发，用默认 8 workers，如实记录。
⑥ TODO(下一唤醒)：eval 收口后 gen_report_6way_doubao_pro_500.py 需新增「模型身份核验」节(每臂抽≥3 trace 显示 modelInfo.id=deepseek-v4-pro-cloud)，尚未加。下一步：等 predict 推进，监控 429。 -->
<!-- ✅ 2026-12-13 15:51 wake1879：例行巡检(无新令)。确认 6×500 主线全闭环无变化——报告 reports/report_harness_6way_doubao_pro_500_1211_doubao6x500_zh.html(15:43)、trace 归档 traces_1211_doubao6x500.tar.gz(140.2MB 15:34) 均在。ps 无 predict/eval 进程(全退)。方案A 早已落地交付(arm1=20/arm0=14/arm5=3shard)无需重做。429 六臂 960/1009/522/800/918/161 全历史值未新增。inbox 最新 RUN 366=posttrain/365=.29 trace(非本线新令)。git behind/ahead=0/0 本线无待提交(脏文件全 submodule+别线)。ERROR=0。下一步：等用户下一令。 -->
<!-- ✅ 2026-12-13 15:47 wake1878：例行巡检(无新令)。6×500 主线全闭环已确认——报告 reports/report_harness_6way_doubao_pro_500_1211_doubao6x500_zh.html(15:43 重生成，含 §六口径披露 3 节)、trace 归档 /nas_inference/app.e0031982/harness_traces/archive/traces_1211_doubao6x500.tar.gz(140.2MB 15:34) 均在。predict/eval 进程全退(ps 无 run_verified_full/run_qiming_predict/launch_doubao)。429 无新增：proxy 960/1009/522/800/918/161(全历史值)。inbox 无新令(最新 RUN 366=posttrain 非本线，harness 367/368/369 已交付)。git behind/ahead=0/0，本线无待提交(脏文件全 submodule+别线)。ERROR=0。下一步：等用户下一令(6×500 已闭环，无外部阻塞、无在途异步任务，转 WAITING:1 省 token)。 -->
<!-- ✅ 2026-12-13 15:35 wake1877：里程碑 🎉 6×500 评测全流程收口。arm5(qiming) eval 15:31:14 收口(resolved=234)，eval_doubao_6x500.sh 输出「ALL DONE」(all_eval_ok=1)，随后自动调 gen_report_6way + archive_traces，15:34 全部 rc=0，进程已全退。最终 6 臂 resolved：arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%)/arm4=326(65.2%)/arm5=234(46.8%)。trace 已打包 /nas_inference/app.e0031982/harness_traces/archive/traces_1211_doubao6x500.tar.gz(133.7MB sha256 f3a52662，case 2998，覆盖 4.0GB)。⚠️ 本轮补做「§六 口径风险披露」(许隐瞒项)并已重跑 gen_report：给报告新增 3 节——①分段并发(方案A：arm0/1/5 后半段 14/20/3shard vs 前半 8/8/1，arm2/3/4 全程 8/8/8；影响吞吐/token·秒，不影响 Pass@1)；②eval 超时单列(timeout-budget：非空 patch 但无 report.json，arm0-3 各 2 题、arm4=3、arm5=6，公共题 scikit-learn-14710/sphinx-7590，按保守口径计 failed 并剥离能力结论)；③429/quota-blocked 单列(arm0=11/arm1=17/arm2=15/arm3=12/arm4=9/arm5=0，均重试后出 patch)。已改 gen_report_6way_doubao_pro_500.py 增 scan_disclosures()。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。inbox 无新令(最新 RUN 366=posttrain)。ERROR=0。下一步：6×500 主线已全部交付(报告+归档+口径披露)，等用户下一令。WAITING:0（eval 已收口，无外部阻塞）。 -->
<!-- ✅ 2026-12-13 14:44 wake1875：例行巡检(无新令；方案A 早已落地交付，无需重做)。arm5(qiming) eval 运行中(末臂)：report.json 已判 310/491(~63%，较 wake1874 的 259 前进 51，resolved=true 157/false 155，14:14:22 起约 30min，当前 django 尾段→matplotlib，8 workers，速率 ~10/min，ETA ~18min)。arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%)/arm4=326(65.2%) 已收口(eval_doubao_6x500.log 权威)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_arm5)。run_evaluation(2224218 driver rss~650MB/cpu2.9% 健康，parent sh 2224217，eval_doubao_6x500.sh ppid=1 2850661 etime 6h)。CPU/内存：高 CPU/RSS 全 pretrain 非本线；本线 eval django 判题正常无失控。inbox 最新 RUN 366=posttrain 非本线无新令(harness 367/368/369 已交付)。git behind/ahead=0/0(脏文件全 submodule+别线 report_pretrain+code/ untracked，本线无待提交)。ERROR=0。下一步：等 arm5 收口(eval_doubao_6x500.sh 出现「arm5 (qiming) resolved=N」)→ 自动调 gen_report_6way_doubao_pro_500 + archive_traces_by_runtag.py 打包 trace；报告须标「分段并发」+ timeout-budget 列 + 单列 429/quota-blocked 题(RUN369)。WAITING:1（eval running，末臂 arm5）。 -->
<!-- ✅ 2026-12-13 14:36 wake1874：例行巡检(无新令；方案A 早已落地交付，无需重做)。arm5(qiming) eval 运行中(末臂)：report.json 已判 259/500(resolved=134/failed=125/infra=0，14:14:22 起约 21min，速率 ~13/min，ETA ~19min，当前 django 段 8 workers)。arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%)/arm4=326(65.2%) 已收口(eval_doubao_6x500_launch.log 权威：arm0-4 各 resolved 记录齐)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_arm5 django 16819/16801/16667/16662/16661/16642/16631/16612 实例，正常轮换)。run_evaluation(2224218 driver rss~658MB/cpu3.7% 健康，parent sh 2224217，eval_doubao_6x500.sh ppid=1 2850661 etime 5h54m)。CPU/内存：高 CPU/RSS 全 pretrain 非本线；本线 eval django 判题正常无失控。inbox 无新令(最新 RUN 366=posttrain 沙盒探测、365=.29 trace，harness 367/368/369 已交付)。git behind/ahead=0/0(脏文件全 submodule+别线 report_pretrain+code/ untracked，本线无待提交)。ERROR=0。下一步：等 arm5 收口(eval_doubao_6x500_launch.log 出现「arm5 (qiming) resolved=N」)→ eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive_traces_by_runtag.py 打包 trace；报告须标「分段并发」+ timeout-budget 列 + 单列 429/quota-blocked 题(RUN369)。WAITING:1（eval running，末臂 arm5）。 -->
<!-- ✅ 2026-12-13 14:26 wake1873：例行巡检(无新令；方案A 早已落地交付，无需重做)。arm5(qiming) eval 运行中(末臂)：report.json 已判 180/491(~37%，resolved=93/failed=87，14:14:22 起约 12min，django 段 8 workers，速率 ~15/min 较 wake1872 提速)。arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%)/arm4=326(65.2%) 已收口。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_arm5 django 14315/14311/14238/14170/14155/14140/14351/14349 实例，正常轮换)。run_evaluation(2224218 driver rss~647MB/cpu3.8% 健康，parent sh 2224217，eval_doubao_6x500.sh ppid=1 2850661 etime 5h44m)。CPU/内存：高 CPU/RSS 全 pretrain 非本线；本线 eval django 判题正常无失控。inbox 无新令(最新 RUN 366=posttrain 沙盒探测、365=.29 trace，harness 367/368/369 已交付)。git behind1(designflow shard B 非本线)，本线无待提交(脏文件全 submodule+别线 report_pretrain+code/ untracked)。ERROR=0。下一步：等 arm5 收口(eval_doubao_6x500.log 出现「arm5 (qiming) resolved=N」)→ eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive_traces_by_runtag.py 打包 trace；报告须标「分段并发」+ timeout-budget 列 + 单列 429/quota-blocked 题(RUN369)。WAITING:1（eval running，末臂 arm5）。 -->
<!-- ✅ 2026-12-13 14:22 wake1872：例行巡检(无新令；方案A 早已落地交付，无需重做)。arm5(qiming) eval 运行中(末臂)：已判 ~87/491(~18%)，14:14:22 起约 8min，速率 ~5.8s/it，ETA ~38min，astropy 22 题已过→django 段(当前 13028/13023/13012/12965/12858 等活跃实例)。arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%)/arm4=326(65.2%) 已收口(eval_doubao_6x500.log 权威)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。docker ps 7 个 sweb.eval.* 容器活跃(ablate_arm5 django 实例)。run_evaluation(2224218 driver rss~622MB/cpu3.9% 健康，eval_doubao_6x500.sh ppid=1 2850661 etime 5h40m)。CPU/内存：高 CPU/RSS 全 pretrain 非本线；本线 eval 容器 django 判题正常无失控。inbox 无新令(最新 RUN 325 posttrain 非本线，harness 367/368/369 已交付)。git ahead1(pretrain auto-commit 非本线)，本线无待提交(脏文件全 submodule+别线 report_pretrain+code/ untracked)。ERROR=0。下一步：等 arm5 收口(eval_doubao_6x500.log 出现「arm5 (qiming) resolved=N」)→ eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive_traces_by_runtag.py 打包 trace；报告须标「分段并发」+ timeout-budget 列 + 单列 429/quota-blocked 题(RUN369)。WAITING:1（eval running，末臂 arm5）。 -->
<!-- ✅ 2026-12-13 14:16 wake1871：例行巡检(无新令；方案A 早已落地交付，无需重做)。里程碑：arm4(cline-patched none medium) eval 已收口(resolved=326/500=65.2%, failed=174, infra=0, rc=0，14:14:19 完成，eval_doubao_6x500.log 权威)。arm5(qiming) eval 已起(14:14:22，末臂)：merge 500 predictions，其中 9 条空 patch(django-12754/matplotlib-22719/psf__requests-1724/1766/6028/xarray-7393/scikit-10908/sympy-15349/20590，属 quota/timeout 界case)⇒ 实跑 491 实例，当前 astropy 段 8 workers，docker 8 个 sweb.eval.* 容器活跃。已收口汇总：arm0=290(58.0%)/arm1=314(62.8%)/arm2=305(61.0%)/arm3=317(63.4%)/arm4=326(65.2%)。predict 3000/3000 全退收口。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：高 CPU/RSS 全 pretrain_launcher(~21GB×多) 非本线；本线 eval 容器 gcc 编译(cc1)判题正常无失控。inbox 最新 RUN_ID 366=posttrain 非本线无新令(harness 367/368/369 已交付)。git ahead 1(pretrain auto-commit cad3dc8a0e 非本线)，本线无待提交(脏文件全 submodule+别线 report_pretrain+code/ untracked)。ERROR=0。下一步：arm5(qiming) 是末臂，收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive_traces_by_runtag.py 打包 trace；报告须标「分段并发」+ timeout-budget 列 + 单列 429/quota-blocked 题。WAITING:1（eval running，末臂 arm5）。 -->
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
PHASE:        Phase 9 · 换模型复跑 SWE-bench Verified 6×500（run_tag=1213_deepseek6x500 · deepseek-v4-pro-cloud · 2026-12-13 用户令）
          已完成:       1211_doubao6x500 保全核验 PRESERVED(修 verify 脚本 qiming 计数 bug) · providers.json 加 deepseek provider(同 key 同网关) · canary 6 臂各 1 题全过(身份核验全 deepseek-v4-pro-cloud) · policy audit arm2 deny=1/arm3 deny=4/arm4=0 · preflight ALL PASS · config hash manifest(model=deepseek-v4-pro-cloud) · 全量 6×500 起跑(16:35 arm0-4 workers=8 + arm5 qiming) · gen_report 新增「模型身份核验」节(arm0-4 globalState / arm5 meta.json，抽≥3 trace，防回退)
               当前动作:   wake1885 17:1x: 6×500 predict 运行中(done arm0=10/arm1=9/arm2=9/arm3=8/arm4=8/arm5=1，全部 bun -m deepseek-v4-pro-cloud 无回退，patch 持续产出，qiming arm5 单 shard 串行跑 astropy-13033)。429 累计 arm0=634/arm1=567/arm2=669/arm3=639/arm4=656/arm5=95(gw_proxy retry 自愈，不放大并发)。
               下一步:      等 6 臂 predict 收口 → eval_deepseek_6x500.sh → gen_report(已含模型身份核验节) → trace 归档。
             阻塞:         无（predict 异步运行中，WAITING:1）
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

<!-- 📦 wake1852~wake1869 例行巡检心跳原文（eval arm2→arm3→arm4 推进 / arm2-4 里程碑收口，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
