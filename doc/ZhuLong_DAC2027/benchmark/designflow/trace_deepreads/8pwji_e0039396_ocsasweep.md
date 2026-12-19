# deepread: 8pwji (e0039396@hfeg0pkn003) — OCSA P/OC sweep deck generator

- session: `1795836656486_8pwji` @ hfeg0pkn003, mc=36, domain=spice_sim
- 50 msgs (27 user / 23 assistant), 229KB

## User intent (verbatim)
「根据/home/e0039396/Desktop/OCSA test/OCSA/OCSA /sweep_p_toc/中的网表和参数文件进行扫描」

## Inputs (3 files in sweep_p_toc/)
- `ocsa.sp` — HSPICE deck, `.param dVn=-60m dVp=0 t_oc=0` (+ dvthcm/vad2/Pre_V/VPL/t_eq/t_cs/t_ms/dt*/VDD/R_WL/C_WL/R_BL/C_BL/N/M), `.tran 10p 5n`, `.measure`, `.option post=2 probe`
- `ocsa.netlist` — AETHER-SE 导出 OCSA SA 网表 (BL/WL RC + SA transistors)
- `sweep params` — 扫描参数定义文件:
  ```
  dvn =0;                      # fixed (semicolon, single value)
  dvp = -100 m,100m, step 50m  # range (-100m..100m step 50m = 5 vals)
  t_OC= 0 n, 3 n, step 1n      # range (0..3n step 1n = 4 vals)
  ```
  → 5×4 = 20 corners

## Task arc
agent 写 `gen_sweep_p_toc.py`:
1. parse sweep params (两种语法: fixed `name=val;` / range `name=start,stop,step unit`)
2. SPICE 数字解析 (spice2float, suffix m/u/n/p/f/k/x)
3. case-insensitive param name mapping (sweep 文件 dvn/dvp/t_OC → .sp 实际 dVn/dVp/t_oc)
4. cartesian product (itertools.product)
5. 每 combo 一个 OUTPUT 目录 (命名用映射后实际名: `dVn=0_dVp=-100m_t_oc=0`)
6. patch .param 值 + 复制 netlist + run.sh (hspice -i ocsa.sp)

## Key traps (agent 实际踩到并修复)
- G1 **SPICE 空格后缀**: `100 m`/`0 n`/`3 n` (数字与 unit 间空格) → spice2float 须容忍空格
- G2 **大小写不一致**: sweep 文件 `dvn/dvp/t_OC` vs .sp `.param dVn/dVp/t_oc` → 须 extract_spice_param_names 建小写→实际名映射, patch + 目录命名都用映射后实际名
- G3 **fixed vs range**: `dvn =0;` 是固定值不扫, `dvp = ... step 50m` 是范围

## Outcome
本 session 8pwji 与已存在 case `EDA-Eval-DesignFlow-OcsaSweepDeckGen-001` (session 2lqjn@hfeg0pkn002, 同 user e0039396 同 OCSA sweep 任务, 18-cond comprehensive check.py) 是近重复. ledger mark 8pwji parked. r2237 改为修既有 case 的契约元数据缺口 (k_check/test_rationale/judge_layers/difficulty/domain 全补).

## 选料路径
r2237 .75 fresh scan summary.tsv mc 5-40 B-domain (hspice/finesim/spectre) dedup-by-session 60 候选 → union ledger (6575) cross-check → 13 FREE → peek 4 (8pwji/aqzat/5xll5/encqy) → 8pwji 最 B-domain (OCSA sweep) → deepread → 发现近重复 → parked + 修既有.
