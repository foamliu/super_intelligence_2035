# daily_D_2026-12-11 r2430 — non-Lite D 桩体检 NA-reconfirm 轮 (2 case)

## 唤醒首查
GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) 返 10 条
(by_shard: A=8, C=2), **shard D=0**, P0 forge-fix D 维持 clear, 无 forge-fix 动作。
.75 REACH_OK（eda_flow MCP open_session/run_commands 秒级，r2425 已证）。

## 工作流选择
- 2026-11-27 用户令 non-Lite-485 桩体检 = 最高优先（造题/扩池让位）。
- r2425 触 §6 止损（mc≥5 高 mc D-domain fresh 池饱和），转 non-Lite 桩体检。
- 选 2 条 r1-stale-NA（未 reconfirm）case 跨 D domain：
  ① BboxHierProbeAnalysis-001 (schematic_netlist, jialeshan mc108)
  ② CslBlCouplingExtract-001 (analog_context, rongtaoy mc76)

## ① BboxHierProbeAnalysis-001 — NA-reconfirm, no GAP
- **trace**: jialeshan@hfeg0plg52 sess 1793242667594_smzfi mc108, Cadence Virtuoso SKILL
  IMCutDesignReview.il 中「用到 bbox 坐标 probe 电路层级」代码位置定位。
- **task**: 产 bbox_probe_finder.py 通用解析器，读 .il 输出 bbox_probe_report.json（8 键 schema）。
- **check**: 19cond a-s。a-d zip/语法/JSON/8 键；e-f core_function/probe_variable 精确匹配
  (B=zoomBBox2, cross-input guard A=zoomBbox)；g-j inst/net/box/zoom 行号 ±2 容差匹配
  check.py 独立 grep B；k-l union 关键词/branch_types；m 确定性 3 rerun；n A 专属行号泄漏 guard；
  **o-s A-prime cross-check anti-hardcode gate**（_aprime_synthetic.il 第三变体 SUT 不可见，
  check 跑候选 on A-prime 验 probe_variable=zbProbe/core_function_line=50/inst 行/zoom 行，
  击穿 B-only hardcode stub）。
- **验证**:
  - REF selftest: SELF-TEST PASS (19/19)。
  - negative_selftest: 5 neg ALL FAIL [empty_shell/print_only/core_deleted/naive_hardcode_a/neg_fake_hardcode_b]。
    - neg_fake_hardcode_b FAIL at cond p (A-prime probe_variable=zoomBBox2 应为 zbProbe) ← anti-hardcode gate 命中。
  - right-shape-wrong-value stub（全 wrong line/var，造对 8 键 JSON）: FAIL cond f (probe_variable=wrongVarName 应为 zoomBBox2)。
- **分类**: realbin=0（纯 Python SKILL 源码静态解析，无 EDA 工具二进制）。
- **§7.4**: non-vision（源码文本解析非波形图视觉读数），无看图降级红线。
- **结论**: NA-reconfirm, no GAP。check 有牙（19 独立 cond + A-prime anti-hardcode gate）。

## ② CslBlCouplingExtract-001 — NA-reconfirm, no GAP
- **trace**: rongtaoy@host mc76, DRAM CSL↔BL 耦合电容抓取，sacap PEX 提参后处理 detail CSV 解析。
- **task**: 产 sacap_csl_postproc.py CLI 工具，解析宽表 CSV（6 组×5 列, Net1 carry-forward）
  成稀疏 CSL 边表 csl_edges.csv（11 列）+ --verify 模式。
- **check**: 16cond a-p。a-c zip/语法/parse_net1+Cslin regex 存在；d-k 候选 on mock_B subprocess
  跑 csl_edges.csv 11 列/block 数/edge 数/unrecognized/edge 值/local_anchor/offset/rank/sum/share；
  l 确定性；**m-n mock_C anti-hardcode gate**（mock_C = ce/cc/cn07p 变体 BL nets，与 B=cn-only 不相交，
  击穿 cn_only B-hardcode stub → unrecognized=8 应为 0）；o-p 负输入（empty/no-header CSV）。
- **验证**:
  - REF: PASS (return True)。
  - negative_selftest: 4 neg ALL FAIL [empty/print_only/hardcode/cn_only]。
    - cn_only FAIL at cond m (mock_C unrecognized=8 应为 0) ← anti-hardcode gate 命中。
    - hardcode FAIL at cond c (无 parse_net1/Cslin regex)。
  - right-shape-wrong-value stub: 隐含被 mock_C gate 拦（cn_only 已证）。
- **分类**: realbin=0（纯 Python CSV 解析，无 EDA 工具二进制）。
- **§7.4**: non-vision（CSV 表格解析非图），无看图降级红线。
- **结论**: NA-reconfirm, no GAP。check 有牙（16 独立 cond + mock_C anti-hardcode gate）。

## 红线遵守
- 未改 check.py/断言/阈值/条件/prompt/assets/case JSON（红线守）。
- 未碰别 shard 文件。
- 无口径变更不登记 live_eval_changes.tsv。
- TSV 2 行 round 更新 r1→r2430-桩体检-na-reconfirm + live_verdict LIVE-NA→NA-reconfirm。
- review 46→48/485。

## 并发协调
工作树有 r2428/r2429/r2429b 并发 agent 活动（waveform NA-reconfirm）。本轮选
BboxHierProbeAnalysis(schematic_netlist) + CslBlCouplingExtract(analog_context) 不重叠。
TSV 行编辑用精确字符串替换，避碰。
