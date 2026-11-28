# Deepread: 1795339255756_usgf7 (aryaoy @ hfhds201) — DlyCell 并行 rise/fall delay .meas deck 生成器

## Trace 概况
- **session**: `1795339255756_usgf7.messages.json` (aryaoy @ hfhds201, mc=312)
- **size**: 943KB / 276 msgs / 35 real user inputs, agent=cline (grill-me skill 起手)
- **keywords**: netlist:888 / aether:598 / schematic:486 / lvs:419 / pyaether:358 / hspice:106
- **用户意图**: 搭建一个 skill，测量 Aether Project 所给 lib 下 dlycell 在不同 PVT 下的 rise delay / fall delay。步骤：①Aether 建 testbench 原理图 ②抽网表 ③设激励 run test.sp ④收集数据。

## 拓扑（testbench 结构，从 msg20/22/30/32 提取）
激励经两级 bufCSx4 负载缓冲后再进 DUT：
```
PULSE 源 In -> XIobuf(bufCSx4 输入负载) -> Delay_in(缓冲后 DUT 输入网)
  -> 每个 DLY cell(Delay_in -> <cellname>) -> XIo(bufCSx4 输出负载) -> OUT_<cellname>
```
- `In` = 原始脉冲激励网（PULSE 源直接驱动）。
- `Delay_in` = 经输入 bufCSx4 缓冲后的 DUT 输入网。
- 每个 cell 输出网以 cell 名命名（dlybias250ps 等），再经输出 bufCSx4 到 `OUT_<cell>`。
- dlycell 列表：stdcells_ac/dlybias250ps, dlybias500ps, ... dlybias2000ps（8 cell，bias 250-2000ps step 250）。
- 电源/偏置网络：vcc/vss/vdd1/vbp/vbn + i_dlybias，所有 cell 通用的固定接口。

## 核心 gotcha（用户 msg48 原话纠正，造题显性化）
> 「1.激励Net用In measr触发用Delay_in 2.各有独立 pin（OUT_ 前缀区分」

**G1**: `.meas` 的 trig 必须打在缓冲后的 DUT 输入网 `Delay_in`（dut_in_net），不能打原始脉冲源 `In`（stim_net）。打在 `In` 上会把输入 bufCSx4 自身延时也算进 delay，结果错。配置里同时给 stim_net=In 与 dut_in_net=Delay_in，必须选 dut_in_net 做 trig。

## .meas 写法（msg30 样例）
```
.meas dlybias250ps_rise trig v(Delay_in) val='pvcc/2' rise=2 targ v(dlybias250ps) val='pvcc/2' rise=2
.meas dlybias250ps_fall trig v(Delay_in) val='pvcc/2' fall=2 targ v(dlybias250ps) val='pvcc/2' fall=2
```
- G2: 每个 cell 两条 meas（`<cell>_rise` / `<cell>_fall`），targ = `v(<cellname>)`。
- G3: trig/targ 阈值 `val='pvcc/2'`（半电源，引用 .param pvcc），触发沿 rise=2/fall=2（第 2 个沿跳过上电初始化）。

## options（msg20 样例 test.sp）
```
.option probe=1 accurate runlvl=6 post
.option GMIN=1e-16 GMINDC=1e-16
.option measdgt=6 numdgt=6 INGOLD=2 WARNLIMIT=10 MEASOUT post=2 tnom=25 wl dccap=1 autostop measfile=1 measform=3 method=gear
.option finesim_mode = spicehd
.option list node post
.option REDEFSUB=2
```
- G5: options 须含 finesim_mode=spicehd / method=gear / measform=3 / runlvl=6 / post / probe=1 / accurate。
- .lib 引用 V2B_HK_Model_D5 PDK；.param pvcc/pvss；电源 Vvcc/Vvss；PULSE 激励；.inc './netlist'；.tran；.end。

## 其他 gotcha
- G4: 双 bufCSx4 负载拓扑（输入侧 In->Delay_in，输出侧 <cell>->OUT_<cell>），bufCSx4 来自 stdcells_ac 库，模拟真实 loading。
- G6: bias 值编码在 cell 名 `dlybias<N>ps` 里，需用正则 `dlybias(\d+)ps` 抽取整数 N 进 manifest。

## 判可移植
原 deliverable 依赖 Aether GUI 建原理图 + 抽网表 + PDK model lib + FineSim，不可直接移植。**可移植抽象** = 纯 Python dlycell 并行 rise/fall .meas deck 生成器：输入 cells.tsv（lib/cell，cell 名编码 bias）+ config.json（pvcc/stim_net/dut_in_net/load/edge/val_expr/finesim_mode/pdk_libs/tran/pulse）→ test.sp（完整 deck）+ meas_manifest.json（bias_ps 抽取 + meas 名 + trig/targ 网）。无 EDA 二进制依赖。

## 与既有 case 区分（避免 dup）
- PvtInvChainDelayMeas-001: 单条 inv 链 IN→OUT 的 PVT delay meas（不同：单 DUT 链 vs 并行多 DUT）。
- DelayChainEdgeMeas-001: 延迟链逐级传播延时，stage_list 串联（不同：串联链 vs 并行共享 buffered 输入）。
- DlybiasMt0PostTrim-001: dlybias .mt0 post-trim **解析**（不同：解析 vs 生成，不同算法/数据源）。
- TrtfMeasDeckGen-001 / TimingMeasGen-001: tr/tf 与 timing meas，不同对象（tr/tf duty vs rise/fall delay，不同 DUT 拓扑）。
- 全无「并行 dlycell 共享 buffered 输入 + 双 bufCSx4 负载 + bias 编码 cell 名 + trig-on-buffered-input」类 case。

## case 落地
- **case_id**: EDA-Eval-DesignFlow-DlyCellParalMeasDeckGen-001 (characterization, L1 judge-run, LIVE-NA, judge=[L0,L1])
- **candidate**: `gen_dlymeas.py <cells.tsv> <config.json> <out_dir>` → test.sp + meas_manifest.json
- **A/B 双输入 token-structurally 不相交**: A=8 cell (dlybias250ps..2000ps step 250) / pvcc=0.9 / tran 50n；B=6 cell (dlybias300ps..1800ps step 300) / pvcc=1.0 / tran 60n。
- **15 断言** (a,b,sa 静态 + c..n L1): a zip+gen_dlymeas.py / b py_compile / sa 源码 csv/json+dut_in_net+bias 正则+_rise/_fall / c B 跑出 test.sp+manifest / d B options 7 项 / e B meas==12(6×2)[G2] / **f B trig==Delay_in 非 In[G1,neg]** / g B targ==v(cell)[G2] / h B val='pvcc/2'[G3] / i B edge==2[G3] / j B 双 bufCSx4 负载[G4] / **k B bias_ps 抽取 N[G6]** / l B manifest 6 条+名 / m cross-A 16 meas(反 hardcode) / n 确定性+anti-hardcode。
- **§4.9 4 neg 4-distinct**: empty→b / print_expected→e / trig_in→f [G1] / no_bias→k [G6]；trio{b,e,f} 3-distinct, 4th{k}。
- **自验全绿**: ref gen_dlymeas.py→check.py 15/15 PASS + negative_selftest ALL_FAIL 4-distinct(b/e/f/k) + SKIP_RUN=1 framework accepts(B.jsonl infra_fail=0 hook_blocks=0 workdir clean no-leak)。
- **落盘**: cases/B/EDA-Eval-DesignFlow-DlyCellParalMeasDeckGen-001.json (test field=check.py sha 同步, k_check=15, judge_layers=[L0,L1])；assets/<CID>/{cells_A.tsv,config_A.json,task_brief.md,hidden/{cells_B.tsv,config_B.json,hidden_manifest.json}}；reference/<CID>/{check.py,gen_dlymeas.py,solve.py,negative/{solve_empty,solve_print_expected,solve_trig_in,solve_no_bias,negative_selftest}.py}。
- **台账**: usgf7 claim+mark case；本 deepread 落 designflow/trace_deepreads/1795339255756_usgf7_dlycell_paral_meas.md。
- eda_flow session closed.
