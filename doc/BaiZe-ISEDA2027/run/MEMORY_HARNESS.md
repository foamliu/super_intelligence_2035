# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-16 06:3x wake2254：例行巡检(无新令，续 wake2253)。RCA(最高优先令)已收口不动。inbox 无本线新令(RUN366/365/364 均非本线只读)。✅ 5 组 predict 全活推进(24 run_verified_full ppid=1+5 qiming+6 adaptive watcher+gw_proxy 全活)，各臂 mtime 新鲜非卡死。📊 进度(总/有效/infra，arm0-4+arm5 总数)：1213=441/284/97·447/297/92·427/293/93·417/262/102·423/254/76·(496)、qwen=379/171/109·384/173/84·357/219/91·360/223/102·388/237/84·(103)、kimi=489/378/101·437/275/115·500/496/0·427/321/80·412/387/0·(227)、glm=423/203/198·395/218/151·427/219/183·422/210/192·396/207/175·(219)、flash=216/208/0·221/208/0·360/330/20·374/334/20·471/441/21·(212)。kimi arm2 已真收口(500/496/0)。adaptive：1213/qwen/kimi/glm=10 clean、flash=2(429 last_429 06:08、cur 1→2 恢复中)、TB=10(0)。0 runaway、内存 332G 可用、load 37(主 pretrain)。下一步：任一组 6 臂收口(0 infra)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 06:2x wake2253：例行巡检(无新令，续 wake2252)。RCA(最高优先令)已收口不动。inbox 无本线新令(RUN366/RUN325=posttrain/.17、RUN365=.29 均非本线只读)。✅ 5 组 predict 全活推进，24 run_verified_full(ppid=1)+5 qiming+6 adaptive watcher+gw_proxy 全活，各臂 mtime 06:03~06:21 新鲜非卡死；kimi arm2 核验真收口(merged 500 实例, 496 有效/0 infra/4 空答后cap)。0 runaway、内存 326G 可用、load 35(主 pretrain)。adaptive：1213/qwen/kimi/glm=10 clean、flash=1(429 last_429 06:08 仍限流)、TB=10(0 收口)。📊 进度(总/有效/infra，arm0-4+arm5)：1213=439/282/97·446/296/92·427/293/93·417/262/102·423/254/76·(arm5=496/348/7)、qwen=379/171/109·383/172/84·357/219/91·360/223/102·388/237/84·(103/100/3)、kimi=489/378/101·437/275/115·500/496/0·426/320/80·409/384/0·(226/201/25)、glm=423/203/198·395/218/151·427/219/183·422/210/192·396/207/175·(219/201/18)、flash=216/208/0·220/207/0·357/327/20·372/332/20·467/437/21·(212/167/12)。infra 空壳存量≈467/473/321/917/73。下一步：任一组 6 臂收口(0 infra)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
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
<!-- ✅ 2026-12-16 04:12 wake2238：例行巡检(无新令，续 wake2237)。RCA(最高优先令)已收口不动。inbox 无本线新令(尾段 RUN325/366=posttrain/.17/.29，均非本线)。✅ 5 组 predict 全活推进(文件/非空，均≤500 ✓)：1213=420/423/407/393/401(249/265/265/227/207,arm5=497/87)、qwen=372/377/349/352/380(159/162/203/208/202,arm5=99/80)、kimi=479/425/490/415/478(351/260/462/307/339,arm5=215/163)、glm=416/384/419/416/388(195/205/209/204/188,arm5=203/145)、flash=490/496/333/339/440(178/178/302/291/323,arm5=192/111)。✅ 25 run_verified_full(ppid=1)+5 qiming+6 adaptive watcher 全活、flash 5 臂 mtime 04:06~04:12 新鲜无卡死；0 harness runaway(高 RSS 全 pretrain 别线不碰)、内存 330G 可用、load 33(主要 pretrain)。下一步：任一组 6 臂收口(无 infra 空壳残留)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)；SWE-bench none 臂全收口→翻 fork enableBash→重跑 TB 6×89。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 04:07 wake2237：例行巡检(无新令，续 wake2236)。RCA(最高优先令)已收口不动。inbox 无本线新令(尾段 RUN325/365/366=posttrain/.17/.29，均非本线)。✅ flash arm0/arm1 重启后正常推进(arm0 04:06 新产 astropy-8872、arm1 04:05 matplotlib-24870，非卡死)。✅ 5 组 predict 全活推进(文件/非空，均≤500 ✓)：1213=417/423/405/392/399(255/270/266/234/218,arm5=497/85)、qwen=372/376/348/352/379(160/162/206/212/217,arm5=98/79)、kimi=479/425/489/415/477(361/262/476/309/351,arm5=214/166)、glm=416/383/419/415/387(196/205/209/204/192,arm5=200/151)、flash=490/495/333/339/439(191/192/306/302/381,arm5=192/115)。✅ 25 run_verified_full(ppid=1)+5 qiming+6 adaptive watcher+gw_proxy 全活；0 harness runaway(高 RSS 全 pretrain_launcher=pretrain 别线不碰)、内存 331G 可用、load 30(主要 pretrain)。下一步：flash arm0/arm1 补题收口(arm0 ~2 题、arm1 ~5 题)→整组 6 臂齐→scan_rerun_queue --apply 清残留 infra→eval_deepseekv4flash→gen_report(4 部分精简+有效口径)；其余组照旧收口。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 04:02 wake2236：例行巡检(无新令)+**修复 flash 组两个死 driver**。RCA(最高优先令)已收口不动。inbox 无本线新令(尾段 RUN325/365/366=posttrain/.17/.29，均非本线)。🔧 发现 flash 组 arm0/arm1 两个 run_verified_full driver 已退出(死)：arm0 停在 488/500(12 缺失、无 pred 文件、driver 01:52 静默退出无 fd)、arm1 停在 494/500(6 缺失=2 infra+4 blocked，闪模型 429 污染)。已按 launch 脚本原 env 逐臂重启：arm0(PID 226964, port9140, think=low)重跑 12 pending；arm1(PID 602201, port9141, think=medium)重跑 6 pending——均用 checkpoint resume(SKIP 已有非空 patch，只补缺失题)。重启后 25 driver(恢复满额)+5 qiming+8 watcher+gw_proxy 全活。✅ 其余 4 组(1213/qwen/kimi/glm)全活推进、均≤500 ✓(1213=417/421/404/391/398、qwen=371/375/345/351/377、kimi=478/424/488/413/473、glm=413/381/418/415/387)。✅ adaptive watcher 全活：1213=1、flash=1(429total=30403 最重)、qwen/kimi/glm=10 clean、TB=10(已收口)。✅ 0 harness runaway(cpu>800%/rss>50GB 均 0)、内存 331G 可用、load 30(主要 pretrain)。下一步：flash arm0/arm1 补题收口(arm0 ~12×350s、arm1 ~6×350s)后整组 6 臂齐→scan_rerun_queue --apply 清残留 infra→eval_deepseekv4flash→gen_report(4 部分精简+有效口径)；其余组照旧收口。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 03:45 wake2235：例行巡检(无新令，续 wake2234)。RCA(最高优先令)已收口不动。inbox 无本线新令(RUN365/366=posttrain/.17、.29 只读，均非本线)。✅ 5 组 predict 全活推进(文件/非空，均≤500 ✓)：1213=413/420/401/388/395(243/262/259/222/201,arm5=496/83)、qwen=370/374/345/350/375(157/159/199/206/197,arm5=98/79)、kimi=477/424/486/413/472(349/259/459/306/333,arm5=212/161)、glm=413/381/418/413/387(192/202/208/201/187,arm5=195/138)、flash=488/492/329/335/435(178/178/302/291/323,arm5=189/109)。✅ adaptive 并发 watcher 6 个全活(03:43 新鲜)：1213=1(off,429total=56288,last_429 03:24)、flash=1(off,429total=30643)、qwen=10 clean(cap10,429total=9009)、kimi=10(10056)、glm=10(18684)、TB=10(0)。✅ 24 run_verified_full(ppid=1)+5 qiming+6 watcher+gw_proxy 全活；0 harness runaway(cpu>800%/rss>50GB 均 0)、内存 334G 可用、load 36(主要 pretrain)。下一步：任一组 6 臂收口(无 infra 空壳残留)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)；SWE-bench none 臂全收口→翻 fork enableBash→重跑 TB 6×89。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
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
  当前动作:   例行巡检(wake2254，无新令)。✅ RCA 已收口不动(TB 6×89 zhulong-none 低分=harness 缺陷无命令工具，非能力失败)。✅ 24 driver+5 qiming+6 watcher+gw_proxy 全活、5 组推进(总/有效/infra，arm0-4+arm5 总数)：1213=441/284/97·447/297/92·427/293/93·417/262/102·423/254/76·(496)、qwen=379/171/109·384/173/84·357/219/91·360/223/102·388/237/84·(103)、kimi=489/378/101·437/275/115·500/496/0·427/321/80·412/387/0·(227)、glm=423/203/198·395/218/151·427/219/183·422/210/192·396/207/175·(219)、flash=216/208/0·221/208/0·360/330/20·374/334/20·471/441/21·(212)。kimi arm2 真收口(500/496/0infra)。adaptive：1213/qwen/kimi/glm=10 clean、flash=2(429 last_429 06:08、cur 恢复中)、TB=10(0)。0 runaway、内存 332G。
                  下一步:     任一组 6 臂收口(0 infra 残留)→scan_rerun_queue --apply 清空壳→eval→gen_report(4 部分精简+有效口径)。glm infra 存量≈900 最重、收口时必 --apply。全部 SWE-bench none 臂收口后 → 翻 fork act enableBash→true → 重跑 TB 6×89 → eval 重出数。TB infra 92 题(超时型)重跑口径待定。
                  阻塞:         无硬阻塞；5 组 SWE-bench predict 运行中(flash key 仍 429 限流 cur=2 恢复中；glm infra 空壳≈900 需 --apply 清；qwen/kimi/glm arm5 qiming 慢)。TB 已收口并出报告；TB infra 92 题重跑待定超时口径。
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
