# Lite-500 broader-criteria 通病A 重判 · shard A · 2026-12-07 r2102

> 任务书优先级 #2 「Lite-500 实跑难度提升」+ 通过率预警令（doubao-pro 22% 接近 deepSeek-v4-pro 区间 ⇒ 题太简单，需提升难度）。
> 口径：即使静态判分「够用」，凡是能通过加一层真实 EDA 工具实跑来提升难度、让题更接近真实 DE 工作形态的 case，都应改造（通病A：trace 跑了真工具但 benchmark 降级为静态文本/regex/stub）。
> 本轮对 A shard Lite-500 中 **judge_layers=[L0,L1]** 且 prompt/test 含 EDA 工具关键词的 24 条 case 做 broader-criteria 重判。

## .75 工具可达性（本轮自检）
- VCS R-2020.12 ✅ / dc_shell O-2018.06-SP5-5 ✅ / lc_shell Q-2019.12-SP5 ✅ / pt_shell U-2022.12-SP5 ✅ / fm_shell V-2023.12-SP5 ✅ / hspice V-2023.12-SP1-1 ✅ / finesim V-2023.12-1 ✅ / calibre 2020.1_36 ✅ / virtuoso IC617 ✅（r2095-r2101 + shard C r2321 已证）
- **WaveView T-2022.06-SP1 ❌ BLOCKED**：`wv -batch -nograph`/`sx -batch -f`/`sx -nograph -f` 均静默退出 RC=0 无输出（`sx`是`cx`wrapper，疑似缺 license/display）；pyAether `host=waveview`（port 8654）Connection refused。WaveView batch TCL 在本沙箱不可用。
- Innovus：PATH 未见 innovus 二进制（待 `find` 确认，本轮未深查）。

## 重判结果：scanned=24 · upgraded=0 · skipped_na=20 · pending=4

### NA-CONFIRMED（20 条 · 审计/日志解析/Q&A，静态判分已强或无真工具被剥离）
| case | domain | 判据 |
|---|---|---|
| FilelistFlattenGen-001 | verification | 独立第二实现递归 -f 重算 oracle（cond i/l），filelist 正确性被静态完整验证；VCS 编译无增量牙 |
| InnovusAudit-001 | pnr_signoff | 可行性审计（不实现 P&R），deliverable=AUDIT_REPORT.md；无真工具 run 被剥离 |
| AprLogAudit-001 | pnr_signoff | Innovus log 审计，deliverable=审计 JSON；解析任务 |
| ConnFileNetChk-001 | verification | 独立 python oracle 重算 found/missing/excluded 集合（cond ⑤-⑨）；netlist 文本解析，finesim 未被剥离 |
| SpefAnnotAudit-001 | pnr_signoff | PT read_parasitics 日志解析 + netlist 交叉比对，独立 oracle；解析任务，PT 未被剥离 |
| GenLefConsistAudit-001 | pnr_signoff | LEF 一致性审计脚本（解析现有 LEF），非跑 GenLEF |
| RunsetVer-001 | eda_other | RunsetVersionFinder.py 文件系统版本扫描，无真工具 run |
| TbFamilyRoleAnalyze-001 | eda_other | README/code 阅读归纳（Q&A），deliverable=role_summary |
| VirtuosoToolLocator-001 | eda_other | 菜单项定位（Q&A/分析），无真工具 run |
| PDKRunsetExplore-001 | eda_other | PDK runset 目录探索（Q&A），无真工具 run |
| InnovusLogAudit-001 | pnr_signoff | Innovus log 审计，解析任务 |
| PyShebangFix-001 | pnr_signoff | drc_auto.py shebang 修复，无真 calibre run |
| UpfIntentExtract-001 | pnr_signoff | UPF 文本解析脚本，非跑 Innovus |
| DrcSyntaxTest-001 | pnr_signoff | DummyQa.py 测试用例生成（monkey-patch），非真 calibre DRC |
| WaveSig-001 | verification | .sig 信号提取（文本输出）；真 WaveView 验证 BLOCKED |
| CoreTimingSig-001 | verification | .sig 生成器（文本输出）；真 WaveView 验证 BLOCKED |
| CosimSetup-001 | eda_other | cosim 环境配置脚本（setup_standalone.csh），非真 VCS compile |
| CalVcoEnvWorkaround-001 | eda_other | calibre_env shell 变量解析 bug 修复，非真 calibre run |
| Backannot-001 | pnr_signoff | PT 反标失败诊断（分析任务），非跑 PT |
| PkgVarPassDutTb-001-v2 | verification | TB 分析（verdi 上下文），deliverable=分析 |

### PENDING UPGRADE（4 条 · 通病A 牙确认，需下轮实现）
| case | domain | 工具 | 通病A 牙 | 难度 | 下轮计划 |
|---|---|---|---|---|---|
| **Verification-001** | verification | virtuoso/aether | step3_aether.il SKILL 经纯文本 substring 校验（cond h-k：查 "aetherle"/"dbopen"/"drcpa_top" 子串），括号不平衡/arg 类型错/未定义 proc 过静态但真 Virtuoso errset(load()) 拒 | 中（r2321 pattern，JUDGE 造最小 aether lib 含 drcpa_top/ddr5top/schematic cellview 或仅验 LOAD_OK parse） | **下轮首选**：非侵入包装 + check_live errset(load()) 候选 .il + LOAD_OK 牙 + live_neg malformed-parens |
| StaFlowScaffold-001 | digital | pt_shell | sta.tcl 经 `tclsh info complete` + `make -n` dry-run 语法校验（非真 pt_shell），坏命令顺序/TCL bug/缺命令过静态但 pt_shell 拒 | 重（JUDGE 须造完整 B STA bundle：lint_flow_B+feint_ref_B+真 netlist/sdc/lib/spef，scaffolder 镜像输入结构） | 下轮备选，需先 de-risk JUDGE bundle 工作量 |
| AprStampFix-001 | pnr_signoff | innovus | innovus_fp.tcl/pr.tcl 经 stub 校验，真 Innovus fp+route 缺失 | 重（须 tech.lef+.db+netlist+sdc+def；Innovus 在 .75 待确认） | 待 Innovus 可达性确认 |
| WvPropDelayMeasure-001 | eda_other | waveview | gen_propdelay_measure.py 产 WaveView TCL 经纯文本 regex 校验（proc 名/sx_* 子串），畸形 SKILL 过静态但真 WaveView 拒 | **BLOCKED**（WaveView batch 不可用） | 等 WaveView batch 通路修复（pyAether waveview server 起来或 sx license 解决） |

## 结论
- A shard Lite-500 [L0,L1] EDA-keyword 池 24 条中，**20 条为审计/日志解析/Q&A 任务，静态判分已强（独立 oracle）或无真工具被剥离**，broader-criteria 下仍判 LIVE-NA（非通病A）。
- **4 条有通病A 牙**：Verification-001（virtuoso，下轮首选，r2321 pattern 可复用）、StaFlowScaffold-001（pt_shell，重）、AprStampFix-001（innovus，重+待确认）、WvPropDelayMeasure-001（waveview，blocked）。
- A shard Lite-500 易升级型（plain-RTL-produce / single-script-driver for VCS/DC/PT/FM）已枯竭（r2035-r2101 已升 71 条）；剩余升级需 JUDGE 造完整工具 bundle 或等 blocked 工具修复。
- 下轮：实现 Verification-001 Virtuoso SKILL load 升级（r2321 pattern）。

## 心跳
`LIVE-UPGRADE: A scanned=24 · upgraded=0 · skipped_na=20 · pending=4 · L2.live 71→71`
