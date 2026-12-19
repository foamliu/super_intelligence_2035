# urjli — sim-sp-gen R1-R6 static netlist check (tongni @ hfeg0plg65)

session: `1795511042492_urjli.messages.json` (tongni, hfeg0plg65, mc19, 31 msgs / 418KB)
scan kw: `netlist:258;hspice:115;analog:97;schematic:80;transistor:7;mosfet:6` (clean spice, bad-domain=0)

## 用户意图
tongni 用自建 `sim-sp-gen` skill 对 HSPICE/FineSim testbench netlist 跑 **R1-R6 静态网表检查**，产出结构化报告。原话任务：
- msg1 (skill 调用 + AG_VibComRef netlist): 「做 R1-R6 检查，报告并新建文件夹放进去」→ 跑 `run_netlist_checks.py <netlist>`，报告落 `/proj/dscqa/V0/simdir/hspice/tongni/000_AI_Check/<design>_R1R6/`。
- msg15 (批量): 给 4 个 netlist (AG_VdivRef / AG_VdivrdRef / AG_VtscRef / AG_Vcc2scRef)，分别跑 R1-R6，按规则建 4 个文件夹放报告。
- prior context: 修过 R5 真值表 32 行截断 bug（"应该把完整的输出=1 列出来"），跑过 AG_VncsgnCom/AG_Vad2BIRef/AG_VcslbiRef/AG_VkbCom。

## skill 实现（读 /home/tongni/.cline/skills/sim-sp-gen/scripts/，world-readable）
`run_netlist_checks.py` 调 5 模块：
- **r1r2_report.py** (R1+R2): R1=顶层设计单元电压域（解析 .SUBCKT 头 pins + body 电源网络 → 域）；R2=跨域直驱风险（层级 scope-aware 叶子收集，stdcell 后缀→域，电平移位器隔离域）。
- **r3_fanout_report.py** (R3): 顶层标准单元扇出（最后信号 net=输出，load>4 告警）。
- **r4_spare_report.py** (R4): Spare 充分性（spare_per_inst × nsp >= design×0.4）。
- **r5_functional_report.py** (R5, 64KB): 功能真值表推导（完整列 output=1 minterm 不截断）。
- **r6_amp_dummy_check.py** (R6, 18KB): 运放 dummy 检查。

关键常量（从 r1r2_report.py 提取，faithful）：
- POWER_NET_RE: `vcc!|vdd1!|vddq!|vwlp!|vpcsg!|vsuph!|vss!|vbn!|vncsgn!|vkb!|vblh!|vdleq!|vdrv!|vcslbi!|vcslp!|vneg!`
- DOMAIN_VOLTAGE: VCC=1.025V, VDD1=1.8V, VWLP=2.5V, VSS=0V, VBN=-0.1V, ...
- 标准单元后缀→域: ''/l/t/f/s→VCC, v→VDD1, y/w→VWLP, b/n→NEG, m→MEDIUM（regex `^([a-z]+?)(\d*)([lstfvywbnm]?)x(\d+)$`）
- R1 排序: 域顺序降序；R3 阈值 4；R4 阈值 0.40，req=max(1,int(design*0.4))。

## 便携性评估
整体非便携：活体 skill + `/proj/dscqa` 项目树 + 149KB+ 网表（e0031982 无 tongni 文件读权限，/proj /rundata 均 Permission denied）。但 R1/R3/R4 三项结构化检查规则清晰、确定性强、可独立校验 → 抽为便携 produce。R2（层级 scope-aware）/R5（真值表推导，64KB 启发式）/R6（运放 dummy）依赖完整层级且启发式重，不在本 case 范围。

## 合成
- task_id: `EDA-Eval-DesignFlow-NetlistStaticCheckProduce-001` (spice_sim, [L0,L1], 13cond)
- 附件 A: `netlist_A.sp`（AG_VibComRef 系列，vcc!/vss!/vbn!，invLx2，1 fanout alert 5 loads，invLx2 R4 SHORT req=2）
- hidden B: `netlist_B.sp`（AG_VdivRef 系列，vdd1!/vss!/vwlp!，invVx4，1 fanout alert 6 loads，invVx4 R4 SHORT req=3）— cell 名/域/电压/类型/计数全异证非硬编码
- SUT: `run_netlist_checks.py <netlist> [--out report.json]` 纯标准库，读 netlist→report.json (R1/R3/R4)
- check.py: 独立重算 expected(B) 与 expected(A)，跑 SUT on B + round-trip A，13 断言
- selftest: GOLD PASS + 4 negatives (empty/print_hardcoded_B/hardcoded_A/delete_core) 全 FAIL ✓
- 框架 SKIP_RUN: 2 附件部署 + workdir clean 无泄漏 ✓

## 池旁注
本轮先 peek x0ykg (e0048306/hfeg0plg88 mc85, spectre+maestro) → 实为 virtuoso-bridge 环境调试 Q&A（"你可以链接virtuoso去执行相关操作吗"→agent 装依赖/连桥接失败），非便携弃（未进 ledger）。再 peek f0567 (同 e0048306/hfeg0plg88, mc66) → 同 pattern bridge-debug，park。**结论：e0048306/hfeg0plg88 上 spectre/maestro 关键词来自 virtuoso skill 文档，非真实仿真，该 host 的 session 慎选。** 转 urjli (tongni/hfeg0plg65) 一次性命中真实 spice 任务。池仍富（~244 non-wel/joeyl unclaimed）。
