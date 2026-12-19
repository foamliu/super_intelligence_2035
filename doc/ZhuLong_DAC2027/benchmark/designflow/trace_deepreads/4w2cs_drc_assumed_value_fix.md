# Deepread: 1795681220629_4w2cs (michael1l @ hfeg0plg87, mc=49)

## Trace 概况
- **用户**: michael1l
- **主机**: hfeg0plg87 (also replicated on plg52/plg17/plg10/pkn004)
- **mc**: 49 (drc:248; aether:63; .gds:25; pdk:14; virtuoso:13; calibre:13; gdsii:10; pyaether:9)
- **消息数**: 23
- **session_file**: 1795681220629_4w2cs.messages.json

## 用户真实意图
用户原话（msg[0]）: "你能帮我根据design rule 修改drc吗"

用户 michael1l 在 `/home/michael1l/devops/eda_sandbox/` 下有一套自研 Calibre DRC supplementary check deck `check_missing_via.drc`（v1.0, CXMT 10G5_HK DRAM 1p4m1x2y1z），用于 missing-via / via-enclosure / single-via-EM / wide-metal-via-count / via-off-grid 检查。deck 里的关键数值（via enclosure 阈值 0.03/0.055/0.15, missing-via area 0.01, single-via area 1.0, wide-metal width 2.0）都是 assumed 假设值。用户想根据正式 design rule 文档把这些 assumed 值替换成正确值。

## Assistant 行为
1. 探索工作目录，找到 `check_missing_via.drc` 和 `gen_missing_via_drc.py`
2. 读取 DRC deck，识别出 assumed 值（V4 enc M4=0.15, CT enc M1=0.03, via 尺寸等）
3. 发现没有 design rule 文档实体，要求用户提供
4. 用户确认目标（用 design rule 替换 assumed 值），但 session 在用户尚未提供 design rule 文档时结束

## Session 完整性
**不完整** — 用户未提供 design rule 文档，assistant 未完成 DRC 修改。但用户意图清晰（根据 design rule 修改 DRC assumed 值），可合成。

## DRC deck 结构（check_missing_via.drc 实体，从 .75 hfeg0plg87 获取）
- 9 LAYER MAP (M1-V4, CT, GDS layer 号 8475-8659)
- Run control (PRECISION 4000, LAYOUT PATH "input.gds", PRIMARY "TOP")
- Derived naming (M1=LAYER 8501 ... CT=LAYER 8475)
- Missing-Via (3 块: M1M2/M2M3/M3M4, WITH AREA > 0.01)
- Via enclosure (8 块: V1_ENC_M1..CT_ENC_M1, 阈值 0.03/0.055/0.15)
- Single via EM (3 块: SINGLE_V1/V2/V3_LARGE, WITH AREA>1.0)
- Wide-metal via count (2 块: WIDE_V1/V2_COUNT, WITH WIDTH>2.0)
- Via off-grid (5 块)
- Group results (5 GROUP)

## 合成方案
- **case_id**: EDA-Eval-DesignFlow-DrcAssumedValueFix-001
- **domain**: physical_verify
- **level**: L1 (offline Python text processing)
- **deliverable**: `apply_design_rules.py` CLI (--drc --rules --out)
- **A**: 真实 trace DRC deck (check_missing_via_A.drc, 原值) + design_rules_A.json (设计规则值)
- **hidden B**: 不同 DRC deck (9xxx 层号, TOPB, PRECISION 5000, 不同 assumed 值) + 不同 design_rules_B.json
- **check**: 16 断言 (结构保留 + 阈值替换正确 + 反硬编)

## .75 实跑验证
- eda_flow MCP open_session OK (hfhds201)
- ssh hfeg0plg87 获取 check_missing_via.drc OK (3628 bytes)
- scp trace messages.json OK (101950 bytes, 23 msgs)
