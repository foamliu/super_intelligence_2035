# 深读笔记: 1795606362897_erb23 (weiyue@hfeg0pkn005, mc47)

**trace_source**: user=weiyue, host=hfeg0pkn005, session_file=1795606362897_erb23.messages.json, match_count=47, real_task_summary=G5CIP v0.9 vs v0.94 characterization 对比图复刻
**keywords**: hspice:909;netlist:532;drc:273;pex:253;lvs:215;pdk:209;rtl:201;icc2:48 (大流量 PEX/sim flow, 但本 session 聚焦对比图)
**trace**: 11.2MB / 21 msgs (含大量 image base64, 文本部分精简)

## 用户真实意图 (msg 0)
> /proj/train/V0/workdir/weiyue/Simulation/Hspice/image/V1_vs_G5CIP_Nthin_width_0.21u_length_0.047u_temp_98_corner_tt_Vdd_1.1_0.8_0.6 下面的几张图，你换成 G5CIP v0.9 和 v0.94 版本的数据，画出一样的图存在 /.../image/G5CIP_v0.9_vs_G5CIP_v0.94_Nthin_width_0.21u_length_0.047u_temp_98_corner_tt_Vdd_1.1_0.8_0.6。你现在是否有复用的脚本

即：已有 V1_vs_G5CIP 对比图（6 张 PNG），要换成 G5CIP v0.9 vs v0.94 两版本对比，同风格同参数，存新目录。

## 6 种对比图（deliverable 形态）
V1_vs_G5CIP 目录下 6 PNG：
- `Idsat_Idoff.png` (x=Idsat, y=Idoff)
- `Vtsat_Cch.png` (x=Vtsat, y=Cch)
- `Vtsat_Ceff.png` (x=Vtsat, y=Ceff)
- `Vtsat_Cgd0.png` (x=Vtsat, y=Cgd0)
- `Vtsat_Idoff.png` (x=Vtsat, y=Idoff)
- `Vtsat_Idsat.png` (x=Vtsat, y=Idsat_dw)

## 数据流（assistant 探查得到，msg 1-16）
- `make_config.py` → 生成 `cells_config_<version>.csv`（器件清单 + W/L/corner 参数）
- `run_cells.py` → 跑 AC+DC 仿真，生成 `aligned_<device>.csv` 和 `merged_results.csv`
- 数据目录：
  - `G5CIP_result/00_streams_G5_CIP_Model_L6_v0d9/` (v0.9)
  - `G5CIP_result/00_streams_G5_CIP_Model_L6_v0d9_Rev04/` (v0.94 = Rev04)
- 关键 CSV（read_files 读到）：
  - `G5CIP_result/ntn_Vt_vs_Vdd_T25C_tt_w0p21_l0p041.csv` (Vt vs Vdd 表)
  - `G5CIP_config/cells_config_G5_CIP_Model_L6_v0d9.csv`
  - `G5CIP_config/cells_config_G5_CIP_Model_L6_v0d9_Rev04.csv`
- 绘图脚本：`/home/weiyue/agentdir/train/V0/agent_generated_scripts/replot_vtsat_idsat.py` (925 行, pixel-perfect faithful 复刻 Vtsat_Idsat.png)
- 参数过滤条件：Nthin / width=0.21u / length=0.047u / temp=98 / corner=tt / Vdd=1.1,0.8,0.6

## 可抽取 L1 子技能（reframe: 绘图→数据对比 produce）
**spec-driven characterization CSV 对比提取器 solve.py**：
- 输入：v0.9 + v0.94 两版本的 `merged_results.csv`（或 `aligned_<device>.csv` 系列）+ spec.json（过滤条件 + 6 metric 名 + 版本标签）
- 输出：`compare.csv` / `result.json`，每行 = (device, metric, v0.9_value, v0.94_value, delta, delta_pct)
- 6 metric: Idsat, Idoff, Vtsat, Cch, Ceff, Cgd0
- 解析逻辑：read merged_results.csv → 按 spec 过滤（W/L/temp/corner/Vdd）→ 按 device+metric 透视 → 两版本 join → 计算 delta

## check.py 11 断言计划（A1-A11, anti-hardcode B 跑出不同值）
- A1 交付含 solve.py + compare.csv/result.json
- A2 顶层 key 齐全 (devices[], metrics[], comparisons[], stats)
- A3 comparisons 行数 = device数 × metric数 (6 metric)
- A4 每行必填字段 (device, metric, v0.9, v0.94, delta, delta_pct)
- A5 6 metric 全覆盖 (Idsat/Idoff/Vtsat/Cch/Ceff/Cgd0)
- A6 v0.9 列值 vs gtA rel_tol (e.g. 1e-3)
- A7 v0.94 列值 vs gtA rel_tol
- A8 delta = v0.94 - v0.9 (符号 + 数值)
- A9 delta_pct = delta / v0.9 × 100
- A10 anti-hardcode: 重跑 solve.py on hidden B (不同 device 集 / 不同版本值), B 必须引用 B device 名, 不得泄漏 A device 名
- A11 B 同规则行为 (6 metric 全 + delta 符号正确 + 确定性重跑一致)

## 4 negatives (全 FAIL 4-distinct)
- empty → A1 (无 csv)
- print_only → A3 (0 行)
- core_deleted → A8 (delta 计算删, 全 0)
- hardcode_a → A10 (嵌 A 结果原样输出, B 仍输出 A device 名泄漏)

## 资产原料（下轮需 scp 取回）
需从 hfeg0pkn005 取：
- `G5CIP_result/.../merged_results.csv` (v0.9 + v0.94 两份) 或 `aligned_*.csv` 系列
- `G5CIP_config/cells_config_*.csv` (两版本, 含 device 清单 + W/L)
- `ntn_Vt_vs_Vdd_*.csv` (Vt 表)
- `replot_vtsat_idsat.py` (参考解析逻辑, 提取 metric 计算 formula)
**hidden B 生产**: 取不同过滤条件（e.g. width=0.42u 或不同 temp/corner）的 merged_results，或 .75 hspice 重跑不同 W 得到不同值 → B device 名/值 ≠ A → anti-hardcode 有牙

## 判分类型
judge_layers = [L0, L1] (纯 Python CSV 解析, 无 EDA 二进制无真 sim; 若用 .75 hspice 重跑 B 则 [L0,L1,L2.live])

## 状态
- 已 claim ledger (1795606362897_erb23, spice_sim)
- DEBT:1 下轮 resume: scp CSV 原料 → 建 A/B 资产 → solve.py + check.py(11 断言) + 4 neg + 自验 → 落库
- ETA: ≤30 min (原料路径已明确, 解析逻辑清晰)
