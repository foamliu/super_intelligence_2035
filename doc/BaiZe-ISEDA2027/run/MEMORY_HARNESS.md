# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- HEALTH: 2026-12-11 09:14: 空闲巡检（无新令）。gate=PARTIAL（B6 追溯式）不变；任务书 f429e12b15 已闭合；inbox RUN_ID=362 DONE；无在跑 harness predict/eval/report（全 1000/1000 已收口）。⚠️ 并发 opencode 会话 PID 1310459（非本 loop 子进程，etime≈16h57m，Sl+）仍在跑，当前派子进程 find 全盘找 qiming session/transcript。非本 loop 产出，🚫 不 commit 其 in-flight 文件、不 kill；只读观察。无待办。WAITING:1=等用户令。 -->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1,缺 CLINE_REQUIRED_PLUGINS)、arm8 误带 policy(轴2)。run3/run1/run2 的 policy 结论全部作废，已加 INVALID 水印。以 10×100 修复后重跑为准。RCA: reports/report_harness_policy_config_rca_zh.html（policy 根因/修复/验证 B1-B5 已 VERIFIED；机制⑤ config hash 为追溯式，见 policy_evidence_10x100.json B6） -->
```
PHASE:        Phase 5 · 10×100 全链路闭环 (predict 1000 + eval 1000 + 10way 报告生成) + policy修复 B1-B5 VERIFIED / gate=PARTIAL(B6)
已完成:       Step1 kill · Step2 policy fix · Step3 predict 1000/1000 · RCA v1/v2/v3 · 防再犯①-⑤(⑤config hash追溯式) · B1-B5全绿+B6 PARTIAL · B4 case级负例 · eval 10臂全收口 · 10way报告
 当前动作:     wake1330 09:14: 空闲巡检（无新令）；并发会话 1310459 仍在跑（现 find 全盘找 qiming session），仅观察不干预。
 下一步:       待用户下一令（B6 launch-time config hash 绑定缺口已如实记录，供用户裁定是否需补跑）
 阻塞:         无（B6 为追溯式 config hash，非阻塞数据正确性）
 ERROR_COUNT:  0
```

## wake1330 09:14 · 空闲巡检（无新令，与 wake1329 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps` 过滤 `run_verified_full`/`run_single.py`/`run_harness`/`eval_doubao_10x100`/`gen_report_10way`/`run_qiming` 全空，仅 pretrain 线 + hub daemon + gw_proxy）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式唯一未闭合）不变。
- ⚠️ 并发会话 `PID 1310459`（etime≈16h57m，Sl+ 仍在跑）当前派子进程 `3611720`（ppid 1310459）执行 `find /nas_train/app.e0031982 /nasdata /tmp /dev/shm ... -path "*qiming*"` 全盘找 qiming session/transcript。非本 loop 产出 ⇒ 🚫 不 commit 其 in-flight 文件、🚫 不 kill；仅记录，待其自然收口。
- 无待办。WAITING:1（等用户令）。

## wake1329 09:1x · 空闲巡检（无新令，与 wake1328 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps` 过滤仅 pretrain 线，非本线）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式唯一未闭合）不变。
- ⚠️ 并发会话 `PID 1310459`（etime 16h52m，状态 Sl+ 仍在跑）于 **09:10 又重写** `reports/report_harness_10way_doubao_pro_100_zh.html`（mtime 09:10，体积 8767B，与 09:05 同框架）。`report_harness_policy_config_rca_zh.html`（02:15）未动。非本 loop 产出 ⇒ 🚫 不 commit 其 in-flight 文件、🚫 不 kill；仅记录，待其自然收口。
- 无待办。WAITING:1（等用户令）。

## wake1328 09:0x · 空闲巡检（无新令）+ 并发会话 1310459 重写 10way 报告

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps -eo` 过滤 `run_verified_full`/`run_single.py`/`run_harness`/`eval_doubao`/`gen_report_10way`/`run_qiming` 全空，仅 pretrain 线 + gw_proxy + hub daemon）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式唯一未闭合）不变。
- ⚠️ 并发会话 `PID 1310459`（etime 16h47m，状态 S 仍在跑）于 **09:05 重写** `reports/report_harness_10way_doubao_pro_100_zh.html`：mtime 09:05，体积 20232B→**8767B**，`git diff` = 158 行（13+/145-），内容改为「Paul Liu / flask5014_9trace / tar.gz.sha256 校验」框架，**非本 loop 原 10way 报告口径**。`reports/report_harness_policy_config_rca_zh.html`（02:15）未动。非本 loop 产出 ⇒ 🚫 不 commit 其 in-flight 文件、🚫 不 kill（疑似运维手动会话）；仅记录，待其自然收口。
- 无待办。WAITING:1（等用户令）。

## wake1327 08:5x · 空闲巡检（无新令）+ 记录并发会话 1310459 改本线文件

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps` 过滤 `run_verified_full`/`run_single.py`/`eval_doubao`/`gen_report_10way`/`run_qiming` 全空，仅 pretrain 线 + gw_proxy + hub daemon）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式唯一未闭合）不变。
- ⚠️ 发现**并发 opencode 会话 `PID 1310459`**（`opencode -s ses_dbab9add5ffeRlz3TJ66qv4sEF --auto`，ppid=`2309058`=-bash，**非本 loop 子进程**，etime≈16min，状态 S 仍在跑）：正在改本线文件 `gen_report_10way_doubao_pro_100.py`（08:52/08:54 仍在变）、`harness/reports/ablation_10way_doubao_pro_100_summary.json`、`reports/report_harness_10way_doubao_pro_100_zh.html`，并产/删了 `flask5014_9trace_zhulong_cline_doubao10x100.tar.gz`（08:36 建，178KB，sha256 `6be55801...`）+ manifest.json（现 ls exit=2 已删）。非本 loop 产出 ⇒ 🚫 不 commit 其 in-flight 文件、🚫 不 kill（可能是运维手动会话）；仅记录，待其自然收口。本 loop 不干预。
- 无待办。WAITING:1（等用户令）。

## wake1326 08:37 · 空闲巡检（无新令，与 wake1325 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps -eo` 过滤 `run_verified_full`/`run_single.py`/`run_harness`/`eval_doubao_10x100`/`gen_report_10way`/`run_qiming`/`doubao` 全空，仅 pretrain 线）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0，HEAD=`f77e6e7373` pretrain 线心跳）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式唯一未闭合；B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告已生成）。
- 无待办。WAITING:1（等用户令）。

## wake1325 08:30 · 空闲巡检（无新令，与 wake1324 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps -eo` 过滤 `run_verified_full`/`run_single.py`/`run_harness`/`eval_doubao_10x100`/`gen_report_10way`/`run_qiming`/`doubao` 全空，仅 pretrain 线）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0，HEAD=`c521c0b389` pretrain 线心跳）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式唯一未闭合；B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告已生成）。
- 发现 `report_harness_10way_doubao_pro_100_zh.html` 与 `harness/reports/ablation_10way_doubao_pro_100_summary.json` 于 08:28:35 被重生成：`git diff` 仅 `generated` 时间戳 03:28→08:28 一处变化（dedup 1000/1000、10 臂 resolved 数值全部一致）。无在跑 gen_report 进程、无 cron/哨兵触发（sentinel 只做 loop/gw_proxy 自愈），来源未明，疑前轮 wake 残留重跑。数值口径不变，本轮仅提交该时间戳更新，保持 worktree 干净。
- 无待办。WAITING:1（等用户令）。

## wake1324 08:26 · 空闲巡检（无新令，与 wake1323 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps -eo` 过滤 `run_verified_full`/`run_single.py`/`run_harness`/`eval_doubao_10x100`/`gen_report_10way`/`run_qiming`/`doubao` 全空，仅 pretrain 线）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch/pull 后 HEAD==origin/main（ahead/behind=0/0，HEAD=`426a1aa3ee` data 线心跳）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式唯一未闭合；B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告已生成）。
- 无待办。WAITING:1（等用户令）。

## wake1323 08:25 · 空闲巡检（无新令，与 wake1322 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps -eo` 过滤仅 pretrain 线 + 一个 12-10 残留的 qiming find 子进程已结；非本线）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0，HEAD=`3bc3adc379` data 线心跳）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式唯一未闭合；B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告已生成）。
- 无待办。WAITING:1（等用户令）。

## wake1322 08:18 · 空闲巡检（无新令，与 wake1321 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps -eo` 过滤仅 pretrain 线 + hub daemon + gw_proxy，非本线）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0，HEAD=`5a38dbcedd` data 线心跳）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式唯一未闭合；B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告已生成）。报告已落盘：`reports/report_harness_policy_config_rca_zh.html`(02:15) + `reports/report_harness_10way_doubao_pro_100_zh.html`(03:28)。
- 无待办。WAITING:1（等用户令）。

## wake1321 08:15 · 空闲巡检（无新令，与 wake1320 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps -eo` 过滤仅 pretrain 线 pretrain_launcher，非本线）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0，HEAD=`639733a018` data 线心跳）。`policy_evidence_10x100.json` gate_status=PARTIAL（generated 12-11 03:54:50；B6 追溯式唯一未闭合项；B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告已生成）。
- 无待办。WAITING:1（等用户令）。

## wake1320 08:10 · 空闲巡检（无新令，与 wake1319 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps -eo` 过滤仅 pretrain 线 pretrain_launcher，非本线）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0，HEAD=`3305b469e7` 本线 wake1319）。`policy_evidence_10x100.json` gate_status=PARTIAL（generated 12-11 03:54:50；B6 追溯式唯一未闭合项；B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告已生成）。
- 无待办。WAITING:1（等用户令）。

## wake1319 08:07 · 空闲巡检（无新令，与 wake1318 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps -eo` 过滤仅剩 pretrain 线 pretrain_launcher，非本线）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0，HEAD=`347ee273a6`）。`policy_evidence_10x100.json` gate_status=PARTIAL（generated 12-11 03:54:50；B6 追溯式唯一未闭合项；B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告已生成）。
- 无待办。WAITING:1（等用户令）。

## wake1318 08:03 · 空闲巡检（无新令，与 wake1317 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps -eo` 过滤 `doubao/predict/10x100/run_single/run_verified/run_harness/eval_doubao/gen_report_10way/qiming` 全空）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0）。`policy_evidence_10x100.json` gate_status=PARTIAL（generated 12-11 03:54:50；B6 追溯式唯一未闭合项；B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告已生成）。
- 无待办。WAITING:1（等用户令）。

## wake1317 08:00 · 空闲巡检（无新令，与 wake1316 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps -eo` 过滤 `doubao/predict/10x100/run_single/run_verified/run_harness/eval_doubao/gen_report_10way/qiming` 全空）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch/pull 后 HEAD==origin/main（ahead/behind=0/0，HEAD=`2f18896c4d` designflow shardB 非本线）。`policy_evidence_10x100.json` gate_status=PARTIAL（generated 12-11 03:54:50；B6 追溯式唯一未闭合项；B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告已生成）。
- 无待办。WAITING:1（等用户令）。

## wake1316 07:54 · 空闲巡检（无新令，与 wake1315 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（ps 仅 loop 自身 `2453600`）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0，HEAD=`6f48c429a4` 本线 wake1315 心跳）。`policy_evidence_10x100.json` gate_status=PARTIAL（generated 12-11 03:54:50；B6 追溯式唯一未闭合项；B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告已生成）。
- 无待办。WAITING:1（等用户令）。

## wake1315 07:51 · 空闲巡检（无新令，与 wake1314 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（ps 过滤 run_verified_full/run_single.py/run_harness/eval_doubao_10x100/gen_report_10way/run_qiming 全空，仅 loop 自身 + hub daemon + gw_proxy + pretrain 线非本线）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0，HEAD=`8c4031aea4` pretrain #349031 心跳非本线）。`policy_evidence_10x100.json` gate_status=PARTIAL（generated 12-11 03:54:50；B6 追溯式唯一未闭合项；B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告已生成）。
- 无待办。WAITING:1（等用户令）。

## wake1313 07:43 · 空闲巡检（无新令，与 wake1312 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（ps 过滤 run_verified_full/run_single.py/run_harness/eval_doubao_10x100/gen_report_10way/run_qiming 全空，仅 loop 自身 `2453600`）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0，HEAD=`ad7b502f1b` pretrain 心跳非本线）。`policy_evidence_10x100.json` gate_status=PARTIAL（generated 12-11 03:54:50；B6 追溯式唯一未闭合项；B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告已生成）。
- 无待办。WAITING:1（等用户令）。

## wake1314 07:47 · 空闲巡检（无新令）+ 体积归档

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（ps 过滤 run_verified_full/run_single.py/run_harness/eval_doubao_10x100/gen_report_10way/run_qiming 全空，仅 loop 自身 `2453600` + hub daemon + gw_proxy + pretrain 线非本线）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0，HEAD=`f576c99121` 本线 wake1313 心跳）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式唯一未闭合项；B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告已生成）。
- 体积维护：将 wake1303~1312（10 条纯空闲巡检）原文括进 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1303~1312」节，MEMORY 30KB→~25KB。关键结论（wake1313 为最近一次巡检）保留正文。
- 无待办。WAITING:1（等用户令）。

> 📦 wake1312~1303 心跳原文（空闲巡检）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1303~1312」节

> 📦 wake1302 心跳原文（空闲巡检 + 体积归档）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1287~1301」节

## wake1302 06:57 · 空闲巡检（无新令，与 wake1301 同态）+ 体积归档

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（ps 过滤 run_verified_full/run_single.py/run_harness/eval_doubao_10x100/gen_report_10way/run_qiming 全空，仅 pretrain 线进程）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费）；git fetch 后 HEAD `32dd8a7ffd`，ahead 1 = `32dd8a7ffd pretrain #329000`（pretrain 线心跳，仅改 MEMORY_PRETRAIN_2B.md，非本线，🚫 不 push）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式唯一未闭合项，B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告生成不变）。
- **体积维护**：MEMORY 30KB 逼近 32KB 上限 → 把 wake1287~1301（15 条纯「空闲巡检无新令」冗余）原文搬进 `ARCHIVE_OPERATOR_HARNESS.md`「归档 2026-12-11 wake1287~1301」节，MEMORY 降至 ~18KB。关键结论（wake1254 eval 终值 / wake1259 降 gate / wake1284-85 水印修复）保留正文。
- 无待办。WAITING:1（等用户令）。

> 📦 wake1301 ~ wake1287 心跳原文（空闲巡检，无新令）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1287~1301」节


## wake1286 05:46 · 空闲巡检（无新令）+ 体积归档

- 只读巡检：无在跑 harness predict/eval/report 进程（`ps -eo` 过滤 `run_verified_full`/`run_single.py`/`run_harness`/`eval_doubao_10x100`/`gen_report_10way`/`run_qiming` 全空；ps 内 `pretrain_launcher`/`eval-interval` 均为 pretrain 线，非本线）。ops inbox 最新仍 RUN_ID 362（吞吐测，outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书 `git log` 最新仍 `f429e12b15`（22:0x 令，已消费）；git fetch/pull 后 HEAD==origin/main（ahead/behind=0/0）。无新运维令。
- `policy_evidence_10x100.json` gate_status=PARTIAL（B6 config hash 追溯式唯一未闭合项），B1-B5 全绿、B4 case负例 ABORT、每臂 100/100、eval 10 臂全收口均不变。与 MEMORY 一致。
- **体积维护**：MEMORY 逼近 32KB 上限（26 条 wake，其中 18 条「空闲巡检无新令」纯冗余）→ 已把 wake1266~1283 原文搬进 `ARCHIVE_OPERATOR_HARNESS.md`「归档 2026-12-11 wake1266~1283」节，MEMORY 32KB→20KB。关键结论（wake1285/1284 水印修复、wake1259 降 gate、wake1254 eval 终值、wake1236 B4+VERIFIED）保留在正文。
- 无待办。WAITING:1（等用户令）。

## wake1285 05:36 · 巡检发现 5 个 policy-label 报告缺 INVALID 水印，补齐

- 巡检发现：MEMORY ⚠️ 行声称「run3/run1/run2 的 policy 结论全部作废，已加 INVALID 水印」，与实际不符——实仅 run3(200) 与 `reports/..._100_2run_zh.html`（两轮汇总）2 文件带水印，另有 5 个 policy-label 报告无 INVALID 水印（用户 18:5x 令「旧报告顶部加 INVALID 水印」未完全落实）：
  1. `run/reports/report_harness_9way_ablation_run2_v3_zh.html`
  2. `reports/report_harness_9way_ablation_100_zh.html`（run1）
  3. `reports/report_harness_9way_ablation_100_run2_zh.html`（run2 v2）
  4. `reports/report_harness_9way_ablation_run2_v3_zh.html`（run2 v3 副本）
  5. `reports/report_harness_policy_ablation_analysis_zh.html`（Policy 引擎消融分析，纯 policy 结论，最危险）
- 修复：按 run3 同款水印补齐——`<title>` 前缀 `⚠️ INVALID — ` + `<head>` 末尾注入 `.invalid-watermark` CSS + `<body>` 后注入红色 banner（RCA 链接 + 数据只读声明）；原始内容一字未删（只增不改）。
- 复核：无新用户令（inbox RUN_ID 362 已消费；任务书 f429e12b15 已消费）；无在跑 predict/eval 进程；HEAD==origin/main。`policy_evidence_10x100.json` gate=PARTIAL（B6 追溯式）不变。
- 落盘：本次仅提交上述 5 报告文件（`git add -- <path>`）。WAITING:1（等用户令）。

## wake1284 05:33 · 修复被跨线 auto-commit 覆盖的 run3 报告 INVALID 水印

- 巡检发现：`run/reports/report_harness_9way_200_run3_zh.html` 的 INVALID 水印缺失（`grep -c 'INVALID / 待重跑'`=0）。根因：`1a8ad96810`（author=posttrain agent，msg="vision auto-commit 2026-12-10 19:31:20"）用陈旧工作副本把 harness wake1200（`375d48dcb5` 18:40）刚加的 INVALID 水印回滚（该文件 20→1 行净删），是 AGENTS.md「防覆盖」事故的再现。
- 修复：`git checkout 375d48dcb5 -- doc/BaiZe-ISEDA2027/run/reports/report_harness_9way_200_run3_zh.html` 恢复水印版；已核 `<title>⚠️ INVALID…` 与 `INVALID / 待重跑` banner 均回归。2run 报告水印完好（未受影响）。
- 复核：无新用户令（inbox RUN_ID 362 已消费；任务书 f429e12b15 已消费）；无在跑 predict/eval 进程；HEAD==origin/main。`policy_evidence_10x100.json` gate=PARTIAL（B6 追溯式）不变。
- 落盘：本次仅提交 run3 报告 1 文件（`git add -- <path>`）。WAITING:1（等用户令）。

> 📦 wake1283 ~ wake1266 心跳原文（空闲巡检，无新令）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1266~1283」节

## wake1259 03:54 · 巡检发现 gate 矛盾 → 降 gate VERIFIED→PARTIAL（B6）

- **发现**：`policy_evidence_10x100.json` `gate_status=VERIFIED` 但 `evidence.B6_config_hash.verdict=PARTIAL`（config hash 机制 21:46 落地晚于 predict launch 17:48，manifest 22:12 事后补写，非 launch-time 绑定）。这直接违反用户 22:0x 令 C 闸门「B1-B6 全绿 + case负例 ABORT + 每臂100 才可写 VERIFIED；否则保持 PARTIAL」。
- **处置**：已把 `gate_status` 由 VERIFIED 降为 PARTIAL，`gate_reason`/`reverified_at` 如实改写（B1-B5 全绿、B4 case负例 ABORT、每臂 100/100、eval 10臂全收口、dedup 1000/1000 unique 均不变；唯一未闭合=B6 launch-time config hash 绑定）。MEMORY 顶部 HEALTH/PHASE 同步改 PARTIAL。
- **10×100 数据本身闭环不变**：predict 1000/1000、eval 10臂全收口（resolved 55/63/52/59/56/60/54/59/59/37、infra 全 0）、10way 报告已生成。policy_audit arm0-3/8/9 无 policy、arm4-7 ready=100 deny>0。
- **ops**：inbox 仍 RUN_ID 362（吞吐测，已消费），无新令。git ahead/behind=0/0（fetch 后）。
- **Next**：commit+push 本线文件（policy_evidence_10x100.json + MEMORY_HARNESS.md）→ 待用户下一令。WAITING:1。

## wake1254 03:28 · eval ALL DONE（10 臂全收口）→ 10way 报告生成 → commit

- **eval 终值**（10 臂全收口，03:28:01）：arm0-9 resolved = **55/63/52/59/56/60/54/59/59/37**（zhulong×8 + cline-patched + qiming），failed 45/37/48/41/44/40/46/41/41/63，**infra 全 0**。
- **10way 报告**（03:28:03 自动生成，rc=0）：`reports/report_harness_10way_doubao_pro_100_zh.html`（20232B）+ `harness/reports/ablation_10way_doubao_pro_100_summary.json`（373704B）。dedup `1000/1000 unique, dup=0`。排序：arm1 63.0% > arm5 60.0% > arm3=arm7=arm8 59.0% > arm4 56.0% > arm0 55.0% > arm6 54.0% > arm2 52.0% > arm9(qiming) 37.0%。
- **policy_audit 复核**（gate=VERIFIED 不变）：arm0-3 / arm8 / arm9 **无 audit 文件**（无 policy ✓）；arm4-7 `files=100 plugin_ready=100 deny=83/119/83/115`（policy 生效 ✓）。deny_rc/allow_rc 全 0（run_commands 无黑洞）。
- **arm9 核对**（wake1253 遗留）：swebench 显示 "Running 99 instances" 但 merged=100 唯一 ID；最终 results.json "Total instances: 100"、parse `all_ids_file`=100 ⇒ n=100 一致。**2 例无 report.json** = `psf__requests-1766`（空 patch，ability fail）+ `sphinx-doc__sphinx-10449`（Patch Apply Failed，ability fail），均按 **failed** 计数，**非 infra**，无需重跑。
- **McNemar**：arm0-8 vs arm8(gold) 全 **不显著**（p≥0.14，policy/compaction/thinking 对 zhulong 无显著增益）；arm9(qiming) vs 各臂全 **显著**（p<0.0015，qiming 显著更弱 37%）。负结果如实落报告。
- **22:0x 用户令（报 ETA + 正确性验证证据）**：全部闭环。`policy_evidence_10x100.json` gate=VERIFIED，本轮更新 `reverified_at`+`eval_eta_current`=ALL DONE。
- **ops**：inbox 最新 RUN_ID 362（吞吐测，只读，无新令）。git ahead/behind=0/0。本线待提交 = MEMORY_HARNESS.md + policy_evidence_10x100.json + 2 个报告产物。`harness/swebench_verified_full/{django,...}` 的 `m` 是 eval 子仓库改动，🚫 不提交。
- **Next**：commit+push 本线文件 → 待用户下一令。WAITING:1（等用户令）。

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
