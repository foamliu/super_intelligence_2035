# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- HEALTH: 2026-12-11 12:5x: 用户令「trace 隔离」已闭环。10×500 全量 predict 健康运行中（10 臂全 RUN、done≈732/5000、ERROR=0、infra=1 arm4、429 无新增降并发，非风暴）。trace 隔离复核 OK（qiming_arm9_sessions_doubao10x500/；9 个 cline_data_ablate_*_doubao10x500/；无 untagged 残留）。等 predict 收口后 eval + gen_report + archive_traces_by_runtag.py。 -->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1)、arm8 误带 policy(轴2)。run3/run1/run2 policy 结论作废已加 INVALID 水印。RCA: reports/report_harness_policy_config_rca_zh.html（B1-B5 VERIFIED；B6 追溯式 PARTIAL） -->
```
PHASE:        Phase 7 · trace 按 run_tag 隔离 + 报告归档信息节 + 重跑（2026-12-11 新用户令）
已完成:       改 run_qiming_predict.py（--run-tag 隔离 QIMING_HOME_ROOT）· launch_doubao_10x500.sh（arm9 传 --run-tag）· canary_doubao_10x500.sh（arm9 补 --run-tag）· 新增 archive_traces_by_runtag.py · gen_report_10way_doubao_pro_500.py（归档信息节）· commit+push（804049e517 + 9e9603c4eb + a07f471579）· 停旧 predict · 归档旧产物 · 重跑 canary（qiming 落 tagged 目录验证 OK）· 放 500 全量
 当前动作:     wake1365 12:5x: 10×500 predict 健康运行中（10 臂全 RUN，arm0-9 done=51/47/48/43/115/93/112/104/99/20，合计~732/5000；ERROR=0、infra=1(arm4)；429 无新增降并发）。
下一步:      predict 收口后 eval + gen_report（含归档信息节）+ archive_traces_by_runtag.py 打包 trace；期间巡检进度/429。
阻塞:         无
ERROR_COUNT:  0
```

## wake1365 12:5x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（10f0a3eef2，ahead/behind=0/0）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **51/47/48/43/115/93/112/104/99/20**（合计 ~732/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"\|"error":true"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴（≥4 臂同时 0 成功）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（20 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立、无混杂。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（status 脚本 "DOWN" 为 grep 空串显示 bug）。
- 无待办。WAITING:1（predict 运行中）。

## wake1364 12:51 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-11 12:25:06`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch + pull --ff-only 后 HEAD==origin/main（7c6846bc35，仅 vision/posttrain 心跳，ahead/behind=0/0）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **50/45/46/39/111/89/107/102/96/18**（合计 ~703/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"\|"error":true"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴（≥4 臂同时 0 成功）。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（18 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立、无混杂。
- 无待办。WAITING:1（predict 运行中）。

## wake1363 13:00 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（de4f52e50a，ahead/behind=0/0）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **49/43/45/39/107/89/105/99/92/16**（合计 ~684/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"\|"error":true"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **trace 隔离复核（对最新用户令）**：qiming → `qiming_arm9_sessions_doubao10x500/`（16 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；`qiming_arm9_sessions`（无 tag）不存在 ⇒ ✅ 隔离成立、无混杂。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴（≥4 臂同时 0 成功）。
- **进程/资源自检**：predict=`pgrep -fc 'run_verified_full.py predict'`=10、run_single=44、qiming=4；CPU 顶 = pretrain_launcher（非本线，勿碰）。gw_proxy 端口 9100-9109 全 LISTEN（status 脚本 "DOWN" 为 grep 空串显示 bug）。
- 无待办。WAITING:1（predict 运行中）。

## wake1362 12:50 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（ee85815aa5，ahead/behind=0/0）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **46/42/45/38/103/87/102/96/89/15**（合计 ~663/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"\|"error":true"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **trace 隔离复核（对最新用户令）**：qiming → `qiming_arm9_sessions_doubao10x500/`（15 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立、无混杂。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴（≥4 臂同时 0 成功）。
- **进程/资源自检**：predict=`pgrep -fc 'run_verified_full.py predict'`=10、run_single=43；CPU 顶 = pretrain_launcher（非本线，勿碰）。
- 无待办。WAITING:1（predict 运行中）。

## wake1361 12:40 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch + pull --ff-only 后 HEAD==origin/main（并入 news R441 心跳）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **44/42/43/38/100/85/100/91/86/15**（合计 ~644/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"\|"error":true"' predictions_ablate_*_doubao10x500/*.json` = 0；预测文件共 649）。
- **trace 隔离复核（对最新用户令）**：qiming → `qiming_arm9_sessions_doubao10x500/`（15 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；`qiming_arm9_sessions`（无 tag）已不存在 ⇒ ✅ 隔离成立、无混杂。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴（≥4 臂同时 0 成功）。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- 无待办。WAITING:1（predict 运行中）。

## wake1360 12:35 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **43/39/41/36/95/83/96/84/81/14**（合计 ~612/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"\|"error":true"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **qiming（arm9）**：`run_qiming_predict.py` 在跑（`--run-tag` 隔离已生效，`qiming_arm9_sessions_doubao10x500/`）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴（≥4 臂同时 0 成功）。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- 无待办。WAITING:1（predict 运行中）。

## wake1359 12:4x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（无新提交）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **42/38/39/37/93/81/95/79/79/13**（合计 ~596/5000）。patch≈done、infra=0 ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"\|"error":true"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **qiming（arm9）**：`run_qiming_predict.py` 在跑（`--run-tag` 隔离已生效，`qiming_arm9_sessions_doubao10x500/`）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴（≥4 臂同时 0 成功）。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（status 脚本 "DOWN" 为 grep 空串显示 bug）。
- 无待办。WAITING:1（predict 运行中）。

## wake1358 12:3x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（b826e4adfb 为 data 线心跳，本线无未推提交）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **40/37/35/34/89/77/91/72/74/12**（合计 ~561/5000）。patch==done、infra=0 ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"\|"error":true"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **qiming（arm9）**：`run_qiming_predict.py` PID 3440493 在跑（`--run-tag` 隔离已生效）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` 空（无新增降并发）；臂持续产出、无风暴（≥4 臂同时 0 成功）。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- 无待办。WAITING:1（predict 运行中）。

## wake1357 12:2x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（50e78842c6，ahead/behind=0/0）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **39/35/33/34/85/75/91/67/68/12**（合计 ~539/5000）。patch==done、infra=0 ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"\|"error":true"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` 空（无新增降并发）；臂持续产出、无风暴（≥4 臂同时 0 成功）。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（12 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1356 12:22 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（ab0fb51ccd，ahead/behind=0/0）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **37/32/30/28/78/72/87/61/63/11**（合计 ~499/5000）。patch==done、infra=0 ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"\|"error":true"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **429 巡检**：`grep adaptive.*429 /tmp/launch_doubao_10x500_*.log` 无新增；臂持续产出、无风暴（≥4 臂同时 0 成功）。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（11 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1355 12:16 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（f7f0a33d67，ahead/behind=0/0）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **35/30/27/27/74/69/83/55/61/10**（合计 ~471/5000，predictions 落盘 477 文件）。patch==done、infra=0 ⇒ **0 真实 ERROR**。
- **429 巡检**：`grep adaptive` 逐臂 = arm2(11:20 降 8→4，后 11:37/11:53/12:09 三次 clean ramp 升至 7)、arm7(11:17 降，后 11:33/11:49/12:04 ramp 至 7)、arm4(11:44 降，12:01/12:16 ramp 至 6)、arm5(1 次降)、arm6(1 次降)。**均单次自适应降并发 + 随后 clean ramp 回升，臂持续产出，非风暴**（≥4 臂同时 0 成功）。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（11 匹配含 1 复用；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（带 run_tag）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1354 12:12 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（ahead/behind=0/0）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **31/29/25/26/69/66/77/52/58/9**（合计 ~451/5000，predictions 落盘 451 文件）。patch==done、infra=0 ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"\|"error":true"'` = 0）。
- **429 巡检**：仍只 arm2/arm4/arm5/arm7 各 1 次 `[adaptive] 429 -> concurrency 8 -> 4`（arm5 为新增单次），均单次自适应降并发、臂仍 RUN 持续产出，非风暴（≥4 臂同时 0 成功）。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（9 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1353 12:08 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 origin/main 新增 posttrain wake1456（3 文件，survey 闭合），无新令；已 fast-forward 合并（HEAD==origin/main=628ccb48f6）。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **29/26/22/27/67/64/74/48/54/8**（合计 ~419/5000）。patch==done、infra=0 ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"\|"error":true"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **429 巡检**：仍只 arm2(11:20)/arm7(11:17)/arm4(11:44) 各 1 次 `[adaptive] 429 -> concurrency 8 -> 4`，均单次自适应降并发、臂仍 RUN 持续产出，非风暴（≥4 臂同时 0 成功）。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1352 12:1x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 origin/main 仅新增 vision wake#12300 心跳（2 文件），无新令；已 fast-forward 合并。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **27/23/18/25/62/60/68/45/51/8**（合计 ~387/5000）。patch==done、infra=0 ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"\|"error":true' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **429 巡检**：仍只 arm2(11:20)/arm7(11:17)/arm4(11:44) 各 1 次 `[adaptive] 429 -> concurrency 8 -> 4`，均单次自适应降并发、臂仍 RUN 持续产出，非风暴（≥4 臂同时 0 成功）。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1351 12:0x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **26/22/16/22/57/53/59/39/44/8**（合计 ~346/5000）。patch==done、infra=0 ⇒ **0 真实 ERROR**（`grep -rl ERROR` 13 文件 = diff 文本内 "ERROR" 字样误命中，无 `"status":"error"`/`"error":true` 字段）。
- **429 巡检**：`grep -h 429` 仍只 arm2(11:20)/arm7(11:17)/arm4(11:44) 各 1 次 `[adaptive] 429 -> concurrency 8 -> 4`，均单次自适应降并发，臂仍 RUN 持续产出，非风暴（≥4 臂同时 0 成功）。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1350 11:56 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（ahead=1 为 data 线 `0b3fdebb79` 未推，非本线；本线无未推提交）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **24/21/14/21/54/47/56/34/42/8**（合计 ~321/5000）。patch==done、infra=0 ⇒ **0 真实 ERROR**（`grep -rl ERROR predictions_ablate_*_doubao10x500` = 0）。
- **429 巡检**：`grep -c 429` 仍只 arm2/arm4/arm7 各 1 次单次 `[adaptive] 429 -> concurrency 8 -> 4`，无新增；非风暴（≥4 臂同时 0 成功）。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（8 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立。
- **arm9 预测目录**：`predictions_ablate_arm9_doubao10x500/qiming__*.json` = 7 落盘（status 8 = 1 题在途）；`predictions_ablate_arm9_qiming/`（166 文件）为旧目录，非本轮，勿混。
- 无待办。WAITING:1（predict 运行中）。

## wake1349 11:47 · 空闲巡检（无新令，predict 运行中）+ 收口遗留报告提交

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **21/15/12/17/46/38/46/27/32/6**（合计 ~260/5000）。patch==done、infra=0 ⇒ **0 真实 ERROR**。
- **`grep -rl ERROR` 11 文件 = 误命中**：逐文件查为 `model_patch` diff 文本内含 "ERROR" 字样（如 sklearn-10908 feature_extraction/text.py），非预测失败；status 脚本 patch==done 口径为准。
- **429 巡检**：`grep -l 429` = arm2(11:20)/arm7(11:17)/**arm4(11:44 新增)** 各 1 次 `[adaptive] 429 -> concurrency 8 -> 4`，均单次自适应降并发、臂仍 RUN 持续产出，非风暴（≥4 臂同时 0 成功）。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立。
- **收口遗留报告提交**（be2f478b30）：① `report_harness_10way_doubao_pro_100_zh.html` 工作树为 09:37 用新脚本（45c3251649 移「实验配置」表→增「归档信息」节）重生成的版本，未提交导致与已提交脚本不一致，本次收口提交；② `report_qiming_source_analysis_zh.html` 补 NFS 迁移说明（原 /dev/shm 措辞已过时，改述 2026-12-11 迁 /nas_inference + run_tag 隔离）。
- 无待办。WAITING:1（predict 运行中）。

## wake1348 11:43 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（ahead/behind=0/0）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **13/12/9/14/37/32/38/23/26/6**（合计 ~210/5000）。ERROR=0（`grep -rl ERROR predictions_*` = 0）。infra=0。
- **429 巡检**：`grep -l 429 logs_doubao_pro/*doubao10x500*.log` 仍只有 arm2/arm7 各 1 次（11:20/11:17 单次自适应降并发 8→4），无新增；非风暴（风暴判据 = ≥4 臂同时 0 成功）。
- **gw_proxy 复核**：status 脚本显示 10 臂 gw_proxy 全 "DOWN" 是 grep 空串显示 bug；`ss -tln` 实见 9100-9109 全 LISTEN（10 端口）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（6 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1347 11:42 · 空闲巡检（无新令，predict 运行中）+ 体积归档

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（ahead/behind=0/0）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **9/8/4/12/31/25/33/19/23/5**（合计 ~169/5000，predictions 落盘 194 文件）。ERROR=0。arm2/arm9 "idle" = 该臂当前无活跃 worker（串行/慢题），非卡死。
- **429 巡检**：仅 arm2（11:20:19）与 arm7（11:17:22）各 1 次 `[adaptive] 429 -> concurrency 8 -> 4`，无新增；非风暴（≥4 臂同时 0 成功才算风暴）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（5 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；legacy → `legacy_pre_runtag_20261211_105845/`；空 `cline_data/` 目录（09:30，无 trace）无影响。✅ 隔离成立。
- **体积归档**：MEMORY 43.6KB 超硬限 → wake1333~wake1233（10×100 收口 + NFS 迁出 + policy 证据 + 历史消融）原文搬 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1333~wake1233」节，MEMORY 降至 19.3KB。
- 无待办。WAITING:1（predict 运行中）。

## wake1346 11:41 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **8/6/4/11/25/21/25/17/18/5**（合计 ~140/5000，predictions 落盘 155 文件：arm0-8 150 + arm9 5）。ERROR=0。
- **429 巡检**：仅 arm2（11:20:19）与 arm7（11:17:22）各 1 次 `[adaptive] 429 -> concurrency 8 -> 4`，与 wake1345 相同、无新增；非风暴（风暴判据 = ≥4 臂同时 0 成功）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（5 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1345 11:28 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；git fetch 后 HEAD==origin/main。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN；`ss -tln` 9100-9109 全 LISTEN（status 脚本 "DOWN" 为 grep 空串显示 bug，`ss` 实见 10 端口全 LISTEN）。done/500：arm0-9 = **7/5/4/10/18/16/20/15/16/4**（合计 ~115/5000，predictions 落盘 121 文件）。arm0/2 显示 idle = 该臂当前无活跃 worker（串行/慢题），非卡死。
- **429 巡检**：仅 arm2（11:20:19）与 arm7（11:17:22）各 1 次 `[adaptive] 429 -> concurrency 8 -> 4`，与 wake1344 相同、无新增；非风暴（风暴判据 = ≥4 臂同时 0 成功）。
- 无待办。WAITING:1（predict 运行中）。

## wake1344 11:26 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；git fetch 后 HEAD==origin/main。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN；`ss -tln` 9100-9109 全 LISTEN。done/500：arm0-9 = **7/4/4/9/17/13/18/14/11/4**（合计 ~101/5000）。arm1/2 起步慢属正常（zhulong basic 串行/慢题）。
- **429 巡检**：仅 arm2（11:20:19）与 arm7（11:17:22）各 1 次 `[adaptive] 429 -> concurrency 8 -> 4`，均单次自适应降并发、臂仍 RUN 且持续产出，非风暴（风暴判据 = ≥4 臂同时 0 成功）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（astropy-12907/13033/13236/13398 已落）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；legacy `legacy_pre_runtag_20261211_105845/` 隔离。✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1343 11:20 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（ahead/behind=0/0）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN；`ss -tln` 9100-9109 全 LISTEN（status 脚本 "DOWN" 是 grep 空串显示 bug）。done/500：arm0-9 = **5/2/2/7/13/9/10/8/8/2**（合计 ~66/5000）。无 429（`grep -l 429 logs_doubao_pro/*doubao10x500*.log` 为空）。arm1/2 起步慢属正常（zhulong basic 串行/慢题）。
- trace 隔离状态不变：qiming → `qiming_arm9_sessions_doubao10x500/`；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`；旧产物在 `legacy_pre_runtag_20261211_105845/`。
- 无待办。WAITING:1（predict 运行中）。

## wake1342 11:15 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 ahead/behind=0/0（HEAD==origin/main）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN；`ss -tln` 9100-9109 全 LISTEN（status "DOWN" 是 grep 空串显示 bug，实际均 UP）；75 run_single 进程 + 9 run_verified_full predict + run_qiming_predict（arm9）。
- **进度**（done/500）：arm0-9 = 3/2/2/4/8/5/8/5/3/2；近 3min 新落 18 个预测文件（各臂持续写）。arm8/arm9 显示 "idle" = 该臂当前无活跃 worker（串行/队列调度），非卡死。
- **trace 隔离验证（重跑后复核）**：qiming trace 已落 `qiming_arm9_sessions_doubao10x500/`（astropy-12907/astropy-13033 已落）；legacy 无 tag `qiming_arm9_sessions/` 已不存在；cline/zhulong 落 `cline_data_ablate_<0-8>_doubao10x500/`；旧产物在 `legacy_pre_runtag_20261211_105845/`。✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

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
- 下一步：predict 收口后 `bash eval_doubao_10x500.sh` → `gen_report_10way_doubao_pro_500.py`。WAITING:1（predict 运行中）。

> 📦 wake1333~wake1233 心跳原文（10×100 收口 + trace NFS 迁出 + policy 证据 + 历史消融）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1333~wake1233」节

## 关键路径速查

- **harness 源码**：`/nas_train/app.e0031982/harness/`
- **产物目录**：`doc/BaiZe-ISEDA2027/run/harness/`
- **ablation 预测目录**：`run/harness/swebench_verified_full/predictions_ablate_{0-8}_run{1,2,3}/`
- **ablation 清单**：`run/harness/swebench_verified_full/ablation_set_{100,200}.txt`
- **报告**：`reports/report_harness_9way_ablation_100_{,run2_}zh.html`
- **429-poison rerun 脚本**：`run/harness/swebench_verified_full/restart_rerun_run3.sh`
- **eval 脚本**：`run/harness/swebench_verified_full/eval_all_arms_run3.sh`
- **报告生成器**：`run/harness/gen_report_9way_200_run3.py`
- **9 路消融配置**：arm0-7=zhulong(policy×compact×thinking); arm8=cline-patched 3.0.76; model=deepseek-v4-flash
- **金标清单 sha256**：`a88158d237824dfbd2fb780eabefe0fdc4c2a29862eb9fa388
