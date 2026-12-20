# deepread: hscd7 (weiyue@hfeg0plg79, mc694, spice_sim)

session 1796722365282_hscd7.messages.json (active 9 msgs) + 1796722365282_hscd7.messages.archive.json (3 JSON-line archive, 1477 msgs total: 809 user / 668 assistant). 5MB archive is the real history.

## 用户意图 (arc)
weiyue (器件表征工程师) 构建 + 发布团队共享的 Hspice 器件表征仿真 skill (`hspice-sim-lp-tech`)。核心能力 = 配置驱动的一键流水线：给定 cells_config CSV (name,polarity,thick,model,corner,ith,vbn,temp_list,vgs_list,vdd_list,w_list,l_list,core)，自动生成 AC + DC netlist，bsub hspice 跑仿真，解析输出，合并成 merged_results/aligned CSV。

## 两类仿真
- **AC** (测电容 Cg/Cd/Cb): `ncggfix_param.sp` 模板 → Hspice `.ac poi 1 100000` (单频 100kHz) + `.print ac vgx_dut_=par('vgs') cgx_dut_='abs(ii(vg0))/0.01/100000/2/3.14159265358' cdx_dut_=... cbx_dut_=...` → 输出 `.lis`。电容 = |I(ac源)| / (vac·freq·2π)。每个 (device,vg,temp,w,l) 一个 .lis。
- **DC** (测电流/阈值): `nPeri_param.sp` → `.ms0.csv`。

## 关键产物
- `AC_extracted_caps.csv` 列: `corner, device, w, l, temp, vg, freq, Cg, Cd, Cb` (msg 24/779)
- `compute_toxi.py` (msg 37): TOXI = eps0(8.854e-12) · 3.9 · (W·L in m²) / Cg → TOXI_m, TOXI_nm。对 ntk/ptk AC 数据加 TOXI 列。
- `cells_config_G4B_CIP_Model_PF_v0d5_Rev02.csv` (msg 168): `name,polarity,thick,model,corner,ith,vbn,temp_list,vgs_list,vdd_list,w_list,l_list,core` / `ntn,n,thin,/apps/imctf/models/G4B/.../model.sp,tt,80n,0,25,1.1|0|-1.1,1.1,2u,2u,0`
- msg 22: "AC增加一列 TOXI=8.854e-12·3.9·W·L/Cg，需要 -3,0,3V 对应的 AC 值"

## AC netlist 模板 (ncggfix_param.sp, msg 24 read_files)
```
.option probe=1 accurate runlvl=5
.option measdgt=6 numdgt=6 INGOLD=2 WARNLIMIT=1000
.global vss gnd
.param t={TEMP}  .temp {TEMP}
.param vds=0.0  vbs={VBS}  vgs={VGS}
xm0 d0 g0 s0 b0 {DEVICE} w={W} l={L} nf=1
vg g s dc=vgs ; vd d s dc=vds ; vb b s dc=vbs
vd0 d d0 dc=0 ; vg0 g g0 dc=0 ac=0.01 ; vs0 s s0 dc=0 ; vb0 b b0 dc=0
.ac poi 1 100000
.print ac
+vgx_dut_=par('vgs') cgx_dut_='abs(ii(vg0))/0.01/100000/2/3.14159265358' cdx_dut_='abs(ii(vd0))/0.01/100000/2/3.14159265358' cbx_dut_='abs(ii(vb0))/0.01/100000/2/3.14159265358'
.end
```
vac=0.01, freq=100000 → C = |ii(vsource)| / (0.01·1e5·2π) = |ii|/6283.185

## .lis 输出格式 (Hspice AC, INGOLD=2 numdgt=6)
`.print ac` 产一个 `*ac analysis` 数据块，列 header `freq vgx_dut_ cgx_dut_ cdx_dut_ cbx_dut_`，单行数据 (单频点)。

## reframe (portable, honest 离线化)
**任务**: 给定一组 Hspice AC `.lis` 文件 (每个对一个 Vgs bias)，写 `ac_toxi_extract.py`：
1. 解析每个 .lis 的 `*ac analysis` 块 → 提取 vg, Cg(cgx_dut_), Cd(cdx_dut_), Cb(cbx_dut_) @ freq
2. 从文件名 `<corner>_<device>_t<temp>_w<W>u_l<L>u_vg<VGS>.lis` 解析 corner/device/temp/W/L/VGS
3. 计算 TOXI = eps0·3.9·W·L(m²)/Cg → TOXI_m, TOXI_nm
4. 输出 AC_toxi_summary.csv (device,w,l,corner,temp,vg,freq,Cg,Cd,Cb,TOXI_m,TOXI_nm)

**诚实离线化披露**: .lis 是 Hspice AC 仿真后文本输出 (物理量 = 电容值)，解析+TOXI 计算是表征核心技能；跑 Hspice 不增覆盖 (重跑只会产同样 .lis)。同 LstbBodeExtract/Mt0MeasureStat 包络。

**自包含**: synthetic .lis (A: ntk W3.0/L2.0 TT 98C Vgs[-3..3] 7点; B: ptk W2.0/L1.5 FF 85C Vgs[-2.5..2.5] 5点, 电容值全不同 anti-hardcode)。物理量真实量级 (Tox~2nm → Cg~100fF for 3×2um²)。

**不可便携披露**: 真实 /apps/imctf/models/G4B/.../model.sp (CXMT 内部 PDK model)、/proj/train/V0/workdir/weiyue/Simulation/Hspice/ 流水线、cells_config 真值。synthetic .lis 复刻 Hspice 文本格式忠实保留提取技能。

## check 设计 (≥12 断言)
a zip 含 ac_toxi_extract.py; b py_compile; c B 目录跑通 rc=0; d 产 AC_toxi_summary.csv; e CSV header 12 列; f 行数 = B Vgs 数; g Cg 匹配 oracle 容差; h Cd 匹配; i Cb 匹配; j TOXI_m = eps0·3.9·W·L/Cg 容差; k TOXI_nm = TOXI_m·1e9; l anti-hardcode A 字面量不在源码 + B device=ptk≠ntk; m 3-seed 确定性。
