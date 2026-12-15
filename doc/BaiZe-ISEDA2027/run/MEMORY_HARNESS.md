# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-15 12:1x wake2190：例行巡检(无新令，续 wake2189，复核 12-15 用户令交付态)。✅ 新 key HTTP 200 复核 PASS：providers.json[deepseek.settings.apiKey] tail=...785e、model_keys.json[deepseek-v4-pro-cloud].key tail=...785e 一致；curl http://agi-gateway.cxmt.com/cloud/v1/models HTTP 200。✅ 1213 arm0-4 driver 全活(PPID=1，PID 2161036/2169770/2171092/2183113/2183992，resume loaded 500，pending≈212 补跑中)，日志持续 patch-produced(12:10-12:13 连续产出)，403=0(旧 quota 消失)、429 偶发被 adaptive 吸收(并发 4→2→1，current=2/sat=4/mode=work)。✅ 1213 有效口径 valid/abilityfail/infra：arm0=140/55/245、arm1=145/51/269、arm2=162/36/242、arm3=139/42/253、arm4=120/80/255、arm5=316/1/183(arm5 files=500)。✅ 其余 4 组 valid(≤500 ✓)：qwen=108/110/149/151/147(arm5=62)、kimi=233/186/297/227/240(arm5=127)、glm=139/158/149/141/150(arm5=112)、flash=132/136/221/222/231(arm5=98)。✅ TB dedup=88/89/89/89/89/89 valid=4/5/17/21/23/23(arm0 pending=1、arm1-5 收口；arm0 harbor resume 仍在跑)。✅ 27 run_verified_full+5 qiming+6 watcher+gw_proxy 全 UP，0 runaway，内存 359G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17)。eval+gen_report 待各 predict 收口后执行。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 12:0x wake2189：例行巡检(无新令，续 wake2188，复核 12-15 用户令交付态)。✅ 新 key 复核 PASS：gw_proxy 9100-9105 六进程 /proc/environ key_tail=044c8aa0785e(新 key 正确)、key_len=72、upstream=/cloud；model_keys.json[deepseek-v4-pro-cloud] 同 tail。✅ 1213 arm0-4 driver 全活(PPID=1，PID 2161036/2169770/2171092/2183113/2183992，cmdline --workers 8、adaptive current=4、429 时 4→2)，checkpoint resume 补跑 pending，日志持续 patch-produced(11:39~12:01 连续产出，wall 100~900s)。✅ 1213 valid_patch 推进：arm0-4=139/137/156/135/114(wake2188 为 137/133/151/131/111)，arm5 qiming 收口 500。✅ 429 仍瞬时出现(arm0-4 log 403/429 行 54/32/34/26/58)但被 gw_proxy retry 5/5 + adaptive 降并发吸收，无 403(旧 quota 403 已消失)。✅ 其余组 valid_patch(≤500)：qwen=106/107/148/150/144(arm5=61)、kimi=231/185/294/226/239(arm5=126)、glm=139/157/148/141/149(arm5=111)、flash=132/136/221/222/231(arm5=97)；TB dedup=86/88/89/89/89/89 valid=4/5/17/21/23/23(arm0/1 各 pending=1、arm2-5 收口)。✅ 27 run_verified_full+9 qiming+6 watcher+gw_proxy 全 UP。✅ 0 runaway、内存 353G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17)。eval+gen_report 待各 predict 收口后执行。ERROR=0。WAITING=1(6 组 predict 运行中)。 -->
<!-- ✅ 2026-12-15 11:5x wake2188：🔴 用户令(12-15 最新)执行——deepseek-v4-pro 换新 key + 恢复 1213 组，已交付。① 新 key 核验 PASS：providers.json(deepseek.settings.apiKey)+model_keys.json[deepseek-v4-pro-cloud].key 均=...e13f4f37-836a-48a5-b149-044c8aa0785e；curl /v1/models + /v1/chat/completions 均 HTTP 200(模型 deepseek-v4-pro-260813)。② gw_proxy 9100-9105 已用新 key(/proc/environ 确认 key_tail=...044c8aa0785e)，403=0(旧 quota 403 消失)，仅瞬时 429 被 retry 吸收。③ 1213 arm0-4 driver 实为运行中(etime~7h，PID 2161036/2169770/2171092/2183113/2183992，workers=4，checkpoint resume 补跑 pending，patch-produced 持续)——此前 MEMORY「arm0-4 已退出」系误报(实为 ~04:15 已用新 key 重启并正常推进)；arm5 qiming 收口 500。④ adaptive 并发 current 已 1→4 reset(work cap)。⑤ 1213 arm0-4 pending≈212/197/217/220/214(含 ~145 infra 空 patch 重跑+~64 无文件+能力空答)，valid_patch≈137/133/151/131/111，ETA 数小时。⑥ 其余 5 组(TB/qwen/kimi/glm/flash)不受影响继续。eval+gen_report 待 1213 predict 收口后执行。ERROR=0。WAITING=1(1213 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2186 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 11:4x wake2187：例行巡检(无新令，续 wake2186)。✅ 32 harness driver 全活(20 run_verified_full+4 qiming+2 TB harbor resume+6 watcher，ppid=1)+gw_proxy 全 UP。✅ 去重计数(均≤上限 ✓)：TB dedup=80/81/89/89/89/89 valid=4/5/17/21/23/23 pending=1/1/0/0/0/0(arm1 80→81 推进)；SWE-bench arm0-4(≤500 ✓)：qwen=297/300/280/282/277(arm5=63)、kimi=333/341/393/323/352(arm5=137)、glm=355/330/351/349/334(arm5=114)、flash=343/341/375/397/373(arm5=107)、1213=432/444/422/421/443(arm5=500 收口)。⚔️ 1213 deepseek quota 仍 403：v2 helper(PID 1141528)每 10min 探测、11:27 attempt80 仍 HTTP 403 空 body 未恢复(arm0-4 已退出、arm5 收口 500)。⚠️ 已枯竭 >20h，建议用户检查 deepseek-v4-pro key 额度。✅ adaptive 并发：qwen/kimi/glm/TB current=4(work)、flash=1(429 压 floor last_429 11:37)、1213=4(死)、saturation 全 None。✅ 0 harness runaway(高 CPU/RSS 全 pretrain 非本线)、内存 354G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2185 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2184 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 11:04 wake2183：例行巡检(无新令，续 wake2182)。✅ 24 SWE-bench driver 全活(20 run_verified_full+4 qiming，ppid=1)+2 TB harbor(arm0/1 resume；arm2/3/4/5 收口 89/89)+6 adaptive_429_watcher(ppid=1)+gw_proxy 全 UP。✅ 去重计数(均≤上限 ✓)：TB dedup=79/76/89/89/89/89 valid=4/5/17/21/23/23 pending=1/1/0/0/0/0(arm0 76→79 推进)；SWE-bench arm0-4(≤500 ✓)：qwen=295/298/278/280/273(arm5=63)、kimi=326/340/389/316/350(arm5=135)、glm=353/328/350/348/333(arm5=113)、flash=340/337/370/392/366(arm5=106)、1213=431/443/421/420/442(arm5=499 收口)。⚔️ 1213 deepseek quota 仍 403：v2 helper(PID 1141528)每 10min 探测、10:57 attempt77 仍 HTTP 403 空 body 未恢复(arm0-4 已退出、arm5 收口 499)。⚠️ 已枯竭 >19h，建议用户检查 deepseek-v4-pro key 额度。✅ adaptive 并发：qwen/kimi/glm/TB current=4(work)、flash=1(429 压 floor)、1213=4(死)、saturation 全 None；flash/TB 端口 9140-9155 gw_proxy 429=0(clean)。✅ 0 runaway、内存 364G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2182 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2181 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2180 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2179 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 10:2x wake2179：例行巡检(无新令，续 wake2178)。🔧 修复 qwen arm4(cline-patched) driver 死亡：上轮 13:45 起跑、今晨 10:02 处理完 500 题后正常退出，但 235 题 git-fetch 失败(blocked)+13 quota-blocked+2 infra 未补齐(共 237 待重跑)。已用 launch 同构 env 重启(PPID=1 PID=381578)：checkpoint resume 生效、237 题回 pending 重跑、模型 cline-qwen3.8-27b 正确、workers=4(adaptive current)。⚠️ is_predicted 对 quota-blocked 且 wall>10s 题判 True 跳过(13 题未进重跑队列，报告单列 infra 但不自动补齐)。✅ 现 24 SWE-bench driver 全活(20 run_verified_full+4 qiming，ppid=1)+2 TB harbor(arm0/1 resume；arm2/3/4/5 收口 89/89)+6 watcher+gw_proxy 全 UP。✅ 去重计数(均≤上限 ✓)：TB dedup=75/75/89/89/89/89 valid=4/5/17/21/23/23 pending=1/1/0/0/0/0；SWE-bench arm0-4(≤500 ✓)：qwen=291/295/274/277/264(arm5=61)、kimi=320/332/383/309/347(arm5=131)、glm=350/321/348/346/326(arm5=108)、flash=333/332/355/383/347(arm5=103)、1213=432/444/422/421/443(arm5=500)。⚔️ 1213 deepseek quota 仍 403：v2 helper attempt72 10:07 仍 HTTP 403 空 body 未恢复(arm0-4 已退出、arm5 收口 500)。⚠️ 已枯竭 >18h，建议用户检查 deepseek-v4-pro key 额度。✅ 0 runaway、内存 363G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2178 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake2177 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 10:0x wake2177：例行巡检(无新令，续 wake2176)。✅ TB 计数 bug 修复复核交付：commit a2a352de51 在 origin/main，count_tb_progress.py 输出 dedup 全 ≤89(141 虚高已消除)。✅ 24 SWE-bench driver 全活(20 run_verified_full+4 qiming，ppid=1)+3 TB harbor(arm0/1 resume+arm5；arm2/3/4 收口 89/89)+6 adaptive_429_watcher(ppid=1)+gw_proxy 6 端口全 UP。✅ 去重计数(均≤上限 ✓)：TB dedup=75/75/89/89/89/89 valid=4/5/17/21/23/23 pending=1/1/0/0/0/0；SWE-bench arm0-4(≤500 ✓)：qwen=290/293/273/277/263(arm5=60)、kimi=317/332/382/307/345(arm5=131)、glm=348/320/347/346/325(arm5=108)、flash=332/332/353/380/346(arm5=103)、1213=431/443/421/420/442(arm5=499)。⚔️ 1213 deepseek quota 仍 403：v2 helper 仍 HTTP 403 空 body 未恢复(arm0-4 已退出、arm5 收口 499)。⚠️ 已枯竭 >18h，建议用户检查 deepseek-v4-pro key 额度。✅ 0 runaway、内存 356G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2176 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 09:47 wake2175：例行巡检(无新令，续 wake2174)。✅ TB 计数 bug 修复已复核交付：commit a2a352de51 已在 origin/main，count_tb_progress.py 产出 dedup 全 ≤89(141 虚高已消除)。✅ 24 SWE-bench driver 全活(20 run_verified_full+4 qiming，ppid=1)+3 TB harbor(arm0/1 resume+arm5；arm2/3/4 收口)+6 watcher+gw_proxy UP。✅ 去重计数(均≤上限 ✓)：TB dedup=75/75/89/89/89/89 valid=4/5/17/21/23/23 pending=1/1/0/0/0/0；SWE-bench arm0-4(≤500 ✓)：qwen=290/292/272/275/261(arm5=60)、kimi=317/330/382/306/345(arm5=130)、glm=348/318/346/345/324(arm5=107)、flash=330/331/352/379/346(arm5=103)、1213=432/444/422/421/443(arm5=500)。⚔️ 1213 deepseek quota 仍 403：v2 helper attempt69 09:37 仍 HTTP 403 空 body 未恢复(arm0-4 已退出、arm5 收口 500)。⚠️ 已枯竭 >18h，建议用户检查 deepseek-v4-pro key 额度。✅ 0 runaway、内存 356G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2175 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 09:37 wake2174：例行巡检(无新令，续 wake2173)。✅ 24 SWE-bench driver 全活(20 run_verified_full+4 qiming，ppid=1)+3 TB harbor(arm0/1 resume+arm5；arm2/3/4 收口)+6 watcher+gw_proxy 37 进程全 UP。✅ 去重计数(均≤上限 ✓)：TB dedup=75/75/89/89/89/89 valid=4/5/17/21/23/23 pending=1/1/0/0/0/0(arm0/1 73→75 推进)；SWE-bench arm0-4(≤500 ✓)：qwen=288/289/272/275/261(arm5=60)、kimi=316/330/380/303/342(arm5=130)、glm=347/317/346/345/323(arm5=106)、flash=330/330/349/373/343(arm5=102)、1213=431/443/421/420/442(arm5=500 收口)。⚔️ 1213 deepseek quota 仍 403：v2 helper attempt68 09:27 仍 HTTP 403 空 body 未恢复(arm0-4 已退出、arm5 收口 500)。⚠️ 已枯竭 >18h，建议用户检查 deepseek-v4-pro key 额度。✅ adaptive：qwen/kimi/glm current=4、flash=1(429 压 floor)、TB=4(clean)、saturation 全 None。✅ 0 runaway、内存 356G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2174 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 09:3x wake2173：🔧 修复 3 个 qiming 驱动崩溃。发现 qwen/kimi/glm 三组 arm5 qiming 分别在 09:17/08:50/08:52 以 KeyError:'wall_s' 崩溃(根因：三驱动 12-14 13:45-13:47 启动时加载的是修复前旧代码，跑了 ~19h 后首次撞上 git-fetch-blocked 空字段分支才崩；修复 commit 3d59d75d23 已于 01:59 落盘但旧进程没重载)。🔧 已用修复后脚本重启 3 个 qiming 驱动(PPID=1，checkpoint resume 生效，SKIP 已预测题)：qwen pending=441/500、kimi=370/500、glm=395/500，均正常推进无再崩。✅ 现 SWE-bench driver=24 全活(20 run_verified_full+4 qiming，含 flash qiming pending=444 正常)+3 TB harbor(arm0/1/5)+6 watcher+gw_proxy UP。✅ 去重计数(均≤上限 ✓)：TB dedup=73/73/89/89/89/86 valid=4/5/17/21/23/21 pending=1/1/0/0/0/1；SWE-bench(≤500 ✓)：qwen=288/289/270/272/259(arm5=60)、kimi=315/327/375/299/341(arm5=130)、glm=346/314/345/344/321(arm5=105)、flash=326/330/349/367/342(arm5=102)、1213=431/443/421/420/442(arm5=499)。⚔️ 1213 deepseek quota 仍 403：v2 helper attempt68 09:27 仍 HTTP 403 空 body 未恢复(arm0-4 已退出、arm5 收口 499，剩 ~70-90 题待 quota 恢复后补)。⚠️ 已枯竭 >18h，建议用户检查 deepseek-v4-pro key 额度。✅ 0 runaway、内存 359G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2173 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 09:10 wake2172：例行巡检(无新令，续 wake2171)。✅ 24 SWE-bench driver 全活(20 run_verified_full+4 qiming，ppid=1)+3 TB harbor(arm0/1 resume+arm5；arm2/3/4 已收口 89/89)+6 adaptive_429_watcher(ppid=1)+gw_proxy 41 进程全 UP。✅ 去重计数(均≤上限 ✓)：TB dedup=73/73/89/89/89/85 valid=4/5/17/21/23/21 pending=1/1/0/0/0/1(arm0/1 71→73、arm5 84→85 推进)；SWE-bench arm0-4(≤500 ✓)：qwen=286/288/269/271/258(arm5=59)、kimi=314/326/372/298/341(arm5=130)、glm=346/314/344/343/320(arm5=105)、flash=325/329/348/363/339(arm5=101)、1213=431/443/421/420/442(arm5=499，qiming 已退出=收口)。⚔️ 1213 deepseek quota 仍 403：v2 helper(PID 1141528)attempt66 09:07 仍 HTTP 403 空 body 未恢复(arm0-4 已退出、arm5 收口 499)。⚠️ 已枯竭 >16h 白天仍未恢复，建议用户检查 deepseek-v4-pro key 额度。✅ adaptive 并发：qwen/kimi/glm current=4、flash current=1(429 压 floor)、TB current=4(clean 0 429)、1213=4(死)、saturation 全 None、mode=work。✅ 429 计数：4 组新群端口段 9110/9120/9130/9140/9150 全 0 新增(clean)；1213 端口 9100-9105 历史累计 4901/5381/5025/4418/5856/1532 无新增(臂死)。✅ 0 runaway(harness)、内存 363G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。✅ git 本线干净(脏文件全 submodule workdir+别线 untracked)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2172 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 09:2x wake2171：例行巡检(无新令，续 wake2170)。✅ 24 SWE-bench driver 全活(20 run_verified_full+4 qiming，ppid=1)+3 TB harbor(arm0/1 resume+arm5；arm2/3/4 已收口 89/89)+6 adaptive_429_watcher(ppid=1)+gw_proxy 41 进程全 UP。✅ 去重计数(均≤上限 ✓)：TB dedup=71/71/89/89/89/84 valid=4/4/17/21/23/21 pending=1/1/0/0/0/1(arm1 69→71、arm5 83→84 推进)；SWE-bench arm0-4(≤500 ✓)：qwen=285/287/268/271/254(arm5=59)、kimi=313/325/372/298/341(arm5=130)、glm=346/314/344/343/320(arm5=105)、flash=325/327/347/362/338(arm5=101)、1213=431/443/421/420/442(arm5=499，qiming 已退出=收口)。⚔️ 1213 deepseek quota 仍 403：v2 helper(PID 1141528)attempt65 08:57 仍 HTTP 403 空 body 未恢复(arm0-4 已退出、arm5 收口 499)。⚠️ 已枯竭 >16h 白天仍未恢复，建议用户检查 deepseek-v4-pro key 额度。✅ adaptive 并发：qwen/kimi/glm current=4、flash current=1(429 压 floor)、TB current=4(clean 0 429)、1213=4(死)、saturation 全 None、mode=work。✅ 0 runaway(harness)、内存 358G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。✅ git 本线干净(脏文件全 submodule workdir+别线 untracked)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
<!-- 📦 wake2171 心跳原文 → daily-memories-harness/2026-12-15.md -->
<!-- ✅ 2026-12-15 09:03 wake2170：例行巡检(无新令，续 wake2169)。✅ 24 SWE-bench driver 全活(20 run_verified_full+4 qiming，ppid=1)+3 TB harbor(arm0/1 resume+arm5；arm2/3/4 已收口 89/89)+6 adaptive_429_watcher(ppid=1)+gw_proxy 全 UP。✅ 去重计数(均≤上限 ✓)：TB dedup=71/69/89/89/89/83 valid=4/4/17/21/23/21 pending=1/1/0/0/0/1(arm0 69→71、arm1 68→69 推进，arm5=83)；SWE-bench arm0-4(≤500 ✓)：qwen=285/287/268/270/253(arm5=59)、kimi=312/324/372/297/341(arm5=130)、glm=346/314/344/342/320(arm5=105)、flash=324/325/346/362/338(arm5=100)、1213=431/443/421/420/442(arm5=500，qiming 已退出=收口)。⚔️ 1213 deepseek quota 仍 403：v2 helper(PID 1141528)attempt64 08:47 仍 HTTP 403 空 body 未恢复(arm0-4 已退出、arm5 收口 500)。⚠️ 已枯竭 >15h 白天仍未恢复，建议用户检查 deepseek-v4-pro key 额度。✅ adaptive 并发：qwen/kimi/glm current=4、flash current=1(429 压 floor)、TB current=4(clean 0 429)、1213=4(死)、saturation 全 None、mode=work。✅ 0 runaway(harness)、内存 359G 可用。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。✅ git 本线干净(脏文件全 submodule workdir+别线 untracked)。ERROR=0。WAITING=1(1213 quota 硬枯竭等待恢复 + 5 组 predict 运行中)。 -->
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
                                           当前动作:   🔴 12-15 最新令已交付(wake2188)并在本轮复核：deepseek-v4-pro 换新 key 生效 + 1213 组恢复。① 新 key HTTP 200：providers.json[deepseek.settings.apiKey]+model_keys.json[deepseek-v4-pro-cloud] 均 tail=...785e，curl /cloud/v1/models 200。② gw_proxy 9100-9105 已用新 key，403=0(旧 quota 403 消失)，仅瞬时 429 被 adaptive 吸收。③ 1213 arm0-4 driver 运行中(resume loaded 500，pending≈212 补跑，patch-produced 持续，并发 4→2→1 current=2)，arm5 files=500。④ 1213 valid/abilityfail/infra=140/55/245、145/51/269、162/36/242、139/42/253、120/80/255、arm5=316/1/183。⑤ 其余 5 组(TB/qwen/kimi/glm/flash)正常推进。
                                           下一步:     1213 arm0-4 收口(pending→0，infra 重跑补齐) → scan_rerun_queue --apply 清 infra → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(4 部分精简+有效口径，模型身份核验节)→ 4 组新 SWE-bench 收口后 eval → TB 89 收口后 eval_terminalbench_6x89.sh → 各组 trace 归档。
                                           阻塞:         无硬阻塞(旧 deepseek quota 403 已解除)；1213 arm0-4 predict 运行中(infra≈242-269/臂待重跑，并发受 429 压到 2-1，数小时收口) + 其余 4 组 SWE-bench + TB predict 运行中。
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
