# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

> 🔴 **用户令 · 2026-12-16 08:2x（最高优先）· 本机 ops 中继：若不在 → 拉起来**（详见 `BAIZE_HARNESS_TASK.md` 顶部）：`pgrep -af baize_ops_relay.sh` 看本机 relay 在不在；不在则 `setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &` 拉起（⚠️ 同机只留一个实例，先 `pgrep -af relay` 看别的线是否已起；`STATE` 写死 `.last_run_id.17` 起前先 cat）；已在则确认健康。记录到本 MEMORY 顶部 + daily。**背景**：relay 自 12-12 01:44 RUN 366 后 4 天无回执。

WAITING: 1
<!-- ✅ 2026-12-16 10:3x wake2271：例行巡检(无新令，续 wake2270)。RCA(最高优先令)已收口不动。inbox 无本线新令(RUN366/365=posttrain/.29 只读，已处理)。✅ 本机 ops relay 健康(PID 3007041, ppid=1, etime 11d18h)。✅ 5 组 predict 全活(23 run_verified_full+5 qiming+6 adaptive watcher+gw_proxy 全活)、0 harness runaway(高 RSS 55-59GB/高 CPU 全 pretrain_launcher 别线不碰)、内存 327G 可用、load 34.5(主 pretrain)。📊 进度(总文件，arm0-4+arm5)：1213=489/492/460/455/459·497、qwen=394/400/366/372/409·114、kimi=449/460/501/450/499·247、glm=439/411/442/437/415·233、flash=246/254/415/419/491·235。kimi arm2=501 真收口(driver 04:36 退出)；kimi arm4=499、1213 arm0/1=489/492 接近收口。adaptive：1213/qwen/kimi/glm=4 clean、flash=3(last_429 10:03 后 1→3 爬坡中)、TB=4(0 收口)。无组 6 臂全收口→本轮不触发 eval。下一步：任一组 6 臂收口(0 infra)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- 📦 wake2270 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- ✅ 2026-12-16 10:2x wake2270：例行巡检(无新令，续 wake2269)。RCA(最高优先令)已收口不动。inbox 无本线新令(RUN366=posttrain 只读，last_run_id=366 已处理)。✅ 本机 ops relay 健康(PID 3007041, ppid=1, etime 11d17h)。✅ 5 组 predict 全活(24 run_verified_full ppid=1+5 qiming+6 adaptive watcher+gw_proxy 全活，各臂 mtime 新鲜非卡死)、0 harness runaway(高 RSS>50GB/高 CPU 全 pretrain_launcher 别线不碰)、内存 324G 可用、load 34(主 pretrain)。📊 进度(有效/总/infra空壳，arm0-4+arm5)：1213=312/486/112·325/489/106·310/459/107·282/453/116·278/458/87·(arm5 496)、qwen=183/393/109·186/398/84·228/366/91·235/372/102·255/407/84·(arm5 114)、kimi=435/447/0·297/460/115·496/500/0·344/450/80·473/498/0·(arm5 247)、glm=218/438/198·233/411/151·232/441/183·224/437/192·226/415/175·(arm5 233)、flash=217/245/20·222/253/18·362/412/40·357/418/41·473/490/8·(arm5 235)。kimi arm2=496/500/0 真收口(0 infra)；kimi arm4=473/498/0 接近收口。adaptive：1213/qwen/kimi/glm=4 clean、flash=1(last_429 10:03 仍限流 cur=1)、TB=4(0 收口)。无组 6 臂全收口→本轮不触发 eval。下一步：任一组 6 臂收口(0 infra)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 10:2x wake2269：例行巡检(无新令，续 wake2268)。RCA(最高优先令)已收口不动。inbox 无本线新令(RUN366=posttrain 只读，last_run_id=366 已处理)。✅ 本机 ops relay 健康(PID 3007041, ppid=1, etime 11d16h)。✅ 5 组 predict 全活(24 run_verified_full ppid=1+5 qiming+6 adaptive watcher+gw_proxy 全活，各臂 mtime 10:0x-10:1x 新鲜非卡死)、0 harness runaway(高 RSS>50GB/高 CPU 全 pretrain_launcher 别线不碰)、内存 324G 可用、load 32(主 pretrain)。📊 进度(有效/总/infra空壳，arm0-4+arm5)：1213=309/483/112·322/486/106·309/458/107·280/451/116·276/456/87·(359/496/8)、qwen=183/393/109·186/398/84·228/366/91·235/372/102·254/406/84·(110/113/3)、kimi=431/442/0·294/457/115·496/500/0·343/449/80·473/498/0·(213/245/32)、glm=218/438/198·233/410/151·232/441/183·223/436/192·225/414/175·(213/233/20)、flash=217/245/20·220/251/18·361/411/40·357/418/41·473/490/8·(186/234/13)。kimi arm2=496/500/0 真收口(0 infra，driver 04:36 退出)；kimi arm4=473/498/0 接近收口。adaptive：1213/qwen/kimi/glm=4 clean、flash=1(last_429 10:03 仍限流 cur=1)、TB=4(0 收口)。无组 6 臂全收口→本轮不触发 eval。下一步：任一组 6 臂收口(0 infra)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- 📦 wake2268 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2266 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- ✅ 2026-12-16 09:4x wake2265：例行巡检(无新令，续 wake2264)。RCA(最高优先令)已收口不动。inbox 无本线新令(RUN366/365/364=posttrain/.17/.29 只读)。✅ 本机 ops relay 健康(PID 3007041, ppid=1)。✅ 5 组 predict 全活(31 proc: run_verified_full+qiming+adaptive watcher+gw_proxy 全活)、0 harness runaway(高 RSS>50GB 全 pretrain_launcher 别线不碰，0 CPU>8000%)、内存 326G 可用、load 36(主 pretrain)。📊 进度(有效=model_patch非空/总case，arm0-4+arm5)：1213=302/476·314/478·308/457·274/445·271/451·(356/496)、qwen=182/392·185/397·227/365·233/370·254/406·(109/112)、kimi=418/429·290/453·496/500·340/446·468/493·(209/241)、glm=216/436·232/409·231/439·221/434·223/412·(211/230)、flash=215/241·217/245·358/406·354/413·470/486·(184/232)。kimi arm2=496/500 最接近收口。infra 空 patch(distinct)存量：1213=217/qwen=178/kimi=160/glm=280/flash=112。adaptive：1213/qwen/kimi/glm=4 clean、flash=1(429_total=33446, last_429 09:46 仍限流)、TB=4(0 收口)。无组 6 臂全收口→本轮不触发 eval。下一步：任一组 6 臂收口(0 infra)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 09:4x wake2264：例行巡检(无新令，续 wake2263)。RCA(最高优先令)已收口不动。inbox 无本线新令(RUN366=posttrain 只读)。✅ 本机 ops relay 健康(PID 3007041, ppid=1)。✅ 5 组 predict 全活(24 run_verified_full predict ppid=1+5 qiming+6 adaptive watcher+gw_proxy 全活)、0 harness runaway(高 RSS>50GB 全 pretrain_launcher 别线，0 CPU>8000%)、内存 326G 可用、load 35(主 pretrain)。📊 进度(总文件，arm0-4+arm5)：1213=476/478/457/446/451·497、qwen=391/398/365/370/406·112、kimi=423/453/501/446/493·241、glm=435/408/439/433/412·229、flash=241/245/406/413/486·232。kimi arm2=501 已真收口(其余臂在跑)。flash arm0/1 重跑中(241/245)。adaptive：1213/qwen/kimi/glm=4 clean、flash=1(429_total=33386, last_429 09:42 仍限流)、TB=4(0 收口)。rerun_queue 各 3 条 pending。无组 6 臂全收口→本轮不触发 eval。下一步：任一组 6 臂收口(0 infra)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- 📦 wake2263 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2261 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2259 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2260 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2257 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- ✅ 2026-12-16 06:42 wake2256：例行巡检(无新令，续 wake2255)。RCA(最高优先令)已收口不动。inbox 无本线新令(RUN366/365/364=posttrain/.17/.29 只读)。✅ 5 组 predict 全活(24 run_verified_full ppid=1+5 qiming+6 adaptive watcher+gw_proxy 全活)，0 harness runaway、内存 325G 可用、load 34(主 pretrain)。📊 进度(有效/总，arm0-4+arm5)：1213=285/442·300/450·294/428·263/418·258/427·(350/496)、qwen=171/379·173/384·219/357·224/361·239/390·(100/103)、kimi=378/489·277/439·496/500·322/428·392/417·(203/228)、glm=205/425·219/396·219/427·211/423·208/397·(201/219)、flash=209/217·208/221·333/363·336/376·447/477·(169/214)。kimi arm2 真收口(496/500)。glm infra 空壳≈900 存量最重、收口时必 --apply。adaptive：1213/qwen/kimi/glm=10 clean、flash=3(429 last_429 06:08、cur 恢复至 3 爬坡中)、TB=10(0 收口)。无组全收口→本轮不触发 eval。下一步：任一组 6 臂收口(0 infra)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 06:36 wake2255：例行巡检(无新令，续 wake2254)。RCA(最高优先令)已收口不动。inbox 无本线新令(RUN366/365/364=posttrain/.17/.29 只读)。✅ 5 组 predict 全活(24 run_verified_full ppid=1+5 qiming+6 adaptive watcher+39 gw_proxy)，0 harness runaway(高CPU/RSS全pretrain别线)、内存 331G 可用、load 33(主pretrain)。📊 非空(>1k)patch 进度 arm0-4+arm5：1213=271/291/285/252/231·93、qwen=166/169/211/217/210·84、kimi=361/274/472/319/364·174、glm=202/216/217/210/197·159、flash=186/185/322/319/346·127。kimi arm2 真收口(500/496/0)。infra 空壳存量 1213=467/qwen=473/kimi=321/glm=917/flash=73(DRY RUN 待收口 --apply)。adaptive：1213/qwen/kimi/glm=10 clean、flash=1(429 仍限流)、TB=10(0)。无组全收口→本轮不触发 eval。下一步：任一组 6 臂收口(0 infra)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 06:3x wake2254：例行巡检(无新令，续 wake2253)。RCA(最高优先令)已收口不动。inbox 无本线新令(RUN366/365/364 均非本线只读)。✅ 5 组 predict 全活推进(24 run_verified_full ppid=1+5 qiming+6 adaptive watcher+gw_proxy 全活)，各臂 mtime 新鲜非卡死。📊 进度(总/有效/infra，arm0-4+arm5 总数)：1213=441/284/97·447/297/92·427/293/93·417/262/102·423/254/76·(496)、qwen=379/171/109·384/173/84·357/219/91·360/223/102·388/237/84·(103)、kimi=489/378/101·437/275/115·500/496/0·427/321/80·412/387/0·(227)、glm=423/203/198·395/218/151·427/219/183·422/210/192·396/207/175·(219)、flash=216/208/0·221/208/0·360/330/20·374/334/20·471/441/21·(212)。kimi arm2 已真收口(500/496/0)。adaptive：1213/qwen/kimi/glm=10 clean、flash=2(429 last_429 06:08、cur 1→2 恢复中)、TB=10(0)。0 runaway、内存 332G 可用、load 37(主 pretrain)。下一步：任一组 6 臂收口(0 infra)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- 📦 wake2253 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2252/wake2251 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2250/wake2249 心跳原文（例行巡检，无新令）→ daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2247 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2246 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- ✅ 2026-12-16 05:2x wake2246：例行巡检(无新令)+修复 flash arm0/arm1 假收口。RCA(最高优先令)已收口不动。inbox 无本线新令(RUN366/365/364 均非本线)。🔧 发现 flash arm0(05:03 merged 500/500)、arm1(04:35 merged 500/500)两 driver 收口退出，但其中 290/285 个是 0-token infra 空壳(model_patch 空、无 usage)——scan_rerun_queue 检出 arm0=290/arm1=285，非 wake2245 误判的「真实小 patch」。处置：scan_rerun_queue --apply 删 575 空壳 + 重启两 driver(arm0 PID 2340551/arm1 2340552，adaptive 读 flash=1 故 serial，pending 290/285 重跑中)。✅ kimi arm2(500, 496 有效, 0 infra)真收口干净。✅ 5 组 predict 全活推进(有效=model_patch非空/总case，均≤500)：1213=272/282/286/246/247(429/432/420/401/415,arm5=497)、qwen=167/169/214/221/234(375/380/352/358/384,arm5=100)、kimi=370/270/496/315/373(481/432/500/421/489,arm5=218)、glm=200/212/215/209/201(420/389/423/420/390,arm5=213)、flash=202/202/314/310/418(arm0/1 重跑中,arm2/3/4 344/350/448,arm5=199)。⚠ infra 空壳存量：1213=465/qwen=473/kimi=412/glm=916/flash=647(575已删)——各臂 driver 收口时需 --apply+重启清残留。✅ 25 driver+5 qiming+6 adaptive watcher+gw_proxy 全活；0 runaway、内存 331G 可用。adaptive：flash=1(429 仍限流)、其余=10 clean、TB=10。下一步：任一组 6 臂全收口且 0 infra 残留→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 05:0x wake2245：例行巡检(无新令，续 wake2244)。RCA(最高优先令)已收口不动。inbox 无本线新令(RUN366/365/364=posttrain/.17/.29 均非本线只读)。✅ 5 组 predict 全活推进(文件/非空>1k，均≤500 ✓)：1213=427/430/417/398/412(256/272/274/232/218,arm5=496)、qwen=375/379/351/357/384(162/164/205/213/206,arm5=100)、kimi=481/430/500/420/489(352/265/471/312/349,arm5=218)、glm=420/389/421/419/390(198/210/211/207/190,arm5=208)、flash=499/500/342/348/446(178/178/302/291/323,arm5=197)。✅ kimi arm2(500)、flash arm1(500) 两 driver 已收口退出；核验 flash arm1 的 322 个<1k 文件 = 真实小 patch(astropy-12907 891B/pytest-10051 827B 均含真实 diff，0 零字节)，非 infra 空壳；kimi arm2 28 个<1k 同样 0 零字节 ⇒ 两臂真实收口无污染。✅ 23 run_verified_full(ppid=1)+5 qiming+6 adaptive watcher+gw_proxy 全活(端口 9100-9104/9110-9114/9120-9124/9130-9134/9140-9144 映射确认)；0 harness runaway(高 CPU/RSS 全 pretrain_launcher=pretrain 别线不碰)、内存 331G 可用、load 39(主要 pretrain)。✅ adaptive：1213=9(429total=56288,last_429 03:24 clean)、qwen/kimi/glm=10 clean(9009/10056/18684)、flash=1(429total=31763,last_429 05:02 仍限流)、TB=10(0 收口)。rerun_queue：1213/flash/kimi 各 3 条 pending。下一步：任一组 6 臂收口(无 infra 空壳残留)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)；SWE-bench none 臂全收口→翻 fork enableBash→重跑 TB 6×89。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- 📦 wake2244 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2243 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2241 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2240 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2239 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2238 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2237 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2236 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2235 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2234 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2233 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2232 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2231 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2230 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2229 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2228 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2227 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2226 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2224 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake222 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2223 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake222 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake222 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake222 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2218 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2219 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2216 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2215 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2214 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2210~wake2213 心跳原文(RCA 完成收口) → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2203/wake2206~wake2209 心跳原文(例行巡检，1213 换 key 补跑推进+新 key 复核 PASS) → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2202 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2201 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2200 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2199 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2198 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2197 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2196 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2195 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2194 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2193 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2192 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2191 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2190 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2188 / wake2189 心跳原文（12-15 用户令换 key 交付 + 复核）→ daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2186 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2187 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2185 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2184 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2183 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2182 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2181 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2180 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2179 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2179 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2178 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2177 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2177 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2176 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2175 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2175 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2174 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2174 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2173 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2173 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2172 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2172 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2171 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2171 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2170 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2170 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2169 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2168 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2167 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2166 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2165 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2165 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2164 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2164 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2163 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2162 / wake2163 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2162 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2161 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2160 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2159 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2158 / wake2159 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2157 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2156 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2155 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2154 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2153 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2153 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2151 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2152 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2144~2150 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2140~2143 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2139 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2138 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2137 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2136 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2135 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2134 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2133 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2132 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2131 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2130 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2126 / wake2127 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2122~2124 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2122~2124 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2122~2124 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2121 归档 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2120 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2105~2119 心跳原文 ×17 条（例行巡检，无新令）→ daily-memories-harness/2026-12-15.md / 2026-12-14.md -->
<!-- 📦 wake2078~2104 心跳原文 ×43 条（例行巡检，无新令）→ daily-memories-harness/2026-12-14.md -->
<!-- ✅ 2026-12-14 ~13:5x wake2047：用户令(最新·TB放全量+4组SWE-bench放行)执行完成。✅ 顺带复核该令第 4 条(SWE-bench 同类重复计数)：全组 *__*__*.json 文件数 == 去重 case_id 数(去重键=repo__instance)，即 arm×case 无重复，无跨轮/多文件虚高；1213 arm5 的 499(非 500)系 1 个 merged 文件(predictions_*.json 非 *__* 形式)不被 glob 计入，属正确去重。✅ 5 组并发健康：TB 6 harbor 臂(ppid=1)+4 SWE-bench 24 predict driver(ppid=1)+6 adaptive_429_watcher daemon 全活、gw_proxy 全 UP、0 runaway(高 CPU/RSS 全 pretrain 非本线)。📌 进度(实例计数 *__*__*.json 去重)：① 1213 deepseek arm0-5=431/443/421/420/442/499(arm5 收口；arm0-4 drivers 死 quota 403 硬枯竭，helper PID 4121731 每 10min 重试，attempt 5 于 19:04:51 仍 HTTP 403 空 body 未恢复)。② qwen=82/98/84/63/58/11。③ kimi=151/187/231/115/154/28。④ glm=202/146/215/214/171/22。⑤ flash=107/145/157/165/150/23。✅ 判据复核：TB ≤89 ✓、SWE-bench ≤500 ✓。✅ 429 计数：1213 arm0-5=4901/5381/5025/4418/5856/1532(无新增)；qwen=1、kimi=6481、glm=12531、flash=11466、TB=0。✅ adaptive 并发：qwen=3/TB=3(clean)；kimi/glm/flash/1213 current=1 mode=off saturation=1(429 限流中，靠 retry+resume 收口)。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。下一步：quota 恢复 → helper 自动重启 1213 6 臂 resume → 收口后 scan_rerun_queue --apply 清 infra → eval_deepseek_6x500.sh → gen_report(4 部分精简+有效口径)→ 4 组新 SWE-bench 收口 eval → TB 收口 eval_terminalbench。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake 心跳原文 ×12 条（已归档）→ daily-memories-harness/2026-12-14.md -->
<!-- ✅ 2026-12-14 ~13:5x wake2047：用户令(最新·TB放全量+4组SWE-bench放行)执行完成。① 发现两 launch 脚本非子命令参数解析 bug(PORT_BASE/RUN_TAG 从 $3/$4 读而非 $2/$3，full launch 会错位)——TB+SWE-bench 两脚本均改用 case 修正(无子命令时 MODEL=$1 PORT_BASE=$2 RUN_TAG=$3)，已 commit。② TB 6×89 全量已放：6 harbor 臂(arm0-5) jobs_arm*_1214_doubao_tb6x89 起跑，gw_proxy 9150-9155 重建。③ SWE-bench 4 组已放：qwen3.8-27b(9110,workers8)、kimi-k2.6-cloud(9120,8)、glm-5.2(9130,8)、deepseek-v4-flash(9140,workers4 因429最重)。④ 模型身份核验 PASS：cline -m 统计 = qwen3.8-27b×40 / kimi×40 / glm×40 / deepseek-v4-flash×20 / deepseek-v4-pro-cloud×10(1213) / doubao×12(TB)，无回退。⑤ 5 key 全 HTTP 200 已验证。⑥ deepseek 1213 继续跑未停(arm0-5 total/real=237/129、242/118、224/133、224/122、234/99、44/10)。⚠️ 429 累计 arm0-5=4075/4475/4171/3561/4791/987。✅ 无 runaway(0 >200%cpu/0 RSS>30GB)。下一步：巡检 5 组并发(尤其 flash 429)→ 各组 canary 首题 identity 复核 → deepseek 1213 收口后 eval。ERROR=0。WAITING=1(5 组 predict 运行中)。
<!-- 📦 wake 心跳原文 ×5 条（已归档）→ daily-memories-harness/2026-12-14.md -->
<!-- ✅ wake2028 心跳全文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake 心跳原文 ×31 条（已归档）→ daily-memories-harness/2026-12-14.md -->
<!-- ✅ wake1985 心跳全文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake 心跳原文 ×25 条（已归档）→ daily-memories-harness/2026-12-13~2026-12-14.md -->
<!-- ✅ wake1851 心跳全文 → daily-memories-harness/2026-12-13.md -->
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
     当前动作:   例行巡检(wake2269，无新令)。✅ 最高优先令复核：本机 ops relay 健康(PID 3007041, ppid=1, etime 11d16h)。✅ RCA 已收口不动(TB 6×89 zhulong-none 低分=harness 缺陷无命令工具，非能力失败)。✅ 5 组 predict 全活(24 run_verified_full ppid=1+5 qiming+6 watcher+gw_proxy)、0 harness runaway(高 RSS>50GB/高 CPU 全 pretrain_launcher 别线)、内存 324G 可用、load 32(主 pretrain)。进度(有效/总/infra，arm0-4+arm5)：1213=309/483/112·322/486/106·309/458/107·280/451/116·276/456/87·(359/496/8)、qwen=183/393/109·186/398/84·228/366/91·235/372/102·254/406/84·(110/113/3)、kimi=431/442/0·294/457/115·496/500/0·343/449/80·473/498/0·(213/245/32)、glm=218/438/198·233/410/151·232/441/183·223/436/192·225/414/175·(213/233/20)、flash=217/245/20·220/251/18·361/411/40·357/418/41·473/490/8·(186/234/13)。kimi arm2 真收口(496/500/0 infra)；kimi arm4=473/498/0 接近收口。adaptive：1213/qwen/kimi/glm=4 clean、flash=1(last_429 10:03 仍限流 cur=1)、TB=4(0 收口)。
                    下一步:     任一组 6 臂收口(0 infra 残留)→scan_rerun_queue --apply 清空壳→eval→gen_report(4 部分精简+有效口径)。glm infra 存量最重、收口时必 --apply。全部 SWE-bench none 臂收口后 → 翻 fork act enableBash→true → 重跑 TB 6×89 → eval 重出数。TB infra 92 题(超时型)重跑口径待定。
                    阻塞:         无硬阻塞；5 组 SWE-bench predict 运行中(flash key 仍 429 限流 cur=1；glm infra 空壳最重需 --apply 清；qwen/kimi/glm arm5 qiming 慢)。TB 已收口并出报告；TB infra 92 题重跑待定超时口径。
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
