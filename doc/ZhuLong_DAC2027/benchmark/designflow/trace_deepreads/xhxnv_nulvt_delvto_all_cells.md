# trace_deepread: 1796021531596_xhxnv (clarawu @ hfeg0plg106)

- **scan**: 20261204_132326, mc=40, kw=`netlist:173;cmos:71;hspice:61;schematic:60`
- **session**: 35 msgs, 190KB, dict single-JSON (clarawu 标准格式)
- **domain**: spice_sim (B shard). FRESH (B ledger + 4-shard ledger 均无).

## 用户意图 (msg 0)
修改 `/proj/m2701/V0_DDR4/workdir/clarawu/simulation/sim_DqTx_for_Scmos_versionE/hspiceD/schematic/netlist/stimulus_file/add_delvto_50mV.py`：
找到**所有** `nulvt` 管，都进行"这个操作"（追加 `_delvto=-0.05`，即 -50mV delvto 偏置）。

## 原 bug
原 `add_delvto_50mV.py` 只在进入 `IO_FinalDrvPu` cell 时进编辑模式（靠
`** Cell name: IO_FinalDrvPu` / `.subckt IO_FinalDrvPu` 门控），只改了该 cell 里 ~2 个
`nulvt_ckt` 器件行。实际整个 netlist 有 **149 个 `nulvt_ckt` 器件行**，散落
`IO_PreDrvPU_Stg4`/`IO_PreDrvPD_Stg4`/`nor3GF`/`DQTX_scmos` 等子电路；其中 `nor3GF` 里
1 个参数化器件行（line 130）连 `delvto_user=` 都没有。

## agent 工具链
get_agent_policy_status → read_files(原脚本) → list_allowed_files(stimulus/netlist dir) →
run_approved_command(grep nulvt) → editor(_inspect_nulvt.py → /home/clarawu/) →
run_approved_command(跑 inspection: total 1902 lines, nulvt_ckt=149) →
editor(_analyze_nulvt.py) → run_approved_command(分析: 149 nulvt_ckt, 148 end delvto_user=0,
1 line130 无) → editor(add_delvto_50mV.py 增强版) → editor(_deploy_verify.py) →
run_approved_command(部署+验证).

## 产 (msg 26/28/31)
- `add_delvto_50mV.py` (enhanced): 读 `../netlist` → 每行若含 `nulvt_ckt` 且不含
  `_delvto=` 则 `line.rstrip()+' _delvto=-0.05\n'` → 写 `../netlist_delvto`，幂等。
- `_deploy_verify.py`: 部署到生产路径 + 在真实 netlist 跑同逻辑 + 验证：
  modified=149, total nulvt before=149, missing=0, idempotency re-run=0,
  sample `... spmb1=10e-6 delvto_user=0 _delvto=-0.05`，sha256=648c8756...

## reframe (judgeable kernel)
配置无关 cell 名的 SPICE netlist stimulus 变换器：读 netlist → 对每个含 `nulvt_ckt`
且不含 `_delvto=` 的行追加 ` _delvto=-0.05` → 写新文件，原文件不动；幂等；非目标行
逐字保留；行数不变。**为何 L1 静态**：生产 `/proj/m2701/...` 沙箱 Permission denied
（trace 里 editor 也被拒写 writableRoots 之外），纯 Python 解析，诚实披露 L1。
资产 `netlist_A` 按 trace msg[21]/msg[25] 真实 `nulvt_ckt` 器件行格式（w/l/ad/as/pd/ps
/nrs/nrd/multi/nf/sa/sb/spmt/spmb/spmt1/spmb1/delvto_user）忠实重建精简片段，含多 cell
+ 1 个无 delvto_user 的 edge-case 行 + 非目标器件（psvt_ckt/nch_ckt/R/C）。

## 落库 case
- **task_id**: EDA-Eval-DesignFlow-NulvtDelvtoAllCellsXformProduce-001
- **judge_layers**: [L0, L1]
- **资产 A**: netlist_A(14 nulvt_ckt 跨 5 cell 含 1 edge-case) + prompt.txt + AI_USAGE.md
- **hidden B**: netlist_B(11 nulvt_ckt 跨 4 cell, 全异名含 1 edge-case) + manifest
- **ref**: add_delvto_50mV_ref.py (argv 增强, 默认 ../netlist→../netlist_delvto)
- **check.py**: 13 断言（①zip无泄漏 ②py_compile+无 cell-gate 模式 ③B exit0 ④行数不变
  ⑤全 nulvt 含 token ⑥token 格式单次行尾 ⑦非 nulvt 逐字 ⑧独立 oracle 逐行 ⑨edge-case
  被改 ⑩幂等 sha256 ⑪stdout 计数 ⑫A round-trip IO_FinalDrvPu 外被改 ⑬3seed 随机复核）
- **3 neg**: empty_shell/print_only/hardcoded_a 全 FAIL（§4.9 三假通过）
- **自验**: ref PASS 13/13, 3 neg 全 FAIL, A 资产无 B 泄漏, case JSON test==check.py 逐字

## 结论: GOLD case 落库 (r1855)
