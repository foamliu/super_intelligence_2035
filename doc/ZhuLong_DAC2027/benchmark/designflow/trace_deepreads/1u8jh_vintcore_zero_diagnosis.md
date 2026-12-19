# Deepread: 1796267372182_1u8jh — vintcore zero diagnosis

**Session**: 1796267372182_1u8jh (kevin3d @ hfeg0pkn002, mc=189)
**Scan**: 20261203_130235 summary.tsv, domain=waveform (netlist:820;analog:404;lvs:197;waveview:157)
**Claimed**: r2130 (2026-12-04), domain=waveform
**Total msgs**: 101

## Session overview

Totem-SC IR 分析 + WaveView Tcl zpower 提取 + finesim 仿真 + LSF 队列管理。
用户 kevin3d 在 /rundata/totem/ddgoa/IR/20261116/ 下做 DDR5 IR drop 分析，
用 WaveView Tcl 脚本从 finesim FSDB 波形中提取 422 个 power domain 的 zpower（isub 电流）。

### 子任务清单（按 msg 索引）
| msgs | 子任务 | domain | case 潜力 |
|------|--------|--------|-----------|
| U0-U6 | 队列比较 totem_cad vs wv_queue | infra | 低 |
| U7-U22 | bench 实测纠错（~300s/query 非 ~1s）+ 422 域提取策略 | waveform | 中 |
| U23-U36 | Tcl 报错诊断 + 422 域提取脚本进度检查 | waveform | 中 |
| **U37-U46** | **vintcore/vintcoredq 零值根因诊断** | **waveform+netlist** | **★最高** |
| U49-U56 | C-die-priority fix 验证 | waveform | 中 |
| U57-U68 | 历史 ignore 时间对比（nlv+仿真耗时） | analog_context | 中 |
| U69-U90 | IGNORE_PROBE list diff + si.inp 比较 | schematic_netlist | 中 |
| U91-U100 | 245h run 挂起分析 | infra | 低 |

## ★ 最佳 case 候选: vintcore 零值根因诊断 (U37-U46)

### 用户意图 (U37 原文)
用户 grep zpower 提取结果 `10667_idd4r_internal_avg_current_old422.txt`，发现：
```
vintcore      xi_a_top.isub(inh_vintcore)       0  0  0  0
vintcoredq    xi_a_top.isub(inh_vintcoredq)     0  0  0  0
vintzDataAbusBot  xi_c_top.isub(...)            8.5e-06  ...  (非零)
```
用户问："为啥corecoreqd是0啊，这不合理吧，这个是不是应该只查cdie，不查adie"

### 根因 (A42)
1. **zpower 提取 Tcl 脚本的信号选择规则 = "最短路径优先"**：
   ```tcl
   if {![info exists domain_topsig($domain)]} {
       set domain_topsig($domain) $name
   } elseif {[string length $name] < [string length $domain_topsig($domain)]} {
       set domain_topsig($domain) $name  ;# 更短的就替换
   }
   ```
2. `xi_a_top.isub(inh_vintcore)` (28 chars, A-die) 比 `xi_c_top.xi_array16gtop...isub(inh_vintcore)` (C-die, 更长) 短
3. "最短优先"规则选了 A-die 信号而非 C-die
4. A-die 的 15 个 bank 实例在 IGNORE_PROBE_INST.list 中被 ignore
5. 因此 A-die 顶层聚合电流几乎为 0

### 422 域分布
- 418 个域取 xi_c_top（C-die）→ 有电流
- 4 个域取 xi_a_top（A-die）→ 零值（vintcore / vintcoredq + 另 2 个 DLDO 输出域）

### 修复方案（两选一）
1. **方案1（快速）**: 强制 C-die 优先 `if {[string match "*xi_c_top*" $name]} { set domain_topsig($domain) $name }`
2. **方案2（严谨）**: 聚合所有 top 下的同名域电流求和

### Case 设计思路
- **domain**: waveform (或 schematic_netlist，因涉及 netlist 层次+IGNORE_PROBE)
- **deliverable**: 诊断脚本 diagnose_zero_domains.py，输入 zpower 提取结果 + netlist 层次信息 + IGNORE_PROBE list，输出零值域根因报告（JSON）
- **check 要点**:
  1. 正确识别零值域（vintcore/vintcoredq 等 4 个）
  2. 正确识别根因：信号选择规则（最短路径）选了 A-die
  3. 正确关联 IGNORE_PROBE_INST 导致 A-die 聚合电流为零
  4. 正确区分有电流域（xi_c_top）与零电流域（xi_a_top）
  5. 修复建议合理（C-die 优先 或 聚合所有 top）
- **hidden B**: 不同 zpower 提取结果（不同域零值组合）+ 不同 IGNORE_PROBE 配置
- **assets**: zpower 提取结果摘录 + netlist 层次摘录 + IGNORE_PROBE_INST.list 摘录 + Tcl 信号选择逻辑摘录

### Trace 锚点
- user: kevin3d
- host: hfeg0pkn002
- session: 1796267372182_1u8jh
- match_count: 189 (scan 20261203_130235)
- real_task_summary: Totem-SC IR 分析中 WaveView Tcl zpower 提取脚本产出 vintcore/vintcoredq 零值，根因=信号选择"最短路径优先"规则选了 A-die(xi_a_top) 而非 C-die(xi_c_top)，A-die bank 被 IGNORE_PROBE_INST 裁剪导致聚合电流为零

## 其他子任务摘要（备选）

### U57-U68: 历史 ignore 时间对比
用户要求对比不同 IGNORE_PROBE 配置下 nlv 和仿真耗时。agent 写 hist_ignore_times.py 解析 run.log 提取时间。可造 analog_context 类 case（deliverable=时间对比报告脚本）。

### U69-U90: IGNORE_PROBE list diff + si.inp 比较
用户问"精简什么，zpower吗"，agent 对比新旧 IGNORE_PROBE_SUBCKT.list + 找 si.inp + cmp_siinp.py 哈希比较 5 个 pattern 的 si.inp。可造 schematic_netlist 类 case（deliverable=配置差异报告）。

## 下一轮计划
1. 合成 vintcore 零值诊断 case（首选）
2. 创建 assets: zpower 提取结果摘录 + netlist 层次 + IGNORE_PROBE list + Tcl 选择逻辑
3. 写 check.py（≥8 断言: 零值域识别/根因/top 归属/IGNORE_PROBE 关联/修复建议）
4. hidden B: 不同域零值组合 + 不同 ignore 配置
5. 自验 + 负样本
