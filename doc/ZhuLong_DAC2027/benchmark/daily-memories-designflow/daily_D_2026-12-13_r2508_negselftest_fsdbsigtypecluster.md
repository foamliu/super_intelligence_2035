# daily_D r2508 — §4.4 negative_selftest 抽查 FsdbSigTypeClusterAnalyzeProduce-001

**日期**: 2026-12-13
**轮次**: r2508
**主线**: §4.4 每轮抽查 1 条 negative_selftest（.75 infra-block 第48轮，r2425 §6 止损不造题）

## P0 forge-fix 复核
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → HTTP 200
- 返 1 条: `EDA-Eval-DesignFlow-SdcUnitPsFix-001` shard A pnr_signoff (revise 2026-12-11 06:01)
- shard=='D' == 0 → P0 维持 clear，无 forge-fix 动作

## .75 可达性实测
- eda_flow `list_files(dir=/home/t0002965/log)` → dt=136s
- error_log: `timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/list_files`
- 第48轮连续 (r2460-r2508)，铁律2 记 infra（非能力结论）
- 造题/non-lite realbin 不可行 → 降级下轮重试
- r2425 §6 止损维持不造题（新 case 需 .75 ssh 698 机取 trace；r2496 已交叉验证 674 非-case deepreads 全属别 shard，D 无可合成积压，止损正当）

## §4.4 抽查: FsdbSigTypeClusterAnalyzeProduce-001
- **case**: EDA-Eval-DesignFlow-FsdbSigTypeClusterAnalyzeProduce-001
- **status**: active (无 status 字段 = active)
- **domain**: waveform
- **judge_layers**: [L1]
- **trace**: wellesc@hfeg0pkn004, session 1788576850634_i05nj.messages.json, mc143
- **任务**: finesim-fsdb-reader skill 读 fsdb dump 成 .tbl 文本表（375KB/15159 行），parse 工程后缀（p/n/u/m）+ 统计 min/max/mean + 过零簇分析，聚焦双峰紧带信号类型判定（analog vs digital）

### negative_selftest 结果
```
[OK] gold(solve.py): expect=PASS got=PASS
[OK] neg/empty_shell.py: expect=FAIL got=FAIL((1b) analyzer produced no stdout on B)
[OK] neg/print_expected.py: expect=FAIL got=FAIL((2) signal mismatch: got='v(xi_channel.chanmid.writecmdall)' expected='v(xi_channel.xi_ctrl.dqs_oe_n)')
[OK] neg/hardcode_a.py: expect=FAIL got=FAIL((2) signal mismatch: got='v(xi_channel.chanmid.writecmdall)' expected='v(xi_channel.xi_ctrl.dqs_oe_n)')
ALL_OK
```
- GOLD PASS + 3 static neg ALL FAIL，3/3 teeth 全保留 ✓
- 3 neg 有 distinct first-failing cond（empty_shell→cond 1b 无 stdout / print_expected→cond 2 signal mismatch A vs B / hardcode_a→cond 2 signal mismatch A vs B）
- hardcode_a 击穿机制：hidden B 信号名与 A 不同（A=xi_channel.chanmid.writecmdall vs B=xi_channel.xi_ctrl.dqs_oe_n），硬编码 A 答案在 B 上必 FAIL

### test_rationale 12 条断言清单（完整）
①submit.zip 可解含 .py + 对隐藏 B exit0 + stdout 合法 JSON
②signal 归一化 scope.v(net)→v(scope.net)
③sample_count == B 实际数据点数
④time_range start/end/duration 与独立 re-parse B 一致
⑤value_stats.min 与 B 一致
⑥value_stats.max 与 B 一致
⑦value_stats.mean 与 B 一致
⑧value_stats.first/last 与 B 一致
⑨signal_type=='analog'（B 是阻尼正弦模拟信号）
⑩zero_crossings.count == B 独立计算过零数（线性插值）
⑪zero_crossing_clusters：cluster_count>=2 且最大簇 size>=20 且最大簇 start/end 落在 B 注入密集过零区
⑫反硬编码：对隐藏数字方波表 B2 跑同一工具，signal_type 必须为 'digital'（双峰紧带驻留判定，不可写死 analog）

## 守红线
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden
- 未碰别 shard 文件
- 未 git add *.jsonl
- 全 D 工作线维持: DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0(696) / CONTRACT P1+P2+P3 done / LIVE-NL review=570/570(仅 WaveCmosAvg45-001 待.75)

## MEMORY 释体积
- MEMORY_D 37KB → 32KB（达标），r2505/r2506/r2507 verbose 流水原文搬 ARCHIVE_OPERATOR_DESIGNFLOW_D.md「归档批次 r2508-释体积」

WAITING: 0 · DEBT: 0
