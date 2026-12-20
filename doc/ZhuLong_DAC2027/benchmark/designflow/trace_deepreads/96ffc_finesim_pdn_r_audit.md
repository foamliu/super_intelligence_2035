# 深读笔记: 1795661593128_96ffc (qijingx @ hfeg0plg92)

- trace: 49 msgs, 563KB, match_count=79 (netlist:385 drc:373 .cdl:204 hspice:115 synopsys:99)
- domain: spice_sim (FineSim PDN 电阻表征)
- 日期: 2026-11-24

## 用户意图（原话）
> `/proj/ddgoa/.../si.inp` ... 是我修改了一部分的后仿平台... is there some problem with this finesim .sp ? I just want to mear the R

用户写了一个 FineSim DC deck 测 PDN RDL0 两端电阻：
- `.option finesim_mode = prohd` + `.inc '../../PDN_pool/PDN_vblh_PRDL_vblh_RDL0.cdl'`
- 安培表 `vvblh_PRDL_vblh_RDL0_RDL_X0_Y0` 在 X0_Y0 接 0V
- 驱动 `vvblh_PRDL_vblh_RDL0_RDL_X55_Y0` 在 X55_Y0 接 1V
- `.meas dc I_vblh find I(vvblh_PRDL_vblh_RDL0_RDL_X0_Y0) at=1` + `.meas dc R_vblh param = '1/I_vblh'`
- `.dc vvblh_PRDL_vblh_RDL0_RDL_X55_Y0 0 1 1`

FineSim 报 I=92.615A, R=0.0108ohm。用户觉得可疑（0.0108 = 单段阻值），问 deck 有没问题。

## assistant 诊断路径
1. list_allowed_files / read_files 找到 testbench `1tb_vblh_rdl.sp` + CDL `PDN_vblh_PRDL_vblh_RDL0.cdl` + 结果日志
2. 读 CDL：扁平电阻网，**112 电阻**，两行 Y0/Y1 各 **56 段串联**（10.79742mohm/段），行间**无垂直短接**。端口 X0_Y0/X55_Y0 在 Y0 行，真值应 56×10.797mohm ≈ 0.6047ohm (I≈1.654A)
3. 读 md0.csv / lis.log / sw0：确认 FineSim 真算了 92.6A（不是测量解析错），警告 `node "0" is part of a voltage-inductor loop with small resistor`；前一次跑 i_rm=0/r_rm=1e28（失败）
4. 写 `analyze_pdn_r.py`：parse_resistors + connected_components(并查集) + solve_r(节点导纳矩阵高斯消元，注 1A、port_b 接地、解 V(port_a)) + 假设扫描（节点名截断 / 中点合并 / 链塌缩）
5. 数值结论：真 R=0.6047ohm，FineSim 92.615A 是真值的 **56.0002x**；「56 段塌缩成 1 段」精确复现 92.6147A。one_die CDL 同病（112 断行无垂直strap）
6. 写 `finesim_repro.py` 做 10 组最小复现矩阵（短链/长链/长名/tab/prohd/hspice/unequal）定位触发条件，遇沙盒 libstdc++ 缺 GLIBCXX_3.4.26 → shell wrapper 注入库路径

## 关键产物 / 数值
- CDL: 2 行 × 56 段 × 10.79742mohm，无垂直 strap → 2 连通分量
- 端口: X0_Y0(ammeter,0V) / X55_Y0(drive,1V)
- 真值: R=0.604656ohm, I=1.65383A
- FineSim 报: I=92.615A, R=0.0108ohm
- 差异倍数: 56.0002x → 诊断 chain_collapse_to_single_segment

## reframing（造题）
portability-reframe + harness-for-teeth：real task = 「这 deck 有没问题、我只是想测个 R」。Reframed 为 produce 可复用工具 `pdn_r_audit.py`：读 case.json → 解析 CDL 电阻图 + 并查集连通分量 + 节点导纳矩阵高斯消元求真两端 DC 电阻（悬空子网排除防空矩阵奇异）+ 算差异倍数 + 诊断。hidden B 换 label(RDL1)/行数(3)/段数(25)/阻值(6.5mohm)/port_b(X24) 反硬编。判分靠独立重跑 SUT 工具 on B 比对 13 条断言（含 3-seed 洗牌稳定性），不依赖真实 FineSim 仿真产物。

## case 落库
- EDA-Eval-DesignFlow-PdnResMeasAuditProduce-001 (cases/B 675→676)
- domain: spice_sim, judge_layers: [L0,L1], track: produce, layer: L1
- 13 条断言 + 3-seed 洗牌稳定性
- 3-way sha SYNCED (98b3eaf8b72f.../8283, JSON.test==ref check.py==meta)
- ref check_static PASS + negative_selftest 3 neg distinct FAIL + SKIP_RUN framework accept(infra_fail=0/hook_blocks=0/no-leak/3 attach copied)
