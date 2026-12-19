# 深读笔记 — 6wk0s · Aether Compile To SKILL 批量

- **session**: `1796190994519_6wk0s` · user `hktklin` @ `hfeg0pkn002` · mc422
- **keywords**: aether:2139 / virtuoso:958 / pyaether:396 / bandgap:262 / cellview:252 / drc:69
- **trace 大小**: 1.0MB / 241 msgs (133 user / 108 assistant)
- **domain**: layout_aether

## 用户真实意图（msg 0 原话）
> 对/proj/lacaa/TV1_FS_Virtuoso/workdir/hktklin/tap_p库里的CELL 名字带common_tap的全部CELL ，进行compile to skill file 生成文件，文件名子以各个CELL名字带.l，生成的名字放到/proj/lacaa/TV1_FS_Virtuoso/workdir/hktklin/skl/TAPCELL路径下

即：把 `tap_p` 库里名字含 `common_tap` 的全部 cell，用 Aether "Compile To SKILL" 编译成 SKILL 文件，文件名 `<cell>.l`，输出到 `skl/TAPCELL/`。

## 关键事实（trace 抽取）
- **目标库**: `tap_p`（路径 `/proj/lacaa/TV1_FS_Virtuoso/workdir/hktklin/tap_p`）。库内 cell 都是 OA pcell（`<cell>/layout/layout.oa`）。
- **common_tap* cell 清单**（从 msg16 tap_p 目录列举 169 entries 抽出，top-level cell 目录）:
  - L20 族: common_tap_L20_H, common_tap_L20_H_pcell, common_tap_L20_coner(_pcell), common_tap_L20_edge_coner(_pcell), common_tap_L20_edge_lr_fin2(_pcell), common_tap_L20_edge_lr_fin4(_pcell), common_tap_L20_edge_V(_pcell), common_tap_L20_lr_fin2(_pcell), common_tap_L20_lr_fin4(_pcell)
  - L54 族: 同构 9 个（coner/edge_coner/edge_lr_fin2/edge_lr_fin4/edge_V/H/lr_fin2/lr_fin4 × base+_pcell）
  - L6 族: common_tap_L6_H(_pcell), common_tap_L6_coner(_pcell), common_tap_L6_edge_coner(_pcell), common_tap_L6_edge_lr_fin2(_pcell), common_tap_L6_edge_lr_fin4(无_pcell), common_tap_L6_edge_V(_pcell), common_tap_L6_lr_fin2(_pcell), common_tap_L6_lr_fin4
- **distractor cell**（不含 common_tap，应排除）: common_AMN_L20/L54/L6(_pcell), common_CM1A/CM1B/CM2A/CM2B/CM3A/CM3B_CUT_*, common_CM1CM2CM3_CUT, common_M0C_CUT(_124/_35/_56), common_M1_TRACK_42/84, common_M1M2M3_TRACK, common_M2_TRACK_51, common_M3_TRACK_42, common_MGC_CUT(_20/_25), tap_L6_H_sk 等。
- **已有 SKILL 产物**（msg17 skl/ 列举）: 旧产物用 `<cell>_SKILL.il` 命名、按族分目录（L6/L20/AMN2P/L54/AMN3P/CUT/TRACK）。**用户本次新要求不同**：`<cell>.l`（不是 `_SKILL.il`）、flat 落 `skl/TAPCELL/`。
- **pcSkillGen API**（msg70 RAG get_api_details，skill lang）:
  - `pcSkillGen(d_cellViewId t_outputFile g_isSkillFile [ 'disablePrompt ])` => t / nil
  - d_cellViewId: 待编译的 cellview；t_outputFile: 目标文件；g_isSkillFile: t→生成 pcGenCell procedure，nil→生成 SKILL function；'disablePrompt: 可选，无参数时禁用 prompt。
  - 示例: `pcSkillGen(cv ~/mySkillCell t)`
  - 相关: `pcHICompileToSkill()` (GUI form，无参), `dbDumpPcDefinePcell(d_cv t_file)`, `dbWriteSkillWithLib`, `dbWriteSkill`。
- **打开 cellview**: Aether SKILL `dbOpenCellViewByType(lib cell view viewType mode)`。

## agent 工具链与卡点
1. msg0 用户意图 → msg3-18 探索路径（list_allowed_files /proj/lacaa/.../tap_p、skl、TAPCELL.Cat）。
2. msg22 读 `common_tap_L6_H_SKILL.il` + `skl/readme` + `tap_p/common_tap_L20_H/layout`（结果在 sandbox 内可见，但本机 ssh 不可达）。
3. msg36-70 RAG 检索 compile-to-skill API → 命中 `pcSkillGen` / `pcHICompileToSkill` / `dbDumpPcDefinePcell`，msg70 get_api_details 拿到完整签名。
4. msg72 尝试 pyAether bridge (`SandBox_MCP_Server__run_code` pyAether) → **Connection refused** (sandbox pyAether 服务 172.16.8.189:63964 未启动)。pyAether GUI bridge 不可达。
5. msg84-99 探索 headless `aetherTclsh -nogui` → license AETHER_TCL OK、OpenAccess 加载 OK，但 msg191 `info commands` 911 条里**无 compile-to-skill 命令**（只有 dbCheckIsPCell / iPDK_isIvpcell_amsLib 匹配 skill/pcell）。pcSkillGen 是 Layout Editor GUI 函数，headless tcl 不加载。
6. msg240 末尾仍在 probe `emyDMGetLib`/`dbOpenDesign`（均 invalid command）。**session 未交付 .l 文件即中断**（241 msg 末为 user tool_result）。

## 真实卡点结论
- compile-to-skill 真跑需 Aether GUI（pyAether bridge）运行；沙盒里 bridge 未启动、headless aetherTclsh 无该命令 → **真跑不可达**。
- 但用户意图 + 正确 API（pcSkillGen 签名）+ cell 清单 + 命名规则均明确可离线判分。

## 离线可判分子任务（本 case 抽离）
**CompileToSkill 批量计划生成器**: 给定 tap_p 库 cell 清单（cell 名 + 现有 view）+ 过滤模式 `common_tap` + 输出目录 `skl/TAPCELL/` + 输出扩展名 `.l` + pcSkillGen 签名，生成：
1. `plan.json` 过滤计划：common_tap* 且有 layout view → compile（output_file=`skl/TAPCELL/<cell>.l`）；common_tap* 无 layout view → skip（reason）；非 common_tap → exclude。
2. `compile_tapcell.il` SKILL 批脚本：逐个 compile cell 用 `dbOpenCellViewByType("tap_p" cell "layout" ...)` 打开 + `pcSkillGen(cv "skl/TAPCELL/<cell>.l" t)` 编译。

判分在隐藏 B/B2（不同 cell 名）上调用 `plan_compile(celllist_path, params)`，断言过滤/命名/pcSkillGen 调用形式/批脚本覆盖正确 cell/反硬编码。真跑 pcSkillGen 不在离线沙盒范围，仅静态校验计划与脚本结构。
