# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-15 07:5x wake2161：例行巡检(无新令，续 wake2160)。✅ 20 run_verified_full(8 zhulong+8 zhulong-policy+4 cline-patched)+4 qiming driver 全活(ppid=1)+3 TB harbor(arm0/1 resume+arm5 运行；arm2/3/4 已收口 89/89)+6 adaptive_429_watcher(ppid=1)+gw_proxy 全 UP。✅ 去重计数(均≤上限 ✓)：TB dedup=62/58/89/89/89/78 valid=4/4/17/21/23/21 pending=1/1/0/0/0/1(arm1 57→58、arm5 77→78 缓慢推进)；SWE-bench arm0-4(文件数==dedup case_id=repo__instance 无重复，均 ≤500 ✓)：1213=431/443/421/420/442(arm5=499，quota 403 死)、qwen=280/280/261/262/241(arm5=57)、kimi=307/316/365/290/327(arm5=120)、glm=342/305/340/338/312(arm5=99)、flash=305/310/340/356/330(arm5=93)。⚠️ 1213 quota：v2 helper attempt57 07:37 仍 HTTP 403 空 body 未恢复(arm0-4 driver 未死但无产出)。✅ adaptive 爬坡正常(全 0 新 429)：current=1213/10、qwen/10、kimi/10、glm/10、flash/1(429 压到 floor)、TB/6，mode=off(夜间)，last_ok=07:43 活跃。✅ 0 runaway、内存 362G 可用充裕。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。✅ git 本线干净。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2160 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2159 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 07:4x wake2159：例行巡检(无新令，续 wake2158)。✅ 20 run_verified_full(8 zhulong+8 zhulong-policy+4 cline-patched)+4 qiming driver 全活(ppid=1)+3 TB harbor(arm0/1 resume+arm5 运行；arm2/3/4 已收口 89/89)+6 adaptive_429_watcher+gw_proxy 全 UP。✅ 去重计数(均≤上限 ✓)：TB dedup=62/56/89/89/89/77 valid=4/4/17/21/23/21 pending=1/1/0/0/0/1(arm0 61→62、arm5 76→77 缓慢推进)；SWE-bench arm0-4(文件数==dedup case_id=repo__instance 无重复，均 ≤500 ✓)：1213=431/443/421/420/442(arm5=500 收口，quota 403 死)、qwen=278/277/260/261/240(arm5=56)、kimi=305/315/364/290/325(arm5=116)、glm=341/304/340/338/310(arm5=98)、flash=304/310/340/356/328(arm5=92)。⚠️ 1213 quota：v2 helper attempt56 07:27 仍 HTTP 403 空 body 未恢复(arm0-4 driver 未死但无产出)。✅ adaptive 并发爬坡正常(全 0 新 429 clean)：current=1213/10、qwen/10、kimi/10、glm/10、flash/7、TB/6，saturation 全 None 无锁，mode=off(夜间)，last_ok=07:32 活跃。✅ 0 runaway、内存 362G 可用充裕。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。✅ git 本线干净(脏文件全 submodule workdir + 别线 untracked)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2158 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2157 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2156 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2155 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2154 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2153 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 06:35 wake2153：重大修复(无新令，续 wake2152)。🔴 发现 TB arm0/arm1 harbor driver 卡死 7-8h(52/89 停摆)：multi-source-data-merger 题 verifier chown -R /logs/verifier(NFS bind) 挂死 → asyncio 900s 超时未杀子进程 → driver 死锁等 chown 子进程 + 累积 15+ 孤儿 docker exec/容器(0%cpu Up 6-15h)。🔧 修复：kill 卡死 driver+孤儿+陈旧容器 → harbor job resume 原地恢复(坑：harbor 默认无 job_name 则新建时间戳目录=fresh restart；正确姿势=往 config.json 补 job_name 字段再 resume，已写入)。✅ arm0/arm1 现 resume(completed=52 保留，重跑 running=1 multi-source + 36 pending；arm0 在 agent 阶段、arm1 已过 chown 进 verifier test.sh，NFS write OK 已恢复)。🔴 另发现 qwen arm1 driver(PID 3294740) 06:02:39 无 traceback 静默退出(272/500 merged 即停)→ 已按 arm0 env 重建重启(resume SKIP 272、pending=228 串行)。✅ 去重计数 TB dedup=52/52/89/89/88/75 valid=4/4/17/21/23/21 全≤89 ✓；SWE-bench arm0-4 ≤500 ✓(qwen=270/271/250/249/227、kimi=297/307/357/280/314、glm=334/296/334/329/304、flash=297/300/324/349/311、1213=431/443/421/420/442)。✅ 24 SWE-bench driver 全活(20 run_verified_full+4 qiming)+4 TB harbor(arm0/1 resume+arm4/5 运行)+6 watcher+36 gw_proxy。🔧 1213 quota 仍 403(helper attempt47 未恢复)。ERROR=0。WAITING=1(1213 quota + 5 组 predict 运行中)。 -->
<!-- 📦 wake2151 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 05:56 wake2152：例行巡检(无新令，续 wake2151)。✅ 24 predict driver 全活(20 run_verified_full + 4 qiming，ppid=1)+5 TB harbor(arm0/1/3/4/5 运行，arm2 收口退出)+6 adaptive_429_watcher(ppid=1)+40 gw_proxy UP。✅ 最新令 TB 计数 bug 持续 PASS(count_tb_progress.py)：dedup=52/52/89/89/86/75、valid=4/4/17/21/22/21、cap_fail=36/36/64/57/49/37、infra=12/12/8/11/15/17、全 ≤89 ✓。✅ SWE-bench 去重复核(arm0-4 去重键=case_id，均 ≤500 ✓)：1213=431/443/421/420/442/arm5=499(arm0-4 quota 403 死、arm5 收口)、qwen=269/271/250/249/227/arm5=52、kimi=297/307/356/279/314/arm5=101、glm=333/296/334/327/303/arm5=88、flash=296/300/324/348/309/arm5=81(4 组推进中，速率慢因 mode=off current=1)。🔧 deepseek 1213 quota：v2 helper(PID 1141528)每 10min 探测，05:47 attempt46 仍 HTTP 403 空 body 未恢复(arm0-4 死、arm5 收口 499)。⚠️ 429：TB 全 0 clean；1213 历史累计 arm0-5=4901/5381/5025/4418/5856/1532 无新增(臂死)。adaptive 并发：TB mode=work current=3 clean；qwen/kimi/glm/flash/1213 mode=off current=1 saturation=1。✅ 0 runaway、内存充裕。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2144~2150 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2140~2143 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2139 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2138 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2137 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2136 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 04:07 wake2135：例行巡检(无新令，续 wake2134)。✅ 24 predict driver 全活(20 run_verified_full + 4 qiming，ppid=1)+5 TB harbor 臂(arm2 已收口 89/89 退出，arm0/1/3/4/5 运行中)+6 adaptive_429_watcher(ppid=1)+gw_proxy 全 UP(37 进程)。✅ 最新令 TB 计数 bug 持续 PASS：dedup=52/52/89/80/75/70、valid=4/4/17/20/21/21、cap_fail=36/36/64/52/41/33、infra=12/12/8/8/13/16、全 ≤89 ✓(arm3 79→80、arm5 69→70)。✅ SWE-bench 去重复核(arm0-4 文件数==dedup 去重键 repo__instance、arm5=qiming 按 case 目录数，均 ≤500 ✓)：1213=431/443/421/420/442/arm5=500(arm0-4 quota 403 死、arm5 收口 500)、qwen=230/240/213/208/196/arm5=40、kimi=291/298/349/269/299/arm5=88、glm=319/283/321/317/291/arm5=75、flash=282/284/311/329/289/arm5=68(4 组推进中)。🔧 deepseek 1213 quota：v2 helper(PID 1141528 etime~5:50)每 10min 探测，03:57 attempt35 仍 HTTP 403 空 body 未恢复(arm0-4 死、arm5 收口 500)。✅ 0 runaway(RSS>30GB 全 pretrain 非本线)、内存充裕。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2134 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2133 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2132 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2131 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2130 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 03:0x wake2127：例行巡检(无新令，续 wake2126)。✅ 24 predict driver 全活(20 run_verified_full + 4 qiming，ppid=1)+6 TB harbor(ppid=1)+6 adaptive_429_watcher(ppid=1)+gw_proxy 全 UP(9100-9155)。✅ 最新令 TB 计数 bug 持续 PASS：dedup=52/52/87/75/74/66、valid=4/4/17/20/21/21、cap_fail=36/36/62/47/40/30、infra=12/12/8/8/13/15、全 ≤89 ✓。✅ SWE-bench 去重复核(arm0-4 文件数==dedup 去重键 repo__instance、arm5=qiming 按 case 目录数，均 ≤500 ✓)：1213=431/443/421/420/442/arm5=500(arm0-4 quota 403 死、arm5 收口)、qwen=227/233/205/201/183/arm5=38、kimi=288/292/346/258/293/arm5=79、glm=315/278/314/310/288/arm5=71、flash=264/274/303/322/281/arm5=63(4 组推进中)。🔧 deepseek 1213 quota：v2 helper(PID 1141528)每 10min 探测，02:57 attempt29 仍 HTTP 403 空 body 未恢复(arm0-4 死、arm5 收口 500)。✅ 0 runaway(>200%cpu/0 RSS>30GB)、内存 2015G 可用 367G 充裕。✅ inbox 无本线新令(RUN366=posttrain/.17 非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 03:02 wake2126：例行巡检(无新令，续 wake2125)。✅ 24 predict driver 全活(20 run_verified_full + 4 qiming，ppid=1)+6 TB harbor(ppid=1)+6 adaptive_429_watcher(ppid=1)+gw_proxy 全 UP(9100-9155，36 进程)。✅ 最新令 TB 计数 bug 持续 PASS：dedup=52/52/87/75/74/66、valid=4/4/17/20/21/21、cap_fail=36/36/62/47/40/30、infra=12/12/8/8/13/15、全 ≤89 ✓(arm4 73→74)。✅ SWE-bench 去重复核(arm0-4 文件数==dedup 去重键 repo__instance，均 ≤500 ✓；arm5=qiming 按 case 目录数)：1213=431/443/421/420/442/arm5=500(arm0-4 quota 403 死、arm5 收口)、qwen=225/233/205/200/181/arm5=39、kimi=288/292/345/257/290/arm5=78、glm=314/277/314/310/287/arm5=72、flash=262/272/302/322/281/arm5=63(4 组推进中)。🔧 deepseek 1213 quota：v2 helper(PID 1141528)每 10min 探测，02:57 attempt29 仍 HTTP 403 空 body 未恢复(arm0-4 死、arm5 收口 500)。✅ 0 runaway(>200%cpu/0 RSS>30GB)、内存 2015G 可用 369G 充裕。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 02:54 wake2125：例行巡检(无新令，续 wake2124)。✅ 24 predict driver 全活(20 run_verified_full + 4 qiming，ppid=1)+6 TB harbor(docker exec 运行中)+6 adaptive_429_watcher(ppid=1)+gw_proxy 全 UP(9100-9155)。✅ 最新令 TB 计数 bug 持续 PASS：dedup=52/52/87/75/73/66、valid=4/4/17/20/21/21、cap_fail=36/36/62/47/39/30、infra=12/12/8/8/13/15、全 ≤89 ✓(arm2 86→87、arm5 65→66)。✅ SWE-bench 去重复核(arm0-4 文件数==dedup 去重键 repo__instance，均 ≤500 ✓；arm5=qiming 目录 *.json 数)：1213=431/443/421/420/442/arm5=500(arm0-4 quota 403 死、arm5 收口)、qwen=225/232/203/198/180/arm5=37、kimi=287/292/345/255/288/arm5=77、glm=314/277/314/310/287/arm5=71、flash=259/271/302/321/280/arm5=62(4 组推进中)。🔧 deepseek 1213 quota：v2 helper(PID 1141528 etime 4:38)每 10min 探测，02:47 attempt28 仍 HTTP 403 空 body 未恢复(arm0-4 死、arm5 收口 500)。✅ 0 runaway(>200%cpu/0 RSS>30GB)、内存 2015G 可用 370G 充裕。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2122~2124 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2122~2124 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2122~2124 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2121 归档 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 02:18 wake2120：例行巡检(无新令，续 wake2119)。✅ 上轮修复的 2 个驱动持续健康：① flash arm5 qiming(KeyError 修复后)正常推进 [3/444] django-11740 预测中，无再崩(偶 429 token 额度，infra 自愈)；② kimi arm0 resume 正常 [469/500] 逐题 SKIP predicted + workers=1 pending=215 串行跑(无再 exit)。✅ 现在 20 run_verified_full + 4 qiming driver 全活(ppid=1)。✅ TB 计数 bug 持续 PASS：dedup=52/52/83/71/70/62、valid=4/4/16/19/20/20、cap_fail=36/36/60/44/37/29、infra=12/12/7/8/13/13、全 ≤89 ✓(arm3 valid17→19、arm4 20、arm5 20)。✅ SWE-bench 去重复核(files==dedup 去重键 repo__instance，均 ≤500 ✓)：1213=431/443/421/420/442/arm5=499(arm0-4 quota 403 死、arm5 收口，无变化)、qwen=218/226/197/193/168/arm5=36、kimi=285/286/344/247/283/arm5=71、glm=310/274/310/307/284/arm5=65、flash=240/261/297/317/275/arm5=58(4 组推进中)。🔧 deepseek 1213 quota：v2 helper(PID 1141528)每 10min 探测，02:07 attempt 24 仍 HTTP 403 空 body 未恢复(arm0-4 死、arm5 收口 499)。✅ 6 adaptive_429_watcher(ppid=1)+6 TB harbor(ppid=1)+gw_proxy 全 UP、0 runaway。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake 心跳原文 wake2119（例行巡检：修复 flash arm5 qiming KeyError + kimi arm0 驱动 exit 重启）→ daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake 心跳原文 wake2118 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake 心跳原文 wake2117 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake 心跳原文 wake2116 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake 心跳原文 wake2115 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake 心跳原文 wake2114 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake 心跳原文 wake2113 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake 心跳原文 wake2112 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake 心跳原文 wake2111 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake 心跳原文 wake2108 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake 心跳原文 wake2107 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake 心跳原文 wake2106 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake 心跳原文 wake2105 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake 心跳原文 ×7 条（wake2104~wake2098 例行巡检，无新令）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake 心跳原文 ×18 条（wake2095~wake2078 例行巡检，无新令）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake 心跳原文 ×2 条（已归档）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake 心跳原文 ×16 条（已归档）→ daily-memories-harness/2026-12-14.md -->
<!-- ✅ 2026-12-14 ~13:5x wake2047：用户令(最新·TB放全量+4组SWE-bench放行)执行完成。✅ 顺带复核该令第 4 条(SWE-bench 同类重复计数)：全组 *__*__*.json 文件数 == 去重 case_id 数(去重键=repo__instance)，即 arm×case 无重复，无跨轮/多文件虚高；1213 arm5 的 499(非 500)系 1 个 merged 文件(predictions_*.json 非 *__* 形式)不被 glob 计入，属正确去重。✅ 5 组并发健康：TB 6 harbor 臂(ppid=1)+4 SWE-bench 24 predict driver(ppid=1)+6 adaptive_429_watcher daemon 全活、gw_proxy 全 UP、0 runaway(高 CPU/RSS 全 pretrain 非本线)。📌 进度(实例计数 *__*__*.json 去重)：① 1213 deepseek arm0-5=431/443/421/420/442/499(arm5 收口；arm0-4 drivers 死 quota 403 硬枯竭，helper PID 4121731 每 10min 重试，attempt 5 于 19:04:51 仍 HTTP 403 空 body 未恢复)。② qwen=82/98/84/63/58/11。③ kimi=151/187/231/115/154/28。④ glm=202/146/215/214/171/22。⑤ flash=107/145/157/165/150/23。✅ 判据复核：TB ≤89 ✓、SWE-bench ≤500 ✓。✅ 429 计数：1213 arm0-5=4901/5381/5025/4418/5856/1532(无新增)；qwen=1、kimi=6481、glm=12531、flash=11466、TB=0。✅ adaptive 并发：qwen=3/TB=3(clean)；kimi/glm/flash/1213 current=1 mode=off saturation=1(429 限流中，靠 retry+resume 收口)。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。下一步：quota 恢复 → helper 自动重启 1213 6 臂 resume → 收口后 scan_rerun_queue --apply 清 infra → eval_deepseek_6x500.sh → gen_report(4 部分精简+有效口径)→ 4 组新 SWE-bench 收口 eval → TB 收口 eval_terminalbench。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake 心跳原文 ×12 条（已归档）→ daily-memories-harness/2026-12-14.md -->
<!-- ✅ 2026-12-14 ~13:5x wake2047：用户令(最新·TB放全量+4组SWE-bench放行)执行完成。① 发现两 launch 脚本非子命令参数解析 bug(PORT_BASE/RUN_TAG 从 $3/$4 读而非 $2/$3，full launch 会错位)——TB+SWE-bench 两脚本均改用 case 修正(无子命令时 MODEL=$1 PORT_BASE=$2 RUN_TAG=$3)，已 commit。② TB 6×89 全量已放：6 harbor 臂(arm0-5) jobs_arm*_1214_doubao_tb6x89 起跑，gw_proxy 9150-9155 重建。③ SWE-bench 4 组已放：qwen3.8-27b(9110,workers8)、kimi-k2.6-cloud(9120,8)、glm-5.2(9130,8)、deepseek-v4-flash(9140,workers4 因429最重)。④ 模型身份核验 PASS：cline -m 统计 = qwen3.8-27b×40 / kimi×40 / glm×40 / deepseek-v4-flash×20 / deepseek-v4-pro-cloud×10(1213) / doubao×12(TB)，无回退。⑤ 5 key 全 HTTP 200 已验证。⑥ deepseek 1213 继续跑未停(arm0-5 total/real=237/129、242/118、224/133、224/122、234/99、44/10)。⚠️ 429 累计 arm0-5=4075/4475/4171/3561/4791/987。✅ 无 runaway(0 >200%cpu/0 RSS>30GB)。下一步：巡检 5 组并发(尤其 flash 429)→ 各组 canary 首题 identity 复核 → deepseek 1213 收口后 eval。ERROR=0。WAITING=1(5 组 predict 运行中)。
<!-- 📦 wake 心跳原文 ×5 条（已归档）→ daily-memories-harness/2026-12-14.md -->
<!-- ✅ 2026-12-14 09:52 wake2028：例行巡检(无新令，续 wake2027)。✅ 6 predict driver 全活(ppid=1，etime~2h42m：5 run_verified_full workers=8 + 1 run_qiming_predict shard0 num-shards=1)+6 gw_proxy 全 UP(9100-9105)。✅ bun cline 26 进程全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm，另有 2 条 -m agi 为辅助)。✅ 预测计数 arm0-4 total/real(>800B)=222/122、186/102、223/126、215/113、207/82，arm5=26/5(wake2027 217/122、180/102、218/126、210/113、202/82、arm5 25/5；~7min 净 total +5/+6/+5/+5/+5/+1、real 全 0 增长 → 新产出仍为 429 quota 伪 patch)。⚠️ RPM 429 持续：gw_proxy 429 log 行 arm0-5=2637/2557/2686/1961/2857/454(新增 ~80/95/79/74/78/16)，gw_proxy retry 自愈，非 quota 耗尽。✅ arm5 qiming 推进中：django-10880(09:47)→django-10554(09:37)→django-10097(09:27)，django 段逐题推进，已远离 astropy 大 token 段。✅ config hash model=deepseek-v4-pro-cloud run_tag=1213_deepseek6x500 ✓。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。✅ git fetch 后 ahead/behind=0/0，本线 0 自身改动(脏文件全 submodule workdir + 别线 untracked)。✅ 无 runaway(0 harness 进程 >200%cpu/0 RSS>30GB)。下一步：监控 6 臂收口(arm5 最慢)→eval_deepseek_6x500.sh(剥离 429 伪 patch)→gen_report(含模型身份核验节)→trace 归档。BLOCKED=无。ERROR=0。WAITING=1(predict running)。 -->
<!-- 📦 wake 心跳原文 ×31 条（已归档）→ daily-memories-harness/2026-12-14.md -->
<!-- ✅ 2026-12-14 04:19 wake1985：例行巡检(无新令，续 wake1984)。✅ 6 predict driver 全活(ppid=1，etime~2h14m，0%cpu/~29-32MB：5 run_verified_full workers=8 + 1 run_qiming_predict shard0 num-shards=1)。✅ bun cline 全 -m deepseek-v4-pro-cloud(33 进程，0 回退 doubao/glm)。✅ pred json arm0-5 inst=131/115/123/126/119/14(real>800B=91/75/96/91/62/2；wake1984 131/113/123/126/116/14，~5min 净 0/+2/0/0/+3/0)。⚠️ RPM 429 限流持续：gw_proxy 429 arm0-5=2532/1783/2807/2716/2395/489(wake1984 2412/1750/2691/2583/2294/472，~5min 新增 ~120/33/116/133/101/17)，gw_proxy retry 自愈，非 quota 耗尽。⚠️ arm5 qiming 仍卡 astropy 大 token：现 [12/497] astropy-14539，逐题 wall 360~1140s 后 429「当前请求额度已用完」(tok_in 232k~561k/题 token 配额非 RPM)，14 实例 real 仅 2(12907/13033)+12 stub/empty，持续无新 real。⚠️ arm0-4 逐题 wall 常触 1800s 超时上限(deepseek thinking 慢+RPM 429 retry 累积)，patch-produced 占比尚可、偶有 quota-blocked(arm1)。✅ 旧实验 1211_doubao6x500 只读完好(verdict=PRESERVED)。✅ config hash model=deepseek-v4-pro-cloud run_tag=1213_deepseek6x500 ✓。✅ inbox 无新令(RUN366=posttrain/.17 非本线)。✅ git behind/ahead=0/0，本线 0 自身改动(脏文件全 submodule workdir + 别线 untracked；RSS>30GB 进程全 pretrain 非本线)。✅ 无 runaway(0 harness 进程 >200%cpu/0 RSS>30GB)。结论：健康运行，arm5 astropy 持续 token 配额 429 属 infra(铁律2)，eval 阶段剥离 429 伪 patch。下一步：监控 6 臂收口(arm5 最慢，卡 astropy 段) → eval_deepseek_6x500.sh(剥离 429 伪 patch) → gen_report(含模型身份核验节) → trace 归档。BLOCKED=无(arm5 astropy 429 记 infra)。ERROR=0。 -->
<!-- 📦 wake 心跳原文 ×25 条（已归档）→ daily-memories-harness/2026-12-13~2026-12-14.md -->
<!-- ✅ 2026-12-13 10:12 wake1851：例行巡检(无新令；方案A 早已落地无需重做)。eval 健康推进——arm0 已收口(290/500=58.0%, failed=210, infra=0, rc=0)。arm1(zhulong none medium) eval 运行中：已判 267/500(report.json 计数，较 wake1850 的 230 前进 37，当前 matplotlib 段，8 workers)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_1 matplotlib 实例)。run_evaluation(3427891 ppid=3427888, rss~306MB/cpu3.4% 健康, etime 21:4x)。predict 进程全退(3000/3000 收口)。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：eval 侧 docker 低占用无失控；高 CPU/RSS 全 pretrain 非本线。git behind/ahead=0/0。ERROR=0。下一步：eval 继续 arm1→2→3→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- 📦 wake 心跳原文 ×36 条（已归档）→ daily-memories-harness/2026-12-12~2026-12-13.md -->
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
                                          当前动作:   五组并发巡检(deepseek 1213 + 4 组 SWE-bench + TB 89)。20 run_verified_full(8 zhulong+8 zhulong-policy+4 cline-patched)+4 qiming driver 全活+3 TB harbor(arm0/1 resume+arm5 运行；arm2/3/4 已收口 89/89)+6 watcher+gw_proxy 全 UP。去重计数(均≤上限 ✓)：TB dedup=62/56/89/89/89/77 valid=4/4/17/21/23/21；SWE-bench arm0-4(文件数==dedup case_id=repo__instance，≤500 ✓)：1213=431/443/421/420/442、qwen=278/277/260/261/240、kimi=305/315/364/290/325、glm=341/304/340/338/310、flash=304/310/340/356/328。429：全 0 新 429 clean；1213 quota 403 硬枯竭(helper attempt56 07:27 未恢复，arm0-4 driver 未死但无产出)；adaptive 并发 current=1213/10、qwen/10、kimi/10、glm/10、flash/7、TB/6、saturation 全 None 无锁爬坡正常。
                                         下一步:     各组推进 → 监控 adaptive 并发爬坡(找最优) + TB arm0/arm1 resume(multi-source verifier 是否再挂) → deepseek 1213 quota 恢复后 v2 helper 自动重启 6 臂 → arm0-4 收口后 scan_rerun_queue --apply 清 infra → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(4 部分精简+有效口径)→ 4 组新 SWE-bench 收口后 eval → TB 89 收口后 eval_terminalbench_6x89.sh → 各组 trace 归档。
                                         阻塞:         1213 deepseek-v4-pro quota 403 硬枯竭(等待恢复，v2 helper 自动重试中)；其余 5 组 predict 运行中(RPM 429 为 infra 限流，自愈中)。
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

<!-- 📦 wake 心跳原文 ×1 条（已归档）→ daily-memories-harness/2026-12-13.md -->
