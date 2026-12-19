# d93sy 深读笔记 — TSPC_RVT 触发器时序表征 (adaml@hfhds201, mc169, spice_sim)

## 真实任务
用户 adaml 在 hfhds201 抽取 TSPC_RVT 网表（lib=Test，端口 CK/D/Q/RST/vcc!/vss!，12 PMOS+12 NMOS 4 级 TSPC：precharge/latch_master/latch_slave/output_inverter），写激励仿真 tSetup/tHold/tCK2Q/复位时间，要求采0采1 tCK2Q 匹配，关注功耗与 mismatch variation，PVT 0.85~0.92V / -40~130℃，迭代改 schematic。

## agent 工具链
spice_tb_stimulus / virtuoso-netlist-extract / virtuoso-sch-editor / waveview-ace-batch skills。建 gen_deck.py（5 组 deck 生成器）+ analyze.py（FSDB→时序/功耗提取）+ fsdb_export.py（WaveView ACE 批导出）+ run_group.py（生成→finesim→分析 编排）+ stage_netlist.sh（hspiceD 网表包装成 .subckt）。

## 13 个 HSPICE/FineSim 陷阱（可便携子技能核心）
1. LD_PRELOAD 注入旧 libstdc++ → finesim abort；须 unset LD_LIBRARY_PATH/LD_PRELOAD
2. FineSim 不展开 .measure 名内 {0} 占位符 → 名字用 % 预格式化
3. PWL(...) 时间表达式内不能含空格
4. tCK2Q 触发时钟边沿序号须可参数化（Q 稳定后用 edge 1 非写死 5）
5. .param tclk/trf 须在 deck 头声明
6. setup/hold D 沿 dt 扫描表须同步进 deck.json（防时间线重叠）
7. H(CCVS) 元件不能引用子电路内 v-source → 0V 取样行不通；正确=子电路内串 1mΩ 电阻 + H 引用其电流
8. 电源电流探 v(i_vdd_<variant>) 每实例节点，非 i(vvdd) 全局源
9. WaveView ACE 登录节点无 license → FSDB 导出投 LSF farm
10. 电源网重命名(vcc!/vss!→vdd/vss)只作用 .subckt body，不改头行
11. 每测量组各自一 deck（一次 .tran），不混组
12. 采0采1 变体配对（tCK2Q 匹配前提）
13. mismatch MC 用 top_*g（global+local）段，非 fake MC

## 截断点
session 在电流取样拓扑调试（H 元件→1mΩ 串联电阻+CCVS）中被截，未跑完全 PVT 矩阵；但陷阱知识完整可便携。

## 合成
reframe: spice_sim flow-driving(交互式触发器表征+迭代改 schematic)→produce(spec-driven 时序表征 deck 清单生成器)。case: EDA-Eval-DesignFlow-TspcFfTimingDeckManifestProduce-001。A=TSPC_RVT(12P+12N,4级,tt/ff/ss×0.85/0.885/0.92×-40/25/130=27PVT,tclk1.5ns), hidden B=C2MOS_LATCH(8P+8N,3级,tt/ff×0.9/0.95/1.0/1.05×-20/40/105=24PVT,tclk2.0ns)。judge_layers=[L0,L1] 纯静态 Python，无 EDA 实跑。
