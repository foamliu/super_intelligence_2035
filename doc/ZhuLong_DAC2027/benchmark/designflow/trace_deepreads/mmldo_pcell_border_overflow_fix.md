# Deepread: mmldo — yzwang pcell pattern overshoot OPC02_mark1 border fix

- **session**: `1794881626386_mmldo.messages.json` (612KB / 124 msgs / 1 user turn)
- **user/host**: yzwang @ hfeg0plg56 · **mc=99** · agent=lead
- **keywords**: dbcreaterect:409;dbcreatepath:111;dbcreatelabel:87;pdk:85;dbcreatepolygon:77;gdsii:30;drc:29;.gds:24
- **domain**: layout_aether (C shard — pcell SKILL IL border-geometry fix)
- **tools**: editor×12, run_approved_command×9, read_files×8, SandBox_MCP_Server__run_code×1, list_allowed_files×1
- **claimed**: r1564 (2026-11-29) · **status**: DEBT — deepread done, case synthesis pending (next round)
- **trace_source**: real cline session, scp'd to .75 /tmp/mmldo.messages.json (612KB)

## 用户真实意图（唯一 user_input，逐字）

> 我在/home/pdk/yzwang/06_AI_workspace/test12放置了一个gds文件和两个pcell文件，现在的问题是当参数设置成某一种形式时，生成的pattern超出了OPC02_mark1，请分析原因，并将其修复。

**输入文件**（test12 目录）:
1. `BL_S_002_00.gds` — 顶层 GDS（4096 bytes），含 2 子单元 oneOrTwoLayerSpacePass_*/Fail_* + 顶层 BL_S_002_00
2. `oneOrTwoLayerSpaceFail.il` — 1439 行 SKILL pcell（fail 配置，layer 43/7 图案 + 4001/51 highlight + 4002/51 border=OPC02_mark1）
3. `oneOrTwoLayerSpacePass.il` — 587 行 SKILL pcell（pass 配置，同结构）

**意图**：pcell 参数化生成 pattern，当 layer1length/layer2length 较大时，pattern 顶边超出 OPC02_mark1（whole-cell recognition border 矩形 4002/51）。诊断根因 + 修复 IL 文件。

## Agent 的诊断过程（trace 逐字）

1. read 两个 IL 文件全文（Fail 1439 行 / Pass 587 行）
2. 写 `gds_parse_new.py`（纯 Python GDSII binary parser）解析 GDS，提取 per-cell per-layer shapes bounding box
3. **GDS 实测坐标**（db 单位，UNITS=1e-10）:
   | 单元 | 图案最大 y (layer 43/7) | OPC02_mark1 顶部 (4002/51) | 溢出量 |
   |------|------------------------|---------------------------|--------|
   | Fail | 11067 | 8629 | **+2438** |
   | Pass | 10713 | 8274 | **+2439** |
   - space≈356, layer1length=layer2length=5000, layer1width=layer2width=764
   - pattern1 上矩形顶 = basey(=2*space=712) + layer1length(5000) + space(356) + layer2length(5000) = 11067（正是溢出点）
4. **根因**：IL 末尾 "to create the whole cell border" 段的 border 公式:
   ```skill
   borderTop   = basey + 3*1.5*layer1width + 3*layer2width + step
   borderRight = basex + ... + step
   ```
   margin 只挂钩 layer1**width**/layer2**width**（横向宽度）+ step，**未计入图案沿 y 方向的实际列高** `layer1length + space + layer2length`。当 layer1length/layer2length 设大时，列高远超按宽度估算的预留量 → pattern 顶出 OPC02_mark1。
5. **3 个分支同 bug**：Check45degree 同尺寸 / Check45degree 不同尺寸 / 非 45 度 — 三个 if-else 分支各有一组 borderTop/borderRight 赋值，全都有此缺漏。

## 修复方法（apply_fix.py，trace 逐字）

`fix_line(line)` 正则匹配 `^\s*borderTop\s*=.*$` / `^\s*borderRight\s*=.*$`，行尾追加:
- `borderTop` → ` + layer1length + space + layer2length`
- `borderRight` → ` + layer1width + space + layer2width`

每文件 6 行改动（3 分支 × borderTop + borderRight），2 文件共 12 行。diff 只动 border 段，括号配平不变（SKILL 语法不破坏）。

**数值验证**（verify_fix2.py，trace 逐字）:
```
FAIL: borderTop 8629 -> 18985 (需 >11067) OK;  borderRight 47067 -> 48951 (需 >41700) OK
PASS: borderTop 8274 -> 18630 (需 >10713) OK;  borderRight 32414 -> 34298 (需 >31320) OK
```

修正后文件输出到 `/home/yzwang/fixed_test12/`（原目录 /home/pdk 只读）。

## case 落地草案（下轮 r1565 合成 · LIVE-NA [L0,L1]）

**case_id**: `EDA-Eval-DesignFlow-PcellBorderOverflowFix-001`（待定，合成时确认无重名）

**可移植核心** = 纯 Python `pcell_border_fixer.py <spec.json> -o <out_dir>`：
- 输入 spec.json（pcell IL 文本片段 / border 公式行 / pattern 几何参数 {basey, space, layer1length, layer2length, layer1width, layer2width, step} / 3 分支标记）
- 产物：fixed IL 片段 + report.json（per-branch 原 border / 新 border / pattern_max / enclosed bool）
- **不调 Aether/SKILL/GDS 二进制**（纯文本 parse + 算术，LIVE-NA）

**A visible spec_A**: Fail 配置（layer1length=layer2length=5000, space=356, layer1width=layer2width=764, basey=712, 3 分支），border 原值 + 溢出
**hidden-B spec_B**: Pass 配置（不同 layer1length/layer2length/space 取值，token-不相交，3 分支，border 原值不同，溢出量不同）

**~15 conds a-o**（独立 gold = 逐分支算术）:
- a ast.parse / b A run exit0+非空JSON / c A 3 分支全检出 / d A branch0 borderTop 原值==gold / e A branch0 新 borderTop==原+layer1length+space+layer2length / f A branch0 pattern_max==basey+layer1length+space+layer2length / g A branch0 enclosed==True(新borderTop>pattern_max) / h A branch1 同结构 / i A branch2 同结构 / j A borderRight 同理(原+layer1width+space+layer2width) / k A report.json keys 齐全 / l B run 3 分支全检出(反硬编码) / m B branch0 新 border==派生(反硬编码) / n B enclosed==True / o A≠B

**4 neg**(empty/print/copy-A/no-fix) first-fail distinct(b/c/l/e)；§4.9 三假 b/c/e

**LIVE-NA 理由**：纯文本/regex 改写 pcell IL border 公式 + 算术验证，不调 Aether/SKILL/calibre/GDS 工具；真实 EDA 产物（trace 逐字 GDS 坐标 + border 公式 + 3 分支结构）作附件保真。

## 与既有 case 区分（避免 dup）
- **CalibreLvsRunsetBuilder-001**: LVS runset 参数化（不同：runset key 改写 vs pcell border 公式 fix）
- **VirtuosoMosaicRowColAdjust-001**: mosaic row/col 调整（不同：mosaic 参数 vs border geometry）
- **SpacePlugMerge-001**: DRC pattern tool space_PLUG merge（不同：DRC pattern fn vs pcell border fix）
- 全无「pcell pattern overshoot recognition border 诊断 + border 公式补列高 fix」类 case。

## .75 可达性
eda_flow MCP open_session 秒级 REACH_OK（r1564 验证）；scp mmldo.messages.json 秒级（612KB，路径 /home/yzwang/.cline/data/sessions/1794881626386_mmldo/）。无需实跑 Aether（LIVE-NA，纯文本）。

## 下一步（合成 ETA）
下轮 r1565 按 本草案 合成：写 spec_A/spec_B + pcell_border_fixer.py(REF) + check.py(15 conds + 4 neg + §4.9) + negative_selftest → 自验 REF PASS 15/15 + neg 全 FAIL → cases/C/PcellBorderOverflowFix-001.json + ledger mark + MEMORY + commit。预计 1 轮闭环（深读已完成，核心规则已锁定，同族 CalibreLvsRunsetBuilder 模板可复用）。
