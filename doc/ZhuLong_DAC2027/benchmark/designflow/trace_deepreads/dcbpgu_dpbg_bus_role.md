# dcbpgu — DPBG schematic bus-role dataflow analysis (deepread)

## trace
- session: `agent_1796282773921_dcbpgu.messages.json`（嵌套于 `1796264230062_a9bht/` 下）
- user: lein / hfeg0pgn145 / mc161 / domain layout_aether
- 188 msgs，taskType=act

## 用户原始意图（msg 0 逐字）
> 在 pyAether 沙箱（username=lein）中用 Aether 读 decqa_digital 库 DPBG 这个 cell 的 schematic，核实 DPBG 顶层端口与内部连线：具体核清 Abus0..Abus15/Dbus0..Dbus15（16 组×16bit）与 CP0..CP31（32 组 8bit，及 CP_ECC0/CP_ECC1/CP_RED）之间的数据流，判断两条总线的角色（Dbus 是否接压缩器→CP；Abus 是否走读路径/ECC）。…给出具体的实例名+net名+端口 连线证据。…最后用中文输出实证结论（支持或反驳"写→Dbus→压缩→CP；读→阵列→Abus"）。

## agent 执行链
1. pyAether 环境搭建：`/apps/empyrean/aether/Aether_2025.09.sp1.hf6`，`bin/pythone` wrapper，LD_PRELOAD 修 libstdc++ RPATH 冲突（GLIBCXX_3.4.26）
2. `ae.emyInitAether("-adv")` + `ae.aeOpenDesign('decqa_digital','DPBG','schematic','readOnly')`，lib.defs 指向 `/proj/decqa/V0`
3. 顶层端口枚举：147 ports
4. 实例枚举：NINST 557；关键实例 1×CompRd17MatChan(I0) / 16×DPBGmux16_2DQ(I_DPmux16_2DQ_0..15) / 2×DPBGmux16_2DQ_IL / 1×DPCtrl_BG(I_DPCtrl) / 1×OndieEccAbusHLCal_newmatrix_GFD41(I117) / 1×ODEccEncodeCtrl(I12)
5. net→instTerm 连通性：`getInstTerms()` + `getInst()` 逐实例 dump pin→net
6. 方向：OA symbol terminal `getDirection()` 返回 None（bus 符号限制），方向靠拓扑+命名判定

## 关键连通性证据（实测）

### 顶层端口族（147）
| 族 | 实测 | 位宽 |
|---|---|---|
| Abus | Abus0..15 | 各<15:0>（16×16） |
| Abus 附属 | AbusEcc<15:0>、AbusMeta0/1<15:0> | |
| Dbus | Dbus0..15 | 各<15:0>（16×16） |
| Dbus 附属 | DbusMeta0/1<15:0> | |
| CP | CP0..31 | 各<7:0>（32×8） |
| CP 附属 | CP_ECC0/1<7:0>、CP_RED<7:0> | |
| 其他 | CompMeta0..3、CompPRACRd、CompRdApi、CompRdCCR<7:0>、PRACData<15:8> | |

### I0 (CompRd17MatChan) — 压缩器（35 输出 + 输入）
输出（→CP 族顶层端口）：
- CompDataU0..15<7:0> → CP0..CP15
- CompDataV0..15<7:0> → CP16..CP31
- CompDbusEcc0/1<7:0> → CP_ECC0/CP_ECC1
- CompDbusRed<7:0> → CP_RED
输入（←DataLoc 族，来自 mux 写侧输出）：
- DbusU0..15<7:0> → DataLoc0..7（每个 DataLoc<15:0> 拆 <7:0>/<15:8> 喂 2 个 DbusU）
- DbusV0..15<7:0> → DataLoc8..15（同上拆分）
- Dbus_Ecc0/1 → DataLocEcc
- Dbus_RED → CompRdCCR
- PRACData → PRACData<15:8>
控制：CompMeta0..3、CompPRACRd、CompRdApi、RdBGN、RdPreCompN、cm0_ts_Comp、cm0_ts_CompCCRRdDly<2:0>、cm0_ts_CompPracPstFuse

### I_DPmux16_2DQ_0..15 (DPBGmux16_2DQ) — 16 个写读双工 mux
每个 mux 的 8 条 bus pin（i=0..15）：
- Abus<15:0> → Abus{i}<15:0>（读侧输入）
- Dbus<15:0> → Dbus{i}<15:0>（写侧输入）
- DataLoc<15:0> → DataLoc{i}<15:0>（写侧输出→压缩器）
- opEcc<15:0> → opEcc{i}<15:0>（读侧输出→ECC）
- AbusProbe→AbusProbe{i}、DbusProbe→DbusProbe{i}、ODEccLoc→ODEccLoc{i}、ODInv→ODInv{i}
控制脚（角色证据）：
- DbusWrLatNi_H/L、DbusWrLati_H/L、DbusDrvEnNi → **Dbus 写锁存/驱动**（写路径特征）
- AbusRdLatNi、AbusDrvEnNi → **Abus 读锁存/驱动**（读路径特征）
- EccODLat1Ni/i、WrFlagNi、X6Eni_H/L、kselaOD/kselbOD/kselcOD/kseldOD

### I117 (OndieEccAbusHLCal_newmatrix_GFD41) — 读 Abus on-die ECC
- Abus0..15<15:0> → opEcc0..15<15:0>（16 读总线从 mux opEcc 进 ECC）
- AbusM0/M1 → opEccMeta
- EccLatx6L<4:0> → 输出到 I12

### I_DPCtrl (DPCtrl_BG) — 读 ECC 校验控制
- EccAbusEv<15:0> → AbusEcc<15:0>（顶层 AbusEcc → 控制器做读 ECC 校验）

## agent 结论（msg 187）
**支持**"写→Dbus→压缩→CP；读→阵列→Abus"：
- 写：Dbus → DPBGmux16_2DQ → DataLoc → CompRd17MatChan(I0) 压缩 → CP0..31/CP_ECC/CP_RED → 阵列
- 读：阵列 → Abus → mux 读侧 → opEcc → OndieEccAbusHL(I117) on-die ECC → DPCtrl_BG(EccAbusEv) 校验 → spine → DQ
- 压缩结构：16 Dbus×16bit (256bit) → 32 CP×8bit (256bit)，组数 16→32 翻倍，位宽 16→8 减半（每 DataLoc<15:0> 拆 2×<7:0>）
- 方向靠拓扑+命名（DbusWrLat=写锁存、AbusRdLatNi=读锁存、Comp*=压缩器输出、CP=写阵列数据）

## 抽离判分材料
- 真实 schematic 连通性快照：top_ports(147) + 关键实例(I0/16 mux/I117/I_DPCtrl/I12) 的 instTerm pin→net 映射 + cell 类型
- 判分点：端口族分类 + 压缩器识别（跨 DataLoc↔CP 族桥接实例）+ mux 识别（跨 Dbus/Abus/DataLoc/opEcc 4 族）+ ECC 识别（opEcc 族桥接）+ 控制器识别（EccAbusEv pin）+ 总线角色判定（写/读/压缩输出，靠控制脚命名）+ 压缩比（组数/位宽）
- 离线可判：快照纯 JSON，SUT 写纯 stdlib 分析器，不依赖 pyAether/EDA 环境
