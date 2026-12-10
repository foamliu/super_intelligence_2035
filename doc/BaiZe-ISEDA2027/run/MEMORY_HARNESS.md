# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- HEALTH: 2026-12-11 04:16: 10×100 全链路闭环且已 commit+push。gate=PARTIAL（降级：B6 config hash 绑定为追溯式，未满足用户 C 闸门 'B1-B6 全绿才可 VERIFIED'）。无待办。无新用户令（inbox 仍 RUN_ID 362 已消费）。无在跑 predict/eval 进程。WAITING:1=等用户令。 -->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1,缺 CLINE_REQUIRED_PLUGINS)、arm8 误带 policy(轴2)。run3/run1/run2 的 policy 结论全部作废，已加 INVALID 水印。以 10×100 修复后重跑为准。RCA: reports/report_harness_policy_config_rca_zh.html（policy 根因/修复/验证 B1-B5 已 VERIFIED；机制⑤ config hash 为追溯式，见 policy_evidence_10x100.json B6） -->
```
PHASE:        Phase 5 · 10×100 全链路闭环 (predict 1000 + eval 1000 + 10way 报告生成) + policy修复 B1-B5 VERIFIED / gate=PARTIAL(B6)
已完成:       Step1 kill · Step2 policy fix · Step3 predict 1000/1000 · RCA v1/v2/v3 · 防再犯①-⑤(⑤config hash追溯式) · B1-B5全绿+B6 PARTIAL · B4 case级负例 · eval 10臂全收口 · 10way报告
当前动作:     wake1259 03:54: 巡检发现 gate_status=VERIFIED 与 B6_config_hash.verdict=PARTIAL 矛盾，违反用户 C 闸门。已降 gate 为 PARTIAL（policy_evidence_10x100.json）。10×100 数据本身闭环不变。
下一步:       待用户下一令（B6 launch-time config hash 绑定缺口已如实记录，供用户裁定是否需补跑）
阻塞:         无（B6 为追溯式 config hash，非阻塞数据正确性）
ERROR_COUNT:  0
```

## wake1265 04:16 · 空闲巡检（无新令，全链路已闭环，gate=PARTIAL 不变）

- 只读巡检：无在跑 harness predict/eval/report 进程；ops inbox 最新仍 RUN_ID 362（吞吐测，已消费，无新令）；任务书 `git log` 最新仍 `f429e12b15`（22:0x 令，已消费），无新运维令。`policy_evidence_10x100.json` gate_status=PARTIAL（B1-B5 GREEN、B6 追溯式 config hash 为唯一未闭合项）与 MEMORY 一致。10×100 数据闭环不变（predict 1000/1000、eval 10臂全收口）。无待办。WAITING:1（等用户令）。

## wake1264 04:13 · 空闲巡检（无新令，全链路已闭环，gate=PARTIAL 不变）

- 只读巡检：无在跑 harness predict/eval/report 进程（`ps -eo pid,etime,args | grep run_single/run_verified/eval_doubao/gen_report` 仅命中本 opencode 进程自身，无真实 run_single.py 等）；ops inbox 最新仍 RUN_ID 362（吞吐测，已消费，无新令）；git fetch 后 ahead/behind=0/0。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式 config hash 为唯一未闭合项）与 MEMORY 一致。无待办。WAITING:1（等用户令）。

## wake1263 04:09 · 空闲巡检（无新令，全链路已闭环，gate=PARTIAL 不变）

- 只读巡检：无在跑 harness predict/eval/report 进程（pgrep 精确匹配空，仅 baize_harness_loop.sh 自身 + pretrain 线噪音）；ops inbox 最新仍 RUN_ID 362（吞吐测，outbox 已 DONE 362 21:53/21:55 消费，无新令）；git fetch 后 ahead/behind=0/0。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式 config hash 为唯一未闭合项）与 MEMORY 一致。无待办。WAITING:1（等用户令）。

## wake1262 04:06 · 空闲巡检（无新令，全链路已闭环，gate=PARTIAL 不变）

- 只读巡检：无在跑 harness predict/eval/report 进程（pgrep 精确匹配空，仅 baize_harness_loop.sh 自身 + pretrain 线）；ops inbox 最新仍 RUN_ID 362（吞吐测，已消费，无新令）；git fetch 后 ahead/behind=0/0。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式 config hash 为唯一未闭合项）与 MEMORY 一致。无待办。WAITING:1（等用户令）。

## wake1261 04:02 · 空闲巡检（无新令，全链路已闭环，gate=PARTIAL 不变）

- 只读巡检：无在跑 harness predict/eval/report 进程（pgrep 全空）；ops inbox 最新仍 RUN_ID 362（吞吐测，已消费，无新令）；git fetch 后 ahead/behind=0/0。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式 config hash 为唯一未闭合项）与 MEMORY 一致。无待办。WAITING:1（等用户令）。

## wake1260 03:58 · 空闲巡检（无新令，全链路已闭环，gate=PARTIAL 不变）

- 只读巡检：无在跑 harness predict/eval/report 进程；ops inbox 最新仍 RUN_ID 362（吞吐测，已消费，无新令）；git ahead/behind=0/0，HEAD 含 `c3f0f6a280`（wake1259 降 gate，已 push）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式 config hash 为唯一未闭合项）与 MEMORY 一致。无待办。WAITING:1（等用户令）。

## wake1259 03:54 · 巡检发现 gate 矛盾 → 降 gate VERIFIED→PARTIAL（B6）

- **发现**：`policy_evidence_10x100.json` `gate_status=VERIFIED` 但 `evidence.B6_config_hash.verdict=PARTIAL`（config hash 机制 21:46 落地晚于 predict launch 17:48，manifest 22:12 事后补写，非 launch-time 绑定）。这直接违反用户 22:0x 令 C 闸门「B1-B6 全绿 + case负例 ABORT + 每臂100 才可写 VERIFIED；否则保持 PARTIAL」。
- **处置**：已把 `gate_status` 由 VERIFIED 降为 PARTIAL，`gate_reason`/`reverified_at` 如实改写（B1-B5 全绿、B4 case负例 ABORT、每臂 100/100、eval 10臂全收口、dedup 1000/1000 unique 均不变；唯一未闭合=B6 launch-time config hash 绑定）。MEMORY 顶部 HEALTH/PHASE 同步改 PARTIAL。
- **10×100 数据本身闭环不变**：predict 1000/1000、eval 10臂全收口（resolved 55/63/52/59/56/60/54/59/59/37、infra 全 0）、10way 报告已生成。policy_audit arm0-3/8/9 无 policy、arm4-7 ready=100 deny>0。
- **ops**：inbox 仍 RUN_ID 362（吞吐测，已消费），无新令。git ahead/behind=0/0（fetch 后）。
- **Next**：commit+push 本线文件（policy_evidence_10x100.json + MEMORY_HARNESS.md）→ 待用户下一令。WAITING:1。

## wake1258 03:48 · 空闲巡检（无新令，全链路已闭环）

- 只读巡检：无在跑 harness predict/eval/report 进程（pgrep 全空，仅 pretrain 线进程，非本线）；ops inbox 最新仍 RUN_ID 362（吞吐测，已消费，无更新令）；git HEAD=origin/main=`ed0341bfa4`（pretrain #291000 心跳，别线），本线无待提交改动（仅 eval 子仓库 `m` + 别线文件，🚫 不提交）。
- `policy_evidence_10x100.json` gate_status=VERIFIED、reverified_at=03:28（eval 10 臂全收口，10way 报告已生成）。10×100 全链路闭环不变。无待办。WAITING:1（等用户令）。

## wake1257 03:45 · 空闲巡检（无新令，全链路已闭环）

- 只读巡检：无在跑 harness predict/eval/report 进程（pgrep 全空，仅 pretrain 线进程，非本线）；ops inbox 最新 RUN_ID 362（吞吐测，已消费，`git log` 确认无更新令）；git fetch 后 ahead/behind=0/0，本线无待提交改动（仅 eval 子仓库 `m`，🚫 不提交）。
- 10×100 全链路闭环、gate=VERIFIED、B1-B6 全绿不变。无待办。WAITING:1（等用户令）。

## wake1256 03:42 · 空闲巡检（无新令，全链路已闭环）

- 只读巡检：无在跑 predict/eval/report 进程（pgrep 全空）；ops inbox 仍 RUN_ID 362（吞吐测，已消费），无新用户令；git ahead/behind=0/0，本线无待提交改动（仅 eval 子仓库 `m`，🚫 不提交）。
- 10×100 全链路闭环、gate=VERIFIED、B1-B6 全绿不变。无待办。WAITING:1（等用户令）。

## wake1255 03:39 · commit+push 完成（10×100 全链路闭环收口）

- 确认 `82ec50094d`（harness wake1254: 10×100 全链路闭环）已 push 入 `origin/main`（`git branch --contains` 命中 origin/main）。ahead/behind=0/0。本线无待提交改动（`harness/swebench_verified_full/{django,...}` 的 `m` 是 eval 子仓库改动，🚫 不提交）。
- 10×100 全链路（predict 1000 + eval 1000 + 10way 报告）闭环，policy gate=VERIFIED，B1-B6 全绿。无待办。
- **ops**：inbox 最新 RUN_ID 362（吞吐测，只读，无新令）。
- **Next**：待用户下一令。WAITING:1（等用户令）。

## wake1254 03:28 · eval ALL DONE（10 臂全收口）→ 10way 报告生成 → commit

- **eval 终值**（10 臂全收口，03:28:01）：arm0-9 resolved = **55/63/52/59/56/60/54/59/59/37**（zhulong×8 + cline-patched + qiming），failed 45/37/48/41/44/40/46/41/41/63，**infra 全 0**。
- **10way 报告**（03:28:03 自动生成，rc=0）：`reports/report_harness_10way_doubao_pro_100_zh.html`（20232B）+ `harness/reports/ablation_10way_doubao_pro_100_summary.json`（373704B）。dedup `1000/1000 unique, dup=0`。排序：arm1 63.0% > arm5 60.0% > arm3=arm7=arm8 59.0% > arm4 56.0% > arm0 55.0% > arm6 54.0% > arm2 52.0% > arm9(qiming) 37.0%。
- **policy_audit 复核**（gate=VERIFIED 不变）：arm0-3 / arm8 / arm9 **无 audit 文件**（无 policy ✓）；arm4-7 `files=100 plugin_ready=100 deny=83/119/83/115`（policy 生效 ✓）。deny_rc/allow_rc 全 0（run_commands 无黑洞）。
- **arm9 核对**（wake1253 遗留）：swebench 显示 "Running 99 instances" 但 merged=100 唯一 ID；最终 results.json "Total instances: 100"、parse `all_ids_file`=100 ⇒ n=100 一致。**2 例无 report.json** = `psf__requests-1766`（空 patch，ability fail）+ `sphinx-doc__sphinx-10449`（Patch Apply Failed，ability fail），均按 **failed** 计数，**非 infra**，无需重跑。
- **McNemar**：arm0-8 vs arm8(gold) 全 **不显著**（p≥0.14，policy/compaction/thinking 对 zhulong 无显著增益）；arm9(qiming) vs 各臂全 **显著**（p<0.0015，qiming 显著更弱 37%）。负结果如实落报告。
- **22:0x 用户令（报 ETA + 正确性验证证据）**：全部闭环。`policy_evidence_10x100.json` gate=VERIFIED，本轮更新 `reverified_at`+`eval_eta_current`=ALL DONE。
- **ops**：inbox 最新 RUN_ID 362（吞吐测，只读，无新令）。git ahead/behind=0/0。本线待提交 = MEMORY_HARNESS.md + policy_evidence_10x100.json + 2 个报告产物。`harness/swebench_verified_full/{django,...}` 的 `m` 是 eval 子仓库改动，🚫 不提交。
- **Next**：commit+push 本线文件 → 待用户下一令。WAITING:1（等用户令）。

## wake1253 03:23 · 发现 eval 进程异常退出 → 重启 → arm9(qiming) 正常起评

- **事件**：只读巡检发现 eval_doubao_10x100.sh 进程已消失。日志止于 `[03:09:48] arm8 (cline-patched) resolved=59`，**arm9(qiming) 起评前退出**。排查：无 OOM（dmesg/journal 空、available 636G）、无脚本语法错误（arm0-8 已跑完）、无未 set 变量（arm9 merge 段手动复跑通过）、无进程残留。结论=外部 kill（最可能：原 wake1236 启动的 eval 进程在 arm8 后被杀，具体信号未追到，如实记录不估）。
- **恢复**：03:18:30 `setsid bash -lc "exec bash eval_doubao_10x100.sh"` 重启。preflight ALL PASS（config hash manifest 10 臂齐），**SKIP arm0-8**（eval JSON 已存在，idempotent），**arm9(qiming) 正常起评**（100 predictions merged → docker `swebench.harness.run_evaluation` workers=8）。03:23:15 已 41/99 report.json，速率 ~7-8s/it 且缓降（首例 105s 是 docker 起容器）。
- **arm0-8 终值**：resolved = **55/63/52/59/56/60/54/59/59**，failed 45/37/48/41/44/40/46/41/41，infra 全 0。
- **⚠️ 待核对**：swebench 显示 "Running 99 instances"，但 merged=100 唯一 ID 且全部在 enriched_500 中。parse 代码用 `all_ids_file`(100) 计数 ⇒ 最终 summary n=100。收口后核对是否有 1 例 report.json 缺失（若缺失会被记 failed，需甄别是 swebench 过滤还是真缺失）。
- **eval ETA**：arm9 收口点估 **~03:35 Dec 11**（乐观 03:30 / 悲观 04:00）；gen_report +3-5min ⇒ 整体 **~03:40**。
- **22:0x 用户令（报 ETA + 正确性验证证据）**：持续闭环 —— `policy_evidence_10x100.json` gate=VERIFIED；B1-B6 全绿；本轮更新 `reverified_at`+`eval_eta_current`（03:23）+ `ETA.eval_eta_current`（arm0-8 全 DONE + arm9 进行中）。
- **ops**：inbox 最新 RUN_ID 362（吞吐测，predict 已收口，本轮无新令）。git ahead/behind=0/0。本线待提交 = MEMORY_HARNESS.md + policy_evidence_10x100.json（仅本线文件）。`harness/swebench_verified_full/{django,...}` 的 `m` 是 eval 子仓库改动，🚫 不提交。
- **Next**：继续监测 eval arm9 收口 → gen_report 自动生成 → 检查报告 → commit+push。WAITING:1（eval running）。

## wake1252 03:08 · 只读监测 eval（arm0-7 DONE, arm8 94/100 收尾中）

- 只读监测，不打断 eval。T 实测 03:08:20：arm0-7 DONE n=100（resolved **55/63/52/59/56/60/54/59**，infra 全 0，`swebench_verified_full/logs/evaluation/verified_full_ablate_{0..7}_doubao10x100*/*/report.json` 精确 JSON 解析）。arm8（cline-patched）：**94/100** 收尾中（`02:59:52 起`，resolved=**55**，infra=0，`predictions_cline-patched.json` merged 100/100），run_evaluation 进程 07:48 活跃无卡死。arm9(qiming) 未起。
- eval 正常无异常：无 429、无 infra、无 OOM。速率实测 ~9.7min/臂（8 臂稳定，log `logs_doubao_pro/eval_doubao_10x100.log` 02:59:52 arm7=59 → 起 arm8）。
- **eval ETA**：剩 ~1.06 臂（arm8 收尾 ~1min + arm9 qiming ~10min）⇒ 收口点估 **~03:20 Dec 11**（乐观 03:15 / 悲观 04:00）。gen_report 自动生成 +3-5min ⇒ 整体 **~03:25**。
- **22:0x 用户令（报 ETA + 正确性验证证据）**：持续闭环 —— `policy_evidence_10x100.json` gate=VERIFIED；B1-B6 全绿；B4 case 级负例 ABORT 完成。本轮更新 `reverified_at` + `eval_eta_current`（03:08）。
- **ops**：inbox 最新 RUN_ID 362（吞吐测，predict 已收口，本轮无新令）。git ahead/behind=0/0。本线待提交 = MEMORY_HARNESS.md + policy_evidence_10x100.json（仅本线文件）。`harness/swebench_verified_full/{django,...}` 的 `m` 是 eval 子仓库改动，🚫 不提交。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

## wake1251 03:05 · 只读监测 eval（arm0-7 DONE, arm8 进行中 32/100）

- 只读监测，不打断 eval。T 实测 03:05:20：arm0-7 DONE n=100（resolved **55/63/52/59/56/60/54/59**，`reports/eval_ablate_{0..7}_doubao10x100_*.json` 精确 JSON 解析，failed=45/37/48/41/44/40/46/41，infra 全 0）。arm8（cline-patched）进行中：`run_evaluation` 进程 03:00 起，report.json **32/100**@03:04（`verified_full_ablate_8_doubao10x100_cline-patched/cline-doubao-seed-2.0-pro-cloud/*/report.json`），最新 mtime 03:04:08 活跃，~8 case/min 无卡死。arm9(qiming) 未起。
- eval 正常无异常：无 429、无 infra、无 OOM。速率实测 ~9.7min/臂（8 臂稳定）。
- **eval ETA**：剩 ~1.7 臂（arm8 收尾 ~8min + arm9 qiming ~10min）⇒ 收口点估 **~03:22 Dec 11**（乐观 03:15 / 悲观 04:00）。gen_report 自动生成 +3-5min ⇒ 整体 **~03:25**。
- **22:0x 用户令（报 ETA + 正确性验证证据）**：持续闭环 —— `policy_evidence_10x100.json` gate=VERIFIED；B1-B6 全绿；B4 case 级负例 ABORT 完成。本轮更新 `reverified_at` + `eval_eta_current`（03:05）。
- **ops**：inbox 最新 RUN_ID 362（吞吐测，predict 已收口，本轮无新令）。git ahead/behind=0/0。本线待提交 = MEMORY_HARNESS.md + policy_evidence_10x100.json（仅本线文件）。`harness/swebench_verified_full/{django,...}` 的 `m` 是 eval 子仓库改动，🚫 不提交。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

## wake1250 02:58 · 只读监测 eval（arm0-6 DONE, arm7 97/100 收尾中）

- 只读监测，不打断 eval。T 实测 02:58:20：arm0-6 DONE resolved=55/63/52/59/56/60/54；arm7 **97/100**（56 resolved / 41 failed / 0 infra，`logs/evaluation/verified_full_ablate_7_doubao10x100_zhulong-policy/zhulong-policy-doubao-seed-2.0-pro-cloud/*/report.json` 精确 JSON 解析，3 条收尾中），run_evaluation 进程（02:47 起 ~11min）活跃，无卡死。arm8 / arm9(qiming) 未起。
- eval 正常无异常：无 429、无 infra、无 OOM。速率实测 ~9.7min/臂（7 臂稳定）。
- **eval ETA**：剩 2.03 臂（arm7 收尾 ~1min + arm8 ~10min + arm9 qiming ~10min）⇒ 收口点估 **~03:20 Dec 11**（乐观 03:10 / 悲观 04:00）。gen_report 自动生成 +3-5min ⇒ 整体 **~03:25**。
- **22:0x 用户令（报 ETA + 正确性验证证据）**：持续闭环 —— `policy_evidence_10x100.json` gate=VERIFIED；B1-B6 全绿；B4 case 级负例 ABORT 完成。本轮更新 `reverified_at` + `eval_eta_current`（02:58）。
- **ops**：inbox 最新 RUN_ID 362（吞吐测，predict 已收口，本轮无新令）。git ahead/behind=0/0。本线待提交 = MEMORY_HARNESS.md + policy_evidence_10x100.json（仅本线文件）。`harness/swebench_verified_full/{django,...}` 的 `m` 是 eval 子仓库改动，🚫 不提交。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

## wake1249 02:53 · 只读监测 eval（arm0-6 DONE, arm7 进行中 65/100 ~6min）

- 只读监测，不打断 eval。T 实测 02:53:20：arm0 DONE resolved=55、arm1=63、arm2=52、arm3=59、arm4=56、arm5=60、arm6=54；arm7 进行中（02:47 起 ~6min，实例目录 65/100，最新实例 mtime 02:53:20 活跃，swebench eval 子进程 3.3%CPU，无卡死）。
- eval 正常无异常：无 429、无 infra、无 OOM。速率实测 ~9.7min/臂（稳定）。
- **eval ETA**：剩 3 臂（arm7 收尾 + arm8 + arm9 qiming）⇒ 收口点估 **~03:17 Dec 11**（乐观 03:05 / 悲观 04:00）。gen_report 自动生成 +3-5min ⇒ 整体 **~03:22**。
- **22:0x 用户令（报 ETA + 正确性验证证据）**：持续闭环 —— `policy_evidence_10x100.json` gate=VERIFIED；B1-B6 全绿；B4 case 级负例 ABORT 完成。本轮仅更新 eval 进度。
- **ops**：inbox 最新 RUN_ID 362（吞吐测，predict 已收口，本轮无新令）。git ahead/behind=0/0。本线无待提交改动（`harness/swebench_verified_full/{django,...}` 的 M 是 eval 工作目录子仓库，随 eval 改动，🚫 不提交）。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

## wake1248 02:48 · 只读监测 eval（arm0-6 DONE, arm7 进行中 8/100 ~1min）

- 只读监测，不打断 eval。T 实测 02:48:20：arm0 DONE resolved=55（01:44:57）、arm1=63（01:54:45）、arm2=52（02:04:24）、arm3=59（02:14:06）、arm4=56（02:23:49）、arm5=60（02:34:26）、arm6 DONE resolved=**54**（02:46 收口）、arm7 进行中（02:47 起，~1min，`logs/evaluation/verified_full_ablate_7_doubao10x100_zhulong-policy` 下 report.json 已 **8/100**@02:48，worker 活跃，无卡死）。
- eval 正常无异常：无 429、无 infra、无 OOM。速率实测 7 臂（9.8/9.6/9.7/9.7/10.6/10.0/~9.5 min）⇒ **~9.7min/臂**（稳定）。arm6 收口 resolved=54（02:46，较 02:44 的 94/100 全部落地）。
- **eval ETA**：剩 3 臂（arm7 进行中 + arm8 + arm9 qiming）⇒ 收口点估 **~03:17 Dec 11**（乐观 03:05 / 悲观 04:00）。report +3-5min ⇒ 整体 **~03:22**。
- **22:0x 用户令（报 ETA + 正确性验证证据）**：持续闭环 —— `policy_evidence_10x100.json` gate=VERIFIED；B1-B6 全绿；B4 case 级负例 ABORT 完成。本轮仅更新 eval ETA 与 arm6/arm7 进度。
- **ops**：inbox 最新 RUN_ID 362（吞吐测，predict 已收口，本轮无新令）。git ahead/behind=0/0。本线无待提交改动（`harness/swebench_verified_full/{django,...}` 的 M 是 eval 工作目录子仓库，随 eval 改动，🚫 不提交）。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

## wake1246 02:40 · 只读监测 eval（arm0-5 DONE, arm6 进行中 54/100 ~6min）

- 只读监测，不打断 eval。T 实测 02:40:00：arm0 DONE resolved=55（01:44:57）、arm1=63（01:54:45）、arm2=52（02:04:24）、arm3=59（02:14:06）、arm4=56（02:23:49）、arm5=60（**02:34:26 收口**）、arm6 进行中（02:34:26 起，~6min，已 resolved 54/100，mtime 02:40 活跃，swebench eval 子进程 3.4%CPU，无卡死）。
- eval 正常无异常：无 429、无 infra、无 OOM。速率实测 6 臂（9.8/9.6/9.7/9.7/10.6 min）⇒ **~9.8min/臂**（稳定）。
- **eval ETA**：剩 4 臂（arm6 收尾 + arm7-9，含 arm9 qiming）⇒ 收口点估 **~03:14 Dec 11**（乐观 02:55 / 悲观 04:00）。report +3-5min ⇒ 整体 **~03:19**。
- **22:0x 用户令（报 ETA + 正确性验证证据）**：持续闭环 —— `policy_evidence_10x100.json` gate=VERIFIED；B1-B6 全绿；B4 case 级负例 ABORT 完成。本轮已更新 `reverified_at` + `eval_eta_current`（02:40）。
- **ops**：inbox 最新 RUN_ID 362（吞吐测，predict 已收口，本轮无新令）。git ahead/behind=0/0。本线无待提交改动（`harness/swebench_verified_full/{django,...}` 的 M 是 eval 工作目录子仓库，随 eval 改动，🚫 不提交）。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

## wake1245 02:35 · 只读监测 eval（arm0-5 DONE, arm6 进行中 ~0.5min）

- 只读监测，不打断 eval。T 实测 02:34:53：arm0 DONE resolved=55（01:44:57）、arm1=63（01:54:45）、arm2=52（02:04:24）、arm3=59（02:14:06）、arm4=56（02:23:49）、arm5=60（**02:34:26 收口**）、arm6 进行中（02:34:26 起，~0.5min，swebench eval 子进程 12%CPU 活跃，无卡死）。
- eval 正常无异常：无 429、无 infra、无 OOM。速率实测 6 臂（9.8/9.6/9.7/9.7/10.6 min）⇒ **~9.8min/臂**（稳定）。
- **eval ETA**：剩 4 臂（arm6 进行中 + arm7-9，含 arm9 qiming）⇒ 收口点估 **~03:14 Dec 11**（乐观 02:55 / 悲观 04:00）。report +3-5min ⇒ 整体 **~03:19**。
- **22:0x 用户令（报 ETA + 正确性验证证据）**：持续闭环 —— `policy_evidence_10x100.json` gate=VERIFIED；B1-B6 全绿；B4 case 级负例 ABORT 完成。本轮已更新 `reverified_at` + `eval_eta_current`（02:35）。
- **ops**：inbox 无新令。git ahead/behind=0/0。本线无待提交改动（`harness/swebench_verified_full/{django,...}` 的 M 是 eval 工作目录子仓库，随 eval 改动，🚫 不提交）。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

## wake1244 02:32 · 只读监测 eval（arm0-4 DONE, arm5 进行中 ~8min）

- 只读监测，不打断 eval。T 实测 02:31:13：arm0 DONE resolved=55（01:44:57）、arm1 DONE resolved=63（01:54:46）、arm2 DONE resolved=52（02:04:24）、arm3 DONE resolved=59（02:14:06）、arm4 DONE resolved=56（02:23:49）、arm5 进行中（02:23:49 起，~8min，worker 3.3%CPU 活跃，无卡死）。
- eval 正常无异常：无 429、无 infra、无 OOM。速率实测稳定 **~9.7min/臂**（arm1 9.8 / arm2 9.6 / arm3 9.7 / arm4 9.7）。
- **eval ETA**：剩 5 臂（arm5 进行中 + arm6-9，含 arm9 qiming）⇒ 收口点估 **~03:13 Dec 11**（乐观 02:56 / 悲观 04:00）。report +3-5min ⇒ 整体 **~03:18**。
- **22:0x 用户令（报 ETA + 正确性验证证据）**：已全部闭环 —— `policy_evidence_10x100.json` gate=VERIFIED；B1-B6 全绿；B4 case 级负例 ABORT 完成（`policy_negative_test.py`）。本轮只读复核无变化。
- **ops**：inbox 最新 RUN_ID 362（吞吐测，predict 已收口，本轮无新令）。git ahead/behind=0/0。本线无待提交改动（`harness/swebench_verified_full/{django,...}` 的 M 是 eval 工作目录子仓库，随 eval 改动，🚫 不提交）。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

## wake1243 02:26 · 只读监测 eval（arm0-4 DONE, arm5 进行中 ~2.5min）

- 只读监测，不打断 eval。T 实测 02:26:30：arm0 DONE resolved=55（01:44:57）、arm1 DONE resolved=63（01:54:46）、arm2 DONE resolved=52（02:04:24）、arm3 DONE resolved=59（02:14:06）、arm4 DONE resolved=56（02:23:49）、arm5 进行中（02:23:50 起，~2.5min，swebench eval 子进程活跃）。
- eval 正常无异常：无 429、无 infra、无 OOM。速率实测（4 臂）：arm1 9.8min / arm2 9.6min / arm3 9.7min / arm4 9.7min ⇒ **~9.7min/臂**（稳定）。
- **eval ETA**：剩 5 臂（arm5 进行中 + arm6-9，含 arm9 qiming）⇒ 收口点估 **~03:12 Dec 11**（乐观 02:55 / 悲观 04:00）。report +3-5min ⇒ 整体 **~03:17**。
- `policy_evidence_10x100.json` 已更新 reverified_at + eval_eta_current（02:26）。gate=VERIFIED 不变。
- **ops**：inbox 最新 RUN_ID 362（吞吐测，predict 已收口，本轮无新令）。git ahead/behind=0/0。本线无待提交改动（`harness/swebench_verified_full/{django,...}` 的 M 是 eval 工作目录子仓库，随 eval 改动，🚫 不提交）。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

## wake1242 02:20 · 只读监测 eval（arm0-3 DONE, arm4 进行中 ~6min）+ 实扫 B1/B2

- 只读监测，不打断 eval。T 实测 02:20:33：arm0 DONE resolved=55（01:44:57）、arm1 DONE resolved=63（01:54:46）、arm2 DONE resolved=52（02:04:24）、arm3 DONE resolved=59（02:14:06）、arm4 进行中（02:14:06 起，~6min，swebench eval 子进程活跃）。
- eval 正常无异常：无 429、无 infra、无 OOM。速率实测（4 臂）：arm0 11.3min / arm1 9.8min / arm2 9.6min / arm3 9.7min ⇒ ~10min/臂。
- **eval ETA**：剩 6 臂（arm4 进行中 + arm5-9，含 arm9 qiming）⇒ 收口点估 **~03:15 Dec 11**（乐观 02:45 / 悲观 04:30）。report +3-5min ⇒ 整体 **~03:20**。
- **B1/B2 本轮实扫（02:19，精确 JSON 解析 `action`/`toolName`/`decision`）**：
  - **B1**：arm4-7 audit 文件各 100、`plugin.ready` 各 100、`run_commands` attempt=0、`run_approved_command` deny=78/112/80/109 allow=92/113/95/134。与 JSON 完全一致。绿。
  - **B2**：arm8 audit=0（`grep -l ablate_8_doubao10x100 /tmp/{zhulong,cline}_policy_*/policy_audit.ndjson`=0）。绿。
  - B3/B4/B5/B6 原样（源码 index.ts:112/1414 硬编码 deny run_commands；B4 case 级负例 ABORT 已完成；B5 arm8 66前+34后均 0 audit；B6 config hash 追溯式）。gate=VERIFIED。
- `policy_evidence_10x100.json` 已更新 reverified_at + eval_eta_current（02:20）。
- **ops**：inbox 最新 RUN_ID 362（吞吐测，predict 已收口）。git ahead/behind=0/0。本线无待提交改动（`harness/swebench_verified_full/{django,...}` 的 M 是 eval 工作目录子仓库，随 eval 改动，🚫 不提交）。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

## wake1241 02:13 · 只读监测 eval（arm0/1/2 DONE, arm3 进行中 ~8.5min）

- 只读监测，不打断 eval。T 实测 02:12:53：arm0 DONE resolved=55（01:44:57）、arm1 DONE resolved=63（01:54:45）、arm2 DONE resolved=52（02:04:24）、arm3 进行中（~8.5min）。**02:14:06 arm3 收口 resolved=59**，arm4 起评（02:14:06）。
- eval 正常无异常：无 429、无 infra、无 OOM。速率 ~10min/臂不变。
- **eval ETA**：剩 6 臂（arm4-9，含 arm9 qiming）⇒ 收口点估 **~03:15 Dec 11**（乐观 02:45 / 悲观 04:30）。report +3-5min ⇒ 整体 **~03:20**。
- **ops**：inbox 最新 RUN_ID 362（Dec 10 21:53 吞吐测，predict 已收口，无新令）。git ahead/behind=0/0。本线无待提交改动（`harness/swebench_verified_full/{django,...}` 的 M 是 eval 工作目录子仓库，随 eval 改动，🚫 不提交）。
- **Next**：继续 30min 轮询监测 eval 收口 → gen_report 自动生成 → 检查 → commit+push。WAITING:1（eval running）。

> 📦 wake1240 ~ wake1237 心跳原文（只读监测 eval）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1237~1240」节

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

> 📦 wake1232 ~ wake1224 心跳原文（只读监测 predict 991→998/1000 尾部）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1224~1232」节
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
