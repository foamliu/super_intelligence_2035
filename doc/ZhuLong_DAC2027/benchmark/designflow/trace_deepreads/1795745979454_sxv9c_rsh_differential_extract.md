# sxv9c 深读 — RSH 双长度差分提取 + corner/temp 百分比分析

- **trace**: `1795745979454_sxv9c.messages.json`（lvyy @ hfeg0plg99, mc=44, spice/char dominant: hspice:143;pdk:117;netlist:108）
- **size**: 1.5MB / 211 msgs（opencode lead agent format, data['messages'] list）
- **域名归属**: B（characterization · 电阻方块电阻表征 · HSPICE/FineSim 仿真 + .md0 解析 + 百分比表 + 图表）
- **eda_flow**: open_session 秒级 + ssh hfeg0plg99 cat trace RC=0（1.5MB）+ close_session cleaned

## 真实任务（8 条 user_input）

工作目录 `/proj/m2701/V0_DDR4/workdir/lvyy/simulation/LP6/model_sim/res/manyRes`，内含 8 种电阻（rhrp/rndif/rnmg/rnwaa/rnwsti/rpdif/rpdifsab/rpmg）的单长度仿真网表 + .md0 结果。

1. **[U0]** "这里跑了一些电阻，现在要跑这些电阻的方块电阻，怎么跑" — 用户要测方块电阻 RSH。
2. **[U49]** "我需要跑 rhrp/rndif/rnmg/rnwaa/rnwsti/rpdif/rpdifsab/rpmg 这些电阻的方块电阻，给出它随着温度和 Corner 变化的百分比数值，温度跑 -40/45/130 度，corner 只要跑 tt/ss/ff 即可。给出图表和数据两种形式。" — 精确规格：3 temp × 3 corner + 百分比 + 图表+数据。
3. **[U95]** "仿照这个做一个不同电阻下 corner 的变化" — 加 fig5 corner overview 图。
4. **[U107/U109/U115]** "把 mos 电容和 mom 电容随温度和 corner 的变化也做一个图" — 扩展到电容（后续子任务）。
5. **[U121]** "要一个在 0.875bias 条件下的四个电容随温度变化的汇总图"。

## 关键技术点（造题映射点）

### A. 模型结构诊断（差分法的根因）
agent 读 model.sp → v0p5_0d13/hlmc_cl022ul_spice_v0p5_0d13_for_vodka_shrink0d855.lib 的 *_res 段，发现 8 种电阻分两类：
- **纯体电阻**（rndif/rnmg/rpdif/rpmg）：`R = rsh·leff/weff`（6 段串联），无端头电阻
- **带端头电阻**（rhrp/rnwaa/rnwsti/rpdifsab）：`R = rsh·leff/weff + 2·rinter/(w·scale_r−2·dwinter)`，端头电阻**不随 L 缩放**

enc 文件加密，`rinter/dwl/dww` 数值拿不到 → 单长度 `R·W/L` 会把端头算进 rsh → 必须**双长度差分**。

### B. 双长度差分公式
同一 W=100n，跑 L1=15.39u 和 L2=30.78u：
`RSH = (R_L2 − R_L1) · W / (L2 − L1)`
端头电阻和 leff 偏移全部消掉，8 种电阻用同一套公式。

### C. 网表结构
每个电阻 `x1 vdd2d! vss! <res> l=L w=W multi=1`，DC 温度扫描 `.dc sweep temp -40 130 85`（3 点），5 corner（FF/TT/SS/SF/FS）via `.alter`，`meas R=|V/I|`。v2 精简为 3 corner（FF/TT/SS）。

### D. .md0 解析规则（measform=1）
row for alter#k holds resistance values + [temper, alter#]；alter# → corner 映射；每个 alter 段内 temper 按 .dc sweep 顺序排列。

### E. 后处理
- raw RSH 表（resistor × corner × temp）
- corner 变化百分比（相对同温度 TT）
- 温度变化百分比（相对 45°C 同 corner）
- 图表（fig1 RSH vs T, fig4 overview TT normalized, fig5 corner overview）
- 交叉校验：RSH == (R2−R1)·W/ΔL 重算误差 ~7e-5（md0 打印精度）

### F. 实跑细节
finesim 直接调用（/apps/synopsys/SRB/finesim/V-2023.12-1），沙盒 LD_PRELOAD 注入旧 libstdc++ 导致启动失败 → 清环境重跑；8 个仿真每个 ~18s；断点续跑。

## 抽取的可便携子技能

**RSH 双长度差分提取器 rsh_extractor.py**：
1. 解析 params.json（W, L1, L2, resistors+type, corners, temps, baselines, alter_to_corner）
2. 解析每个电阻的 .md0（跳 * 注释；data row = r_l1, r_l2, temper, alter#）
3. RSH = (R_L2 − R_L1) · W / ((L2−L1)·1000) per resistor×corner×temp
4. corner_pct = (RSH_c − RSH_TT)/RSH_TT × 100（同温度基准）
5. temp_pct = (RSH_t − RSH_baseline)/RSH_baseline × 100（同 corner 基准）
6. R_end = R_L1 − RSH·L1·1000/W；分类 end_resistance(mean>1Ω) vs pure_body(≈0)
7. summary: min/max/mean RSH + rsh_at_baseline
8. JSON 输出

## reframe 说明

原 trace 用真实 PDK model 文件（.lib enc 加密）跑 finesim，不可便携。抽取**spec-driven**子技能：.md0 解析 + RSH 差分提取 + 百分比分析器。A/B 为结构忠于真实 trace 的自包含 .md0 样本（A=8 电阻 W=100n L1=15.39/L2=30.78 temp -40/45/130；hidden B=6 电阻 W=120n L1=20/L2=40 temp -20/25/110，族名/参数/值全不同→硬编码 A 在 B 必 FAIL）。reframe: char analysis+generate → produce(spec-driven RSH 差分提取器)，同 r1505/r1514/r1515 spec-driven 模式。
