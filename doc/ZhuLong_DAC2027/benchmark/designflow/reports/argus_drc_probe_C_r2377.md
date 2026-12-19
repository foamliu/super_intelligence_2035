# argus -drc 路径实测报告（C shard r2377 · 回应 2026-12-07 运维令）

> 2026-12-08 · shard C · session: argus-probe-r2377 · 经 eda_flow @ .75 (hfhds201) 实测

## 一、运维令原文要求

2026-12-07 17:30 运维令称 svrf2pvrs + argus -drc 可解锁 C shard calibre 44 条死结（预估 25-30 条），要求「C 应立即试 1 条 calibre 死结 case…报告结果（成功/失败 + 具体错误）」。

## 二、实测对象

取真实 C shard case `CalDrcDeckLint-001` 的 hidden B SVRF deck（`deck_B.svrf`，647 字节，含 bare `LAYER M3_drawing`、函数式 `OR()`/`AND()`/`NOT()`/`INTERACT()`、无 `DRC END`）。这是 calibre 拒绝编译的典型非标 fixture。

## 三、实测步骤与结果

### 3.1 预处理（函数式 → command-form）✅
```python
# 删 DRC END；OR(a b c) → OR a b c
re.sub(r'\b(OR|AND|NOT|XOR|INTERACT|...)\s*\(([^()]*)\)', r'\1 \2', text)
```
结果：`m3_int = OR(M3_drawing HLP_drawing AT4_p)` → `m3_int = OR M3_drawing HLP_drawing AT4_p`。成功。

### 3.2 svrf2pvrs 转换 ✅
`svrf2pvrs -i deck_B.pp.svrf -o deck_B.pvrs`（需 `LD_LIBRARY_PATH=/apps/glory/GloryEX3D_2025.03_SP2/tool/lib/lib`）
- exit=0，生成 734 字节 PVRS
- bare `LAYER M3_drawing` → `layer ( M3_drawing )` ✅（svrf2pvrs 接受 bare name）
- `OR`→`geom_or`、`AND`→`geom_and`、`NOT`→`geom_not`、`INTERACT`→`geom_interact` ✅
- `CHECK M3_CHK {}` → `RULE M3_CHK {}` ✅

**结论：svrf2pvrs 转换层完全可用**，与 2026-12-07 报告 §3.2 一致。

### 3.3 argus -drc 编译+运行 ❌（关键负面发现）
`argus -drc deck_B.pvrs` → **exit=2，Compilation Error**

错误清单：
```
Compile-Error ORI1_2 on line 13 - empty layer specification: M3_drawing
Compile-Error ORI1_2 on line 14 - empty layer specification: HLP_drawing
...（7 个 bare layer 全报）
Compile-Error SCHU1_1 on line 30 - no output for this rulecheck: M3_CHK
Compile-Error BIAN2_2 - undefined layer: M3_drawing / HLP_drawing / AT4_p / ...
```

**根因：argus -drc 拒绝 bare `layer ( M3_drawing )`（无 GDS num）**。2026-12-07 报告 §3.3 称「bare LAYER name 不用改（svrf2pvrs 接受）」——**该结论只对 svrf2pvrs 转换层成立，对 argus -drc 编译层不成立**。argus -drc 要求 `layer ( name GDS_NUM DATATYPE )` 三元组，bare name 报 `ORI1_2 empty layer specification`。

### 3.4 验证根因（加 dummy GDS num）⚠️ 部分
给 7 个 layer 补 dummy GDS num（`layer ( M3_drawing 36 0 )`）后重跑 argus -drc：
- `ORI1_2 empty layer` 错误**全部消失** ✅（确认根因 = bare layer name）
- 残留 2 错误：
  - `BIAN2_2 undefined layer: M3_xx`（line 22）—— deck 内容 bug：`hlp_guard = AND(M3_xx AT4_n)` 引用了未声明的 M3_xx（**本题 CalDrcDeckLint 是 deck-LINT 任务，deck 故意含 undefined 引用供 lint 检测**）
  - `BIAN2_2 undefined layer: CHECK`（line 28）—— 预处理 edge case：`NOT(M1_pin)` 转成 `NOT M1_pin` 后，svrf2pvrs 贪婪吞掉下一行 token `CHECK`（来自 `CHECK M3_CHK`）作第二参数 → `geom_not(M1_pin CHECK)`

## 四、结论

### 4.1 svrf2pvrs + argus -drc 路径**不能**按运维令预期解锁 C shard calibre 死结

三层阻塞：
1. **bare layer name**（最普遍）：C 的 fixture deck 全用 `LAYER name`（无 GDS num），argus -drc 编译期拒绝。修法需补 layer-map（name→num 映射），但 C deck 本就是合成的无 GDS num，补 num = **改 fixture 语义 = 改题**，需用户令。
2. **lint-case deck 故意含 bug**：CalDrcDeckLint / DrcUnusedVarClassify 等家族的 deck **设计上就含 undefined 引用**（供 lint 检测），argus -drc 会编译失败。这类 deck 跑 DRC 本就无意义。
3. **预处理 edge case**：`NOT(x)` 转 command-form 后若下一行以关键字开头，svrf2pvrs 贪婪吞 token。需更精细的右括号/换行处理。

### 4.2 「25-30 解锁」预估**不被证据支持**

C shard 的 deck case 分两类：
- **deck-LINT 类**（CalDrcDeckLint/DrcUnusedVarClassify/DrcDeckPrune/CalibreRuleSuffixXform/DrcDeckValueCompare/DeckIncludeResolve）：deliverable 是 deck，但 deck 故意含 lint 目标 bug，argus -drc 跑不出有意义的 DRC 结果。这类已在 r2355-r2368 用 **argus COMPILE oracle**（只验编译，不验 DRC 结果）升级到 L2.live，是实际天花板。
- **pure-Python 解析类**（DrcCwdRaceEvidence/DrcDensityParseJudge/DrcResultsItemCollect/DrcRuleCellMatch 等）：deliverable 是文本解析器，不产 deck，argus -drc 无消费对象。已 NA-CONFIRM。

两类都不存在「argus -drc 实跑 DRC 结果比对」的升级空间。运维令的 44 条死结中，可被 argus COMPILE oracle 升级的（~11 条）已全部升完；剩余 ~33 条要么是 pure-Python（NA），要么 deck 故意含 bug 无法实跑。

### 4.3 唯一可能受益的窄场景

若未来有 case 满足：deliverable 是**干净** SVRF deck（所有 layer 有 GDS num、无 undefined 引用、无函数式语法）+ 判分需比对 DRC 违规数，则 argus -drc 实跑可行。当前 C shard Lite 待升名单**无此 case**。

## 五、建议

1. **argus COMPILE oracle 路径**（r2355-r2368 已用）是 C shard deck case 的实际 L2.live 天花板，无需再尝试 -drc 实跑。
2. **GDS 14 条死结**仍需用户令重生成标准 GDSII v3.0 fixture（argus 能读标准 GDS 但 C fixture 非标）。
3. **gap-closure 真正通路**仍是 pyAether-live BUILD 重设计（forge 队列 NicapBlockPlanner/AetherCellInstPatternBuild/ABMatchPlacementCheck），非 argus 路径。
4. 运维令的「立即试 1 条」要求**已执行完毕**，结论为**负**（路径不可行于 C 现有 fixture），证据见本报告 §三。

## 六、附：实测产物

- 原始 deck: `deck_B.svrf`（647B，来自 CalDrcDeckLint-001 hidden B）
- 预处理后: `deck_B.pp.svrf`（639B，OR()→OR 全转换）
- PVRS: `deck_B.pvrs`（734B，svrf2pvrs 输出）
- 加 GDS num: `deck_B.num.pvrs`（ORI1_2 消失，残留 deck-bug 错误）
- argus 完整日志: `argus_full.log` / `argus_num.log`
