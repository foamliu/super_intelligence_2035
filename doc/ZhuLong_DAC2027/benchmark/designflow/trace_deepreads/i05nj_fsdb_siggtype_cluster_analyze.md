# Deepread: 1788576850634_i05nj (wellesc @ hfeg0pkn004, mc=143, waveform/analog_context)

trace_source: user=wellesc host=hfeg0pkn004 session_file=1788576850634_i05nj.messages.json match_count=143
real_task_summary: 用 fsdbreaderskill 通过 fscript 把 finesim.fsdb 里的模拟信号 `xi_channel.xi_chanmid.xi_chanmidsc0.xi_controller.writecmdall` dump 成 .tbl 文本表，再 parse+analyze（工程后缀时间/值、模拟 vs 数字信号类型判定、过零分析）。

## 3 subtasks
- T1 (msg0-47): 读单个模拟信号 → fscript dump out.tbl (375KB/15159 行) → parse_time/parse_value（p/n/u/m 后缀）→ 统计(min/max/mean/first/last) + 过零计数。signal=writecmdall 模拟电流，15158 点，0..1.515751us，min=-9.66442m@851.2ns，max=704.913m@836.1ns，mean=8.65785m，13 个过零聚集在 831ns~1.061us。
- T2 (msg48-102): skill-creator 改进 fsdbreader skill（doc-gen + ref impl），关键洞察=detect_signal_type 用双峰驻留判定（静止模拟信号常被误判为数字）。
- T3 (msg103-153): 从 AutoDebug_Project 提取 waveview_adapter → 独立 waveview_fsdb_reader.py，信号名归一化（scope.v(net)↔v(scope.net)）。

## 选用 subtask & 去重区分
选 T1 的核心可测逻辑，但聚焦**已有 D case 未覆盖**的角度，避免与以下 CROSS_TRACE_DUP：
- FsdbWaveformParseAnalyzeProduce-001 (colinxu): 多信号 40 点 边沿/脉冲/过零计数
- FsdbTrTfGlitchExtract-001 (gallopc): WaveView tbl tr/tf/glitch/rail 检测
- FsdbHierProbeFallbackProduce-001 / FsdbPwlExtract-001 等

**本 case 的 distinct angle**：
1. **双峰驻留信号类型判定 (bimodal dwell-time)**：模拟信号常静止于 0 附近，朴素"近 0 或近 1"判定会误判为数字；正确做法=信号必须在两个不同极值附近都有显著驻留时间才算数字，否则模拟。这是 T2 的关键洞察，可独立失败。
2. **过零簇分析 (zero-crossing clustering)**：不只是数过零个数，而是把时间上相邻的过零聚成簇（gap 阈值），报告簇数 + 每簇起止/大小。T1 实测 13 个过零聚集在 831ns~1.061us（本质 1~2 簇）。
3. **工程后缀 parse（p/n/u/m）+ 规模**：单信号 15k+ 点，时间后缀 p/n/u，值后缀 n/u/m，scale 测试。

## .tbl 格式（真实 fscript dump）
```
        TIME v(xi_channel.xi_chanmid.xi_chanmidsc0.xi_controller.writecmdall)
        0.0  32.554873n
 100.000000p -170.548176n
 200.000000p -373.651225n
 ...
   1.515751u 32.672805n
```
- 首行：列标题（TIME + 信号表达式，可能带 `scope.v(net)` 形式需归一化）
- 数据行：`<time_str> <value_str>`，工程后缀 p=1e-12 n=1e-9 u=1e-6 m=1e-3，`0.0` 无后缀=0.0

## check 设计（11 断言，独立 oracle re-parse B）
A=fixture_A.tbl (模拟信号，~固定)，隐藏 B=fixture_B.tbl (不同信号+不同分布+含数字信号混入测 bimodal 反硬编码)。
check 用独立 parser 解析 B，断言：信号名归一化 / sample_count / time_range(start,end,duration) / value min/max/mean/first/last / signal_type(analog) / zero_crossing count / cluster count + 首簇范围 / B2 数字子表 signal_type==digital（反硬编码 A 的 analog 假设）。
