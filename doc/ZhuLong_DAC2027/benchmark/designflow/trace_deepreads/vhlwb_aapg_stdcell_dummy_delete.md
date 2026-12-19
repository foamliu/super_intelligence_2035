# Deepread: vhlwb — ellawu AAPG stdcell dummy add+delete + skill doc 回填

- **trace**: `1795944798458_vhlwb.messages.json` (ellawu@hfeg0pnd002, mc232, 134 msgs, 2026-11-29)
- **keywords**: drc:870 / lvs:752 / calibre:463 / .gds:240 / pyaether:186 / cellview:101 / aether:80
- **domain**: physical_verify (AAPG AA/PG dummy fill + delete, Calibre DRC deck, pyAether live)

## 用户意图流（real task summary）
1. **[0] add stdcell dummy**: 用 `/home/ellawu/Desktop/agent/AAPG_dummy_tool.md` skill 给当前打开的版图添加 stdcell AA/PG dummy。
   - 检索存活 pyAether 引擎：`mdeGetCurrentLibCellView()` headless 返回空 → 回退 `emyDesign_getOpenDesigns()`，过滤 TECHLIB/aetherReNbkI → 定位 `stdcells_ella/dlyg0of8LVSs1_ut/layout`。
   - 复用 G4C deck `dlyg0of8LVSs1_ut_stdcel.rule`（单 deck 同填 AT4.DUMMY2 + PG.DUMMY，layerMap cxmtV2B：AT4.DUMMY2 4/19、PG.DUMMY 30/4）。
   - 流水线：asOut 导出 GDS → sed 改 LAYOUT PATH → bsub `-q fqueue3` calibre `-drc -hier` 填充 → asIn 导入 → 写 removeFlag → 存档 `auto_pgdm/dlyg0of8LVSs1_ut_auto_pgdm`（6×AT4.DUMMY2 + 9×PG.DUMMY = 15 shapes 带 removeFlag）。
2. **[108] rundir 是什么**: 用户问 runDir 含义。答：add 工具的独立工作目录（每 cell 一子目录，根 `/proj/drvqa/V0/ver/drc/AA_PG_Dummy/stdcells_ella/`），可覆盖。本次复用了已存在的 `/proj/drvqa/V0/workdir/ellawu/g4stdcell_dlyg0of8LVSs1/`。
3. **[110] 根据删除脚本 rundir 应该是什么**（附 `IMCutDeleteAAPGDummy_for_Stdcel.py`）:
   - **关键发现**：删除脚本**无 runDir 入参**，`logFile = strcat(getWorkingDir(), '/delete.log')` → delete.log 落**进程当前工作目录**。
   - 引擎 cwd = `/proj/drvqa/V0/workdir/ellawu`。
   - 对比 skill §13：规范 rundir 根目录 `/proj/drvqa/V0/ver/drc/AA_PG_Dummy/stdcells_ella/`，每 cell 一子目录。
4. **[116] 必须用规范目录**: 用户要求按 skill §13 走 `/proj/drvqa/V0/ver/drc/AA_PG_Dummy/stdcells_ella/`。mkdir 创建 root + cell 子目录。
5. **[122] 选择 2**: 删源 cell `stdcells_ella/dlyg0of8LVSs1_ut`（layer=Both）。cd 到规范 rundir → 跑删除：源 cell 45 shapes，**0 个带 removeFlag** → 删 0，delete.log 落盘。符合 §13.1 边界（源 design 未被 add 写过 removeFlag → 天然无 dummy 可删）。真正可删对象是存档 cell（15 个带 removeFlag）。
6. **[128] 把修改补充到 skill md**: 在 `AAPG_dummy_tool.md` 末尾追加 **§14 实测回填**（14.1 当前打开版图检索 / 14.2 add 实测 G4C deck / 14.3 add runDir / 14.4 delete 实测）。

## 删除脚本核心逻辑（IMCutDeleteAAPGDummy_for_Stdcel.py，SKILL→py 转换 by lilin）
- **GUI**: `hiCreateRadioField` Delete Layer ∈ {AT4_DUMMY2, PG_DUMMY, Both}（默认 AT4_DUMMY2）；Run Mode ∈ {By Lib, By Cell}（默认 By Lib）；libFld（combo，默认 stdcells_am）；cell list file selector。
- **GetCellIdList**: By Lib → `ae.dmGetObj(lib).cells` 过滤有 layout view 的 → `ae.dbOpenCV(lib,cell,'layout','r')`；By Cell → 读 cell list file（每行 lib/cell/view）→ dbOpenCV r。
- **delete.log**: `logFile = strcat(getWorkingDir(), '/delete.log')` → **无 runDir 入参**，落进程 cwd。
- **DeleteAddedDummy(cellId, logPort, delateLayer)**:
  - `cvid = ae.dbOpenCV(lib, cell, 'layout', 'a')`（append 模式）
  - `shapeList = cvid.shapes` → 逐 shape：`Prop = ae.dbGetPropByName(shape,'removeFlag')`；无 Prop → continue。
  - `delateLayer=='AT4_DUMMY2'` 且 `Prop=='Stdcel_Fill_AADummy2'` → `ae.dbDelete(shape)` + fprintf logPort `'delete AA_DUMMY in library/cell - %s/%s\n'`
  - `delateLayer=='PG_DUMMY'` 且 `Prop=='Stdcel_Fill_PGDummy'` → dbDelete + fprintf `'delete PG_DUMMY in library/cell - %s/%s\n'`
  - `delateLayer=='Both'` → 两个分支都走（AA then PG）
  - `ae.dbSaveCV(cvid)` → `ae.dbChangeCVMode(cvid,'r')` → `ae.dbCloseCV(cvid)`
- **收尾**: `close(logPort)`；`printf('[INFO] : DONE! PLS CHECK LOG FILE -- %s\n', logFile)`；`return ae.aeViewFile(logFile)`

## removeFlag prop 值映射（add 写、delete 读）
- `Stdcel_Fill_AADummy2` → AT4.DUMMY2 layer（AA dummy）
- `Stdcel_Fill_PGDummy` → PG.DUMMY layer（PG dummy）
- 源 design 无 removeFlag → 删除工具天然不动

## 重构为 produce-task（L1，纯 stdlib 模拟器）
**case**: StdcellDummyDeleteSim-001（physical_verify L1）
**deliver**: `stdcell_dummy_delete_sim.py` CLI 模拟删除脚本行为：
- 输入：shapes JSON（cells → shapes[{layer, purpose, props{removeFlag?}}]）+ deleteLayer + runDir + cell-list
- 模拟：逐 cell open append → 逐 shape 查 removeFlag → 按 layer 过滤删除 → 写 delete.log（精确 fprintf 格式）→ save/mode-r/close
- 输出 JSON：{rundir_report{script_has_rundir_param: false, log_mechanism: "getWorkingDir()", delete_log_path}, cells:[{lib,cell,deleted_count,aa_deleted,pg_deleted,surviving_shapes,opened_mode,saved,closed}], delete_log_content, done_message}
- **反硬编码**：B 用不同 shapes（混合 AA/PG/no-flag/decoy-prop，多 cell，不同 deleteLayer）
- **k≥10 断言**：① delete.log 路径=runDir/delete.log（脚本无 runDir 入参）② AT4_DUMMY2 只删 Stdcel_Fill_AADummy2 ③ PG_DUMMY 只删 Stdcel_Fill_PGDummy ④ Both 删两者 ⑤ 无 removeFlag 的 shape 永不删 ⑥ decoy removeFlag 值（如 OtherFlag）不删 ⑦ delete.log 内容匹配 fprintf 格式 ⑧ 每 cell deleted_count 正确 ⑨ surviving_shapes 正确 ⑩ CV 流程标记（open append/save/mode-r/close）⑪ 空 cell list → 空 delete.log + DONE

## .75 eda_flow MCP REACH_OK
open_session 秒级 + ssh hfeg0pnd002 scp vhlwb.messages.json (729KB) + read uploads/IMCutDeleteAAPGDummy_for_Stdcel.py 全通。
