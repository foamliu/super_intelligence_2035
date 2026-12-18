# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

> 🔴 **用户令 · 2026-12-16 08:2x（最高优先）· 本机 ops 中继：若不在 → 拉起来**（详见 `BAIZE_HARNESS_TASK.md` 顶部）：`pgrep -af baize_ops_relay.sh` 看本机 relay 在不在；不在则 `setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &` 拉起（⚠️ 同机只留一个实例，先 `pgrep -af relay` 看别的线是否已起；`STATE` 写死 `.last_run_id.17` 起前先 cat）；已在则确认健康。记录到本 MEMORY 顶部 + daily。**背景**：relay 自 12-12 01:44 RUN 366 后 4 天无回执。

WAITING: 0
ETA: (实测 2026-12-18 10:27 刷新(T59) · 主窗口 T2=09:52→now + 短窗 T3=19:57→now · 速度=两时间点有效文件数差÷时长；有效=model_patch 非空；剩余工作=pending+infra(待 resume) · 证据 manifests/eta_t4_20261217.json + eta_compute.py)
  1213_deepseek: 🔴 **arm5 qiming 报告作废重跑中**(12-18 用户令)：原 Pass@1 arm5=25.8% 系 319 例 0-token 假 patch 污染 → 已删 323 infra → resume PID 3603033 补跑(保留 177 有效)。arm0-4 不受影响(61.4/63.6/62.8/62.4/60.4)，已复核 arm0-4 含 Subproject/0tok 假 patch 均=0(判据#3 达标)。**resume 产出真 patch**：[49/323] done、文件 225(0 新增 infra 假 patch；rca 复扫 tok_real=225 fake0/leaked0 全 0；纯 submodule 占位但 tok>0=能力失败 34 例已正确保留不重跑；串行 ~20min/题，实测 ~4.6-5 题/h)。重跑后 qiming 臂重出 Pass@1(串行 ETA ~56-60h≈2.3-2.5 天)
  kimi1214:     🔴 **报告 12-31 已出 但 arm5 受假 patch 污染 → 已删 94 infra + resume 重跑中**。原 Pass@1 arm0-5=69.0/63.4/73.2/69.4/74.2/41.2；arm5(41.2%) 系 94 例 infra 污染(12 例 0-token 假 submodule patch + 82 例 429 空 patch) → 已 scan --apply 删 94(499→405) + resume PID 1228309 补跑(pending 95/500)。重跑+重 eval 后重出报告
   glm1214:      收口 ~16h(12-19 02:22~02:58) / 报告 12-19 08:22~08:58 · 瓶颈 arm5 qiming · arm0-4 全收口(501×5 raw) · 🔧 **补跑10例已收口 + scan --apply 删 39 infra(patch+0tok) → resume PID 2343604 补跑 39 例(500→461)，resume2 进行中 [27/39](django-13346 23:03 起)**：arm5 infra 实测=39(全 patch+0tok 假 patch，非旧估 43/28)；**60 例 empty+tok>0 output>0 系能力失败已修口径不删**
      flash1214:    收口 26.6h~31.6h(12-19 13:01~18:03) / 报告 12-19 19:01~12-20 00:03 · 瓶颈 arm5(wr99 [145/193]) · **arm0-4 全收口**、仅 arm5 qiming 跑 · ⚠️ **收口后需 scan --apply 清假 patch**：arm5 infra=167(wake2663 scan --apply 精确核；含 12-18 当日 12 例仍偶发 0-token，flash 429 最重)
          qwen1214:     收口 148.3h~163.5h(12-24 14:45~12-25 05:54) / 报告 12-24 20:45~12-25 11:54 · 瓶颈 arm5 qiming(wr266 串行硬瓶颈 [208/441]) · arm0-4 收口 · ⚠️ **收口后需 scan --apply 清假 patch**：arm5 infra=32(27 fake + 5 empty 0-token) + arm0 3 zero_usage
      TB 6x89:      已收口(12-14 报告已出 report_terminalbench_6x89_1214_doubao_tb6x89_zh.html)；enableBash 修复后重跑另计(依赖 SWE 收口)
       区间口径: 最快=T2→now 主窗口题/h / 最慢=T3→now 短窗题/h(短窗噪声大，为0退主窗口)；eval+gen_report 固定≈6h(1211 实测 5.7h)。1213 报告已出；kimi eval 中；glm/flash/qwen 依次收口后逐组 eval(错峰：避免多组 docker eval 抢内存)。
               假设(对 ETA 方向): ①白天同事抢 key→429 降并发=延后，夜间爬坡=提前；②arm5 qiming 串行硬瓶颈=延后(qwen 最重 wr267，最大不确定项)；③infra 空patch 二次 resume=延后(已计入 wr)；④key 稳定=提前。逐臂 valid/剩余/速度全表见 manifests/eta_t4_20261217.json。
         <!-- 📦 wake2643~wake2645 心跳原文 ×3 条（例行巡检，无新令。🔧 glm arm5 infra 实测=28(25 fake 0-token + 3 empty 0-token，非旧估 43)；kimi[44/95]/flash[150/193]/qwen[210/441]。inbox 无本线新令(mtime 12-12 08:55 未变)。✅ 12-18 用户令已交付(wake2544 RCA+修口径+删323+resume)。✅ arm5 1213 resume(3603033 ppid=1)健康：[38/323] django-12039 预测中(20:04:58 起)、文件 214=177 有效+37 新、复扫 214 文件 fake0(0-token+Subproject)=0/empty0=0/tok0非空=0 ⇒ 全 214 例 total_tokens>0 真跑过(34 例 patch 含 Subproject 但 tok>0=能力失败正确保留)。✅ 5 run_qiming arm5 全 ppid=1：1213 3603033(214[38/323])/kimi 1228309/glm 1230200(补跑10例近收口)/flash 2981062/qwen 437097。✅ arm0-4 全收口+复扫 0 fake 0-token submodule(判据#3 达标)、run_verified_full.py 0 进程。✅ 6 adaptive_429_watcher ppid=1 + ops relay 4104252 ppid=1 健康。⚠️ glm/flash/qwen arm5 收口后必须 scan --apply 清假 patch(仅 fake 0-token+empty 0-token，🚫 不删 empty+output>0 能力失败) 再 eval。实测 ~4.6-5 题/h ⇒ 1213 arm5 剩 285 例 ETA ~57-62h≈2.4-2.6 天。0 runaway(本线无 >50GB RSS/>800%CPU；高RSS ~60GB 全 pretrain_launcher 别线不碰)、内存 ~263G 可用、load 31.6 主 pretrain。ERROR=0。WAITING=0）→ daily-memories-harness/2026-12-18.md -->
         <!-- 📦 wake2646~wake2651 心跳原文 ×6 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
                   <!-- 📦 wake2653~wake2656 心跳原文 ×4 条（例行巡检，无新令，续 wake2652；原文已归档）→ daily-memories-harness/2026-12-18.md -->
           <!-- 📦 wake2657 心跳原文（例行巡检，无新令，续 wake2656）：✅ 1213 arm5 resume(3603033 ppid=1 etime~10.3h)健康[42/323] django-12155 预测中(21:19 起)。🔧 rca_arm5_fakepatch_1213.py 复扫 218 文件：total=218 tok_real=218 fake_submodule_0tok=0 leaked_0tok=0 ⇒ 全 218 例 total_tokens>0 真跑过、0 新增 infra 假 patch(判据#3 达标)。log 确认 django-12143 21:19 产真 patch(2732B rc=0 tok_in=2.27M)、django-12125 21:05 空 patch 但 tok>0=能力失败。✅ 5 run_qiming arm5 全 ppid=1：1213 3603033(218[42/323])/kimi 1228309(455)/glm 2343604(465)/flash 2981062(501)/qwen 437097(266)。✅ arm0-4 全收口、run_verified_full.py 0 进程。✅ 6 adaptive_429_watcher ppid=1 + ops relay 4104252 ppid=1 健康。⚠️ glm/flash/qwen arm5 收口后必须 scan --apply 清假 patch(仅 patch+0tok/empty+0tok/empty+0out，🚫 不删 empty+output>0 能力失败) 再 eval。实测 ~4.6-5 题/h ⇒ 1213 arm5 剩 281 例 ETA ~57-61h≈2.4-2.6 天(重跑前 arm5=25.8% 作废，重跑后 X% 待出)。0 runaway、内存 ~261G 可用、load ~30 主 pretrain。ERROR=0。WAITING=0）→ daily-memories-harness/2026-12-18.md -->
           <!-- 📦 wake2671~wake2672 心跳原文 ×2 条（例行巡检，无新令，续 wake2670）：✅ 1213 arm5 resume(3603033 ppid=1 etime~11.4h)健康[46/323] django-12273 预测中(22:01 起·在 1800s 预算内)。🔧 rca_arm5_fakepatch_1213.py 复扫 222 文件：total=222 tok_real=222 fake_submodule_0tok=0 leaked_0tok=0 ⇒ 全 222 例 total_tokens>0 真跑过、0 新增 infra 假 patch(判据#3 达标)。log 确认 django-12262 22:01 真 patch(5028B rc=0 tok_in=512k)、django-12143 真 patch(2732B)、django-12125 EMPTY 但 tok_in=4.09M=能力失败(正确保留)。✅ 5 run_qiming arm5 全 ppid=1：1213 3603033(222[46/323])/kimi 1228309(460[56/95])/glm 2343604(475[16/39])/flash 2981062(500[163/193])/qwen 437097(268[216/441])。✅ arm0-4 全收口、run_verified_full.py 0 进程(精确 ps 排除 opencode args 误匹配)。✅ 6 adaptive_429_watcher ppid=1 + ops relay 4104252 ppid=1 健康。⚠️ glm/flash/qwen arm5 收口后必须 scan --apply 清假 patch(仅 patch+0tok/empty+0tok/empty+0out，🚫 不删 empty+output>0 能力失败) 再 eval。实测 ~4.6-5 题/h ⇒ 1213 arm5 剩 277 例 ETA ~56-60h≈2.3-2.5 天(重跑前 arm5=25.8% 作废，重跑后 X% 待出)。0 runaway、内存 ~263G 可用、load ~30 主 pretrain。inbox 未变(12-12 08:55)。ERROR=0。WAITING=0）→ daily-memories-harness/2026-12-18.md -->
            <!-- 📦 wake2677~wake2679 心跳原文 ×3 条（例行巡检，无新令，状态同 wake2676 未变）→ daily-memories-harness/2026-12-18.md -->
            <!-- 📦 wake2680 心跳原文（例行巡检，无新令，续 wake2679）：✅ 1213 arm5 resume(3603033 ppid=1 etime~12.3h)健康[49/323] django-12308 22:45 起预测中(在 1800s 预算内)。🔧 rca_arm5_fakepatch_1213.py 复扫 225 文件：total=225 tok_real=225 fake_submodule=0 leaked_0tok=0 ⇒ 0 新增 infra 假 patch(判据#3 达标)。✅ glm arm5 resume2(2343604)[27/39] django-13346 23:03 起预测中、逐题产真 patch(13315 23:03 patch 3499B rc=0)。✅ 5 run_qiming arm5 全 ppid=1：1213 3603033(225[49/323])/kimi 1228309(462)/glm 2343604(488[27/39])/flash 2981062(501)/qwen 437097(271)。✅ arm0-4 全收口、run_verified_full.py 0 实际进程。✅ 6 adaptive_429_watcher ppid=1 + ops relay 4104252 ppid=1 + 39 gw_proxy 健康。⚠️ glm/flash/qwen arm5 收口后必须 scan --apply 清假 patch(仅 patch+0tok/empty+0tok/empty+0out，🚫 不删 empty+output>0 能力失败) 再 eval。实测 ~4.6-5 题/h ⇒ 1213 arm5 剩 274 例 ETA ~56-60h≈2.3-2.5 天(重跑前 arm5=25.8% 作废，重跑后 X% 待出)。0 runaway(本线无 >50GB RSS/>800%CPU；高RSS ~50GB 全 pretrain_launcher 别线不碰)、内存 ~260G 可用、load ~29 主 pretrain。inbox 未变(12-12 08:55)。ERROR=0。WAITING=0）→ daily-memories-harness/2026-12-18.md -->
            <!-- 📦 wake2676 心跳原文（例行巡检，无新令，续 wake2675）：✅ 1213 arm5 resume(3603033 ppid=1 etime~11.9h)健康[49/323] django-12308 22:45 起预测中(在 1800s 预算内)。🔧 rca_arm5_fakepatch_1213.py 复扫 225 文件：total=225 tok_real=225 fake_submodule=0 leaked_0tok=0 ⇒ 全 225 例 total_tokens>0 真跑过、0 新增 infra 假 patch(判据#3 达标)。log 确认 12304 22:45 真 patch 1504B rc=0 tok_in=855k(584.5s)、12276 真 patch 901B rc=0。✅ 5 run_qiming arm5 全 ppid=1：1213 3603033(225[49/323] real222)/kimi 1228309(462 real451)/glm 2343604(485 real423)/flash 2981062(501 real279+fake73+empty45 未清)/qwen 437097(270 real207+fake12+empty5 未清)。✅ arm0-4 全收口、run_verified_full.py 0 实际进程(精确 ps 排除 opencode args 误匹配，grep 'python3 run_verified_full' 仅命中 opencode 自身)。✅ 6 adaptive_429_watcher ppid=1 + ops relay 4104252 ppid=1 健康。⚠️ glm/flash/qwen arm5 收口后必须 scan --apply 清假 patch(仅 patch+0tok/empty+0tok/empty+0out，🚫 不删 empty+output>0 能力失败) 再 eval。实测 ~4.6-5 题/h ⇒ 1213 arm5 剩 274 例 ETA ~56-60h≈2.3-2.5 天(重跑前 arm5=25.8% 作废，重跑后 X% 待出)。0 runaway、内存 ~266G 可用、load ~29 主 pretrain。inbox 未变(12-12 08:55)。ERROR=0。WAITING=0）→ daily-memories-harness/2026-12-18.md -->
          <!-- 📦 wake2652 心跳原文（例行巡检，无新令，续 wake2651）：✅ 1213 arm5 resume(3603033 ppid=1 etime~9.9h)健康[40/323] django-12125 预测中(20:33 起)。🔧 本轮按 usage 键复扫 216 文件(注意 qiming json=list[0].usage)：real=182(patch非空+tok>0)+submodule_tokgt0=34(纯 Subproject 占位 tok>0=能力失败保留)+fake0tok=0+empty0tok=0 ⇒ 0 新增 infra 假 patch(判据#3 达标)；rca 脚本同口径 tok_real=216。✅ glm arm5 resume2(2343604 ppid=1)[3/39] astropy-14096 预测中(20:51 起)，逐题产真 patch。✅ 5 run_qiming arm5 全 ppid=1：1213 3603033(216[40/323])/kimi 1228309(451)/glm 2343604(464[3/39])/flash 2981062(494)/qwen 437097(265)。✅ arm0-4 全收口 run_verified_full.py 0 进程(精确 ps 排除 opencode args 误匹配)。✅ 6 adaptive_429_watcher ppid=1 + ops relay 4104252 ppid=1 健康。⚠️ glm/flash/qwen arm5 收口后必须 scan --apply 清假 patch(仅 patch+0tok/empty+0tok/empty+0out，🚫 不删 empty+output>0 能力失败) 再 eval。实测 ~4.6-5 题/h ⇒ 1213 arm5 剩 283 例 ETA ~57-62h≈2.4-2.6 天(重跑前 arm5=25.8% 作废，重跑后 X% 待出)。0 runaway(本线无 >50GB RSS/>800%CPU；高RSS~60GB 全 pretrain 别线不碰)、内存 ~262G 可用、load ~26 主 pretrain。ERROR=0。WAITING=0）→ daily-memories-harness/2026-12-18.md -->
        <!-- 📦 wake2630~wake2633 心跳原文 ×4 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
     <!-- 📦 wake2619~wake2633 心跳原文 ×15 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->

<!-- 📦 wake2571~wake2586 心跳原文 ×16 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2550 关键保留：kept valid 集有 18 例 token>0 但纯 submodule 占位 patch(astropy×14+django×4)⇒ 原 eval 全 not resolved(0/18)=能力失败非 0-token infra，不需重跑，重跑后 Pass@1 报告须披露此 18 例。 -->
<!-- 📦 wake2545~wake2546 心跳原文（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
    <!-- 📦 wake2538~wake2543 心跳原文 ×6 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2531~wake2537 心跳原文 ×7 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2525~wake2530 心跳原文 ×6 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2524 心跳原文（例行巡检，无新令，续 wake2523：修复 qwen arm2 停滞(同 arm0/arm1 模式)——arm2 1263684 已退出留 63 infra 0-token 空 patch +1 pending ⇒ scan_rerun_queue --arms 2 --apply 删 63 → 重启 run_verified_full(zhulong-policy/low/9112) PID 3723287 resume loaded 500 重跑 64 题；glm arm4 3159395 已正常收口(473+27cap=500 0infra)；1213 eval 5/6 done arm5 qiming docker 版 06:15:56 起 ~16min@06:25 ~13s/it → ~1.7h → 报告 ETA ~08:15；ETA T45 06:25 复测(eta_compute.py)：kimi wr3(0.5h)/glm wr71(18.9~19.0h)/flash wr117(31.4~38.8h)/qwen wr276(144.4~166.8h)、progress 1213 433/439/455/441/406+a5=496✅·qwen 343/323/380/406/405+a5=207·kimi 487/444/496/474/475+a5=417·glm 436/432/469/478/473+a5=375·flash 456/462/485/478/491+a5=339）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2523 心跳原文（例行巡检，无新令，续 wake2522：1213 eval 5/6 done arm0-4 全收(resolved 307/318/314/312/302)、arm5 qiming 06:15:56 起 docker 版 swebench eval 进行中(15/496@06:19 ~13s/it → ~1.7h → ~08:05 收)→报告 ETA ~08:15；ETA T44 06:19 复测(eta_compute.py)：kimi wr5(0.8h)/glm wr71(18.9h)/flash wr117(31.1~38.6h)/qwen wr276(143.1~166.0h)、progress 同 wake2522）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2522 心跳原文（例行巡检，无新令，续 wake2521：1213 eval 4/6 done arm4 cline-patched 05:12:29 起 PID 1978365 进行中 ~63min 近收、arm5 qiming 将起 ~62min → 报告 ETA ~07:30；ETA 不重测(T43 05:40 后 36min 同口径无实质变化)、progress 同 wake2521）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2521 心跳原文（例行巡检，无新令，续 wake2520：1213 eval 4/6 done arm4 cline-patched 05:12:29 起 PID 1978365 进行中 ~59min(将 06:15 收)、arm5 qiming 06:15 起 ~62min 收 → 报告 ETA ~07:30；ETA 不重测(T43 05:40 后 31min 同口径无实质变化)、progress 同 wake2520）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2520 心跳原文（例行巡检，无新令，续 wake2519：1213 eval 4/6 done arm4 cline-patched 05:12:29 起进行中 ~26min、T43 05:40 复测 eta_compute.py 刷新 manifests/eta_t4_20261217.json → kimi wr7(1.2h)/glm wr76(20.3~20.5h)/flash wr120(30.7~38.9h)/qwen wr279(150.5~172.6h)、progress 1213 433/439/455/441/406+a5=496✅·qwen 341/321/377/403/405+a5=205·kimi 487/444/496/474/475+a5=414·glm 433/429/469/478/472+a5=372·flash 451/462/485/478/491+a5=338、同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2519 心跳原文（例行巡检，无新令，续 wake2518：1213 eval 4/6 done arm4 cline-patched 05:12:29 起进行中 ~20min、T42 05:32 复测 eta_compute.py 刷新 manifests/eta_t4_20261217.json → kimi wr8(1.3h)/glm wr76(20.2~20.3h)/flash wr120(30.3~38.7h)/qwen wr279(148.8~171.6h)、progress 1213 433/439/455/441/406+a5=496✅·qwen 341/319/377/402/405+a5=205·kimi 487/444/496/474/475+a5=413·glm 432/429/469/478/471+a5=372·flash 450/462/485/478/491+a5=338、同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
 <!-- 📦 wake2507~wake2518 心跳原文 ×12 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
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
PHASE:        Phase 10 · 五组并发评测并行：(A) deepseek-v4-pro SWE-bench 6×500（1213_deepseek6x500：arm0-4 报告已出；🔴 arm5 qiming 25.8% 系假 patch → 删 323 infra 重跑中）· (B) qwen3.8-27b / kimi-k2.6 / glm-5.2 / deepseek-v4-flash 4 组 SWE-bench 6×500 运行中（kimi 已收口+eval 中）· (C) TB doubao 6×89 已收口（1214_doubao_tb6x89）
               已完成:       (A) 1211_doubao6x500 保全 PRESERVED · deepseek 6×500 canary/preflight/全量起跑 · gen_report 模型身份核验节 · quota 多轮枯竭+隔离+resume · 429 自适应回退三件套落地(adaptive_429_watcher.py / scan_rerun_queue.py / per-run_tag 状态)。(B) 报告精简规范(6way/10way 4 部分) · experiment_registry 更新 · 通用 launch_swebench_6x500_any_model.sh + launch/eval_terminalbench 脚本 + 4 harbor adapter 落地 · 4 组 SWE-bench canary 全过 + 500 放量 · TB 6×89 全量放行。✅ TB 计数 bug 修复(去重计数，判据 dedup/valid ≤89、SWE-bench ≤500)。✅ 1213_deepseek6x500 全 6 臂收口(valid 433/439/455/441/406/495，infra=0 pending=0) + eval 触发(01:10 PID 307384)。✅ ETA 用户令(12-17)交付：5 组 + TB 逐臂速度/剩余/收口时间/报告 ETA 已按实测速度落盘(eta_measure.py / eta_compute.py / manifests/eta_t4_20261217.json)。🔴 12-18 用户令：arm5 qiming 25.8% 假 patch RCA 收口——根因=12-14 key 错误空 body 403→qiming 0 输出→git_patch 捕获 submodule 占位(284)/workdir 残留(35)共 319 例 0-token 假 patch；修 scan_rerun_queue.py 口径(非空 patch+0token⇒infra)；删 323 infra 文件(319+4 empty astropy-quota) 保 177 有效；resume 重跑 PID 3603033。证据 manifests/arm5_fakepatch_rca_1213.json + rca_arm5_fakepatch_1213.py。
                                                                     当前动作:    用户令 12-18 已交付(wake2544 RCA 收口+修口径+删323+resume)。本轮(wake2680)例行巡检：5 run_qiming arm5 全 ppid=1 健康、逐臂推进——1213 3603033[49/323] 225 文件(django-12308 22:45 起预测中；rca 复扫 total=225 tok_real=225 fake0=0 ⇒ 0 新增 infra 假 patch 判据#3 达标)、glm 2343604(488 resume2[27/39] django-13346 23:03 起)、kimi 1228309(462)、flash 2981062(501)、qwen 437097(271)。arm0-4 全组收口、run_verified_full.py 0 实际进程。6 adaptive_429_watcher + ops relay 4104252 ppid=1 + 39 gw_proxy 健康。0 runaway、内存 ~260G 可用、load ~29 主 pretrain、inbox 未变(12-12 08:55)。
                                                                                                                   下一步:    glm arm5 resume2(2343604)补跑 39 例收口(剩 12)→ 重 eval glm arm5 → 重出 glm 报告。1213 arm5(3603033)收口 323 例(剩 274 例，实测 ~4.6-5 题/h ⇒ ~56-60h ≈ 2.3-2.5 天)→ 重 eval arm5 → 重出 qiming Pass@1(重跑前 25.8% 作废，对照「25.8%→X%」)。kimi arm5 resume3(1228309)收口 95 例(剩 ~38)→重 eval→重出 kimi 报告。flash(infra 118 现)/qwen(infra 17 现) arm5 收口后同 scan --apply 清假 patch(仅 patch+0tok/empty+0tok/empty+0out，🚫 不删 empty+output>0 能力失败) 再 eval。依次收口后逐组 eval(错峰，避免多组 docker eval 抢内存)。全部 SWE-bench 收口 → 翻 fork act enableBash→true → 重跑 TB 6×89 → eval 重出数。
                       阻塞:        无硬阻塞。arm5 qiming 串行硬瓶颈(qwen wr266/flash wr48/glm wr4)。qwen arm5 降速仍为 ETA 最大不确定项。kimi arm5 1 题 django-14999 git-fetch 持续失败已按 infra 单列、不阻塞 eval。scan_rerun_queue arm5 口径已修正(patch+0tok/empty+0tok/empty+0out=infra；empty+output>0=能力失败)，arm5 收口不走它、直接重启 run_qiming_predict。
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
