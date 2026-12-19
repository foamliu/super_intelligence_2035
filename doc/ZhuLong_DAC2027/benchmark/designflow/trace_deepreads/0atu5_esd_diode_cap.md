# Deepread: 1796020459189_0atu5 — ESD Diode Junction Cap Analytical Calc + Sim Cross-check

- **trace**: `1796020459189_0atu5` (paipeng @ hfeg0plg106, mc=541, spice_sim / hspice:1122)
- **case**: `EDA-Eval-DesignFlow-EsdDiodeCapCalcProduce-001` (shard B, L0+L1)
- **status**: case (r1779)

## User arc (523 msgs)

paipeng 在 ESD IO 保护单元 (IO_TdqEsd) 仿真流程中工作。主线：
1. 跑 HSPICE 测 IO pad 看进 ESD 电路的电容负载
2. U#522：解析 diode SPICE model 参数 → 计算工作点结电容 Cj → 与仿真对比

选取 **U#522** 子任务做 case（解析+计算内核，便携可离线化）。

## Trace 关键事实

三个 diode subckt（level-1 SPICE diode）：
- `d_pnw_ckt` (P+/NW, IO→VD, 12 颗, area=1.78e-12 pj=8.66569e-6)
- `d_npw_ckt` (N+/PW, VS→IO, 12 颗, 同几何)
- `d_pwdnw_ckt` (P+/DNW, VS→VD, 1 颗, area=7.5625e-15 pj=2.75e-3, **不连 IO**)

DC 工作点 (config A): VD=1.1V, VS=0V, IO=0V
- d_pnw: vd = IO-VD = -1.1V (反偏)
- d_npw: vd = VS-IO = 0V (零偏)
- d_pwdnw: vd = VS-VD = -1.1V (反偏, 不计 C_IO)

.model 卡参数 (config A):
- dpnw: cj=1.05e-3 cjp=1.0e-10 mj=0.5 mjp=0.33 vj=0.65 fc=0.5
- dnpw: cj=2.02e-3 cjp=1.0e-10 mj=0.5 mjp=0.33 vj=0.70
- dpwdnw: cj=0.5e-3 cjp=0.5e-10 mj=0.5 mjp=0.33 vj=0.80

## Reframe (诚实披露)

真实生产 23MB foundry incFile 不可移植；但本任务全部输入（model 卡 / netlist / 仿真结果）作为文本附件提供，无需 EDA binary。SUT 写纯 Python 标准库解析+计算工具。sim_results 作为输入（非 SUT 自跑 HSPICE）。

## 真实 HSPICE 验证 (.75 eda_flow session)

config A (cfgA.sp, per-diode testbench, IO=0):
- d_pnw: cap=2.4717f, d_npw: cap=4.4622f, d_pwdnw: cap=137.4567f

config B (cfgB2.sp, **真实电路偏置 IO=0.3V**, 几何 area=2.20e-12 pj=9.50e-6):
- d_pnw: vd=-0.9, cap=3.4238f
- d_npw: vd=-0.3, cap=4.6600f
- d_pwdnw: vd=-1.2, cap=119.9601f

**关键发现**：标准耗尽公式 `Cj=(cj*area)*(1-vd/vj)^(-mj)+(cjp*pj)*(1-vd/vj)^(-mjp)` 与 HSPICE 报告的 cap 在反偏下有 30-40% 差异（HSPICE 的 periphery 电压依赖与教科书公式不同；零偏精确匹配）。这正是用户「与仿真对比」的意义 —— 工具忠实报告解析值与 sim 值及 delta，check 验证两者各自正确（非要求一致）。

## Case 设计

- **config A (visible, assets)**: 上述 A 参数/几何/偏置 + sim_results_A.lis
- **config B (hidden, reference/hidden/)**: 不同几何 (area=2.20e-12 pj=9.50e-6) + 不同参数 (dpnw cj=1.20e-3 vj=0.60 mj=0.45; dnpw cj=1.80e-3 vj=0.75 mj=0.50; dpwdnw cj=0.6e-3 vj=0.85) + 不同偏置 (IO=0.3V) + sim_results_B.lis
- **gold**: `esd_cap_calc_ref.py` (parse models/netlist/sim → 耗尽公式 → JSON per-diode + C_IO + cross_check)
- **check.py**: 16 断言（独立重算耗尽公式对比 + 结构 + 反硬编码 + round-trip A + 3-seed 排列）
- **4 negatives**: empty_shell / print_sim_only / core_deleted / hardcode_a — 全 FAIL

## 自验

- check.py on gold → PASS
- negative_selftest 4/4 FAIL
- build_jsonl 2948 通过 (B=735)
- SKIP_RUN=1 workdir 无泄漏 (4 attachments, 无 check.py/reference/hidden)
- eda_flow session 已 close
