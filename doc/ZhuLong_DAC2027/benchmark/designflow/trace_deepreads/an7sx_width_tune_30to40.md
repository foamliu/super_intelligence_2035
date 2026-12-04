# Deepread: an7sx — irene1li width-tune 30n→40n waveform match (spice_sim)

**Trace**: `1796275778686_an7sx.messages.json` · irene1li @ hfeg0plg58 · mc=228 · ~123 msgs · 860KB
**Claimed**: r1824 (2026-12-04) · domain spice_sim
**Status**: DONE — case EDA-Eval-DesignFlow-LretuneWidthScaleProduce-001 synthesized & self-verified r1825 (2026-12-04)

## 真实用户任务（trace-faithful）

irene1li 在 DDR4 DQ 通道仿真 (`sim_P2sTop`, testbench `test_dout_channellp6.sp`, finesim) 场景下：

1. 先让 agent 从 `netlist_30n_vth`（参考，L=30n, _delvto=-0.05）生成 `netlist_40n_vth`：只把所有晶体管长度 30n→40n，宽度及其余参数不变（117 个器件：pulvt_ckt×54 + nulvt_ckt×63）。✅ 已完成（msg 73）。
2. **核心任务（本轮 case 候选）**：要求 agent 通过**调整 `netlist_40n_vth` 的 width**，使其瞬态波形（trtf）与 `netlist_30n_vth` 在**每个节点都几乎一致**（"差一点点没关系，不能差太多"）。用户未给出缩放系数——需 agent 推导。

## agent 推导与产物

- agent 推导：保持 W/L 不变 ⇒ width × (40/30) = ×4/3 ≈ ×1.3333（msg 75/91 thinking）。
- 产物：`netlist_40n_vth_x133`（msg 98）：从 `netlist_40n_vth` 把所有 w= 缩放 ×4/3，l=40n 不变，_delvto=-0.05 保留，其余 ad/as/pd/ps/nrs/nrd/multi/nf/sa/... 全部原样。sha256=86f9a802...（117 器件，54 pulvt + 63 nulvt）。
- 验证（msg 105-122）：agent 试图跑 finesim 对比 ref30 vs 40x133 的 fsdb 波形，但被沙盒 `LD_PRELOAD=/apps/imctf/cad/ai/agent/eda_agent/.../libstdc++.so.6`（缺 GLIBCXX_3.4.26）阻断。trace 在 agent 定位到 LD_PRELOAD 是元凶处结束（msg 123），未完成 sim 验证。

## 关键资产路径（生产环境，被测沙盒不可达）

- 参考/输入网表：`/proj/m2701/V0_DDR4/workdir/irene1li/simulation/sim_P2sTop/hspiceD/schematic/netlist/netlist_30n_vth` / `netlist_40n_vth`（499 行/文件，117 器件）
- testbench：`/proj/m2701/V0_DDR4/workdir/irene1li/simulation/sim_P2sTop/hspiceD/schematic/stimulus_file/test_dout_channellp6.sp`（.tran 1p 10n, .probe v(*) I(*)，line 31 `.inc netlist_40n_vth`）
- model/option includes：`/proj/m2701/V0_DDR4/workdir/irene1li/finesim_settings/{option_finesim.sp,pwr.sp,switch.sp}`
- 提交脚本：`stimulus_file/run`（bsub finesim → fqueue2h）
- 已有 sim 结果（fsdb）：`stimulus_file/sim_1203_{30n_vth,40n,40n_vthnew}/`（含 .fsdb/.log/.ic/.elog）

## 资产可达性（r1824 实测）

- **/proj/m2701/... 在 plg58 上对 e0031982 只读 = Permission denied**（生产项目目录权限限制）。netlist 内容只能从 session messages.json 的 read_files tool_result 里提取（已提取 96 条唯一器件行，但全量 117 行需更完整提取——read_files 用了行范围分块读取）。
- `.75`(hfhds201) 上 hspice/finesim 在 PATH，但本 case 的 testbench/model 路径是 plg58 生产路径，沙盒内无法直接复用——需打包附件。

## case 合成方案（r1825 计划）

**形态**：proper design_flow，L1（netlist width-scaling 推理）+ L2.live（finesim 波形对比，可选扩展）

**prompt**（trace-faithful，不预喂 4/3 系数）：
- 场景：DDR4 DQ 通道 sim_P2sTop，已把 netlist_30n_vth 的 L 从 30n 改到 40n 得到 netlist_40n_vth（宽度未变），现需调整 netlist_40n_vth 的 width，使其驱动强度/波形与 30n 参考一致。
- 交付：`outputs/submit.zip` 含 `netlist_40n_vth_tuned`（调整后的网表）+ `tune_report.txt`（说明缩放推导）。
- 附件指引：`assets/netlist_30n_vth`（参考）、`assets/netlist_40n_vth`（待调输入）。

**check_static（≥8 断言，L1）**：
1. zip 内含 netlist_40n_vth_tuned
2. 器件数 = 117（pulvt×54 + nulvt×63），无增删
3. 所有器件 l=40e-9（未被误改回 30n）
4. 所有器件 _delvto=-0.05 保留
5. 每个 w 相对输入 netlist_40n_vth 的 w 缩放比 = 40/30（容差 ±1%）
6. 缩放比在所有器件上一致（标准差 < 0.01）
7. 其余参数（ad/as/pd/ps/nrs/nrd/multi/nf/sa/sb/...）与输入逐字段一致
8. 参考网表 netlist_30n_vth 内容未被改动（与附件 sha 一致）
9. tune_report.txt 含缩放系数推导（提到 W/L 守恒或 40/30 比例）

**hidden B**（防背题）：合成 netlist_50n_vth（L=50n，从 30n 改长度），正确缩放比 = 50/30 = 5/3 ≠ 4/3。B 的器件实例集/连接与 A 不同规模（取 30n 的一个子集）。

**negative**：(a) 空壳 (b) 只打印 "w*=1.333" 不改网表 (c) 未缩放（原样返回 netlist_40n_vth）——三假必须 FAIL。

**L2.live 扩展（可选，r1825+）**：check_live 在 .75 上跑 finesim 对比 tuned vs 30n 参考的关键节点波形（需打包 testbench + model includes + fsdb 解析）。受限于 model 文件打包（生产 /proj 路径权限）。

## 待办（r1825）

- [x] 完整提取 117 器件行 — r1825 从 msg4+msg6 tool_result 重建 500 行净表
- [x] 构造 netlist_30n_vth / netlist_40n_vth 附件 — r1825 (实测 msg70 确认 both pulvt&nulvt _delvto=-0.05)
- [x] 合成 hidden B（50n 变体，正确比 5/3）— r1825
- [x] 写 check.py + reference 解 + 3 negative + selftest — r1825 13 断言 positional 比对
- [x] 自验：ref PASS / 3假 FAIL / negative_selftest 全 FAIL — r1825 全绿
- [x] 写 cases/B/EDA-Eval-DesignFlow-LretuneWidthScaleProduce-001.json — r1825 落库
- [x] ledger mark --status case — r1825 完成

**r1825 实际交付**: reframe 成 produce width_tuner.py(通用化 factor 从 l= 推导, 不硬编码 40/30) 支持 hidden B(L=50n 正确比 5/3 防 hardcode-4/3)。资产从 trace read_files tool_result 忠实重建 117 器件(/proj 生产路径 Permission denied)。judge_layers [L0,L1](L2.live FineSim 波形对比受 model.sp 生产 /proj 权限限制留可选扩展)。
