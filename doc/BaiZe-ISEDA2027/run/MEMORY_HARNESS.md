# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-14 ~20:12 wake2077：例行巡检(无新令，续 wake2076)。✅ TB 计数 bug(最新令)持续 PASS：count_tb_progress.py 去重计数 arm0-5 dedup=43/41/51/38/36/27、valid=4/4/12/12/13/6、cap_fail=29/28/37/23/16/13、infra=10/9/2/3/7/8、pending=1，全 ≤89 ✓ 无 OVER。✅ SWE-bench 去重复核(instance_id 去重键)：全组 dedup==files 无跨轮/多文件虚高——1213=431/443/421/420/442/499(arm5 收口；arm0-4 drivers 死 quota 403 硬枯竭，helper PID 4121731 每 10min 重试 attempt11 于 20:04:54 仍 403 空 body 未恢复，恢复 ETA~21:01)、qwen=94/112/92/78/68/13、kimi=205/229/263/166/193/33、glm=247/196/255/254/213/27、flash=119/162/194/210/168/26。✅ 判据：TB ≤89、SWE-bench ≤500 ✓。✅ 进程健康：6 TB harbor(ppid=1)+4 组 SWE-bench predict driver(zhulong×8/policy×8/cline×8 + qiming arm5)+6 adaptive_429_watcher+gw_proxy 全 UP、0 runaway、mem avail 373G。⚠️ 429 adaptive：qwen=3(work)/TB=3(work)/kimi=1(off,sat=1)/glm=1(off)/flash=1(off)/1213=1(off)；1213 arm0-5=4901/5381/5025/4418/5856/1532(无新增，drivers 死)、kimi/glm/flash RPM 限流(retry+resume)、qwen=1、TB=0。✅ inbox 无本线新令(RUN366=posttrain/.17 非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2076 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2075 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- ✅ 2026-12-14 ~19:53 wake2075：例行巡检(无新令，续 wake2074)。✅ TB 计数 bug 持续 PASS：arm0-5 dedup=41/37/46/37/34/26、valid=4/3/11/12/12/6，全 ≤89 ✓ 无 OVER。📌 SWE-bench 去重实例计数：① 1213 deepseek=431/443/421/420/442/499(arm5 收口；arm0-4 drivers 死 quota 403 硬枯竭，helper attempt10 于 19:54:54 仍 403 空 body，恢复 ETA ~21:01)。② qwen=91/109/91/75/66/12。③ kimi=193/219/257/152/185/32。④ glm=237/191/244/246/203/26。⑤ flash=115/156/183/201/163/25。✅ 判据：TB ≤89、SWE-bench ≤500 ✓。✅ 进程健康：6 TB harbor(ppid=1)+4 组 SWE-bench predict driver+6 adaptive_429_watcher+gw_proxy 全 UP、0 runaway、mem avail 377G。⚠️ 429：1213 arm0-5=4901/5381/5025/4418/5856/1532(无新增)、kimi/glm/flash RPM 限流(retry+resume)、qwen=1、TB=0。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-14 ~19:46 wake2074：例行巡检(无新令，续 wake2073)。✅ TB 计数 bug 持续 PASS：arm0-5 dedup=41/36/46/36/33/25、valid=4/3/11/11/11/6，全 ≤89 ✓ 无 OVER。📌 SWE-bench 去重实例计数：① 1213 deepseek=431/443/421/420/442/499(arm5 收口；arm0-4 drivers 死 quota 403 硬枯竭，helper attempt8 于 19:34:54 仍 403 空 body，恢复 ETA ~21:01)。② qwen=91/105/87/70/63/12。③ kimi=183/214/254/139/171/31。④ glm=227/177/237/238/194/25。⑤ flash=113/156/175/192/158/25。✅ 判据：TB ≤89、SWE-bench ≤500 ✓。✅ 进程健康：6 TB harbor(ppid=1)+20 run_verified_full(15×w8 qwen/kimi/glm + 5×w4 flash)+4 run_qiming(arm5)+6 adaptive_429_watcher 全活、gw_proxy 全 UP(11 端口 403=alive)。✅ 无 runaway(0 高 CPU/RSS 本线进程)、mem avail 370G。⚠️ 429：1213 arm0-5=4901/5381/5025/4418/5856/1532(无新增，drivers 死)、kimi/glm/flash RPM 限流中(retry+resume 收口)、qwen=1、TB=0。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。下一步：quota 恢复(~21:01) → helper 自动重启 1213 resume → 收口后 scan_rerun_queue --apply → eval_deepseek_6x500.sh → gen_report(4 部分精简+有效口径) → 4 组 SWE-bench 收口 eval → TB 收口 eval_terminalbench。ERROR=0。WAITING=1(1213 quota 硬枯竭等待 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2073 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2072 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2071 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2070 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2069 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2068 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2067 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2066 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2065 / wake2064 / wake2063 例行巡检心跳原文（1213 quota 403 硬枯竭 + helper 自动重启 / TB 计数 bug 修复终验）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2062 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2061 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2058 / wake2059 例行巡检 + TB 计数 bug 交付原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2056 / wake2057 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2054 / wake2055 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2053 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2048~wake2052 例行巡检心跳原文（有效口径三标计数，16:2x 归档收缩）→ daily-memories-harness/2026-12-14.md -->
<!-- ✅ 2026-12-14 ~13:5x wake2047：用户令(最新·TB放全量+4组SWE-bench放行)执行完成。✅ 顺带复核该令第 4 条(SWE-bench 同类重复计数)：全组 *__*__*.json 文件数 == 去重 case_id 数(去重键=repo__instance)，即 arm×case 无重复，无跨轮/多文件虚高；1213 arm5 的 499(非 500)系 1 个 merged 文件(predictions_*.json 非 *__* 形式)不被 glob 计入，属正确去重。✅ 5 组并发健康：TB 6 harbor 臂(ppid=1)+4 SWE-bench 24 predict driver(ppid=1)+6 adaptive_429_watcher daemon 全活、gw_proxy 全 UP、0 runaway(高 CPU/RSS 全 pretrain 非本线)。📌 进度(实例计数 *__*__*.json 去重)：① 1213 deepseek arm0-5=431/443/421/420/442/499(arm5 收口；arm0-4 drivers 死 quota 403 硬枯竭，helper PID 4121731 每 10min 重试，attempt 5 于 19:04:51 仍 HTTP 403 空 body 未恢复)。② qwen=82/98/84/63/58/11。③ kimi=151/187/231/115/154/28。④ glm=202/146/215/214/171/22。⑤ flash=107/145/157/165/150/23。✅ 判据复核：TB ≤89 ✓、SWE-bench ≤500 ✓。✅ 429 计数：1213 arm0-5=4901/5381/5025/4418/5856/1532(无新增)；qwen=1、kimi=6481、glm=12531、flash=11466、TB=0。✅ adaptive 并发：qwen=3/TB=3(clean)；kimi/glm/flash/1213 current=1 mode=off saturation=1(429 限流中，靠 retry+resume 收口)。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。下一步：quota 恢复 → helper 自动重启 1213 6 臂 resume → 收口后 scan_rerun_queue --apply 清 infra → eval_deepseek_6x500.sh → gen_report(4 部分精简+有效口径)→ 4 组新 SWE-bench 收口 eval → TB 收口 eval_terminalbench。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2069 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2068 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2067 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2066 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2065 / wake2064 / wake2063 例行巡检心跳原文（1213 quota 403 硬枯竭 + helper 自动重启 / TB 计数 bug 修复终验）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2062 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2061 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2058 / wake2059 例行巡检 + TB 计数 bug 交付原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2056 / wake2057 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2054 / wake2055 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2053 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2048~wake2052 例行巡检心跳原文（有效口径三标计数，16:2x 归档收缩）→ daily-memories-harness/2026-12-14.md -->
<!-- ✅ 2026-12-14 ~13:5x wake2047：用户令(最新·TB放全量+4组SWE-bench放行)执行完成。① 发现两 launch 脚本非子命令参数解析 bug(PORT_BASE/RUN_TAG 从 $3/$4 读而非 $2/$3，full launch 会错位)——TB+SWE-bench 两脚本均改用 case 修正(无子命令时 MODEL=$1 PORT_BASE=$2 RUN_TAG=$3)，已 commit。② TB 6×89 全量已放：6 harbor 臂(arm0-5) jobs_arm*_1214_doubao_tb6x89 起跑，gw_proxy 9150-9155 重建。③ SWE-bench 4 组已放：qwen3.8-27b(9110,workers8)、kimi-k2.6-cloud(9120,8)、glm-5.2(9130,8)、deepseek-v4-flash(9140,workers4 因429最重)。④ 模型身份核验 PASS：cline -m 统计 = qwen3.8-27b×40 / kimi×40 / glm×40 / deepseek-v4-flash×20 / deepseek-v4-pro-cloud×10(1213) / doubao×12(TB)，无回退。⑤ 5 key 全 HTTP 200 已验证。⑥ deepseek 1213 继续跑未停(arm0-5 total/real=237/129、242/118、224/133、224/122、234/99、44/10)。⚠️ 429 累计 arm0-5=4075/4475/4171/3561/4791/987。✅ 无 runaway(0 >200%cpu/0 RSS>30GB)。下一步：巡检 5 组并发(尤其 flash 429)→ 各组 canary 首题 identity 复核 → deepseek 1213 收口后 eval。ERROR=0。WAITING=1(5 组 predict 运行中)。
<!-- 📦 wake2045~wake2046 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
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
<!-- 📦 wake1880/wake1881 心跳原文（换模型复跑 deepseek 6×500 启动完成）→ daily-memories-harness/2026-12-13.md -->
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
               已完成:       (A) 1211_doubao6x500 保全 PRESERVED · deepseek 6×500 canary/preflight/全量起跑 · gen_report 模型身份核验节 · quota 多轮枯竭+隔离+resume · 429 自适应回退三件套落地(adaptive_429_watcher.py / scan_rerun_queue.py / per-run_tag 状态)。(B) 报告精简规范(6way/10way 4 部分，54b62672a0 + 156272ba0c) · experiment_registry 更新 · 通用 launch_swebench_6x500_any_model.sh + launch/eval_terminalbench 脚本 + 4 harbor adapter 落地 · 修复 launch 脚本 PORT_BASE/RUN_TAG 参数错位 bug · 4 组 SWE-bench canary 全过 + 500 放量 · TB 6×89 全量放行 · 模型身份核验 5 key 全 HTTP 200 无回退。✅ TB 计数 bug 修复(2026-12-14 最新令)：count_tb_progress.py 去重计数(只认全量轮 task_name) + status/eval 脚本只认全量轮 task_name 去重 + SWE-bench arm×case_id 去重复核(文件数==去重 case_id，无虚高)，判据 dedup/valid ≤89、SWE-bench ≤500。
                              当前动作:   五组并发巡检(deepseek 1213 + 4 组 SWE-bench + TB 89 全健康)。本轮 done(去重实例计数)：1213=431/443/421/420/442/arm5=499(quota 403 硬枯竭 drivers 全死，helper 每10min 重试 attempt10 于19:54:54 仍403 空 body 未恢复，ETA~21:01)、qwen=93/110/92/78/66/12、kimi=202/228/263/159/192/33、glm=242/194/251/250/208/27、flash=116/159/190/206/165/26、TB dedup=41/41/50/38/36/26(valid 4/4/12/12/13/6，恒≤89 ✓)。429 watcher：qwen(429=1)/TB(429=0) clean、kimi/glm/flash 限流(RPM，靠 retry+resume 收口)。
                              下一步:     各组推进 → deepseek 1213 quota 恢复后 helper 自动重启 6 臂 resume → arm0-4 收口后 scan_rerun_queue --apply 清 infra 触发 resume → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(4 部分精简 + 有效口径)→ 4 组新 SWE-bench 收口后 eval → TB 89 收口后 eval_terminalbench_6x89.sh(已修去重判分)→ 各组 trace 归档。
                             阻塞:         1213 deepseek-v4-pro quota 403 硬枯竭(等待恢复，helper 自动重试中)；其余 5 组 predict 运行中(RPM 429 为 infra 限流，自愈中)。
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
