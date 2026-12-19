# 深读笔记 · fxcmz · DqIbGrpM6IP delvto-skew netlist 拷贝生成

- session: `1796191485729_fxcmz.messages.json`（目录形式，messages 在 `d['messages']`）
- user: jasminej @ hfeg0pkn004，agent=lead，mc=141，156 msg，850KB
- domain: spice_sim（netlist:357/hspice:464 主导）
- ledger: shard B claimed+marked case=EDA-Eval-DesignFlow-DelvtoSkewNetlistProduce-001

## 真实任务（多轮，抽末轮做 case）
trace 是 DDR4 DQ input buffer(`DqIbGrpM6IP`) 的 LF 仿真多轮工作流，依次：
1. 提取 netlist 有效输入信号并列出（分析型）
2. 写某节点 `xi_dqib_2stg_dfem6lf0610ef.v(ldatan) delay_hf.lis.tr0` 语法观测
3. 补 `.meas T0/T0_delay/T1/T1_delay`（指定节点+From/TO 窗口）
4. 生成 SS corner `.alter` 块（-40/45/125℃ × 0.84/0.9/0.96V）
5. 改低/中/高压 0.665/0.7/0.735，写入 `45corner_0p7.sp`
6. 参考 `004_delay_3200_0p7.sp` 的 Vref/swing/netlist 改 3 份 hold/setup/offset deck 并提交仿真
7. **末轮（msg 148-155，本 case 内核）**：生成 delvto-skew 新 netlist——给所有 `pulvt_ckt` 实例行追加 `_delvto=0.05`、所有 `nulvt_ckt` 实例行追加 `_delvto=-0.05`，生成到 LF_test 路径。

agent 写 `make_delvto_netlist.py`：读源 netlist → 按行 split token → `if pulvt_ckt in tokens: append " _delvto=0.05"`（nulvt 同理）→ 写出。实测 28 pulvt + 28 nulvt = 56 行被追加，338→338 行（只追加不增删）。回读 sample 行校验：`pulvt_ckt` 行末尾 `delvto_user=0 _delvto=0.05`，`prvt_ckt`（顶层上拉）未改，`.subckt/.ends/XI/C` 原样。

## 关键技术点 / gotcha
- **token 精确匹配 vs 子串匹配**：agent 用 `if model in tokens`（token list membership），正确。若用 `if model in line`（子串）会误改任何提到 model 名的注释/文字行——本 case 的 hidden B 专门埋了一条注释行 `** note: pulvt_ckt / nulvt_ckt are ...` 来抓子串匹配脚本。
- **追加位置**：行末尾（紧跟原有 `delvto_user=0` 之后），标准器件实例参数写法，保证语法合法。
- **只追加不增删行**：源 338 → 输出 338。
- **源 netlist**：用户上传 `uploads/netlist`（= 生产 `/rundata/.../DqIbGrpM6IP/hspiceD/schematic/netlist/netlist`），338 行，含 `switch_close/switch_open/invSx4_sub/nor2Sx2_sub/or2x4/parasiticRC2/DqIBS2PBufferIP/invSx1_sub/invLx1/nor2Sx1_sub/nor2Lx1/invenSx2_sub/mx2NLx1/SpareDqIbGrpV2IP/invenDqIbHFIP/inv_dqrsM6IP/DqIbStg2_2stgM6_HFIP/DqIbSA_DFE_invM6_LF/probeI/DqIbSALFM6_x_IP` 等子电路 + 顶层 `DqIbGrpM6IP` 实例化。器件 model：pulvt_ckt×28 / nulvt_ckt×28 / puhvt_ckt×8 / nuhvt_ckt×8 / prvt_ckt×5 / nrvt_ckt×2。
- **delvto 物理含义**：`_delvto` 是器件 threshold-voltage shift 参数（skew 模拟 corner 偏移），`pulvt_ckt`(+0.05 Vth 降低 PMOS) / `nulvt_ckt`(-0.05 Vth 升高 NMOS) 是一种 mismatch/offset-skew 仿真手法。

## reframe 方案（已落库 EDA-Eval-DesignFlow-DelvtoSkewNetlistProduce-001）
**spec-JSON 驱动纯 Python「delvto-skew netlist 拷贝生成器」** `delvto_skew_netlist_gen.py`（CLI `<netlist> <config.json> <out_dir>`）：
- 读 config.transform（model→delvto value）+ suffix_format + output_netlist_name
- 对每行：tokenize → 若 X 开头实例行且某 token 精确∈transform keys → 行末追加 ` _delvto=<value>`（幂等，不双追加）→ 其余行 verbatim
- 输出 `delvto_skew.sp` + `summary.json`（每 model 计数 + 总行数）
- LIVE-NA judge[L0,L1]：纯文本 token 变换，不跑真模拟，无 EDA 二进制依赖
- A visible：真实 DqIbGrpM6IP netlist（338 行, 28/28 pulvt/nulvt），config_A pulvt→0.05/nulvt→-0.05
- hidden B：合成 netlist（46 行, 3/3 pulvt/nulvt, 不同子电路拓扑 invx2_sub/nand2x1_sub/bufx4_sub/TopClampIP），config_B pulvt→0.08/nulvt→-0.08（值不同→硬编码 A 者必败），含一条注释行提到 `pulvt_ckt`（抓子串匹配脚本）
- 11 conds ①-⑪，6 neg（empty/print_only/core_deleted/substring/hardcode_a/overapply），§4.9 trio（empty+print_only+core_deleted）全 FAIL

## 桩体检 / LIVE 三分类
- 判分是否依赖真实 EDA 工具产物？**否**——纯文本 netlist 行变换 + token 匹配，不跑 hspice/finesim，无二进制产物依赖。→ **LIVE-NA**（纯 Python 结构/数值校验）。
- 桩体检：mock 桩若只造对输出文件形状但 delvto 值全错/漏追加/误改非目标行 → cond ⑤⑥⑦⑧⑨ 打掉 → LIVE-NA 合规（判分有牙）。

## 与已有 case 区分
- AcPhaseDerivComplete/FinesimMeasureDeckGen/SpDeckCrossTreeAdapt/SmIncludeRewrite/MismatchIncTreeInsert = deck 编辑/路径改写/INSERT；
- Fo3InvChainTbGenProduce = 从 netlist 构造 testbench 拓扑（链+负载+电源+时钟+measure）；
- SpfBitlineCapBalanceProduce = SPF 寄生解析+交叉求和；
- CdlPvtDeckGen/HspiceSpGenProduce = CDL→sp deck 批量生成；
- 本 case = **netlist 实例行参数追加（按 model 精确 token 匹配做 delvto-skew 拷贝）**，内核（per-line token-match → append param）+ artifact（完整 DqIbGrpM6IP netlist）全异。

## .75 可达性自测
eda_flow MCP open_session(Bpeek-r1718) 秒级 OK，run_commands exit0（hostname=hfhds201, 20261203_031052, hspice+finesim 在 PATH）。scp hfeg0pkn004 取 trace + uploads/netlist 成功。
