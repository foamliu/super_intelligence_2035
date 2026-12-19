# trace_deepread: 2foni (gallopc / hfhds201 / mc223 / spice_sim)

session: `1796124754917_2foni.messages.json` (1.59MB / 234 msgs), 用户 gallopc，DRAM bank m1G_TOP_E_One_Section FineSim 仿真。

## 用户意图
- **msg0**: 给一个网表 + 一个仿真结果(FSDB 波形)，找出 scmos 信号 toggle 到上拉/下拉网络 toggle 的延时，标出 >800ps 异常。示例网表 `/rundata/ddgoa/.../m1G_TOP_E_One_Section_schematic.netlist`，示例输出 `/proj/ddgoa/.../out_post_ff_1201/`。
- **msg186 (核心纠错/重新规定)**: 步骤改为先从 netlist 找 scmos 相关信号——① 名字含 scmos ② 电压名+en ③ 功能判断：单个 MOS 直接接电源、没有对称上下拉网络、是单独调用的 MOS(即 scmos 开关管本身)。相关信号要包含 scmos 的 gate 输入和输出。排除反相器/逻辑门这类有对称上下拉的结构。

## assistant 工作链路
1. `list_allowed_files` 探 `/rundata` + `/proj` 仿真目录 → 找到 `si_m1G_one_section.fsdb` + 已有 trtf 边沿 CSV (ison*/rden*/sanen*/sapen* 带 bot/top/usec/vsec 后缀)。
2. `analyze_scmos_netlist.py` 解析 2MB/11446 行/225 子电路网表。
3. `scmos_switch_scan.py` (v1→v2→v3 迭代修 bug):
   - MOS 行格式 `X<inst> <d> <g> <s> <b> <model> w=.. l=..`，model `ntn`=N / `ptp`=P。
   - power-tied = d 或 s 是电源轨 (vss!/vcc!/vblh!/vad2!)。
   - 排除标准逻辑单元子电路 (nand/nor/inv/aoi/oai/buf/mux...)。
   - 排除反相对 (同 out+gate 的 N+P)。
   - 排除逻辑输出 (一个 gate 同时驱动 gnd-rail NMOS 和 pwr-rail PMOS)。
   - bug 修复: ① `net18<>` 误判 NMOS ② msaq 1548 个列开关是真开关 ③ SanEn→NCS 被误杀(输出节点 NCS 有多个 power-tied MOS，改看 GATE 而非 output 节点)。
   - 最终: 225 子电路 / 2842 真实 MOS / 排除 112 反相对 / 保留 2139 power-tied 独立开关。
4. FSDB 信号导出: `fscript` (primesim) pattern search 找 SCmos* 信号 FSDB 路径 → 导出 47 信号 tbl。
5. `scmos_delay_analysis2.py`: 合并两批 tbl (141 信号)，按开关清单测 gate→output 延时，608 测量，19 条 >800ps。
6. 关键发现: SCmosPEn→NEn act 974.8ps (SCmosSaCtrl 链第二级) 超标；g2/rwenn 输出 vsanenzloc 恒定 0.91-0.94V (33mV 摆幅低于阈值，RwEnN 路径未关断，正常)。
7. 交付: `scmos_delay_report.md` + `scmos_delay_all_v2.csv` + `scmos_delay_over800ps.csv` + `scmos_switch_scan.py`。

## reframe (便携化)
- 非便携: FSDB 二进制波形(需 fscript/wv) + 活体 /rundata 2MB 网表 + /proj sim 输出 + e0031982 无 gallopc 文件读权限。
- 便携内核: ① 网表解析→MOS 实例→scmos 开关识别(单管接电源 + 排除反相对/逻辑门/逻辑输出/双轨管)→开关清单(inst/subckt/type/gate/output/rail) ② 边沿时间 CSV→方向耦合(N:rise→fall / P:fall→rise)+最近后续+5ns 窗口→gate→output 延时(ps) ③ >阈值标异常 ④ JSON report。
- L1 纯文本解析，无 EDA binary。

## 与已有 case 区分
- r1680 FuseHitDelayRecompute = fuse-tag 地址译码命中窗口 + 伪沿排除 + delay 重算 (内核全异)
- r1670 FineSimMt0CornerReport = .mt0 多角解析 + Gap/Ratio
- r1676 CmLatchNetlistExtract = netlist 实例行按 MA 块提取
- r1674 MismatchIncTreeInsert = 树遍历 INSERT .inc 行
- 本 case = netlist scmos 开关功能分类(电源轨/反相对/逻辑门/逻辑输出/双轨) + gate→output 方向耦合延时 + 异常标定，内核全异。

## 桩体检 (LIVE-NL §2.1)
- 判分不依赖真实 EDA 工具产物 (网表+边沿 CSV 都是纯文本附件，check 独立重算) → NA (非真跑依赖)。judge_layers=[L0,L1]。
- Q1 语义保真: 保留真实任务内核 (scmos 开关识别三规则 + gate→output 延时 + >800ps 异常)。
- Q2 错误解法判过? 5 个 negative (naive 不做排除 / wrong_pairing 忽略方向 / empty_stub / hardcode_A / delete_core) 全 FAIL，方向耦合靠 distractor 错向边沿兜牙，反相对/逻辑门/双轨管靠陷阱结构兜牙。
