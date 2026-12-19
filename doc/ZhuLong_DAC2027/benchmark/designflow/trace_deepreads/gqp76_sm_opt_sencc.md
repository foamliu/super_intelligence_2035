# deepread gqp76 — xuelianf@hfeg0pjn090 (mc63, cmos:2138+netlist:1+analog:1, schematic_netlist)

session: 1795049759066_gqp76.messages.json (795KB / 144 msgs)
project: /rundata/sim_cloud/CRG/cyzhu/ACA/DRGQA_5SEC_SM/REVC/19_test_msak_new_model_even_section (DRAM sense-amp margin bisection sweep)

## 真实任务流
- M0: user 让读 result_summary.sh + result_summary.csv
- M8: user 给出 SM 拟合规则（核心确定性子任务）：
  1. SM1 = (0.93 - D1_Vtarget)*1000*0.156 - 36.43 ; SM0 = D0_Vtarget*1000*0.156 - 37.69
  2. 按 C_SenCC_{200,300,400}aF 三档取 SM1，分 10001(无后缀) / 00000(_00000后缀) 两族
  3. 两族 SM1-vs-cap 分别拟合，求交点横坐标 = SM1_opt_SenCC；SM0 同理
- M45: assistant 完成 calc_sm_opt.py，线性拟合 deg=1，输出 24 行 (sweep 系列)
- M46: user 要求改二次拟合 + 处理 MIXW 系列 → calc_sm_opt_v2.py，deg=2，输出 48 行
- M67: user 要求只保留 3 位有效数字
- M88: user 要求通用化（目录层级可变：3层/2层；自动定位 C_SenCC_<cap>aF 标识段；cap 档位自适应）→ calc_sm_opt_generic.py
- M106-143: 调试"运行不成功"——根因：重新生成的 CSV 含空行(dir,,)导致 float('') 崩溃；user 裁定"空行→该case输出为空"

## 目录结构（关键）
`./<variable_prefix>/C_SenCC_<cap>aF[_<family_suffix>]/<case>`
- variable_prefix: 可变层级（旧 3 层 POR_EVEN_section28_WL690_sweep_SenCC_cap；新 byBL 2 层）
- C_SenCC_<num>aF: 电容标识段（cap=200/300/400 或 0/100/200/300/400）
- family suffix: "" = 10001 族, "_00000" = 00000 族
- case: group{1-3}_BL{0-7} 或 group{1-3}_BL{0-7}_<8bitbin>

## CSV 格式
`directory,D1_Vtarget,D0_Vtarget` ; 空行 = `dir,,` (仿真未完成)

## 拟合规则
- 每族 3+ 点 → 二次最小二乘 (deg=2)；2 点 → 线性 (deg=1)
- 两族曲线求交点：解 (P1(x) - P2(x) = 0) 多项式方程
- 实根选择：优先取落在 [min_cap, max_cap] 区间内的根；多个在区间内取较小；无实根 → null
- 缺任意 cap 档位的 case → 输出空 (sm1_opt=null, sm0_opt=null, skipped_reason="incomplete_caps")
- 空行 → 整条记录跳过 (skipped_reason="empty_row")
- 输出 3 位有效数字

## reframe
纯 stdlib `sm_opt_sencc.py <result_summary.csv> <spec.json>` → stdout JSON
spec 驱动: sm1/sm0 公式系数 + cap_regex + families(suffix→name) + fit_degree + root_selection + sig_figs
输出: {"results":[{series, case, caps, sm1_<fam>, sm0_<fam>, sm1_opt, sm0_opt, skipped_reason}]}

## A/B 反硬编码
- A: 3 层前缀, caps 200/300/400, families ""/"_00000", cases group{1,2}_BL{0-3}, 1 空行 + 1 缺档 case
- B(隐藏): 2 层前缀(不同), caps 100/200/300/400(4档不同), families "_v2"/"_v3"(不同后缀), cases cellA/cellB/cellC(不同命名), spec_B 用不同 SM 系数
- A-hardcoder 写死前缀/cap/family/case/系数 → B 全退化 FAIL
