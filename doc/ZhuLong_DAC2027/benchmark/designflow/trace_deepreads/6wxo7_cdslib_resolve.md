# 6wxo7 — cds.lib 库解析与公共/自建分类

trace: `1796341061094_6wxo7` · user tinliu · host hfeg0pkn003 · mc419 · engine virtuoso
cwd `/home/tinliu/agentdir/ntaca/V0_CMOS` · 307 msgs · 1.09MB

## 用户意图（多子任务 session）
1. **MSG 0-33** 查看公共 cds.lib 有多少库 → 找到 `/proj/ntaca/V0_CMOS/cds.lib`，12 个 DEFINE。
2. **MSG 34-47** 私人 cds.lib 在 `/proj/ntaca/V0_CMOS/workdir/tinliu/cds.lib`，用户名 tinliu。问「多少个库，多少公共多少自建」→ 18 个（12 公共 via INCLUDE + 6 自建 via DEFINE）。
3. **MSG 48-51** cp 库有多少 cell → 10 个。
4. **MSG 52-114** 查看 nc cell 电路图分析结构 → agent 写 SKILL（dbOpenCellViewByType + dbStartGenInstHeader/Net/Term）提取 7 端口/55 实例/24 net。
5. **MSG 115-307** 建 temp 库 + ota5 五管 OTA schematic（多轮 SKILL 调试，未完整交付）。

## 抽取的子任务（MSG 34-47，已交付，离线可判分）
**cds.lib 解析器**：用户的私人 cds.lib 用 `##SOFTINCLUDE` / `INCLUDE` / `DEFINE` 编排库来源。要解析整条 include 链，统计总库数，分类公共（INCLUDE 引入）vs 自建（main 文件本地 DEFINE），处理 DEFINE override（同名 last-wins）、comment 跳过、missing include 警告。

### 真实文件内容（从 trace tool_result 忠实抽取）
**公共 cds.lib** (`/proj/ntaca/V0_CMOS/cds.lib`)：12 个 DEFINE（basic / hlmc22hv / intDev / ntaca_cmos_{analog,array,core,digital,esd,io,stdcells,top,work}）。

**私人 cds.lib** (`/proj/ntaca/V0_CMOS/workdir/tinliu/cds.lib`)：
```
##SOFTINCLUDE $CICHOME/share/cdssetup/cds.lib
INCLUDE /proj/ntaca/V0_CMOS/cds.lib
DEFINE cp /proj/ntaca/V0_CMOS/workdir/tinliu/cp
DEFINE sushii /proj/ntaca/V0_CMOS/workdir/tinliu/sushii
DEFINE fish232 /proj/ntuot/V0_hl22hv/workdir/tinliu/fish232
DEFINE patent /proj/ntaca/V0_CMOS/workdir/tinliu/patent
DEFINE bl_setup /proj/ntaca/V0_CMOS/workdir/tinliu/bl_setup
DEFINE bl_setup_back /proj/ntaca/V0_CMOS/workdir/tinliu/bl_setup_back
```

### 关键牙齿点（判分依据）
1. **`##SOFTINCLUDE` 是注释**：cds.lib 中 `#` 起首为注释，故 `##SOFTINCLUDE` 整行被跳过——$CICHOME 那行系统库**不计入**。agent 自己在 MSG 39/47 也曾犹豫，最终判 commented out。朴素解析器把 ##SOFTINCLUDE 当 active 会多算 3 个系统库。
2. **INCLUDE 递归**：INCLUDE 引入公共 cds.lib，得 12 个公共库。
3. **DEFINE 分类**：main 文件本地 DEFINE = 自建（6 个：cp/sushii/fish232/patent/bl_setup/bl_setup_back）；INCLUDE 链来的 = 公共（12 个）。
4. **DEFINE override last-wins**：若 main 的 DEFINE 与 INCLUDE 来的同名，最终归属自建，记 override 历史。
5. **SOFTINCLUDE（active，无 #）语义**：仅当该库尚未定义时才添加（soft = 不覆盖已有）。
6. **missing include 警告**：INCLUDE 不存在的文件 → 跳过 + 警告，不崩溃。
7. **嵌套 INCLUDE 深度**：main→mid→public 多层。
8. **确定性**：3 次运行结果一致。

### 判分场景设计（A 可见 / B,B2 隐藏，反硬编）
- **A（可见）**：忠实精简 tinliu 场景。`##SOFTINCLUDE ./cdssetup.lib`（注释）+ `INCLUDE ./cds_public.lib`（12 库）+ 6 本地 DEFINE。期望 total=18，公共 12 / 自建 6 / soft 0，cdssetup 不计入。
- **B（隐藏）**：active `SOFTINCLUDE` + override 链。main: `SOFTINCLUDE ./cdssetup.lib`（active，basic+analogLib）+ `INCLUDE ./cds_team.lib`（basic+core+io，basic 覆盖 soft）+ `DEFINE basic ./my_basic`（再覆盖）+ `DEFINE mylib`。期望 total=5，自建 2(basic,mylib) / 公共 2(core,io) / soft 1(analogLib)，basic override 历史 3 站。
- **B2（隐藏）**：嵌套 INCLUDE + missing 文件 + 注释。main: `INCLUDE ./mid.lib` + 2 本地 DEFINE + `##SOFTINCLUDE ./cdssetup.lib`（注释）。mid: `INCLUDE ./cds_public2.lib`(3) + `INCLUDE ./nonexistent.lib`(missing→warn) + 2 DEFINE。期望 total=7，自建 2 / 公共 5 / soft 0，warnings=1，depth=2，sysA 不计入。

A/B/B2 的库名/路径/拓扑/override 结构全不同，反硬编。

## 不抽取的子任务
- nc cell 电路图分析（MSG 52-114）：需 live Virtuoso SKILL，SUT 沙箱无 OA 库，离线不可判。留 L2.live 候选（非本轮）。
- ota5 五管 OTA 搭建（MSG 115-307）：trace 未完整交付（多轮 SKILL 调试，session 结束前未确认成功），无干净 reference 路径，不抽取。

## trace_source
user=tinliu / host=hfeg0pkn003 / session_file=1796341061094_6wxo7.messages.json / match_count=419 / real_task_summary=tinliu 在 ntaca/V0_CMOS 项目用 Virtuoso，先查公共 cds.lib(12 库)、再查私人 cds.lib(18 库=12 公共 INCLUDE +6 自建 DEFINE，##SOFTINCLUDE 是注释不计入)、再查 cp 库 cell 数(10)、再 SKILL 分析 nc cell 电路图、再建 temp 库搭 ota5 五管 OTA。本 case 抽 cds.lib 解析子任务做判分对象。
