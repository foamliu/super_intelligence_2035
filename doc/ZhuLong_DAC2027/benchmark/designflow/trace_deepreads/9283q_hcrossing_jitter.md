# 9283q — H-Crossing per-class Jitter analysis (botaoj PSIJ)

## Trace
- session: `1795777493609_9283q.messages.json` (botaoj @ hfeg0plg100, mc=169, 259 msgs / 3.2MB)
- domain: waveform (waveview:610; schematic:295; rtl:89) — D-pure
- agent: zhulong (lead), waveview-fsdb-readerV2-2 skill
- 项目: drvqa — CDL_Mos_type_DL_CDL_PTNLVIO_NTNLVIO_schematic_ALPS，PSIJ (Power Supply Induced Jitter) 蒙特卡罗分析
- 真实波形: `/proj/drvqa/V0/workdir/botaoj/simulation/.../monte_ntn_lv_FT_code_FF_psij/sim_monte_ntn_lv_FT_code_FF_psij_s1～s200.fsdb` (FineSim ALPS 仿真，200 MC 种子)，信号 v(oute)/v(outo)

## 任务流（用户真实意图演化）
1. M0-M4: 询问技能、waveview-fsdb-reader
2. M73: 对比 2 个 fsdb，v(oute) 上升/下降沿时间差（vdll/2 过零点）
3. M79: 批量 s1 vs s2-100（99 文件）边沿时间差统计
4. M85: **Jitter v1 — A 参考差分法**：理想波形 A vs 200 MC 噪声波形 B，200-500ns，v(oute)/v(outo)，每 B 与 A 比较每边沿过 50% 摆幅时间差，取 max|Δt| 为该组最大 Jitter，200 组分布统计
5. M106: 直方图+箱线图
6. M114-115: 换 lvio 数据集重做
7. M142: 打印 s31 边沿 Jitter 分布
8. M156: **Jitter v2 — H-Crossing 自参考法**：不用 A，直接测每个 B 自身 200-500ns 内全部上升/下降沿穿越自身 50% 摆幅位点；最小二乘拟合 t_k=c0+c1·k（边沿间距=半周期）得平均理想周期点；TIE_k = t_actual − t_ideal；每组 max|TIE|
9. M164: 问"上升/下降沿分别拟合结果是否不同" → 关键方法学问题
10. M165-171: **v2a 联合拟合 vs v2b 分类拟合对比**：联合拟合把 DCD 平摊进 TIE（±DCD/2 双峰）；分类拟合（rise/fall 各自独立拟合，整周期网格）把 DCD 完全剥离 → 结果差 5-30 倍
11. M172: **固化 v2b 分类拟合工作流**（JITTER_WORKFLOW.md §7），统一坐标出图
12. M183: 三方法对比存档：v1 mean 2.69-2.92ps max 7-8ps；v2a mean 1.71-2.21ps max 6-7ps；**v2b mean 0.24-0.27ps max 0.28-0.44ps**；DCD 单列 mean 2.9-3.9ps max ~14ps
13. M188: 用户质疑准确性（waveview 眼图单边沿 Jitter ~0.77ps > 0.23ps）→ 验证：分类拟合吸收线性漂移，眼图不去趋势
14. M204-243: 6 组数据（FF/SS × 温度）批量分析，后忽略 SS 做 1/2/5/6 组

## 取材（本案）
- **核心真实任务 = M156+M172 的 v2b H-Crossing 分类拟合 Jitter 分析**
- 真实算法（JITTER_WORKFLOW.md §7，固定方法 v2）：
  1. 每个 B 波形：提取 [tstart,tend] 内全部上升/下降边沿穿越自身 50% 摆幅位点
  2. 上升沿、下降沿分别最小二乘拟合 t = a + b·k（k=类内序号，间距=整周期）→ 各自"平均理想周期点"
  3. TIE_k = t_actual − 拟合线；每种子统计值 = 全部边沿 max|TIE|（DCD 被分类拟合线吸收）
  4. DCD 单列 = 下降沿拟合线相对上升沿中点的系统性偏移
  5. 分布统计 + 统一坐标作图

## Reframe（L1 纯 stdlib）
- 真实用 FSDB + waveview-fsdb-reader；本案改用导出的波形 CSV（time, v(oute), v(outo)），纯 stdlib 解析+线性插值找过零点
- `hcrossing_jitter.py <waveform.csv> --tstart <ns> --tend <ns> -o <report.json>`
- A 可见 = fixture_A.csv（seed=101, T=421ps, VDD=1.2V, DCD=2ps, PJ 0.3ps@f1, RJ 0.10ps, ~710 边沿/信号）
- 隐藏 B = fixture_B.csv（seed=202, T=380ps, VDD=1.0V, DCD=5ps, PJ 0.5ps@f2, RJ 0.15ps, ~790 边沿/信号 — 周期/摆幅/边沿数/抖动参数全不相交）
- gen.py 在 .75 上生成 A/B（合成方波 + 有限上升沿 + 注入 DCD/PJ/RJ/漂移），truth_B.json 记录 B 真值

## check.py（≥14 独立断言，独立 oracle 重解析 B）
1. report.json 合法 JSON + exit 0
2. oute 段含 rise_edges/fall_edges 计数匹配 oracle
3. outo 段含 rise_edges/fall_edges 计数匹配 oracle
4. oute period_rise（拟合斜率）匹配 oracle
5. outo period_rise 匹配 oracle
6. oute period_fall 匹配 oracle（rise/fall 周期一致同源时钟）
7. oute max_tie_rise 匹配 oracle 独立重算
8. oute max_tie_fall 匹配 oracle
9. oute max_tie_all（全边沿 max|TIE|）匹配 oracle
10. outo max_tie_all 匹配 oracle
11. oute dcd 匹配 oracle
12. outo dcd 匹配 oracle
13. TIE 数组长度 == 边沿数（rise+fall）
14. 全部 |TIE| <= max_tie_all（一致性）
15. 缺输入文件非零退出（错误处理）
