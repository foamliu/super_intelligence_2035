# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- HEALTH: 2026-12-11 01:24: 10×100 predict 998/1000(arm0-9=100/98/100/100/100/100/100/100/100/100). 2剩(全django,全arm1). 01:18(arm1=97)→01:24(arm1=98,+1/6min,11728收口). 剩2:11734运行中(etime~110s,bun 8.5%活跃,db-wal 01:23写)/11740. 并发1(django共用单一workdir串行). ⇒predict点估计≈01:35 Dec11,乐观01:30/悲观03:30(多触1800s). 无429/无infra. B1(arm4-7 audit=100/100 plugin.ready=100 run_commands=0 rac deny=78/112/80/109,01:24实扫)/B2(arm8 audit=0)本轮01:24实扫绿,B3源码实扫绿(agent-policy-engine/index.ts:112+1414-1418 hardcoded deny run_commands),B5绿(8ed4fee064 19:09 arm8 66前+34后均0 audit),B6追溯式,B4 TODO等predict收口. gate仍PARTIAL — PILOT/CONFIG-DRIFT. 不打断predict,只读监测. -->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1,缺 CLINE_REQUIRED_PLUGINS)、arm8 误带 policy(轴2)。run3/run1/run2 的 policy 结论全部作废，已加 INVALID 水印。以 10×100 修复后重跑为准。RCA: reports/report_harness_policy_config_rca_zh.html -->
```
PHASE:        Phase 3 · 10×100 doubao-pro predict running (998/1000) + 22:0x用户令已交付 (wake1235)
已完成:       Step1 kill · Step2 policy fix · Step3 predict · RCA v1/v2 · 防再犯①-⑤ · 报ETA+证据B1-B6(落盘policy_evidence_10x100.json) · arm9崩溃修复(errors=replace)+重启
当前动作:     wake1235 01:24: 只读监测predict(998/1000,2剩全django arm1)。T实测01:24:24: arm0-9=100/98/100/100/100/100/100/100/100/100。01:18(arm1=97)→01:24(arm1=98,+1/6min,11728收口)。剩2(全django):11734运行中(etime~110s,bun 8.5%活跃,db-wal 01:23写)/11740。无429/无infra。B1(arm4-7 audit各100 plugin.ready各100 run_commands=0 rac deny=78/112/80/109 allow=92/113/95/134)/B2(arm8 audit=0)本轮01:24实扫绿,B3源码实扫绿(agent-policy-engine/index.ts:112 RAW_SHELL_TOOLS含run_commands + :1414-1418 hardcoded deny),B5绿(8ed4fee064 19:09 arm8 66前+34后均0 audit),B6追溯式(ids_sha256=a88158d2),B4 TODO(等predict收口),policy_evidence_10x100.json 01:24已更新ETA。
下一步:       predict收口(arm1为最后,剩2条~01:35) → B4 case级负例(起1臂去CLINE_REQUIRED_PLUGINS贴ABORT) → bash eval_doubao_10x100.sh → gen_report → PARTIAL→VERIFIED → commit+push
阻塞:         无（B4 case级负例等 predict 收口；predict 不打断）
ERROR_COUNT:  0
```

## wake1235 01:24 · 只读监测 predict 998/1000（01:18→01:24 arm1 97→98 +1，11728 收口）+ 实扫 B1/B2

- 只读监测，不打断 predict。T 实测 01:24:24：arm0/2-9=100 DONE arm1=98 ⇒ 998/1000，2 剩（全 arm1，全 django）。01:18→01:24 arm1 97→98（+1/6min，11728 收口）。
- 现 1 worker：django-11734（etime ~110s，`db/sessions.db-wal` mtime 01:23:14 仍在写、bun 8.5% CPU 活跃未卡死，<1800s 超时）。其余臂 worker 已退（DONE）。无 429 / 无 infra。并发仍 1（django 全共用单一 `django_django` workdir 串行）。
- **剩余精确清单（仅 arm1=2，全 django）**：11734（运行中）/11740（`comm -23` arm0-vs-arm1 差集反查确认）。
- **ETA**：11734 已 ~2min 活跃中。2 条串行，点估计 ≈01:35 Dec 11（乐观 01:30 / 悲观 03:30：若 11734/11740 触 1800s）。较 01:18 缩短（11728 慢题已收口）。
- **证据 B1/B2 本轮实扫（01:24，精确 JSON 解析 `toolName`/`decision`/`allowed`）**：
  - **B1**：arm4-7 audit 各 100、`plugin.ready` 各 100、`run_commands`=0、`run_approved_command` deny=78/112/80/109（>0 引擎 enforcing）allow=92/113/95/134。绿。
  - **B2**：arm8 audit=0（`grep -l ablate_8_doubao10x100 /tmp/{zhulong,cline}_policy_*/policy_audit.ndjson`=0）。绿。
  - **B3/B5** 原样绿（源码 index.ts:112/1414 硬编码 deny run_commands；arm8 66前+34后均 0 audit）；**B6** 追溯式（ids_sha256=a88158d2）；**B4** case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（01:24 更新 ETA + reverified_at）。
- **Next**：继续监测 → 收口（~01:35）→ B4 负例 → eval → report → VERIFIED → commit+push。

## wake1234 01:18 · 只读监测 predict 997/1000（01:06→01:18 arm1 97 无新增，11728 慢题 ~14min 活跃）+ 重扫 B1/B2

- 只读监测，不打断 predict。T 实测 01:18:30：arm0/2-9=100 DONE arm1=97 ⇒ 997/1000，3 剩（全 arm1，全 django）。01:06→01:18 arm1 97→97（+0/12min，11728 慢题持续活跃）。
- 现 1 worker：django-11728（etime 00:13:53，`db/sessions.db-wal` mtime 01:18 仍在写、最新 agent turn 01:18 活跃，bun 2.7% CPU 未卡死，<1800s 超时，预计 ~01:34 触超时）。其余臂 worker 已退（DONE）。无 429 / 无 infra。并发仍 1（django 全共用单一 `django_django` workdir 串行）。
- **剩余精确清单（仅 arm1=3，全 django）**：11728（运行中）/11734/11740（`comm -23` arm0-vs-arm1 差集反查确认）。
- **ETA**：11728 已 ~14min 活跃中（db-wal 仍在写，预计 ~01:34 触 1800s 超时）。3 条串行，点估计 ≈01:32 Dec 11（乐观 01:24：11728 收口 + 2 条 ~1-2min / 悲观 03:30：多触 1800s）。较 01:07 推迟（11728 慢题未收口）。
- **证据 B1/B2 本轮重扫（01:18，精确 JSON 解析 `toolName`/`decision`/`allowed`）**：
  - **B1**：arm4-7 audit 各 100、`plugin.ready` 各 100、`run_commands`=0、`run_approved_command` deny=78/112/80/109（>0 引擎 enforcing）allow=92/113/95/134。与 01:06 完全一致。绿。
  - **B2**：arm8 audit=0（`grep -l ablate_8_doubao10x100 /tmp/{zhulong,cline}_policy_*/policy_audit.ndjson`=0）。绿。
  - **B3/B5** 原样绿（源码 index.ts:112/1414 硬编码 deny run_commands；arm8 66前+34后均 0 audit）；**B6** 追溯式（ids_sha256=a88158d2）；**B4** case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（01:18 更新 ETA + reverified_at）。
- **Next**：继续监测 → 收口（~01:32）→ B4 负例 → eval → report → VERIFIED → commit+push。

## wake1233 01:07 · 只读监测 predict 997/1000（01:00→01:06 arm1 94→97 +3）+ 实扫 B1/B2/B3/B5

- 只读监测，不打断 predict。T 实测 01:06:45：arm0=100 DONE arm1=97 arm2-9=100 DONE ⇒ 997/1000，3 剩（全 arm1，全 django）。01:00→01:06 arm1 94→97（+3/6min，含 11551 慢题收口）。
- 现 1 worker：django-11728（etime 00:27，bun 活跃）。其余臂 worker 已退（DONE）。无 429 / 无 infra。并发仍 1（django 全共用单一 `django_django` workdir 串行）。
- **剩余精确清单（仅 arm1=3，全 django）**：11728（运行中）/11734/11740（`comm -23` arm0-vs-arm1 差集反查确认）。
- **ETA**：近期 django ~1-2min/条（11551 慢题已收口）。3 条串行，点估计 ≈01:12 Dec 11（乐观 01:09 / 悲观 03:30：若某条触 1800s）。较 01:00 显著缩短。
- **证据 B1/B2/B3/B5 本轮实扫（01:06，精确 JSON 解析 `action`/`toolName`/`decision`）**：
  - **B1**：arm4-7 audit 各 100、`plugin.ready` 各 100、`run_commands`=0、`run_approved_command` deny=78/112/80/109（>0 引擎 enforcing）allow=92/113/95/134。绿。
  - **B2**：arm8 audit=0。绿。
  - **B3**：源码实扫确认 `sdk/examples/plugins/agent-policy-engine/index.ts:112`（`RAW_SHELL_TOOLS = Set(["bash","execute_command","run_commands"])`）+ `:1414-1418`（`RAW_SHELL_TOOLS.has(toolName)` → `allowed:false`，hardcoded deny）。绿。
  - **B5**：`8ed4fee064`（19:09:41）arm8 显式 None pop；arm8 66 前+34 后均 0 audit（见 B2）。绿。
  - **B6** 追溯式（ids_sha256=a88158d2）；**B4** case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（01:07 更新 ETA + reverified_at）。
- **Next**：继续监测 → 收口（~01:12）→ B4 负例 → eval → report → VERIFIED → commit+push。

## wake1232 01:00 · 只读监测 predict 994/1000（00:54→01:00 arm1=94 无新增）+ 实扫 B1/B2

- 只读监测，不打断 predict。T 实测 01:00:05：arm0=100 DONE arm1=94 arm2-9=100 DONE ⇒ 994/1000，6 剩（全 arm1，全 django）。与 00:54 一致（~6min 0 新增）。
- 现 1 worker：django-11551（etime 28:01，`db/sessions.db-wal` mtime 00:58:58 仍在写、bun 2.3% CPU 未卡死，<1800s 超时，预计 ~01:02 触超时）。其余臂 worker 已退（DONE）。无 429 / 无 infra。并发仍 1（django 全共用单一 `django_django` workdir 串行）。
- **剩余精确清单（仅 arm1=6，全 django）**：11551（运行中）/11555/11603/11728/11734/11740（`comm -23` arm0-vs-arm1 差集反查确认）。
- **ETA**：11551 已 28min 活跃中（db-wal 仍在写，预计 ~01:02 触 1800s 超时）。6 条串行，点估计 ≈01:15 Dec 11（乐观 01:05：11551 触超时 + 5 条 ~2-3min / 悲观 03:30：多触 1800s）。较 00:54 基本不变。
- **证据 B1/B2 本轮实扫（01:00，精确 JSON 解析 `action`/`toolName`/`decision`）**：
  - **B1**：arm4-7 audit 各 100、`plugin.ready` 各 100、`run_commands`=0、`run_approved_command` deny=78/112/80/109（>0 引擎 enforcing）allow=92/113/95/134。绿。
  - **B2**：arm8 audit=0（`grep -l ablate_8_doubao10x100 /tmp/{zhulong,cline}_policy_*/policy_audit.ndjson`=0）。绿。
  - **B3/B5** 原样绿（源码 index.ts:112/1414 硬编码 deny run_commands；arm8 66前+34后均 0 audit）；**B6** 追溯式（ids_sha256=a88158d2）；**B4** case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（01:00 更新 ETA）。
- **Next**：继续监测 → 收口（~01:15）→ B4 负例 → eval → report → VERIFIED → commit+push。

## wake1231 00:54 · 只读监测 predict 994/1000（00:32→00:54 仅 11551 一条慢题未收口）+ 实扫 B1/B2

- 只读监测，不打断 predict。T 实测 00:54:01：arm0/2-9=100 DONE arm1=94（每臂含 1 个 `predictions_*.json` 汇总，故 `ls=101`），6 剩（全 arm1，全 django）。与 00:49 一致（00:32→00:54 仅 django-11551 一条慢题持续运行，其余 5 条在 11551 之后排队）。
- 现 1 worker：django-11551（etime ~22.5min，`db/sessions.db-wal` mtime 00:54:23 仍在写、bun 2.4% CPU 未卡死，<1800s 超时，预计 ~01:02 触超时）。其余臂 worker 已退（DONE）。无 429 / 无 infra。并发仍 1（django 全共用单一 `django_django` workdir 串行）。
- **剩余精确清单（仅 arm1=6，全 django）**：11551（运行中）/11555/11603/11728/11734/11740（`comm -23` arm0-vs-arm1 差集反查确认）。
- **ETA**：11551 已 ~22.5min 活跃中（db-wal 仍在写）。6 条串行，点估计 ≈01:10 Dec 11（乐观 01:00：11551 触超时 + 5 条 ~1-2min / 悲观 03:30：多触 1800s）。较 00:49 基本不变。
- **证据 B1/B2 本轮实扫（00:54）**：B1 arm4-7 audit 各 100（`grep -l ablate_{4,5,6,7}_doubao10x100 /tmp/zhulong_policy_*/policy_audit.ndjson | wc -l`=100/100/100/100）；B2 arm8 audit=0（`grep -l ablate_8_doubao10x100 /tmp/{zhulong,cline}_policy_*/policy_audit.ndjson`=0）。绿。B3（源码 index.ts:112/1414 硬编码 deny run_commands）/B5（arm8 66前+34后均 0 audit）原样绿；B6 追溯式（ids_sha256=a88158d2）；B4 case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（00:54 更新 ETA）。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1230 00:49 · 只读监测 predict 994/1000（00:32→00:49 无新增）+ 复扫 B2

- 只读监测，不打断 predict。T 实测 00:49:04：arm0=100 DONE arm1=94 arm2-9=100 DONE ⇒ 994/1000，6 剩（全 arm1，全 django）。与 00:32/00:37/00:42 一致（~17min 0 新增）。
- 现 1 worker：django-11551（etime ~17.7min，sessions.db-wal 00:49:24 仍在写、bun 2.5% CPU 未卡死，<1800s 超时，预计 ~01:02 触超时）。其余臂 worker 已退（DONE）。无 429 / 无 infra。并发仍 1（django 全共用单一 `django_django` workdir 串行）。
- **剩余精确清单（仅 arm1=6，全 django）**：11551（运行中）/11555/11603/11728/11734/11740（`comm -23` arm0-vs-arm1 差集反查确认）。
- **ETA**：11551 已 ~17.7min 活跃中（sessions.db-wal 仍在写）。6 条串行，点估计 ≈01:30 Dec 11（乐观 01:05：11551 触超时 + 5 条 ~2min / 悲观 03:30：多触 1800s）。较 00:42 推迟（11551 慢题未超时、仍在活跃）。
- **证据 B1-B6 原样绿**：B1 arm4-7 audit 各 100/plugin.ready 各 100/run_commands=0/run_approved_command deny>0；B2 arm8 audit=0；B3 源码 index.ts:112/1414 硬编码 deny；B5 arm8 66前+34后 均 0 audit；B6 追溯式（ids_sha256=a88158d2）；B4 case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（00:45 已更新）。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1229 00:42 · 只读监测 predict 994/1000（00:37→00:42 无新增）

- 只读监测，不打断 predict。T 实测 00:42:38：arm0=100 DONE arm1=94 arm2-9=100 DONE ⇒ 994/1000，6 剩（全 arm1，全 django）。与 00:37 一致（~5min 0 新增）。
- 现 1 worker：django-11551（etime ~9.6min，sessions.db-wal 00:42:29 仍在写、最新 agent turn 00:42:29 活跃，bun 2.8% CPU 未卡死）。其余臂 worker 已退（DONE）。无 429 / 无 infra。并发仍 1（django 全共用单一 `django_django` workdir 串行）。
- **剩余精确清单（仅 arm1=6，全 django）**：11551（运行中）/11555/11603/11728/11734/11740（`comm -13` arm0-vs-arm1 差集反查确认）。
- **ETA**：11551 已 ~9.6min 活跃中（sessions.db-wal 仍在写）。6 条串行，点估计 ≈00:50 Dec 11（乐观 00:45：全 ~2-3min / 悲观 01:30：2-3 条触 1800s）。较 00:37 不变。
- **证据 B1-B6 原样绿**：B1 arm4-7 audit 各 100/plugin.ready 各 100/run_commands=0/run_approved_command deny>0；B2 arm8 audit=0；B3 源码 index.ts:112/1414 硬编码 deny；B5 arm8 66前+34后 均 0 audit；B6 追溯式（ids_sha256=a88158d2）；B4 case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（00:42 更新 ETA）。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1228 00:37 · 只读监测 predict 994/1000（00:32→00:37 无新增）+ 复扫 B2

- 只读监测，不打断 predict。T 实测 00:37:00：arm0=100 DONE arm1=94 arm2-9=100 DONE ⇒ 994/1000，6 剩（全 arm1，全 django）。与 00:32 一致（~5min 0 新增）。
- 现 1 worker：django-11551（etime ~5min，sessions.db-wal 00:37:09 仍在写、多 agent turn 活跃，bun 3.5% CPU 未卡死）。其余臂 worker 已退（DONE）。无 429 / 无 infra。并发仍 1（django 全共用单一 `django_django` workdir ⇒ 同 repo 串行）。
- **剩余精确清单（仅 arm1=6，全 django）**：11551（运行中）/11555/11603/11728/11734/11740。
- **ETA**：近期 django 墙高度不均（11477 曾 ~28min 近超时；11490/11532 ~2min）。11551 已 5min 活跃中。6 条串行，点估计 ≈00:50 Dec 11（乐观 00:45：全 ~2-3min / 悲观 01:30：2-3 条触 1800s）。
- **证据复扫**：B2 `grep -l ablate_8_doubao10x100 /tmp/{zhulong,cline}_policy_*/policy_audit.ndjson`=0 GREEN。B1/B3/B5 原样绿（arm4-7 audit=400/400 已稳；源码 index.ts:112/1414 硬编码 deny run_commands；arm8 66前+34后 均 0 audit）。B6 追溯式（ids_sha256=a88158d2）。B4 case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（00:37 更新 ETA）。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1227 00:32 · 只读监测 predict 994/1000（+3/6min）+ 复扫 B1/B2

- 只读监测，不打断 predict。T 实测 00:32:18：arm0=100 DONE arm1=94 arm2-9=100 DONE ⇒ 994/1000，6 剩（全 arm1，全 django）。较 00:26 的 91 增 +3（django-11477@00:28:30、11490@00:30:33、11532@00:31:58 收口）。
- 现 1 worker：django-11551（etime ~15s，bun 子进程 39% CPU 活跃未卡死）。其余臂 worker 已退（DONE）。无 429 / 无 infra。并发仍 1（django 全共用单一 `django_django` workdir ⇒ 同 repo 串行）。
- **剩余精确清单（仅 arm1=6，全 django）**：11551（运行中）/11555/11603/11728/11734/11740（`comm -23` arm0-vs-arm1 差集反查确认）。
- **ETA**：近期 django 墙 57s~751s（11477/11490/11532 各 ~1-2min 收口）。6 django 串行 ~2min/条 ≈12min。点估计 ≈00:45 Dec 11（乐观 00:40：全 ~1-2min/条 / 悲观 01:15：2-3 条触 1800s）。
- **证据 B1-B6 复扫（本轮 00:32，精确 JSON 解析 `action`/`toolName`/`decision`）**：
  - **B1（全量 400 audit 文件）**：arm4-7 audit 各 100、`plugin.ready` 各 100（总 400 = case 数）、`run_commands`=0、`run_approved_command` deny=78/112/80/109（>0，引擎 enforcing）allow=92/113/95/134。绿。
  - **B2**：arm8 audit=0（`grep -l ablate_8_doubao10x100 /tmp/{zhulong,cline}_policy_*/policy_audit.ndjson`=0）。绿。
  - **B3/B5**：原样绿（源码 index.ts:112/1414 硬编码 deny run_commands；arm8 66前+34后 均 0 audit）。**B6** 追溯式（ids_sha256=a88158d2）。**B4** case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（00:32 更新 ETA）。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1226 00:26 · 只读监测 predict 991/1000（~23min 0 新增）+ 复扫 B1/B2

- 只读监测，不打断 predict。T 实测 00:26:28：arm0=100 DONE arm1=91 arm2-9=100 DONE ⇒ 991/1000，9 剩（全 arm1，全 django）。与 00:02 一致（~23min 0 新增）。
- 现 1 worker：django-11477（etime ~1679s/28min，bun 子进程 2.5% CPU 未卡死，<1800s 超时，预计 ~00:28 触超时）。其余臂 worker 已退（DONE）。无 429 / 无 infra。并发仍 1（django 全共用单一 `django_django` workdir ⇒ 同 repo 串行）。
- **ETA**：django-11477 于 ~00:28 触 1800s 超时后，剩 8 django（11490/11532/11551/11555/11603/11728/11734/11740）串行 ~3min/条 ≈24min。predict 点估计 ≈00:52 Dec 11（乐观 00:45：全 ~2min/条 / 悲观 01:30：部分触 1800s）。
- **证据 B1-B6 复扫（本轮 00:26，精确 JSON 解析 `action`/`toolName`/`decision` 字段）**：
  - **B1（全量 400 audit 文件）**：arm4-7 audit 文件各 100、`plugin.ready` 各 100（总 400 = case 数）、`run_commands`=0、`run_approved_command` deny=379（>0，引擎 enforcing）allow=434。绿。
  - **B2**：arm8 audit=0（`grep -l ablate_8_doubao10x100 /tmp/zhulong_policy_*/policy_audit.ndjson /tmp/cline_policy_*/policy_audit.ndjson`=0）。绿。
  - **B3/B5**：原样绿（源码 index.ts:112/1414 硬编码 deny run_commands；arm8 66前+34后 均 0 audit）。**B6** 追溯式（ids_sha256=a88158d2）。**B4** case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（00:26 更新 ETA）。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1225 00:23 · 只读监测 predict 991/1000（~21min 0 新增）+ 复扫 B1/B2

- 只读监测，不打断 predict。T 实测 00:22:00：arm0=100 DONE arm1=91 arm2-9=100 DONE ⇒ 991/1000，9 剩（全 arm1，全 django）。与 00:02 一致（~21min 0 新增）。
- 现 1 worker：django-11477（etime ~1410s/23.5min，bun 子进程 2.5% CPU 未卡死，<1800s 超时，预计 ~00:28 触超时）。其余臂 worker 已退（DONE）。无 429 / 无 infra。并发仍 1（django 全共用单一 `django_django` workdir ⇒ 同 repo 串行）。
- **ETA**：自 00:02 后 ~21min 零新增（单一慢题占满 1 worker）。点估计 ≈01:50 Dec 11（乐观 00:55：11477 ~00:28 触超时 + 8 django ~3min/条串行 / 悲观 04:30：全触 1800s）。
- **证据 B1-B6 复扫（本轮 00:22）**：
  - **B1**：arm4-7 audit 各 100 绿；`plugin.ready` 总 424；`run_commands`=0；`run_approved_command` deny 总 430（>0，引擎 enforcing）。绿。
  - **B2**：arm8 audit=0（`grep -l ablate_8_doubao10x100 /tmp/{zhulong,cline}_policy_*/policy_audit.ndjson`=0）。绿。
  - **B3/B5**：原样绿；**B6** 追溯式（ids_sha256=a88158d2）；**B4** case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（00:23 更新 ETA + B1 全量精确数）。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1224 00:14 · 只读监测 predict 991/1000（12min 0 新增）+ 全量复扫 B1/B2

- 只读监测，不打断 predict。T 实测 00:14:27：arm0=100 DONE arm1=91 arm2-9=100 DONE ⇒ 991/1000，9 剩（全 arm1，全 django）。与 00:04 完全一致（12min 0 新增）。
- 现 1 worker：django-11477（etime ~16min，bun 子进程 2.4% CPU 未卡死，<1800s 超时，预计 ~00:28 触超时）。其余臂 worker 已退（DONE）。无 429 / 无 infra。
- 剩余精确清单（仅 arm1=9，全 django）：11477（运行中）/11490/11532/11551/11555/11603/11728/11734/11740（`comm -23` 反查 arm0-vs-arm1 差集确认）。
- **ETA（两时点实测）**：T0=00:04:46(arm1=91) → T1=00:14:27(arm1=91)，+0/~10min（1 worker 占 django-11477 慢题 heading 1800s）。点估计 ≈01:50 Dec 11（11477 ~00:28 触超时 + 8 django 串行，乐观 00:55：全 ~3min/条 / 悲观 04:30：全触 1800s）。较上轮 00:55 显著推迟（django 尾串行 + 慢题超时）。
- **证据 B1-B6 全量复扫（本轮 00:14）**：
  - **B1（全量 400 个 audit 文件精确统计）**：arm4-7 audit 文件各 100、`plugin.ready` 各 100（每 case 均加载 policy 引擎）、`run_commands` attempt=0、`run_approved_command` deny=78/112/80/109（>0，引擎在 enforcing）allow=92/113/95/134。绿。
  - **B2**：arm8 audit=0（`grep -l ablate_8_doubao10x100 /tmp/zhulong_policy_*/policy_audit.ndjson /tmp/cline_policy_*/policy_audit.ndjson`=0）。绿。
  - **B3/B5**：原样绿（源码 index.ts:112/1414 硬编码 deny run_commands；arm8 66前+34后 均 0 audit）。B6 追溯式（ids_sha256=a88158d2）。
  - **B4**：case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（00:14 更新 ETA + B1 全量精确数）。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

> 📦 wake1223 ~ wake1216 心跳原文（只读监测 predict 982→994/1000）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1216~1223」节

> 📦 wake1215 ~ wake1199 心跳原文（周会事故 RCA/防再犯机制/报 ETA+证据/只读监测）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-10 wake1199~1215」节


> 📦 wake~1197 ~ wake1156 心跳原文 → daily-memories-harness/2026-12-10.md（含 canary PASS、race condition fix fad02ca4bf、429 恢复、project key 昼夜切换、Qiming 200 batch 等历史细节）

> 📦 wake1144~wake1068 心跳原文 → daily-memories-harness/

### 每轮唤醒必检

1. **5min 滑动窗口**：各臂 gw_proxy usage log（ts_epoch）成功请求数 → 0=卡死
2. **token 预算**：personal key 5h rolling < 80%；project key 5h rolling < 80%
3. **≥4 臂同时 5min=0** → 立即降并发
4. **项目级 key 429** → 立即 `bash night_mode_switch.sh stop` 回退 personal 1 臂
5. **ETA = 剩余 / 最近 10min 实际吞吐**；吞吐=0 → ETA=∞
6. **18:30**：nightmode 自动启动；**09:30**：nightmode 自动停止
7. **retry 规则**：只有 infra 失败（429/timeout/git-checkout）才 retry；空 patch + rc=0 = 能力问题，不许 retry
8. **arm 完成后立即启动下一个 pending 臂**（按 pending 数最少优先）

### 9×100 run2 结果（金标100 × 9臂，全部 n=100，含 token 采集）

| arm | 配置 | Pass@1 | run1 | Δ | 非空patch | Total Tok | tok/解题 | API calls | Token覆盖 |
|:--|:--|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| 8 | cline-patched/none/basic/medium | **55%** | 58% | -3pp | 85 | 218.5M | 4.0M | 4,654 | 91/100 |
| 6 | zhulong/policy/agentic/low | **51%** | 52% | -1pp | 83 | 197.3M | 3.9M | 8,004 | 77/100 |
| 5 | zhulong/policy/basic/medium | 41% | 51% | -10pp | 62 | 264.0M | 6.4M | 13,823 | 61/100 |
| 7 | zhulong/policy/agentic/medium | 41% | 50% | -9pp | 65 | 217.3M | 5.3M | 10,462 | 58/100 |
| 0 | zhulong/none/basic/low | 39% | 52% | -13pp | 63 | 167.4M | 4.3M | 7,817 | 38/100 |
| 4 | zhulong/policy/basic/low | 39% | 60% | -21pp | 65 | 173.7M | 4.5M | 6,890 | 46/100 |
| 1 | zhulong/none/basic/medium | 38% | 46% | -8pp | 61 | 147.7M | 3.9M | 7,467 | 52/100 |
| 2 | zhulong/none/agentic/low | 38% | 46% | -8pp | 64 | 181.4M | 4.8M | 7,580 | 53/100 |
| 3 | zhulong/none/agentic/medium | 36% | 48% | -12pp | 65 | 183.5M | 5.1M | 9,286 | 49/100 |

- **报告**：`reports/report_harness_9way_ablation_100_run2_zh.html`（14020B）· 生成器 `run/harness/gen_report_9way_ablation_run2.py`
- **sha256(ablation_set_100)** = a88158d2…09c01ec

> 📦 wake805 + 9×100 run1 结果 + 用户询问(分母/429) + 17-duplicate-runner cleanup + 旧心跳 + 旧用户令(11-25~11-29) + 关键路径速查 → daily-memories-harness/2026-12-08.md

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
