# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

> 🔴 **用户令 · 2026-12-16 08:2x（最高优先）· 本机 ops 中继：若不在 → 拉起来**（详见 `BAIZE_HARNESS_TASK.md` 顶部）：`pgrep -af baize_ops_relay.sh` 看本机 relay 在不在；不在则 `setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &` 拉起（⚠️ 同机只留一个实例，先 `pgrep -af relay` 看别的线是否已起；`STATE` 写死 `.last_run_id.17` 起前先 cat）；已在则确认健康。记录到本 MEMORY 顶部 + daily。**背景**：relay 自 12-12 01:44 RUN 366 后 4 天无回执。

WAITING: 0
ETA: (实测 2026-12-18 03:23 刷新(T34) · 主窗口 T2=09:52→now + 短窗 T3=19:57→now · 速度=两时间点有效文件数差÷时长；有效=model_patch 非空；剩余工作=pending(500-valid-infra-cap)+infra(待 resume) · 证据 manifests/eta_t4_20261217.json + eta_compute.py)
  1213_deepseek: ✅ 已全 6 臂收口(valid 433/439/455/441/406/496，0 infra) · eval 进行中(PID 307384：arm0 done 02:12 resolved=307/193、arm1 done 03:10、arm2 03:14 起 eval 中，全 6 臂串行) · 报告 ETA 12-18 ~09:23
  kimi1214:     收口 4.5h~4.7h(12-18 07:51~08:05) / 报告 12-18 13:51~14:05 · 瓶颈 arm5 qiming(wr26) · arm0-4 已收口(valid 487/444/496/474/475+a5=396)
  glm1214:      收口 21.5h~22.0h(12-19 00:54~01:20) / 报告 12-19 06:54~07:20 · 瓶颈 arm5(wr84) · arm2/arm3 已收口、arm0(689709)/arm1(2838183)/arm4(3159395) 仍跑(valid 425/420/469/478/446+a5=365)
   flash1214:    收口 46.3h~53.3h(12-20 01:39~08:42) / 报告 12-20 07:39~14:42 · 瓶颈 arm5(wr137) · arm2-4 已收口、arm0(689707)/arm1(1077645) 仍跑(valid 429/443/485/478/491+a5=322)
     qwen1214:     收口 162.3h~184.2h(12-24 21:41~12-25 19:36) / 报告 12-25 03:41~12-26 01:36 · 瓶颈 arm5 qiming(wr284，串行硬瓶颈，最大不确定项) · arm0-3 重跑中 arm4 已收口(valid 338/316/369/397/405+a5=200)
    TB 6x89:      已收口(12-14 报告已出 report_terminalbench_6x89_1214_doubao_tb6x89_zh.html)；enableBash 修复后重跑另计(依赖 SWE 收口)
     区间口径: 最快=T2→now 主窗口题/h / 最慢=T3→now 短窗题/h(短窗噪声大，为0退主窗口)；eval+gen_report 固定≈6h(1211 实测 6 臂 eval 串行 5.7h)。1213 已收口并触发 eval，其余 4 组依次收口后逐组 eval+gen_report。
            假设(对 ETA 方向): ①白天同事抢 key→429 降并发=延后，夜间爬坡=提前(现全组 adaptive clean)；②arm5 qiming 串行硬瓶颈=延后(qwen 最重：wr284，最大不确定项)；③infra 空patch 二次 resume=延后(已计入 work_remaining)；④key 稳定=提前。逐臂 valid/剩余/速度全表见 manifests/eta_t4_20261217.json。
                                                                                                                   <!-- 📦 wake2508 心跳原文（例行巡检，无新令：1213 eval 进行中(PID 307384 ppid=1，arm0 done resolved=307 failed=193、arm1 done 03:10、arm2 eval 中 run_verified_full eval zhulong-policy PID 1142934，全 6 臂串行 ~6h 后台)；1213 arm5 已全收口(496+4cap 0infra)；glm arm3(147798) 进程自然退出=收口(valid 478 cap22 pending0 wr0，之前 resume 36 已补齐，非停滞)；predict 全活 13 条：4 run_qiming arm5(qwen 437097/kimi 2525561/glm 4190104/flash 2981062 全 ppid=1) + 9 run_verified_full[flash arm0:689707/arm1:1077645 / glm arm0:689709/arm1:2838183/arm4:3159395 / qwen arm0:2328058/arm1:2328059/arm2:1263684/arm3:2154715 均 ppid=1] + 6 adaptive watcher + 39 gw_proxy(9100-9155 UP) + 1 eval_deepseek(307384)；0 runaway(本线无 >50GB RSS/>800%CPU；高RSS 全 pretrain_launcher py310 别线，不碰)、内存 ~275G 可用、load(主 pretrain)；ops relay 健康(4104252 ppid=1)、inbox 未变(12-12 08:55)。ETA T34 03:23 复测(eta_compute.py 刷新 manifests/eta_t4_20261217.json)：1213 收口+eval 报告 12-18 ~09:23 / kimi 4.5~4.7h arm5 wr26 / glm 21.5~22.0h arm5 wr84 / flash 46.3~53.3h arm5 wr137 / qwen 162.3~184.2h arm5 wr284 同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
                                                    <!-- 📦 wake2507 心跳原文（例行巡检，无新令：1213 eval 进行中 arm2(PID 307384 ppid=1，arm0 done 307/193、arm1 done 03:10、arm2 03:14 起 run_evaluation 1143605)；1213 arm5 全收口 496+4cap 0infra；predict 全活 15 条(4 run_qiming arm5 + 11 run_verified_full 全 ppid=1)+6 adaptive watcher+39 gw_proxy(9100-9155 UP)+1 eval_deepseek；0 runaway、内存 ~281G、load(主 pretrain)；ops relay 健康(4104252 ppid=1)、inbox 未变(12-12 08:55)。ETA T33 03:14 复测(eta_compute.py)：1213 收口+eval 报告 12-18 ~08:32 / kimi 4.9~5.2h arm5 wr28 / glm 22.1~22.4h arm5 wr85 / flash 45.4~52.9h arm5 wr137 / qwen 173.1~190.5h arm5 wr285 同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
                                                          <!-- 📦 wake2506 心跳原文（例行巡检，无新令：1213 eval 进行中(PID 307384 ppid=1，arm0 done resolved=307 failed=193 infra=0 已落盘 swebench_verified_full/reports/eval_ablate_0_1213_deepseek6x500_zhulong.json，arm1 eval 中 355/500 run_instance.log PID 828311 workers=8 ~6h 后台)；1213 arm5 已全收口(496+4cap 0infra)；predict 全活：4 run_qiming arm5(qwen 437097 214条/kimi 2525561 468+merged377/glm 4190104 423+merged351/flash 2981062 404+merged347，均近30min有落盘非停滞) + 10 run_verified_full[flash arm0:689707/arm1:1077645 / glm arm0:689709/arm1:2838183/arm3:147798/arm4:3159395 / qwen arm0:2328058/arm1:2328059/arm2:1263684/arm3:2154715] 全 ppid=1 + 6 adaptive watcher + 39 gw_proxy(9100-9155 UP)；0 runaway(本线无 >50GB RSS/>800%CPU，高RSS 全 pretrain py310 别线，不碰)、内存 ~281G 可用、load ~40(主 pretrain)；ops relay 健康(4104252 ppid=1)、inbox 未变(mtime 12-12 08:55)。ETA T32 距 02:31 仅 ~10min 不重测）→ daily-memories-harness/2026-12-18.md -->
                             <!-- 📦 wake2505 心跳原文（例行巡检，无新令：1213 eval 进行中(PID 307384 ppid=1，arm0 done resolved=307 failed=193 infra=0，arm1 02:12 起 eval 中 263/500 report.json，全 6 臂串行 ~6h 后台)；1213 arm5 已全收口(496+4cap 0infra)；predict 全活：4 run_qiming arm5(qwen 437097/kimi 2525561/glm 4190104/flash 2981062) + 10 run_verified_full[flash arm0:689707/arm1:1077645 / glm arm0:689709/arm1:2838183/arm3:147798/arm4:3159395 / qwen arm0:2328058/arm1:2328059/arm2:1263684/arm3:2154715] 全 ppid=1 + 6 adaptive watcher + 39 gw_proxy(9100-9155 UP)；0 runaway(本线无 >50GB RSS/>800%CPU，高RSS 全 pretrain_launcher py310 别线，不碰)、内存 ~283G 可用、load(主 pretrain)；ops relay 健康(4104252 ppid=1)、inbox 未变(mtime 12-12 08:55)。ETA 用户令(12-17)已交付 T32 02:31 复测(eta_compute.py 刷新 manifests/eta_t4_20261217.json)：1213 收口+eval 报告 12-18 08:32 / qwen 157.0~183.4h arm5 wr286 / kimi 6.0~6.8h arm5 wr34 / glm 21.0~22.1h arm5 wr86 / flash 48.5~55.6h arm5 wr140 同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
                            <!-- 📦 wake2504 心跳原文（例行巡检，无新令：1213 eval 进行中(PID 307384 ppid=1，arm0 done resolved=307 failed=193 infra=0，arm1 02:12 起 eval 中，全 6 臂串行 ~6h 后台)；1213 arm5 已全收口(496+4cap 0infra)；predict 全活：4 run_qiming arm5(qwen 437097/kimi 2525561/glm 4190104/flash 2981062) + 10 run_verified_full[flash arm0:689707/arm1:1077645 / glm arm0:689709/arm1:2838183/arm3:147798/arm4:3159395 / qwen arm0:2328058/arm1:2328059/arm2:1263684/arm3:2154715] 全 ppid=1 + 6 adaptive watcher + 39 gw_proxy(9100-9155 UP)；0 runaway(高RSS 全 pretrain_launcher py310 别线，不碰)、内存 ~279G 可用、load(主 pretrain)；ops relay 健康(4104252 ppid=1)、inbox 未变(mtime 12-12 08:55)。ETA 用户令(12-17)已交付 T31 02:25 复测(eta_compute.py 刷新 manifests/eta_t4_20261217.json)：kimi 6.0~6.7h/glm 20.7~21.9h/flash 50.9~57.0h/qwen 154.7~182.3h 同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
                            <!-- 📦 wake2502 心跳原文（例行巡检，无新令：1213 eval 进行中(PID 307384 ppid=1，arm0 eval 已完成 resolved=307 failed=193 infra=0，arm1 02:12 起 eval 中，全 6 臂串行 ~6h 后台)；1213 arm5 已全收口(valid 496 + 4 cap 能力空答 + 0 infra，scikit-learn-13142 resume 01:57 落盘填补，其余 4 空 patch 均 usage.total_tokens>0=能力非 infra)；predict 全活：4 run_qiming arm5(qwen 437097/kimi 2525561/glm 4190104/flash 2981062) + 10 run_verified_full[flash arm0:689707/arm1:1077645 / glm arm0:689709/arm1:2838183/arm3:147798/arm4:3159395 / qwen arm0:2328058/arm1:2328059/arm2:1263684/arm3:2154715] 全 ppid=1 + 6 adaptive watcher + 37 gw_proxy(9100-9155 UP)；0 runaway(本线无 >50GB RSS/>800%CPU，高RSS 全 pretrain_launcher py310 别线，不碰)、内存充裕、load(主 pretrain)；ops relay 健康(4104252 ppid=1)、inbox 未变(mtime 12-12 08:55)。ETA T30 02:16 复测(eta_compute.py 刷新 manifests/eta_t4_20261217.json)：kimi 6.4~7.3h/glm 21.1~22.3h/flash 49.5~56.4h/qwen 150.6~180.4h 同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
                          <!-- 📦 wake2503 心跳原文（例行巡检，无新令：1213 eval 进行中(PID 307384 ppid=1，arm0 done resolved=307 failed=193 infra=0，arm1 02:12 起 eval 中已落 2 run_instance.log，全 6 臂串行 ~6h 后台)；1213 arm5 已全收口(496+4cap 0infra)；predict 全活：4 run_qiming arm5(qwen 437097/kimi 2525561/glm 4190104/flash 2981062) + 10 run_verified_full[flash arm0:689707/arm1:1077645 / glm arm0:689709/arm1:2838183/arm3:147798/arm4:3159395 / qwen arm0:2328058/arm1:2328059/arm2:1263684/arm3:2154715] 全 ppid=1 + 6 adaptive watcher + 37 gw_proxy(9100-9155 UP)；0 runaway(高RSS 全 pretrain_launcher py310 别线，不碰)、内存 ~276G 可用、load ~38-139(主 pretrain)；ops relay 健康(4104252 ppid=1)、inbox 未变(mtime 12-12 08:55)。ETA 用户令(12-17)已交付 T30，距 02:16 仅 6min 不重测）→ daily-memories-harness/2026-12-18.md -->
                            <!-- 📦 wake2501 心跳原文（例行巡检，无新令：1213 eval 进行中(PID 307384 ppid=1，arm0 eval run_evaluation 已落盘 295 run_instance.log workers=8，~6h 后台)；1213 arm5 残留 1 infra(scikit-learn-13142) resume PID 1519650 补跑中(log /tmp/arm5_qiming_1213_resume.log 显示 [1/1] predicting，qiming 单题 ~30min 内落盘，eval 到 arm5 前写入)；predict 全活：4 run_qiming arm5(qwen 437097/kimi 2525561/glm 4190104/flash 2981062) + 10 run_verified_full[flash arm0:689707/arm1:1077645 / glm arm0:689709/arm1:2838183/arm3:147798/arm4:3159395 / qwen arm0:2328058/arm1:2328059/arm2:1263684/arm3:2154715] 全 ppid=1 + 6 adaptive watcher + ~39 gw_proxy(9100-9155 UP)；0 runaway(本线无 >50GB RSS/>800%CPU，高RSS 全 pt_data_worker/pretrain py310 别线)、内存 ~281G 可用、load ~41(主 pretrain)；ops relay 健康(4104252 ppid=1)、inbox 未变(mtime 12-12 08:55)。ETA T29 口径无实质变化(eta_compute.py 未重跑，距 01:34 仅 5min)）→ daily-memories-harness/2026-12-18.md -->
                            <!-- 📦 wake2500 心跳原文（例行巡检，无新令：1213 eval 进行中(PID 307384 ppid=1，arm0 255/500 run_instance.log 落盘中 ~6h 后台)；1213 arm5 残留 1 infra(scikit-learn-13142) resume PID 1519650 补跑中(log /tmp/arm5_qiming_1213_resume.log 显示 [1/1] predicting，qiming 单题 ~30min 内落盘，eval 到 arm5 前写入)；predict 全活：4 run_qiming arm5(qwen 437097/kimi 2525561/glm 4190104/flash 2981062) + 10 run_verified_full[flash arm0:689707/arm1:1077645 / glm arm0:689709/arm1:2838183/arm3:147798/arm4:3159395 / qwen arm0:2328058/arm1:2328059/arm2:1263684/arm3:2154715] 全 ppid=1 + 6 adaptive watcher + ~40 gw_proxy(9100-9155 UP)；0 runaway(本线无 >50GB RSS/>800%CPU，高RSS 全 pretrain py310 别线)、内存 ~282G 可用、load ~34(主 pretrain)；ops relay 健康(4104252 ppid=1)、inbox 未变(mtime 12-12 08:55)。ETA T29 01:34 复测(eta_compute.py 刷新 manifests/eta_t4_20261217.json)：kimi 7.1~8.0h/glm 22.2~23.4h/flash 50.9~58.4h/qwen 146.9~180.8h 同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
                            <!-- 📦 wake2499 心跳原文（例行巡检 + 补 1213 arm5 残留 1 infra：eta_compute T4 扫描发现 1213 arm5 有 1 条 0-token 空 patch(scikit-learn-13142，arm5 进程退出后落盘)，非能力 ⇒ 起 run_qiming_predict resume(只补这 1 题、skip 其余 499，PID 1519650 ppid=1，gw 9105 HTTP200/模型 deepseek-v4-pro-cloud)，eval 到 arm5 前写入不影响；1213 eval 进行中(PID 307384 arm0)；predict 全活 4 run_qiming arm5 + 10 run_verified_full 全 ppid=1；0 runaway、内存 ~282G、load ~39；ops relay 健康。ETA T28 复测无实质变化）→ daily-memories-harness/2026-12-18.md -->
                            <!-- 📦 wake2498 心跳原文（例行巡检，无新令：1213 eval 进行中(PID 307384，arm0 eval 已起 merged 500/500→EVAL zhulong 500 instances workers=8，~6h 后台)；qwen arm4(cline-patched:9114) 进程自然退出→500/500 已尝试(405 valid + 95 cap 能力型空答 + 0 infra + 0 missing)=收口非停滞；predict 全活(4 run_qiming arm5[qwen 437097/kimi 2525561/glm 4190104/flash 2981062] + 10 run_verified_full[flash arm0:689707/arm1:1077645 / glm arm0:689709/arm1:2838183/arm3:147798/arm4:3159395 / qwen arm0:2328058/arm1:2328059/arm2:1263684/arm3:2154715] 全 ppid=1) + 6 adaptive watcher + ~40 gw_proxy；0 runaway(本线无 >50GB RSS/>800%CPU，高RSS ~66G 全 pretrain_launcher py310 别线)、内存 ~277G 可用、load ~63(主 pretrain)。ETA 用户令(12-17)已交付 T27 无实质变化）→ daily-memories-harness/2026-12-18.md -->
                            <!-- 📦 wake2497 心跳原文（例行巡检+修复 glm arm3 停滞 + 1213 全收口触发 eval：①glm arm3(548808) 进程退出留 36 infra 0-token 空 patch→scan_rerun --arms 3 --apply 删 36+重启 run_verified_full zhulong-policy:9133 resume 36 新 PID 147798 env 全对；②1213 arm5 进程 3337984 自然退出→infra=0 pending=0，全 6 臂收口(valid 433/439/455/441/406/495)→触发 eval_deepseek_6x500.sh(01:10 PID 307384，preflight 全过/config hash 核验 deepseek-v4-pro-cloud，后台 ~6h)。ETA T27 01:11 复测(eta_compute.py)：kimi 7.7~9.0h/glm 21.9~23.5h/flash 51.3~59.3h/qwen 137.0~176.5h）→ daily-memories-harness/2026-12-18.md -->
                            <!-- 📦 wake2496 心跳原文（例行巡检，无新令：5 组 predict 全活 15 条，1213 arm5 wr3 最接近收口(进程 3337984 补跑 3 infra 中)，ETA T26 01:00 复测 1213 收口 0.6h=12-18 01:38，其余 4 组同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
                           <!-- 📦 wake2495 心跳原文（例行巡检 + 修复 glm arm4 停滞 67 infra：00:52 scan_rerun --arms 4 --apply 删 67 空patch + 重启 run_verified_full cline-patched:9134 resume 67 pending，model-name=cline-glm-5.2 无标签回退；ETA T25 00:52 复测无实质变化）→ daily-memories-harness/2026-12-18.md -->
                          <!-- 📦 wake2494 心跳原文（例行巡检，无新令：5 组 predict 全活 16 条，1213 arm5 wr6 最接近收口，ETA T24 00:45 复测无实质变化）→ daily-memories-harness/2026-12-18.md -->
                         <!-- 📦 wake2493 心跳原文（例行巡检，无新令：1213 arm5 wr7→6，ETA T23 复测无实质变化）→ daily-memories-harness/2026-12-18.md -->
                         <!-- 📦 wake2492 心跳原文（例行巡检，无新令：5 组 predict 全活 16 条，1213 arm5 wr10→7 最接近收口，ETA T22 无实质变化）→ daily-memories-harness/2026-12-18.md -->
                        <!-- 📦 wake2491 心跳原文（例行巡检+修复 qwen arm2 停滞：21:52 进程退出 92infra+25pend→scan_rerun --apply 删92+重启 run_verified_full zhulong-policy:9112 resume 117；ETA 00:25 T22 复测 qwen 128.8~175.5h 同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
                        <!-- 📦 wake2490 心跳原文（例行巡检+修复 3 残留 infra 臂：flash arm0 85/glm arm0 35/glm arm2 2 均 scan_rerun --apply+重启 run_verified_full resume；1213 arm2 django-16429 补出 1462B patch 全 500 齐；ETA T21 00:13 复测）→ daily-memories-harness/2026-12-18.md -->
                       <!-- 📦 wake2489 心跳原文（例行巡检+修复 1213 arm2 1infra：scan_rerun --apply 删 django-16429 + 重启 run_verified_full zhulong-policy:9102 resume）→ daily-memories-harness/2026-12-18.md -->
                     <!-- 📦 wake2488 心跳原文（例行巡检，ETA 00:02 T20 复测同口径无实质变化）→ daily-memories-harness/2026-12-17.md -->
                    <!-- 📦 wake2487 心跳原文（例行巡检，ETA 23:54 T19 复测同口径无实质变化、flash arm1 valid 402→407 略增）→ daily-memories-harness/2026-12-17.md -->
                  <!-- 📦 wake2486 心跳原文（例行巡检，ETA 23:50 T18 复测同口径无实质变化、glm arm5 wr99→98 略提前）→ daily-memories-harness/2026-12-17.md -->
                 <!-- 📦 wake2485 心跳原文（例行巡检，ETA 23:46 T17 复测同口径无实质变化、1213 arm5 wr17→15 略提前）→ daily-memories-harness/2026-12-17.md -->
                <!-- 📦 wake2484 心跳原文（例行巡检，ETA 23:41 T16 复测同口径无实质变化、kimi arm5 wr52→50 略提前）→ daily-memories-harness/2026-12-17.md -->
               <!-- 📦 wake2483 心跳原文（例行巡检，ETA 23:34 T15 复测同口径无实质变化、qwen arm5 wr293→291 略提前）→ daily-memories-harness/2026-12-17.md -->
              <!-- 📦 wake2482 心跳原文（例行巡检，ETA 复测至 23:30 与 T8 同口径无实质变化）→ daily-memories-harness/2026-12-17.md -->
              <!-- 📦 wake2481 心跳原文（例行巡检 + flash arm1 infra 89 scan_rerun+重启，resume 90 pending 并行补跑中）→ daily-memories-harness/2026-12-17.md -->
              <!-- 📦 wake2480 心跳原文（例行巡检，ETA 复测至 23:13 与 T8 同口径无实质变化）→ daily-memories-harness/2026-12-17.md -->
              <!-- 📦 wake2479 心跳原文（例行巡检，ETA 复测至 23:08 与 T8 同口径无实质变化）→ daily-memories-harness/2026-12-17.md -->
              <!-- 📦 wake2478 心跳原文（例行巡检，ETA 保持 T8=21:54 口径，glm arm1 infra 55→1）→ daily-memories-harness/2026-12-17.md -->
              <!-- 📦 wake2477 心跳原文（例行巡检，ETA 保持 T8=21:54 口径）→ daily-memories-harness/2026-12-17.md -->
             <!-- 📦 wake2476 心跳原文（例行巡检+修复 glm arm1 停滞 55 infra scan_rerun+重启）→ daily-memories-harness/2026-12-17.md -->
            <!-- 📦 wake2475 心跳原文（例行巡检，ETA 保持 T8=21:54 口径、22:39 T12 复测无实质变化）→ daily-memories-harness/2026-12-17.md -->
            <!-- 📦 wake2474 心跳原文（例行巡检，ETA 保持 T8=21:54 口径、22:32 T11 复测无实质变化）→ daily-memories-harness/2026-12-17.md -->
            <!-- 📦 wake2473 心跳原文（例行巡检，ETA 保持 T8=21:54 口径、22:26 T10 复测无实质变化）→ daily-memories-harness/2026-12-17.md -->
            <!-- 📦 wake2472 心跳原文（例行巡检，ETA 保持 T8 口径）→ daily-memories-harness/2026-12-17.md -->
            <!-- 📦 wake2471 心跳原文（例行巡检，ETA 保持 T8 口径）→ daily-memories-harness/2026-12-17.md -->
            <!-- 📦 wake2470 心跳原文（例行巡检，ETA 保持 T8 口径）→ daily-memories-harness/2026-12-17.md -->
            <!-- 📦 wake2469 心跳原文（例行巡检，ETA 保持 T8 口径）→ daily-memories-harness/2026-12-17.md -->
            <!-- 📦 wake2468 心跳原文（例行巡检，ETA 重测至 T8=21:54）→ daily-memories-harness/2026-12-17.md -->
            <!-- 📦 wake2467 心跳原文（例行巡检+修复 qwen 4 停滞/收口臂）→ daily-memories-harness/2026-12-17.md -->
            <!-- 📦 wake2466 心跳原文（例行巡检，ETA 重测至 T7=21:30）→ daily-memories-harness/2026-12-17.md -->
           <!-- 📦 wake2465 心跳原文（例行巡检，ETA 重测至 T6=21:20）→ daily-memories-harness/2026-12-17.md -->
           <!-- 📦 wake2464 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
          <!-- 📦 wake2463 心跳原文（例行巡检，ETA 重测至 T5=21:02）→ daily-memories-harness/2026-12-17.md -->
          <!-- 📦 wake2462 心跳原文（例行巡检，ETA 重测至 T4=20:55）→ daily-memories-harness/2026-12-17.md -->
          <!-- 📦 wake2461 心跳原文（例行巡检，无新令）→ daily-memories-harness/2026-12-17.md -->
          <!-- 📦 wake2460 心跳原文（例行巡检，无新令）→ daily-memories-harness/2026-12-17.md -->
          <!-- 📦 wake2459 心跳原文（例行巡检，ETA 无变化不重测）→ daily-memories-harness/2026-12-17.md -->
          <!-- 📦 wake2454 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
          <!-- 📦 wake2453 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
          <!-- 📦 wake2452 心跳原文（例行巡检+定稿 0-token 空 patch 口径）→ daily-memories-harness/2026-12-17.md -->
          <!-- 📦 wake2451 心跳原文（例行巡检+重拉起停滞 arm0-4+发现 0-token 空 patch 口径差异）→ daily-memories-harness/2026-12-17.md -->
          <!-- 📦 wake2450 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
          <!-- 📦 wake2449 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
         <!-- 📦 wake2448 心跳原文（例行巡检+刷新 ETA）→ daily-memories-harness/2026-12-17.md -->
         <!-- 📦 wake2447 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
         <!-- 📦 wake2446 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
         <!-- 📦 wake2444 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
         <!-- 📦 wake2445 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
         <!-- 📦 wake2443 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
         <!-- 📦 wake2442 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
        <!-- 📦 wake2430~wake2441 心跳原文（12 条例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
         <!-- ✅ 2026-12-17 18:12 wake2441：例行巡检(无新令，续 wake2440)。ETA 用户令(12-17)已交付、TB zhulong-none RCA 已收口不动。✅ ops relay 健康(1 实例)。✅ predict 全活(9 run_verified_full + 5 run_qiming arm5 + 6 adaptive watcher + 38 gw_proxy，均 ppid=1)。0 runaway(本线无 >50GB RSS / >800%CPU，高RSS ~60G 全 pretrain py310 别线)。内存 ~293G 可用、load ~28(主 pretrain)。📊 进度(文件数，收口≈500；a2/a3=zhulong-policy、a4=cline-patched、a5=qiming)：1213 501/501/496/500/501+a5=491(arm0/1/3/4 收口、arm2 剩4、arm5 剩9=最接近收口)、qwen 492/497/464/467/471+a5=195(arm5 剩305 串行硬瓶颈)、kimi 501×5+a5=418(arm0-4 收口、arm5 剩82)、glm 501/449/501/501/417+a5=380(arm1/4/5 瓶颈)、flash 483/484/501/501/501+a5=377(arm0/1/5 瓶颈)。无组 6 臂全收口→不触发 eval(1213 最接近：arm2 剩4 + arm5 剩9)。ERROR=0。WAITING=0。 -->
        <!-- 📦 wake2437~wake2439 心跳原文(例行巡检，无新令)→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2414~wake2429 心跳原文（16 条例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->

      <!-- 📦 wake2409~wake2413 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2401~wake2408 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2400 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2399 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2398 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2396 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2395 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
     <!-- 📦 wake2394 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2379~wake2393 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2369~wake2378 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2357~wake2358 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2351~wake2356 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2345~wake2350 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2344 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2342 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2341 心跳原文（例行巡检）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2340 心跳原文（例行巡检）→ daily-memories-harness/2026-12-16.md -->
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
PHASE:        Phase 10 · 五组并发评测并行：(A) deepseek-v4-pro SWE-bench 6×500（1213_deepseek6x500 ✅ 已全 6 臂收口 + eval 运行中）· (B) qwen3.8-27b / kimi-k2.6 / glm-5.2 / deepseek-v4-flash 4 组 SWE-bench 6×500 运行中 · (C) TB doubao 6×89 已收口（1214_doubao_tb6x89）
               已完成:       (A) 1211_doubao6x500 保全 PRESERVED · deepseek 6×500 canary/preflight/全量起跑 · gen_report 模型身份核验节 · quota 多轮枯竭+隔离+resume · 429 自适应回退三件套落地(adaptive_429_watcher.py / scan_rerun_queue.py / per-run_tag 状态)。(B) 报告精简规范(6way/10way 4 部分) · experiment_registry 更新 · 通用 launch_swebench_6x500_any_model.sh + launch/eval_terminalbench 脚本 + 4 harbor adapter 落地 · 4 组 SWE-bench canary 全过 + 500 放量 · TB 6×89 全量放行。✅ TB 计数 bug 修复(去重计数，判据 dedup/valid ≤89、SWE-bench ≤500)。✅ 1213_deepseek6x500 全 6 臂收口(valid 433/439/455/441/406/495，infra=0 pending=0) + eval 触发(01:10 PID 307384)。
               当前动作:    例行巡检(wake2508)。无新令。✅ 1213 eval 进行中(PID 307384 ppid=1，arm0 done resolved=307 failed=193 infra=0、arm1 done 03:10、arm2 03:14 起 eval 中 run_verified_full eval zhulong-policy PID 1142934 workers=8，全 6 臂串行 ~6h 后台)。✅ 1213 arm5 已全收口(valid 496 + 4 cap 能力空答 + 0 infra)。✅ glm arm3(147798) 进程自然退出=收口(valid 478 cap22 pending0 wr0，之前 resume 36 已补齐，非停滞)。✅ predict 全活 13 条：4 run_qiming arm5(qwen 437097/kimi 2525561/glm 4190104/flash 2981062 全 ppid=1) + 9 run_verified_full[flash arm0:689707/arm1:1077645 / glm arm0:689709/arm1:2838183/arm4:3159395 / qwen arm0:2328058/arm1:2328059/arm2:1263684/arm3:2154715 均 ppid=1] + 6 adaptive watcher + 39 gw_proxy(9100-9155 全 UP) + 1 eval_deepseek(307384)。0 runaway(本线无 >50GB RSS/>800%CPU；高RSS 全 pretrain py310 别线，不碰)、内存 ~275G 可用、load(主 pretrain)。ops relay 健康(4104252 ppid=1)、inbox 未变(mtime 12-12 08:55)。ETA(12-17 令)已交付、T34 03:23 复测(eta_compute.py 刷新 manifests/eta_t4_20261217.json)：1213 收口+eval 报告 12-18 ~09:23 / kimi 4.5~4.7h / glm 21.5~22.0h / flash 46.3~53.3h / qwen 162.3~184.2h(arm5 wr284)。progress(valid，收口≈500)：1213 433/439/455/441/406+a5=496✅、qwen 338/316/369/397/405+a5=200、kimi 487/444/496/474/475+a5=396、glm 425/420/469/478/446+a5=365、flash 429/443/485/478/491+a5=322。
                下一步:     1213 eval 后台跑(6 臂串行 ~6h，arm2 进行中)→6 份 eval json 齐后 gen_report(4 部分精简+有效口径)→deepseek 6way 报告(报告 ETA 12-18 ~09:23)。kimi 最接近收口(arm5 wr26)→随后触发 eval。qwen/glm/flash 依次收口后逐组 eval+gen_report。全部 SWE-bench 收口后 → 翻 fork act enableBash→true → 重跑 TB 6×89 → eval 重出数。
               阻塞:        无硬阻塞。arm5 qiming 串行硬瓶颈(qwen wr285/kimi wr28/glm wr85/flash wr137)。qwen arm5 降速仍为 ETA 最大不确定项。scan_rerun_queue arm5 分支 flag tok>0(过宽)、arm5 收口不走它、直接重启 run_qiming_predict。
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
