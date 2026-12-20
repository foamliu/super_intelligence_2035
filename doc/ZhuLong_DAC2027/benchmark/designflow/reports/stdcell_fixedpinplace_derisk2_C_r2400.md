# StdcellFixedPinPlace-001 de-risk extension (r2400) → GREEN

- 日期: 2026-12-08
- session: `default_stdcell_derisk2_C_stdcell_derisk2_C_0`（已零残留关闭，workdir cleaned）
- 性质: r2399 de-risk 的补强。r2399 只验了 config_a 的 vss! 单 pin（M1/PW/NW）；本轮补验 **M2/M3/M4 信号 pin 层**（config_b 用 M3，config_c 用 M2/M4/M3）——这是 BUILD 前唯一未验的关键假设。若 M2/M3/M4 不在 SFPP_TECHLIB 则整个 BUILD 不可行。

## 0. 结论

**M2/M3/M4 全 GREEN。** config_b（M3 信号 pin A/Y）+ config_c（M2/M4/M3 信号 pin IN/OUT/EN）完整 4 固定 + N 信号 pin 写链 + 读回断言全过。r2400 BUILD 的最后一个未验假设闭合。

## 1. 关键 API 纠正（r2399 de-risk 报告的一处错误）

r2399 de-risk 报告 §3.1 写 `s.lpName`（在 SleHierData 上）返回 `['M1','pin']`。**实测证伪**：`SleHierData` 对象**没有** `lpName`/`purpose`/`lpp` 属性（`AttributeError`）。

**正确访问路径**（r2400 实测钉死）：

| 属性 | 访问 | 实测值 |
|---|---|---|
| 层名 | `s.layer`（SleHierData 上） | `'M1'`/`'M3'`/`'prBoundary'`（str） |
| purpose | `s.object.purpose`（在 emyRect/emyText 上） | `'pin'`/`'drawing'`（str） |
| lpp | `s.object.lpp` | `'M1.pin'`（str） |
| lpName | `s.object.lpName` | `['M1','pin']`（list） |
| 层名(rect) | `s.object.layerName` | `'M1'`（emyRect 有；emyText 无 layerName 但有 lpName） |
| bbox | `s.bbox` | emyBoxF，2 点形式 `[(x0,y0),(x1,y1)]` 或 4 元组；含 emyPointF **不可 round()**，需 `float()` 转换 |
| 形类 | `type(s.object).__name__` | `'emyRect'`/`'emyText'` |

emyText 专属（在 `s.object` 上）：`obj.text`、`obj.justify`（str `'centerCenter'`）、`obj.height`、`obj.orient`、`obj.origin`（emyPointF，用 `.x()`/`.y()` 取值）。

**BUILD 期 F5 check_live 读回判分必须用 `s.object.purpose`/`s.object.lpp`，不要用 `s.lpName`。**

## 2. 写链 GREEN（config_b + config_c 全 4+N pin）

fresh session 逐条实跑（`from pyAether import *` 是必须的——run_code env 不自动 star-import；r2399 也得这样）：

| 探测项 | config_b | config_c |
|---|---|---|
| TECHLIB 挂载 (`techOpenTechLib`) | True | True |
| `techGetTechLib` | SFPP_TECHLIB | SFPP_TECHLIB |
| `dbOpenCVByType(viewType="layout", mode="a")` | True | True |
| 信号 pin dbCrtRect (M3 / M2,M4,M3) | A,Y rect=True | IN(M2)/OUT(M4)/EN(M3) rect=True |
| 信号 pin dbCrtLabel | A,Y label=True | IN/OUT/EN label=True |
| `dbSaveCV` | True | True |

**M2/M3/M4 三层全部 dbCrtRect+dbCrtLabel 返回非 None（True），dbSaveCV=True。** 关键假设闭合。

## 3. 读回断言 GREEN（tally + label 双重）

config_c（fresh，17 shapes = 1 prBoundary + 2 M1 rail + 4 固定 rect + 3 信号 rect + 7 label）tally：
```
{'prBoundary.drawing':1, 'M1.drawing':2, 'M1.pin':4, 'PW.pin':2, 'NW.pin':2,
 'M2.pin':2, 'M4.pin':2, 'M3.pin':2}
```
labels（text, layer, purpose, origin.x, origin.y, justify 全对）：
```
vss!(M1,0.09,1.09) vcc!(M1,0.09,3.91) vbn!(PW,0.09,1.31) vbp!(NW,0.09,3.69)
IN(M2,0.4,2.5) OUT(M4,8.0,2.5) EN(M3,4.2,2.5)  -- 全 centerCenter
```
config_b（M3 信号 pin A/Y）同样 ALL-GREEN。

## 4. BUILD 期一处坑（mode="a" 累积）

config_b 读回 30 shapes（应为 17）——因为 mode="a" 在**已存在**的 cellview 上追加（前一次失败 run 已建过同名 cv），pin 翻倍。tally 仍 ≥ 预期所以断言过，但 BUILD 期 fixture_builder **必须**：
- 用 `dbOpenCVByType(..., mode="w")` 新建/覆盖，或
- 先 `dbPurgeCell`/删旧 cv，或
- 用唯一 cellname（如带 config hash）避免累积。

否则 B-memoriser 在脏 cv 上可能误判。F2 fixture_builder 须显式处理。

## 5. pyAether env init 要点（BUILD 期 check_live 冷子进程用）

- `run_code` env **不自动** star-import pyAether；脚本首行须 `from pyAether import *`（r2399 也是）。
- `emyInitAether()` 存在但**不必**调（DB/tech API 在 star-import 后直接可用；emyInitAether 是 GUI 用）。
- `import os` 须显式（env 不自带）。
- lib.defs 追加 `DEFINE SFPP_TECHLIB /proj/train/AI/libs/TECHLIB_release/TECHLIB` 只读别名方案原样可用。

## 6. BUILD 状态

- 本轮**未动**任何 case 文件（case 仍 [L0,L1] 离线题，未破）。仅 .75 probe + 本报告。
- BUILD（F2/F4/F5/F1/F6/F8/F7 + e2e）仍待实施，需 v1.1 设计文档明确交付件契约（candidate pin_place.py 是否驱动 pyAether 建 cv，还是 judge 在 check_live 从 JSON 建 cv）。本轮证据已为两种契约都铺平路：
  - 契约 A（candidate 建 cv）：F4 solve_live 骨架 = 本 probe 的 build_and_readback 写链。
  - 契约 B（judge 从 JSON 建 cv）：F5 check_live 用本 probe 写链把 candidate 的 JSON pin 落成 cv 再读回。
- 排期：拿到 v1.1 契约确认后，1 个全预算 round 可闭合 BUILD（写链/读链全 GREEN，无未知）。

## 7. 残留说明

- `.75:~/lib.defs` 的 `SFPP_TECHLIB` 条目保留（只读别名，harmless；r2399 也保留；concurrent EncloseSide1 session 可能共用，不宜删）。
- `.75:~/sfpp_probe_b/`、`~/sfpp_probe_c/` scratch lib 目录残留（session workdir 已 cleaned，但 HOME 下 lib 目录不在 workdir 清理范围；harmless，可后续清）。
