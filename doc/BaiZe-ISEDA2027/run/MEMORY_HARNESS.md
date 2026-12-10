# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- HEALTH: 2026-12-11 02:09: eval_doubao_10x100.sh 运行中 arm0 DONE(55) arm1 DONE(63) arm2 DONE(52) arm3 进行中(02:04:25起,~5min,run_evaluation活跃)。实测速率~10min/臂。剩7臂(arm3-9) ⇒ eval 收口点估~03:15(乐观02:45/悲观04:30) + report ~03:20。gate=VERIFIED。WAITING:1=eval running(30min轮询)。下一步:eval收口→gen_report_10way自动生成→检查→commit。 -->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1,缺 CLINE_REQUIRED_PLUGINS)、arm8 误带 policy(轴2)。run3/run1/run2 的 policy 结论全部作废，已加 INVALID 水印。以 10×100 修复后重跑为准。RCA: reports/report_harness_policy_config_rca_zh.html（已 VERIFIED） -->
```
PHASE:        Phase 4 · eval_doubao_10x100.sh running (arm0/1/2 DONE, arm3进行中) + policy修复 VERIFIED
已完成:       Step1 kill · Step2 policy fix · Step3 predict 1000/1000 · RCA v1/v2/v3(VERIFIED) · 防再犯①-⑤ · B1-B6全绿(落盘policy_evidence_10x100.json gate=VERIFIED) · B4 case级负例(policy_negative_test.py+ABORT)
当前动作:     wake1240 02:09: 只读监测 eval。arm0 DONE(55) arm1 DONE(63) arm2 DONE(52) arm3 进行中(02:04:25起,~5min,run_evaluation活跃)。速率~10min/臂。gate=VERIFIED。predict 已 1000/1000 收口，无需再报 predict ETA。
下一步:       等 eval 7 臂收口 → gen_report_10way_doubao_pro_100.py 自动生成 → 检查报告 → commit+push
阻塞:         无（eval 后台运行，剩~70min）
ERROR_COUNT:  0
```

## wake1240 02:09 · 只读监测 eval（arm0/1/2 DONE, arm3 进行中 ~5min）

- 只读监测，不打断 eval。T 实测 02:09:18：arm0 DONE resolved=55（01:44:57）、arm1 DONE resolved=63（01:54:45）、arm2 DONE resolved=52（02:04:24）、arm3 进行中（02:04:25 起，`swebench.harness.run_evaluation` 子进程 pid 1776505 活跃，`ablate_3_doubao10x100`，~5min）。
- eval 正常无异常：无 429、无 infra、无 OOM（run_evaluation RSS~250MB）。速率 ~10min/臂不变。
- **eval ETA**：剩 7 臂（arm3-9，含 arm9 qiming）⇒ 收口点估 **~03:15 Dec 11**（乐观 02:45 / 悲观 04:30）。report +3-5min ⇒ 整体 **~03:20**。
- **ops**：inbox/outbox 最新 RUN_ID 362（Dec 10 21:53 吞吐测，predict 已收口，无新令）。git ahead/behind=0/0。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

## wake1239 02:06 · 只读监测 eval（arm0/1/2 DONE, arm3 进行中）+ 报 eval ETA + 实扫 B1/B2

- 只读监测，不打断 eval。T 实测 02:05:55：arm0 DONE resolved=55（01:44:57）、arm1 DONE resolved=63（01:54:45）、arm2 DONE resolved=52（02:04:24）、arm3 进行中（02:04:25 起，`run_evaluation` 子进程活跃，`ablate_3_doubao10x100`）。
- **两时点计数（近 30min）**：T0=01:54:54（arm0/1 done，arm2 刚起）→ T1=02:04:24（arm2 DONE）。命令 `grep -E 'arm[0-9].*(resolved|starting eval)' harness/logs_doubao_pro/eval_doubao_10x100.log`。arm2 wall=9.6min，与 arm0 11.3min / arm1 9.8min 一致 ⇒ 平均 ~10min/臂。
- **eval ETA（点估计）**：剩 7 臂（arm3-9，含 arm9 qiming）⇒ 收口点估 **~03:15 Dec 11**（乐观 02:45 若各臂 ~7min / 悲观 04:30 若触 1800s 超时）。report（`gen_report_10way_doubao_pro_100.py`，eval 收口后自动）+3-5min ⇒ 整体 **~03:20**。
- **证据 B1/B2 本轮实扫（02:06）**：
  - **B1 GREEN**：arm4-7 audit 文件各 100（`grep -l ablate_{4,5,6,7}_doubao10x100 /tmp/zhulong_policy_*/policy_audit.ndjson | wc -l`=100/100/100/100）。
  - **B2 GREEN**：arm8 audit=0（`grep -l ablate_8_doubao10x100 /tmp/{zhulong,cline}_policy_*/policy_audit.ndjson | wc -l`=0）。
  - B3-B6 原样绿（见 policy_evidence_10x100.json gate=VERIFIED）。用户令 A（ETA）predict 已 1000/1000 收口无需再报；本轮报 eval ETA 如上。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

## wake1238 02:02 · 只读监测 eval（arm2 进行中 ~6.5min）+ 报 ETA 证据（B1/B2 实扫）

- 只读监测，不打断 eval。T 实测 02:01:15：arm0 DONE resolved=55（01:44:57）、arm1 DONE resolved=63（01:54:46）、arm2 进行中（01:54:46 起，~6.5min，`swebench.harness.run_evaluation` 子进程 etime=06:29 活跃）。
- **两时点计数（近 30min）**：T0=01:54:54（arm0+arm1 done，arm2 刚起）→ T1=02:01:15（仍 arm0+arm1 done，arm2 未收口）。命令 `grep -E 'arm[0-9].*(resolved|starting eval)' harness/logs_doubao_pro/eval_doubao_10x100.log`。6.5min 无新臂收口 ⇒ 与 ~10min/臂 实测速率一致。
- **eval ETA（点估计）**：剩 8 臂（arm2-9，含 arm9 qiming）⇒ 收口点估 **~03:15 Dec 11**（乐观 02:45 若各臂 ~7min / 悲观 04:30 若触 1800s 超时）。report（`gen_report_10way_doubao_pro_100.py`，eval 收口后自动）+3-5min ⇒ 整体 **~03:20**。
- **证据 B1/B2 本轮实扫（02:01，`action="plugin.ready"` / `toolName` / `decision` 精确聚合）**：
  - **B1 GREEN**：arm4-7 audit 各 100 文件、`plugin.ready` 各 100、`run_commands` attempt=0、`run_approved_command` deny=78/112/80/109（>0 引擎 enforcing）allow=92/113/95/134。
  - **B2 GREEN**：arm8 audit=0（`grep -l ablate_8_doubao10x100 /tmp/{zhulong,cline}_policy_*/policy_audit.ndjson | wc -l` = 0）。
  - **B3/B4/B5 GREEN / B6 trace-style**：B3 源码 index.ts:112 RAW_SHELL_TOOLS 硬编码 deny run_commands + constants.ts:15 run_commands 一等 tool；B4 case 负例 ABORT 原文已落盘；B5 arm8 66前+34后均 0 audit；B6 config hash manifest 22:12 事后补写（确定性可复算，eval 启动时已校验 ids_sha=a88158d2）。gate=VERIFIED（见 policy_evidence_10x100.json）。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

## wake1237 01:55 · 只读监测 eval（arm0/1 DONE, arm2 进行中）+ 报 eval ETA

- 只读监测，不打断 eval。T 实测 01:54:54：arm0 DONE resolved=55（01:44:57 完成）、arm1 DONE resolved=63（01:54:46 完成）、arm2 进行中（01:54:46 起）。
- 实测每臂 eval wall：arm0 = 01:33:40→01:44:57 ≈ 11.3min；arm1 = 01:44:57→01:54:46 ≈ 9.8min ⇒ 平均 ~10min/臂。
- **eval ETA**：剩 8 臂（arm2-9，含 arm9 qiming），点估计 ≈ **03:15 Dec 11**（乐观 02:45 若各臂 ~7min / 悲观 04:30 若遇 1800s 超时慢题）。report 生成 ≈ +3-5min ⇒ 整体 ~03:20。
- **用户令 A（ETA）**：predict 已 1000/1000 收口（01:33），无需再报 predict ETA；本轮报 eval+report ETA（如上）。B1-B6 证据不变（gate=VERIFIED，见 policy_evidence_10x100.json）。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

## wake1236 01:44 · predict 1000/1000 收口 + B4 case 级负例完成 + gate VERIFIED + eval 启动

- **predict 收口**：T 实测 01:33，10 臂全部 100/100 instance predictions（各臂 100 实例 + 1 个 `predictions_<harness>.json` summary = 101 文件）。总 1000/1000。所有 predict worker 已退（仅剩 hub daemon）。无 429 / 无 infra。
- **preflight bug 修复**：`launch_doubao_10x100.sh` + `eval_doubao_10x100.sh` 的 preflight `case_count` 原来 `ls *.json | wc -l` 把 summary 文件算进（101），导致 `plugin.ready=100 < case_count=101` 误 ABORT。改为 `ls *__*__*.json`（只数实例文件）后 preflight ALL PASS。commit 待本轮推送。
- **B4 case 级负例完成（最高优先闭合项）**：`run/harness/policy_negative_test.py` monkeypatch `run_single._run` 剥离 `CLINE_REQUIRED_PLUGINS`/`CLINE_AGENT_POLICY_PATH`，调用真实 `run_single.run_zhulong_policy`。实例 `sympy__sympy-11618`，rc=0、wall=63.7s、4 iterations、模型真实回复，但 `audit_files_created=0`（policy 目录只有 agent-policy.json 模板、无 policy_audit.ndjson）⇒ plugin 未加载 ⇒ policy 未 enforcement。preflight 负例 ABORT 原文（EXIT=1）：`bash preflight_policy_check.sh 4 zhulong-policy "/tmp/zhulong_policy_3991716/policy_audit.ndjson" 1 ablate_4_doubao10x100` → `ABORT: ... should have policy but 0 audit files found`。落盘 `policy_negative_test_result.json`。
- **gate → VERIFIED**：B1-B6 全绿 + case 负例 ABORT + 每臂 100 ⇒ 满足用户令闸门。`policy_evidence_10x100.json` gate_status=VERIFIED（01:44）。RCA 报告 `reports/report_harness_policy_config_rca_zh.html` 顶部水印 PARTIAL→VERIFIED，新增 §4.6 case 级负例 + [E19] + §4.7 局限。
- **eval 启动**：`setsid bash -lc "exec bash eval_doubao_10x100.sh"` 后台运行（01:33 起，arm0 zhulong workers=8 进行中，config hash manifest 校验通过）。预计 10 臂 ~1-2h，收口后自动 `gen_report_10way_doubao_pro_100.py`。
- **Next**：等 eval 收口 → 报告生成 → commit+push。本轮先提交 B4/VERIFIED/preflight-fix 三个产物。
- **⚠️ provenance 污染（如实记录）**：本轮 wake1236 的 harness 文件（MEMORY_HARNESS/eval/launch/policy_evidence/policy_negative_test/report）最终被 **data 线 auto-commit `d1cd6c2f75`（R6780 heartbeat）用 `git add -A` 扫进同一提交**（该 commit 同时含 MEMORY_DATA.md）。内容已安全入 origin/main（ahead/behind=0/0），但提交信息错标为「data R6780」。与 `97860acb36` 同类 provenance 问题，不改历史，仅在此留档。后续 harness 提交继续用 `git add -- <明确路径>`。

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
