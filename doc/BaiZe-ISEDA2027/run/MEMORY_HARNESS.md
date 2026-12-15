# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-15 18:22 wake2206：例行巡检(无新令，续 wake2205，复核 1213 换 key 补跑推进)。🔑 新 key 复核再 PASS：model_keys.json[deepseek-v4-pro-cloud].key tail=149-044c8aa0785e(len=72，与用户令尾部 044c8aa0785e 一致)+providers.json[deepseek.settings.apiKey] tail=149-044c8aa0785e(len=72，model=deepseek-v4-pro-cloud)；直连 curl /cloud/v1/chat/completions → HTTP 200、model=deepseek-v4-pro-260813。✅ 1213 arm0-4 driver 全活(PPID=1，PID 1556158/1558295/1569513/1570376/1577826，port 9100-9104)，持续产出非空 patch：arm0 18:17(1791B)、arm1 18:18(4032B)、arm2 18:19(3617B)、arm3 18:16(1583B)、arm4 18:17(1929B)；taskfiles=245/259/253/234/254。✅ 模型标签已修正(非 glm)：抽 arm0 最新 zhulong__django-11603 → model_name_or_path=zhulong-deepseek-v4-pro-cloud ✓。⚠️ deepseek key 夜间仍限流：adaptive current=1(floor)、last_429 18:19、ok/429 每 min 交替，retry 吸收(arm2 18:17 见 no-patch 0B=429 回退)。arm5 qiming(PID 2196471)[27/185]≈1800s/题(429/timeout 重，单 shard 慢，属 qiming harness 固有+key 限流)。✅ 4 组 SWE-bench 推进(均≤500 ✓)：qwen arm0-4=332/334/315/316/325(arm5=77)、kimi=396/375/460/365/401(159)、glm=379/348/379/374/353(149)、flash=403/401/438/449/431(140)。✅ TB 6×89 已收口。✅ 0 runaway、内存 352G 可用、load 31。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。下一步：1213 arm0-4+arm5 收口→scan_rerun_queue --apply 清 infra→eval_deepseek_6x500.sh→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 18:15 wake2205：🔧 恢复 1213 并发（12-15 用户令「换 key 后可适当恢复」）。诊断：wake2204 重启的 arm0-4 driver 卡在 workers=1(serial)——驱动只在启动时读一次 adaptive current（17:42 读的是 429 风暴后的 floor=1），之后不重读 ⇒ 永久串行，pending 250×~400s≈28h 不可接受。动作：① reset adaptive current→6（OFF_START_N 夜间值）② 按 PID 杀旧 5 driver（106149-106153；⚠️ pkill -f "predictions_ablate_*" 只匹配 argv 不匹配 env PRED_SUBDIR，杀不掉，须用 PID 或 "run_verified_full.py predict"）③ 重启 5 driver 读 current=6。结果：workers=6 parallel、pending=263/250/254/273/252、patch-produced 持续(arm0-4=5/4/3/4/4)。⚠️ deepseek key 夜间仍重度限流：bump 到 6 后 18:02-18:04 立即 429(count 28/64/46)，watcher 状态 current 6→3→1、saturation 记 6→3；驱动内部 AdaptiveConcurrency 也 6→3 回退 ⇒ 该 key 可持续并发≈1-2，收口仍需数小时(自适应管理，非 bug)。✅ 新 key tail=044c8aa0785e 复核 PASS。arm5 qiming 26/185 慢(≈1800s/题)。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 17:45 wake2204：🔧 修复 1213 组两个遗留 bug（换 key 恢复后污染）。诊断：① MODEL_SUFFIX 记录 bug——wake2191 手动重启 5 driver 时漏设 MODEL_SUFFIX ⇒ 12-15 12:34 后预测 model_name_or_path 记成 glm-5.3-flash（实际模型仍 deepseek-v4-pro-cloud，gw_proxy usage log 1295 请求全 deepseek-v4-pro-cloud 证实，纯记录错误）。② 429 污染空 patch 误判能力失败——午后 429 风暴(adaptive 429_total=46239)使 arm0-4 自 14:30 起持续产出 wall≈300-360s 的零 token 空 patch(gw_proxy 重试5次耗尽)，但 _rate_limited/_quota_blocked=False、rc=0 ⇒ is_predicted() 判「能力失败」永不重跑。修复：① scan_rerun_queue --apply 删 369 个 infra 空 patch(arm0-4=81/68/77/83/56、arm5=4)；② 重标 198 个 glm→deepseek label(非空 patch 保留、179非空+19空但带token 均保留能力失败)；③ 重启 arm0-4 5 driver(PID 106149-106153)补 MODEL_SUFFIX=deepseek-v4-pro-cloud，checkpoint resume 生效 pending=266/253/256/275/255，arm0 17:44 已产 patch(1583B)。✅ 新 key 复核 PASS：curl /v1/chat/completions HTTP 200 model=deepseek-v4-pro-260813 返回 content 正常。✅ 429 自 17:26 缓解(watcher 见 ok、current=1 已到 floor 待爬坡)。✅ 4 组新 SWE-bench + TB 不受影响继续。下一步：1213 arm0-4 收口(pending→0)→eval_deepseek_6x500.sh→gen_report(4部分精简+有效口径)。ERROR=0。WAITING=0(1213 重启后 6 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 14:16 wake2203：例行巡检(无新令，续 wake2202，复核 1213 新 key 补跑推进)。🔑 新 key 复核 PASS：model_keys.json[deepseek-v4-pro-cloud].key tail=044c8aa0785e(len=72) + providers.json[deepseek.settings.apiKey] tail=149-044c8aa0785e(len=72，model=deepseek-v4-pro-cloud) + gw_proxy(9100-9105)/proc/environ GW_API_KEY head=02_088EE9051AAE4BF0A…(三处同 key)；直连 curl /cloud/v1/models → HTTP 200。✅ 403=0(arm0-5)、429 累计(arm0-4=94/72/83/106/136、arm5=9)被 adaptive retry 吸收。✅ 1213 arm0-4 driver 全活(PPID=1，PID 2054950/2057354/2065378/2070465/2073097)持续产出非空 patch：taskfiles=230/245/240/212/237、非空(>1k)=165/185/197/160/133；log 最新 patch-produced：arm0 14:11(2291B)、arm1 14:15(8233B)、arm2 14:09(2084B)、arm3 14:13(2062B)、arm4 14:07(5051B)；arm5 qiming 501 文件(500 收口)。✅ adaptive_429_watcher 6 个全活(1213/qwen/kimi/glm/flash/TB 各一，ppid=1)。✅ 4 组 SWE-bench 推进(均≤500 ✓)、TB 6×89 已收口。✅ 0 runaway、内存 350G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 非本线)。下一步：1213 arm0-4 收口→scan_rerun_queue --apply 清 infra→eval_deepseek_6x500.sh→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 14:0x wake2202：例行巡检(无新令，续 wake2201)。🔑 新 key 复核 PASS：providers.json[deepseek-v4-pro-cloud].key tail=4c8aa0785e + model_keys.json[deepseek-v4-pro-cloud].key tail=4c8aa0785e + gw_proxy(9100-9105 6 进程)/proc/environ GW_API_KEY head=02_088EE9051AAE4BF0A…tail=a5-b149-044c8aa0785e(len=72，三处同 key)。⚠️ 直连 curl(/cloud/v1/chat/completions) 本窗 403 空 body，但**生产链路正常**：gw_proxy 转发 + adaptive 429 retry 吸收，arm0-4 14:02~14:04 仍在持续产出 patch，ablate_0 log 14:02:13 patch-produced(1635B)→ 证明 key 生效(403 为瞬时 quota/限流，非 key 错)。✅ 403=0(arm0-5)、429 瞬时(arm0-4=94/72/83/106/136 累计)被 retry 吸收，ablate_0 log 见 429→concurrency 3→1 + quota-blocked 3 次(均转重跑)。✅ 1213 arm0-4 driver 全活(PPID=1，PID 2054950/2057354/2065378/2070465/2073097)，taskfiles=228/240/235/207/235、非空 patch(>1k)=161/181/193/156/131；arm5 qiming 501 文件(500 收口)。✅ 4 组 SWE-bench 推进(均≤500 ✓)：qwen=310/313/292/296/298(68)、kimi=357/352/421/340/375(145)、glm=362/337/361/356/342(128)、flash=369/368/399/420/395(121)。✅ TB 6×89 已收口。✅ 25 run_verified_full+5 qiming+6 adaptive_429_watcher+gw_proxy 全 UP、0 runaway(harness)、内存 350G 可用(本机 .29，pretrain worker 在跑 5×~55GB 属别线不碰)。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 非本线)。下一步：1213 arm0-4 收口→scan_rerun_queue --apply 清 infra→eval_deepseek_6x500.sh→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 13:55 wake2201：例行巡检(无新令，续 wake2200)。🔑 新 key 复核再 PASS：providers.json[deepseek].apiKey tail=8aa0785e + model_keys.json[deepseek-v4-pro-cloud].key tail=8aa0785e(与用户令尾部 044c8aa0785e 一致、len=72)；curl chat/completions → HTTP 200。✅ 403=0、429 瞬时被 adaptive 吸收(arm0 12:54/13:49 两次 429→并发 3→1，随后 clean ramp 回 2-3)。✅ 1213 arm0-4 driver 全活(PPID=1)持续产出 patch(arm0 最新 13:49、arm4 13:53)，taskfiles=226/237/234/204/236、非空 patch(>1k)=159/177/191/152/131；arm5 qiming 500/500 收口。✅ 4 组 SWE-bench 推进(均≤500 ✓)：qwen=310/312/290/294/297(68)、kimi=357/350/420/338/373(145)、glm=362/336/360/355/342(125)、flash=367/366/397/419/390(121)。✅ TB 6×89 已收口。✅ 25 run_verified_full+5 qiming+6 watcher+36 gw_proxy 全 UP、0 runaway、内存 349G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 非本线)。下一步：1213 arm0-4 收口→scan_rerun_queue --apply 清 infra→eval_deepseek_6x500.sh→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
<!-- 📦 wake2200 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2199 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2198 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2197 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2196 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2195 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2194 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2193 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 12:45 wake2192：例行巡检(无新令，续 wake2191，复核 1213 恢复推进)。✅ 新 key 复核 PASS：providers.json[deepseek.settings.apiKey]+model_keys.json[deepseek-v4-pro-cloud] 均 tail=044c8aa0785e(新 key 正确、len=72)；gw_proxy 9100-9105 六进程 /proc/environ keytail=044c8aa0785e。✅ 1213 arm0-4 driver 全活(PPID=1，PID 2054950/2057354/2065378/2070465/2073097)，patch-produced 持续(arm0 12:34~12:40 连续产出 3677B/2090B/1854B patch)，workers 被 429 压到 3(arm0)、pending≈296；arm5 qiming(PID 2196471)re-run 185 pending 推进中([2/185]matplotlib-13989 PATCH 1116B，[3/185]14623 进行中，~87s/题)。✅ 403=0(旧 quota 403 已消失)、429 瞬时(arm0-4 近 1h log=94/72/83/106/136)被 retry+adaptive 吸收。✅ TB 6×89 全收口：dedup=89/89×6 臂 pending=0，valid=4/5/17/21/23/23、cap_fail=66/66/64/57/50/46、infra=19/18/8/11/16/20(⚠️ infra 共 92 题待按有效口径重跑后再 eval)。✅ 4 组 SWE-bench 文件数推进：qwen arm0-4=304/306/285/289/286、kimi=349/346/408/333/359、glm=358/333/355/352/338、flash=355/354/385/407/381。✅ 25 run_verified_full+5 qiming+6 watcher+36 gw_proxy 全 UP，TB harbor 已退出(收口正常)。✅ 0 runaway、内存 353G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 非本线)。下一步：1213 arm0-4 收口→scan_rerun_queue--apply 清 infra→eval_deepseek_6x500.sh→gen_report；TB infra 92 题重跑→eval_terminalbench_6x89.sh；4 组 SWE-bench 收口后 eval。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 12:3x wake2191：🔧 修复 1213 组 stale 403-poisoned 空 patch 未重跑问题(12-15 用户令§2 深层落实)。定位：arm0-4 有 1264 个 0-token 空 patch 文件(旧 wrong-key 时代 403 污染)被 is_predicted() 因 _rerun_done+wall>10 误判「能力失败」SKIP，未进重跑队列⇒若不修会污染最终 Pass@1。动作：① scan_rerun_queue.py --apply 删除 1264 文件(arm0-4=245/269/242/253/255，distinct=294)；② 重启 5 driver(新 PID 2054950/2057354/2065378/2070465/2073097，gw_proxy 9100-9104 未动、新 key tail=44c8aa0785e 不变)。结果：pending 升至 296/299/294/315/299(原 212/197/217/220/214)，重启后 0 quota-blocked、patch-produced 正常推进。✅ 新 key 复核 PASS(providers.json deepseek.settings.apiKey + model_keys.json 同 tail ...785e，curl /v1/models HTTP 200)。✅ 其余 5 组(qwen/kimi/glm/flash/TB)不受影响继续；26 run_verified_full+8 qiming+6 watcher+gw_proxy 全 UP，内存 355G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17)。eval+gen_report 待各 predict 收口后执行。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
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
<!-- ✅ 2026-12-15 10:2x wake2179：例行巡检(无新令，续 wake2178)。🔧 修复 qwen arm4(cline-patched) driver 死亡：上轮 13:45 起跑、今晨 10:02 处理完 500 题后正常退出，但 235 题 git-fetch 失败(blocked)+13 quota-blocked+2 infra 未补齐(共 237 待重跑)。已用 launch 同构 env 重启(PPID=1 PID=381578)：checkpoint resume 生效、237 题回 pending 重跑、模型 cline-qwen3.8-27b 正确、workers=4(adaptive current)。⚠️ is_predicted 对 quota-blocked 且 wall>10s 题判 True 跳过(13 题未进重跑队列，报告单列 infra 但不自动补齐)。✅ 现 24 SWE-bench driver 全活(20 run_verified_full+4 qiming，ppid=1)+2 TB harbor(arm0/1 resume；arm2/3/4/5 收口 89/89)+6 watcher+gw_proxy 全 UP。✅ 去重计数(均≤上限 ✓)：TB dedup=75/75/89/89/89/89 valid=4/5/17/21/23/23 pending=1/1/0/0/0/0；SWE-bench arm0-4(≤500 ✓)：qwen=291/295/274/277/264(arm5=61)、kimi=320/332/383/309/347(arm5=131)、glm=350/321/348/346/326(arm5=108)、flash=333/332/355/383/347(arm5=103)、1213=432/444/422/421/443(arm5=500)。⚔️ 1213 deepseek quota 仍 403：v2 helper attempt72 10:07 仍 HTTP 403 空 body 未恢复(arm0-4 已退出、arm5 收口 500)。⚠️ 已枯竭 >18h，建议用户检查 deepseek-v4-pro key 额度。✅ 0 runaway、内存 363G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2178 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2177 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 10:0x wake2177：例行巡检(无新令，续 wake2176)。✅ TB 计数 bug 修复复核交付：commit a2a352de51 在 origin/main，count_tb_progress.py 输出 dedup 全 ≤89(141 虚高已消除)。✅ 24 SWE-bench driver 全活(20 run_verified_full+4 qiming，ppid=1)+3 TB harbor(arm0/1 resume+arm5；arm2/3/4 收口 89/89)+6 adaptive_429_watcher(ppid=1)+gw_proxy 6 端口全 UP。✅ 去重计数(均≤上限 ✓)：TB dedup=75/75/89/89/89/89 valid=4/5/17/21/23/23 pending=1/1/0/0/0/0；SWE-bench arm0-4(≤500 ✓)：qwen=290/293/273/277/263(arm5=60)、kimi=317/332/382/307/345(arm5=131)、glm=348/320/347/346/325(arm5=108)、flash=332/332/353/380/346(arm5=103)、1213=431/443/421/420/442(arm5=499)。⚔️ 1213 deepseek quota 仍 403：v2 helper 仍 HTTP 403 空 body 未恢复(arm0-4 已退出、arm5 收口 499)。⚠️ 已枯竭 >18h，建议用户检查 deepseek-v4-pro key 额度。✅ 0 runaway、内存 356G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2176 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2175 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2175 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2174 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2174 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 09:3x wake2173：🔧 修复 3 个 qiming 驱动崩溃。发现 qwen/kimi/glm 三组 arm5 qiming 分别在 09:17/08:50/08:52 以 KeyError:'wall_s' 崩溃(根因：三驱动 12-14 13:45-13:47 启动时加载的是修复前旧代码，跑了 ~19h 后首次撞上 git-fetch-blocked 空字段分支才崩；修复 commit 3d59d75d23 已于 01:59 落盘但旧进程没重载)。🔧 已用修复后脚本重启 3 个 qiming 驱动(PPID=1，checkpoint resume 生效，SKIP 已预测题)：qwen pending=441/500、kimi=370/500、glm=395/500，均正常推进无再崩。✅ 现 SWE-bench driver=24 全活(20 run_verified_full+4 qiming，含 flash qiming pending=444 正常)+3 TB harbor(arm0/1/5)+6 watcher+gw_proxy UP。✅ 去重计数(均≤上限 ✓)：TB dedup=73/73/89/89/89/86 valid=4/5/17/21/23/21 pending=1/1/0/0/0/1；SWE-bench(≤500 ✓)：qwen=288/289/270/272/259(arm5=60)、kimi=315/327/375/299/341(arm5=130)、glm=346/314/345/344/321(arm5=105)、flash=326/330/349/367/342(arm5=102)、1213=431/443/421/420/442(arm5=499)。⚔️ 1213 deepseek quota 仍 403：v2 helper attempt68 09:27 仍 HTTP 403 空 body 未恢复(arm0-4 已退出、arm5 收口 499，剩 ~70-90 题待 quota 恢复后补)。⚠️ 已枯竭 >18h，建议用户检查 deepseek-v4-pro key 额度。✅ 0 runaway、内存 359G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2173 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2172 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2172 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 09:2x wake2171：例行巡检(无新令，续 wake2170)。✅ 24 SWE-bench driver 全活(20 run_verified_full+4 qiming，ppid=1)+3 TB harbor(arm0/1 resume+arm5；arm2/3/4 已收口 89/89)+6 adaptive_429_watcher(ppid=1)+gw_proxy 41 进程全 UP。✅ 去重计数(均≤上限 ✓)：TB dedup=71/71/89/89/89/84 valid=4/4/17/21/23/21 pending=1/1/0/0/0/1(arm1 69→71、arm5 83→84 推进)；SWE-bench arm0-4(≤500 ✓)：qwen=285/287/268/271/254(arm5=59)、kimi=313/325/372/298/341(arm5=130)、glm=346/314/344/343/320(arm5=105)、flash=325/327/347/362/338(arm5=101)、1213=431/443/421/420/442(arm5=499，qiming 已退出=收口)。⚔️ 1213 deepseek quota 仍 403：v2 helper(PID 1141528)attempt65 08:57 仍 HTTP 403 空 body 未恢复(arm0-4 已退出、arm5 收口 499)。⚠️ 已枯竭 >16h 白天仍未恢复，建议用户检查 deepseek-v4-pro key 额度。✅ adaptive 并发：qwen/kimi/glm current=4、flash current=1(429 压 floor)、TB current=4(clean 0 429)、1213=4(死)、saturation 全 None、mode=work。✅ 0 runaway(harness)、内存 358G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。✅ git 本线干净(脏文件全 submodule workdir+别线 untracked)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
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
                                              当前动作:   🔧 本轮(wake2205)恢复 1213 并发：wake2204 重启的 arm0-4 driver 卡 serial workers=1(驱动只在启动读一次 adaptive current，17:42 读到 429 风暴 floor=1 后不再重读)。reset current→6 + 按 PID 杀旧 driver + 重启 5 driver 读 current=6(parallel pending=263/250/254/273/252)。⚠️ deepseek key 夜间仍重度限流(bump 6 后 18:02-18:04 即 429，自适应 6→3→1 回退)，可持续并发≈1-2。新 key tail=044c8aa0785e PASS。
                                             下一步:     1213 arm0-4 收口(pending→0) → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(4 部分精简+有效口径+模型身份核验节)→ 4 组新 SWE-bench 收口后 eval → TB infra 92 题重跑(需定 900s 超时口径)→ eval_terminalbench_6x89.sh → 各组 trace 归档。
                                             阻塞:         无硬阻塞；1213 arm0-4 predict 运行中(deepseek key 夜间仍限流，自适应并发≈1-2，收口需数小时) + 其余 4 组 SWE-bench predict 运行中。TB 已收口并出报告；TB infra 92 题(超时型)重跑待定 900s 超时口径。arm5 qiming 26/185 慢(≈1800s/题，待收口)。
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
