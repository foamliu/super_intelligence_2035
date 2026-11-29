# Deepread: 1795950945388_jl461 — ericwang@hfeg0plg53 — HSPICE .alter condition planner

**Session**: 1795950945388_jl461 (ericwang@hfeg0plg53, mc69, spice_sim, hspice:247;pdk:174;lvs:34;cmos:30;transistor:18)
**Trace**: 182 msgs / 1.1MB (scp'd from hfeg0plg53 nested subdir `1795950945388_jl461/1795950945388_jl461.messages.json`)
**Claimed**: r1520 (NEW-user, FRESH global untouched)

## 用户意图流

1. **读 Cap_Related 目录** (`/home/ericwang/Desktop/Zhulong/Cap_Related/`): 5 个 HSPICE 网表 (cgs/Cgd/Cgg/Cgd/Cgc.sp) 研究 MOSFET 寄生电容 (Cgs/Cgd/Cgg 通过源/漏极电流 abs(ii(vs0))/abs(ii(vd0)) 计算)。
2. **检查两个模型的晶体管+尺寸上下限**: G5_CIP_Model_L6_v0d9_Rev04.sp (长存 G5 DRAM, shrink=0.256) + HL22 22HK_V0P12_0D10_for_vodka shrink0d855.lib (shrink=0.855)。用户纠正: 忽略 shrink factor 看 drawing size; HL22 corner 段名是 top_tt/top_ss/top_ff (不是 tt/ss/ff); G5CIP Lmin=0.0405 real, HL22 Lmin=0.0256 real。
3. **读参考文件** (`/home/ericwang/Desktop/Zhulong_1128_MOS/Ref/G5_CIP.sp` + `GL22_V0d12.sp`): 理解 .alter 块设定模式 (.option scale=1/nomod/GMIN=1e-18 + .lib 引用 corner + .temp + .param vcc + .param dev/devtp/w/l + .dc/.measure + .alter 块只改变化量)。
4. **制定仿真清单 + 生成 deck**:
   - **PartA Trend**: G5CIP 11 器件 (ntn_m/ntn/ntn_lv/ntn_lvio/ntn_lvl/ntn_zvt/ptn/ptn_lv/ptn_lvio/ptn_lvl/ptn_lviol) + HL22 10 器件 (5VT×N/P: UHVT/HVT/RVT/LVT/ULVT), 每条 Length Trend (11点) + Width Trend (7点) @TT 98C, 标准点列表 (41,49,80,100,150,200,300,500,855,1000,2000)/0.256 for G5 L; (210,250,300,500,1000,1536,2000)/0.256 for G5 W; HL22 (0.0256,0.03,0.04,0.05,0.08,0.1,0.2,0.5,0.855)/0.855 L; (0.0855,0.1,0.2,0.3,0.5,0.8,1)/0.855 W。
   - **PartB Single**: 同器件单点 (Lmin/Wmin), 3 PVT corner (SS -40C/FF 130C/TT 98C), Vdd trend (thick 1.6/2.5/2.8, thin 0.8/0.9/1.0)。
   - 共 4 deck (G5_PartA 286 alter + G5_PartB 165 + HL22_PartA 400 + HL22_PartB 120 = 971 conditions)。
5. **make_summary.py**: 解析每 deck 的 .alter 块 → 提取 (device/devtp/corner/temp/vcc/w_draw/l_draw) + 计算 w_phy/l_phy=drawing×shrink → CSV (all_conditions.csv) + SUMMARY.md。agent 反复修 regex/状态跟踪 bug (只在 .end 记录丢失中间块 → 改为每 .alter 记录; double-backslash escape 修复)。

## 抽取的可便携子技能

**HSPICE .alter condition 提取器 solve.py**: 解析 deck 的 .alter 块(状态跟踪: corner 从 .lib / temp 从 .temp / vcc 从 .param vcc= / dev/devtp/w/l 从 .param, 跨 .alter 持久) → 每块一条 condition {index/dev/devtp/corner/temp/vcc/w_draw/l_draw/w_phy/l_phy} + summary {total/devices/corners/temps/vccs} → JSON。w_phy=w_draw×shrink, l_phy=l_draw×shrink。

## 合成

**EDA-Eval-DesignFlow-SpiceAlterConditionExtractorProduce-001** (cases/B 第641 json):
- A=忠于真实 trace 的 G5_CIP PartA Trend deck (shrink=0.256, 2器件 ntn_m/ptn, Length 3点+Width 2点 trend, corner tt/temp 98/vcc 1.2, 10 conditions)
- hidden B=结构不同的 HL22 V0d12 PartB Single deck (shrink=0.855, 10器件 5VT×N/P, 3 corner top_tt/top_ss/top_ff × 2 vcc 1.6/2.5, 60 conditions)
- check 12 断言 (A1-A12: 顶层键/shrink/total 60/devices 10按序/corners/temps集/vccs集/devtp全正确/w_phy l_phy×0.855/10字段全/corner-temp对应/index 0..59连续)
- 4 neg (empty/print_only/core_deleted[只记最后块]/hardcode_a) 全 FAIL, trio distinct {no-stdout/A2-shrink/A3-count}
- judge_layers=[L0,L1] (静态文本解析, 无需真 EDA 工具)
