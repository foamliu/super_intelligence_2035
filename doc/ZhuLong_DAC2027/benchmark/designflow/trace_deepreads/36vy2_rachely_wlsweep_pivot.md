# Deepread: 1796349313459_36vy2 — rachely FineSim W/L sweep + .mt0 parse + pivot/gap tables

## trace_source
- user: rachely
- host: hfeg0plg94 (canonical; also hit on plg83/plg74/hfeahpc505/hfeahpc504)
- session: 1796349313459_36vy2 (211 msgs, 791KB)
- match_count: 30 (netlist:48;synopsys:28;hspice:20;pex:8;analog:7;cadence:1;aether:1)
- domain: spice_sim (FineSim PVT W/L sweep + post-sim .mt0 data processing)
- ledger: claimed r2234 (B shard), status=claimed, awaiting synthesis

## 真实用户意图（9 条 user 文本请求，逐字）
1. U#0: "/rundata/drgoa/V0/simdir/finesim/workdir/rachely/00dlycell/00ZL/Dly_PVT/ 这个路径下input.sp是tb文件，组合仿真的corner有ff tt ss，温度有-40 25 110，电压有0.94 0.98 1.1， 1.3，对应alter，生成的文件会从#1到#36，run是运行文件，这是一个仿真，这里面的wid和len是固定值，但同时，wid想从150n扫描到900n，以150n为step，len想扫描64n 128n 160n 200n这几种情况，请你帮写相应的TB 并进行仿真，关注这delayr_3 delayr_4这两个数值..."
2. U#1-2: "我看tb是不是已经生成好了 可以run了 ？加快速度"
3. U#3: "仿真跑完了帮我处理下数据吧.../WLsweep/ 抓取数据请抓取带#的文件，比方说 .../W900_L128/result_W900_L128_20261204_1046/input#1.mt0~input#36.mt0，等等 不要抓 .../input.mt0 处理数据的方式请参考 .../00MosCap/00ZL/make_pivot_tables.py .../make_gap_tables.py"
4. U#4: "pivot_tables_all.csv — 需要改一下 宽表：每个(参数)一张表，表内 36 个 corner 块(corner×电压×temp)，行=wid、列=len，单位 ns"
5. U#5: gap_tables.csv — PVT gap（全场景 max−min）/ P gap（按 temp,vdd 分块过 corner max-min）/ T gap（按 corner,vdd 分块过 temp max-min）/ Vgap（按corner，temp 分块过Vdd max-min）; gap_ratio_tables.csv — 对应相对值（百分比）：(1)PVT/TT 1.1V 25C (2)P/TT (3)T/25C (4)V/1.1V
6. U#6: 同上但分组维度微调：P gap 按 vdd,temp 分块过 corner; T gap 按 vdd,corner 分块过 temp; V gap 按 corner,temp 分块过 vdd
7. U#7: "然后相同的参数按照 delayr_5 delayr_4 这样的方式排列，然后再下一个参数"
8. U#8: "比方说 PVT gap ratio delayr_5 delayr_4 然后再是 P gap ratio delayr_5 delayr_4 懂吗？"

## 仿真上下文（assistant 实现 + 核实）
- FineSim 仿真，design = 00dlycell/00ZL 延迟单元（Dly_PVT），NMOS cap widn1/lenn1 参数化
- 36 PVT alter: corner(ff/tt/ss) × vdd(0.94/0.98/1.1/1.3V) × temp(-40/25/110°C) = 3×4×3=36
- alter 命名: `<idx>_<corner>_<vdd>v_<temp>c` e.g. `1_ff_0.94v_-40c`, `13_tt_0.94v_-40c`, `25_ss_0.94v_-40c`
- W/L 扫描: widn1=150/300/450/600/750/900 nm (6), lenn1=64/128/160/200 nm (4) → 24 组合 × 36 alter = 864 .mt0
- 每个 alter 产 `input#N.mt0` (N=1..36); `input.mt0` 是 base/基线段**不属于** 36 alter（用户明确要求只抓带#的）
- .mt0 格式: `* Title: "1_ff_0.94v_-40c"` 行 + `delayr_3 =  1.8231e-09  targ=.. trig=..` 测量行; 失败值 error/failed
- 测量量: delayr_0..5 / delayf_0..5（关注对象从 delayr_3/delayr_4 演进为 delayr_5/delayr_4，U#7 定稿顺序 delayr_5 在前）
- agent 写脚本: gen_wl_sweep.py(24目录生成器) / collect_results.py / parse_results.py(.mt0→CSV) / make_pivot_tables.py(宽表) / make_gap_tables.py / make_gap_tables_v2.py(4类gap+ratio) / validate.py / 多个 bsub 提交/监控脚本

## 关键 .mt0 解析逻辑（来自 collect_results.py / parse_results.py）
```python
TITLE_RE = re.compile(r'^\*\s*Title:\s*"(?P<name>[^"]+)"', re.M)
VAL_RE   = re.compile(r'^\s*(?P<meas>delay[rf]_\d)\s*=\s*(?P<val>\S+)', re.M)
ALTER_RE = re.compile(r'^(?P<idx>\d+)_(?P<corner>[a-z]+)_(?P<vdd>[\d.]+)v_(?P<temp>-?\d+)c$')
# to_float: error/failed/fail/nan/None → "" (空)
# 输出 WLsweep_all.csv 列: corner,temp,vdd,wid_nm,len_nm,alt,alt_name,delayr_0..5,delayf_0..5 (单位秒 SI)
# 只抓 input#N.mt0 (N=1..36), 跳过 input.mt0
# 每组合取"最近且含 36 个 input#*.mt0"的 result 目录
```

## 关键 pivot/gap 逻辑（来自 make_pivot_tables.py / make_gap_tables_v2.py）
- **pivot_tables_all.csv 宽表**: 每个参数(delayr_5, delayr_4)一张表; 表内 36 corner 块(corner×vdd×temp); 块内 行=wid(150..900n) 列=len(64/128/160/200n); 单位 ns (秒×1e9)
- **CORN_PREF 排序**: corners 按 ff/tt/ss 顺序（非字母序）; temps -40/25/110; vdds 0.94/0.98/1.1/1.3
- **gap_tables.csv (4 类 gap, 单位 ns)**:
  - PVT gap: 全场景 max−min（不分块）
  - P gap: 按 (vdd, temp) 分块, 块内 max−min over corner
  - T gap: 按 (vdd, corner) 分块, 块内 max−min over temp
  - V gap: 按 (corner, temp) 分块, 块内 max−min over vdd
- **gap_ratio_tables.csv (相对值 %)**:
  - PVT gap / TT@1.1V/25C
  - P gap / TT 对应相对值
  - T gap / 25C 对应相对值
  - V gap / 1.1V 对应相对值
- **排列顺序 (U#7-8 定稿)**: 每类 gap 内, 参数按 delayr_5, delayr_4 顺序; gap 表与 gap_ratio 表分别; 即 PVT gap(delayr_5) PVT gap(delayr_4) P gap(delayr_5) ... ; ratio 同理
- gap 表结构: grouped_block, 列 = group keys (P→T\V 标签, T→P\V, V→P\T), 行 = wid, 每组重复 len 列

## 可移植 reframe 设计（下轮合成路径）
- **核心可复刻推理** (5 层, 全可纯 Python 复刻):
  1. .mt0 解析: Title 行 → alter 名 → (idx,corner,vdd,temp) 正则解析; delay[rf]_N 测量行 → 数值(秒); error/failed → 空; 只抓 input#N.mt0 跳过 input.mt0
  2. PVT 角点映射: `<idx>_<corner>_<vdd>v_<temp>c` ↔ corner(ff/tt/ss) × vdd(4) × temp(3); idx 1..36
  3. pivot 宽表构建: 每参数一张表, 36 corner 块, wid×len 矩阵, 秒→ns 换算, CORN_PREF(ff/tt/ss) 排序
  4. 4 类 gap 计算: PVT(全场景max-min) / P(按vdd,temp分块过corner) / T(按vdd,corner分块过temp) / V(按corner,temp分块过vdd)
  5. gap_ratio: 4 类 gap 相对 TT@1.1V/25C 基线的百分比; 排列顺序 delayr_5→delayr_4
- **离线化披露**: trace 用 FineSim 真跑产 .mt0; reframe 改 synthetic .mt0 文件（FineSim .mt0 文本格式真实存在且 agent 已完整抓取格式规范）+ 纯 Python 解析/pivot/gap 生成器. core 5 层推理全保留, 跑 FineSim 不增覆盖（.mt0 是 post-sim 文本输出, 解析+表生成是用户真实意图核心）. 非离线化退化高风险类（core 是数据处理非 sim 物理量）.
- **自包含**: synthetic .mt0 生成器（参数化 corner×vdd×temp×wid×len×delayr_5/delayr_4 数值）. A 集: 子集 W/L 组合(如 W300/W600 × L64/L160) × 36 alter, delayr_5/delayr_4 特定数值. B 集: 不同 W/L 组合(如 W150/W450/W750 × L128/L200) × 36 alter, 数值全不同 + corner 顺序打乱 + 部分值 error 守卫.
- **不可便携披露**: 真实 /rundata/drgoa drgoa 00dlycell 延迟单元设计 + FineSim input.sp/measure.sp TB + make_pivot/make_gap 参考脚本 均 CXMT 内部专有.
- **check.py 设计**: k≥12 断言:
  a. zip 合法含 wl_sweep_pivot.py
  b. 脚本在 B 目录跑通 rc=0
  c. pivot CSV 存在且表头格式正确
  d. pivot 含 2 参数表 (delayr_5, delayr_4)
  e. 每参数表 36 corner 块齐全
  f. pivot 单位 ns (数值量级 1e-9→1, 非秒)
  g. B 集首 corner 块首 wid×len 值正确 (容差)
  h. gap CSV 存在且 4 类 gap 齐全 (PVT/P/T/V)
  i. PVT gap = 全场景 max−min 正确
  j. P gap = 按(vdd,temp)分块过corner max−min 正确
  k. gap_ratio CSV 存在且 4 类 ratio 齐全
  l. ratio = gap/TT@1.1V25C 百分比正确
  m. 跨输入守卫: B 集数值≠A 集 (anti-hardcode)
  n. 排列顺序 delayr_5 在 delayr_4 前
  o. error/failed 值正确处理为空/跳过
  p. 3-seed 随机化幂等
- **hidden B 守卫**: 不同 W/L 组合 + delayr 数值全不同 + corner 块顺序 + 部分 error 值
- **negatives**: empty-shell / only-print-expected / hardcoded-A / ref-core-deleted 全 FAIL
- **deliverable**: wl_sweep_pivot.py + pivot_B.csv + gap_B.csv + gap_ratio_B.csv
- **判分类**: spice_sim L1 (纯 Python 解析+表生成, 同 NetlistCmp/WvTrtfDutySummarizer/Mt0MeasureStat 包络; 真跑 FineSim 不增覆盖故非离线化退化)

## DEBT
- r2234 时间预算（40min）耗尽于: P0 forge 清查 + B-domain mc5-30 fresh scan + 977uc 已合成核实 + 36vy2 claim + scp fetch(791KB) + 全 9 user msg deepread + 5 关键脚本内容抓取. 未及合成. 已 claim 台账 (防 dedup 丢失). deepread 完整 + reframe 设计就绪, ETA r2235 合成.
- 下轮最高优先: 按 reframe 设计合成 36vy2 case → task_id 建议 WlSweepMt0PivotGapProduce-001.
