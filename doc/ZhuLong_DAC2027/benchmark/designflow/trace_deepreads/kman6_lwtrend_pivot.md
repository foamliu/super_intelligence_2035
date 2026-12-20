# deepread: kman6 — yansonw nlvt_ckt Ltrend (MRCM2 2_LWtrend) 生成

## trace 溯源
- user: yansonw @ hfeg0plg54 (10.129.35.73), session 1796104727959_kman6.messages.json (221 msgs, 894KB, mc109, hspice:853 dominant)
- 同 user 既有 case: NlvtBinDutListGen-001 (3v1or, bin 格点→DUT 列表)。本 session 是不同任务（Ltrend 报表生成）。

## msg 流（6 个 user text msg + 113 tool_use）
1. msg1-49: 配置 MQAP2 MCP client（cline_mcp_settings.json），连接，dump 工具 schema（mrcm2_datasource_add/list/slices, mrcm2_gen_lwtrend, mrcm2_gen_reftrend, mrcm2_parse_csv, mrcm2_get_etest_columns）
2. msg50-148: 执行 nlvt_ckt_fullbin_top_tt.cfg 仿真（MQAP2 run_plan → LSF bsub hspice）。仿真未跑通→RCA：MCP 驱动 LSF vs CLI 直驱 LSF 差异 = MCP SDK 剥离环境变量（BASH_FUNC_/PYTHONHOME），A/B 实验证明 full env 才能跑。产出 RCA_MCP_LSF_20261201.md（analysis-only，不进 case）
3. msg150-218: 据 nlvt 仿真数据生成 MRCM2 2_LWtrend 报表。_gen_lwtrend2.py 调 mrcm2_gen_lwtrend MCP：
   - 首次单 etest 报 KeyError 'vt_sat(V)'（工具默认模板硬编码 vt_sat，本数据用 idsat）→ 传 etest 参数显式指定列名
   - 单 etest 调用覆盖工作簿（只留最后一次）→ 逗号分隔多 etest 一次调用成功
   - 产物 2_LWtrend.xlsx（85KB，3 sheet：top_tt_25_0.8 数据表 W/L/nf/4etest×60行 + vs.W 32图表 + vs.L 32图表，64 图表=4etest×16）
   - zip 级结构校验：sheet/数据列/图表引用三重确认

## 仿真数据格式（资产 A）
- sim_nlvt_ckt.csv = trace 真实 0_output CSV（60 行 = 6W×10L）
  - header 块：SPICE Condition/Device Name:nlvt_ckt/Model File/flag_cc:/Simulation Type:Typical/Instance: Temperature, Vdd, W, L/空行/Corner = top_tt/Temperature = 25.000/Vdd = 0.8/列头 W,L,vt_gm(V),vt_lin(V),idlin(uA/um),idsat(uA/um)/数据行（W,L 科学计数法 E+，值 e- 计数法）
  - W 序：3.0,1.0,0.6,0.3,0.2,0.15（降序）；L 序：1.0,0.3,0.15,0.1,0.09,0.08,0.06,0.05,0.04,0.035（降序）
- config_A.cfg = trace 真实 DUT 配置：device=nlvt_ckt, corner=top_tt, temperature=25, vdd=0.8, Etest=vt_gm vt_lin idlin idsat, dut_width/length/instance_params（W L 1 → nf=1）

## reframe（produce-action, L1 静态）
- 核心 judgeable kernel = 配置驱动 gen_lwtrend.py：读 MQAP2 仿真 CSV + DUT 配置 → 产出 3 CSV：
  - 2_LWtrend_data.csv（block 名 <corner>_<int temp>_<vdd> + W,L,nf,<etests> + nW×nL 行）
  - 2_LWtrend_Ltrend.csv（每 etest 块：L×W 矩阵，etest 随 L 趋势）
  - 2_LWtrend_Wtrend.csv（每 etest 块：W×L 矩阵，etest 随 W 趋势）
- 为何 L1：2_LWtrend.xlsx 由私有 MQAP2 MCP mrcm2_gen_lwtrend 生成（含 64 嵌入图表），生产路径 /home/yansonw/work/tools/MQAP2 + /home/yansonw/agent_generated_scripts 沙箱不可达；私有 MCP 工具不可移植。诚实披露 L1：判分对象=数据变换（CSV 解析 + W×L 双向 pivot）正确性，值由源 CSV 独立 oracle 复算比对。
- hidden B：合成 MQAP2 格式 CSV（device=nrvt_ckt/corner=top_ss/temp=125/vdd=0.72/4W×6L=24/instance_params=2→nf=2/不同 etest 值）+ config_B.cfg，测泛化与防硬编码。

## check.py 13 断言
(a) 无泄漏 (b) py_compile (c) 无参非零退出 (d) B 跑 exit0+3 非空 CSV (e) data block 名 (f) 表头+nf==instance_params (g) data 行数=nW×nL+逐行 4 etest 值 oracle 比对 (h) Ltrend 4 块 dims+值 (i) Wtrend 4 块 dims+值 (j) 防硬编码无 A token+nf==2 (k) 幂等 (l) 3seed×8 随机 Ltrend+Wtrend 交叉 (m) etest 块序==CSV 列头序

## 自验
ref PASS 13/13 / 3 neg(empty_shell/print_expected/hardcoded_a)全 FAIL / negative_selftest PASS。

case_id: EDA-Eval-DesignFlow-NlvtLwtrendPivotProduce-001
