# EncloseSide1PatternGen-001 LIVE-ONLY-C de-risk — GREEN (r2396)

- Date: 2026-12-08
- Session: `designflowC_designflowC-r2396_EncloseSide1-probe_0` (closed, keep=false, zero residue)
- Round: r2396 (fresh session, loop shard C 卡 r2396)

## 0. 一句话定位

EncloseSide1PatternGen-001 (physical_verify, L1, k_check=14) 的 LIVE-ONLY-C tooth **可行**：
judge 把候选生成的 pattern JSON 里的 `layer1_rect` / `layer2_rect` 坐标手写成 GDSII →
real `calibre -drc` 跑 `ENCLOSURE l2 l1 < value` → good pattern = 0 violation、bad pattern ≥ 1 violation。
candidate 输出形态不变（仍 JSON），非侵入。

## 1. case 现状

- domain: physical_verify, judge_layers=[L1], k_check=None (JSON metadata 未同步，check.py docstring 写 14)
- deliverable: `enclose_side1_pattern_gen.py` (stdlib)，读 config.json (QACILL 行 + good/bad 计数 + grid) → 生成 DRC 测试图案 JSON (good: enclose>=value; bad rect: right<value 其余>=enclose_side1; bad U-shape: arms<value notch>=enclose_side1)
- check.py: 14 conditions a-n，纯 Python 几何 enclose 重算 + anti-hardcode-A (B 值!=A) + B2 cross-input + 确定性 + grid snap
- 通病 A (题被降级): 原 trace (xxchen, DRC_pattern_tool, calibre 92 tool_use) 真用 calibre 做 enclose QA；benchmark 抽成纯 Python 几何重算 → LIVE-ONLY-C tooth 可补回真 calibre 验证
- reference 完整: `reference/EDA-Eval-DesignFlow-EncloseSide1PatternGen-001/` 含 enclose_side1_pattern_gen.py + check.py + 3 negative + negative_selftest.py + reference_submit.zip
- geometry 尺度: um 级 (config_A value=0.560um/enclose_side1=0.234um, config_B value=0.420um/enclose_side1=0.180um, grid=0.005um=5nm) — 远高于 calibre 1nm 精度天花板 (r2393 SpaceLongSide refute 的坑是 checkStep=0.0001-0.0002um < 1nm，本案不踩)

## 2. tooth 设计 (待 build)

LIVE-ONLY-C (token-disjoint hidden C config):
1. judge 建 hidden config_C (新 cell/layer 名/value/enclose_side1/counts，token 与 A/B 不交)
2. 候选跑 C → pattern JSON (含 layer1_rect + layer2_rect / layer2_polygon 坐标 + type=good/bad)
3. judge 侧把手写 GDSII: 每个 pattern 一个 layer1 rect (GDS layer L1) + 一个 layer2 rect/polygon (GDS layer L2)，pattern 间 x 偏移不重叠
4. judge 写 SVRF deck: `ENCLOSURE l2 l1 < value` (value 取自 config_C)
5. real `calibre -drc` → drc.results
6. check_live 断言 (只增不减，加在现有 14 条之后):
   - (o) env-skip: sess None / calibre missing → InfraError (通病 E)
   - (p) real calibre 跑通 + 产合法 drc.results (cell==C cell, ≥1 CHECK)
   - (q) MAIN TOOTH: good patterns → 0 violation; bad patterns → ≥1 violation; 候选 type 标注与 calibre verdict 逐 pattern 对齐 (击败 B-memoriser: 在 C 发 B 的 patterns → value 不匹配 → good/bad 错位 → FAIL)
   - (r) control: 一个故意标错的 pattern set (good 标 bad) → calibre 真值揭穿 → FAIL
7. judge_layers [L1] → [L0,L1,L2.live], k_check 14→18 (o/p/q/r), test_rationale 同步, test sha 同步

## 3. .75 实测证据 (GREEN)

GDS (368B, 手写, AF-proven UNITS UU=9.5367e-10/MM=8.27e-34, precision 1000 → 1 DB=1nm):
- GOOD pattern: layer1(10) rect (0,0)-(3000,3000) + layer2(20) rect (420,420)-(2580,2580) → 4 边 enclose 全 = 420 DB = 0.420um >= value 0.420
- BAD pattern:  layer1(10) rect (5000,0)-(8000,3000) + layer2(20) rect (5420,420)-(7600,2580) → right enclose = 8000-7600 = 400 DB = 0.400um < 0.420 (其余 3 边 = 420)

SVRF deck (enclose_deck.svrf):
```
LAYOUT PATH "enclose_probe.gds"
LAYOUT PRIMARY "PROBEC"
LAYOUT SYSTEM GDSII
LAYOUT PRECISION 4000
DRC RESULTS DATABASE "drc.results" ASCII
DRC SUMMARY REPORT "drc.summary"
DRC MAXIMUM RESULTS 10000
DRC CELL NAME YES CELL SPACE XFORM
LAYER MAP 10 DATATYPE 0 1001
LAYER l1 1001
LAYER MAP 20 DATATYPE 0 1002
LAYER l2 1002
enc_side2 {
  @ "l2 must be enclosed by l1 by 0.420um"
  ENCLOSURE l2 l1 < 0.420
}
```

calibre -drc 结果 (calibre 2020.1_36.18, 718ms):
- `DRC RuleCheck enc_side2 COMPLETED. Number of Results = 1`
- `TOTAL DRC Results Generated: 1`
- drc.results 唯一 violation edge: `7600 420 7600 2580` / `8000 292 8000 2708` → 正是 BAD pattern 的右侧 (x=7600~8000)，good pattern 0 violation ✅

## 4. 踩坑

1. **ENCLOSURE 语法**: 首版 `ENCLOSURE l2 l1 0.420` (裸值) → calibre ERROR `superfluous or invalid input object: 0.42` (把 0.420 当第三个 layer)。正解 `ENCLOSURE l2 l1 < 0.420` (带比较运算符，与 `WIDTH < 0.080` / `EXT m1 m1c < 0.080` 同族)。
2. **write_file content 腐蚀**: eda_flow write_file(content=...) 对含 `\0`/转义的 python 源报 `content is not valid base64` (size 0)。解法 = run_commands 里 `cat <<'PYEOF'` heredoc 写文件 (quoted delimiter 防展开)，源里用 `bytes([0])` 替代 `b"\0"` 避开 null 字节字面量。

## 5. 结论与排期

- **de-risk GREEN**: EncloseSide1PatternGen-001 LIVE-ONLY-C tooth 可行，calibre ENCLOSURE oracle 在 um 级几何上 good/bad 可分。
- **build 排期**: 下一轮 fresh session 全预算实施 (非侵入包装 + check_live o/p/q/r + hidden C config + GDSII gen from candidate JSON + calibre deck + .75 e2e 自验 + JSON sync + forge 登记)。预估 1 轮交付，Lite-C L2.live 38→39/70。
- **可复用面**: 本 tooth 模板 (手写 GDSII from candidate layout JSON → calibre ENCLOSURE/WIDTH/EXT) 可复用于其他 geometry-pattern-gen case (ViaMetalOptGdsGen-001 / VirtualNotLayerGen-001 候选)。
