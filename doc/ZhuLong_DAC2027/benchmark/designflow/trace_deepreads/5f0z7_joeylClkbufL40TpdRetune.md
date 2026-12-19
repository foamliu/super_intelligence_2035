# 5f0z7 deepread — joeyl clock_buffer L30→40 tpd-retune

- trace: 1796280012735_5f0z7.messages.json (joeyl@hfeg0plg70, mc249, 588 msgs, 1.27MB)
- kw: netlist:423 hspice:160 pdk:144 synopsys:102
- tool: read_files×17 / run_approved_command×141 (FineSim) / editor×128

## user 真实意图 (msg0)
`/rundata/m2701/V0_DDR4/simdir/finesim/workdir/joeyl/testbench_dqs/m2701/ex_clockbuffer/1_tran.sp`
"网表除了XM0和XPM3之外，length都是30n，请修改netlist令这些length=40n的同时，拥有和bench测量中相同的tpd，并给出对应的power，以及晶体管面积变化"

## 原始网表 (clock_buffer_netlist_delvto-0.05, /home/joeyl/ulvt_delvto/work/)
6 个目标管 (l=30e-9):
- XPM4 vout2 IN net29 vdiv! pulvt_ckt w=6e-6 l=30e-9 ... _delvto=+0.05
- XPM8 OUT vout3 vdiv! vdiv! pulvt_ckt w=6e-6 l=30e-9 ... _delvto=+0.05
- XPM6 vout3 vout2 net27 vdiv! pulvt_ckt w=6e-6 l=30e-9 ... _delvto=+0.05
- XNM8 vout3 vout2 vss! vss! nulvt_ckt w=3.2e-6 l=30e-9 ... _delvto=-0.05
- XNM9 OUT vout3 vss! vss! nulvt_ckt w=3.2e-6 l=30e-9 ... _delvto=-0.05
- XNM7 vout2 IN vss! vss! nulvt_ckt w=3.2e-6 l=30e-9 ... _delvto=-0.05
2 个不动管 (l=100e-9): XPM3 / XM0 (pulvt w=48e-6 l=100e-9 _delvto=+0.05)
4 cap: C0 OUT vss! 17e-15 / C3 vout3 5e-15 / C2 vout2 5e-15 / C1 IN 5e-15
4 subckt: switch_close(R0 0.001) / switch_open(空) ×2 (TECHLIB + intDEV)

## agent 核心推理 (msg577/587)
1. 只改 L 不改 W (L40_k1): tpd 23.882→25.443ps (+6.5%)，最小尺寸器件驱动更强 → 必须缩 W 补回
2. W 不能加 (模型 bin 上限 wmax=2.59065µm，原器件已在上限，加 >0.6% 报 binning error) → 只能缩 W
3. nf 不能改 (翻倍跳 bin, tpd 突变 >10%)
4. k 扫描 (FineSim TT/45℃): k=1.0→+6.54% / 0.85→+1.35% / 0.78→+0.10% / **0.775→+0.01%**✅ / 0.77→-0.13% / 0.70→-0.45%
5. 解 k=0.775: 6u→4.65u, 3.2u→2.48u
6. 物理: L 退出最小尺寸→短沟道效应消失, Vth |−0.384|→|−0.408| 更大, gm/Id +16.7%, Cgg 仅-5%, 驱动-30% vs 自载-5% → tpd 持平; 漏电 0.955µA→0.111µA (−9x)

## 交付 (msg577, ex_clockbuffer/l40_retune/)
- clock_buffer_l40n_equal_tpd (新网表 .inc 替换 clkbufer)
- 2_tran_l40n_equal_tpd.sp (bench, .MEAS 与 1_tran.sp 一致)
- verify_final/ (FineSim 输出证据)
- README_l40_retune.md (推导+复现)
- gen_netlist.py / compile_subckt.py / sweep_driver.py / area_report.py

## 实测结果 (FineSim TT 45℃)
| 测量 | L=30n bench | L=40n 新 | 变化 |
| tpd | 2.3882e-11 s | 2.3885e-11 s | +0.01% |
| power1 i(xnm7.main) | 1.7398e-04 A | 1.1804e-04 A | −32.2% |
| power2 i(xnm8.main) | 1.5106e-04 A | 1.0409e-04 A | −31.1% |
| power3 i(xnm9.main) | 1.8311e-04 A | 1.4668e-04 A | −19.9% |
| 三路和 | 5.0815e-04 A | 3.6881e-04 A | −27.4% |

## 面积 (从网表几何可算, 无需 sim)
| 指标 | L=30n | L=40n | 变化 |
| 栅面积 Σ(W·L) | 0.8280 µm² | 0.8556 µm² | +3.33% |
| 源漏扩散 Σ(ad+as) | 3.4500 µm² | 1.0695 µm² | −69.0% |
| 有源+栅总 | 4.278 µm² | 1.925 µm² | −55.0% |

## reframe (L1 离线, 仿 gas3x 先例: 诚实披露 sim 证据)
produce gen_netlist.py (参数化 k, 从 config 读) + 调后网表 (k=0.775) + report (含 tpd/power 从 sim_evidence, area 从几何算).
check 验网表操作工程: 6 目标 L=40n W=k×orig, XPM3/XM0 L=100n 不变, _delvto 保留, 非目标参数逐字不变, area 几何计算正确, report 含实测数, anti-hardcode (hidden B 不同 W/k).
与 an7sx(LretuneWidthScale, 几何 L_ratio 缩放) 区分: 本 case k=0.775 是 sim 实测最优点, 非 L 几何比 (40/30=1.333); 与 gas3x(delvto 符号 patch) 区分: 本 case 改 L+W, 不改 delvto.
