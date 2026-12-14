# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-14 ~15:5x wake2052：例行巡检(无新令)+落地 429 watcher daemon。✅ 5 组并发全健康、无 runaway(0 harness 进程>200%cpu/0 RSS>30GB，free 411G；高 CPU/RSS 全 pretrain 非本线)。📌 按【有效口径】三标(有效/能力失败/infra)，本轮精确计数：① deepseek 1213 arm0-5：有效=130/119/139/124/103/56、能力失败=54/51/35/41/76/0、infra=91/115/93/100/86/0（arm0-4 total 275/285/267/265/265，仅 ~55% 收口，仍跑 8h41m；arm5 qiming 56/500 最慢）。② 4 组 SWE-bench：qwen 有效=10/10/20/13/7/3(0 429，能力失败高 25/28/18/11/22=thinking 慢+空 patch)、kimi 有效=65/48/83/42/51/9(高 real 占比)、glm 有效=29/30/29/28/22/10(infra 最重 43/23/57/64/33)、flash 有效=25/28/48/47/46/7(infra 10/15/16/16/12)。③ TB doubao 6×89 跑中(0 429，jobs json arm0-5=81/65/136/90/80/52)。④ ✅ 429 watcher 已转 daemon 常驻：6 个 run_tag 各自 nohup 旁挂(interval 60s，per-run_tag 状态落 manifests/)，首轮基线 429=1213:5167/glm:6286/flash:4553/kimi:945/qwen:0/TB:0，current 均 1(429 组)/3(clean 组)，关闭 MEMORY 先前「未作 daemon 常驻」缺口。⑤ inbox 无本线新令(RUN366=posttrain、RUN365=.29)。下一步：继续巡检 → 1213 arm0-4 收口前 scan_rerun_queue --apply 清 infra 触发 resume → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。
<!-- ✅ 2026-12-14 ~15:0x wake2051：例行巡检(无新令，续 wake2050)。✅ 5 组并发全健康、无 runaway(0 >200%cpu/0 RSS>30GB，free 411G)。① deepseek 1213 有效口径三标：arm0-4 有效=130/119/139/124/103、能力失败(空patch+tok>0)=52/51/35/41/76、infra(空patch+0tok/限流)=77/97/76/82/74；arm5 qiming=10有效/51total。⚠️ 关键发现：能力失败占比高(arm4=76)，deepseek thinking 慢+单题 token 巨大(有效题均 1.7~4.7M tok)，逐题常触 1800s 超时产出空 patch。② 4 组 SWE-bench 有效数：qwen=4/5/10/8/5/2(0 429)、kimi=42/22/50/19/22/4(429=137/76/146/150/174/8)、glm=29/29/29/28/22/4(429=316/409/489/494/350/91 增长)、flash=18/23/36/34/35/3(429=395/394/335/347/395/98 最重)。③ TB doubao 6×89 跑中(0 429，jobs json 51/46/96/46/51/46)。④ adaptive_429_watcher.py 已落地但未作 daemon 常驻(仅 12:44 --once)，rerun_queue_1213=304 文件/90 实例。⑤ inbox 无本线新令(RUN366=posttrain、RUN365=.29)。下一步：继续巡检(flash/glm 429 增长)→ 1213 arm0-4 收口前 scan_rerun_queue --apply 清 infra 触发 resume 重跑 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report。ERROR=0。WAITING=1(5 组 predict 运行中)。
<!-- ✅ 2026-12-14 ~14:5x wake2050：例行巡检(无新令，续 wake2049)。✅ 5 组并发全健康、无 runaway(0 harness 进程 >200%cpu/0 RSS>30GB，free 408G；65GB 进程为 pretrain 非本线)。📌 本轮起按【最新令·有效口径】汇报：只报有效完成数(非空 patch 且非 infra)，并三标「有效/能力失败/infra」。① deepseek 1213(arm0-5)：有效=130/119/139/124/103/50、能力失败=52/51/35/41/76/0、infra=75/94/74/79/72/0(arm5 qiming 50 全有效、无 infra/能力失败；arm0-4 infra 均为「空 patch+0 token 且 _rerun_done=True」已重跑1次仍空，约 396 条需收口时 scan_rerun_queue.py --apply 删后 resume 重跑)。② 4 组 SWE-bench 有效数：qwen=4/5/10/8/5/2(0 429)、kimi=39/17/43/19/22/3(429=136/76/141/150/173/8)、glm=25/23/23/21/20/4(429=221/297/325/326/266/69)、flash=17/19/34/29/33/3(429 最重=318/315/290/277/356/85)。③ TB doubao 6×89 跑中(0 429，6 harbor 臂 ppid=1，jobs 各 3 dirs)。④ 1213 429 累计 arm0-5=4446/4847/4556/3938/5176/1181(RPM 限流 retry 自愈，非 quota 耗尽)。⑤ 429 自适应回退三件套已落地(adaptive_429_watcher.py + per-run_tag 状态 + scan_rerun_queue.py，manifests/rerun_queue_1213=304 文件/90 实例，12:41 生成)。⑥ inbox 无本线新令(RUN366=posttrain、RUN365=.29)。下一步：继续巡检(flash/qwen 429)→ 1213 arm0-4 收口前先 scan_rerun_queue --apply 清 infra 空 patch 触发 resume 重跑 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report。ERROR=0。WAITING=1(5 组 predict 运行中)。
<!-- ✅ 2026-12-14 ~14:5x wake2049：例行巡检(无新令，续 wake2048)。✅ 5 组并发全健康、无 runaway(0 >200%cpu/0 RSS>30GB，free 409G)。① deepseek 1213 继续跑(arm0-5 total/real=254/129、262/119、246/137、242/123、249/100、50/10，较 wake2048 净增 arm2 +4/0、arm3 +2/-1 等，arm5 qiming 仍最慢 50/500)。② 4 组 SWE-bench 新放推进：qwen(0 429，arm0-5 total/real=12/4、16/5、14/8、17/8、12/5、1/1)、kimi(429=136/76/141/150/173/8，36/35、19/15、41/40、24/19、23/21、3/3)、glm(429=167/207/249/244/212/52，22/22、22/22、21/21、22/21、18/17、3/3)、flash(429 最重 285/286/281/240/312/85，17/16、18/18、33/32、27/25、30/29、3/3)。③ TB doubao 6×89 跑中(0 429，6 harbor 臂 arm0-5 ppid=1，jobs 各 3 dirs，301 json)。④ 有效口径(最新令)继续用 total/real 双标，real=非空 patch 且非 infra；各组 real 占比：kimi/glm/flash 高(多数真解出)、qwen 与 1213 偏低(thinking 慢 + 429 伪 patch 混入)。⑤ inbox 无本线新令(RUN366=posttrain、RUN365=.29)。⑥ git ahead/behind=0/0，本线 0 自身改动。下一步：继续巡检(尤其 flash 429 最重)→ 1213 收口后 eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report。ERROR=0。WAITING=1(5 组 predict 运行中)。
<!-- ✅ 2026-12-14 ~14:4x wake2048：例行巡检(无新令，续 wake2047)。✅ 5 组并发全健康、无 runaway。① deepseek 1213 继续跑(arm0-5 total/real=252/130、260/120、242/137、240/124、247/100、50/11，较 wake2047 净增)。② 4 组 SWE-bench 新放已跑：qwen(0 429，arm0-5 total/real=12/4、12/5、13/8、15/8、11/5、arm5 1/1)、kimi(429=136/76/141/150/173/8，total/real=33/32、13/10、36/35、24/19、20/18、arm5 3/3)、glm(429=153/180/226/216/194/43，20/20、18/18、19/19、18/17、13/12、arm5 3/3)、flash(429 最重 254/257/268/227/261/76，14/14、17/17、32/31、24/22、24/23、arm5 2/2)。③ TB doubao 6×89 跑中(0 429，harbor 6 臂 jobs_arm*_1214_doubao_tb6x89)。④ 模型身份核验 PASS：-m 统计 glm-5.2×37 / qwen3.8-27b×33 / kimi×24 / deepseek-v4-flash×18 / doubao×17(TB) / deepseek-v4-pro-cloud×10(1213)，0 回退。⑤ inbox 无本线新令(RUN366=posttrain、RUN365=.29)。⑥ 有效口径(最新令)已用 total/real 双标，real=非空 patch 且非 infra。下一步：巡检 flash 429(最重)→ 各组推进 → 1213 收口后 eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report。ERROR=0。WAITING=1(5 组 predict 运行中)。
<!-- ✅ 2026-12-14 ~13:5x wake2047：用户令(最新·TB放全量+4组SWE-bench放行)执行完成。① 发现两 launch 脚本非子命令参数解析 bug(PORT_BASE/RUN_TAG 从 $3/$4 读而非 $2/$3，full launch 会错位)——TB+SWE-bench 两脚本均改用 case 修正(无子命令时 MODEL=$1 PORT_BASE=$2 RUN_TAG=$3)，已 commit。② TB 6×89 全量已放：6 harbor 臂(arm0-5) jobs_arm*_1214_doubao_tb6x89 起跑，gw_proxy 9150-9155 重建。③ SWE-bench 4 组已放：qwen3.8-27b(9110,workers8)、kimi-k2.6-cloud(9120,8)、glm-5.2(9130,8)、deepseek-v4-flash(9140,workers4 因429最重)。④ 模型身份核验 PASS：cline -m 统计 = qwen3.8-27b×40 / kimi×40 / glm×40 / deepseek-v4-flash×20 / deepseek-v4-pro-cloud×10(1213) / doubao×12(TB)，无回退。⑤ 5 key 全 HTTP 200 已验证。⑥ deepseek 1213 继续跑未停(arm0-5 total/real=237/129、242/118、224/133、224/122、234/99、44/10)。⚠️ 429 累计 arm0-5=4075/4475/4171/3561/4791/987。✅ 无 runaway(0 >200%cpu/0 RSS>30GB)。下一步：巡检 5 组并发(尤其 flash 429)→ 各组 canary 首题 identity 复核 → deepseek 1213 收口后 eval。ERROR=0。WAITING=1(5 组 predict 运行中)。
<!-- ✅ 2026-12-14 ~13:4x wake2046：例行巡检(无新令，续 wake2045)。✅ 报告精简规范(最新令)五度确认：gen_report_6way_doubao_pro_500.py HTML 输出已精简为 4 部分(标题meta/selfcheck/核心结论/主表+归档信息)，mi_rows/dedup/empty/mcnemar/disclosure 各行仅计算不入 HTML(死代码但输出正确，无需再改)。✅ deepseek 1213 仍跑：6 driver ppid=1 健康 etime~6h27m(5 run_verified_full workers=8 + 1 run_qiming_predict shard0 num-shards=1)+ 6 gw_proxy(9100-9105 旧 6h27m)。✅ pred arm0-5 total/real=237/129、242/118、224/133、224/122、234/99、44/10(wake2045 236/128、242/118、224/133、224/122、233/98、43/9，净 +1/+1、0/0、0/0、0/0、+1/+1、+1/+1)。⚠️ 429 累计 arm0-5=4075/4475/4171/3561/4791/987(RPM 限流 retry 自愈)。⚠️ TB canary 遗留 6 gw_proxy(9150-9155, etime~1h27m 空闲)无害，等 TB 放量时复用/重启。✅ 无 runaway(0 harness 进程>200%cpu/0 RSS>30GB)。✅ inbox 无本线新令(RUN366=posttrain、RUN365=.29)。✅ git ahead/behind=0/0。下一步：监控 1213 收口(arm5 最慢 44/500)→eval_deepseek_6x500.sh(剥离 429 伪 patch)→gen_report→trace 归档。ERROR=0。WAITING=1(deepseek predict 运行中 + 等用户拍板 TB 放量)。
<!-- ✅ 2026-12-14 ~13:3x wake2045：例行巡检(无新令，续 wake2044)。✅ 报告精简规范(最新令)四度确认无新改动(54b62672a0+156272ba0c 在 origin/main，ahead/behind 0/0)。✅ deepseek 1213 仍跑：6 driver ppid=1 健康 etime~6h19m(5 run_verified_full workers=8 + 1 run_qiming_predict shard0 num-shards=1)。✅ pred arm0-5 total/real=236/128、242/118、224/133、224/122、233/98、43/9(wake2044 234/110、240/104、224/126、222/105、231/61、43/9，净 +2/+18、+2/+14、0/+7、+2/+17、+2/+37、0/0，arm4 real 大进+37)。⚠️ gw_proxy 429 累计 arm0-5=4036/4432/4116/3516/4747/970(RPM 限流 retry 自愈)。✅ TB 6×89 canary 干净仍等用户拍板放量(🚫 未擅自启动)。✅ 无 runaway(0 harness 进程>200%cpu/0 RSS>30GB)。✅ inbox 无本线新令(RUN366=posttrain、RUN365=.29)。下一步：监控 1213 收口(arm5 最慢 43/500)→eval_deepseek_6x500.sh(剥离 429 伪 patch)→gen_report→trace 归档。ERROR=0。WAITING=1(deepseek predict 运行中 + 等用户拍板 TB 放量)。
<!-- 📦 wake2042~wake2044 例行巡检心跳原文（报告精简规范独立/三度复核）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2032~wake2040 心跳原文（报告精简规范落地 54b62672a0+156272ba0c / 429 自适应回退三件套 ed8d17688c / TB 三阻塞拍板+adapter·launch·eval 落地 / canary 首跑+复跑收口 / /app workdir 修复 85058a0ab0 / --agent :ClassName 修复 93388134e5）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2030 例行巡检心跳原文（quota 耗尽 + delete_quota_blocked_1213.py --apply 删 42 条 infra 伪 patch）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2029 例行巡检心跳原文（quota 耗尽 + delete_quota_blocked_1213.py 修复数据丢失缺口，--apply 删 302 条）→ daily-memories-harness/2026-12-14.md -->
<!-- ✅ 2026-12-14 09:52 wake2028：例行巡检(无新令，续 wake2027)。✅ 6 predict driver 全活(ppid=1，etime~2h42m：5 run_verified_full workers=8 + 1 run_qiming_predict shard0 num-shards=1)+6 gw_proxy 全 UP(9100-9105)。✅ bun cline 26 进程全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm，另有 2 条 -m agi 为辅助)。✅ 预测计数 arm0-4 total/real(>800B)=222/122、186/102、223/126、215/113、207/82，arm5=26/5(wake2027 217/122、180/102、218/126、210/113、202/82、arm5 25/5；~7min 净 total +5/+6/+5/+5/+5/+1、real 全 0 增长 → 新产出仍为 429 quota 伪 patch)。⚠️ RPM 429 持续：gw_proxy 429 log 行 arm0-5=2637/2557/2686/1961/2857/454(新增 ~80/95/79/74/78/16)，gw_proxy retry 自愈，非 quota 耗尽。✅ arm5 qiming 推进中：django-10880(09:47)→django-10554(09:37)→django-10097(09:27)，django 段逐题推进，已远离 astropy 大 token 段。✅ config hash model=deepseek-v4-pro-cloud run_tag=1213_deepseek6x500 ✓。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。✅ git fetch 后 ahead/behind=0/0，本线 0 自身改动(脏文件全 submodule workdir + 别线 untracked)。✅ 无 runaway(0 harness 进程 >200%cpu/0 RSS>30GB)。下一步：监控 6 臂收口(arm5 最慢)→eval_deepseek_6x500.sh(剥离 429 伪 patch)→gen_report(含模型身份核验节)→trace 归档。BLOCKED=无。ERROR=0。WAITING=1(predict running)。 -->
<!-- 📦 wake2027 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2026 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2025 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2024 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2023 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2022 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2021 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2020 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2019 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2018 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2017 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2016 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2015 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2014 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2013 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2012 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2011 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2010 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2009 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2008 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2007 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2006 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2005 例行巡检心跳原文(quota 重置确认 + 6 臂 checkpoint resume 成功)→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2004 例行巡检心跳原文（quota 耗尽 + 6 driver 全死 + preds 164/132/171/172/157 无新增）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2003 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2002 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2001 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2000 例行巡检心跳原文（quota 仍耗尽 + quota_blocked 空 patch 清理 11 个全删）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1991~wake1999 例行巡检心跳原文（quota 枯竭→reset→resume→RPM 429 全流程，逐轮 done/429 计数 + quota_blocked 空 patch 发现）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1989 / wake1990 例行巡检心跳原文（deepseek 6×500 predict 运行中，无新令，RPM 429 限流，逐轮 done/429 计数）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1986~wake1988 例行巡检心跳原文（deepseek 6×500 predict 运行中，无新令，RPM 429 持续拖慢，逐轮 done/429 计数）→ daily-memories-harness/2026-12-14.md -->
<!-- ✅ 2026-12-14 04:19 wake1985：例行巡检(无新令，续 wake1984)。✅ 6 predict driver 全活(ppid=1，etime~2h14m，0%cpu/~29-32MB：5 run_verified_full workers=8 + 1 run_qiming_predict shard0 num-shards=1)。✅ bun cline 全 -m deepseek-v4-pro-cloud(33 进程，0 回退 doubao/glm)。✅ pred json arm0-5 inst=131/115/123/126/119/14(real>800B=91/75/96/91/62/2；wake1984 131/113/123/126/116/14，~5min 净 0/+2/0/0/+3/0)。⚠️ RPM 429 限流持续：gw_proxy 429 arm0-5=2532/1783/2807/2716/2395/489(wake1984 2412/1750/2691/2583/2294/472，~5min 新增 ~120/33/116/133/101/17)，gw_proxy retry 自愈，非 quota 耗尽。⚠️ arm5 qiming 仍卡 astropy 大 token：现 [12/497] astropy-14539，逐题 wall 360~1140s 后 429「当前请求额度已用完」(tok_in 232k~561k/题 token 配额非 RPM)，14 实例 real 仅 2(12907/13033)+12 stub/empty，持续无新 real。⚠️ arm0-4 逐题 wall 常触 1800s 超时上限(deepseek thinking 慢+RPM 429 retry 累积)，patch-produced 占比尚可、偶有 quota-blocked(arm1)。✅ 旧实验 1211_doubao6x500 只读完好(verdict=PRESERVED)。✅ config hash model=deepseek-v4-pro-cloud run_tag=1213_deepseek6x500 ✓。✅ inbox 无新令(RUN366=posttrain/.17 非本线)。✅ git behind/ahead=0/0，本线 0 自身改动(脏文件全 submodule workdir + 别线 untracked；RSS>30GB 进程全 pretrain 非本线)。✅ 无 runaway(0 harness 进程 >200%cpu/0 RSS>30GB)。结论：健康运行，arm5 astropy 持续 token 配额 429 属 infra(铁律2)，eval 阶段剥离 429 伪 patch。下一步：监控 6 臂收口(arm5 最慢，卡 astropy 段) → eval_deepseek_6x500.sh(剥离 429 伪 patch) → gen_report(含模型身份核验节) → trace 归档。BLOCKED=无(arm5 astropy 429 记 infra)。ERROR=0。 -->
<!-- 📦 wake1984 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1983 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1982 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1981 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1980 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1979 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1978 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1977 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1976 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1975 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1974 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1973 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1972 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1971 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1946~wake1970 例行巡检心跳原文（quota 枯竭→reset→resume→RPM 429 限流全流程，逐轮 done/429 计数）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1931~wake1945 例行巡检心跳原文（deepseek 6×500 predict 运行中，无新令，RPM 429 持续拖慢，逐轮 done/429 计数）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1924~wake1930 例行巡检心跳原文（deepseek 6×500 predict 运行中，无新令，RPM 429 持续拖慢，逐轮 done/429 计数）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1921~wake1922 心跳原文（quota 恢复 + helper 自动重启 6 臂 resume / RPM 429 限流开始，无新令）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1907~wake1920 例行巡检心跳原文（deepseek 6×500 predict 运行中 / quota 枯竭与隔离 / helper 自动重启 全流程）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1905~wake1906 例行巡检心跳原文（deepseek 6×500 predict 运行中，无新令，逐轮 done/429 计数，quota 枯竭观察）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1899~wake1904 例行巡检心跳原文（deepseek 6×500 predict 运行中，无新令，逐轮 done/429 计数）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1882~wake1898 例行巡检心跳原文（deepseek 6×500 predict 运行中，无新令，无新增 429，逐轮 done/429 计数）→ daily-memories-harness/2026-12-13.md -->
<!-- ✅ 2026-12-13 16:45 wake1881：例行巡检+补报告「模型身份核验」节(§2.3 遗留 TODO)。① 给 gen_report_6way_doubao_pro_500.py 新增 scan_model_identity() + HTML/JSON 节：arm0-4 读 trace globalState.json.actModeOpenAiModelId、arm5 读 session meta.json.model，每臂抽≥3 trace 核验=deepseek-v4-pro-cloud，回退即 MISMATCH。已单测函数：arm0-4 各 8-9 样本全 OK(deepseek-v4-pro-cloud)，arm5 当前 2 样本(早，eval 时满 500)。② 6×500 predict 健康运行中(10min+)：6 臂 bun 进程均 -m deepseek-v4-pro-cloud(无回退)，arm0 resume loaded 1/pending 499，arm5 qiming 499 pending shard0/1，done 计数 arm0=2/arm1=2/arm2=3/arm3=2/arm4=2 增长中，CPU/RSS 无失控。③ 429 观察(deepseek 轮新值)：arm0=149/arm1=132/arm2=155/arm3=134/arm4=145/arm5=20，gw_proxy retry 自愈，按 §2.2 不放大并发(默认 8 workers)。④ commit 546bf27153 已 push。下一步：等 predict 收口→eval_deepseek_6x500.sh→gen_report(已含模型身份核验节)自动生成。ERROR=0。
<!-- 🔴 2026-12-13 16:38 wake1880：用户令·换模型复跑(deepseek-v4-pro-cloud 6×500)启动完成。
① 保全核验：verify_preserve_1211_doubao6x500.py 输出 VERDICT=PRESERVED（修了脚本 bug：qiming_sessions 计数只查顶层、实为 per-case 子目录 1002 json；改为 os.walk 递归后全通过）。manifest 落 reports/preservation_1211_doubao6x500.json；trace tar 140.2MB sha256 前缀 f3a52662 与 MEMORY 一致。
② key 就位：providers.json 原只有 doubao(72 位 key, gateway agi-gateway.cxmt.com/cloud/v1)；实测同 key 调 deepseek-v4-pro-cloud 得 HTTP 200（backend deepseek-v4-pro-260813）；已加 providers.json[deepseek] 条目(model=deepseek-v4-pro-cloud 同 key 同网关)，不入库。
③ canary 6 臂各 1 题全过：arm0/2/3/4/5 分别产出 patch(1478/1503/1660/1419/1833B)，arm1(medium 慢 1577s) 产出 1655B。身份核验全过：arm0-4 modelInfo.id=deepseek-v4-pro-cloud(cline -m deepseek-v4-pro-cloud / prediction model_name_or_path=zhulong|zhulong-policy|cline-deepseek-v4-pro-cloud)，arm5 meta model=deepseek-v4-pro-cloud；无回退 doubao/glm。policy audit：arm2 deny=1/arm3 deny=4 均 plugin.ready=1，arm4 无 audit(0)。
④ preflight ALL PASS(arm2/3 policy 有 deny、arm4 无 policy)。config hash manifest reports/config_hash_1213_deepseek6x500.json：model=deepseek-v4-pro-cloud run_tag=1213_deepseek6x500 ✓。
⑤ 全量 6×500 已起跑(16:35)：arm0-4 workers=8、arm5 qiming shard 0/1，6 臂均 resume loaded 1 existing(跳过 canary 题)，pending 499/500 交叠 12 repos。⚠️ 429 观察：canary 期间已有 429(arm1=16/arm3=16/arm5=3 等，gw_proxy retry 自愈)；按 §2.2 不放大并发，用默认 8 workers，如实记录。
⑥ TODO(下一唤醒)：eval 收口后 gen_report_6way_doubao_pro_500.py 需新增「模型身份核验」节(每臂抽≥3 trace 显示 modelInfo.id=deepseek-v4-pro-cloud)，尚未加。下一步：等 predict 推进，监控 429。 -->
<!-- 📦 wake1871~wake1879 例行巡检心跳原文（doubao 6×500 全流程收口：arm5 eval 234 收口、6 臂 resolved 290/314/305/317/326/234、§六口径披露 3 节、trace 归档 133.7MB f3a52662、方案A 复核，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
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
PHASE:        Phase 10 · 五组并发评测并行：(A) deepseek-v4-pro SWE-bench 6×500（1213_deepseek6x500 运行中）· (B) qwen3.8-27b / kimi-k2.6 / glm-5.2 / deepseek-v4-flash 4 组 SWE-bench 6×500 已放量 · (C) TB doubao 6×89 已放全量（1214_doubao_tb6x89）
               已完成:       (A) 1211_doubao6x500 保全 PRESERVED · deepseek 6×500 canary/preflight/全量起跑 · gen_report 模型身份核验节 · quota 多轮枯竭+隔离+resume · 429 自适应回退三件套落地(adaptive_429_watcher.py / scan_rerun_queue.py / per-run_tag 状态)。(B) 报告精简规范(6way/10way 4 部分，54b62672a0 + 156272ba0c) · experiment_registry 更新 · 通用 launch_swebench_6x500_any_model.sh + launch/eval_terminalbench 脚本 + 4 harbor adapter 落地 · 修复 launch 脚本 PORT_BASE/RUN_TAG 参数错位 bug · 4 组 SWE-bench canary 全过 + 500 放量 · TB 6×89 全量放行 · 模型身份核验 5 key 全 HTTP 200 无回退。
                          当前动作:   五组并发巡检(deepseek 1213 + 4 组 SWE-bench + TB 89 全健康)。429 watcher 已转 daemon 常驻(6 run_tag 旁挂)。glm/1213/flash 429 重、qwen/TB 0 429，gw_proxy retry 自愈。
                           下一步:     各组推进 → deepseek 1213 收口后 scan_rerun_queue --apply 清 infra 触发 resume → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(4 部分精简 + 有效口径)→ 4 组新 SWE-bench 收口后 eval → TB 89 收口后 eval_terminalbench_6x89.sh → 各组 trace 归档。
                           阻塞:         无(五组 predict 运行中，glm/1213/flash 的 RPM 429 为 infra 限流，自愈中)。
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
