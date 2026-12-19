# trace_deepread — 7lbpq (hbpeng / hfeg0pkn005, mc265)

**session**: `1796201338439_7lbpq.messages.json` (1.6MB / 268 msgs)
**user**: hbpeng (LPE QA pattern 自动化维护者，DRCOA 项目)
**host**: hfeg0pkn005 (10.129.2.14)

## 多轮多主题 session（挑 C-domain 子任务）

session 是多主题串行：pyqt6 应用 → Perl warning 修复 → who-are-you → **IMCleRCpatternV2.1.il 转 pyAether** → **virtuoso 菜单开发** → **一键 lpeQaPattern spi 程序（×2 迭代）** → OOP 重构 → mcp 案例。

## 核心子任务（MSG 189 / 223）：一键输出 lpeQaPattern 版图 spi 文件

用户原话（MSG 223，最终版）：
> 请开发一键输出 lpeQaPattern版图spi文件的程序
> 输入: techlib / lpePatternConf / lvs(可选) / drc(可选)
> 流程: virtuoso 调 IMCleRCpatternV2.1.il（需准备 cds.lib）生成 gds → getLayoutSpi -lvs ... -gds ... -spice ... 导出 spi → DrcCheck.py 跑 drc
> 输出: gds / spi / drc qa 报告
> 开发规范: 基于面向对象开发

## 关键产物（agent 最终交付）

`/home/hbpeng/lpeQaPatternOOP_v2.py`（8 类 OOP 编排：LpeQaConfig / CdsLibManager / CommandRunner / PipelineStep(ABC) / GdsGenStep / SpiExtractStep / DrcCheckStep / 编排类）。`--dryRun` 验证通过（MSG 262-266），打印的命令串：
- Step1 GDS: `cd /home/hbpeng && virtuoso -nograph -log /home/hbpeng/lpePatternGen/virtuoso.log -restore /home/hbpeng/_run_genGds.il`，GDS→`<workDir>/lpePatternGen/<cellName>.gds`
- Step2 SPI: `getLayoutSpi -lvs <lvs> -gds <gds> -spice <spi>`（无 lvs 跳过）
- Step3 DRC: `python3 DrcCheck.py --drc <drc> --gds <gds>`（无 drc 跳过）

## 真实配置格式（G5_LPE_QA_metal_EDR_T2.txt）

头部 key=value（libName/cellName/xSpace/ySpace/shrink/grid/dummyExtendSpace/holeHeight/upLowIsPlate）+ pattern 表（18 token/行：Pattern TarLay Up(lay ori w s) Dn(lay ori w s) TarOri TarLength Width(start end step) Space(start end step)）。

## case 抽取

抽离离线可判分子任务：**LPE QA Pattern 一键流程计划生成器** `plan_lpe_qa_flow(conf, techlib, work_dir, lvs, drc, skill_script, drc_check_py) -> dict`。读配置 + 算 cds.lib/ Virtuoso 命令/ getLayoutSpi 命令/ DrcCheck 命令/ 全部产物路径 + enabled 分支。真工具不跑（plan 由执行器调度），但计划字段必须精确。

- case: **EDA-Eval-DesignFlow-LpeQaPatternFlowPlanner-001**（physical_verify, [L0,L1], k=18）
- A=真实 G5 配置（3 pattern）+ 真实 params；B=合成 LP6_LPE_QA_via_M3T1（3 pattern 含 stepped Width，lvs+drc enabled）；B2=合成 G4C_LPE_QA_met_T5（1 pattern，lvs=drc=null 测 disabled 分支）
- 自验：reference PASS + 3 negatives（empty_shell→d / print_expected→d / core_deleted→g）FAIL；框架 SKIP_RUN 加载 OK，workdir leak 自检通过；build_jsonl C 786→787。
