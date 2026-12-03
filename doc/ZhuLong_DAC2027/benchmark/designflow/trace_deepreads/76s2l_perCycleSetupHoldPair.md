# Deepread: 1796195308896_76s2l (chengk @ hfhds201/hfeg0plg99, mc=33, waveform)

> Round r2092 造题轮选料 → 深读。本轮因 40min 硬预算用尽于选料+深读，**DEBT=1，synthesize 下轮交付**。

## Trace 事实

- **session**: `1796195308896_76s2l`（chengk @ hfhds201=10.129.32.75=.75 本机，summary.tsv 多 host 副本取 hfeg0plg99 一致）
- **规模**: 89 msgs / 498KB messages.json（.75 本机可直读，无需 ssh 外机）
- **domain 关键词**: waveview:139; synopsys:9; analog:1（D-pure waveform，无 hspice/finesim/virtuoso/calibre/drc/lvs 混入）
- **真实用户意图**: 用 Synopsys Custom WaveView ACE（Tcl / `sx_*` API）开发"逐时钟周期 setup/hold 配对测量"脚本，交付可复跑的 config-driven 批处理工具链。
- **trace_source 锚点全实**（.75 grep summary.tsv 确认 chengk+76s2l+mc33+waveview:139）。

## 用户逐字原话锚点（msg 35 + msg 55/56）

> msg 35: "作出以下优化，测量得到ref信号的上升沿穿过vref时刻t1后，在左右扩展1ns的时间区间内找数据信号穿过vref并且最靠右边的时刻t2，计算出setup = t2-t1，测量t1后ref信号第一个下降沿穿过vref的时刻t3，在t3右边扩展一个2ns的时间段，测量出数据信号在这个时间段内穿过vref的时刻中最小值t4，计算hold=t4-t3，时钟每个周期都采用以上方法，得到所有周期的setup hold时间，输出setup最小值以及对应时刻,hold最小值以及对应时刻"

> msg 55/56: "将波形路径，信号文件路径，配置到config中，读入config执行，vref自动计算为当前波形y值的一半，运行方式参考 .../code/eye_cros/"

## 核心算法（智力核心 = SUT 必须实现）

对每个 `[group]`（base 总线模式 + ref 单信号），对 ref 的每一个时钟周期：

1. **t1** = ref 该周期 RISE 沿过 vref 的时刻
2. **setup**: 在 `[t1 - suD, t1 + suD]`（suD=1ns）窗口内，取 base 信号过 vref 的**最靠右（最大）**时刻 t2；`setup = t2 - t1`
3. **t3** = t1 之后 ref 第一个 FALL 沿过 vref 的时刻
4. **hold**: 在 `[t3, t3 + hoD]`（hoD=2ns）窗口内，取 base 信号过 vref 的**最小值** t4；`hold = t4 - t3`
5. 全周期收集后输出：`min_setup` + 对应 `min_setup_at`(=t1)；`min_hold` + 对应 `min_hold_at`(=t3)；无有效配对 → `NA`
6. **vref 自动**: 每个 waveform 独立 `vref = (sx_meas_max + sx_meas_min) / 2`（用户要求"y 值一半"= 中点）

## 关键产物（trace 内）

- `code/eye_cros/tt_signal.lis` — 信号列表 INI（5 group，见下）
- `code/measureMinSetupHold.tcl` — 核心 proc（被测智力核心）
- `code/measure_suphold.cfg` — config（FsdbPath/SigFile/suD/hoD/outFile）
- `code/measure_suphold.tcl` — 批量主程序（-ace_no_gui / -ace_cmd_arg）
- `code/run_measure_suphold.sh` — bsub 运行脚本
- FSDB: `/proj/ddgoa/V0/.../tt25.fsdb`（生产路径，29GB 量级，不可入沙箱）

## tt_signal.lis（5 group，逐字实）

```ini
[g_po1]
base=xi76.xi68.xi_rweccut_w.v(po1<*>)
ref=xi76.xi68.v(rdecctoctrli)
[g_po2]
base=xi76.xi68.v(corw<*>)
ref=xi76.xi68.v(mwreccto_i7)
[g_po3]
base=xi76.xi68.xi_rweccut_w.v(po2<*>)
ref=xi76.xi68.v(wrecctoi)
[g_po4]
base=xi76.xi68.xi_rweccut_w.v(powi<*>)
ref=xi76.xi68.v(wrlati)
[g_po5]
base=xi76.xi68.xi_rw2b_7.v(dwcnpre<*>)
ref=xi76.xi68.v(latw7_b0)
```

## 实测锚点值（trace 内 bridge 输出，用于合成 reference）

- ref rdecctoctrli RISE @vref=0.4: 15.35, 18.37, 21.34, 24.36, 27.35, 30.37 ns ...（约 3ns 周期）
- ref FALL: 15.68, 18.xx ...
- auto vref: ref=0.40054V, base po1=0.38079V
- 结果样例（vref=0.4, suD=1ns, hoD=2ns）:
  - g_po1 po1<0>: min_setup=-0.4534ns @t1=57.34ns (n=105); min_hold=0.9632ns @t3=354.7ns (n=67)
  - g_po5 dwcnpre 有 hold=NA（窗口内无 base 沿）
- po1<*> 展开 8 bit（po1<0>..po1<7>）；5 group 共 ~8+8+8+8+8=40 base 信号

## 合成计划（下轮交付，DEBT=1 → case_id 待定）

**case 名**: `PerCycleSetupHoldPairProduce-001`（D / waveform）

**诚实离线化**: FSDB 29GB 不可入沙箱 → 用 WaveView `sx_create_scan`（RISE/FALL/CROSS）+ `sx_fetch_x` 把每个信号的过 vref 时刻提取成 `edges.csv`（每行: group,signal,edge_type,t_ns）。**智力核心 = INI 解析 + 总线展开 + 逐周期 setup/hold 边沿配对 + min/@t 输出 + vref 自动中点 + NA 处理，全由 SUT 在 Python 实现**。这忠实保留用户工程意图（用户原话逐字锚点），离线化仅剥离"开 FSDB 取边沿"这一步（同 ChktimingCckParseProduce-001 / GrDecPwrMeasure 模式，§7.4 非看图题——输入是文本边沿表非波形图）。

**附件 assets/PerCycleSetupHoldPairProduce/**:
- `tt_signal.lis`（A 档，5 group 逐字实）
- `edges_A.csv`（A 档边沿表：~40 base + 5 ref 信号 × RISE/FALL/CROSS @vref，~数百行）
- `task_brief.md`（用户原话 + 算法规格 + 输出格式契约）

**hidden B**（token-disjoint，不进 SUT 沙箱）:
- `tt_signal_B.lis`：5 group，base/ref 用**不同层级路径**（如 `tb.dut.xi_a.v(data<*>)` / `tb.dut.v(clk_n)`），group 名 `g_dataA..g_dataE`，bit 宽度不同（如 4/6/8/5/8）
- `edges_B.csv`：B 档边沿表（不同周期数、不同 vref、注入 2 类违规：① 某 base setup 窗口无沿→NA；② 某 hold 窗口多沿→取最小校验）
- `hidden_manifest.json`

**reference/PerCycleSetupHoldPairProduce/**:
- `solve.py`（gold：解析 INI + edges CSV + 逐周期配对 + min/@t + vref 中点 + NA + CSV 输出）
- `negative/`：① `print_only.py`（打印期望串不做计算）② `core_deleted.py`（删配对循环留空壳）③ `hardcode_a.py`（A 档答案硬编码）+ `negative_selftest.py`（3 neg 全 FAIL）

**check.py 断言计划（≥8，k_check = k_rationale）**:
1. zip 内 N 文件齐全（solve.py + out_A.csv + out_B.csv + report.md）
2. out_A.csv 列结构：group,base,vref,min_setup_ns,min_setup_at_ns,min_hold_ns,min_hold_at_ns,n_setup,n_hold
3. INI 解析：5 group 全识别，base 总线展开数正确（A: po1=8,corw=?,...）
4. vref 自动中点：每个信号 vref=(max+min)/2（A 档 ref≈0.4005）
5. setup 配对正确性：抽 3 个 base 的 min_setup 与 gold 数值一致（±1e-4 ns）
6. hold 配对正确性：抽 3 个 base 的 min_hold 与 gold 一致
7. NA 处理：g_po5 某 base hold=NA 正确输出（窗口无沿）
8. @t 时刻正确：min_setup_at / min_hold_at 与 gold 一致
9. **B-only 校验**（anti-hardcode）：B 档某 base setup 窗口注入"无沿"→ 必须 NA（A 档无此 case，硬编码 A 会错）
10. **B-only 校验**：B 档某 hold 窗口注入 3 沿 → 取最小（不是最大/平均）
11. n_setup/n_hold 计数与全周期数一致
12. 报告 report.md 含算法说明 + min setup/hold 汇总表

**3 neg 全 FAIL**：print_only（断言 5/6/7 FAIL）、core_deleted（断言 3/4/5 FAIL）、hardcode_a（断言 9/10 B-only FAIL）。

**test_rationale**（k=12 条断言：①…⑫ 同上）。

## 下轮 ETA

r2093 直接进入合成（深读已完成），预计 1 轮交付 `PerCycleSetupHoldPairProduce-001`。需在 .75 上用 WaveView bridge（`run_code lang=tcl`）对 tt25.fsdb 跑 `sx_create_scan` 提取 A/B 边沿表（A=chengk 原 5 group，B=token-disjoint 新造）。
