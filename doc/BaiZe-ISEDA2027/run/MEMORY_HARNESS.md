# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- HEALTH: 2026-12-11 00:37: 10×100 predict 994/1000(arm0-9=100/94/100/100/100/100/100/100/100/100). 6剩(全django,全arm1). django-11551运行中(etime~5min,sessions.db-wal仍在写,多agent turn活跃,未卡死). 00:32→00:37无新增. 并发1(django共用单一workdir串行). ⇒predict点估计≈00:50 Dec11,乐观00:45/悲观01:30. 无429/无infra. B1/B2/B3/B5原样绿+B6追溯式+B4 TODO等predict收口. gate仍PARTIAL — PILOT/CONFIG-DRIFT. 不打断predict,只读监测. -->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1,缺 CLINE_REQUIRED_PLUGINS)、arm8 误带 policy(轴2)。run3/run1/run2 的 policy 结论全部作废，已加 INVALID 水印。以 10×100 修复后重跑为准。RCA: reports/report_harness_policy_config_rca_zh.html -->
```
PHASE:        Phase 3 · 10×100 doubao-pro predict running (994/1000) + 22:0x用户令已交付 (wake1228)
已完成:       Step1 kill · Step2 policy fix · Step3 predict · RCA v1/v2 · 防再犯①-⑤ · 报ETA+证据B1-B6(落盘policy_evidence_10x100.json) · arm9崩溃修复(errors=replace)+重启
当前动作:     wake1228 00:37: 只读监测predict(994/1000,6剩全django arm1)。T实测00:37:00: arm0-9=100/94/100/100/100/100/100/100/100/100。现1 worker(django-11551,etime~5min,sessions.db-wal仍在写,多agent turn活跃,未卡死)。00:32→00:37无新增(11551慢题)。剩余6(全django):11551运行中/11555/11603/11728/11734/11740⇒ETA点估计≈00:50 Dec11,乐观00:45/悲观01:30(部分触1800s,11477曾~28min)。无429/无infra。B2复扫 grep -l ablate_8=0 GREEN,B1/B3/B5原样绿,B6追溯式,B4 TODO(等predict收口),policy_evidence_10x100.json 00:37更新ETA。
下一步:       predict收口(arm1为最后) → B4 case级负例(起1臂去CLINE_REQUIRED_PLUGINS贴ABORT) → bash eval_doubao_10x100.sh → gen_report → PARTIAL→VERIFIED → commit+push
阻塞:         无（B4 case级负例等 predict 收口；predict 不打断）
ERROR_COUNT:  0
```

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

## wake1223 00:10 · 只读监测 predict 991/1000（与 00:04 一致）+ 复扫 B1/B2

- 只读监测，不打断 predict。T 实测 00:10:00：arm0=100 DONE arm1=91 arm2-9=100 DONE ⇒ 991/1000，9 剩（全 arm1，全 django）。与 00:04 完全一致（6min 0 新增）。
- 现 1 worker：django-11477（etime ~12min，bun 子进程 2.7% CPU 未卡死，<1800s 超时）。其余臂 worker 已退（DONE）。无 429 / 无 infra。
- 剩余精确清单（仅 arm1=9，全 django）：11477（运行中）/11490/11532/11551/11555/11603/11728/11734/11740（`comm -23` 反查）。
- **ETA**：自 00:02（astropy-8872 触 1800s 收口）后 6min 无新增，django 全共用单一 workdir 串行。点估计 ≈00:55 Dec 11（乐观 00:45：9 django 串行 × ~5min / 悲观 01:30：2-3 条再触 1800s）。
- **证据 B1-B6 复扫（本轮 00:10）**：B1 arm4-7 zhulong_policy audit 各 100 绿；B2 arm8 audit=0 绿；B3/B5 原样绿；B6 追溯式；B4 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。全落盘 `policy_evidence_10x100.json`（00:10 更新 ETA）。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1222 00:04 · 只读监测 predict 991/1000 + 复扫 B1/B2

- 只读监测，不打断 predict。T 实测 00:04:46：arm0=100 DONE arm1=91 arm2-9=100 DONE ⇒ 991/1000，9 剩（全 arm1，全 django）。
- **本轮新进展**：astropy 全部清空（astropy-8872 于 00:02:26 触 1800s 收口；django-11451 于 23:58:22 触 1800s 收口）。arm1 89→91（+2）。
- **关键发现（并发 2→1 的根因，非卡死）**：django 用例全部共用单一 `django_django` workdir，`run_verified_full.py` 对同 repo 用例串行化调度；astropy 清空后已无跨 workdir 并行 ⇒ 现仅 1 worker（django-11477，etime 5.4min，bun 子进程 3.4% CPU 未卡死）。
- **剩余精确清单（仅 arm1=9，全 django）**：11477（运行中）/11490/11532/11551/11555/11603/11728/11734/11740。用 arm0(100) vs arm1(91) 差集反查确认（`comm -23`）。
- **ETA（两时点实测）**：T0=23:56(arm1=89) → T1=00:04(arm1=91)，+2/~8min（2 worker 各占慢题各触 1800s）。现 1 worker 串行 9 django（近期 django wall 57s~751s，偶 1800s）。点估计 ≈00:50 Dec 11（乐观 00:35：全 ~3min/条 / 悲观 01:30：2-3 条再触 1800s）。较上轮 00:15 显著推迟（并发 2→1 + 慢题超时）。
- **证据 B1-B6 复扫（本轮 00:04）**：
  - **B1**：arm4-7 audit 各 100（`grep -l ablate_{4,5,6,7}_doubao10x100 /tmp/zhulong_policy_*/policy_audit.ndjson | wc -l`=100/100/100/100）。绿。
  - **B2**：arm8 audit=0（`grep -l ablate_8_doubao10x100 /tmp/zhulong_policy_*/policy_audit.ndjson /tmp/cline_policy_*/policy_audit.ndjson | wc -l`=0）。绿。
  - **B3/B5**：原样绿（源码 index.ts:112/1414 硬编码 deny；arm8 66前+34后 均 0 audit）。
  - **B6**：config-hash 追溯式（ids_sha256=a88158d2）。
  - **B4**：case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（00:04 更新 ETA）。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1221 23:56 · 只读监测 predict 989/1000 + 复扫 B1/B2/B3/B5

- 只读监测，不打断 predict。T 实测 23:56:23：arm0=100 DONE arm1=89 arm2=100 DONE arm3-9=100 DONE ⇒ 989/1000，11 剩（全在 arm1）。命令 `ls swebench_verified_full/predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`（arm9 目录名 `predictions_ablate_arm9_doubao10x100`）。
- **本轮新进展**：无新增（23:32:22 后 24min 0 文件）。2 worker 仍各占同一对慢题：django-11451（run_single etime 27:15 ≈1635s）+ astropy-8872（etime 23:11 ≈1391s），均 <1800s 超时，bun 子进程 2.2%/2.3% CPU 未卡死。
- **剩余精确清单（仅 arm1=11）**：1 astropy（8872 运行中）+ 10 django（11451 运行中/11477/11490/11532/11551/11555/11603/11728/11734/11740）。用 arm0(100) vs arm1(89) 差集反查确认（comm -13）。
- **ETA（两时点实测）**：T0=23:49:31(arm1=89) → T1=23:56:23(arm1=89)，+0/~7min（2 worker 各占慢题）。django-11451 起 ~23:28 ⇒ 触 1800s 于 ~23:58；astropy-8872 起 ~23:32 ⇒ 触 1800s 于 ~00:02。点估计 ≈00:15 Dec 11（乐观 00:10：两慢题各触超时后 9 django ~3min/条/2worker ≈14min / 悲观 01:00：剩余 django 再出慢题或触超时）。较上轮不变（24min 零新增）。
- **证据 B1-B6 复扫（本轮 23:56 原样确认）**：
  - **B1**：arm4-7 zhulong_policy audit 文件各 100（`grep -l ablate_{4,5,6,7}_doubao10x100 /tmp/zhulong_policy_*/policy_audit.ndjson | wc -l`=100/100/100/100，共 400 个 audit 全部 refer doubao10x100）。每臂首个 audit：plugin.ready=1、run_commands attempt=0、run_approved_command deny>0（arm5 deny=1/allow=11、arm7 deny=1/allow=16）。绿。
  - **B2**：arm8 audit=0。`grep -l ablate_8_doubao10x100 /tmp/zhulong_policy_*/policy_audit.ndjson`=0 且 `/tmp/cline_policy_*/policy_audit.ndjson`=0。⚠️ 更正上轮表述：cline_policy 目录 mtime 实为 Dec-10 ~19:56-20:01（非 ≤12-07），但其 393 个 audit 全部 refer `ablate_8_run1`/`ablate_8_run2`（旧 9×100 run），**0 个 refer doubao10x100**。B2 判据「arm8 doubao10x100 audit=0」仍绿。
  - **B3**：源码复核绿。`agent-policy-engine/index.ts:112` `RAW_SHELL_TOOLS = new Set(["bash","execute_command","run_commands"])`；`:1414` `if (RAW_SHELL_TOOLS.has(toolName))` 硬编码 deny；`:2428` "Raw shell execution is disabled... run_approved_command for configured command profiles"。run_commands 工具名注册于 CLI `utils/helpers.ts:133`（`if (toolName === "run_commands")`）与 `acp/tool-utils.ts:16`（`run_commands: "execute"`）。
  - **B5**：arm8 前 66 + 后 34 均 0 audit（run_single.py 19:09 改动后行为一致）。绿。
  - **B6**：config-hash 追溯式（ids_sha256=a88158d2，22:12 补写 manifest）。绿（非预注册）。
  - **B4**：case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（23:56 更新 ETA）。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1220 23:49 · 只读监测 predict 989/1000 + 复扫 B1/B2/B3/B5

- 只读监测，不打断 predict。T 实测 23:49:31：arm0=100 DONE arm1=89 arm2=100 DONE arm3-9=100 DONE ⇒ 989/1000，11 剩（全在 arm1）。命令 `ls swebench_verified_full/predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`（arm9 目录名 `predictions_ablate_arm9_doubao10x100`）。
- **本轮新进展**：无新增（23:32:22 后 17min 0 文件）。2 worker 仍各占同一对慢题：django-11451（run_single etime 21:09，bun 子进程 2.2% CPU）+ astropy-8872（etime 17:05，bun 子进程 2.4% CPU），均 <1800s 超时，未卡死。
- **剩余精确清单（仅 arm1=11）**：1 astropy（8872 运行中）+ 10 django（11451 运行中/11477/11490/11532/11551/11555/11603/11728/11734/11740）。
- **ETA（两时点实测）**：T0=23:42(arm1=89) → T1=23:49:31(arm1=89)，+0/7.5min（2 worker 各占慢题）。点估计 ≈00:15 Dec 11（乐观 00:10：django-11451 ~23:58 触 1800s、astropy-8872 ~00:02 收口后 9 django ~3min/条/2worker ≈14min / 悲观 01:00：剩余 django 再出慢题或触超时）。
- **证据 B1-B6 复扫（本轮 23:49 原样确认）**：B1 arm4-7 audit 文件各 100（`grep -l ablate_{4,5,6,7}_doubao10x100 /tmp/zhulong_policy_*/policy_audit.ndjson | wc -l` = 100/100/100/100）/ plugin.ready=100 / run_commands attempt=0 / run_approved_command deny>0 绿；B2 arm8 audit=0 绿（`grep -l ablate_8_doubao10x100 /tmp/cline_policy_*/policy_audit.ndjson | wc -l`=0，cline_policy mtime 全 ≤12-07）；B3 源码 constants.ts:15 + runtime.ts:43 + definitions.ts:326 + index.ts:112(RAW_SHELL_TOOLS 含 run_commands)+index.ts:1414(硬编码 deny) 原文复核 绿；B5 arm8 66(前)+34(后) 均 0 audit 绿；B6 config-hash 追溯式(ids_sha256=a88158d2)；B4 case 负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。全落盘 `policy_evidence_10x100.json`（23:49 更新 ETA）。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1219 23:42 · 只读监测 predict 989/1000 + 复扫 B1/B2/B3/B5

- 只读监测，不打断 predict。T 实测 23:41:49：arm0=100 DONE arm1=89 arm2=100 DONE arm3-9=100 DONE ⇒ 989/1000，11 剩（全在 arm1）。命令 `ls swebench_verified_full/predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`（arm9 目录名 `predictions_ablate_arm9_doubao10x100`）。
- **本轮新进展**：无新增（23:32→23:42 约 10min 0 文件）。2 worker 各占慢题：django-11451（14.3min）+ astropy-8872（10.3min），均 <1800s 超时，bun cline 子进程 CPU 2.4%/2.8% 未卡死。
- **剩余精确清单（仅 arm1=11）**：1 astropy（8872 运行中）+ 10 django（11451 运行中/11477/11490/11532/11551/11555/11603/11728/11734/11740）。用 ablation_set_100.txt 差集反查确认。
- **活跃 worker 实测**：run_single 2 进程 = arm1×2，各带 1 bun cline 子进程。其余臂 worker 已退（DONE）。无 429 风暴、无 infra 失败。
- **ETA（两时点实测）**：T0=23:13(arm1=80) → T1=23:42(arm1=89)，+9/29min≈0.31/min（2 worker）。点估计 ≈00:10 Dec 11（乐观 23:58：django-11451 ~23:57 触 1800s、astropy-8872 ~00:01 收口后 9 django ~3min/条/2worker ≈14min / 悲观 01:00：剩余 django 再出慢题或触超时）。较上轮 00:00 略推迟（两 worker 各被慢题占用）。
- **证据 B1-B6 复扫（本轮 23:42 原样确认）**：B1 arm4-7 audit 文件各 100 / plugin.ready=100 / run_commands attempt=0 / run_approved_command deny>0 绿；B2 arm8 audit=0 绿；B3 源码 constants.ts:15(RUN_COMMANDS)+runtime.ts:43(id:"run_commands")+definitions.ts:326(name:"run_commands")+agent-policy-engine index.ts:112(RAW_SHELL_TOOLS 含 run_commands)+index.ts:1414-1418(硬编码 deny) 原文已复核 绿；B5 arm8 66(前)+34(后) 均 0 audit 绿；B6 config-hash 追溯式(22:12 补写 manifest, ids_sha256=a88158d2)；B4 case 负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。全落盘 `policy_evidence_10x100.json`（23:42 更新 ETA）。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1218 23:37 · 只读监测 predict 989/1000 + 复扫 B1/B2/B3/B5

- 只读监测，不打断 predict。T 实测 23:37:24：arm0=100 DONE arm1=89 arm2=100 DONE arm3-8=100 DONE arm9=100 DONE ⇒ 989/1000，11 剩（全在 arm1）。命令 `ls swebench_verified_full/predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`（arm9 目录名 `ablate_arm9`）。
- **本轮新进展**：arm1 85→89（+4）。astropy-7606（23:28:53）+ astropy-7671（23:30:48）+ astropy-8707（23:32:22）+ django-11433（23:28:18）收口。**astropy 全部清空，仅剩 astropy-8872 运行中**。
- **剩余精确清单（仅 arm1=11）**：1 astropy（8872 运行中）+ 10 django（11451 运行中/11477/11490/11532/11551/11555/11603/11728/11734/11740）。用 arm0(已完成100) vs arm1(89) 差集反查确认。
- **活跃 worker 实测**：run_single 2 进程 = arm1×2（django-11451 已 ~9min / astropy-8872 已 ~5min）。其余臂 worker 已退（DONE）。无 429 风暴、无 infra 失败。
- **ETA（两时点实测）**：T0=23:26:16(arm1=85) → T1=23:32:16(arm1=89)，+4 文件 ≈0.67/min（2 worker）；23:32→23:37 无新增（2 worker 各占慢题）。点估计 ≈00:00 Dec 11（乐观 23:50：astropy-8872 ~8min + 10 django ~3min/条 ≈20min / 悲观 01:00：django-11451 等多条触 1800s 超时）。
- **证据 B1-B6 复扫（本轮 23:37 原样确认）**：B1 arm4-7 audit 文件各 100 / plugin.ready=100 / run_commands attempt=0 / run_approved_command deny>0 绿；B2 arm8 audit=0 绿（424 个 /tmp/zhulong_policy_*/policy_audit.ndjson，arm4-7 各 100、arm8 0）；B3 源码 constants.ts:15(RUN_COMMANDS)+runtime.ts:43(id:"run_commands")+definitions.ts:326(name:"run_commands")+agent-policy-engine index.ts:112(RAW_SHELL_TOOLS 含 run_commands)+index.ts:1414-1418(硬编码 deny) 原文已复核 绿；B5 arm8 66(前)+34(后) 均 0 audit 绿；B6 config-hash 追溯式(22:12 补写 manifest, ids_sha256=a88158d2)；B4 case 负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1217 23:26 · 只读监测 predict 985/1000 + 复扫 B1/B2/B3/B5

- 只读监测，不打断 predict。T 实测 23:26:16：arm0=100 DONE arm1=85 arm2=100 DONE arm3-8=100 DONE arm9=100 DONE ⇒ 985/1000，15 剩（全在 arm1）。命令 `ls swebench_verified_full/predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`（arm9 目录名实为 `ablate_arm9`）。
- **本轮新进展**：arm1 82→85（+3）。django-11299（23:22）+ django-11333（23:23）+ django-11400（23:24）收口，各 ~1-5min。现 2 worker 跑 astropy-7606（~9min）/ django-11433（~1min）。
- **剩余精确清单（仅 arm1=15）**：4 astropy（7606 运行中/7671/8707/8872）+ 11 django（11433 运行中/11451/11477/11490/11532/11551/11555/11603/11728/11734/11740）。用 arm0(已完成100) vs arm1(85) 差集反查确认。
- **活跃 worker 实测**：run_single 2 进程，各带 1 个 bun cline 子进程活跃（3.0%/8.1% CPU）= arm1×2（astropy-7606 ~9min / django-11433 ~1min）。其余臂 worker 已退（DONE）。无 429 风暴、无 infra 失败。
- **ETA（两时点实测）**：T0=23:18:52(arm1=82) → T1=23:26:16(arm1=85)，+3 文件 ≈0.4/min（2 worker）。点估计 ≈00:25 Dec 11（乐观 00:00 若 astropy~8min/条×4+django~3min/条×11，2 worker ≈55min / 悲观 02:00 若剩余 3 条 astropy 7671/8707/8872 各 ~25min + 部分 django 触 1800s 超时）。
- **证据 B1-B6 复扫（本轮 23:26 原样确认）**：B1 arm4-7 audit 文件各 100 / plugin.ready=100 / run_approved_command deny>0 绿；B2 arm8 audit=0 绿（arm8 引用 ablate_8_doubao10x100 的 audit 文件 = 0）；B3 源码 constants.ts:15(RUN_COMMANDS)+runtime.ts:43(id:"run_commands")+agent-policy-engine index.ts:112(RAW_SHELL_TOOLS)+index.ts:1414-1418(硬编码 deny) 原文已复核 绿；B5 arm8 66(前)+34(后) 均 0 audit 绿；B6 config-hash 追溯式(事后补写)；B4 case 负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1216 23:18 · 只读监测 predict 982/1000 + 复扫 B1/B2/B3/B5

- 只读监测，不打断 predict。T 实测 23:18:52：arm0=100 DONE arm1=82 arm2=100 DONE arm3-8=100 DONE arm9=100 DONE ⇒ 982/1000，18 剩（全在 arm1）。命令 `ls swebench_verified_full/predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`（arm9 目录名实为 `ablate_arm9`）。
- **本轮新进展**：arm1 80→82（+2）。astropy-7166（23:16）+ astropy-7336（23:17）收口，各 ~7-8min，明显快于先前 ~25min 长题。现 2 worker 跑 astropy-7606（~1.5min）/ django-11299（~9min）。
- **剩余精确清单（仅 arm1=18）**：4 astropy（7606/7671/8707/8872）+ 14 django（11299/11333/11400/11433/11451/11477/11490/11532/11551/11555/11603/11728/11734/11740）。已用 ablation_set_100.txt 逐 id 反查确认。
- **活跃 worker 实测**：run_single 2 进程，各带 1 个 bun cline 子进程活跃（4.9%/6.5% CPU）= arm1×2（astropy-7606 ~1.5min / django-11299 ~9min）。其余臂 worker 已退（DONE）。无 429 风暴、无 infra 失败。
- **arm1 瓶颈**：18 剩（4 astropy + 14 django）。23:09 两条 28min 长题清后提速：23:09→23:18 共 4 文件（14995/11292/7166/7336）=0.44/min；23:13→23:18=+2（0.4/min）。点估计 ≈00:30 Dec 11（乐观 00:00 若 astropy 保持 ~8min/条 + django ~5min/条 / 悲观 02:00 若剩余 3 条 astropy 7671/8707/8872 各 ~25min + 部分 django 触 1800s 超时）。较上轮 01:30 显著提前。
- **证据 B1-B6 复扫（本轮 23:18 原样确认）**：B1 arm4-7 audit 文件各 100 / plugin.ready=100 / run_approved_command deny>0 绿；B2 arm8 audit=0 绿（总计 424 个 /tmp/zhulong_policy_*/policy_audit.ndjson，arm4-7 各 100、arm8 0）；B3 源码 constants.ts:15 + index.ts:112 RAW_SHELL_TOOLS + index.ts:1414 硬编码 deny 绿；B5 arm8 66(前)+34(后) 均 0 audit 绿；B6 config-hash 追溯式(事后补写)；B4 case 负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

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
