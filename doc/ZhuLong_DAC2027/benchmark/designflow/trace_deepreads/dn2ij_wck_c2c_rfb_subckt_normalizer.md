# Deepread: 1795771352976_dn2ij (joeyl @ hfeg0plg53) — WCK C2C RFB subckt device normalizer/comparator

- **trace**: 851KB / 251 msgs, scan mc=184 (netlist:555;synopsys:101;hspice:86;pdk:72;schematic:9;opamp:8;cmos:8;analog:8)
- **domain**: spice_sim (FineSim WCK C2C divider chain duty-cycle tuning) — B-shard
- **claim**: r1536 claim→deepread (DEBT:1 合成让位下一轮)
- **trace fetched**: scp hfeg0plg53:/home/joeyl/.cline/data/sessions/1795771352976_dn2ij/1795771352976_dn2ij.messages.json → .75 workdir `designflowB_r1536_scan_0/dn2ij.messages.json` (851225 bytes)

## 用户意图（U@0 原话）
```
/rundata/m2701/V0_DDR4/simdir/finesim/workdir/joeyl/testbench_dqs/m2701/4_WCKTOP/2_TRAN.sp
请看这个bench，目前从divider的输出r0/r1/f0/f1来看可以输出正常波形，但后续的WCK_C2C_RFB因为尺寸问题会无法输出toggle的out0～out3，所以希望你能帮忙调一调，调管子的width/length/finger，或res的w/l都可以
```
- WCK C2C divider chain (`WCK_C2C_RFB` subckt)：divider 的 r0/r1/f0/f1 输出正常，但后续 C2C 链路 out0~out3 无法 toggle。
- 用户诉求演进（多轮）：
  - U@106：「哦，是可以toggle，不过duty最好调到50%左右」→ 真实目标是 duty cycle ≈ 50%
  - U@155：「需要额外注意的是，我们最好一级一级的调C2C链路，让每一级都在50%左右比较好」→ 逐级调 duty

## assistant 工具链（关键节点）
1. read 2_TRAN.sp（FineSim testbench，.param pvddq=0.5/pvdiv=0.9/pvdd=0.875，.lib model.sp top_tt，.temp 45，.param width=800n/length=30n/lengthres=20u）
2. read /home/joeyl/ulvt_delvto/work/WCKTop_1124HF_netlist_delvto-0.05（含 WCK_C2C_RFB subckt 定义）
3. editor `wcktop_run1.py` — 单 corner FineSim harness（scp netlist → scratch_wcktop/base → finesim → ..mt0.csv）
4. run 6 corners `wcktop_runall.py` → 解析 ..mt0.csv（out_lo/hi/pp, vout1/2/3_lo/hi/pp, net25/50/49, cm, out0_pp）
5. **关键诊断**：原 1124HF netlist 全 6 corner 都 toggle，但 duty 不对（TT45C≈22%, FF130C≈10%）；脉冲在链路 `out→vout1→vout2→vout3→OUT` 逐级收窄；旧 netlist_delvto-0.05 在 FF_130 完全 fail（OUT0 PP≈0，latch 卡 0.63V）
6. editor `c2c_extract.py` — **可抽取的 L1 子技能**（见下）
7. editor `netlist_mutate.py` — 改 WCK_C2C_RFB 内 device 的 w/nf/l，遇 PDK model bin `l/w out of range`
8. 最终方案：调 **res 的 l**（XR0 net25 net46: l=8u→80u，XR2 out vout1: l=4u→160u）→ OUT0/1 duty 22%→~50.7%/50.3%（base），46.9–51.3% across corners，全 corner 满摆幅 toggle

## 可抽取 L1 子技能（本轮合成目标）
**spec-driven SPICE subckt device normalizer/comparator `solve.py`**：
- 输入：netlist 文件路径 + spec.json（target subckt name = `WCK_C2C_RFB`，device model 白名单 = pulvt_ckt/plvt_ckt/nulvt_ckt/nlvt_ckt/rhrp_3t/rndif_3t）
- 行为：
  1. `extract_subckt(path, name)` — 定位 `.subckt WCK_C2C_RFB ...` 到 `.ends WCK_C2C_RFB`，捕获端口列表 + body 内行
  2. `parse_device(ln)` — 分类 X-instance / R / C / M，正则提取 device name（X 前缀剥离）、model（白名单匹配）、w= / l= / nf= / multi= / mult=、nodes（前 N 个 net token）
  3. `normalize(dev)` — 输出 dict {device, model, w, l, nf, mult, nodes[]}，单位归一（6e→6e-6? 保留原字面 6e/l=50e，rhrp w=1u/l=8u 保留）
  4. 输出 `result.json` = {subckt: name, ports: [...], devices: [{device,model,w,l,nf,mult,nodes}, ...], stats: {n_pm, n_nm, n_r, n_c}}
- 同源真实任务：joeyl 的 `c2c_extract.py`（msg 77）就是这子技能的原型，忠实复刻其 normalize 逻辑（dev/model/w/l/nf/mult/nodes 提取）。

## 资产设计（next round）
**3 个 netlist 变体已在 trace 中提取（c2c_extract_output.txt, 6492 bytes, msg80）**：
- **V1 `WCKTop_1124HF_netlist_delvto-0.05`**（bench 引用，rhrp_3t 电阻 R0 w=1u/l=8u net25 net46, R2 w=1u/l=4u out vout1；NM0/NM1 l=30e）— **作 A**
- **V2 `WCKTop_1124HF_netlist`**（与 V1 完全相同）— 弃用（dup）
- **V3 `WCKTop_netlist_delvto-0.05`**（旧，rndif_3t 电阻 R1 w=100n/l=40u net25 net46, R0 w=100n/l=20u out vout1；NM0/NM1 l=40e；**FF_130 fail**）— **作 hidden B**（device 名/型号/w/l 都不同 → 硬编码 A 在 B 必 FAIL）

WCK_C2C_RFB subckt 端口（3 变体一致）：`Bias Bias0 Bias1 EnN4 Vpwr WCK2To inn inp inh_vcc inh_vdiv inh_vss`
body 设备（V1=V2，共 24 行：4 C + 9 PM/M + 2 R + 9 NM）：

```
C3 vout3 inh_vss 5e-15
C0 out inh_vss 5e-15
C2 vout2 inh_vss 5e-15
C1 vout1 inh_vss 5e-15
PM2 pulvt_ckt  w=6e,l=50e   nodes=vout1 out Vpwr inh_vcc        nf=2 mult=1
PM4 plvt_ckt   w=6e,l=50e   nodes=vout2 vout1 net50 inh_vdiv    nf=2 mult=1
PM3 plvt_ckt   w=48e,l=295e nodes=net49 EnN4 inh_vdiv inh_vdiv  nf=32 mult=1
PM8 plvt_ckt   w=7.2e,l=50e nodes=WCK2To vout3 inh_vdiv inh_vdiv nf=4 mult=1
PM6 plvt_ckt   w=6e,l=50e   nodes=vout3 vout2 net49 inh_vdiv    nf=2 mult=1
PM0 plvt_ckt   w=16e,l=100e nodes=out net25 Vpwr inh_vcc        nf=8 mult=1
M0  plvt_ckt   w=48e,l=295e nodes=net50 EnN4 inh_vdiv inh_vdiv  nf=32 mult=1
PM1 plvt_ckt   w=16e,l=100e nodes=net25 net46 Vpwr inh_vcc      nf=8 mult=1
R0  rhrp_3t    w=1u,l=8u    nodes=net25 net46                   mult=1
R2  rhrp_3t    w=1u,l=4u    nodes=out vout1                     mult=1
NM6 nulvt_ckt  w=1.2e,l=50e nodes=cm Bias inh_vss inh_vss       nf=2 mult=1
NM0 nulvt_ckt  w=6e,l=30e   nodes=net25 inp net22 inh_vss       nf=2 mult=1   ← V3 l=40e
NM5 nulvt_ckt  w=1.2e,l=50e nodes=vout1 out cm inh_vss          nf=2 mult=1
NM1 nulvt_ckt  w=6e,l=30e   nodes=out inn net22 inh_vss         nf=2 mult=1   ← V3 l=40e
NM7 nlvt_ckt   w=4.8e,l=50e nodes=vout2 vout1 inh_vss inh_vss   nf=2 mult=1
NM9 nlvt_ckt   w=8e,l=50e   nodes=WCK2To vout3 inh_vss inh_vss  nf=4 mult=1
NM8 nlvt_ckt   w=3.2e,l=50e nodes=vout3 vout2 inh_vss inh_vss   nf=2 mult=1
NM2 nlvt_ckt   w=15.6e,l=200e nodes=net22 Bias inh_vss inh_vss  nf=6 mult=1
NM3 nlvt_ckt   w=10.4e,l=200e nodes=net22 Bias1 inh_vss inh_vss nf=4 mult=1
NM4 nlvt_ckt   w=5.2e,l=200e nodes=net22 Bias0 inh_vss inh_vss  nf=2 mult=1
.ends WCK_C2C_RFB
```
**V3 差异**（hidden B 关键）：R 用 rndif_3t（R1 w=100n/l=40u, R0 w=100n/l=20u，device 名 R1/R0 而非 R0/R2），NM0/NM1 l=40e（A 是 30e）→ anti-hardcode 有牙。

## check.py 计划（≥10 断言，next round）
- A1 交付含 solve.py + result.json
- A2 result.json 顶层键 subckt/ports/devices/stats
- A3 subckt=="WCK_C2C_RFB", ports 长度 11 且含 Bias/Vpwr/WCK2To/inn/inp
- A4 stats {n_pm:9, n_nm:9, n_r:2, n_c:4}（A 集合）
- A5 每个设备 dict 必填 device/model/w/l/nodes 类型
- A6 PM3 w=48e l=295e nf=32（最大上拉，anti-naive）
- A7 R0 (A) model=rhrp_3t w=1u l=8u nodes=[net25,net46]
- A8 NM2 w=15.6e l=200e nf=6（tail bias）
- A9 **anti-hardcode**: 重跑 solve.py on hidden B (V3)，B result.json 的 R 必须 model=rndif_3t（非 A 的 rhrp_3t），B 的 R device 名含 R1（A 无 R1），B NM0 l=40e（A=30e）
- A10 B stats n_pm=9 n_nm=9 n_r=2 n_c=4（同结构不同值）
- A11 确定性：重跑 A 两次 result.json 字节相同

## 4 negatives（next round）
- empty（无 solve.py）→ A1 FAIL
- print_only（echo 固定 JSON）→ A9 FAIL（B 跑出 A 值，R model=rhrp_3t≠rndif_3t）
- core_deleted（parse_device 删 R 分支）→ A7/A4 FAIL（n_r=0）
- hardcode_a（嵌 A result.json 原样）→ A9 FAIL（B 仍输出 rhrp_3t/R0/R2，V3 是 rndif_3t/R1/R0）

## 状态
- DEBT: 1 deepread 未合成（r1536）。下轮 ETA ≤30min 直接交付 case。
- 资产原料已齐：3 netlist 变体 device 表已在本文档 + .75 workdir `c2c_extract_output.txt`（6492B）。下轮只需从 trace 重 scp 或直接用本文档重建 A/B netlist 文件（subckt body 行已知）。
- judge_layers=[L0,L1]（纯文本 SPICE 解析，无 EDA 二进制无真 sim）。
- reframe: SPICE subckt device-size normalizer/comparator produce（L1）。
