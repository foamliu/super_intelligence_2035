# wj4a9 mt0_pin_judge deepread

## Trace
- session: 1795006552050_wj4a9
- user: harrywu @ hfeg0pkn003 (10.129.2.12)
- mc: 242 (active .messages.json, 1.5MB, 214 msgs)
- domain: waveform (netlist-dominant, hspice)
- scan: eda_trace_20261202.log

## 已有 sibling case
- EDA-Eval-DesignFlow-FsdbCutterFrontend-001 (shard B, subtask: fsdb_cutter.py 时间窗+信号裁剪)
- 本 case 取不同 subtask: mt0 解析 + pin 角色判决

## 用户意图
harrywu 在 TraceVizTool 做 DDR6 时序分析。流程: FSDB 波形 → .meas 脚本测 rise/fall → .mt0 解析 → cell 输入输出判决。

核心问题 (msg[22]): cell 多输入单输出时, meas 名需标 input0/input1/output 前缀, 工具按前缀对号入座后判决。用户原话: "在写meas脚本的时候名字里面就标记好input0，input1，output等，工具拿到mt0文件之后，可以根据名字里带的这些key直接对号入座"

Bug (msg[54]): 改了名字但没改判决逻辑, sensetrimn 被当输出导致 "输出无波形边沿" 误判。
Fix (msg[101-102]): mt0 里标的是对的, net16 有边沿, 但判决仍说无边沿 → 根因是判决逻辑没用 role tag。

## 关键代码结构 (from trace)
- `fsdb.py::build_meas_sp`: 生成 .meas, 加 role 前缀 (out_/in0_/in1_)
- `fsdb.py::parse_mt0`: 解析 .mt0 → {byuid: {R:[...], F:[...], rise:[...], fall:[...], INIT:val}}
- `runner.py::_judge_multi`: 判决 (backend, row, candidates) → (ok, name, note, time)
- `runner.py::TraceRunner`: 主 runner, bsub 提交 + mt0 回填 + 缓存复用

## .mt0 格式
```
$DATA1 SOURCE='HSPICE' VERSION='...'
.TITLE 'trace_meas'
in0__sensetrimn__r1  rise  1  6.3900e-07  ...
in0__sensetrimn__f1  fall  0  error
out__net16__f1       fall  1  6.4050e-07  ...
```
- meas 名: `<role>__<net>__<r|f><n>`, role=in0/in1/.../out
- 时间秒, 工具转 ns
- count=0 + error = 恒值无翻转

## Reframe
纯 stdlib `mt0_pin_judge.py`:
1. 解析 .mt0 → 提取 meas name + edge_type + count + value
2. 正则 `^(in\d+|out)__(.+)__([rf])(\d+)$` 拆 role/netname/edge_type
3. group by (role, netname) → rise/fall times
4. output pin = role=='out' 的 pin, first_edge = min(rise+fall)
5. judge: 输入中 has_edge 且 first_edge ≤ output_edge, delta 最小者为 winner
6. 输出结构化 JSON

## Case
- A: nor2LVx1_org XI18, 2 in 1 out, sensetrimn(639ns rise) → net16(640.5ns fall), delta=1.5
- B (hidden): mxi2LVx2_org XI7, 4 in 1 out (bus cmout<5>/cmoutn<5>), only in0 has edge(639ns) → out(639.1ns), delta=0.1
- 15 断言, judge_layers [L0,L1], anti-hardcode: 3 fake (print_only/core_deleted/hardcode_a) 全 FAIL
