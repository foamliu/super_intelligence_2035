# Trace Deepread — 1795744520043_isu4j (HSPICE noise/id trend deck)

- **session**: `1795744520043_isu4j.messages.json`
- **user / host**: vincentz @ hfeg0plg58
- **match_count**: 187 (spice_sim, hspice + virtuoso)
- **shard**: B (spice_sim / characterization)
- **case id**: `EDA-Eval-DesignFlow-HspiceNoiseIdTrendDeckGeneratorProduce-001`
- **reframe**: flow-driving（交互式 4 平台 deck 生成对话）→ produce（spec-driven manifest 生成器）

## 真实任务

用户 vincentz 要为 4 个 MOSFET 平台（G5_CIP / V2B / GL22_0p12 / GL22_0p5）批量生成噪声与 Id 趋势 `.sp` deck。每个平台覆盖 7 个 sweep 维度（w / l / temp / vdd / vgs / vt / corner）× 2 类测量（noise + id）= 14 deck，全平台 56 deck。

## agent 踩到并修正的 HSPICE 正确性陷阱（case 的"牙"）

1. **poi 点数缺失** — 噪声 sweep 行 `.ac lin 111 9e9 2e10` 后跟 `sweep <var> poi <count> <points>`，poi 后必须写出点数，否则 HSPICE 报 `incorrect number of points` 直接 abort。
2. **shrank 未定义** — 所有器件 `w='w0/shrank'`，shrank 必须以 `.param` 定义，否则网表引用悬空。
3. **.op 不能 .print** — Id 测量不能用 `.op`，必须用单点 `.dc vvgg vgg0 vgg0 1` + `.print dc i(vvcc)`。
4. **PMOS 符号翻转** — PMOS 偏置必须用 `mos_type=-1` 做符号翻转（`vgs/vds = vdd*mos_type`），否则偏置反号。
5. **Id 须逐器件逐点扫** — Id deck 必须对每个器件扫每个点（4 器件 × poi_count 段），不能只扫 4 段。
6. **temp_base 取首点** — Id temp deck 的 temp_base 必须取温度点序列首点（-40），否则出现跳过/重复段。
7. **vt 关键字平台相关** — G5_CIP/V2B 用 `delvtrand_<device>`，GL22 用 `delvto=`。
8. **corner section 平台相关** — G5_CIP/V2B 用 `ss/tt/ff`，GL22 用 `top_ss/top_tt/top_ff`。
9. **G5 ptn_lvio 独立 L 趋势** — G5_CIP 的 ptn_lvio 器件 baseline L=45n，独立 L 趋势 45..101n；其余器件 baseline 41n。

## 全局参数

- freq sweep: `.ac lin 111 9e9 2e10`（9–20 GHz，100 MHz 步进，111 点，所有 deck 共用）
- vtshift 点: `-0.15,-0.10,-0.05,0,0.05,0.10,0.15`（7 点，所有平台）
- temp 点: `-40,0,25,50,98,110,130`

## reframe 设计

- **A**（公开输入）= 真实 trace 的 4 平台 56 deck 规格（spec_A.json）。
- **B**（隐藏输入）= 结构不同的 3 平台 42 deck 规格（spec_B.json）：T8_CIP（shrank 0.512, corners ss/tt/ff, vtkw delvtrand, ptn_svio L override）/ HK22_0p15（shrank 0.78, corners fast/typ/slow, vtkw delvto）/ HK22_0p7（同 0p15 结构）。
- 硬编码 A 在 B 必 FAIL：deck 数 56≠42、平台名/corner section/vtkw/扫描点/l_override 均不同。

## check.py 12 条独立断言

(a) rc=0 + manifest.json 合法含 decks 列表； (b) 反仅 print stub； (c) deck 数 == platforms×dims×types == 42 + 每 deck shrank_defined=True 且值匹配； (d) noise/id meas 标志 + id 不得用 .op； (e) poi_count == len(points) + sweep_line 含 poi 与点； (f) bias_uses_mos_type + PMOS mos_type=-1； (g) id total_segments == device_count×poi_count（corner 维度 ×corners）； (h) vt_keyword_form 平台相关； (i) corner_sections 平台相关； (j) id temp deck temp_base == 首点 -40； (k) l_override 与 spec device_l_override 匹配； (l) summary 完整性（freq_npts/vtshift_points/total_decks/覆盖集合）。

## 负样本（4 个，全 FAIL）

- `solve_empty` → (a)
- `solve_print_only` → (a)
- `solve_core_deleted` → (c)/(d)/(e)/(f)/(g)
- `solve_hardcode_a` → (c) [56≠42]

NEG_RC=0，reference PASS。

## 备注

- judge_layers = [L0, L1]（纯静态 Python，无 EDA 实跑）。
- check.py 以 `python3 solve.py <spec_B.json> <manifest.json>` 调用候选脚本，需 spec 路径绝对化（已修：`b_dir = os.path.abspath(...)`），因 subprocess cwd=tmp。
