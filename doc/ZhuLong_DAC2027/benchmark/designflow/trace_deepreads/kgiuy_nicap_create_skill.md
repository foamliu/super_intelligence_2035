# Deepread: kgiuy — nicap-create skill (pyAether batch nicap cell generation)

- **trace_source**: user=yinyus, host=hfeg0pfn134 (10.129.35.99), session_file=1795691922471_kgiuy, match_count=118, domain=layout_aether
- **keywords**: drc:296; schematic:192; aether:132; dbget:69; pyaether:67; analog:53; calibre:32; cellview:17 (drc/drcpa is project name false-match; real work = pyAether schematic cell gen)

## User intent (real task)
yinyus 正在创建一个新 skill `nicap-create`：**按 CSV 批量生成各种种类的 nicap 单元**。比既有 `nicapblock-create` 更通用——支持 1S/2S 两种模板，按 CSV 的 `nicapType` 列分派。

## 关键规则（从对话流提炼，逐步确认）
1. **CSV 5 列**：`nicapType, LibraryName, CellName, nc, nr`
   - `nicapType` 仅合法值 `1S`/`2S`，**大小写不敏感**（`1s`==`1S`）；非法值（如 `3S`）→ **直接报错**
   - `nc`/`nr` 直接对应 nicap_2t 实例的属性名（即 NumCol/NumRow）
2. **两个模板**（OA 库 `yinyus_nicap_block`）：
   - 1S 模板 = `nicap_standcell_1S`
   - 2S 模板 = `nicap_standcell_2S`
3. **schematic + symbol 双视图都要读取**
4. **schematic 处理两步**：
   - Step 1：把模板 schematic **全部内容原样复制**到新 cell，不做更改
   - Step 2（按类型区分）：
     - **1S**：instance 名 `C0` → 替换 `nc`/`nr`（取 CSV）；文本 shape `text1` → CSV `CellName`；`text2` → `"nc"x"nr"="nc"` 格式
     - **2S**：schematic 有 `C0`、`C1` 两个 instance（完全相同），取 CSV `nc`/`nr` **同步替换 C0 与 C1**；text1/text2 同 1S
5. **模板实况**（pyAether 探测所得）：
   - 1S `C0`（TECHLIB/nicap_2t）：nc=439, nr=287, c=629.965p, nlIgnore=verilog
   - 2S `C0`/`C1`（TECHLIB/nicap_2t）：nc=108, nr=479, c=2.58660e-10, nlIgnore=verilog
   - 文本 shape：`text1`、`text2`（layerName='text'）
6. text2 替换格式：`"nc数据"x"nr的数据"="nc"`（即 `{nc}x{nr}={nc}`）

## pyAether API 使用
- `ae.emyInitAether("-adv")` 初始化
- `aeDbOpenCellViewByType` / `dbOpenCellViewByType` 打开模板 schematic
- `aeEmyInstGetParameter` / `dbGetInstParam` 读实例参数
- `dbSetInstParam` / `aeEmyInstSetParameter` 写实例参数
- `getProps()` 枚举实例属性
- noteSymbol / text shape 读取与替换

## 造题设计（L1 produce-task）
- **deliverable**: `submit.zip` 含 `nicap_create.py`（pyAether 批量生成脚本）
- **核心可离线测试**: 脚本须暴露纯 Python `plan_rows(csv_path)` → 返回 build plan 列表（不调 pyAether），含每行 template/CellName/nc/nr/text1/text2/targets；非法 nicapType 报错
- **A（可见）**: example CSV（1S+2S 几行，特定 nc/nr/CellName）+ 模板规则说明
- **hidden B**: 不同 CSV（不同 nc/nr/CellName + 一行非法 nicapType=3S 必须被拒）
- **check** 跑 `plan_rows(B)` 验 ≥10 条独立断言（行数/拒绝/大小写/模板分派/CellName/nc/nr int/text1/text2 格式/C0 vs C0+C1/API 名引用 anti-hardcode）
- **anti-hardcode**: B 值与 A 全异；断言 text2 = f"{nc}x{nr}={nc}" 用 B 的真实 nc；API 名须出现
- **L1-boundary 理由**: OA 库 `yinyus_nicap_block` 在 yinyus 机 (10.129.35.99)，.75 pyAether 沙盒无此库，无法真跑 cell 创建；纯 Python plan 逻辑可离线验证，pyAether API 调用以"API 名引用"断言拦截 hardcode

## 82→99 msg 流（摘要）
- 0-9: 读 nicapblock-create skill，改 example_data.csv 一行
- 10-34: 新建 nicap-create skill，逐步确认需求（nicapType/模板/CSV 列）
- 35-54: 写 SKILL.md（双视图/schematic 两步/1S vs 2S C0+C1）
- 55-90: pyAether 探测模板实例参数（C0/C1 nc/nr/c/nlIgnore + text1/text2 shape）
- 91-99: 确认 nc/nr 列名 + text1（非 test1）+ text2 格式 "{nc}x{nr}={nc}"
