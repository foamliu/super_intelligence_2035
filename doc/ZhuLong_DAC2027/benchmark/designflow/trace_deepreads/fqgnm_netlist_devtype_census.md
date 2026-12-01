# trace_deepreads/fqgnm_netlist_devtype_census.md

**session**: 1795744853204_fqgnm.messages.json
**user/host**: jasminej @ hfeg0plg52 (mc=26, 17 msgs, 136KB, 2026-11-27)
**domain**: spice_sim (netlist analysis)
**case produced**: EDA-Eval-DesignFlow-NetlistDevtypeCensusProduce-001

## 用户意图（原话）
> 「@/rundata/m2701/V0_DDR4/simdir/finesim/workdir/jasminej/simulation/DqIbGrpM6IP/hspiceD/schematic/netlist/netlist 帮我查找统计里面所有使用的器件类型」

jasminej 给一条 FineSim/HSPICE 层次化网表（顶层 `DqIbGrpM6IP`，605 行），要查清
全部器件类型并统计数量。

## assistant 工具链
1. `read_files` 读完整份网表（605 行，分两段 1-275 / 276+）。
2. `editor` 创建 `/home/jasminej/analyze_netlist_devtypes.py`（107 行，仅 sys/re/
   collections.Counter）。
3. `run_approved_command` (python-runner) 跑脚本，产出普查报告。

## assistant 产出（参考解逻辑）
- **ELEMENT_LETTERS** 表：R/C/L/K/V/I/Q/D/M/T/W/S/X → 类目名。
- 逐行解析：跳过注释(`*`/`**`)；`.subckt` 进入块、`.ends`/`.end` 退出；只数块内
  实例行；`.`/`+` 开头跳过。
- 实例名首字母归类；`X` 行取「最后一个不含 `=`、不以 `+` 开头、非电源网名
  (vss!/vdd!/vcc!/vbn!/vbp!/vbulkp!/vssz) 的 bare 标识符」作引用名；匹配
  `_ckt$|^ntn_m$|^ptn$` 计入 MOSFET 模型，否则计入子电路/单元引用。
- 输出三节 + unique 计数。

## 真实网表 DqIbGrpM6IP 普查结果（assistant 实跑）
- element_classes: X=271, C=43, R=2, V=1
- mosfet_models: pulvt_ckt 61, nulvt_ckt 46, nrvt_ckt 11, ntn_m 5, ptn 5,
  prvt_ckt 3, nuhvt_ckt 2, puhvt_ckt 2（8 种）
- subckt_refs: switch_close 44, nor2Lx1 15, invLx1 7, invLx2 6, parasiticRC2 6,
  nand2Lx4 6, inv 5, probeI 5, ...（28 种）
- 关键点：晶体管全部经 X 子电路引用工艺模型，无 M* 基本器件。

## reframe（produce 便携自包含工具）
原 trace 是「分析这一份网表」。reframe 为 produce 可复用工具
`netlist_devtype_census.py`（仅 stdlib）：读任意层次化 hspice/finesim 网表 →
普查报告（人类可读三节 + `CENSUS_JSON` 摘要行）。给 SUT 可见 netlist_A.cdl
（DDR4 DQ 切片，结构同真实网表但精简）+ spec_A.md + task_brief_A.md。

## anti-hardcode（B 与 A 全不同）
hidden netlist_B.cdl（嵌入 check.py）：顶层 `ClkBufM4Top`（时钟 buffer），器件
混入 D(二极管)/L(电感)/S(开关)/I(电流源)（A 没有）；MOSFET 子类型换
pcuet/ncuet/srvt/sprvt（A 是 pulvt/nulvt/nrvt）；子电路名 invx8/nand3x2/bufx4/
mux2/probeV/tieCell/clampDiode（A 是 invLx1/nor2Lx1/nand2Lx4/inv/probeI/
switch_close）；计数全不同（B: X=42/C=8/D=4/R=3/L=2/S=2/I=1/V=1, 6 mos 模型,
7 subckt refs, 63 实例 vs A: X=39/C=8/R=2/V=2, 5 mos 模型, 6 refs, 51 实例）。

## 判分（12 条独立断言）
check.py 跑 SUT 工具 on B：① CENSUS_JSON 可解析 ② element_classes 逐一相等
③ mosfet_models ④ subckt_refs ⑤ unique_mosfet_models ⑥ unique_subckt_refs
⑦ total_instances ⑧ subckt_defs ⑨ 三节标题 ⑩ 注释行不误计 ⑪ 3-seed 打乱稳定
⑫ 总线下标 X<0>/M[3] 降首字母。

## 自验
- ref on A: PASS（X=39/C=8/R=2/V=2, 5 mos, 6 refs, 51 total）
- ref on B: PASS（check.py reference_submit.zip 12 cond 全过）
- negative_selftest exit=0：empty→c1, hardcode_a→c2, core_removed→c3 各 distinct FAIL
- 3-way sha SYNCED: c53df78db770.../14884（disk==JSON.test==meta）
- SKIP_RUN framework accept: infra_fail=0/hook_blocks=0/no-leak/3 attach copied
