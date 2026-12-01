# 深读笔记 — fmdbz (yzwang@hfeg0pkn001, mc87, layout_aether)

**session**: 1794878796288_fmdbz.messages.json (304KB, 63 msgs)
**user**: yzwang (新用户，C 域无既有 case)
**host**: hfeg0pkn001 (10.129.2.10)
**domain**: layout_aether / physical_verify (DRC QA pcell + mark 层)
**claimed**: r1702 (physical_verify), DEBT 1 deepread → r1703 合成

## 用户真实意图（原话）
> 我在 /home/pdk/yzwang/06_AI_workspace/test9 放了一个文件叫 spaceUponWidthPass.il 的脚本，这个 pcell 会生成两排 pattern，其中第一排和第二排的倒数第二个 pattern 是两个矩形中间隔着一段距离，我现在希望在这个 space 上画上一层 DRCW_mark1 这层，请帮我作业。

**意图本质**：在 DRC QA pcell（space-upon-width 规则验证图案）里，给两个目标 pattern（第一排 pattern11 + 第二排 pattern12-1，均为「倒数第二个」即 shield 型 pattern）的 gap（两个矩形间隔的 space 区域）上覆盖一层 `DRCW mark1` 标记层，供 DRC 高亮/截屏用。

## trace 流程
1. assistant read `spaceUponWidthPass.il`（533 行 SKILL pcell，createPcell() 生成两排 space-upon-width QA pattern）+ `spaceUponWidthPassFail.il` 对比。
2. run_approved_command grep tech.tf 确认 `mark1` 层定义（layer 51, purpose mark1）+ grep DRCW_mark1（原脚本无）。
3. 复制 → `spaceUponWidthPass_patched.il`（610 行），editor 内联插入 3 处改动：
   - L40-41: 声明 `lppDRCWmark = list("DRCW" "mark1")`
   - L272-276 (pattern11): `dbCreateRect(cv lppDRCWmark list(basex+2.5*width : basey+width, basex+3*width : basey+width+space-grid))`
   - L518-522 (pattern12-1): 同上（第二排，basey 偏移后）
4. wc/grep 验证 4 处 DRCW 出现 + diff 对比原脚本。

## 关键几何（pcell 参数 + pattern 布局）
**参数**（SKILL let 局部）：`space`, `width = lengthLower + grid`, `lengthLower`, `grid`, `step = space*3`, `basex = space*2`, `basey = space*5`（每排起始基点；第二排 basey 再偏移）。
**shield pattern 结构**（pattern11 / pattern12-1，倒数第二个）：含一个「大矩形」(big rect) 和一个「右上矩形」(upper-right rect of shield)，两者间在 x 方向留一段 gap = 0.5*width（从 `basex+2.5*width` 到 `basex+3*width`），y 方向为 `basey+width` 到 `basey+width+space-grid`。
**DRCW mark1 目标矩形**（两处，pattern11 + pattern12-1）：
- x: `[basex + 2.5*width, basex + 3*width]` （宽 0.5*width）
- y: `[basey + width, basey + width + space - grid]` （高 space-grid）

## produce-task 合成方案（r1703）
**case 名**: `DrcwMarkGapInsert-001` (physical_verify, L1 stdlib, k≥10)
**deliverable**: `drcw_mark_gap.py` CLI 读 pcell 参数 JSON (space/width/lengthLower/grid/step/basex0/basey0/rowOffset/numRows) + pattern spec JSON (每排 pattern 列表，标出 shield 型 pattern 的 index 与 basex 偏移规则) → 复刻 pcell 的 basex/basey 步进逻辑 → 识别每排「倒数第二个 pattern」(shield 型) 的 gap 区域 → 输出 DRCW mark1 矩形列表 JSON `[{layer:"DRCW", purpose:"mark1", pattern_id, row, bbox:[xlo,ylo,xhi,yhi]}, ...]`。
**check() 真跑**：subprocess 跑候选脚本于隐藏 B，解析输出 JSON，独立重算期望 gap 矩形（按 pcell 步进 + shield 识别规则）比对。
**断言 ≥10**：① 输出 JSON 合法 + mark1 层名 ② pattern 数 == 排数(每排 1 个 shield gap) ③ 第 1 排 gap bbox xlo==basex0+2.5*width ④ xhi==basex0+3*width ⑤ ylo==basey0+width ⑥ yhi==basey0+width+space-grid ⑦ 第 2 排 basey 用 rowOffset 偏移后正确 ⑧ gap 矩形宽 == 0.5*width ⑨ gap 矩形高 == space-grid ⑩ 非 shield pattern（如 pattern1-1 parallel）不出现在 mark1 输出 ⑪ space<=grid 时 gap 高<=0 的边界处理 ⑫ 第二排「倒数第二个」识别正确（不是最后一个）。
**反硬编码 A vs B**：A (space=0.2,width=0.3,grid=0.05,2 排 6 pattern, shield=index4) vs B (space=0.4,width=0.5,grid=0.1,3 排 8 pattern, shield=index6)，basex 步进、排数、shield 位置全不同。
**negatives**：naive_stub 硬编 A 的 gap 坐标→B 坐标 fail / always_pass_stub 空列表→pattern 数 fail / core_deleted 不识别 shield→输出非 shield pattern fail / print_expected 非 JSON→parse fail。
**attachments**: A 的 pcell 参数 JSON + pattern spec JSON + task_brief.md；B hidden 不同参数 + 不同 pattern spec。
**资产来源**: 需从 .il 提取完整 pattern 步进规则（每排 pattern 顺序、basex 累加规则、shield pattern 识别标志、第二排 basey 偏移量）。r1703 需 read 完整 .il（533-610 行）确认 pattern 序列与 basex 步进公式。

## 风险 / 待确认
- pcell pattern 序列复杂（533 行，多 part：part1 lower-limit / part2 upper-limit / shield / parallel / fail-pattern），需 r1703 读全 .il 确认「倒数第二个」= shield pattern11/pattern12-1 的 basex 偏移精确值（当前 diff 显示 pattern11 在 basex+5*width+step 累加后的位置）。
- check() 独立重算需复刻 basex 步进（每个 pattern 后 `basex = basex + 5*width + step` 或类似）—— 必须与 pcell 完全一致，r1703 需提取所有 basex 累加点。
- 无 dup 风险（DRC QA pcell mark 层，与既有 C case 主题不重）。

## trace_source 元数据
```
user: yzwang
host: hfeg0pkn001
session_file: 1794898796288_fmdbz.messages.json
match_count: 86
real_task_summary: 在 spaceUponWidthPass.il pcell 的两排 shield pattern (pattern11/pattern12-1) 的 gap 上覆盖 DRCW mark1 标记层（dbCreateRect on lppDRCWmark），供 DRC QA 高亮。
```
