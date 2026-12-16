# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

> 🔴 **用户令 · 2026-12-16 08:2x（最高优先）· 本机 ops 中继：若不在 → 拉起来**（详见 `BAIZE_HARNESS_TASK.md` 顶部）：`pgrep -af baize_ops_relay.sh` 看本机 relay 在不在；不在则 `setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &` 拉起（⚠️ 同机只留一个实例，先 `pgrep -af relay` 看别的线是否已起；`STATE` 写死 `.last_run_id.17` 起前先 cat）；已在则确认健康。记录到本 MEMORY 顶部 + daily。**背景**：relay 自 12-12 01:44 RUN 366 后 4 天无回执。

WAITING: 1
<!-- ✅ 2026-12-16 18:4x wake2325：例行巡检(无新令，续 wake2324)。inbox 无本线新令(RUN365/366 均 posttrain/.17 非本线)。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 3h45m)。✅ 5 组 predict 全活(16 run_verified_full + 6 qiming arm5 + 6 adaptive watcher + 40 gw_proxy)、0 harness runaway(高 RSS>50GB 全 pretrain_launcher 别线不碰、高 CPU 本线无)、内存 ~310G 可用、load 28(主 pretrain)。📊 进度(真实 case 数排除 meta json，上限 500)：1213=500/500/501/501/501/497(arm0-4 收口、arm5 qiming 单线程活 差4 matplotlib 13989/20488/20826/21568=TIMEOUT(1920s)/429 空 patch，收口后需单独重跑)、qwen=413/421/385/393/436/132、kimi=498/491/501/486/499/282、glm=467/436/468/463/440/264、flash=328/322/499/501/501/268。kimi arm2=501、flash arm3/4=501 收口。⚠️ adaptive：1213/qwen/kimi/glm current=10 mode=off clean(1213 last_429 13:25、qwen 12-15、kimi 12-14、glm 12-15)、flash current=1 持续 429(last_429 18:41 现发 8-11 次/min 自适应锁1 429_total=36000)、TB current=8 429total=0。无组 6 臂全收口→本轮不触发 eval。下一步：1213 arm5 qiming 收口(差4 matplotlib)→scan_rerun_queue --apply 清 arm0-4 空壳→resume 重跑→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 18:4x wake2324：例行巡检(无新令，续 wake2323)。inbox 无本线新令(RUN366=posttrain/.17 非本线)。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 3h39m)。✅ 5 组 predict 全活(16 run_verified_full + 6 qiming arm5 + 6 adaptive watcher + 40 gw_proxy)、0 harness runaway(>20GB RSS 本线 0、>1000% CPU 本线 0)、内存 311G 可用、load 28.9(主 pretrain)。📊 进度(真实 case 数排除 meta json，上限 500)：1213=501/501/501/501/501/497(arm0-4 收口、arm5 qiming 单线程活 当前处理 sympy TensorProduct 慢题 bun 子进程已 18min；🔑 差4 matplotlib 13989/20488/20826/21568=TIMEOUT(1920s)/429 空 patch，收口后单独重跑)、qwen=413/422/385/392/435/132、kimi=499/492/501/486/499/281、glm=467/436/468/462/440/264、flash=328/322/498/501/501/267。kimi arm2=501、flash arm3/4=501 收口。⚠️ adaptive：1213/qwen/kimi/glm current=10 mode=off clean(1213 last_429 13:25、qwen 12-15、kimi 12-14、glm 12-15)、flash current=1 持续 429(last_429 18:35 现发)、TB current=8 429total=0。无组 6 臂全收口→本轮不触发 eval。下一步：1213 arm5 qiming 收口(差4 matplotlib)→scan_rerun_queue --apply 清 arm0-4 空壳→resume 重跑→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 18:3x wake2323：例行巡检(无新令，续 wake2322)。inbox 无本线新令(RUN366=posttrain/.17 非本线)。✅ 本机 ops relay 健康(PID 4104252, ppid=1)。✅ 5 组 predict 全活(13 run_verified_full + 14 qiming + 8 adaptive watcher + 36 gw_proxy)、0 harness runaway(高 RSS>50GB 全 pretrain_launcher/pt_data_worker 别线不碰、高 CPU>800% 本线无)、内存 309G 可用、load 36.1(主 pretrain)。📊 进度(真实 case 数排除 meta json，上限 500)：1213=500/500/501/501/501/497(arm0-4 收口、arm5 qiming 单线程活 最新 sympy-13878 18:16)、qwen=413/421/385/392/435/132、kimi=498/491/501/486/499/280、glm=467/436/468/461/439/264、flash=325/320/497/501/501/267。kimi arm2=501、flash arm4=501 收口。⚠️ adaptive：1213/qwen/kimi/glm current=10 clean(1213 last_429 13:25)、flash current=1 持续 429(18:28 现发、cooldown→18:33、429_total=35889 自适应锁1)、TB current=7 429total=0。rerun_queue infra 存量(distinct)：1213=174/qwen=178/kimi=101/glm=280/flash=21。无组 6 臂全收口→本轮不触发 eval。下一步：1213 arm5 qiming 收口→scan_rerun_queue --apply 清 arm0-4 空壳→resume 重跑→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 18:2x wake2322：例行巡检(无新令，续 wake2321)。inbox 无本线新令(RUN366=posttrain/.17 非本线)。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 3h21m)。✅ 5 组 predict 全活(16 run_verified_full + 13 qiming + 6 adaptive watcher + 39 gw_proxy)、0 harness runaway(高 RSS>50GB 全 pretrain_launcher 别线不碰、高 CPU 本线无)、内存 310G 可用、load 35.7(主 pretrain)。📊 进度(真实 case 数排除 meta json，上限 500)：1213=500/500/501/501/501/497(arm0-4 收口、arm5 qiming [128/185] sympy 推进中最新 sympy-13974 18:16；🔑 差4 matplotlib 非"慢题待跑"=本轮 resume 已 TIMEOUT(13989/20488/20826,1920s)/429(21568) 空 patch 跳过，收口后需单独重跑)、qwen=412/419/385/392/434/131、kimi=498/491/501/486/499/278、glm=467/435/468/461/438/263、flash=323/318/495/499/501/266。kimi arm2=501、flash arm4=501 收口。⚠️ adaptive：1213/qwen/kimi/glm current=9 mode=off clean(1213 last_429 13:25)、flash current=1 持续 429(18:23 仍 12-13 次/min 自适应锁1)、TB current=7 429total=0。rerun_queue infra 存量(distinct)：1213=174/qwen=178/kimi=101/glm=280/flash=21。无组 6 臂全收口→本轮不触发 eval。下一步：1213 arm5 qiming 收口([128/185]→185)→scan_rerun_queue --apply 清 arm0-4 空壳→resume 重跑→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 18:1x wake2321：例行巡检(无新令，续 wake2320)。inbox 无本线新令(RUN366=posttrain/.17 非本线)。✅ 本机 ops relay 健康(PID 4104252, ppid=1)。✅ 5 组 predict 全活(18 run_verified_full + 7 qiming + 8 adaptive watcher + 38 gw_proxy)、0 harness runaway(高 RSS>50GB 全 pretrain 别线不碰、高 CPU>800% 本线无)、内存 311G 可用、load 26.1(主 pretrain)。📊 进度(真实 case 数，上限 500)：1213=500/500/501/501/501/496(arm0-4 收口、arm5 qiming 差4 matplotlib 13989/20488/20826/21568，当前处理 sympy CDF 慢题 qiming 单线程活)、qwen=412/419/384/392/434/131、kimi=498/491/501/486/499/277、glm=466/435/467/461/438/263、flash=323/317/494/498/501/265。kimi arm2=501、flash arm4=501 收口。⚠️ adaptive：1213/qwen/kimi/glm current=8 clean(1213 last_429 13:25)、flash current=1(18:09 现发 429 自适应压到1)、TB current=6 429total=0。rerun_queue infra 存量(distinct)：1213=174/qwen=178/kimi=101/glm=280/flash=21。无组 6 臂全收口→本轮不触发 eval。下一步：1213 arm5 qiming 收口(差4 matplotlib)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- 📦 wake2320 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- ✅ 2026-12-16 17:5x wake2319：例行巡检(无新令，续 wake2318)。inbox RUN 366=posttrain(.17) 非本线评测令(.last_run_id 空=.last_run_id.17 空一致)。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 3h)。✅ 5 组 predict 全活(16 run_verified_full + 12 qiming + 2 adaptive watcher + 39 gw_proxy)、0 harness runaway(高 RSS>50GB 全 pretrain_launcher 别线不碰、高 CPU>800% 本线无)、内存 310G 可用、load 31(主 pretrain)。📊 进度(真实 case 数排除 meta json，上限 500)：1213=500/500/501/501/501/496(arm0-4 收口、arm5 qiming 差4 matplotlib 13989/20488/20826/21568，当前在处理 sympy CDF 慢题，qiming 单线程活)、qwen=411/419/384/391/434/131、kimi=498/491/501/486/499/277、glm=465/435/467/460/438/263、flash=321/317/494/498/501/263。kimi arm2=501、flash arm4=501 收口(含 canary +1)。⚠️ adaptive 全 6 组 current=7 mode=off 无新 429(1213 last_429 13:25、flash 15:02)。rerun_queue infra 存量(distinct)：1213=174/qwen=178/kimi=101/glm=280/flash=21。无组 6 臂全收口→本轮不触发 eval。下一步：1213 arm5 qiming 收口(差4 matplotlib)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 17:5x wake2319：例行巡检(无新令，续 wake2318)。inbox RUN 366=posttrain(.17) 非本线评测令。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 3h)。✅ 5 组 predict 全活(18 run_verified_full + 14 qiming + 6 adaptive watcher + 40 gw_proxy)、0 harness runaway(高 RSS>50GB 全 pretrain_launcher 别线不碰、高 CPU 本线无)、内存 310G 可用、load 31.1(主 pretrain)。📊 进度(真实 case 数排除 meta json predictions_zhulong.json，上限 500)：1213=500/500/500/500/500/497(arm0-4 收口、arm5 qiming 单线程推进中，差4 matplotlib 13989/20488/20826/21568 慢题，最新 sympy-13877 17:49 已产)、qwen=411/420/383/391/433/130、kimi=499/492/500/486/499/276、glm=465/434/466/460/437/262、flash=321/317/493/497/500/263。kimi arm2=500 收口、flash arm4=500 收口。⚠️ adaptive 全 6 组 current=7 mode=off 无新 429(1213 last_429 13:25、flash 15:02、glm 12-15 01:57、qwen 12-15 06:10、kimi 12-14 20:09、TB=6 429total=0)。rerun_queue infra 存量(distinct)：1213=174/qwen=178/kimi=101/glm=280/flash=21。无组 6 臂全收口→本轮不触发 eval。下一步：1213 arm5 qiming 收口(差4 matplotlib)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-16 17:5x wake2318：例行巡检(无新令，续 wake2317)。inbox RUN 366=posttrain(.17) 非本线评测令(.last_run_id=366=.last_run_id.17 一致)。✅ 本机 ops relay 健康(PID 4104252, ppid=1)。✅ 5 组 predict 全活(18 run_verified_full + 15 qiming + 3 adaptive watcher + 40 gw_proxy)、0 harness runaway(高 RSS>50GB 全 pretrain_launcher 别线不碰、高 CPU>800% 本线无)、内存 315G 可用、load 28.2(主 pretrain)。📊 进度(真实 case 数排除 meta json，上限 500)：1213=500/500/500/500/500/497(arm0-4 收口、arm5 qiming 单线程推进中，差3 慢题)、qwen=411/419/383/390/432/130、kimi=498/491/500/484/498/276、glm=464/434/465/460/437/261、flash=319/315/491/494/500/263。kimi arm2=500 收口、flash arm4=500 收口。⚠️ adaptive 全 6 组 current=6 mode=off 无新 429(1213 last_429 13:25、flash 15:02、qwen 12-15 06:10、kimi 12-14 20:09、glm 12-15 01:57、TB=5 429total=0)。无组 6 臂全收口→本轮不触发 eval。下一步：1213 arm5 qiming 收口(差3)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- 📦 wake2317 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2316 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2315 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- ✅ 2026-12-16 17:2x wake2315：例行巡检(无新令，续 wake2314)。inbox 无本线新令(RUN366=posttrain/.17 非本线)。✅ 本机 ops relay 健康(PID 4104252, ppid=1)。✅ 5 组 predict 全活(16 run_verified_full + 6 qiming + 7 adaptive watcher + 37 gw_proxy)、0 harness runaway(高 RSS>50GB 全 pretrain_launcher 别线不碰、高 CPU>800% 本线无)、内存 316G 可用、load 31(主 pretrain)。📊 进度(真实 case 数排除 meta json，上限 500)：1213=500/500/500/500/500/496(arm0-4 收口、arm5 qiming 差4 matplotlib 13989/20488/20826/21568 慢题，qiming 单线程活、最新 sympy-13798 17:21 已产)、qwen=410/418/382/390/431/130、kimi=498/491/500/483/498/273、glm=462/432/465/458/436/261、flash=314/312/488/491/500/261。kimi arm2=500、flash arm4=500 收口。⚠️ adaptive 全 6 组 current=4 clean(TB 429total=0、1213 last_429 13:25)。无组 6 臂全收口→本轮不触发 eval。下一步：1213 arm5 qiming 收口(差4 matplotlib)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- 📦 wake2314 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2313 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2312 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2308/wake2309/wake2310 心跳原文(例行巡检，无新令) → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2306/wake2307 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2305 心跳原文(例行巡检，无新令) → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2302/wake2303/wake2304 心跳原文(例行巡检，无新令) → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2288~wake2301 心跳原文(例行巡检，无新令) → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2283~2287 心跳原文(例行巡检，无新令) → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2282 心跳原文 → daily-memories-harness/2026-12-16.md -->RCA(最高优先令)已收口不动。inbox 无本线新令(RUN365/366 均非本线，.last_run_id=366，.last_run_id.17=366 一致)。✅ 本机 ops relay 健康(PID 3007041, ppid=1, etime 11d20h)。✅ 5 组 predict 全活(19 run_verified_full + 5 qiming + 6 adaptive + 40 gw_proxy)、0 harness runaway(高 RSS>50GB 全 pretrain_launcher/pt_data_worker=pretrain 别线不碰)、内存 326G 可用、load 38.6(主 pretrain)。📊 进度(总 json，arm0-4+arm5 qiming)：1213=501/501/491/484/490/497、qwen=402/408/374/382/422/122、kimi=499/477/501/462/499/257、glm=449/421/453/445/423/245、flash=273/272/453/456/501/248。1213 arm0/1=501/501(≥500 收口)、arm2=491/arm3=484/arm4=490/arm5=497 推进中；kimi arm2=501/arm0=499/arm4=499 近收口；flash arm4=501 收口。adaptive：⚠️ deepseek 两组(1213/flash)current=1、白天 429 活跃(1213 last_429=13:25、flash=13:44，watcher 压到 1)；qwen/kimi/glm current=4 clean(last_429 12-14~15)、TB=4(429total=0)。无组 6 臂全收口→本轮不触发 eval。下一步：任一组 6 臂收口(0 infra)→scan_rerun_queue --apply→eval→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- 📦 wake2280 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2279 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2278/wake2277 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2276 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2275 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2274 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2273 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2272 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2271 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2270 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2269 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2268 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2266 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2265 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2264 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2263 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2261 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2259 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2260 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2257 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2256 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2255 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2254 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2253 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2252/wake2251 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2250/wake2249 心跳原文（例行巡检，无新令）→ daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2247 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2246 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake2245 心跳原文 → daily-memories-harness/2026-12-16.md -->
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
<!-- 📦 wake2174 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2173 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2173 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2172 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2171 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2171 心跳原文 → daily-memories-harness/2026-12-15.md -->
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
<!-- 📦 wake2121 归档 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ wake2120 心跳全文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2105~2119 心跳原文 ×17 条（例行巡检，无新令）→ daily-memories-harness/2026-12-15.md / 2026-12-14.md -->
<!-- 📦 wake2078~2104 心跳原文 ×43 条（例行巡检，无新令）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2047 心跳原文 → daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake 心跳原文 ×12 条（已归档）→ daily-memories-harness/2026-12-14.md -->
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
         当前动作:   例行巡检(wake2325，无新令)。✅ RCA 已收口不动(TB 6×89 zhulong-none 低分=harness 缺陷无命令工具，非能力失败)。✅ 本机 ops relay 健康(PID 4104252, ppid=1, etime 3h45m)。✅ 5 组 predict 全活(16 run_verified_full + 6 qiming + 6 adaptive watcher + 40 gw_proxy)、0 harness runaway(高 RSS>50GB 全 pretrain 别线不碰、高 CPU 本线无)、内存 ~310G 可用、load 28(主 pretrain)。进度(真实 case 数，上限 500)：1213=500/500/501/501/501/497、qwen=413/421/385/393/436/132、kimi=498/491/501/486/499/282、glm=467/436/468/463/440/264、flash=328/322/499/501/501/268。1213 arm0-4=500+ 全收口、arm5 qiming 差4 matplotlib(13989/20488/20826/21568=TIMEOUT/429 空 patch，收口后需单独重跑)；kimi arm2=501 收口；flash arm3/4=501 收口。⚠️ adaptive：1213/qwen/kimi/glm current=10 mode=off clean(1213 last_429 13:25)、flash current=1 持续 429(18:41 现发 8-11 次/min 自适应锁1)、TB current=8(429total=0)。rerun_queue infra 存量(distinct)：1213=174/qwen=178/kimi=101/glm=280/flash=21。
        下一步:     任一组 6 臂收口(0 infra 残留)→scan_rerun_queue --apply 清空壳→resume 重跑→eval→gen_report(4 部分精简+有效口径)。glm infra 存量最重、收口时必 --apply。1213 arm5 收口后其 4 个 matplotlib TIMEOUT/429 题(TIMEOUT 无文件、--apply 删不到)需单独启动 resume 轮次重跑或按 timeout-budget 单列。全部 SWE-bench none 臂收口后 → 翻 fork act enableBash→true → 重跑 TB 6×89 → eval 重出数。TB infra 92 题(超时型)重跑口径待定。
        阻塞:         无硬阻塞；5 组 SWE-bench predict 运行中(1213 arm5 qiming 单线程 [128/185] 约剩57题、4 个 matplotlib 已 TIMEOUT/429 需单独重跑；flash 持续 429 current=1；glm infra 空壳最重需 --apply 清；qwen/kimi/glm arm5 qiming 慢)。TB 已收口并出报告；TB infra 92 题重跑待定超时口径。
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
