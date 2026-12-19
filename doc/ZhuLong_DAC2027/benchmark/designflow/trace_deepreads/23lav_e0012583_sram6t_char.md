# Deepread: 23lav — 6T SRAM Bitcell Characterization (Iread/Ileak/HSNM/RSNM/WSNM)

- **session**: 1796799213437_23lav.messages.json
- **user/host**: e0012583 @ hfeg0plg99 (also hfeg0pkn004)
- **mc**: 381 (hspice:1200;netlist:814;synopsys:407;.def:338;skipper:54;schematic:53;transistor:37;aether:34)
- **domain**: spice_sim / characterization
- **nmsgs**: 341 (1.68MB)
- **claimed**: r2236 (2026-12-10)

## 用户意图（3 个 user 请求）

1. **U0 (idx0)**: 基于 model lib `/proj/lacaa/V0_Virtuoso/model/current_SRAM_v0d1_Rev04/hspice/35H_DBCFS_Model_SRAM_v0d1_Rev04.lib` 仿真 6T SRAM bitcell 的 Iread / Ileak / SNM
2. **U1 (idx193)**: 仿真 hd mos, VDD=0.75V；管子 width 参数都要基于 model（不要乱调用）；输出需要 read 时的电流（BL→VSS 放电电流）、standby 电流、HSNM/RSNM/WSNM
3. **U2 (idx255)**: 除了 Iread，还需要 standby 下的漏电，以及 bitcell 的 HSNM/RSNM/WSNM

## 核心可复刻推理（assistant 工作产物）

assistant 为 6T SRAM bitcell 生成了 **5 个独立 HSPICE testbench netlist**，每个测一个指标：

### 6T SRAM 子电路结构
- **PD** (pull-down NMOS, 2 个): Q/QB 节点 → VSS
- **PG** (pass-gate NMOS, 2 个): BL/BLB ↔ Q/QB, WL 控制
- **PU** (pull-up PMOS, 2 个): VDD → Q/QB
- 存储节点: Q, QB (互补)
- 访问线: WL (word line), BL/BLB (bit lines)
- 模型: 35H_DBCFS_Model_SRAM_v0d1_Rev04.lib (6nm GAA BSIM-CMG, Level 72)
- 设备变体: **hc** (high-current, hc_pd_dbc/hc_pg_dbc/hc_pu_dbc) 和 **hd** (high-density, hd_pd_dbc/hd_pg_dbc/hd_pu_dbc)
- DBC = Digital Bulk CMOS, 3 端子 (d g s), 无 body
- 默认尺寸: PD=PG=PU=0.02um, L=0.006um, nfin=1

### 5 个测量 testbench

| # | 文件 | 测量 | 方法 | .MEASURE |
|---|---|---|---|---|
| 01 | 01_iread.sp | Iread (BL→VSS 放电电流) | WL=VDD, BL=VDD→0 放电, .DC sweep Vbl 或 .TRAN | `PARAM='I(Vbl)'` 在 BL=0 时 |
| 02 | 02_ileak.sp | Ileak (standby 漏电) | WL=0 (未选中), .OP, 所有端子电流之和 | `PARAM='I(Vvdd)'` + `PARAM='I(Vbl)'` + `PARAM='I(Vblb)'` |
| 03 | 03_hsnm.sp | HSNM (Hold SNM) | WL=0 (hold), BL/BLB=VDD, butterfly: sweep V(Q) 测 V(QB) | `FIND V(Q) WHEN V(QB)=0.9*vdd` (v_il), `FIND V(Q) WHEN V(QB)=0.1*vdd` (v_ih), `FIND V(Q) WHEN V(QB)=V(Q)` (v_m), `PARAM='MIN(v_il, vdd-v_ih)'` |
| 04 | 04_rsnm.sp | RSNM (Read SNM) | WL=VDD (read), BL/BLB=VDD (预充), butterfly: sweep V(Q) 测 V(QB) | 同 HSNM 但 WL=VDD (read disturbance) |
| 05 | 05_wnm.sp | WNM (Write Noise Margin) | cell 存 '1' (Q=VDD, QB=0), BL=0 (写 '0'), sweep WL 0→VDD | `WHEN V(Q)=0.5*vdd CROSS=1` (v_wl_trip), `PARAM='v_wl_trip'` |

### 关键陷阱（assistant 反复调试的 bug）

1. **`.MEASURE WHEN` 带参数表达式失败**: `WHEN V(QB)='0.9*vdd_nom'` 在 HSPICE 里不工作 → 须用数值 `WHEN V(QB)=0.63` (0.9*0.70)
2. **`.ic` 导致 SNM butterfly 收敛到错误分支**: butterfly 需要自然收敛（sweep Vq 强制节点电压），加 `.ic V(Q)=0 V(QB)=vdd` 会让 sim 卡在初始态 → SNM 测量必须**移除 .ic**
3. **WNM 需要 .ic**: 与 SNM 相反，WNM 必须有 `.ic V(Q)=vdd_nom V(QB)=0` 设定初始存储态 '1'，否则 cell 不知道初始状态
4. **`.MEASURE DC ... I(Vvdd)` 直接写电流不合法**: 须用 `PARAM='I(Vvdd)'` 形式
5. **WNM sweep 方向**: WL 0→VDD (从低到高)，低 WL cell 保持，高 WL 写入成功；trip 点 = Q 穿越 VDD/2
6. **butterfly SNM 计算公式**: `SNM = MIN(v_il, VDD - v_ih)`，其中 v_il = V(Q) when V(QB)=0.9*VDD, v_ih = V(Q) when V(QB)=0.1*VDD

### 运行方式
```bash
cd /apps/imctf/models/35H/model_local/35H_DBCFS_Model_SRAM_v0d1_Rev04/hspice/
hspice -i <netlist.sp> -o <output_dir>/<name>
```
结果在 .lis / .ms0 / .st0 文件中。

## 合成计划 (ETA r2237)

**task_id**: EDA-Eval-DesignFlow-Sram6tCharDeckGen-001
**L1** (pure Python text generation, no HSPICE run — model lib 不可便携，honest reframe)

**reframe**: SUT 写 `gen_sram6t_tb.py`，输入设备参数 (device variant hc/hd, VDD, widths, L, corner, model_lib name) → 生成 5 个 .sp netlist (01_iread, 02_ileak, 03_hsnm, 04_rsnm, 05_wnm)，每个含正确的 .SUBCKT、.param、.DC sweep、.MEASURE 语句。

**自包含**: synthetic model_lib name + 6T subcircuit 定义 (trace-faithful: PD/PG/PU 3-terminal dgs, butterfly SNM methodology, WNM WL-sweep methodology)。不可便携披露: 真实 /proj/lacaa/.../35H_DBCFS_Model_SRAM_v0d1_Rev04.lib (CXMT 内部 PDK)。

**config A**: hc devices, VDD=0.70V, corner tt_sram_dbc
**hidden B**: hd devices, VDD=0.75V, corner tt_sram_dbc (不同设备变体 + 不同 VDD)

**check.py ≥12 断言**:
1. zip 合法含 gen_sram6t_tb.py
2. py_compile 通过
3. A 目录跑通 rc=0, 产 5 个 .sp 文件
4. 01_iread.sp 含 .SUBCKT sram_6t + WL=VDD + .MEASURE Iread PARAM='I(Vbl)'
5. 02_ileak.sp 含 WL=0 + .OP + .MEASURE ileak PARAM='I(Vvdd)'
6. 03_hsnm.sp 含 WL=0 + butterfly .DC Vq sweep + .MEASURE v_il FIND V(Q) WHEN V(QB)=<numeric>
7. 03_hsnm.sp 无 .ic (butterfly 不能有 .ic)
8. 04_rsnm.sp 含 WL=VDD + butterfly + .MEASURE rsnm PARAM='MIN(...)'
9. 05_wnm.sp 含 .ic V(Q)=vdd + .DC Vwl 0→VDD + .MEASURE wnm
10. anti-hardcode-A: B 目录跑通产 5 .sp, B 含 hd_ 不含 hc_, VDD=0.75 不含 0.70
11. WHEN 条件用数值不用参数表达式 (无 '0.9*vdd' 字面量)
12. 3-seed deterministic: 同参数 3 次生成 .sp 字节一致

**3 negative**: empty-shell / print-only / hardcoded-A (只产 A 的固定文本)
**k_check**: 12, **k_rationale**: 12

**与 Sram6tTbBuild-001 (e0030760/f0vya) 区别**: 不同 trace 不同用户；Sram6tTbBuild 是 TB 搭建（单 testbench），本 case 是 5-measurement deck 族生成（含 butterfly SNM + WNM WL-sweep 方法论 + 6 个 HSPICE 陷阱）。subtask_id 待 case_dedup 裁决。
