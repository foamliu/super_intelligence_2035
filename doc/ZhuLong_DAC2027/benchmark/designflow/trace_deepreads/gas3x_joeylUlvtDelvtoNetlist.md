# trace_deepread: 1796278082774_gas3x (joeyl @ hfeg0plg70, mc=355, agent=lead, glm-5.3-flash)

## 用户意图
joeyl 做 DDR4 Bias/CML_C2C FineSim 仿真, 要把 hspiceD 网表里 ulvt 管(pulvt_ckt/nulvt_ckt)的 vth 降低。
原话: 「请帮忙用这个 /home/joeyl/ulvt_delvto/ 给这里的 netlist /rundata/m2701/V0_DDR4/simdir/finesim/workdir/joeyl/simulation/Bias/hspiceD/schematic/netlist/netlist 加 vth=-0.2v」。
后续演进: vth=-0.1 → 扩到 CML_C2C/Solo_Divider/WCKTop/Divider_and_C2C/clock_buffer 多个网表, vth=0.05。

## 工具
/home/joeyl/ulvt_delvto/ 含 reduce_vth.py + config.cfg + AI_USAGE.md。
reduce_vth.py: 扫描 netlist, 给模型为 pulvt_ckt/nulvt_ckt 的 X 实例语句末尾追加 `_delvto=<值>`(已有则替换, 幂等)。支持 +续行/$ //行内注释/跳过.subckt定义行与注释行/token精确匹配不误改 delvto_user。

## 核心推理 (符号方向)
_delvto 符号方向 PDK main 模型闭源, 静态读不出。agent 跑 FineSim Vth 提取实测(msg274):
  delvto  Vth_N(V)  |Vth_P|(V)
  -0.05   0.1444    0.1169
  0.0     0.1943    0.1668
  +0.05   0.2443    0.2168
结论: 对 nulvt_ckt(NMOS) 与 pulvt_ckt(PMOS), 负 _delvto 都降 |Vth|, 方向一致。
故 vth 降 0.2V → 两类管同追加 _delvto=-0.2 (单一配置 delvto 值作用于两类目标管)。
(agent 中途曾假设 pulvt+nulvt 异号(pulvt+0.2/nulvt-0.2), 实测推翻, 最终回归 v1 同值行为。)

## 网表实例格式 (从 trace read_files 提取)
X 实例: `X<name> <nodes>... pulvt_ckt|nulvt_ckt w=.. l=.. sd=.. multi=.. nf=.. sa=.. sb=.. ... delvto_user=0`
非目标模型: plvt_ckt/nlvt_ckt/nrvt_ckt/prvt_ckt(普通 lvt/rvt), rndif_3t(电阻), invFx4/invFx1(subckt)。
.delvto_user=0 是误参数(subckt 只认 _delvto), token 精确匹配不能误改。

## reframe
produce reduce_vth.py(按 AI_USAGE 规范, delvto 从 config 读不硬编码) + 改后网表 + report。
判分核心 = SPICE 网表精确解析边界(+续行/$ //注释/既有_delvto幂等替换/.subckt与注释行跳过/token精确匹配/plvt vs pulvt 子串区分)。
隐藏 B 用 delvto=-0.15 != A 的 -0.2 防硬编码。
L1 纯 Python 网表文本处理; vth_test_report 作离线证据诚实披露; L2.live 真跑 FineSim Vth 提取受 PDK /proj 权限限制定为可选扩展。

## 产物
case: EDA-Eval-DesignFlow-UlvtDelvtoNetlistProduce-001 (spice_sim, L1 produce, judge_layers=[L0,L1])
check.py 14 断言全绿(ref PASS / 3 neg FAIL / negative_selftest PASS); SKIP_RUN=1 框架加载 OK(attachments 部署 + leak 自检通过)。
