# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

> 🔴 **用户令 · 2026-12-16 08:2x（最高优先）· 本机 ops 中继：若不在 → 拉起来**（详见 `BAIZE_HARNESS_TASK.md` 顶部）：`pgrep -af baize_ops_relay.sh` 看本机 relay 在不在；不在则 `setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &` 拉起（⚠️ 同机只留一个实例，先 `pgrep -af relay` 看别的线是否已起；`STATE` 写死 `.last_run_id.17` 起前先 cat）；已在则确认健康。记录到本 MEMORY 顶部 + daily。**背景**：relay 自 12-12 01:44 RUN 366 后 4 天无回执。

WAITING: 0
ETA: (实测 2026-12-18 09:57 刷新(T54) · 主窗口 T2=09:52→now + 短窗 T3=19:57→now · 速度=两时间点有效文件数差÷时长；有效=model_patch 非空；剩余工作=pending+infra(待 resume) · 证据 manifests/eta_t4_20261217.json + eta_compute.py)
  1213_deepseek: ✅ **报告已出 07:25**(report_harness_6way_deepseek_v4_pro_500_1213_deepseek6x500_zh.html) · Pass@1 arm0-5 = 61.4/63.6/62.8/62.4/60.4/25.8%（arm5 qiming 25.8% 明显低，负结果照写）· 0 infra
  kimi1214:     ✅ 全 6 臂收口(wr=1=arm5 django-14999 infra) · eval 运行中(arm0 345/arm1 317/arm2 366 done ~09:54 → arm3/arm4 ~1h/臂 + arm5 docker ~1.7h) · 报告 ETA 12-18 ~13:40
  glm1214:      收口 16.1h~16.6h(12-19 02:01~02:32) / 报告 12-19 08:01~08:32 · 瓶颈 arm5(wr58) · arm2/arm3/arm4 已收口、arm0/arm1 仍跑(valid 448/443/469/478/473+a5=385)
    flash1214:    收口 25.7h~31.0h(12-19 11:39~16:56) / 报告 12-19 17:39~22:56 · 瓶颈 arm5(wr99) · **arm0-4 全收口**(arm0 08:51 干净收口 0infra)、仅 arm5 qiming 跑(valid 484/463/485/478/491+a5=354)
        qwen1214:     收口 143.9h~160.8h(12-24 09:50~12-25 02:47) / 报告 12-24 15:50~12-25 08:47 · 瓶颈 arm5 qiming(wr267，串行硬瓶颈，最大不确定项) · arm4 已收口、arm0/arm1/arm2/arm3 重跑中(valid 349/332/424/425/405+a5=213)
      TB 6x89:      已收口(12-14 报告已出 report_terminalbench_6x89_1214_doubao_tb6x89_zh.html)；enableBash 修复后重跑另计(依赖 SWE 收口)
       区间口径: 最快=T2→now 主窗口题/h / 最慢=T3→now 短窗题/h(短窗噪声大，为0退主窗口)；eval+gen_report 固定≈6h(1211 实测 5.7h)。1213 报告已出；kimi eval 中；glm/flash/qwen 依次收口后逐组 eval(错峰：避免多组 docker eval 抢内存)。
              假设(对 ETA 方向): ①白天同事抢 key→429 降并发=延后，夜间爬坡=提前；②arm5 qiming 串行硬瓶颈=延后(qwen 最重 wr267，最大不确定项)；③infra 空patch 二次 resume=延后(已计入 wr)；④key 稳定=提前。逐臂 valid/剩余/速度全表见 manifests/eta_t4_20261217.json。
<!-- 📦 wake2538 心跳原文（wake2538：例行巡检，无新令，续 wake2537。inbox 无本线新令(mtime 12-12 08:55 未变)。✅ kimi eval 运行中(PID 613042 ppid=1：arm0 done 07:48 resolved=345、arm1 done 08:49 resolved=317、arm2 zhulong-policy done 09:54 resolved=366、arm3 zhulong-policy medium 进行中，~1h/臂串行 → arm5 docker ~1.7h → 报告 ETA ~13:40)。✅ predict 全活 9 条(3 run_qiming arm5: qwen 437097/flash 2981062/glm 4190104 + 6 run_verified_full: glm arm0 689709/arm1 2838183 + qwen arm0 2131834/arm1 2131836/arm2 3723287/arm3 1606659 均 ppid=1)+ 6 adaptive watcher + gw_proxy(9100-9155 全 UP)+ eval_kimi(613042)。flash arm0-4 全收口、仅 arm5 qiming 跑；glm arm0/arm1+arm5、qwen arm0-3+arm5 继续收口。0 runaway(本线无 >50GB RSS/>800%CPU；高RSS ~63GB×N 全 pretrain py310 别线不碰)、内存 271G 可用、load 59(主 pretrain)。ops relay 健康(4104252 ppid=1)。ETA T54 09:57 复测(eta_compute.py 刷新 manifests/eta_t4_20261217.json)：1213 报告已出✅/kimi wr1(收口+eval 中，报告 ~13:40)/glm wr58(16.1~16.6h)/flash wr99(25.7~31.0h，arm0-4 全收口)/qwen wr267(143.9~160.8h)。progress(valid)：1213 433/439/455/441/406+a5=496✅、qwen 349/332/424/425/405+a5=213、kimi 487/444/496/474/475+a5=417✅、glm 448/443/469/478/473+a5=385、flash 484/463/485/478/491+a5=354。ERROR=0。WAITING=0。 -->
<!-- 📦 wake2531~wake2537 心跳原文 ×7 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2526~wake2527 心跳原文（wake2526：1213 deepseek 报告已出 07:25 Pass@1 arm0-5=61.4/63.6/62.8/62.4/60.4/25.8%·0 infra；kimi eval 起 613042；qwen arm3(2154715)退出留 55 infra→scan_rerun_queue 删 55→重启 run_verified_full PID 1606659 resume 500。wake2527：例行巡检，kimi eval arm0 done 345/500→arm1 起 07:48 ~1h/臂→报告 ~13:00；qwen arm3 resume 预热中；ETA T48 08:01 kimi wr1/glm wr65 17.6~17.8h/flash wr108 27.2~33.7h/qwen wr272 142.7~162.9h；predict 全活 0 runaway、ops relay 4104252 健康）→ daily-memories-harness/2026-12-18.md
<!-- 📦 wake2529 心跳原文（wake2529：例行巡检，无新令，续 wake2528。inbox 无本线新令(mtime 12-12 08:55 未变)。✅ kimi eval 运行中(PID 613042 ppid=1：arm0 done 345/500=69.0%、arm1 eval 进行中 PID 1144857 ~25min，~1h/臂串行 → 报告 ETA ~13:00)。qwen arm3 resume(PID 1606659 ppid=1)运行中(重跑 55 infra)。✅ predict 全活：4 run_qiming arm5(qwen 437097/flash 2981062/glm 4190104 ppid=1，kimi DONE)+ 8 run_verified_full(flash arm0:689707 / glm arm0:689709/arm1:2838183 / qwen arm0:2131834/arm1:2131836/arm2:3723287/arm3:1606659 均 ppid=1)+ 6 adaptive watcher + gw_proxy(9100-9155 全 UP)+ eval_kimi(613042)。0 runaway(本线无 >50GB RSS/>800%CPU；高RSS 全 pretrain py310 别线不碰)、内存 ~279G 可用、load 主 pretrain。ops relay 健康(4104252 ppid=1)。ETA T50 08:12 复测(eta_compute.py 刷新 manifests/eta_t4_20261217.json)：1213 报告已出✅/kimi wr1(已收口+eval 中，报告 ~13:00)/glm wr65(17.7~18.1h)/flash wr106(26.5~32.9h)/qwen wr271(144.5~163.7h)，与 T49 同口径无实质变化。progress(valid)：1213 433/439/455/441/406+a5=496✅、qwen 347/329/408/408/405+a5=210、kimi 487/444/496/474/475+a5=417✅、glm 441/439/469/478/473+a5=380、flash 484/463/485/478/491+a5=349。ERROR=0。WAITING=0。 -->
<!-- 📦 wake2530 心跳原文（wake2530：例行巡检，无新令，续 wake2529。inbox 无本线新令(mtime 12-12 08:55 未变)。✅ kimi eval 运行中(PID 613042 ppid=1：arm0 done report.json=486/500、arm1 eval 进行中 report.json=335/500@08:18，~1h/臂串行 → 报告 ETA ~13:00)。qwen arm3 resume(PID 1606659 ppid=1)运行中(重跑 55 infra)。✅ predict 全活：3 run_qiming arm5(qwen 437097/flash 2981062/glm 4190104 全 ppid=1，kimi DONE)+ 6 run_verified_full(flash arm0:689707 / glm arm0:689709/arm1:2838183 / qwen arm0:2131834/arm1:2131836/arm2:3723287/arm3:1606659 均 ppid=1)+ 6 adaptive watcher + gw_proxy(37 个，9100-9155 全 UP)+ eval_kimi(613042)。0 runaway(本线无 >50GB RSS/>800%CPU；高RSS 全 pretrain py310 别线不碰)、内存正常、load 主 pretrain。ops relay 健康(4104252 ppid=1)。ETA T50 08:12 后 6min 同口径无实质变化不重测：1213 报告已出✅/kimi wr1(已收口+eval 中)/glm wr65(17.7~18.1h)/flash wr106(26.5~32.9h)/qwen wr271(144.5~163.7h)。ERROR=0。WAITING=0。）→ daily-memories-harness/2026-12-18.md
<!-- 📦 wake2528 心跳原文（wake2528：例行巡检，无新令，续 wake2527。inbox 无本线新令(mtime 12-12 08:55 未变)。✅ kimi eval 运行中(PID 613042 ppid=1：arm0 done 345/500=69.0%、arm1 eval 进行中 PID 1144857，~1h/臂串行 → 报告 ETA ~13:00)。qwen arm3 resume(PID 1606659 ppid=1)运行中(重跑 55 infra)。✅ predict 全活：4 run_qiming arm5(qwen 437097/flash 2981062/glm 4190104 ppid=1，kimi DONE)+ 8 run_verified_full(flash arm0:689707 / glm arm0:689709/arm1:2838183 / qwen arm0:2131834/arm1:2131836/arm2:3723287/arm3:1606659 均 ppid=1)+ 6 adaptive watcher + gw_proxy(9100-9155 全 UP)+ eval_kimi(613042)。0 runaway(本线无 >50GB RSS/>800%CPU；高RSS ~64GB 全 pretrain py310 别线不碰)、内存 ~276G 可用、load 主 pretrain。ops relay 健康(4104252 ppid=1)。ETA T49 08:06 复测(eta_compute.py 刷新 manifests/eta_t4_20261217.json)：1213 报告已出✅/kimi wr1(已收口+eval 中，报告 ~13:00)/glm wr65(17.6~17.9h)/flash wr107(26.5~33.0h)/qwen wr272(143.7~163.5h)，与 T48 同口径无实质变化。progress(valid)：1213 433/439/455/441/406+a5=496✅、qwen 347/328/407/408/405+a5=210、kimi 487/444/496/474/475+a5=417✅、glm 440/438/469/478/473+a5=380、flash 480/463/485/478/491+a5=349。ERROR=0。WAITING=0。 -->
<!-- 📦 wake2525 心跳原文（wake2525：✅ kimi 全 6 臂收口——arm0-4 各 500 pred、arm5=499 pred(1 infra django-14999 git-fetch 持续失败 rc=-1 wall=0 两次 retry 均 fail) ⇒ 新建参数化通用 eval 脚本 eval_swebench_6x500_any_model.sh（镜像 eval_deepseek_6x500.sh，按 MODEL/RUN_TAG 参数化，config_hash 变可选、preflight 变非致命 warn）→ 06:43 setsid 启动 kimi eval（arm0 eval 跑中 500 instances workers=8 PID 613042 ppid=1）。⚠️ kimi preflight：arm2 plugin.ready=499/arm3=498 vs case_count=500（2-3 case 审计缺 plugin.ready，predict 后 audit 可能被收尾清理；报告 policy selfcheck 将标未通过，待报告期核对是否真 1-2 case 未载 policy）。✅ 1213 eval 5/6 done(arm0-4 resolved 307/318/314/312/302)、arm5 qiming docker ~60%(300/496@06:44 ~5s/it 快于预估 → ~07:00 收)→ 报告 ETA ~07:20。✅ flash arm1 已收口(501)。✅ predict 全活 14 条(4 run_qiming arm5 + 10 run_verified_full + 6 adaptive watcher + gw_proxy 9100-9155 UP + 1 eval_deepseek 307384 + 1 eval_kimi 613042)，0 runaway、内存 ~281G 可用、load 主 pretrain。ops relay 健康(4104252 ppid=1)、inbox 未变。T46 06:44 复测 eta_compute.py：kimi wr1(已收口+eval 已启)/glm wr71(19.2~19.6h)/flash wr115(30.3~37.5h)/qwen wr275(141.3~164.0h)、progress(valid) 1213 433/439/455/441/406+a5=496✅·qwen 344/323/382/407/405+a5=208·kimi 487/444/496/474/475+a5=417·glm 436/434/469/478/473+a5=375·flash 458/463/485/478/491+a5=341）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2524 心跳原文（例行巡检，无新令，续 wake2523：修复 qwen arm2 停滞(同 arm0/arm1 模式)——arm2 1263684 已退出留 63 infra 0-token 空 patch +1 pending ⇒ scan_rerun_queue --arms 2 --apply 删 63 → 重启 run_verified_full(zhulong-policy/low/9112) PID 3723287 resume loaded 500 重跑 64 题；glm arm4 3159395 已正常收口(473+27cap=500 0infra)；1213 eval 5/6 done arm5 qiming docker 版 06:15:56 起 ~16min@06:25 ~13s/it → ~1.7h → 报告 ETA ~08:15；ETA T45 06:25 复测(eta_compute.py)：kimi wr3(0.5h)/glm wr71(18.9~19.0h)/flash wr117(31.4~38.8h)/qwen wr276(144.4~166.8h)、progress 1213 433/439/455/441/406+a5=496✅·qwen 343/323/380/406/405+a5=207·kimi 487/444/496/474/475+a5=417·glm 436/432/469/478/473+a5=375·flash 456/462/485/478/491+a5=339）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2523 心跳原文（例行巡检，无新令，续 wake2522：1213 eval 5/6 done arm0-4 全收(resolved 307/318/314/312/302)、arm5 qiming 06:15:56 起 docker 版 swebench eval 进行中(15/496@06:19 ~13s/it → ~1.7h → ~08:05 收)→报告 ETA ~08:15；ETA T44 06:19 复测(eta_compute.py)：kimi wr5(0.8h)/glm wr71(18.9h)/flash wr117(31.1~38.6h)/qwen wr276(143.1~166.0h)、progress 同 wake2522）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2522 心跳原文（例行巡检，无新令，续 wake2521：1213 eval 4/6 done arm4 cline-patched 05:12:29 起 PID 1978365 进行中 ~63min 近收、arm5 qiming 将起 ~62min → 报告 ETA ~07:30；ETA 不重测(T43 05:40 后 36min 同口径无实质变化)、progress 同 wake2521）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2521 心跳原文（例行巡检，无新令，续 wake2520：1213 eval 4/6 done arm4 cline-patched 05:12:29 起 PID 1978365 进行中 ~59min(将 06:15 收)、arm5 qiming 06:15 起 ~62min 收 → 报告 ETA ~07:30；ETA 不重测(T43 05:40 后 31min 同口径无实质变化)、progress 同 wake2520）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2520 心跳原文（例行巡检，无新令，续 wake2519：1213 eval 4/6 done arm4 cline-patched 05:12:29 起进行中 ~26min、T43 05:40 复测 eta_compute.py 刷新 manifests/eta_t4_20261217.json → kimi wr7(1.2h)/glm wr76(20.3~20.5h)/flash wr120(30.7~38.9h)/qwen wr279(150.5~172.6h)、progress 1213 433/439/455/441/406+a5=496✅·qwen 341/321/377/403/405+a5=205·kimi 487/444/496/474/475+a5=414·glm 433/429/469/478/472+a5=372·flash 451/462/485/478/491+a5=338、同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2519 心跳原文（例行巡检，无新令，续 wake2518：1213 eval 4/6 done arm4 cline-patched 05:12:29 起进行中 ~20min、T42 05:32 复测 eta_compute.py 刷新 manifests/eta_t4_20261217.json → kimi wr8(1.3h)/glm wr76(20.2~20.3h)/flash wr120(30.3~38.7h)/qwen wr279(148.8~171.6h)、progress 1213 433/439/455/441/406+a5=496✅·qwen 341/319/377/402/405+a5=205·kimi 487/444/496/474/475+a5=413·glm 432/429/469/478/471+a5=372·flash 450/462/485/478/491+a5=338、同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2518 心跳原文（例行巡检，无新令，续 wake2517：1213 eval 4/6 done arm4 cline-patched 05:12 起进行中 ~16min、progress 刷新 qwen 341/319/377/402/405+a5=204·kimi a5=413·glm a5=372·flash a5=337、ETA 同口径无实质变化 T41 05:19 后 9min 不重测）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2517 心跳原文（例行巡检，无新令，续 wake2516：1213 eval 4/6 done arm4 cline-patched 05:12 起进行中 ~12min、ETA 同口径无实质变化 T41 05:19 后 4min 不重测）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2516 心跳原文（例行巡检，无新令，续 wake2515：1213 eval 4/6 done arm4 cline-patched 进行中 ~6min、T41 05:19 复测 ETA 同口径无实质变化 kimi wr10→9/flash 123→122/glm 76/qwen 280）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2515 心跳原文（例行巡检，无新令，续 wake2514：1213 eval 4/6 done arm4 cline-patched 05:12 起、T40 05:14 复测 ETA 同口径无实质变化 kimi wr16→10/glm 81→76/flash 126→123/qwen 282→280）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2514 心跳原文（例行巡检，无新令，续 wake2513：1213 eval 3/6 done arm3 eval 中 04:10 起 ~1h/臂、T39 04:36 复测 ETA 同口径无实质变化 kimi wr18→16）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2513 心跳原文（例行巡检，无新令，续 wake2512：1213 eval 3/6 done arm3 进行中、qwen arm0/arm1 重启后 etime 11m、T38 04:30 复测 ETA 同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2512 心跳原文（例行巡检，无新令，续 wake2511：1213 eval 3/6 done arm3 04:10 起、T37 04:25 复测 ETA 同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2511 心跳原文（例行巡检，无新令，续 wake2510：本轮修复 qwen arm0/arm1 停滞——arm0(zhulong low 9110)/arm1(zhulong medium 9111) run_verified_full 进程已退出(03:58/03:36)、剩 33/25 infra 0-token 空 patch ⇒ scan_rerun_queue --arms 0,1 --apply 删 58 → 重启 run_verified_full(zhulong/thinking low+medium/PORT 9110+9111/qwen3.8-27b)，新 PID 2131834(arm0)/2131836(arm1) ppid=1、env 核验全对、resume loaded 500；1213 eval 3/6 done(PID 307384 ppid=1：arm0/1/2 done、arm3 eval 中 zhulong-policy，全 6 臂串行 ~1h/臂)；1213 arm5 已全收口(496+4cap 0infra)；predict 全活 15 条：4 run_qiming arm5(qwen 437097/kimi 2525561/glm 4190104/flash 2981062 全 ppid=1) + 11 run_verified_full[flash arm0:689707/arm1:1077645 / glm arm0:689709/arm1:2838183/arm4:3159395 / qwen arm0:2131834/arm1:2131836/arm2:1263684/arm3:2154715 均 ppid=1] + 6 adaptive watcher + 39 gw_proxy(9100-9155 全 UP) + 1 eval_deepseek(307384)；0 runaway(本线无 >50GB RSS/>800%CPU；高RSS 全 pretrain py310 别线，不碰)、内存 ~280G 可用、load(主 pretrain)；ops relay 健康(4104252 ppid=1)、inbox 未变(12-12 08:55)。ETA T36 04:14 复测(eta_compute.py 刷新 manifests/eta_t4_20261217.json)：1213 收口+eval 报告 ~07:30(实测 ~1h/臂) / kimi 3.4~3.6h arm5 wr20 / glm 21.6h arm5 wr81 / flash 36.9~45.6h arm5 wr129 / qwen 155.8~178.6h arm5 wr282 同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2510 心跳原文（例行巡检，无新令，续 wake2509）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2507~wake2509 心跳原文 ×3 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
                                                          <!-- 📦 wake2340~wake2340 心跳原文 ×1 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-16.md -->
                                                          <!-- 📦 wake2341~wake2488 心跳原文 ×52 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-17.md -->
                                                          <!-- 📦 wake2489~wake2506 心跳原文 ×18 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
        <!-- 📦 wake2430~wake2441 心跳原文（12 条例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
         <!-- ✅ 2026-12-17 18:12 wake2441：例行巡检(无新令，续 wake2440)。ETA 用户令(12-17)已交付、TB zhulong-none RCA 已收口不动。✅ ops relay 健康(1 实例)。✅ predict 全活(9 run_verified_full + 5 run_qiming arm5 + 6 adaptive watcher + 38 gw_proxy，均 ppid=1)。0 runaway(本线无 >50GB RSS / >800%CPU，高RSS ~60G 全 pretrain py310 别线)。内存 ~293G 可用、load ~28(主 pretrain)。📊 进度(文件数，收口≈500；a2/a3=zhulong-policy、a4=cline-patched、a5=qiming)：1213 501/501/496/500/501+a5=491(arm0/1/3/4 收口、arm2 剩4、arm5 剩9=最接近收口)、qwen 492/497/464/467/471+a5=195(arm5 剩305 串行硬瓶颈)、kimi 501×5+a5=418(arm0-4 收口、arm5 剩82)、glm 501/449/501/501/417+a5=380(arm1/4/5 瓶颈)、flash 483/484/501/501/501+a5=377(arm0/1/5 瓶颈)。无组 6 臂全收口→不触发 eval(1213 最接近：arm2 剩4 + arm5 剩9)。ERROR=0。WAITING=0。 -->
        <!-- 📦 wake2437~wake2439 心跳原文(例行巡检，无新令)→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2414~wake2429 心跳原文（16 条例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->

      <!-- 📦 wake2409~wake2413 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2401~wake2408 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2379~wake2393 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2369~wake2378 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2357~wake2358 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2351~wake2356 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2345~wake2350 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2315~wake2339 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake222~wake2314 心跳原文 ×140 条（例行巡检/已归档）→ daily-memories-harness/2026-12-15 与 2026-12-16.md -->
<!-- 📦 wake2121 归档 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake1851~wake2120 心跳原文 ×12 条（例行巡检/已归档）→ daily-memories-harness/2026-12-13 与 2026-12-14 与 2026-12-15 与 2026-12-16.md -->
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
PHASE:        Phase 10 · 五组并发评测并行：(A) deepseek-v4-pro SWE-bench 6×500（1213_deepseek6x500 ✅ **报告已出 07:25**）· (B) qwen3.8-27b / kimi-k2.6 / glm-5.2 / deepseek-v4-flash 4 组 SWE-bench 6×500 运行中（kimi 已收口+eval 中）· (C) TB doubao 6×89 已收口（1214_doubao_tb6x89）
               已完成:       (A) 1211_doubao6x500 保全 PRESERVED · deepseek 6×500 canary/preflight/全量起跑 · gen_report 模型身份核验节 · quota 多轮枯竭+隔离+resume · 429 自适应回退三件套落地(adaptive_429_watcher.py / scan_rerun_queue.py / per-run_tag 状态)。(B) 报告精简规范(6way/10way 4 部分) · experiment_registry 更新 · 通用 launch_swebench_6x500_any_model.sh + launch/eval_terminalbench 脚本 + 4 harbor adapter 落地 · 4 组 SWE-bench canary 全过 + 500 放量 · TB 6×89 全量放行。✅ TB 计数 bug 修复(去重计数，判据 dedup/valid ≤89、SWE-bench ≤500)。✅ 1213_deepseek6x500 全 6 臂收口(valid 433/439/455/441/406/495，infra=0 pending=0) + eval 触发(01:10 PID 307384)。✅ ETA 用户令(12-17)交付：5 组 + TB 逐臂速度/剩余/收口时间/报告 ETA 已按实测速度落盘(eta_measure.py / eta_compute.py / manifests/eta_t4_20261217.json)。
                                          当前动作:    例行巡检(wake2538)。无新令。✅ 1213 deepseek 报告已出、flash arm0-4 全收口(仅剩 arm5 qiming)。kimi eval 运行中(PID 613042 ppid=1：arm0 done 07:48 resolved=345、arm1 done 08:49 resolved=317、arm2 zhulong-policy done 09:54 resolved=366、arm3 zhulong-policy medium 进行中，~1h/臂串行 → arm5 docker ~1.7h → 报告 ETA ~13:40)。qwen arm3 resume(PID 1606659)运行中。ETA T54 09:57 复测(eta_compute.py 刷新 manifests/eta_t4_20261217.json)：1213 报告已出✅/kimi wr1(收口+eval 中)/glm wr58 16.1~16.6h / flash wr99 25.7~31.0h / qwen wr267 143.9~160.8h（瓶颈均 arm5 qiming）。predict 全活 9 条(3 run_qiming arm5: qwen 437097/flash 2981062/glm 4190104 + 6 run_verified_full: glm arm0 689709/arm1 2838183 + qwen arm0 2131834/arm1 2131836/arm2 3723287/arm3 1606659 均 ppid=1)+ 6 adaptive watcher + gw_proxy(9100-9155 全 UP)+ eval_kimi(613042)，0 runaway、内存 271G 可用、load 59(主 pretrain)、ops relay 健康(4104252)。
                      下一步:     kimi eval 后台跑(arm3/arm4 serial ~1h/臂→arm5 docker ~1.7h → ~13:40 收)→gen_report→kimi 6way 报告。glm arm0/arm1、flash arm5、qwen arm0-3 继续并行收口。glm/flash/qwen 依次收口后逐组 eval(错峰，避免多组 docker eval 抢内存)。全部 SWE-bench 收口后 → 翻 fork act enableBash→true → 重跑 TB 6×89 → eval 重出数。
                     阻塞:        无硬阻塞。arm5 qiming 串行硬瓶颈(qwen wr267/glm wr58/flash wr99)。qwen arm5 降速仍为 ETA 最大不确定项。kimi arm5 1 题 django-14999 git-fetch 持续失败已按 infra 单列、不阻塞 eval。scan_rerun_queue arm5 分支 flag tok>0(过宽)、arm5 收口不走它、直接重启 run_qiming_predict。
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

<!-- 📦 wake 心跳原文 ×1 条（例行巡检/已归档）→ daily-memories-harness/2026-12-13.md -->
