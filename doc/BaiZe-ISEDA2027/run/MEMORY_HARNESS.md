# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- HEALTH: 2026-12-11 14:3x: 用户令「trace 隔离」已闭环。10×500 全量 predict 健康运行中（10 臂全 RUN、done≈1375/5000、ERROR=0、infra=1 arm0+1 arm4、429 无新增降并发）。trace 隔离复核 OK（qiming_arm9_sessions_doubao10x500/ + 9 个 cline_data_ablate_*_doubao10x500/ 共 10 目录齐全；untagged cline_data/ 空目录无残留）。等 predict 收口后 eval + gen_report + archive_traces_by_runtag.py。 -->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1)、arm8 误带 policy(轴2)。run3/run1/run2 policy 结论作废已加 INVALID 水印。RCA: reports/report_harness_policy_config_rca_zh.html（B1-B5 VERIFIED；B6 追溯式 PARTIAL） -->
```
PHASE:        Phase 7 · trace 按 run_tag 隔离 + 报告归档信息节 + 重跑（2026-12-11 新用户令）
已完成:       改 run_qiming_predict.py（--run-tag 隔离 QIMING_HOME_ROOT）· launch_doubao_10x500.sh（arm9 传 --run-tag）· canary_doubao_10x500.sh（arm9 补 --run-tag）· 新增 archive_traces_by_runtag.py · gen_report_10way_doubao_pro_500.py（归档信息节）· commit+push（804049e517 + 9e9603c4eb + a07f471579）· 停旧 predict · 归档旧产物 · 重跑 canary（qiming 落 tagged 目录验证 OK）· 放 500 全量
 当前动作:     wake1385 14:3x: 10×500 predict 健康运行中（10 臂全 RUN，arm0-9 done=97/89/101/81/229/178/182/209/167/42，合计~1375/5000；ERROR=0、infra=1(arm0)+1(arm4)；429 无新增降并发）。
下一步:      predict 收口后 eval + gen_report（含归档信息节）+ archive_traces_by_runtag.py 打包 trace；期间巡检进度/429。
阻塞:         无
ERROR_COUNT:  0
```

## wake1385 14:3x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（4e3c220ebf，新增仅 harness 心跳）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN（arm9 qiming 单线程慢，存活）。done/500：arm0-9 = **97/89/101/81/229/178/182/209/167/42**（合计 ~1375/5000）。patch≈done、infra=1(arm0)+1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug，沿用 wake1381 结论）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（42 case = arm9 done）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全，arm0/4/8 分别 102/233/173 entries ≈ done+在跑）；untagged `cline_data/` 空目录（0 文件）无残留；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1384 14:2x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362` 12:25 SKIP .12）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git pull 后 HEAD==origin/main（83f633d187，新增仅 vision/posttrain 心跳）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN（arm9 qiming 单线程慢，存活）。done/500：arm0-9 = **96/88/99/80/224/175/178/203/164/41**（合计 ~1348/5000）。patch≈done、infra=2(arm0)+2(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；合计 10 个 tagged 目录、无 untagged 残留；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1383 14:17 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（43de62ea57，新增仅 data 心跳）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN（arm2 idle、arm9 qiming 单线程慢，均存活）。done/500：arm0-9 = **93/87/97/75/220/172/175/198/160/40**（合计 ~1317/5000）。patch≈done、infra=1(arm0)+1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（40 case，= arm9 done 数）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged 残留；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1382 14:11 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362` 12:25 SKIP .12）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD 落后 origin/main 1（designflow shard A 心跳 91002f2290，已 pull）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN（arm9 qiming 单线程慢，存活）。done/500：arm0-9 = **90/86/97/73/216/167/170/194/155/39**（合计 ~1287/5000）。patch≈done、infra=1(arm0)+1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；archive_traces_by_runtag.py + gen_report_10way_doubao_pro_500.py 落盘在 harness/；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1381 14:04 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362` 12:25 SKIP .12）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（ccdb846c6d，新增仅 posttrain/data/vision 心跳）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN（arm9 qiming 单线程慢，存活）。done/500：arm0-9 = **90/85/94/70/213/166/165/190/149/38**（合计 ~1260/5000）。patch≈done、infra=1(arm0)+1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged `qiming_arm9_sessions/` 残留（仅 legacy_pre_runtag 归档 + 空 cline_data/tmp）；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1380 14:01 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362` 12:25）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git merge 后 HEAD==origin/main（33e72ee468，新增仅 zhulong MEMORY/daily）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN（arm9 qiming 单线程慢，存活）。done/500：arm0-9 = **88/85/92/67/207/158/158/182/147/37**（合计 ~1221/5000）。patch≈done、infra=1(arm0)+1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（= arm9 done 数）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged `qiming_arm9_sessions/` 残留；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1379 13:57 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（无 behind）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN（arm9 qiming 单线程慢，存活）。done/500：arm0-9 = **86/83/89/65/202/152/155/179/141/36**（合计 ~1188/5000）。patch≈done、infra=1(arm0)+1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（37 case，≈ arm9 done+在跑）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged `qiming_arm9_sessions/` 残留、`cline_data/`(旧) 空；✅ 隔离成立。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- 无待办。WAITING:1（predict 运行中）。

## wake1378 13:53 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362` 12:25 SKIP .12）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（新增仅 data/vision 心跳）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN（arm9 qiming 单线程慢，存活）。done/500：arm0-9 = **82/80/85/63/197/149/152/174/137/35**（合计 ~1154/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（35 case，= arm9 done 数）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged 残留；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1377 13:49 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362` 12:25 SKIP .12）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（971a382a2b，新增仅 data/vision 心跳）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN（arm9 qiming 单线程慢，`pgrep run_qiming_predict.py`=3440493 存活）。done/500：arm0-9 = **79/76/82/60/190/142/148/167/133/34**（合计 ~1111/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（34 case，= arm9 done 数）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged 残留；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1376 13:44 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362` 12:25 SKIP .12）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；HEAD==origin/main（e296b2e0dd）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN（arm0 瞬时 idle 正常）。done/500：arm0-9 = **75/72/77/59/180/135/144/159/129/34**（合计 ~1064/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（34 case，= arm9 done 数）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged 残留（仅 legacy_pre_runtag 归档 + 空 cline_data/tmp）；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1375 13:38 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`，12:25 SKIP .12）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；HEAD==origin/main（dfe9905c6c 本轮自提交）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **75/70/76/58/177/130/140/154/126/33**（合计 ~1039/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（33 case，= arm9 done 数）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged `qiming_arm9_sessions/` 残留；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1374 13:36 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git pull 后 HEAD==origin/main（c370425436，新增仅 vision heartbeat）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **75/68/76/57/170/126/137/150/123/31**（合计 ~1013/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（31 case，= arm9 done 数）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged `qiming_arm9_sessions/` 残留；✅ 隔离成立。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- **policy 复核**：arm4-7 `zhulong_policy_*/policy_audit.ndjson` 活跃（/tmp find 命中 1215 文件）；arm8 `cline_policy_*/policy_audit.ndjson` Dec11 11:00 后=0 ⇒ arm8 无 policy（旧 /tmp 残留均为修复前 Dec5-10）。✅ 配置正确。
- 无待办。WAITING:1（predict 运行中）。

## wake1373 13:31 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（9cc48c3fb0，新增仅 data/posttrain/pretrain 心跳）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **75/67/75/57/163/121/134/145/120/29**（合计 ~986/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（29 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录）；无 untagged `qiming_arm9_sessions/` 残留；✅ 隔离成立。
- **policy 复核**：arm4-7 `zhulong_policy_*/policy_audit.ndjson` 活跃（近 30min=137、本次起跑 11:07 后=580）；arm8 `cline_policy_*/policy_audit.ndjson` 近 30min=0、Dec11 11:00 后=0 ⇒ arm8 无 policy（/tmp 里 393 个 cline_policy 文件均为修复前 Dec5-10 旧残留，grep `ablate_8_doubao10x500`=0）。✅ 配置正确。
- 无待办。WAITING:1（predict 运行中）。

## wake1372 13:26 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（f9752b1f6b，新增仅 data/zhulong/vision/designflow/pretrain 心跳）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **72/67/74/55/154/117/131/138/114/27**（合计 ~949/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（27 case，= arm9 done 数）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged `qiming_arm9_sessions/` 残留；✅ 隔离成立。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- 无待办。WAITING:1（predict 运行中）。

## wake1371 13:25 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（421c9ca242，新增仅 pretrain auto-commit）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **69/67/73/54/150/113/129/135/111/26**（合计 ~927/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（26 case，= arm9 done 数）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged `qiming_arm9_sessions/` 残留；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1370 13:17 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（8796ca24d4 harness wake1369；新增仅 pretrain/data/vision 心跳）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **67/62/68/54/144/108/127/127/108/25**（合计 ~890/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（25 case，= arm9 done 数）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged `qiming_arm9_sessions/` 残留；✅ 隔离成立。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- 无待办。WAITING:1（predict 运行中）。

## wake1369 13:13 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch + merge 后 HEAD==origin/main（525477d3eb，ahead/behind=0/0；新增仅 vision heartbeat）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN，各 workers=8。done/500：arm0-9 = **59/58/63/54/134/107/124/122/105/24**（合计 ~850/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（24 case，= arm9 done 数）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged `qiming_arm9_sessions/` 残留；空目录 `cline_data/`、`tmp/` 0 文件不干扰；✅ 隔离成立。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- 无待办。WAITING:1（predict 运行中）。

## wake1368 13:08 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（ahead/behind=0/0）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN，10 个 launcher（ppid=1）各 workers=8。done/500：arm0-9 = **55/53/59/54/128/104/121/118/101/23**（合计 ~816/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（canary 题 astropy__astropy-12907 四件套齐全：meta.json 497B / session.log 2064B / transcript.json 27590B / outputs/）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged `qiming_arm9_sessions/` 残留，旧产物在 `legacy_pre_runtag_20261211_105845/`；✅ 隔离成立。
- **脚本语法**：`archive_traces_by_runtag.py` / `run_qiming_predict.py` / `gen_report_10way_doubao_pro_500.py` py_compile 通过。
- 无待办。WAITING:1（predict 运行中）。

## wake1367 13:0x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **55/49/55/50/124/97/116/111/100/22**（合计 ~779/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged `qiming_arm9_sessions/` 残留；✅ 隔离成立。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- 无待办。WAITING:1（predict 运行中）。

## wake1366 12:5x · 空闲巡检（无新令，predict 运行中）+ 体积归档

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git 后 HEAD==origin/main。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **53/49/51/43/117/95/112/105/99/21**（合计 ~745/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"' predictions_ablate_*_doubao10x500/*.json` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（21 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；无 untagged `qiming_arm9_sessions/` 残留；✅ 隔离成立。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（10 端口；status 脚本 "DOWN" 为 grep 空串显示 bug）。
- **体积归档**：MEMORY 41.2KB 超硬限 → wake1364~wake1342（23 条空闲巡检）原文搬 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1342~1364」节，MEMORY 降至 15.7KB。
- 无待办。WAITING:1（predict 运行中）。

## wake1365 12:5x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（10f0a3eef2，ahead/behind=0/0）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **51/47/48/43/115/93/112/104/99/20**（合计 ~732/5000）。patch≈done、infra=1(arm4) ⇒ **0 真实 ERROR**（`grep -rl '"status":"error"\|"error":true"'` = 0）。
- **429 巡检**：`grep -h 'adaptive.*429' /tmp/launch_doubao_10x500_*.log` = 0 新增降并发；臂持续产出、无风暴（≥4 臂同时 0 成功）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（20 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立、无混杂。
- **gw_proxy 复核**：`ss -tln` 9100-9109 全 LISTEN（status 脚本 "DOWN" 为 grep 空串显示 bug）。
- 无待办。WAITING:1（predict 运行中）。

> 📦 wake1364~wake1342 心跳原文（23 条空闲巡检，10×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1342~1364」节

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