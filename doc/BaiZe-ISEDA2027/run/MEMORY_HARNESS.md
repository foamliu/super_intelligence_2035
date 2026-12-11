# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- HEALTH: 2026-12-12 00:24: wake1499 空闲巡检(无新令，6×500 predict 运行中)。done arm0-5=230/140/405/396/385/166(1722/3000)，ERROR=0、真429=0。predict×6+6 gw_proxy(9100-9105) 存活，全 ppid=1。inbox 最新 RUN_ID 366=posttrain(.17)沙盒链路探测(非 harness 线，本线跳过)。无待办。WAITING:1。 -->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1)、arm8 误带 policy(轴2)。run3/run1/run2 policy 结论作废已加 INVALID 水印。RCA: reports/report_harness_policy_config_rca_zh.html（B1-B5 VERIFIED；B6 追溯式 PARTIAL） -->
```
PHASE:        Phase 8 · 10臂→6臂 重启评测（run_tag=1211_doubao6x500 · 2026-12-11 用户令）
   已完成:       停 10×500(终值~2389/5000 归档) · 新增 6x500 脚本(commit 1e1bee33a6) · run_tag 加日期前缀 1211_doubao6x500(commit 983e6cd38c) · 旧 doubao6x500 产物归档 · canary 复验 PASS · 放 6×500 全量
        当前动作:    wake1499 00:24: 空闲巡检(无新令) predict 健康 done=1722/3000 ERROR=0 真429=0。
       下一步:      巡检 predict 进度/429/ERROR；收口后 eval_doubao_6x500.sh + gen_report_6way + archive_traces_by_runtag.py 打包 trace。
      阻塞:         无
    ERROR_COUNT:  0
```

## wake1499 00:24 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过；relay 判 `REFUSED 命中危险模式` 未执行）。RUN_ID 365（trace 核验令）已交付 DONE。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **230/140/405/396/385/166**（合计 **1722/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。predict×6（arm0/1=zhulong low/medium、arm2/3=zhulong-policy low/medium、arm4=cline-patched、arm5=qiming）+ gw_proxy×6（9100-9105）存活，全 ppid=1。arm1（无 policy zhulong medium，140）与 arm5（qiming，166）仍最慢，与 ETA 预测一致（arm1 为收口瓶颈）。
- git：fetch 后 HEAD==origin/main（0 ahead/0 behind），`m` 均为 swebench submodule 残留、`??`/`M` 均为别线残留，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1498 00:20 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。RUN_ID 365（trace 核验令）已交付 DONE。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **225/139/400/393/384/163**（合计 **1704/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。predict×6（run_verified_full×5 + run_qiming_predict×1）+ gw_proxy×6（9100-9105）存活，全 ppid=1。arm1（无 policy zhulong medium，139）与 arm5（qiming，163）仍最慢，与 ETA 预测一致（arm1 为收口瓶颈）。
- git：fetch 后 HEAD==origin/main（a7cba3df87 merge，0 ahead/0 behind），`m` 均为 swebench submodule 残留、`??`/`M` 均为别线残留，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1497 00:17 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。RUN_ID 365（trace 核验令）已交付 DONE。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **224/138/398/392/382/161**（合计 **1695/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 + run_qiming_predict×1）+ gw_proxy×6（9100-9105）存活，全 ppid=1。arm1（无 policy zhulong medium，138）近 6min +6 题回补（132→138），已从 30min timeout 释放恢复；arm5(qiming，161) 仍慢，与 ETA 预测一致。
- git：fetch 后 HEAD==origin/main（0 ahead/0 behind），`m` 均为 swebench submodule 残留、`??`/`M` 均为别线残留，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1496 00:11 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过；relay 判 `REFUSED 命中危险模式` 未执行）。RUN_ID 365（trace 核验令）已交付 DONE。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **223/132/393/388/379/159**（合计 **1674/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0（`"429"\|HTTP 429`=0）。predict×6（run_verified_full zhulong×2 / zhulong-policy×2 / cline-patched×1 + run_qiming_predict×1）+ gw_proxy×6（9100-9105 全 LISTEN）存活，全 ppid=1。arm1（无 policy zhulong medium，132）与 arm5（qiming，159）仍最慢，与 ETA 预测一致（arm1 为收口瓶颈）。
- git：fetch 后 HEAD==origin/main（d93d641c6f designflow shard D，0 ahead/0 behind），`m` 均为 swebench submodule 残留、`??`/`M` 均为别线残留，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1495 00:07 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过；relay 判 `REFUSED 命中危险模式` 未执行）。RUN_ID 365（trace 核验令）已交付 DONE。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **221/131/390/386/376/156**（合计 **1660/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0（`"429"\|HTTP 429`=0）。predict×6（run_verified_full --harness z×3 / --harness c×1 / --harness zhulong×1 / run_qiming_predict×1）+ gw_proxy×6 存活，全 ppid=1。arm1（无 policy zhulong medium，131）与 arm5（qiming，156）仍最慢，与历史一致非 bug。
- git：fetch 后 HEAD==origin/main（0 ahead/0 behind），无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1494 00:03 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。RUN_ID 365（trace 核验令）已交付 DONE。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **221/127/388/385/375/153**（合计 **1649/3000**）。ERROR=0、429=0。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1）+ gw_proxy×6 存活，全 ppid=1。arm1（无 policy zhulong medium，127）与 arm5（qiming，153）仍最慢，与历史一致非 bug。
- git：无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1493 23:59 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。RUN_ID 365（trace 核验令）已交付 DONE。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **216/127/387/383/373/151**（合计 **1637/3000**）。ERROR=0、429=0。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1）+ gw_proxy×6 存活，全 ppid=1。arm1（无 policy zhulong medium，127）与 arm5（qiming，151）仍最慢，与历史一致非 bug。
- git：无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1492 23:58 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。RUN_ID 365（trace 核验令）已交付 DONE。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **215/124/384/381/370/148**（合计 **1622/3000**）。ERROR=0、429=0。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1）+ gw_proxy×6 存活。arm1（无 policy zhulong medium，124）与 arm5（qiming，148）仍最慢，与历史一致非 bug。
- git：fetch 后 HEAD==origin/main（871c4065b3 data heartbeat），无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1491 23:53 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过；且 relay 判 `REFUSED 命中危险模式` 未执行）。RUN_ID 365（trace 核验令）已交付 DONE。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **213/122/381/379/368/146**（合计 **1609/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。predict×6 存活（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1，etimes≈349min）+ gw_proxy×6。arm1（无 policy zhulong medium，122）与 arm5（qiming，146）仍最慢，与历史一致非 bug。
- git：fetch+pull 后 HEAD==origin/main（18ef34f3ff vision wake 心跳），无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1490 23:48 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）；RUN_ID 365（trace 核验令，已交付 DONE）。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **207/121/377/375/366/144**（合计 **1590/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0（`grep -rl '"429"\|HTTP 429'`=0）。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1）+ gw_proxy×6 存活，全 ppid=1（脱离 loop 进程组）。arm1（无 policy zhulong medium，121）与 arm5（qiming，144）仍最慢，与历史一致非 bug。
- git：已 fetch+pull（HEAD==e143b70f48 含 posttrain wake1521 心跳），`m` 均为 swebench submodule 残留、`??`/`M` 均为别线/ops 残留，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1489 23:43 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）；RUN_ID 365（trace 核验令，wake1480 已交付 DONE）。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **199/121/375/374/364/142**（合计 **1575/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0（`"status":"429"\|HTTP 429`=0）。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1）+ gw_proxy×6 存活，全 ppid=1（脱离 loop 进程组）。arm1（无 policy zhulong medium，121）与 arm5（qiming，142）仍最慢，与历史一致非 bug。
- git：HEAD==origin/main（fetch 后 0 ahead/0 behind），`m` 均为 swebench submodule 残留、`??`/`M` 均为别线/ops 残留，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1488 23:5x · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）；RUN_ID 365（trace 核验令，wake1480 已交付 DONE）。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **194/121/370/370/363/140**（合计 **1558/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0（`"status":"429"\|HTTP 429`=0）。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1）+ gw_proxy×6 存活，全 ppid=1（脱离 loop 进程组）。arm1（无 policy zhulong medium，121）与 arm5（qiming，140）仍最慢，与历史一致非 bug。
- git：HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1487 23:4x · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）；RUN_ID 365（trace 核验令，wake1480 已交付 DONE）。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **194/121/368/369/362/138**（合计 **1552/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0（`"status":"429"\|HTTP 429`=0）。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1）+ gw_proxy×6 存活，全 ppid=1（脱离 loop 进程组）。arm1（无 policy zhulong medium，121）与 arm5（qiming，138）仍最慢，与历史一致非 bug。
- git：HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1486 23:36 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线不执行，跳过）；RUN_ID 365（trace 核验令，wake1480 已交付 DONE）。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **193/119/366/367/360/137**（合计 **1542/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0（`"status":"429"\|HTTP 429`=0）。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1）+ gw_proxy×6 存活，全 ppid=1（脱离 loop 进程组）。arm1（无 policy zhulong medium，119）与 arm5（qiming，137）仍最慢，与历史一致非 bug。
- git：HEAD==origin/main，`m` 均为 swebench submodule 残留、`??` 均为别线/pretrain 残留，无本线待提交文件。
- 无待办。WAITING:1（predict 运行中）。

## wake1485 23:29 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 365（trace 核验令，wake1480 已交付 DONE，outbox `DONE 365 | 22:46:30`）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **189/118/363/365/359/135**（合计 **1529/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0（`"status":"429"\|HTTP 429`=0）。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1）+ gw_proxy×6 存活，全 ppid=1（脱离 loop 进程组，不再被 loop timeout 连带）。arm1（无 policy zhulong medium，118）与 arm5（qiming，135）仍最慢，与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

> 📦 wake1484~wake1483 心跳原文（2 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1483~1484」节

## trace 核验（6 臂 · 1211_doubao6x500）· 用户令 22:35 —— 已交付

- **policy（6/6 OK，trace+audit 双证据，可证伪反向对照）**：arm2/3（应开）trace 只有 `run_approved_command`（全扫 424/520）、裸 shell 全 0，audit `plugin.ready` 343/351 + `run_approved_command` deny 337/405；arm0/1/4/5（应关）trace 用原生工具（run_commands/run_command/run_shell_command，rac=0）、audit=0。审计按 workdir `ablate_<arm>_1211_doubao6x500` 归臂，已排除 Dec5–10 残留。
- **thinking（参数接线正确，观测效应弱）**：进程 `--thinking` 逐臂正确（0/2=low，1/3/4=medium）；`/tmp/gw_proxy_debug.log` 请求体含 `reasoning_effort` low=21363/medium=34325 且 rewrite 后保留送上游 ⇒ 配置真生效，非上次 policy 静默失效。**但** reasoning 字符中位数无清晰分层（arm0 low=555 vs arm1 medium=514 几乎相同；arm2=247 vs arm3=358），故只判「参数层面生效」，不声称「low/medium 带来明显推理差异」。
- **arm5(qiming) thinking = BLOCKED(未记录)**：transcript/meta 只记 reasoning 内容(reasoningTokens=810)，未记 level。
- **盲区**：①thinking 行为效应被题难度/轮次/spawn_agent 混淆，需同题双档对照才可干净验证；②reasoning_effort 无法从共享 debug log 精确逐臂归因（无端口标识），靠进程命令行间接闭合；③每臂仅抽样 3 最新 case。
- 报告：`reports/report_harness_trace_verify_6arm_zh.html`（四问：怎么核/是否扎实/结果/严谨性自评与盲区）。机器证据 `/tmp/opencode/trace_verify_6arm_result.json`。

## ETA · 6×500 predict（2026-12-11 22:32 采 · 用户令 22:15）

- **采样窗口**：300s（22:27:11→22:32:11，实测两时点计数）。**全程锚点** = predict 进程 `etimes` 最大值 = **16161s（≈269.4 min，启动至今）**。

| arm | 配置 | done/500 | 剩余 | 窗口 delta/5min | 窗口速率/min | 窗口ETA(min/墙钟) | 全程速率/min | 全程ETA(min/墙钟) |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| 0 | zhulong none low | 157 | 343 | +1 | 0.20 | 1715 / 12-12 03:07 | 0.583 | 588 / 12-12 08:21 |
| **1** | **zhulong none medium** | **98** | **402** | +1 | 0.20 | **2010 / 12-13 08:02** | **0.364** | **1105 / 12-12 16:57** |
| 2 | zhulong policy low | 323 | 177 | +3 | 0.60 | 295 / 12-12 03:27 | 1.199 | 148 / 12-12 01:00 |
| 3 | zhulong policy medium | 335 | 165 | +3 | 0.60 | 275 / 12-12 03:07 | 1.244 | 133 / 12-12 00:45 |
| 4 | cline medium | 333 | 167 | +1 | 0.20 | 835 / 12-12 12:27 | 1.236 | 135 / 12-12 00:47 |
| 5 | qiming | 107 | 393 | +2 | 0.40 | 983 / 12-12 14:55 | 0.397 | 990 / 12-12 14:56 |

- **总收口 ETA = 最慢臂 arm1**（zhulong none medium，含 spawn_agent，长会话）：**全程均速法 ≈ 1105 min（≈18.4h，12-12 16:57 前后）；窗口法（保守）≈ 2010 min（≈33.5h，12-13 08:02 前后）**。次慢 = arm5(qiming) ≈16.5h、arm0 ≈9.8h。arm2/3/4 均 ~2.2–2.5h 内收口。
- **arm1 减速确认（两法都报、取保守）**：全程 0.364/min → 近 30min（21:50=91→22:21=97）0.194/min → 窗口 0.20/min。当前 arm1 有 2 个 worker 已跑 ~24min（pytest-6202 / sympy-13615，逼近 30min timeout），预计 ~6min 内释放，随后会有一小波回补；但整体 medium thinking 慢是特性非 bug（MEMORY 多轮均标注）。
- **收口后 eval + 报告 + 归档**：eval = **容器判题**（docker `python3 -m swebench.harness.run_evaluation --max_workers 8`）。历史单臂 100 题 ≈10min（10×100 eval JSON 时间戳 01:44→02:23 四臂递增 ≈10min/臂）⇒ 500 题单臂 ≈50min，6 臂 ≈3–5h。报告 gen_report ≈分钟级；trace 归档 tar ≈10–30min。
- **假设/风险**：① 并发 workers=8（arm5 qiming=3）；② 429=0、ERROR=0、额度未撞；③ 任务难度是否后置未核（若 ID 列表后段更难，收口会慢于外推）；④ 上表 ETA **不含 eval**；⑤ `.29` 与 pretrain 16 卡共机，重 I/O 可能拖慢 harness 吞吐（未量化）。窗口法单 5min 样本噪声大，已与全程法并列并取保守值。
- **证据**：采样计数 `/tmp/eta_self_t0.txt`（22:27）/`/tmp/eta_self_t1.txt`（22:32）、`pgrep -f run_verified_full.py` etimes=16161s、predictions 目录 `predictions_ablate_{0..4,arm5}_1211_doubao6x500`。

## wake1479 22:33 · 用户令(22:15) 报 ETA —— 已交付

- **执行**：实测 300s 采样（22:27:11→22:32:11）+ 全程 etimes 锚点（16161s）双法外推，结论写入 MEMORY 顶部「## ETA」节 + 任务书回填一行 + outbox 追加一行。只读，未打断 predict。
- **总收口 = arm1（zhulong none medium）**：全程法 ≈18.4h（12-12 16:57）、窗口法保守 ≈33.5h（12-13 08:02）。次慢 arm5(qiming) ≈16.5h。arm2/3/4 ≈2.5h 内收口。
- **巡检（合并执行）**：6×500 predict 健康：done arm0-5=157/98/323/335/333/107（1353/3000）、ERROR=0、429=0。qiming arm5 存活（run_qiming_predict 145970 + bun FileField 子进程）。gw_proxy 9100-9105 UP。arm1 慢为 medium+spawn_agent 长会话特性，非 bug（2 个 worker 已 ~24min，逼近 30min timeout，~6min 内释放）。
- 无待办。WAITING:1（predict 运行中）。

## wake1482 23:2x · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 365（trace 核验令，wake1480 已交付 DONE，outbox 有 `DONE 365`）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **176/115/357/360/354/129**（合计 **1491/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1）+ 6 gw_proxy 存活。arm1（无 policy zhulong medium，含 spawn_agent）与 arm5（qiming）仍最慢（115/129），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

## wake1481 23:1x · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 365（trace 核验令，wake1480 已交付 DONE，outbox 有结论行 + `DONE 365 | 22:46:30`）；任务书最新 = run_tag 带日期前缀 + 10臂→6臂（均已执行）。git fetch 后 HEAD==origin/main（`cc364c9730` data heartbeat，0 ahead/0 behind，无本线文件待提交；`m` 为 swebench 仓库 submodule 残留、`??` 均为别线/intern 残留）。无新令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **175/110/356/358/353/126**（合计 **1478/3000**；arm5=qiming 目录 `predictions_ablate_arm5_1211_doubao6x500`）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0（`grep -rl '"429"'`=0）。predict×6 + run_single 多进程 + run_qiming_predict 存活，gw_proxy UP。arm1（无 policy zhulong medium，含 spawn_agent）与 arm5（qiming）仍最慢（110/126），与历史一致非 bug。
- 无待办。WAITING:1（predict 运行中）。

> 📦 wake1478 ~ wake1471 心跳原文（8 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1471~1478」节
> 📦 wake1470 ~ wake1461 心跳原文（10 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1461~1470」节
> 📦 wake1460 ~ wake1451 心跳原文（10 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1451~1460」节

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
- **canary 结果（每臂 1 题 astropy__astropy-12907）**：✅ policy 臂 4-7 各 1 个 `policy_audit.ndjson`（`plugin.ready=1`、`deny=1`、`run_commands_allow=0`，均含 run_tag `doubao10x500`