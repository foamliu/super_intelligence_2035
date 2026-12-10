# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- HEALTH: 2026-12-10 23:37: 10×100 predict 989/1000=arm0=100 DONE arm1=89 arm2=100 DONE arm3-9=100 DONE. 11剩(全arm1=1astropy 8872+10django). 本轮arm1 85→89(astropy 7606@23:28/7671@23:30/8707@23:32+django 11433@23:28收口). astropy全清仅剩8872. 现2worker跑django-11451~9min/astropy-8872~5min⇒ETA点估计≈00:00 Dec11,乐观23:50/悲观01:00. 无429风暴/无infra. 证据B1/B2/B3/B5本轮23:37复扫原样GREEN(arm4-7 audit=100/100+plugin.ready=100+run_commands attempt=0, arm8=0, B3源码constants.ts:15+runtime.ts:43+definitions.ts:326+index.ts:112/1414-1418已复核原文) + B6追溯式 + B4 TODO等predict收口, 全落盘 policy_evidence_10x100.json(23:37更新). gate仍PARTIAL — PILOT/CONFIG-DRIFT. 不打断predict,只读监测. -->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1,缺 CLINE_REQUIRED_PLUGINS)、arm8 误带 policy(轴2)。run3/run1/run2 的 policy 结论全部作废，已加 INVALID 水印。以 10×100 修复后重跑为准。RCA: reports/report_harness_policy_config_rca_zh.html -->
```
PHASE:        Phase 3 · 10×100 doubao-pro predict running (989/1000) + 22:0x用户令已交付 (wake1218)
已完成:       Step1 kill · Step2 policy fix · Step3 predict · RCA v1/v2 · 防再犯①-⑤ · 报ETA+证据B1-B6(落盘policy_evidence_10x100.json) · arm9崩溃修复(errors=replace)+重启
当前动作:     wake1218 23:37: 只读监测predict(989/1000,11剩)+复扫B1/B2/B3/B5确认GREEN。T实测23:37:24=arm0=100 DONE arm1=89 arm2=100 DONE arm3-9=100 DONE。本轮arm1 85→89(astropy 7606@23:28/7671@23:30/8707@23:32+django 11433@23:28收口)。arm1唯一瓶颈11剩(1astropy 8872运行中+10django 11451运行中/11477/11490/11532/11551/11555/11603/11728/11734/11740)现2worker跑django-11451~9min/astropy-8872~5min⇒ETA点估计≈00:00 Dec11,乐观23:50/悲观01:00。无429风暴/无infra。证据B1/B2/B3/B5本轮复扫原样GREEN(arm4-7 audit=100/100+plugin.ready=100+run_commands attempt=0, arm8=0, B3源码constants.ts:15+runtime.ts:43+definitions.ts:326+index.ts:112/1414-1418已复核原文)+B6追溯式+B4 TODO(等predict收口),policy_evidence_10x100.json 23:37已更新ETA。
下一步:       predict收口(arm1为最后) → B4 case级负例(起1臂去CLINE_REQUIRED_PLUGINS贴ABORT) → bash eval_doubao_10x100.sh → gen_report → PARTIAL→VERIFIED → commit+push
阻塞:         无（B4 case级负例等 predict 收口；predict 不打断）
ERROR_COUNT:  0
```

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

## wake1215 23:13 · 只读监测 predict 980/1000 + 复扫 B1/B2/B3/B5

- 只读监测，不打断 predict。T 实测 23:13:02：arm0=100 DONE arm1=80 arm2=100 DONE arm3-8=100 DONE arm9=100 DONE ⇒ 980/1000，20 剩（全在 arm1）。命令 `ls swebench_verified_full/predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`。
- **本轮新进展**：arm1 78→80（+2）。两条 ~28min 长题 **astropy-14995（23:09:37）+ django-11292（23:09）收口**，worker 已换新题。现 2 worker 跑 astropy-7166（~3min）/ django-11299（~3min）。
- **剩余精确清单（仅 arm1=20）**：6 astropy（7166/7336/7606/7671/8707/8872）+ 14 django（11299/11333/11400/11433/11451/11477/11490/11532/11551/11555/11603/11728/11734/11740）。已用 ablation_set_100.txt 逐 id 反查确认。
- **活跃 worker 实测**：run_single 2 进程，各带 1 个 bun cline 子进程活跃（4.3%/8.9% CPU）= arm1×2（astropy-7166 ~3min / django-11299 ~3min）。arm2/arm9 worker 已退（DONE）。无 429 风暴、无 infra 失败。
- **arm1 瓶颈**：20 剩（6 astropy 慢~25min/条 + 14 django）。近 40min 产 3 文件、近 20min 产 2 文件（两条 28min 长题已清）。点估计 ≈01:30 Dec 11（乐观 00:45 若 astropy 部分提速/部分触 1800s 超时收口 / 悲观 03:00 若 6 条 astropy 各 ~25min + 1800s 超时题）。较上轮 02:00 略提前。
- **证据 B1-B6 复扫（本轮 23:13 原样确认）**：B1 arm4-7 audit 文件各 100 / plugin.ready=100 / run_approved_command deny>0 绿；B2 arm8 audit=0 绿（总计 424 个 /tmp/zhulong_policy_*/policy_audit.ndjson，arm4-7 各 100、arm8 0）；B3 源码 constants.ts:15 + index.ts:112 RAW_SHELL_TOOLS + index.ts:1414-1418 硬编码 deny 绿；B5 arm8 66(前)+34(后) 均 0 audit 绿；B6 config-hash 追溯式(事后补写)；B4 case 负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1214 23:07 · 只读监测 predict 978/1000 + 复扫 B1/B2/B3/B5

- 只读监测，不打断 predict。T 实测 23:07:00：arm0=100 DONE arm1=78 arm2=100 DONE arm3-8=100 DONE arm9=100 DONE ⇒ 978/1000，22 剩（全在 arm1）。命令 `ls swebench_verified_full/predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`（arm9 目录名实为 `ablate_arm9`）。
- **本轮新进展**：arm2 98→100 DONE（django-11734 / django-11740 23:0x 收口，arm2 worker 已退出）。arm0/arm3-9 均已 DONE。arm1 维持 78。
- **剩余精确清单**（仅 arm1=22）：7 astropy（14995/7166/7336/7606/7671/8707/8872）+ 15 django（11292/11299/11333/11400/11433/11451/11477/11490/11532/11551/11555/11603/11728/11734/11740）。已用 ablation_set_100.txt 逐 id 反查确认。
- **活跃 worker 实测（含子进程活性确认）**：run_single 2 进程，各带 1 个 bun cline 子进程（~2% CPU）= arm1×2（astropy-14995 已 27.5min / django-11292 已 27.5min）。arm2 worker 已退、arm9 qiming 已退。无 429 风暴、无 infra 失败。
- **arm1 瓶颈**：22 剩、2 worker 各占一道 ~27.5min 长题将触 1800s 超时（近 ~28min 0 产出，最后文件 22:39 astropy-14598）。点估计 ≈02:00 Dec 11（乐观 01:00 若 2 条长题超时收口后提速 / 悲观 03:30 若 7 条 astropy 各 ~25min + 1800s 超时题）。
- **证据 B1-B6 复扫（本轮 23:07 原样确认）**：B1 arm4-7 audit 文件各 100 / plugin.ready=100 / run_approved_command deny>0 绿；B2 arm8 audit=0 绿（总计 424 个 /tmp/zhulong_policy_*/policy_audit.ndjson，arm4-7 各 100、arm8 0）；B3 源码 constants.ts:15 + index.ts:112 RAW_SHELL_TOOLS + index.ts:1414-1418 硬编码 deny 绿；B5 arm8 66(前)+34(后) 均 0 audit 绿；B6 config-hash 追溯式(事后补写)；B4 case 负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1213 23:00 · 只读监测 predict 976/1000 + 复扫 B1/B2/B3/B5

- 只读监测，不打断 predict。T 实测 23:00:06：arm0=100 DONE arm1=78 arm2=98 arm3-8=100 DONE arm9=100 DONE ⇒ 976/1000，24 剩。命令 `ls swebench_verified_full/predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`（arm9 目录名 `arm9`）。
- **本轮新进展**：arm0 98→100 DONE（django-11734 22:54:47 / django-11740 22:55:58 收口，arm0 worker 已退出）。arm1/arm2 维持。
- **剩余精确清单**：arm1=22（7 astropy：14995/7166/7336/7606/7671/8707/8872 + 15 django：11292/11299/11333/11400/11433/11451/11477/11490/11532/11551/11555/11603/11728/11734/11740）· arm2=2（django-11734 已跑 27min + django-11740）。
- **活跃 worker 实测（含子进程活性确认）**：run_single 3 进程，各带 1 个 bun cline 子进程（~2-3% CPU，data-dir 近 3min 均有 message 写入 ⇒ 未卡死）= arm1×2（astropy-14995 21min / django-11292 21min）· arm2×1（django-11734 27min）。arm0 worker 已退、arm9 qiming 已退（DONE）。无 429 风暴、无 infra 失败。
- **arm1 瓶颈**：22 剩、2 worker 各占一道 ~21min 长题未收（近 60min 仅产 5 = 0.083/min，被 2 条长题压低）。点估计 ≈02:00 Dec 11（乐观 01:00 若 astropy 提速/worker 恢复 / 悲观 03:30 若 7 条 astropy 各 ~25min + 1800s 超时题）。arm2=2 剩（1 worker 慢 django，django-11734 已 27min 将触 1800s 超时）≈00:00-00:40。
- **证据 B1-B6 复扫（本轮 23:00 原样确认）**：B1 arm4-7 audit=100/ready=100/rac deny>0 绿；B2 arm8 audit=0 绿；B3 源码 constants.ts:15 + index.ts:112 RAW_SHELL_TOOLS + index.ts:1414-1418 硬编码 deny 绿；B5 arm8 66(前)+34(后) 均 0 audit 绿；B6 config-hash 追溯式(事后补写)；B4 case 负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1212 22:55 · 只读监测 predict 974/1000 + 复扫 B1/B2/B3/B5

- 只读监测，不打断 predict。T 实测 22:55:29：arm0=98 arm1=78 arm2=98 arm3-8=100 DONE arm9=100 DONE ⇒ 974/1000，26 剩。命令 `ls swebench_verified_full/predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`（arm9 目录名 `arm9`）。
- **两时点计数（A 实测）**：22:42:07=969 → 22:55:29=974（+5，全部来自 arm0）。arm0 慢题 django-11532 于 22:48 完成后连过 5 条（22:48/22:49/22:50/22:50/22:52）。
- **剩余精确清单**：arm0=2（django-11734 在跑 22:52 起 + django-11740）· arm1=22（7 astropy：14995/7166/7336/7606/7671/8707/8872 + 15 django）· arm2=2（django-11734 已跑 20min + django-11740）。
- **活跃 worker 实测**：run_single 4 进程 = arm0×1（django-11734, 22:52 起）· arm1×2（astropy-14995 ~14min / django-11292 ~14min）· arm2×1（django-11734 ~20min）。arm9 qiming 已退出（DONE）。无 429 风暴、无 infra 失败。
- **arm1 瓶颈**：22 剩、2 worker 各占一道 ~14min 长题未收（近 30min 仅产 1 = astropy-14598 22:39）。点估计 ≈01:30 Dec 11（乐观 23:50 若 astropy 提速 / 悲观 03:30 若 7 条 astropy 各 ~25min + 1800s 超时题）。
- **证据 B1-B6 复扫（本轮 22:55 原样确认）**：B1 arm4-7 audit=100/ready=100/rac deny>0（arm4 78/112/80/109）绿；B2 arm8 audit=0 绿；B3 源码 constants.ts:15 + index.ts:112 RAW_SHELL_TOOLS + index.ts:1414-1418 硬编码 deny 绿；B5 arm8 66(前)+34(后) 均 0 audit 绿；B6 config-hash 追溯式(22:12 补写 manifest, ids_sha256=a88158d2)；B4 case 负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1211 22:45 · 只读监测 predict 969/1000 + 更新 ETA

- 只读监测，不打断 predict。T 实测 22:42:07：arm0=93 arm1=78 arm2=98 arm3-8=100 DONE arm9=100 DONE ⇒ 969/1000，31 剩。命令 `ls swebench_verified_full/predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`（arm9 目录名 `arm9`）。
- **本轮新进展**：arm2 96→98（+2）；arm1 77→78（+1，astropy-14598 于 22:39 完成、耗时 26min）。arm0/arm3-9 维持。
- **arm1 瓶颈**：22 剩 = 7 astropy（慢，~25min/条）+ 15 django。当前 2 run_single worker（astropy-14995 已 2:26 / django-11292 已 2:25）。近 30min 产 2 文件≈0.067/min ⇒ 22÷0.067≈328min（偏悲观，因 astropy-14598 长题压低窗口速率）。点估计 ≈01:30 Dec 11（乐观 23:50 若 astropy 提速 / 悲观 03:30 若 7 条 astropy 各 ~25min + 1800s 超时题）。
- **其余臂**：arm0=7 剩（1 worker，当前 django-11532 已跑 23:46 属慢题，-30min=3 ⇒ ≈00:00）；arm2=2 剩（1 worker django-11734，-30min=11 ⇒ ≈23:00）。均非瓶颈。
- **活跃 worker 实测**：run_single 共 4 进程 = arm0×1 / arm1×2 / arm2×1；arm9 qiming 已退出。无 429 风暴、无 infra 失败。
- **证据 B1-B6 复核无变化**（policy_evidence_10x100.json 22:45 已更新 ETA）：B1 arm4-7 audit=100/ready=100/deny>0 绿；B2 arm8 audit=0 绿；B3 源码 run_commands 硬编码 deny 绿；B5 arm8 66(前)+34(后) 均 0 audit 绿；B6 config-hash 追溯式(事后补写)；B4 case 负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1210 22:36 · 只读监测 predict 966/1000 + 更新 ETA

- 只读监测，不打断 predict。T 实测 22:36:40：arm0=93 arm1=77 arm2=96 arm3-8=100 DONE arm9=100 DONE ⇒ 966/1000，34 剩。命令 `ls swebench_verified_full/predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`（arm9 目录名 `arm9`）。
- **本轮新进展**：arm9 22:34 收口（98→100，qiming 进程已退出）；arm2 95→96。arm3/arm4-8 维持 DONE。
- **arm1 瓶颈**：23 剩、当前 2 run_single worker（wake1209 时 2 个，本轮实测 2 个）。近 40min 产 4 文件≈0.1/min（单 worker 口径）⇒ 23÷0.1≈230min；2 worker 下乐观 ~150min。astropy__astropy-14598 已跑 26min（长/难 case）。点估计 ≈01:00 Dec 11（乐观 00:00 / 悲观 03:00）。
- **其余臂**：arm0=7 剩(2w, -30min=3≈0.1/min ⇒ ≈23:50)；arm2=4 剩(4w, -30min=10≈0.33/min ⇒ ≈22:50)。均非瓶颈。
- **活跃 worker 实测**：run_single 共 8 进程 = arm0×2 / arm1×2 / arm2×4；arm9 qiming 已退出。无 429 风暴、无 infra 失败。
- **证据 B1-B6 复核无变化**（policy_evidence_10x100.json 22:36 已更新 ETA）：B1 arm4-7 audit=100/ready=100/deny>0 绿；B2 arm8 audit=0 绿；B3 源码 run_commands 硬编码 deny 绿；B5 arm8 66(前)+34(后) 均 0 audit 绿；B6 config-hash 追溯式(事后补写)；B4 case 负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1209 22:33 · 只读监测 predict 963/1000 + 更新 ETA

- 只读监测，不打断 predict。T 实测 22:33:04：arm0=93 arm1=77 arm2=95 arm3=100 arm4-8=100 DONE arm9=98 ⇒ 963/1000，37 剩。arm3 本轮由 99→100 DONE（22:29 后收口）。
- **arm1 瓶颈**：23 剩、当前 2 run_single worker。近 30min 产 4 文件≈0.13/min（近 60min 产 8 同口径）⇒ 23÷0.13≈177min ≈ 01:30 Dec 11（乐观 23:50 若 2 worker 提速 / 悲观 03:00 若多道 1800s 超时题）。arm1 最后文件 22:23:09，说明 10min 无新产出、正在跑长/难 case。
- **其余臂**：arm0=7 剩(2w, -30min=3≈0.1/min ⇒ ≈23:45)；arm2=5 剩(4w, -30min=12≈0.4/min ⇒ ≈22:45)；arm9=2 剩(serial, -30min=8 ⇒ ≈22:40)。均非瓶颈。
- **活跃 worker 实测**：run_single 共 8 进程 = arm0×2 / arm1×2 / arm2×4 + arm9 qiming×1。无 429 风暴、无 infra 失败。
- **证据 B1-B6 复核**：policy_evidence_10x100.json 22:33 已更新 ETA。B1 arm4-7 audit=100/ready=100/deny>0 绿；B2 arm8 audit=0 绿；B3 源码 run_commands 硬编码 deny 绿；B5 arm8 66(前)+34(后) 均 0 audit 绿；B6 config-hash 追溯式(事后补写)；B4 case 负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1208 22:29 · 只读监测 predict 961/1000 + 更新 ETA

- 只读监测，不打断 predict。T 实测 22:29:30：arm0=93 arm1=77 arm2=95 arm3=99 arm4-8=100 DONE arm9=97 ⇒ 961/1000，39 剩。命令 `ls swebench_verified_full/predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`（arm9 目录名 `arm9`）。
- **arm1 瓶颈（降速）**：23 剩、当前仅 1 个 run_single worker（wake1207 时 2 个，现降到 1）。速率：近 30min 产 4≈0.13/min、近 60min 产 8≈0.13/min ⇒ 23÷0.13≈177min。点估计 ≈01:20 Dec 11（乐观 00:00，若恢复 2 worker / 悲观 02:30，若若干 1800s 超时题）。
- **其余臂**：arm0=7 剩(1 worker, -30min=3≈0.1/min ⇒ ≈23:40)；arm2=5 剩(2 worker, -30min=14≈0.47/min ⇒ ≈22:40)；arm3=1 剩 ⇒ 数分钟内；arm9=3 剩(serial, -30min=7 ⇒ ≈22:45)。均非瓶颈。
- **活跃 worker 实测**：run_single 共 5 进程 = arm0×1/arm1×1/arm2×2/arm3×1 + qiming arm9×1。无 429 风暴、无 infra 失败。
- **证据 B1-B6 复核无变化**（policy_evidence_10x100.json，22:23 版）：B1 arm4-7 audit=100/ready=100/deny>0 绿；B2 arm8 audit=0 绿；B3 源码 run_commands 硬编码 deny 绿；B5 arm8 66(前)+34(后) 均 0 audit 绿；B6 config-hash 追溯式(事后补写)；B4 case 负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1207 22:25 · 只读监测 predict 956/1000 + 更新 ETA

- 只读监测，不打断 predict。T 实测 22:25:19：arm0=93 arm1=77 arm2=94 arm3=97 arm4-8=100 DONE arm9=95 ⇒ 956/1000，44 剩。命令 `ls predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`。
- **arm1 瓶颈**：23 剩、2 个 run_single worker。速率双口径：近 30min 产 4≈0.13/min ⇒ 177min；最近 3.7min 产 1≈0.27/min ⇒ 85min。点估计 ≈00:30 Dec 11（乐观 23:50 / 悲观 02:00）。其余 arm0=7(2w)/arm2=6(4w)/arm3=3(2w)/arm9=5(serial ~5min/题 ≈23:00) 均非瓶颈。
- **活跃 worker 实测**：run_single 共 10 进程 = arm0×2/arm1×2/arm2×4/arm3×2 + qiming arm9×1。无 429 风暴、无 infra 失败。
- 证据 B1-B6 无变化（policy_evidence_10x100.json，gate 仍 PARTIAL 缺 B4）。B4 case 级负例仍 TODO(BLOCKED) 等 predict 收口。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1206 22:2x · 只读监测 predict 951/1000 + T2 实测 ETA

- 用户令 22:0x（报ETA+报证据）已在 wake1205 交付（policy_evidence_10x100.json B1-B6 全落盘）；本轮只做只读监测 + 更新 ETA，不打断 predict。
- **T2 实测（22:21:36）**：arm0=93 arm1=76 arm2=92 arm3=96 arm4-8=100 DONE arm9=94 ⇒ 951/1000，49 剩。命令 `ls predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l`。
- **arm1 瓶颈**：24 剩、当前 2 个 run_single worker、近 30min 产出 3 文件（`find -mmin -30`）≈0.1/min ⇒ ETA≈02:20 Dec 11（乐观 01:00 / 悲观 04:00）。arm0=7/arm2=8/arm3=4/arm9=6 各 1 worker，预计 arm9 22:50 收、arm0/2/3 约 23:00-23:30。
- **活跃 worker 实测**：run_single 共 5 进程 = arm0×1 / arm1×2 / arm2×1 / arm3×1 + arm9 qiming×1。无 429 风暴、无 infra 失败。
- 证据 B1-B6 无变化，不重写 policy_evidence_10x100.json；B4 case 负例仍 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- **Next**：继续监测 → 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1205 22:1x · 报 ETA + 报正确性验证证据（用户令 22:0x）

- **A ETA（实测）**：两时点计数 T0=22:01:42 / T1=22:12:11（命令 `ls predictions_ablate_{a}_doubao10x100/*__*__*.json | wc -l` + `find -mmin -20`）。当前 done/rem：arm0=90/10 · arm1=76/24 · arm2=87/13 · arm3=94/6 · arm4-8=100 DONE · arm9=91/9。**瓶颈 arm1**（24 剩，rate≈0.15/min）⇒ predict 点估计 **≈00:50 Dec 11**（乐观 23:40 / 悲观 02:30，大量 1800s 超时题+429 降并发）。eval+report ≈03:00-04:00；CONFIRM 轮（case 负例）≈30-60min。
- **B1 arm4-7 audit（全绿）**：每臂 audit_files=100、plugin.ready=100（==完成 case 数）；run_commands attempt=0/deny=0/allow=0（模型未调该 tool）；run_approved_command deny>0（arm4 78/arm5 112/arm6 80/arm7 109）证明引擎 enforcing。
- **B2 arm8 audit（全绿）**：引用 ablate_8 的 audit=0；全量 393 个 cline_policy audit mtime 全 ≤12-07（16:35 修复后 0 新增）。
- **B3 源码 [E18]（全绿）**：run_commands 一等 tool（constants.ts:15 / runtime.ts:43 / definitions.ts:326）；RAW_SHELL_TOOLS=Set(["bash","execute_command","run_commands"])（agent-policy-engine/index.ts:112）+ 硬编码 deny（index.ts:1414-1418）。
- **B4 case 级负例**：`TODO(BLOCKED)` — 等 predict 收口（不打断）。
- **B5 版本一致性（全绿）**：8ed4fee064（19:09:41）arm8 显式 None pop；arm8 66 题(19:09 前)+34 题(后) 均 0 audit，行为一致（None pop 为防御性）。
- **B6 config hash（部分）**：机制⑤ policy_config_hash.py 21:46 落地晚于 launch 17:48 ⇒ launch 未写 manifest，22:12 事后补写 `reports/config_hash_doubao10x100.json`（ids_sha256=a88158d2…，每臂 hash 已录）。绑定为追溯式。
- **arm9 崩溃修复**：21:25 case 91/100 sphinx-10449 崩 UnicodeDecodeError（run_qiming_predict.py:121 git diff 非 UTF8 字节 0x90）。修复：run() 加 `errors="replace"`。22:09 重启 resume，22:12 case 10449 成功（patch=571885B rc=0）。
- **落盘**：`harness/policy_evidence_10x100.json`（含全部 B1-B6 + ETA 口径与命令）。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`（缺 B4）。
- **Next**：predict 收口 → B4 负例 → eval → report → VERIFIED → commit+push。

## wake1204 21:5x · 防再犯机制①②④⑤全部落地（用户追问19:1x item 4）

> ⚠️ commit provenance：本 wake 的 9 个文件在共享 NFS 上被别线（data wake3348 `a7337a58bc`）的 `git add -A` 卷入其 heartbeat 提交，非独立 harness 提交。内容已全部进 origin/main 并 push（已逐文件验证 policy_config_hash.py / run_single.py env_snapshot / preflight RUN_TAG / launch+eval preflight / RCA 已落地 / MEMORY wake1204 / 任务书红队复核）。提交信息与内容不符系共享索引竞争所致，无内容丢失。

- **① 报告动态 policy 列**：`gen_report_10way_doubao_pro_100.py` 新增 `scan_policy_audit(run_tag)` — 从 `/tmp/*_policy_*/policy_audit.ndjson` 按 run_tag 统计每臂 files/plugin.ready/deny/allow/run_commands deny·allow，动态生成 policy 状态列（OK/INVALID/MISMATCH/WARN），替换原硬编码「Policy 引擎修复」文案（原 L367/L443）。缺 audit 的 policy 臂自动 INVALID。
- **② env 快照打印**：`run_single.py` main() 起跑前打印 `CLINE_REQUIRED_PLUGINS / CLINE_AGENT_POLICY_PATH / CLINE_DIR` 变量名+是否为空（🚫 不打 key 值）。
- **④ preflight 接 launch/eval**：`launch_doubao_10x100.sh` 新增 `preflight` 子命令；`eval_doubao_10x100.sh` eval 前强制 preflight（FAIL 即 ABORT 拒绝出分）。`preflight_policy_check.sh` 加第 5 参 `run_tag`（跨 run 隔离 /tmp 累积的旧 audit）。实测 arm4-7 各 100 audit / ready=100 / deny>0 / run_commands allow=0 全 PASS；arm8 0 audit PASS。
- **⑤ config hash 绑定**：新增 `policy_config_hash.py`（config hash=SHA256(harness+policy+compaction+thinking+model+清单sha) 前16位）。launch `--write` 写 `reports/config_hash_doubao10x100.json`；eval 前校验 manifest 存在，缺失报告标 INVALID。清单 sha=a88158d2。
- **⑥ 红队复核**：写入任务书常驻自检节（周会前 24h 抽 2臂×2case 在 trace 找反例）。
- **RCA 报告**：§6 六项全部标 done + 顶部 PARTIAL 水印更新（仍缺 case 级负例，不改 VERIFIED）。
- **Next**：10×100 收口 → case 级负例 → eval → report → VERIFIED → commit+push。

## wake1203 21:3x · 勘误：zhulong 有 run_commands tool（前版 RCA "无 run_commands" 是错的）

- **用户追问 19:1x 第 1 条（arm5 反例）**：报告称「zhulong 没有 run_commands tool」与同事「arm5 能看到 run_commands 成功执行」冲突。已查源码，**前版结论是错的**。
- **源码证据（[E18]）**：zhulong = eda_platform CLI（run_single.py:316 `ZHULONG_BIN=[bun, run, eda_platform/apps/cli/src/index.ts]`）。`run_commands` 是它的一等 tool：constants.ts:15 / runtime.ts:43（`id:"run_commands"`）/ definitions.ts:326（createBashTool）/ tool-utils.ts:16。policy 引擎用 `RAW_SHELL_TOOLS=Set(["bash","execute_command","run_commands"])`（agent-policy-engine/index.ts:112）在 allowedTools 判断**之前**硬编码 deny（index.ts:1414-1418）。⇒ run_commands 覆盖率无黑洞。
- **arm5 反例正确解释**：修复前 `run_zhulong_policy()` 缺 `CLINE_REQUIRED_PLUGINS`（03077a5f8a 只设 CLINE_AGENT_POLICY_PATH）→ 引擎未加载 → run_commands 自由执行。同事对。
- **修正动作**：policy_fix_smoketest_evidence.md 加「勘误」节；RCA 报告修正 §1.3 / 轴3 / 逐臂表 / 证据表，顶部标 PARTIAL。前版「zhulong 无 run_commands」是「以缺失当证据」的假验证（轴4）导致的二级错误。
- **run_commands 进 preflight ABORT（item 2）**：preflight_policy_check.sh L65-85 已加 run_commands allow>0→ABORT + N/A 附源码依据（definitions.ts:326）。已提交（4b05b1bd92）。
- **arm8 None pop（item 4 ②）**：8ed4fee064（run_single.py:182-183）。env 快照打印仍 TODO。
- **10×100 predict**：运行中，不打断。case 级负例（item 3）等收口后补。
- **Next**: 10×100 跑完 → case 级负例 → eval → report → 防再犯 ①④⑤ → commit+push。

## wake1202 19:10 · arm8 env 显式 None pop fix (RCA §6②) + predict ~530/1000

- **arm8 env fix**: `run_single.py` L181-182 加 `"CLINE_AGENT_POLICY_PATH": None, "CLINE_REQUIRED_PLUGINS": None`。`_run()` L130-131 对 None 做 `e.pop(k, None)`，确保即使父进程 os.environ 有这些变量也不会泄漏到 arm8 子进程。修复 RCA §6② TODO。不影响正在运行的 predict（已启动的进程 env 已固定）。
- **10×100 predict**: ~530/1000. arm0=40 arm1=38 arm2=42 arm3=44 arm4=82 arm5=66 arm6=70 arm7=67 arm8=66 arm9(qiming)=15. 29 个 run_single.py 进程在跑。
- **RCA v2**: 已交付（wake1201）。6 节 + 17 条证据 + 5min 复核清单。交付判据 8 项全通过。
- **Next**: 10×100 跑完 → eval → report → commit+push。

## wake1201 19:00 · 周会事故复盘 RCA v2 delivered (四轴根因+负例+5min复核清单)

- **用户令 18:5x（周会事故复盘）**：交一份「能被同事当场复核」的中文 HTML 报告 + 防再犯机制。
- **交付**：`reports/report_harness_policy_config_rca_zh.html`（v2，覆盖 v1）。含 6 节 + 17 条证据 [E1]-[E17] + 5min 复核清单（3 条命令）。
- **四轴根因**：①加载开关（CLINE_REQUIRED_PLUGINS 缺失，03077a5f8a）②env继承泄漏（_run dict(os.environ) 透传）③策略覆盖面（allowedTools 不含 run_commands，zhulong 不用该 tool → policy 名义开启实际不拦）④验证判据错误（env存在≠已生效，无负例）。
- **两条周会反例定位**：反例1 arm8 = /tmp/cline_policy_1004595/policy_audit.ndjson L1(plugin.ready)+L4(run_commands deny)。反例2 arm5 = /tmp/zhulong_policy_3168716/policy_audit.ndjson L1(plugin.ready)+L13(rac allow)，0 rc entries（zhulong 无 run_commands tool）。
- **负例**：preflight 脚本 2 负例均 ABORT + 2 正例均 PASS（EXIT=1 vs EXIT=0）。负例1=policy臂无audit→ABORT；负例2=无policy臂有audit→ABORT。
- **provenance**：97860acb36 commit message 说 "no changes" 但实际改了 run_single.py（arm8 移除+arm4-7 补 CLINE_REQUIRED_PLUGINS），同提交卷入别线文件。c0f1675f22 只加 CLINE_DIR。如实记录，不改 git 历史。
- **6 条避免机制**：①证据驱动报告(禁硬编码) ②env显式白名单(禁dict(os.environ)透传) ③以trace tool+decision为唯一事实源 ④preflight自动abort ⑤config hash绑定 ⑥周会前24h红队复核。
- **Q0 结论**：② 有 preflight 脚本级负例 + 事后 audit 统计，但无独立 smoke test(A)、无真实 case 级负例(C 部分)、判据事后补(B)。完整验证需等 10×100 跑完。
- **10×100 predict**：~350/1000，arm4-7 共 264 audit files（每臂 63-74），arm8 0 post-fix audit。
- **preflight_policy_check.sh** 已修复 grep pattern（decision 在 toolName 之前）+ xargs pipefail 问题。
- **Next**: 10×100 跑完 → eval → report → commit+push。

## wake1199 18:22 · 10×100 predict RUNNING (240/1000, all arms+gateways healthy, no 429 storm)

- **User令 2026-12-10 三步状态**:
  1. **Step1 kill**: ✅ Done. Old processes killed, predictions read-only preserved.
  2. **Step2 policy fix**: ✅ Done + verified (code + audit files).
     - arm4-7 (zhulong-policy): `run_zhulong_policy()` sets `CLINE_REQUIRED_PLUGINS=agent-policy-engine` (run_single.py:338) + `CLINE_AGENT_POLICY_PATH` (run_single.py:339). 189 audit files in /tmp/zhulong_policy_*/, all with `plugin.ready`, deny on `run_approved_command` (filePath must end with .sh).
     - arm8 (cline-patched): `run_cline_patched()` env has NO `CLINE_REQUIRED_PLUGINS`, NO `CLINE_AGENT_POLICY_PATH` (run_single.py:182). No new `/tmp/cline_policy_*` audit files since 12-10 (old ones from 12-05/12-06 pre-fix). Fix #3-revert comment at run_single.py:96-105.
  3. **Step3 10×100 predict**: ✅ Running, 240/1000 done.
     - All 10 arms active (RUN), all 10 gw_proxy (9100-9109) UP confirmed via `ss -tlnp`.
     - 0 infra failures. API calls active on all arms (last call 18:22).
     - Per-arm: arm0=16 arm1=14 arm2=16 arm3=13 arm4=46 arm5=30 arm6=32 arm7=35 arm8=31 arm9=7.
     - arm0-3 slow (long cases, 8 workers each); arm4-8 faster; arm9 (qiming) 1 worker ~5min/case.
     - No 429 storm — all arms getting 200s, gw_proxy usage logs show healthy token flow.
  - **Scripts ready**: `eval_doubao_10x100.sh` (handles arm0-8 + arm9 qiming eval) + `gen_report_10way_doubao_pro_100.py` (10-arm, DENOM=100, McNemar, token tracking, all required metrics).
  - **ETA**: arm9 is bottleneck (~5min/case × 93 remaining ≈ 8h → ~02:00 Dec 11). arm0-3 ~3h. Predict complete ~02:00. Eval ~1-2h → report ~04:00-05:00.
- **Next**: Monitor predict → 100/100 per arm → `bash eval_doubao_10x100.sh` → report auto-generated → commit+push

- **User令 2026-12-10 三步状态**:
  1. **Step1 kill**: ✅ Done. Old processes killed, predictions read-only preserved.
  2. **Step2 policy fix**: ✅ Done + verified.
     - arm4-7 (zhulong-policy): 189 audit files with `plugin.ready` + `deny` on `run_approved_command` (filePath must end with .sh).
     - arm8 (cline-patched): No new audit files since 12-10 fix (old `/tmp/cline_policy_*` dirs are from 12-05/12-06 pre-fix runs).
  3. **Step3 10×100 predict**: ✅ Running, 240/1000 done.
     - All 10 arms active (RUN), 0 infra failures, all patches non-empty.
     - All 10 gw_proxy (9100-9109) UP confirmed via `ss -tlnp`.
     - No 429 storm — all arms getting 200s, gw_proxy usage logs show healthy flow.
     - Per-arm: arm0=16 arm1=14 arm2=16 arm3=13 arm4=46 arm5=30 arm6=32 arm7=35 arm8=31 arm9=7.
  - **Scripts ready**: `eval_doubao_10x100.sh` + `gen_report_10way_doubao_pro_100.py` (10-arm, DENOM=100, McNemar, token tracking).
  - **ETA**: arm9 bottleneck (~5min/case × 93 ≈ 8h → ~02:00). Predict done ~02:00. Eval ~1-2h → report ~04:00-05:00.
- **Next**: Monitor predict → 100/100 per arm → `bash eval_doubao_10x100.sh` → report auto-generated → commit+push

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
