# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- HEALTH: 2026-12-11 21:02: wake1458 空闲巡检。6×500 predict(1211_doubao6x500) 健康运行 ~242min：done arm0-5=105/81/234/282/274/68(合计1044/3000)、ERROR=0、429=0、predict×7+run_single×19+qiming×5 存活。无新令(inbox 最新 RUN_ID 362 DONE)。WAITING:1。 -->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1)、arm8 误带 policy(轴2)。run3/run1/run2 policy 结论作废已加 INVALID 水印。RCA: reports/report_harness_policy_config_rca_zh.html（B1-B5 VERIFIED；B6 追溯式 PARTIAL） -->
```
PHASE:        Phase 8 · 10臂→6臂 重启评测（run_tag=1211_doubao6x500 · 2026-12-11 用户令）
   已完成:       停 10×500(终值~2389/5000 归档) · 新增 6x500 脚本(commit 1e1bee33a6) · run_tag 加日期前缀 1211_doubao6x500(commit 983e6cd38c) · 旧 doubao6x500 产物归档 · canary 复验 PASS · 放 6×500 全量
   当前动作:     wake1458 21:02: 空闲巡检，6×500 predict 健康运行 ~242min（done arm0-5=105/81/234/282/274/68=1044/3000，0 ERROR，0 429）。
  下一步:      巡检 predict 进度/429/ERROR；收口后 eval_doubao_6x500.sh + gen_report_6way + archive_traces_by_runtag.py 打包 trace。
  阻塞:         无
   ERROR_COUNT:  0
```

## wake1458 21:02 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git status -sb：HEAD==origin/main（`a644d7145f` designflow live_eval 修订，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~242min**：done/500：arm0-5 = **105/81/234/282/274/68**（合计 **1044/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，68 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0（`grep -rl '"429"'`=0）。predict×7 + run_single×19 + run_qiming_predict×5 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（81），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1457 20:56 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch 后 HEAD==origin/main（`3281ddb04f` 0 ahead/0 behind，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~236min**：done/500：arm0-5 = **104/81/230/281/271/66**（合计 **1033/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，66 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0（无真实限流）。predict×7 + run_single×20 + run_qiming_predict×5 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（81），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1456 20:51 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch 后 HEAD==origin/main（`0dd2fed72e` designflow shard C，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~232min**：done/500：arm0-5 = **99/80/227/279/266/65**（合计 **1016/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，65 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0（`grep -rl '429'` 命中 14 文件均为 git hash `94293cd`/diff hunk `@@ -429`/token 计数 `17429` 等假阳性，无真实限流）。predict×6（arm0-4 + qiming）+ run_single×~25 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（80），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1455 20:46 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch 后 HEAD==origin/main（0 ahead/0 behind，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~228min**：done/500：arm0-5 = **94/79/220/274/261/63**（合计 **991/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，63 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0（`grep -rl '429'` 命中 13 文件均为 git diff hunk `@@ -429,6` / token 计数 `output_tokens:17429` 等假阳性，无真实限流）。predict×6 + run_single×23 + run_qiming_predict×4 存活，gw_proxy×6 UP。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（79），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1454 20:42 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch 后 HEAD==origin/main（0 ahead/0 behind，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~224min**：done/500：arm0-5 = **93/74/213/270/256/61**（合计 **967/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，61 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0。predict+run_single+run_qiming_predict 共 27 进程存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（74），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1453 20:38 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch 后 HEAD==origin/main（`8482329012` 本线 heartbeat，无本线文件待提交）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~220min**：done/500：arm0-5 = **93/72/209/266/249/60**（合计 **949/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，60 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0。predict×6 + run_single×22 + run_qiming_predict×4 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（72），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1452 20:34 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch+pull 后 HEAD==origin/main（`5e65dc78d4` data heartbeat，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~216min**：done/500：arm0-5 = **90/72/204/264/245/59**（合计 **934/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，59 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0（`grep -rl '429'` 命中 12 文件均为 git hash 假阳性如 `4293cd 100644`，无真实限流）。predict×6 + run_single×~30 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（72），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1451 20:28 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch+pull 后 HEAD==origin/main（`81b5229085` 本线 heartbeat，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~208min**：done/500：arm0-5 = **85/70/200/258/241/57**（合计 **911/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，57 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0（`grep -rl '429'` 命中均为 git hash/token 计数假阳性，如 `4293cd 100644`，无真实限流）。predict×6 + run_single×~27 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（70），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1450 20:24 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch+pull 后 HEAD==origin/main（`72a8fa9070` designflow shard D auto-commit，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~202min**：done/500：arm0-5 = **86/63/192/248/231/58**（合计 **878/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，58 预测；arm0-4 目录为 `predictions_ablate_<i>_1211_doubao6x500` 无 "arm" 前缀，gen_report 已用 `pred_dir` 显式覆盖 arm5，命名一致无 bug）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0。predict×6 + run_single×~30 + run_qiming_predict×4 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（63），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1449 20:18 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch+pull 后 HEAD==origin/main（`28ffdc5191` vision wake，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~196min**：done/500：arm0-5 = **84/62/184/241/220/55**（合计 **846/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，55 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0。predict×6 + run_single×25 + run_qiming_predict×4 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（62），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1448 20:16 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch+pull 后 HEAD==origin/main（`7cfa75e0ba` designflow shard C auto-commit，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~194min**：done/500：arm0-5 = **84/62/180/232/214/52**（合计 **824/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，52 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0。gw_proxy×6 UP（ss 9100-9105）。run_single×23 + run_qiming_predict×4 + run_verified_full predict×6 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（62），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1447 20:11 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch+pull 后 HEAD==origin/main（`bf32266550` vision heartbeat，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~189min**：done/500：arm0-5 = **83/58/172/227/208/51**（合计 **799/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，51 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0（`grep -rl '429'` 命中 10 文件均为 git hash `4297720a2`/token 计数 `4292` 等假阳性，无真实限流）。gw_proxy×7 UP（ss 9100-9105=6）。run_single×26 + run_qiming_predict×4 + run_verified_full predict×6 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（58），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1446 20:06 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch 后 HEAD==origin/main（`76f5379b47` pretrain heartbeat，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~184min**：done/500：arm0-5 = **83/53/169/223/200/48**（合计 **776/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，48 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0。gw_proxy×8 UP。run_single×23 + run_qiming_predict×5 + run_verified_full predict×9 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（53），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1445 20:02 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch 后 HEAD==origin/main（`42adc74592` zhulong heartbeat，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~180min**：done/500：arm0-5 = **78/53/164/215/192/46**（合计 **748/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，46 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0。gw_proxy×6 UP（ss 9100-9105）。run_single×24 + run_qiming_predict×4 + run_verified_full predict×6 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（53），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1444 19:59 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch 后 HEAD==origin/main（`061d0dd5c4` pretrain heartbeat，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~177min**：done/500：arm0-5 = **72/53/159/210/179/45**（合计 **718/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，45 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0。gw_proxy×6 UP（ss 9100-9105）。run_single×24 + run_qiming_predict×4 + run_verified_full predict×6 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（53），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1443 19:55 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch 后 HEAD==origin/main（`d9ea910796` pretrain heartbeat，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~173min**：done/500：arm0-5 = **69/52/155/203/173/44**（合计 **696/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，44 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0。gw_proxy×6 UP（ss 9100-9105）。run_single×25 + run_qiming_predict×4 + run_verified_full predict×6 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（52），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1442 19:51 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 DONE）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch 后 HEAD==origin/main（`bf4707d8c0` vision heartbeat，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行 ~169min**：done/500：arm0-5 = **67/49/149/194/164/43**（合计 **666/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`，43 预测）。ERROR=0（`grep -rl '"status":"error"'`=0）。429=0。gw_proxy×6 UP（ss 9100-9105）。run_single×25 + run_qiming_predict×4 + run_verified_full predict×8 存活。arm1（无 policy zhulong medium，含 spawn_agent）仍最慢（49），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

> 📦 wake1441 ~ wake1434 心跳原文（8 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1434~1441」节

> 📦 wake1433 ~ wake1419 心跳原文（空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1419~1433」节

## wake1418 18:0x · 用户令（2026-12-11 最新）· run_tag 以后必须带日期（如 1211_doubao6x500）—— 已执行并重启

- **用户令**：「告诉 harness，以后 run_tag 带上日期，比如 1211_doubao6x500」+「所有派生命名（predictions 目录 / trace 目录 / 归档 tar / 报告文件名 / eval JSON / config hash manifest）都要带日期前缀」。
- **执行**：① 5 个 6x500 脚本 `RUN_TAG` 全改 `doubao6x500`→`1211_doubao6x500`（launch/canary/eval_doubao_6x500.sh + policy_config_hash_6x500.py + gen_report_6way_doubao_pro_500.py；gen_report 的 OUT_HTML/OUT_JSON 也加日期 `report_harness_6way_doubao_pro_500_1211_doubao6x500_zh.html` / `ablation_6way_..._1211_doubao6x500_summary.json`）。② `git rm` 旧 `reports/config_hash_doubao6x500.json`（已 track），commit+push = `983e6cd38c`（harness 前缀）。③ 旧 doubao6x500 predictions 移 `swebench_verified_full/archive_doubao6x500_no_date/`（只读归档，不删）。④ canary 6 臂每臂 1 题复验（policy 未变，仅 run_tag 变）→ arm2/3 audit 有 plugin.ready + run_approved_command deny、arm4 无 audit，判据满足。
- **⚠️ 事件**：旧 doubao6x500 predict 在 17:38 因 loop `timeout -k 15` 强杀 opencode（rc=143）而连带停止（gw_proxy 也停）。本轮重启改用 `setsid bash -lc` 全脱离包装，predict 已脱离 loop 的 timeout 进程组。
- **6×500 全量已起（1211_doubao6x500）**：gw_proxy 9100-9105×6 UP；arm0-4 workers=8 + arm5 qiming=3；qiming trace 落 `qiming_arm5_sessions_1211_doubao6x500`；config hash manifest 落 `reports/config_hash_1211_doubao6x500.json`。
- 下一步：巡检进度 → predict 收口后 eval_doubao_6x500.sh + gen_report_6way + archive。WAITING:1（predict 运行中）。

## wake1417 17:3x · 用户令（2026-12-11）· 修改设定 10臂→6臂 重启评测 —— 已执行并放全量

- **用户令**：「今天如此，修改设定 10臂->6臂，重启评测」+ 6 臂新配置表。臂数 10→6：去掉 compaction 维度（basic/agentic，核验已证本数据集 0 触发无观测效应）；zhulong 从 policy×compaction×thinking=8 缩为 policy×thinking=4。
- **新 6 臂**：arm0=zhulong/none/low · arm1=zhulong/none/medium · arm2=zhulong/policy/low · arm3=zhulong/policy/medium · arm4=cline-patched/none/medium · arm5=qiming。题集不变（Verified 500，`verified_500_ids.txt`）；模型不变 doubao-seed-2.0-pro-cloud。
- **执行顺序**：① `launch_doubao_10x500.sh stop` 停 10×500（终值 arm0-9=164/158/179/154/357/312/334/325/310/96 ≈ 2389/5000，只读归档，🚫 不删）。② 新增 6 臂脚本：`launch/canary/eval_doubao_6x500.sh` + `gen_report_6way_doubao_pro_500.py` + `policy_config_hash_6x500.py`；`archive_traces_by_runtag.py` 改 glob 自动发现 arm（`cline_data_ablate_*_<tag>` / `qiming_*_sessions_<tag>`，兼容 10 臂/6 臂）。③ commit+push = `1e1bee33a6`（harness 前缀，HEAD==origin/main）。④ canary 6 臂每臂 1 题（astropy-12907）→ preflight 全绿。⑤ 放 6×500 全量。
- **canary preflight 结果（policy 修复沿用生效）**：arm2/3（zhulong-policy）audit_files=1、plugin.ready=1、deny=1、run_commands_allow=0 ✅；arm4（cline-patched）0 audit ✅。即「policy 臂 audit 有 deny / 无 policy 臂 0 audit」判据满足。
- **6×500 全量已起**：gw_proxy 9100-9105×6 UP；arm0-4 workers=8 + arm5 qiming=3；RUN_TAG=doubao6x500；qiming trace 落 `qiming_arm5_sessions_doubao6x500`（按 run_tag+arm 隔离）；config hash manifest 已写 `reports/config_hash_doubao6x500.json`。
- 下一步：巡检进度 → predict 收口后 eval_doubao_6x500.sh + gen_report_6way + archive。WAITING:1（predict 运行中）。

> 📦 wake1416~wake1397 心跳原文（20 条空闲巡检 + wake1403 trace 核验，predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1397~1416」节
> 📦 wake1396~wake1379 心跳原文（18 条空闲巡检，10×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1379~1396」节



## wake1341 11:0x · 用户令（2026-12-11 最新）· trace 按 run_tag 隔离 → 改脚本提交推送后重跑（执行）

- **顺序执行完毕**：改脚本 → commit+push → 停 predict → 清旧产物 → 重跑 canary + 500 全量。
- **补修 canary**：`canary_doubao_10x500.sh` 的 arm9 qiming 启动原本缺 `--run-tag`（launch 版已带、canary 版漏了），已补 `--run-tag "$RUN_TAG"` → commit `9e9603c4eb` push。否则 canary 的 qiming trace 又会落无 tag 目录。
- **停 predict**：`launch_doubao_10x500.sh stop` 杀光 arm0-8 + 代理（qiming 早已停、7 预测）。0 残留进程、0 代理。
- **归档旧产物**（🚫 不删，mv 隔离）：
  - trace → `/nas_inference/app.e0031982/harness_traces/legacy_pre_runtag_20261211_105845/`（`qiming_arm9_sessions_noruntag` + `cline_data_ablate_{0..8}_doubao10x500`）。
  - predictions + progress → `swebench_verified_full/predictions_legacy_pre_runtag_20261211_105845/`。
  - 清空 doubao10x500 日志 + config_hash manifest。
- **重跑 canary**：qiming canary 落 `qiming_arm9_sessions_doubao10x500/astropy__astropy-12907/sessions/...`（transcript.json+meta.json+session.log 三件齐，52s）；policy 臂 4-7 audit 有 plugin.ready；arm8 cline_policy 0（无 policy）；legacy `qiming_arm9_sessions` 目录已不存在。✅ 隔离验证 OK。
- **放 500 全量**：`launch_doubao_10x500.sh`（11:07 起）10 臂全 RUN，API 探活 200，qiming cmdline 含 `--run-tag doubao10x500`。config hash manifest 已写。
- WAITING:1（predict 运行中）。

## wake1340 10:4x · 用户令（2026-12-11 最新）· trace 必须隔离可回溯 + 报告带归档信息节 → 改脚本提交推送后重跑

- **新令**：「每个实验都有【归档信息】节，给出打包的 trace 供深入分析。为了给出这个报告，trace 必须隔离能够回溯。安排 harness 按此修改脚本，提交&推送，然后重跑。」（顺序：改脚本 → commit+push → 清旧产物 → 重跑 10×500）
- **现状核验**：cline/zhulong（arm0-8）`DATA_DIRS=.../cline_data{WORKDIR_TAG}` 已带 run_tag（`cline_data_ablate_<id>_doubao10x500`）✅；**qiming（arm9）`QIMING_HOME_ROOT=.../qiming_arm9_sessions` 不带 run_tag ❌**（下次跑会与本次 10×500 混在同一个 `<iid>/` 下）。
- **改动（4 文件）**：
  1. `run_qiming_predict.py`：加 `--run-tag` 参数；`QIMING_HOME_ROOT` 默认 `qiming_arm9_sessions_{run_tag}`（有 run_tag 且未显式设 env 时）。
  2. `launch_doubao_10x500.sh`：arm9 启动传 `--run-tag "$RUN_TAG"`（→ `qiming_arm9_sessions_doubao10x500/`）。
  3. 新增 `archive_traces_by_runtag.py`：按 run_tag 打包 trace（tar.gz）+ size + sha256 + per-arm case 数 → manifest `trace_archive_<tag>.json`（落 `harness_traces/archive/`）。
  4. `gen_report_10way_doubao_pro_500.py`：加【归档信息】节（动态读 manifest，含打包 trace 路径/size/sha256/覆盖范围；qiming 路径改带 run_tag）。
- **已测**：`py_compile` 3 py 全过 + `bash -n` 过；`archive_traces_by_runtag.py --run-tag doubao10x500 --no-tar` 实测 total_cases=299、arm9(qiming)=9（走 legacy fallback 因 tagged 目录尚未存在）。
- **下一步**：commit+push → `launch_doubao_10x500.sh stop` → 清旧产物（legacy `qiming_arm9_sessions/` 无 tag + `predictions_ablate_*` + `cline_data_ablate_*` + `logs_doubao_pro` 旧日志）→ canary + 重跑 500。WAITING:0（执行中）。

## wake1339 10:35 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `fc7a86777a`（wake1337 policy trace check，已消费）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN；`ss -tln` 9100-9109 全 LISTEN（status 脚本 "DOWN" 仍是 grep 空串显示 bug）。
- **预测进度**：arm0=15、arm1=11、arm2=13、arm3=10、arm4=39、arm5=19、arm6=36、arm7=25、arm8=16、arm9(qiming)=7。arm3 最慢（10/500，zhulong agentic+medium 慢臂，正常），policy 臂 arm4/arm6 领先。
- trace 持续落 NFS（`/nas_inference/.../cline_data_ablate_*_doubao10x500/` + `qiming_arm9_sessions/`）。WAITING:1（predict 运行中）。

## wake1338 10:3x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362 已 DONE（无新令）；任务书最新 = 2026-12-11「检查 trace 确保 policy 引擎配置正确」令，已由 wake1337 闭合。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN；`ss -tln` 9100-9109 均 LISTEN（status 脚本 "DOWN" 是 grep 空串显示 bug）。
- **预测进度**（predictions_ablate_*_doubao10x500/*.json + predictions_ablate_arm9_*/qiming__*.json）：arm0=12、arm1=6、arm2=8、arm3=2、arm4=32、arm5=18、arm6=28、arm7=21、arm8=15、arm9(qiming)=6。arm3 最慢（2/500，zhulong agentic+medium 慢臂，正常）。
- trace 仍持续落 NFS（`/nas_inference/.../cline_data_ablate_*_doubao10x500/` + `qiming_arm9_sessions/`）。WAITING:1（predict 运行中）。

## wake1337 10:2x · 用户令（2026-12-11 最新）· 检查 trace 确保 policy 引擎配置正确 —— 10 臂全 OK

- **结论（trace + policy_audit.ndjson 双证据，不以 env/文件存在为据）**：10 臂全 OK，policy 配置正确。机器证据落 `run/harness/policy_trace_check_10x500.json`。
- **arm4-7（zhulong-policy，应开 policy）OK**：每臂 `/tmp/zhulong_policy_*/policy_audit.ndjson`（用 agent-policy.json 归属 arm，限定 `doubao10x500`）→ arm4=27 文件/plugin.ready=27/rac.allow=21·deny=18；arm5=14/14/21·14；arm6=24/24/19·18；arm7=20/20/22·20。**plugin.ready == case 数（policy 每 case 都加载）+ run_approved_command deny>0（policy 真在拦，deny 原因如 "filePath is not a regular file"）**。
- **关键口径**：zhulong harness **无 `run_commands` 工具**。裸 shell 工具名是 `run_command`/`run_shell_command`，policy 引擎把它**替换**为 `run_approved_command`（受控 allow/deny）。`run_commands` 是 **cline** harness 的工具名（仅 arm8 用）。所以「run_commands deny」对 zhulong 是 **N/A**，等价证据 = `run_approved_command` 的 deny 计数。
- **arm8（cline-patched，应无 policy）OK**：`/tmp/cline_policy_*/` 当前 run 的 14 个目录**只写 agent-policy.json、0 个 policy_audit.ndjson**（`run_cline_patched` 仍写模板但 `CLINE_AGENT_POLICY_PATH`/`CLINE_REQUIRED_PLUGINS` 已显式 `None` pop——`_run` 支持 value=None 删除，见 run_single.py:182-183 + run_harness.py:130-131）。**trace 里是裸 `run_commands`(x82) + `submit_and_exit`，无 `run_approved_command` ⇒ 确证无 policy**。历史 run1(202)/run2(191) audit 是修复前 arm8 误带 policy 的产物，与本次无关。
- **arm0-3（zhulong，应无 policy）OK**：无 zhulong_policy/cline_policy audit（0 文件引用 ablate_0~3_doubao10x500）；trace 裸 `run_command`/`run_shell_command`（各 1-3），`run_approved_command=0`。
- **trace 侧反证（全量扫 messages.json 工具名）**：arm4-7 有 `run_approved_command`(34-49)、裸 shell=0；arm8 裸 `run_commands`(82)、rac=0；arm0-3 裸 shell、rac=0。与 audit 完全互证。
- **防再犯（任务#6）已接好**：`launch_doubao_10x500.sh preflight`（L69-91）与 `eval_doubao_10x500.sh`（L79/82）均调用 `preflight_policy_check.sh`（policy 臂 audit 非空 + plugin.ready>=case 数 + run_commands allow>0→ABORT；无 policy 臂 audit 非空→ABORT）。本轮实测 `bash launch_doubao_10x500.sh preflight` = **ALL PASS**。
- **predict 运行中**（`launch_doubao_10x500.sh status`）：arm0-9 已完成 9/4/5/1/23/13/21/17/12/5 题；10 个 gw_proxy UP（status 脚本里 "DOWN" 是 grep 显示 bug，实际 `ss -tln` 均 UP）。WAITING:1（predict 运行中）。

## wake1336 10:1x · 用户令（2026-12-11 最新）· 验证 trace 是否落 /nas_inference 盘 —— 逐臂核验全 OK

- **结论（10 臂全 OK，无 FAIL，无需修复）**：
  - **qiming (arm9) OK**：canary 题 `astropy__astropy-12907` 落 `/nas_inference/app.e0031982/harness_traces/qiming_arm9_sessions/astropy__astropy-12907/sessions/20261211-095042-386a81/`，四件齐全：`transcript.json`(85902B)、`meta.json`(496B)、`session.log`(1198B)、`outputs/output-001.log`(76869B)。另有 django-11099/astropy-13033/astropy-13236 共 4 case 均三件齐（部分无 outputs 属正常）。
  - **cline/zhulong (arm0-8) OK**：每臂 `cline_data_ablate_<id>_doubao10x500/<harness>__<iid>/sessions/` 下 `*.messages.json`+`*.json` 均真实产生。计数（messages.json/dirs）：arm0 37/11、arm1 33/9、arm2 37/10、arm3 38/8、arm4 14/14、arm5 10/10、arm6 15/15、arm7 11/11、arm8(cline-patched) 10/10。
  - **旧 `cline_data/`（无 tag）为空 = 正常**：那是 wake1332 迁移播种残留目录，不是本次 10×500 的活跃路径；活跃路径带 `_ablate_*_doubao10x500` 后缀，均已有真实数据。
- **命令行核验**：全部运行中 bun 进程 `--data-dir` 均指向 `/nas_inference/.../cline_data_ablate_*_doubao10x500/`；git workdir 仍在 /dev/shm（按令第 4 条允许，可 re-clone）；🚫 无任何进程用旧 `/nas_train/.../cline_harness_data` 或把 trace 写 /dev/shm。
- **源码核验**：`run_verified_full.py:66-67` `DATA_DIRS` 默认 `/nas_inference/.../cline_data{WORKDIR_TAG}`；`run_qiming_predict.py:33` `QIMING_HOME_ROOT` 默认 `/nas_inference/.../qiming_arm9_sessions`，且已删 `shutil.rmtree`。均落 NFS。
- **10×500 predict 运行中**：arm9 qiming 已出 3 预测（astropy-12907/13033、predictions_qiming.json）；cline/zhulong 各臂持续产出。WAITING:1（predict 运行中）。

## wake1335 10:0x · 用户令（2026-12-11 最新）· 启动 10×500（完整 SWE-bench Verified 500 题）

- **新令**：「启动 10x500，其它跟 10x100 一样，只换题集 = 完整 SWE-bench Verified 500 题」。WAITING:0 立即执行，先 canary 再放全量。
- **新建 5 脚本（500 版）**：① `launch_doubao_10x500.sh`（`IDS_FILE=verified_500_ids.txt`、`RUN_TAG=doubao10x500`、config hash manifest=`config_hash_doubao10x500.json`、policy 臂沿用 arm4-7 `CLINE_REQUIRED_PLUGINS` / arm8 无 policy——run_single.py 内部已正确，无需改）；② `eval_doubao_10x500.sh`；③ `gen_report_10way_doubao_pro_500.py`（`DENOM=500`/`RUN_TAG=doubao10x500`/`IDS_FILE=verified_500_ids.txt`，输出 `report_harness_10way_doubao_pro_500_zh.html` + `ablation_10way_doubao_pro_500_summary.json`，归档信息段改 NFS 落盘说明）；④ `policy_config_hash_500.py`；⑤ `canary_doubao_10x500.sh`。
- **canary 结果（每臂 1 题 astropy__astropy-12907）**：✅ policy 臂 4-7 各 1 个 `policy_audit.ndjson`（`plugin.ready=1`、`deny=1`、`run_commands_allow=0`，均含 run_tag `doubao10x500`）；✅ arm8 `cline_policy` 0 audit（无 policy）；✅ arm1/2/4/5/6/7/8/9 出 patch/预测；arm0/arm3（zhulong 非 policy 臂，同二进制，慢）未等完成即 kill（会在全量里重跑，无损失）。
- **已放 500 全量 predict**：`launch_doubao_10x500.sh` 起 10 臂 workers=8（arm0-8 zhulong/zhulong-policy/cline + arm9 qiming workers=3），doubao-pro 探活 HTTP 200、10 代理 UP、config hash manifest 已写（`ids_sha=a6b0fd7c…`）。predict 异步运行中。
- **trace 落 NFS**（沿用上条令）：cline/zhulong session → `/nas_inference/app.e0031982/harness_traces/cline_data_ablate_<id>_doubao10x500/`；qiming → `.../qiming_arm9_sessions/`；git workdir 仍 /dev/shm。
- 下一步：predict 收口后 `bash eval_doubao_10x500.sh` → `gen_report_10way_doubao_pro_500.py`。WAITING:1（predi