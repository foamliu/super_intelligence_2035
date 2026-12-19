# daily_D 2026-12-13 r2506 — §4.4 negative_selftest 抽查 AnalogIddBlockGroupProduce-001

## 唤醒首查
- **P0 forge-fix**: `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) 返 1 条
  - `EDA-Eval-DesignFlow-SdcUnitPsFix-001` shard A pnr_signoff (revise 2026-12-11 06:01)
  - **shard==D==0 → P0 维持 clear**, 无 forge-fix 动作。
  - TSV `forge_fix_queue_D.tsv` 残留 5 行 2026-12-08 stale, r2448 已修完回推, 以 API 实时为准。

## .75 可达性实测（铁律2 判据）
- `eda_flow.open_session(task_id="reach-D", eval_id="reach-20261213", user="designflow-D")`
- dt=136s, `error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"`
- **第 46 轮连续 infra-block**（r2460-r2506）。逐层区分: MCP server 接受调用 → .75:8670 sandbox 无响应（隧道/sandbox 层）。
- 铁律2: 记 `infra`（非能力结论），造题/non-lite realbin 不可行 → 降级下轮重试。
- r2425 §6 止损维持不造题（新 case 需 .75 ssh 698 机取 trace, 无 .75 无法深读; r2496 已交叉验证 674 非-case deepreads 全属别 shard, D 无可合成积压, 止损正当）。

## 本轮主产出 — §4.4 negative_selftest 抽查
- **目标**: `EDA-Eval-DesignFlow-AnalogIddBlockGroupProduce-001`
  - shard D, domain=analog_context, status=active, judge_layers=[L1]
  - trace ryanren @ hfeg0pkn003, mc=473
  - k=16 断言, design_flow mode, entry_point=outputs/submit.zip
  - 任务: 按 iddblk/template/vcc/vdd1 4 CSV 汇总 analog current, 按 Block 组 / Sub-Block / cell 项目, 父子去重 + 左右拆行 + 额外模块顺延
- **GOLD check**: reference `analog_current_tool.py` → `check()` 返回 `True` → **PASS** ✓
- **negative_selftest.py** (3 static neg):
  | negative | verdict | first-failing cond |
  |---|---|---|
  | print_only.py | FAIL ✓ | A4 row count 20 != 18 |
  | core_deleted.py | FAIL ✓ | A4 row count 0 != 18 |
  | hardcode_a.py | FAIL ✓ | A4 row count 20 != 18 |
  - `ALL_NEG_OVERALL_FAIL = True`
- **结论**: 3/3 static negatives correctly FAIL, teeth 全保留 ✓。
- test_rationale 16 条断言①-⑯清单完整（①submit.zip 可解+py_compile ②B 运行产出 out.csv ③表头 6 列 ④行数 18 ⑤Block 组 9 ⑥编码集合 ⑦Sub-Block 集合 ⑧父子去重 bgcircuit ⑨左右不合并 pwrup ⑩额外模块顺延 vbgamp …）。

## 守红线
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden。
- 未碰别 shard 文件。
- 未 `git add *.jsonl`。
- 抽查为只读, EDA-Flow-Bench 仓无 D 侧改动, 本轮仅提交 super_intelligence_2035（MEMORY_D + daily_D）。

## 全 D 工作线维持
- DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0(696) / CONTRACT P1+P2+P3 done / LIVE-NL review=570/570（仅 WaveCmosAvg45-001 待 .75）。
- 📦 体积：TASK=42KB（只读超红线不可改）/ MEMORY=31KB。
- WAITING: 0 · DEBT: 0。
