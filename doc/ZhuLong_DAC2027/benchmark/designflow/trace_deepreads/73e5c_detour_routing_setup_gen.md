# Deepread: 73e5c — Detour Routing Check user_setup 模板生成

## Trace 来源
- slug: `1796399375631_73e5c` · user: shaoli · host: hfeg0pkn005 · mc=399 · domain: physical_verify
- 原件(.75): `/home/shaoli/.cline/data/sessions/1796399375631_73e5c/1796399375631_73e5c.messages.json` (1.14MB, 457 msgs, 9 真人 user_input)
- 关键词: lvs:527 calibre:427 drc:330 aether:264 pyaether:211 netlist:298 lib.defs:198 schematic:197

## 用户真实意图（逐条 USER）
- #0: 参考 `CXMTleDetourRoutingCheck.py`（原弹 GUI）→ 训练成 skill（去 GUI）；测试目录 `/home/shaoli/.cline/skills/cxmt_cad_detour_routing_check/script`
- #1/#3/#4: 用 config `/proj/dscqa/V0/ver/perc/stdcells_ac/and2LVSx1_pc60/DetourRoutingCheck_cad/user_setup` 跑一版 check（连跑 3 次验证稳定性，结果 CHECK(s) PASSED + 5 层全 0）
- #2: 跑完是否自动拉起 RVE 窗口
- **#5 (msg 297) — 本 case 核心**: 给一个 config 模板（参考 `/apps/imctf/cad/script/DetourRoutingCheck/user_setup`），其中 7 个变量要替换：
  - PROCESS ← `leGlobalVariables.process`
  - PROJECT ← `leGlobalVariables.project`（用户误写第二个 PROCESS，assistant 纠正）
  - VERSION ← `nth(2, parseString(getWorkingDir(), '/'))` ← **用户给的表达式有 bug**
  - RUNSET_PATH ← `leGlobalVariables.projRunsetPath`
  - SPICE_TOP ← 当前 cellName
  - GDS_TOP ← 当前 cellName
  - SPICE_PATH ← 参考脚本 `runDetourRoutingCheckexportCDL` 函数导出
- #6: 调 skill 当用户说「当前 lib cell 跑个检查」
- #7: run 目录在哪
- #8: 跑 stdcells_ac and2LVSx1_pc60 的 detour routing check 并自动打开结果

## Assistant 关键发现与产出（msg 297-366）
1. **VERSION bug 实证**: `nth(2, parseString(cwd,'/'))` 因 parseString 保留前导空串，nth(2) 永远偏移一位：
   - cwd=`/proj/ddgoa/V0_20260608/ver` → nth(2)=`ddgoa`（project，非 version）
   - cwd=`/home/shaoli/xxx` → nth(2)=`shaoli`（用户名）
   - 修法：VERSION 从 `projRunsetPath` 末段取（`.../runset/ddgoa/v0_20260608` → `v0_20260608`）
2. **export_cdl 坏因**: `emy2netlist -libdef lib.defs` 但原脚本只在 `shdesign.cxmt.com` 域名分支软链 lib.defs，其他机器漏 → `Cannot open top:...schematic`。修法：两分支都必需 + `_lib_defs_defines()` 校验
3. **lib.defs 有 ≠ 对**: cwd 里 `/home/shaoli/lib.defs` 只 DEFINE `RC_Verify_newlib`（别的项目遗留），加校验自动切到 `/proj/<project>/<version>`
4. **GDS_PATH 增补**: 后续补 `stream_out_gds` + `check_layout_saved()`（防 asOut 导未存盘版图）
5. 最终 `make_user_setup()` 实测输出（cell=AF_FsAryDecCtrl2）：
   - PROCESS=cxmtG4C PROJECT=ddgoa VERSION=v0_20260608 RUNSET_PATH=/apps/imctf/cad/runset/ddgoa/v0_20260608
   - SPICE_TOP/GDS_TOP=AF_FsAryDecCtrl2 SPICE_PATH=.../AF_FsAryDecCtrl2.cdl(8721B 真导出) GDS_PATH=.../AF_FsAryDecCtrl2.gds(122880B 真导出)
   - 131 行模板结构逐字保留，只改值行；17 key 回读校验

## 参考模板结构（/apps/imctf/cad/script/DetourRoutingCheck/user_setup, 131 行）
8 个待替换字段（值=""）: PROCESS / PROJECT / VERSION / RUNSET_PATH / GDS_PATH / GDS_TOP / SPICE_PATH / SPICE_TOP
保留默认字段: ENABLE_VIRTUAL_CONNECTION=0, ENABLE_LAYOUT_TEXT_FILE=0, ENABLE_TOP_ONLY=0, ENABLE_INCLUDE_PORT=1, ENABLE_BBOX_METHODOLOGY=1, PHYSICAL_WIRELENGTH_THRESHOLD=1.3, MIN_PHYSICAL_WIRELENGTH=20, LOWER_LAYER=0, UPPER_LAYER=4, CHECK_CELL_WITH_LAYOUT_VIEW="*", NXF="", NETS="*", TEXT="layout.text"

## Case 合成决策
- **任务形态**: L1 离线文本处理 — 给模板 + pyAether context JSON，生成 configured user_setup（8 变量替换）
- **核心牙**: VERSION 必须从 projRunsetPath 末段取（非 nth(2) trap）；SPICE_PATH/GDS_PATH 按 runDir+cellName 规则构造
- **A 可见**: 模板(真件) + context_A(cxmtG4C/ddgoa/v0_20260608/AF_FsAryDecCtrl2)
- **B 隐藏**: 模板(同结构) + context_B(cxmtG5_CIP/dscqa/V0/and2LVSx1_pc60，来自 trace #1)
- **check.py**: 14 断言（8 字段 + 无空引号 + 默认字段保留 + 反硬编码A + 3-seed 确定性）
- **negatives**: empty_shell / hardcoded_B / nth2_version(踩 trap) / only_print
