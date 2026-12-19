# 深读笔记 — 1795744513468_3wuna (vincentz @ hfeg0plg58, mc187, spice_sim)

## trace 概览
- 195 msgs / 1.3MB, 嵌套子目录 `1795744513468_3wuna/1795744513468_3wuna.messages.json`
- 用户 vincentz 在 `/rundata/train/V0_NCG_HF_Virtuoso/simdir/hspice/vincentz/H-spice/noise_part/` 做 MOSFET 噪声/id 趋势仿真
- 已有 `noise_Sid_f`(闪烁噪声) 和 `id`(漏电流) 两套模板, 按 4 个工艺变体(platform)划分

## 用户意图演进
1. 读 `noise_Sid_f` 和 `id` 两个 folder 的 `.sp` 模板
2. 生成新 `.sp` 模板: 扩尺寸角(MinW_minL/MaxW_MinL 等)
3. **核心需求**: 4 个 platform 都要跑 W/L/Temp/Vdd/Vgs/Vt(shift) trend, 指标范围 platform 特定
4. Vt-shift 参数: `delvtrand_<device>=vtshift` (G5/V2B), `delvto=vtshift` (GL22)
5. Vt 扫描: -0.15~+0.15V 步长 0.05 (7 点)
6. 频率扫描: 9e9~2e10 线性, 步长 1e8 (111 点) → `.ac lin 111 9e9 2e10`
7. 新增第 7 维 corner: G5/V2B 用 ss/tt/ff, GL22 用 top_ss/top_tt/top_ff
8. 独立趋势: 每平台 6+1=7 个模板, 只扫该维 7 点, 其余 5 个参数固定
9. **混合基线**: min W/L、Temp=25、Vdd=Vgs=平台标称、Vt=0
10. GL22 两个 platform 的 real min width w0 = 85.5nm
11. G5_CIP ptn_lvio Lmin=45nm Lmax=101nm (与其它器件 41n 不同)
12. 还要 id 脚本, split 与 noise 相同, id 用单点 `.op`+`.print 漏电流 Id`
13. runsim 脚本: 用 `bsub -q fqueue3 primesim -i xx.sp -o ./result/.../SM -np 6; sleep 1.5s`
14. 提取结果: onoise(随频率) + id(每维单值)

## 4 platform 配置
| platform | shrank | lib | devices(4 alter) | Vdd_nom | minW0 | minL0 | Vt kw | corner |
|---|---|---|---|---|---|---|---|---|
| G5_CIP | 0.256 | G5_CIP_Model_D5_v0d9_rev01/model.sp | ntn_lv/ntn_lvio/ptn_lv/ptn_lvio | 1.1 | 210n | 41n | delvtrand_<dev> | ss/tt/ff |
| V2B (表写 V1) | 1.0 | V2B_HK_Model_D5_v0d1_Rev02.sp | 同上 | 1.1 | 150n | 36n | delvtrand_<dev> | ss/tt/ff |
| GL22_0p12 | 0.855 | HL22_22HK_V0p12_model.sp | nlvt_ckt/nulvt_ckt/plvt_ckt/pulvt_ckt | 0.8 | 85.5n | 25.65n | delvto= | top_ss/top_tt/top_ff |
| GL22_0p5 | 0.855 | HL22_22HK_V0p5_model.sp | 同上 | 0.8 | 85.5n | 25.65n | delvto= | top_ss/top_tt/top_ff |

## agent 踩的 5 个 bug (顺序)
1. **sweep poi 漏点数**: `.ac ... sweep w0 poi 210n 300n...` 缺点数 → hspice 报 `incorrect number of points`。修: `poi 7 210n 300n ...`
2. **shrank 未定义**: 器件 `w='w0/shrank'` 引用未定义 shrank。修: header 加 `.param shrank=<平台值>`
3. **PMOS 偏置符号**: id 模板 `vcc0/vgg0` 没乘 `mos_type`, PMOS(mos_type=-1) 偏到截止。修: `vcc0=<vdd>*mos_type vgg0=<vgs>*mos_type`
4. **.op 取不到 .print**: id 用 `.op`→改单点 `.dc vvgg vgg0 vgg0 1` + `.print dc i(vvcc)`
5. **G5 ptn_lvio L override**: L 趋势里 ptn_lvio 的 L 范围 45n~101n, 不能套用默认 41n~100n

## 抽取的可便携子技能
**spec-driven HSPICE noise/id trend deck manifest 生成器**: 读 spec.json(platform 配置 + 扫描点表 + 频率 + 基线 + 维度/kind 列表) → 生成 platforms×kinds×dims 份 deck 的 manifest JSON, 每 deck 含结构化字段 + 完整 `.sp` 文本, 严格规避上述 5 个坑。

## case 设计
- task_id: EDA-Eval-DesignFlow-NoiseIdTrendDeckGen-001
- A=忠于真实 trace 的 4 platform(G5_CIP/V2B/GL22_0p12/GL22_0p5), 真实 shrank/devices/W/L/Vdd/corner/vt_kw + G5 ptn_lvio L override
- hidden B=结构不同的 4 platform(Alpha_CIP/Beta_HK/Gamma_22/Delta_22), 不同 shrank/devices/nch/pch 命名/W/L/Vdd/corner + Alpha pch_io L override, 不同 freq(8e9~2e10) + 不同 temp/vdd/vgs/vt 扫描点
- judge_layers=[L0,L1](静态 manifest 结构校验 + sp_content 文本规则, 无需真 EDA 仿真器)
- 12 条独立断言(A1-A12): count/keys, shrank, freq_line, sweep_var+poi_count, alters(devices+mos_type), analysis/print_line, bias mos_type, vt_params, corner sections+nominal, l_override, baseline, sp_content 文本(.param shrank/sweep poi/.dc 无 .ac)
- 4 neg(empty/print_only/core_deleted/hardcode_a) 全 FAIL 4-distinct first-fails{no-stdout/stdout-not-JSON/A1-count/A1-key-mismatch}
