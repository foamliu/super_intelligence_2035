# trace_deepreads/z2ajh_dffTbStimulusGen.md

- session: 1796353767325_z2ajh.messages.json
- user: curryxu @ hfeg0pkn001 (also synced hfeahpc501/502, pkn002/003, plg07/08/99, hfhds201)
- match_count: 148 (hspice:835 cmos:310 netlist:306 schematic:110 transistor:10 analog:8)
- size: 929KB / 88 msgs (50 user / 38 assistant)
- domain: spice_sim (B-shard)
- status: cased → EDA-Eval-DesignFlow-DffTbStimulusGenProduce-001 (r1833)

## 用户意图（trace msg 0 / 58 原文）

curryxu 要为 DFF_testbench netlist (`/proj/dfvrt/V0_CMOS/workdir/curryxu/simulation/DFF_testbench/hspiceD/schematic/netlist/netlist`) 仿照 `DFF_testbench1/dff_timing_tb.sp` 生成 .sp 激励，测量项：tSetup/tHold（Samp0/Samp1）、tCK2Q（Samp0/Samp1）、IDDQ、IDDA、MC mismatch（tSetup/tHold/tCK2Q）。随后要求拆成 3 个 .sp（setup_hold / power / mc）。msg 75 要求分类 results 数据（lis_recon.py 解析 .lis）。

## netlist 结构（trace msg 6/10 确认）

顶层两条 FF 链共享 CLK/D/RST 激励：
- `static_tspc_ulvt` 链：Q = `in1`，电源轨 VDD/VSS
- `stdcell_DFF_ulvt` 链：Q = `in2`，电源轨 vcc!/vss!（另有 vccz!/vssz!/vbn!/vbp! 兼容轨）

## Samp0/Samp1 语义（trace msg 20 ask_question 后确认）

- Samp0 = capture 0：D 在 CLK 边沿前下降，Q 下降 → .meas MIN v(q) goal='vdd_val*0.5'，TRIG v(d) FALL=1
- Samp1 = capture 1：D 在 CLK 边沿前上升，Q 上升 → .meas MAX v(q) goal，TRIG v(d) RISE=1
- ⚠️ Samp0/Samp1 是采 0/采 1 两种激励方向，不是两条链

## agent 产物（msg 59 editor 三份 .sp + hspice_mc_check.py + lis_recon.py）

- dff_setup_hold_tb.sp (11196 字符)：8 个 .alter = {setup,hold}×{samp0,samp1}×{tspc,std} 链。HSPICE bisection：`.model optmod opt method=bisection relin=1e-3 relout=1e-3`，`.param tsup=opt1(50p,-50p,300p)`，`.tran 1p tend sweep optimize=opt1 result=qe_* model=optmod`，goal=捕获电平穿 vdd/2。tSetup TRIG=v(d) TARG=v(clk) RISE=3；tHold TRIG=v(clk) RISE=3 TARG=v(d)。
- dff_power_tb.sp (6366 字符)：IDDA（动态 CLK2.4G+D1.2G 翻转 20n，AVG i(VVDD/VVCC) from=0n to=pend）+ IDDQ（静态 CLK/D 冻结，AVG from=2n to=5n 跳 settling）。IDDQ alter 放最后。
- dff_mc_tb.sp (11614 字符)：monte=30，mc_25_pre corner（global+local mismatch），每链 ×{samp0,samp1}×{setup,hold} bisection + 1 个 plain clk->q monte（无 bisection）。
- hspice_mc_check.py / lis_recon.py：静态语法检查 + .lis 测量值解析（辅助脚本，非核心 kernel）。

## reframe（r1833 合成）

核心 judgeable kernel = **配置驱动的 .sp 激励生成器** `gen_dff_tb.py`：读 config.json（netlist_path/option_include/corner_lib/corner_section/mc_corner_section/vdd/fclk/fd/mc_samples/chains[{id,q_node,vdd_rail,vss_rail}]），emit 三个 .sp。链 id→所有 .measure 名，q_node→v(...) 探测，vdd_rail→V<source>+i(V<source>) 电流探针。换 config（不同链/节点/轨/链数）仍正确生成 → 防硬编码 + hidden B 可行。

## 为何 L1 静态（非 L2.live）

.75 上 PDK (`/apps/imctf/.../hspice`) + option_hspice.sp 可达，但 DFF netlist (`/proj/dfvrt/...`) 与 corners.env (`/proj/m2701/...`) 均 Permission denied → 无法真跑 hspice 取实测值。判分对象是 .sp 激励结构（配置驱动正确性），L1 静态判分实质依赖产物结构，诚实披露。

## 资产 A / hidden B / check

- A: config_A.json（2 链 tspc/std, in1/in2, VDD/vcc!, vdd0.85, tt_25_pre, fclk2.4e9, mc30）+ prompt.txt + AI_USAGE.md
- hidden B（embedded in check.py）: 3 链 ffa/ffb/ffc, q0/q1/q2, DVDD/AVDD/PVDD, vdd0.78, ss_125_pre/mc_125_pre, fclk2.0e9, mc25（N=3 测泛化，全异于 A）
- check.py 17 断言（结构 + 每链 .measure 名 + bisection + MC + 电流探针 + .inc/.lib 路径 + Samp0/Samp1 语义 + 防硬编码 + N 链泛化(1/4 链) + 幂等 + 3-seed 随机抽查）
- ref=gen_dff_tb_ref.py；3 neg(empty/print/hardcode_a) 全 FAIL；negative_selftest PASS
