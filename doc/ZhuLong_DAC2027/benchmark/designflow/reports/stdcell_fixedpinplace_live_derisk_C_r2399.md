# StdcellFixedPinPlace-001 LIVE-ONLY-C de-risk → GREEN (r2399)

- 日期: 2026-12-08
- session: `shardC_designflowC-r2399-probe_StdcellFixedPinPlace-001_0`（已零残留关闭）
- 性质: forge-fix `EDA-Eval-DesignFlow-StdcellFixedPinPlace-001`（fixing state，陈熙元 v1.1 定稿待实施设计文档）的 **build 前置 de-risk**。本轮不实施 F1-F9，仅复确认 P4/P5/P6/P7/P8 关键写读链在 fresh session 仍 GREEN，钉死一处设计文档隐含 bug，为 r2400 全预算 BUILD 扫清最后风险。

## 0. 结论

**写读链全 GREEN。** r2400 可全预算 BUILD（F2 fixture_builder + F4 solve live + F5 check_live + F1 JSON + F6 task_brief + F8 negatives + F7 zip 重打包 + .75 e2e）。预估 1 round 闭合，余量收尾 r2401。

## 1. 设计文档（v1.1）一处隐含 bug 的纠正（关键）

陈熙元 v1.1 §2 P5 写 `dbOpenCVByType(..., mode="w" 新建 / mode="a" 编辑)`，但**未显式给出 viewType 字符串**。设计文档 §1.1 表里 viewType 列写 `layout/schematic/symbol`，但 P5 探测描述里混用了 `"maskLayout"`（Cadence 术语）。

**实测（r2399 fresh session）**：pyAether `dbOpenCVByType` 的 `viewType` 参数 enum 严格为 `layout` / `schematic` / `symbol`。传 `"maskLayout"` → 返回 None（cellview 不创建），整条写链静默失败（dbCrtRect 全 None，dbSaveCV 返回 False，无异常）。

**纠正**：build 期 F2 fixture_builder / F4 solve / F5 check_live 一律用 `viewType="layout"`（view name 也用 `"layout"`）。**这是本案 build 能跑通的前提**，设计文档 v1.1 此处须按本纠正实施。

## 2. 写链 GREEN（P4/P5/P7/P8 复确认）

fresh session（无任何既往残留）逐条实跑：

| 探测项 | API（实测钉死） | 结果 |
|---|---|---|
| P4 TECHLIB 挂载 | `~/lib.defs` 追加 `DEFINE SFPP_TECHLIB /proj/train/AI/libs/TECHLIB_release/TECHLIB` → `dbRefreshLibList()` → `techOpenTechLib(emyString("SFPP_TECHLIB"), emyString("r"))` | True ✅ |
| P5a 建库+挂 tech | `dbCreateLib(lib=emyString(LIB), path=emyString(libdir), attachTechLib=emyString("SFPP_TECHLIB"))` | libobj True ✅ |
| P5a2 tech 挂载核验 | `techGetTechLib(libName=emyString(LIB))` → 返回 `SFPP_TECHLIB` | 挂载确认 ✅（设计文档 P3 警告的"无 tech 则 dbCrtRect 静默 None"已被 tech 挂载消除） |
| P5b 开/建 cellview | `dbOpenCVByType(emyString(LIB), emyString(CELL), emyString("layout"), emyString("layout"), emyString("a"))` | True ✅（viewType="layout" 非 "maskLayout"，见 §1） |
| P7 prBoundary | `dbCrtRect(cv, emyBoxF(0,0,12.6,7.2), emyString("prBoundary"), emyString("drawing"))` | True ✅（设计文档 P7 警告"必画 prBoundary 否则 dbShapeQueryEx 默认 box 漏查"已纳入） |
| P5c pin rect | `dbCrtRect(cv, emyBoxF(0,0,0.195,0.195), emyString("M1"), emyString("pin"))` | True ✅（tech 挂载后 M1 层可建） |
| P5d label | `dbCrtLabel(cv, emyPointF(0.0975,0.0975), emyString("vss!"), 500.0, layer=emyString("M1"), purpose=emyString("pin"), justify=emyString("centerCenter"))` | True ✅（设计文档 P5 补充说明"dbCrtLabel 可能返回 None 即使成功"——本案实测返回 True，但 build 期 check_live 仍应以读回为准不依赖返回值） |
| P8 bad layer 钉死 | `dbCrtRect(cv, emyBoxF(1,1,1.1,1.1), emyString("M9"), emyString("pin"))` | None ✅（M9 不在 tech，静默 None 不落盘——N1 typo_layer 负面可行） |
| P5e 存盘+关 | `dbSaveCV(cv)` → True；`dbCloseCV(cv)` | True ✅ |

## 3. 读链 GREEN（P6 读回属性全钉死）

reopen mode="r" → `dbShapeQueryEx(cv2, emyBoxF(-100,-100,100,100), emyString(""), emyString(""))` → 返回 3 shapes（prBoundary rect + M1/pin rect + vss! label）。**逐属性实测钉死**（judge check_live 读回判分用）：

### 3.1 通用（emyRect / emyText 共有，在 SleHierData `s` 上）

| 属性 | 访问 | 实测值 |
|---|---|---|
| 层/purpose | `s.lpName` | `['M1', 'pin']`（list，[layer, purpose]） |
| 层名 | `s.layer` | `'M1'`（str） |
| purpose 名 | `s.purpose` | `'pin'`（str） |
| lpp | `s.lpp` | `'M1.pin'`（str） |
| bbox | `s.bbox` | `[(0.0, 0.0), (0.195, 0.195)]`（两 emyPointF，可 list()） |
| 形类 | `type(s.object).__name__` | `'emyRect'` / `'emyText'` |

### 3.2 label 专属（emyText `obj = s.object`）

| 属性 | 访问 | 实测值 |
|---|---|---|
| 文本 | `obj.text` | `'vss!'` |
| 高度 | `obj.height` | `500.0`（dbu；um = 500/10000 = 0.05，与设计文档 P6 "height=500 dbu=0.05um" 一致） |
| origin | `obj.origin` | emyPointF `(0.0975, 0.0975)`；**不可 list() / 不可 [idx]**，用 `obj.origin.x()` / `obj.origin.y()` 方法取值，或 `str(obj.origin)` 解析 |
| 对齐 | `obj.getAlignment()` | `TextAlign (Name: centerCenter)`（用 `str(...)` 取名或与 enum 比） |
| justify | `obj.justify` | `'centerCenter'`（str，可直接比对） |
| orient | `obj.orient` | `'R0'` |
| font | `obj.font` | `'stick'` |

### 3.3 读回判分要点（build 期 F5 check_live 直接套用）

- 区分 rect pin 图形 vs label：`type(s.object).__name__` ∈ {emyRect, emyText}。
- pin rect 判分：`s.lpName == [layer, 'pin']` + `s.bbox` 与 config 公式期望值比对（tolerance 1e-6）。
- label 判分：`obj.text == pin名` + `obj.justify == 'centerCenter'` + `obj.origin` 用 `.x()`/`.y()` 取值与 rect 中心比对。
- fixture 图形零破坏：prBoundary + 2 rail 的 bbox/计数断言。
- 反硬编：config_b（主判）/ config_c（信号层 M2/M3/M4 + PW/NW）双隐藏档；B-memoriser 发 A 答案 → config_b 几何不匹配 → FAIL。

## 4. build 排期（写进 MEMORY，对核验员可见）

- **r2399（本轮，已完成）**: forge POST /fix 接单 + 本 de-risk probe GREEN + 本报告。forge case 已 pending（核验员可见 fix_note 排期）。
- **r2400（全预算 BUILD，预估 1 round）**: F2 fixture_builder.py（dbCreateLib+attachTechLib+prBoundary+2 rail，config 驱动 a/b/c 三档）+ F4 solve.py live（dbOpenCV mode=a → dbCrtRect×(4+N) + dbCrtLabel×(4+N) → dbSaveCV，保留 JSON emitter 兼容 Gate A）+ F5 check.py check_live（冷子进程真跑 SUT + 读回断言 + live 负面 N1/N3/N4）+ F1 JSON（judge_layers [L0,L1]→[L0,L1,L2.live]，test_rationale 更新）+ F6 task_brief（live 语义）+ F8 negatives（4 改造 + 3 新增）+ F7 reference_submit.zip 重打包 + .75 e2e（ref 三档全绿 + 7 负面全 FAIL）。
- **r2401（收尾，如需）**: jsonl 护栏同步 + negative_selftest 全量重跑 + 公共库零改动复核。

## 5. 复用面（r2400 build 直接复用）

- **本 r2399 probe 脚本**即 F2 fixture_builder + F4 solve 的骨架（写链 7 行 API 全钉死）。
- **本 r2399 读回属性表**即 F5 check_live 读回判分的 API 速查。
- **设计文档 v1.1 §3 三层门 / §4 负面 / §5 F1-F9 文件清单 / §6 验收 9 项**原样可用，仅 §1 viewType 纠正。
- TECHLIB 路径 `/proj/train/AI/libs/TECHLIB_release/TECHLIB` 只读别名 `SFPP_TECHLIB` 挂载方案原样用（build 期 fixture_builder 自带 DEFINE 追加+清理，不手改公共 lib.defs，遵设计文档附录 B 纪律）。
- 冷子进程协议（设计文档 P9）：平台 python3.9 + worker 全量 env dump（262 变量，过滤 BASH_FUNC/含括号行）+ timeout。r2400 build 期 check_live 用 eda_flow sess.run_commands 跑 SUT 即可（sess 已是正确 env），不必自建冷子进程 env。

## 6. 限制声明

- 本轮仅 de-risk 写读链，未实施任何 F1-F9 文件。case 仍为离线纯 Python 题形态，judge_layers 仍 [L0,L1]。
- probe 用 config_a 的 vss! 单 pin + 单 label 示意；完整 4 固定 pin + N 信号 pin + 双隐藏档读回未在本轮跑（r2400 build 期 e2e 覆盖）。
- lib.defs 的 SFPP_TECHLIB 条目在 probe 收尾已清理；sfpp_probe_libD 随 session close 零残留。
