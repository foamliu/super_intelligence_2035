# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- HEALTH: 2026-12-12 01:53: wake1519 空闲巡检(无新令，6×500 predict 运行中)。done arm0-5=263/182/474/454/432/229(2034/3000)，ERROR=0、429=0。predict×6(ppid=1)+gw_proxy×6(ppid=1)存活。inbox 最新 RUN_ID 366=posttrain(.17)沙盒链路探测(非 harness 线，跳过)。无待办。WAITING:1。 -->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1)、arm8 误带 policy(轴2)。run3/run1/run2 policy 结论作废已加 INVALID 水印。RCA: reports/report_harness_policy_config_rca_zh.html（B1-B5 VERIFIED；B6 追溯式 PARTIAL） -->
```
PHASE:        Phase 8 · 10臂→6臂 重启评测（run_tag=1211_doubao6x500 · 2026-12-11 用户令）
    已完成:       停 10×500 · 新增 6x500 脚本 · run_tag 加日期前缀 · canary 复验 PASS · 放 6×500 全量 · 12-10/12-11 已交付令归档
        当前动作:    wake1519 01:53: 空闲巡检(无新令) predict 健康 done=2034/3000 ERROR=0。
        下一步:      巡检 predict 进度；收口后 eval_doubao_6x500.sh + gen_report_6way + archive_traces_by_runtag.py 打包 trace。
        阻塞:         无
    ERROR_COUNT:  0
```

## wake1519 01:53 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **263/182/474/454/432/229**（合计 **2034/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。较 wake1518（2021）+13。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1，全 ppid=1）+ gw_proxy×6（ppid=1）存活。arm2 已 474/500 近收口，arm3 454、arm4 432；arm1（无 policy zhulong medium，182）与 arm5（qiming，229）仍最慢，为收口瓶颈（与 ETA 预测一致）。
- git：HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1518 01:49 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **262/182/471/451/430/225**（合计 **2021/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。较 wake1517（2009）+12。predict×6（5 个 --workers + run_qiming_predict×1，全 ppid=1）+ gw_proxy×6（ppid=1）存活。arm2 已 471/500 近收口，arm3 451、arm4 430；arm1（无 policy zhulong medium，182）与 arm5（qiming，225）仍最慢，为收口瓶颈（与 ETA 预测一致）。
- git：HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1517 01:47 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **261/180/468/449/428/223**（合计 **2009/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。较 wake1516（1996）+13。predict×6（run_verified_full×5 + run_qiming_predict×1，全 ppid=1）+ gw_proxy×6（ppid=1）存活。arm2 已 468/500 近收口，arm3 449、arm4 428；arm1（无 policy zhulong medium，180）与 arm5（qiming，223）仍最慢，为收口瓶颈（与 ETA 预测一致）。注：arm5 目录名为 `predictions_ablate_arm5_...`（带 `arm` 前缀，与 arm0-4 的 `_0_`…`_4_` 命名不一致，巡检脚本需按 arm5 特判）。
- git：HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1516 01:40 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **261/179/463/446/428/219**（合计 **1996/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。较 wake1515（1989）+7。predict×6（run_verified_full×5 + run_qiming_predict×1，全 ppid=1，CPU 0.0–0.6%、RSS 28–45MB）+ gw_proxy×6（ppid=1）存活。arm2/3 已近收口（463/446）；arm1（无 policy zhulong medium，179）与 arm5（qiming，219）仍最慢，为收口瓶颈（与 ETA 预测一致）。
- git：HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1515 01:38 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **261/179/462/444/427/216**（合计 **1989/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。较 wake1514（1975）+14。predict×6（run_verified_full×5 + run_qiming_predict×1，全 ppid=1，CPU 0.0–0.6%、RSS 22–45MB）+ gw_proxy×6（ppid=1）存活。arm2 已 462/500 近收口，arm3/4 亦 444/427 接近；arm1（无 policy zhulong medium，179）与 arm5（qiming，216）仍最慢，为收口瓶颈（与 ETA 预测一致）。
- git：HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1514 01:31 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **259/177/458/441/426/214**（合计 **1975/3000**）。ERROR=0、429=0。较 wake1513（1950）+25。predict×6（run_verified_full×5 + run_qiming_predict×1，全 ppid=1，CPU 0.0%、RSS 37–44MB）+ gw_proxy×6（ppid=1，CPU 0.1–0.8%、RSS 21–35MB）存活。arm1（无 policy zhulong medium，177）与 arm5（qiming，214）仍最慢，为收口瓶颈（与 ETA 预测一致）。arm2/3/4 已近收口（458/441/426）。
- git：HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1513 01:27 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **259/170/451/436/423/211**（合计 **1950/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）。较 wake1512（1939）+11。predict×6（zhulong×3 / cline-patched×1 / run_qiming_predict×1 / 另有 1 个 --workers 8 主进程，全 ppid=1）+ gw_proxy×6（全 ppid=1）存活。arm1（无 policy zhulong medium，170）与 arm5（qiming，211）仍最慢，为收口瓶颈。arm2/3/4 已近收口（451/436/423）。
- git：HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1512 01:24 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **257/168/449/434/422/209**（合计 **1939/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）。较 wake1511（1925）+14。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1，全 ppid=1）存活。arm1（无 policy zhulong medium，168）与 arm5（qiming，209）仍最慢，为收口瓶颈（与 ETA 预测一致）。arm2/3/4 已近收口（449/434/422）。
- git：HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1511 01:20 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。RUN_ID 365（trace 核验）已交付 DONE。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **256/167/446/432/421/203**（合计 **1925/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）。较 wake1510（1914）+11。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1，全 ppid=1，CPU 0.0–0.7%、RSS≈34MB）+ gw_proxy×6（全 ppid=1）存活。arm1（无 policy zhulong medium，167）与 arm5（qiming，203）仍最慢，为收口瓶颈（与 ETA 预测一致）。arm2/3/4 已近收口（446/432/421）。
- git：pull 后 HEAD==origin/main（fast-forward 1 提交 = designflow daily，非本线）。无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1510 01:16 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **256/164/444/431/418/201**（合计 **1914/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）。较 wake1509（1894）+20。predict×6（zhulong×2 / zhulong-policy×2 / cline-patched×1 / run_qiming_predict×1，全 ppid=1）+ gw_proxy×6（9100-9105 全 LISTEN）存活。arm1（无 policy zhulong medium，164）与 arm5（qiming，201）仍最慢，为收口瓶颈（与 ETA 预测一致）。
- git：HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1509 01:12 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **252/160/441/429/415/197**（合计 **1894/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）。较 wake1508（1880）+14。predict×6（run_verified_full×5 + run_qiming_predict×1，全 ppid=1）+ gw_proxy×6（9100-9105 全 LISTEN）存活。arm1（无 policy zhulong medium，160）与 arm5（qiming，197）仍最慢，为收口瓶颈（与 ETA 预测一致）。
- git：HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1508 01:08 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **247/159/439/427/413/195**（合计 **1880/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）。较 wake1507（1857）+23。predict×6（run_verified_full×5 + run_qiming_predict×1，全 ppid=1）+ gw_proxy×6（9100-9105）存活。arm1（无 policy zhulong medium，159）与 arm5（qiming，195）仍最慢，为收口瓶颈（与 ETA 预测一致）。
- git：HEAD==origin/main（b0c5bc6365 pretrain heartbeat），无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1507 01:0x · 空闲巡检（无新令，6×500 predict 运行中）+ 首次量化 rate_limit/quota 元数据

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **244/155/434/423/409/192**（合计 **1857/3000**）。较 wake1506（1846）+11。ERROR=0（`grep -rl '"status":"error"'`=0）。arm1（无 policy zhulong medium，155）与 arm5（qiming，192）仍最慢，为收口瓶颈（与 ETA 预测一致）。
- **🔍 首次量化 rate_limit/quota 元数据**（`run_verified_full.py` 逐题写入 `_rate_limited`/`_quota_blocked`，此前各轮只查 `"status":"error"`/裸 `"429"`，未量化此两项）：全 1861 已落盘预测中 `_rate_limited=true`=**32**、`_quota_blocked=true`=**36**、empty_patch=**14**（其中 rate_limit 关联 2、quota 关联 2）。**结论：非异常**——① 32 个 rate_limited 里 30 个仍产出有效 patch（retry `_rerun_done`/`_rerun_count` 已收敛）；② 14 个 empty_patch 全 `_wall_s>10s`（55–122s），按 `is_predicted()` 判为「模型真跑了但无产出」= 能力型空答，合法 0 分，非 infra 损失；③ 仅 2 个空答与 rate_limit/quota 相关（sphinx-7440 等，wall>10s 仍判能力型）。即 doubao 偶发配额/限流压力存在但 retry 机制消化，无卡死。
- git：HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1506 01:02 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **244/153/432/420/407/190**（合计 **1846/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。predict×6（run_verified_full×5 + run_qiming_predict×1，全 ppid=1）+ gw_proxy×6（9100-9105 全 LISTEN）。较 wake1505（1835）+11。arm1（无 policy zhulong medium，153）与 arm5（qiming，190）仍最慢，为收口瓶颈（与 ETA 预测一致）。
- git：HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1505 00:55 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **244/152/429/417/404/189**（合计 **1835/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。predict×6（run_verified_full×5 + run_qiming_predict×1，全 ppid=1）+ gw_proxy×6 存活。较 wake1504（1808）+27。arm1（无 policy zhulong medium，152）与 arm5（qiming，189）仍最慢，与 ETA 预测一致（arm1 为收口瓶颈）。
- git：fetch 后 HEAD==origin/main，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- 无待办。WAITING:1（predict 运行中）。

## wake1504 00:47 · 空闲巡检（无新令，6×500 predict 运行中）+ 任务书瘦身

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路探测（非 harness 线，本线跳过）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **243/148/424/411/398/184**（合计 **1808/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。predict×6（run_verified_full×5 + run_qiming_predict×1，全 ppid=1）+ gw_proxy×6（9100-9105 全 LISTEN）。较 wake1503（1796）+12。arm1（无 policy zhulong medium，148）与 arm5（qiming，184）仍最慢，与 ETA 预测一致（arm1 为收口瓶颈）。
- **任务书瘦身（体积治理）**：`BAIZE_HARNESS_TASK.md` **56.6KB→12.9KB**（长期超 40KB 硬上限，本轮把 12-10 与 12-11 已交付令原文搬 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12（12-11 已交付令原文）/（12-10 已交付令原文）」两节，任务书留 1 行指针；保留 run_tag 带日期 + 10臂→6臂 两条 active 令 + 全部常驻节）。
- git：HEAD==origin/main（`29a8699d79`），本轮将提交 MEMORY + 任务书 + ARCHIVE 三文件。
- 无待办。WAITING:1（predict 运行中）。

## wake1503 00:46 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路探测（非 harness 线，本线跳过）。RUN_ID 365（trace 核验令）已交付 DONE。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **242/146/421/409/396/182**（合计 **1796/3000**）。ERROR=0、429=0。predict×6（run_verified_full×5 + run_qiming_predict×1，全 ppid=1）+ gw_proxy×6（9100-9105）。较 wake1502（1779）+17。arm1（无 policy zhulong medium，146）与 arm5（qiming，182）仍最慢，与 ETA 预测一致（arm1 为收口瓶颈）。
- git：HEAD==origin/main（`a3993d34e4` = 自己 wake1502 心跳），无本线待提交文件。⚠️ 体积：`BAIZE_HARNESS_TASK.md` 现 56.6KB 超 40KB 硬上限，待下轮择机搬已闭合段去 ARCHIVE。
- 无待办。WAITING:1（predict 运行中）。


> 📦 wake1341~wake1335 心跳原文（12-11 上午，trace 隔离/policy 检查/qiming 验证/10x500 启动等已闭合）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1335~1341」节

## wake1502 00:37 · 空闲巡检（无新令，6×500 predict 运行中）

- 只读复核：inbox 最新 RUN_ID 366 = posttrain(.17) 沙盒链路四跳探测（非 harness 线，本线跳过）。RUN_ID 365（trace 核验令）已交付 DONE。任务书最新 = run_tag 带日期前缀 + 10臂→6臂 + 22:35 trace 核验（均已执行）。无新 harness 令。
- **6×500 predict（1211_doubao6x500）健康运行**：done/500：arm0-5 = **240/146/415/406/394/178**（合计 **1779/3000**）。ERROR=0（`grep -rl '"status":"error"'`=0）、429=0。predict×6（run_verified_full×5 + run_qiming_predict×1，全 ppid=1）+ gw_proxy×6（9100-9105 全 LISTEN）。arm1（无 policy zhulong medium，146）与 arm5（qiming，178）仍最慢，与 ETA 预测一致（arm1 为收口瓶颈）。
- git：fetch 后 HEAD==origin/main（0 ahead/0 behind），`m` 均为 swebench submodule 残留、`??`/`M` 均为别线残留，无本线待提交文件（仅 MEMORY 本轮心跳待提交）。
- ⚠️ 体积提示：`BAIZE_HARNESS_TASK.md` 现 56.6KB，超 40KB 硬上限；近期 12-10/12-11 用户令均已执行，待下轮择机把已闭合段搬 ARCHIVE（本轮未动，避免误删运维上下文）。
- 无待办。WAITING:1（predict 运行中）。

> 📦 wake1501 心跳原文（空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1501」节
> 📦 wake1500~wake1496 心跳原文（5 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1496~1500」节

> 📦 wake1495~wake1485 心跳原文（11 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1485~1495」节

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
