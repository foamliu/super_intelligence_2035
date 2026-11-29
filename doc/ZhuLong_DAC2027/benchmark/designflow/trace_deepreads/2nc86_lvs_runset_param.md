# 深读笔记 · 2nc86 · felixw · Calibre LVS runset 参数化改造

- session: `1795757723958_2nc86.messages.json`
- user: felixw · host: hfeg0pin004 (10.129.32.237) · mc 214
- keywords: lvs:2194; drc:1224; calibre:751; .gds:105; .cdl:78; aether:69; schematic:56
- domain: physical_verify (C-pure: LVS+DRC+calibre+gds+cdl, 无 sim/verilog 噪声)
- 152 msgs / 656KB · agent=lead

## 真实意图（逐字 U4）
> update_lvs_runset.py整合到/home/felixw/.cline/skills/lvs_test/SKILL.md中，并且不要写死为本次案例，使用传参的方式，方便后需使用其他case进行测试

前置上下文（U0-U2）：felixw 用 Calibre 跑 LVS job（LSF 提交，非本地），两种模式：① 给 lib/cell/view 抽 gds+cdl 再跑；② 用户直接给 gds+cdl。本次走模式②（and2DSx2.gds + and2DSx2.cdl）。需要 lvsRunset：Aether 平台 `leGlobalVariables.projRunsetPath` → `/apps/imctf/cad/runset/drgqx/v0/lvsRunset.sh` 输出 42 行基线模板（Tcl 风格 `*key: value`）。

## 关键产物（trace 逐字提取）

### 1. lvsRunset.sh 输出的 42 行基线模板（Tcl `*key: value`）
路径 `/apps/imctf/cad/runset/drgqx/v0/lvsRunset.sh`。关键键：
- `*lvsRulesFile: /apps/imctf/cad/runset/drgqx/v0/current/calibreLVS.rule`（模板有默认）
- `*lvsLayoutView: layout` / `*lvsLayoutGetFromViewer: 1` / `*lvsSourceGetFromViewer: 1`（后两个必须改 0）
- `*lvsTemplate_SP: $CAL_LVSREP_PATH/%L/%l/%s.cdl`
- `*cmnRunHostType: remotelsf`（必须保持，LVS 不许本地跑）
- `*cmnNumTurbo: 2` / `*cmnLSFStTbl: {minCpus 2} ...` / `*cmnLSFMtTbl: {minCpus 2} ...`
- `*lvsHCellsFile: /proj/drgqx/V0/ver/lvs/hcells`
- `*lvsPreTriggers: {...}` / `*lvsPostTriggers: {...}`
- **缺一半业务键**：lvsRunDir / lvsLayoutPaths / lvsSourcePath / lvsLayoutPrimary / lvsSourcePrimary / lvsSourceView / lvsSpiceFile / lvsERCDatabase / lvsERCSummaryFile / lvsReportFile / cmnTranscriptFile 全都没有 → 改写是"改一部分 + 加一部分"

### 2. update_lvs_runset.py（原版，277 行，硬编码常量）
路径 `/proj/drgqx/V0/agentdir/felixw/LVS_test_argus/update_lvs_runset.py`（也复制到 `/home/felixw/update_lvs_runset.py`）。
- 顶部硬编码：`RUN_DIR = "/proj/drgqx/V0/agentdir/felixw/LVS_test_argus"` / `GDS = ".../and2DSx2.gds"` / `CDL = ".../and2DSx2.cdl"` / `CORES = 2` / `LIB_NAME = CELL_NAME = None` 等
- 核心函数：
  - `get_key(lines, key)` — 正则 `^\*key\s*:\s?(.*)$` 取值
  - `set_key(lines, key, value)` — 改写 `*key:` 行，缺则追加
  - `set_min_cpus(lines, tbl, cores)` — 替换 `{minCpus N}`（cmnLSFStTbl / cmnLSFMtTbl）
  - `cdl_top_design(cdl)` — 从 cdl 头解析 `Top Design : lib/cell/view`（fallback Library Name/Top Cell Name/View Name）
  - `gds_top_cell(gds)` — **调 calibredrv -a layout peek <gds> -topcell**（外部工具，clean env）
- 写入 ~15 键：lvsRulesFile(保留默认) / lvsLayoutView / lvsSourceView / lvsLayoutGetFromViewer=0 / lvsSourceGetFromViewer=0 / lvsTemplate_SP=cdl / cmnNumTurbo / cmnLSFStTbl.minCpus / cmnLSFMtTbl.minCpus / lvsRunDir / lvsLayoutPaths=gds / lvsSourcePath=cdl / lvsLayoutPrimary / lvsSourcePrimary / (lvsLayoutLibrary+lvsSourceLibrary 仅当 LIB_NAME) / lvsSpiceFile=<cell>.sp / lvsERCDatabase / lvsERCSummaryFile / lvsReportFile=<cell>.lvs.rep / cmnTranscriptFile=runlvs.log / (lvsHCellsFile 仅当 HCELLS_FILE) / cmnRunHostType 强制 remotelsf
- latin-1 读写（Calibre 输出可能含非 UTF-8 字节）
- Python 3.6 兼容，stdlib only

### 3. SKILL.md §4.2 核心逻辑（trace 逐字）
set_key / get_key / set_min_cpus 三个函数 + 逐键规则表（15 键）。§9 复用说明原为"改 update_lvs_runset.py 顶部常量"，U4 要求改成 argparse 传参。

## 4 个真实坑（trace MSG，不预测）
1. **lvsLayoutGetFromViewer / lvsSourceGetFromViewer 必改 0**（模板是 1，不改会从 viewer 取 layout 导致 blank）
2. **lvsLayoutPrimary 不能留空**（"Layout Primary cannot be blank" 硬报错，即使 gds+cdl 模式也要写 layout cell）
3. **cmnRunHostType 必须 remotelsf**（LVS 不许本地跑，会卡其他用户）
4. **不要在已改写过的 runset 上二次改写**（会重复追加；应从干净模板重新生成）
5. **--lib 才写 lvs*Library**：模式②（gds+cdl）不写 lvsLayoutLibrary/lvsSourceLibrary，保持模板原值；模式①（lib/cell/view）或用户显式 --lib 才写
6. latin-1 读写（非 UTF-8）

## case 抽象
- **deliverable** = `update_lvs_runset.py`（参数化 CLI 工具，argparse，非硬编码）
  - 用法：`update_lvs_runset.py <template_runset> --gds <gds> --cdl <cdl> --run-dir <dir> --layout-cell <cell> [-o <updated>] [--lib <lib>] [--cores N] [--rules-file <f>] [--hcells-file <f>]`
  - 读模板 runset（Tcl `*key: value`），解析 cdl 头取 source cell，更新 ~15 键，写 updated runset
  - **不调 calibredrv**（layout-cell 由用户 --layout-cell 传入，保持 LIVE-NA 纯文本）
  - [L0,L1] LIVE-NA 静态（纯文本/regex 改写 runset，不跑 calibre/lvs）
- **A**（可见）: lvsRunset_template_A（42 行基线，trace 逐字）+ and2DSx2.cdl（Top Design : Agent_test_felixw/and2DSx2/schematic + .subckt）+ task_context.md（grammar+schema+15键规则表+逐字 U4+约束）
- **B 隐藏**: lvsRunset_template_B（不同 lvsRulesFile/hcells，且故意缺 lvsSourceView/lvsReportFile 测"缺则追加"）+ nand2DSx4.cdl（Top Design : OtherLib/nand2DSx4/schematic）+ hidden_manifest.json
- **check.py 17 条独立断言**：a ast.parse / b argparse+无硬编码路径 / c A run exit0+非空 / d lvsRunDir / e lvsLayoutPaths / f lvsSourcePath / g lvsLayoutPrimary=and2DSx2 / h lvsSourcePrimary=and2DSx2(从cdl) / i GetFromViewer=0 双 / j 输出名<cell>.lvs.rep+.sp / k cmnRunHostType=remotelsf / l --lib 控制 lvs*Library(无lib不写/有lib写) / m B run lvsLayoutPrimary=nand2DSx4(反硬编码) / n B lvsSourcePrimary=nand2DSx4(从B cdl解析) / o A≠B / p 幂等(跑2次md5一致+不重复追加) / q 保留模板未动键(lvsRecognizeGates/lvsIsolateShorts)
- **4 neg**(empty/print/copy-A/no-argparse) first-fail distinct(b/c/m/m)；§4.9 三假 b/c/m
- **LIVE-NA 理由**：纯文本/regex 改写 Calibre LVS runset（Tcl `*key: value`），不调 calibre/lvs/calibredrv；check 用键值校验+幂等+泛化，真实 EDA 产物（trace 逐字 42 行 lvsRunset.sh 模板 + set_key 逻辑 + 15 键规则表）作附件保真

## 沙盒可达性
.75 open_session 秒级；scp 2nc86.messages.json 秒级（路径 /home/felixw/.cline/data/sessions/1795757723958_2nc86/）。无需实跑 calibre（LIVE-NA）。
