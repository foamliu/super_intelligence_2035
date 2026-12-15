# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-15 22:5x wake2212：例行巡检(无新令，续 wake2211)。✅ RCA 产物复核在盘(manifests/tb_zhulong_none_rca_20261215.json + report_terminalbench_6x89_...html，已随 711a54d08a 落库，无需再动)。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 只读，均非 harness)。✅ 5 组 predict 全活推进，逐臂「有效(非空patch)/quota_blocked」计数：1213 deepseek arm0-4=220/138、234/130、243/114、212/136、193/154、arm5 qiming=332；qwen=140/206、141/208、193/137、195/136、201/149、arm5=83；kimi=322/109、241/159、356/104、282/105、317/116、arm5=165；glm=174/218、191/176、185/208、179/211、185/188、arm5=155；flash=163/276、168/268、270/218、260/239、287/189、arm5=128。⚠️ 所有空 patch 均带 _quota_blocked/_rate_limited 标记(=429 infra，非能力)，将由 scan_rerun_queue --apply 收口时清理重跑；夜间共享 key 限流仍重(1213 429total=54511、flash=28945)。✅ adaptive 按 run_tag 独立：1213=2(off)、qwen/kimi/glm=10(clean)、flash=1(429)；6 adaptive_429_watcher 全活(ppid=1)、gw_proxy UP、0 harness runaway(高 CPU/RSS 全为 pretrain launcher 别线不碰)、内存 345G 可用、load 31。⚠️ predict 进程 24 个(5 组×5 臂应为 25)，瞬时缺 1 个 zhulong-policy driver，patch 仍在产出、非停滞，下一轮复核。下一步：任一组 6 臂收口→scan_rerun_queue --apply 清 quota_blocked→eval→gen_report(4 部分精简+有效口径)；SWE-bench none 臂全收口后→翻 fork enableBash→重跑 TB 6×89。ERROR=0。WAITING=1(5 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 22:5x wake2211：例行巡检(无新令，续 wake2210 RCA 收尾后)。✅ RCA 产物复核在盘：manifests/tb_zhulong_none_rca_20261215.json(3641B)+reports/report_terminalbench_6x89_1214_doubao_tb6x89_zh.html(7826B)已随 commit 711a54d08a 落库。✅ 6 组 predict 全活：1213 deepseek arm0-4 驱动全活(PPID=1，PID 1556158/1558295/1569513/1570376/1577826)，目录计数 arm0-4=356/363/356/349/347(非空 patch、无 <200B 空壳)，最新 patch 22:37~22:48 连续产出(arm0 22:48:00 最新)、arm5 qiming=497；4 组 SWE-bench 推进(均≤500 ✓)：qwen=346/350/330/331/350(arm5=86)、kimi=430/399/461/385/433(186)、glm=392/366/393/388/372(169)、flash=438/435/487/499/475(165)。✅ 6 adaptive_429_watcher 全活(ppid=1)、gw_proxy 41 进程 UP、0 harness runaway(高 CPU/RSS 全为 pretrain launcher 别线不碰)、内存 347G 可用、load 30。✅ inbox 仅 RUN366(posttrain/.17 非本线)，无本线新令。下一步：1213 arm0-4 收口→scan_rerun_queue --apply 清 infra→eval_deepseek_6x500.sh→gen_report(4 部分精简+有效口径)；4 组 SWE-bench 收口 eval；等 SWE-bench none 臂收口→翻 fork enableBash→重跑 TB 6×89。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 22:3x wake2210：🔴 RCA 完成——TB 6×89 zhulong-none 低分 = harness 缺陷（无命令执行工具），非能力失败。证据（manifests/tb_zhulong_none_rca_20261215.json + 逐题 result.json stdout）：arm0(none-low) 97×run_approved_command+1×run 全部被拒「unavailable tool」、arm1(none-medium) 90×run_approved_command+run_command/shell/execute_shell_command 被拒；而 arm2/3(policy) run_approved_command 482/591 次 0 拒、arm4(cline-patched) run_commands 921 次 0 拒。根因链：eda_platform fork 的 act 模式 ToolPresets.act 设 enableBash=false（commit 04ab4771，2026-11-06），命令执行工具 run_commands 仅 act 之外(yolo)或 agent-policy-engine 插件(run_approved_command)提供；TB zhulong.py none 臂无插件→无任何命令工具，agent 只能 read/search/editor，逐条 shell 调用被拒→4.5%/5.6%。同题对照：headless-terminal/nginx-request-logging/openssl-selfsigned-cert 三题 arm0 命令调用被拒、arm2 成功。vr=None 的题(arm0=6)全带 exception=infra，无误记 cap_fail。✅ 处置：eval_terminalbench_6x89.sh 已修口径(同时出 pass/89 与 pass/(89-infra))+none 臂标 suspect/RCA，报告已重出(reports/report_terminalbench_6x89_1214_doubao_tb6x89_zh.html，7.3KB)。⚠️ 修复方案：fork act 预设 enableBash→true(策略插件已 deny raw shell，安全)或 --yolo(改工具集，不推荐)；但 fork 与正在跑的 SWE-bench 1213/1214 none 臂共用，**须等 SWE-bench none 臂收口后再翻 + 重跑 TB**，否则污染在跑臂。SWE-bench 隐含影响：none 臂 58%/62.8% 也是 editor-only 得出，同受此 bug 影响(后续单独核)。✅ 6 组 predict 照常：1213 arm0-4 全活补跑、4 组 SWE-bench 推进、TB 已收口。✅ 0 runaway、内存 348G 可用。下一步：等 SWE-bench 收口→翻 fork enableBash→重跑 TB 6×89→eval 重出数；期间续 1213/4 常规巡检。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 18:5x wake2209：例行巡检(无新令，续 wake2208)。🔑 新 key 复核 PASS：model_keys.json[deepseek-v4-pro-cloud].key tail=044c8aa0785e(len=72)；直连 curl /cloud/v1/chat/completions → HTTP 200、model=deepseek-v4-pro-260813。✅ 1213 arm0-4 driver 全活(PPID=1，PID 1556158/1558295/1569513/1570376/1577826)，progress(patch/no_patch/quota)：arm0=206/145/149、arm1=224/127/149、arm2=234/122/144、arm3=202/149/149、arm4=184/154/162——各臂仍剩 ~145-162 quota_blocked(429) 待重试补齐。arm5 qiming(PID 2196471)497 文件推进。⚠️ deepseek key 夜间仍限流：gw_proxy 429 累计 arm0-4=1640/1374/1493/1714/1745，adaptive current=1(floor)，patch 仍在缓增(arm0 18:51 最新 3160B)。✅ 4 组 SWE-bench 推进(均≤500 ✓)：qwen=334/336/317/320/327(77)、kimi=402/377/460/367/407(160)、glm=381/351/381/376/354(152)、flash=409/407/443/454/435(142)；adaptive current qwen/kimi/glm=10(clean)、flash=1(429)。✅ 6 个 adaptive_429_watcher 全活(ppid=1)。✅ TB 6×89 已收口(dedup=89×6、infra 92 题待定超时口径)。✅ 0 runaway(harness)、内存 346G 可用、load 30。✅ inbox 无本线新令。下一步：1213 各臂 quota_blocked→0(夜间 key 松后)收口→scan_rerun_queue --apply→eval_deepseek_6x500.sh→gen_report(4 部分精简+有效口径)；4 组 SWE-bench 收口→eval；TB infra 92(超时型)重跑前定超时口径。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 18:4x wake2208：例行巡检(无新令，续 wake2207)。🔑 新 key 复核 PASS：model_keys.json[deepseek-v4-pro-cloud].key tail=044c8aa0785e(len=72，与用户令尾部一致)；生产链路持续产 patch 证明 key 生效。✅ 1213 arm0-4 driver 全活(PPID=1，PID 1556158/1558295/1569513/1570376/1577826，port 9100-9104)，patch-produced 持续(arm0 18:45 最新 1864B)，taskfiles=254/272/263/242/260、非空(>1k)=189/212/219/187/151；**scan_rerun_queue 1213 infra_empty=0**(stale 403 空 patch 已清、正在补齐)；arm5 qiming(PID 2196471)496 文件 re-run 推进。⚠️ deepseek key 夜间仍限流：adaptive current=1(floor)、429_total=47171、ok/429 交替 retry 吸收，wall 185-858s/题。✅ 4 组 SWE-bench 推进(均≤500 ✓)：qwen=334/335/316/318/327(arm5=77)、kimi=399/376/460/366/405(160)、glm=380/351/380/375/353(152)、flash=406/404/441/452/433(142)；adaptive current qwen/kimi/glm=10(clean)、flash=1(429)。✅ TB 6×89 已收口：dedup=89×6、pending=0、valid=4/5/17/21/23/23、cap_fail=66/66/64/57/50/46、infra=19/18/8/11/16/20(共92)。🔍 **新发现：TB infra 92 题绝大多是 AgentTimeoutError(900-1800s 超时)，非 429/quota** ⇒ 原样重跑不会收敛，需定「超时=能力 vs infra」口径后再重跑(详见下一步)。✅ 0 runaway(harness，pretrain worker 5×~65GB 属 .29 别线不碰)、内存 351G 可用、load 35。✅ inbox 无本线新令。下一步：1213 arm0-4+arm5 收口→eval_deepseek_6x500.sh→gen_report(4 部分精简+有效口径)；4 组 SWE-bench 收口→scan_rerun_queue --apply 清 infra→eval；TB infra 92 题(超时型)重跑前先定超时口径。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 18:29 wake2207：例行巡检(无新令，续 wake2206，复核 1213 换 key 补跑推进)。🔑 新 key 复核 PASS：providers.json[deepseek.settings] model=deepseek-v4-pro-cloud + apiKey tail=044c8aa0785e(len=72) + model_keys.json[deepseek-v4-pro-cloud].key tail=044c8aa0785e(len=72)，两处与用户令尾部一致。✅ 1213 arm0-4 driver 全活(PPID=1，PID 1556158/1558295/1569513/1570376/1577826)，持续产非空 patch(最新 1-4min 前)：arm0 4208B/arm1 4665B/arm2 2530B/arm3 1977B/arm4 5410B；taskfiles=247/263/257/237/257、非空(>1k)=181/202/212/181/147。✅ arm5 qiming(PID 2196471)496 文件 re-run 推进中(最新 7min 前 3357B)。⚠️ deepseek key 夜间仍限流：adaptive current=1(floor)、429_total=46936、last_429 18:25/last_ok 18:28(交替、retry 吸收)。✅ 4 组 SWE-bench 推进(均≤500 ✓)：qwen arm0-4=332/334/316/316/326(77)、kimi=398/375/460/365/403(159)、glm=380/349/380/374/353(150)、flash=405/403/439/450/432(141)；adaptive current qwen/kimi/glm=10(clean)、flash=1(429)。✅ TB 6×89 已收口。✅ 0 runaway、内存 351G 可用、load 35。✅ inbox 无本线新令(RUN366=posttrain/.17 非本线)。下一步：1213 arm0-4+arm5 收口→scan_rerun_queue --apply 清 infra→eval_deepseek_6x500.sh→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 18:22 wake2206：例行巡检(无新令，续 wake2205，复核 1213 换 key 补跑推进)。🔑 新 key 复核再 PASS：model_keys.json[deepseek-v4-pro-cloud].key tail=149-044c8aa0785e(len=72，与用户令尾部 044c8aa0785e 一致)+providers.json[deepseek.settings.apiKey] tail=149-044c8aa0785e(len=72，model=deepseek-v4-pro-cloud)；直连 curl /cloud/v1/chat/completions → HTTP 200、model=deepseek-v4-pro-260813。✅ 1213 arm0-4 driver 全活(PPID=1，PID 1556158/1558295/1569513/1570376/1577826，port 9100-9104)，持续产出非空 patch：arm0 18:17(1791B)、arm1 18:18(4032B)、arm2 18:19(3617B)、arm3 18:16(1583B)、arm4 18:17(1929B)；taskfiles=245/259/253/234/254。✅ 模型标签已修正(非 glm)：抽 arm0 最新 zhulong__django-11603 → model_name_or_path=zhulong-deepseek-v4-pro-cloud ✓。⚠️ deepseek key 夜间仍限流：adaptive current=1(floor)、last_429 18:19、ok/429 每 min 交替，retry 吸收(arm2 18:17 见 no-patch 0B=429 回退)。arm5 qiming(PID 2196471)[27/185]≈1800s/题(429/timeout 重，单 shard 慢，属 qiming harness 固有+key 限流)。✅ 4 组 SWE-bench 推进(均≤500 ✓)：qwen arm0-4=332/334/315/316/325(arm5=77)、kimi=396/375/460/365/401(159)、glm=379/348/379/374/353(149)、flash=403/401/438/449/431(140)。✅ TB 6×89 已收口。✅ 0 runaway、内存 352G 可用、load 31。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。下一步：1213 arm0-4+arm5 收口→scan_rerun_queue --apply 清 infra→eval_deepseek_6x500.sh→gen_report(4 部分精简+有效口径)。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
<!-- 📦 wake2205 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2204 心跳原文 → daily-memories-harness/2026-12-15.md -->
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
                                               当前动作:   例行巡检(wake2208，无新令)。🔑 新 key 复核 PASS(model_keys.json tail=044c8aa0785e len=72)。✅ 1213 arm0-4 driver 全活(PID 1556158/1558295/1569513/1570376/1577826)持续产非空 patch(arm0 18:45 最新)，taskfiles=254/272/263/242/260、非空(>1k)=189/212/219/187/151；**1213 scan_rerun_queue infra_empty=0**；arm5 qiming 496 文件 re-run 推进中。⚠️ deepseek key 夜间仍限流(adaptive current=1/429_total=47171、ok/429 交替 retry 吸收)。4 组 SWE-bench 推进(均≤500 ✓)：qwen=334/335/316/318/327(77)、kimi=399/376/460/366/405(160)、glm=380/351/380/375/353(152)、flash=406/404/441/452/433(142)；adaptive current qwen/kimi/glm=10(clean)、flash=1(429)。TB 6×89 已收口(dedup=89×6、infra 共92 题)。
                                               下一步:     1213 arm0-4+arm5 收口(pending→0) → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(4 部分精简+有效口径+模型身份核验节)→ 4 组新 SWE-bench 收口→scan_rerun_queue --apply 清 infra→eval → TB infra 92 题重跑(先定「超时=能力 vs infra」口径：抽样发现绝大多为 AgentTimeoutError 900-1800s 超时，非 429，原样重跑不会收敛)→ eval_terminalbench_6x89.sh → 各组 trace 归档。
                                               阻塞:         无硬阻塞；1213 arm0-4 predict 运行中(deepseek key 夜间仍限流，自适应并发≈1-2，收口需数小时) + 其余 4 组 SWE-bench predict 运行中。TB 已收口并出报告；TB infra 92 题(超时型)重跑待定超时口径(非 429，重跑前需定 900s/1200s/1800s 是否放宽)。arm5 qiming re-run 185 慢(≈1800s/题，待收口)。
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
