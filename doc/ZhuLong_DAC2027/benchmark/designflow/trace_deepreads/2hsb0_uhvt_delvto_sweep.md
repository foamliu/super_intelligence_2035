# 2hsb0 deepread — joeyl uhvt _delvto sweep leakage/intpower pipeline

- session: `1796177583805_2hsb0.messages.json` (joeyl@hfeg0plg70, mc149, hspice:417 pdk:406 synopsys:185)
- 1.50MB / **750 msgs** (>600 ⇒ §3 DEBT 条件满足, 本轮只深读)
- agent=lead, tool: run_approved_command(python-runner 183 / shell-runner 11) + editor(137) + read_files(21) + list_allowed_files(12)
- claimed: spice_sim (r1834)

## 用户真实任务 (msg0 + msg116 澄清)

bench: `/rundata/m2701/V0_DDR4/simdir/finesim/workdir/joeyl/testbench_dqs/m2701/ex_scmos/1_tran.sp` (FineSim, PDK HL22 22nm).

- 扫 uhvt 管 `_delvto` from **-0.10 to +0.10 step 0.01** (21 点), 观察 **leakage** 与 **intpower** 变化, 出两幅以 vth(dv) 为横坐标的折线图, 标注 dv=0 点, 并列表.
- msg116 关键澄清 (核心推理锚点):
  - bench 结构 = **xpm0 + 一个电阻**, hold 位于 pmos drain = **IR drop**, 要让 IR drop 在不同 vth 下保持恒定 (误差 <1mV), **与 nmos 无关**.
  - **xpm0 测 leakage** → xpm0 需改尺寸 (W/L) 以让 hold 电压跨 vth 一致.
  - **xpm1 测 intpower** → xpm1 **不改尺寸**, 只看完全充放电造成的 power 影响.
  - 两管都扫 _delvto (同 vth shift).

## agent 产物架构 (produce phase msg0~msg545, analysis phase msg551~msg749)

工作目录 `/home/joeyl/vth_leak_intpwr/`. 多文件 pipeline:

| 文件 | 编辑次数 | 角色 |
|---|---|---|
| `shared_sim.py` | 5 | **核心 lib**: `build_case(cd, dv, W, L)` 建 case 目录+生成 .sp (改 _delvto + .param width/length + ad/as/pd/ps/nrs/nrd 几何表达式, shrink s=0.855); `run(sp, cd)` 调 finesim; `read_mt0(cd)` 解析 .mt0 → {leak_pmos, hold_sig, int_pmos}; `read_op(cd)` 解析 .op → {xpm0.main:{vth,ids}, xpm1.main:{vth,ids}}; `R_RING` 常量. |
| `step1_sim.py` | 1 | **phase1**: FIXED W=1u L=30n, 扫 21 dv, 记 leak/hold/intpower/vth/ids → `results/step1.csv` (列 dv,vth0,vth1,ids0,ids1,leak,leak_res_equiv,ration,hold,ir_drop_mv,intpower,intpower_abs,w_um,l_nm,case) |
| `taskA_leak_ir.py` | 2 | **phase2**: 闭环 sim 调 xpm0 W (bin 约束 W_MIN=0.87u W_MAX=2.59u, L=30n fixed) 使 IR drop 跨 dv 恒定 (<1mV). 闭环 sim 不可静态化. |
| `run_step1.sh` | 5 | `$PY -u step1_sim.py 21 > step1_run.log 2>&1` |
| `plot_results.py` | 6 | 出 `leakage_vs_dv.png` + `intpower_vs_dv.png` (x=dv, mark dv=0), 单位 1e-13 A*s |
| `summary_table.py` | 4 | 出全 VTH↔leakage↔intpower 表 (msg506 用户要求), 删旧 *_vs_vth.png |
| `results/REPORT.md` | 6 | 最终报告 (两图 + dv=0 标注) |
| `results/WHY_intpower_drops_with_vth.md` | 2 | 分析: 为何 |vth|↑ → intpower↓ (msg551~749 用户 Q&A) |
| `_probe*.py` (1~12) | 多 | 诊断脚本 (非交付) |
| `_greptxt/_taillog/_wait/_ps/_pnginfo/_difftxt/_lsfull/_showcap/_calc_geom/_bins.py` | — | 辅助工具 (非交付) |

analysis phase (msg551~749): 用户问「vth 绝对值越大 intpower 为何变小」, agent 跑 probe_ig_shape/probe_intp_mech*.py 测 xpm1 栅电流波形, 得结论: 1/2CV² 没错但用错 C — pulse 节点 V/C 不变, 变的是电流波形形状 (|vth| 小在前段小 vds 区猛烈导通, 搬走更多电荷), Q = 4.2194e-13 − 4.1733e-13×|Vth| (R²=0.9995). **analysis-only, 不进 case**.

## reframe 方案 (下轮 r1835 兑现)

**核心 judgeable kernel = `mt0_sweep_parser.py`** (parser-produce, B 传统强项, 自包含, 仿 lis2csv/ncbiq 先例).

- 输入: 21 个 case 目录的 `.mt0` (FineSim measure 输出) + `.op` (operating point) 真样例 (从 trace read_files tool_result 重建, reduced).
- 产出: `step1.csv` (21 行 × 16 列: dv,vth0,vth1,ids0,ids1,leak,leak_res_equiv,ration,hold,ir_drop_mv,intpower,intpower_abs,w_um,l_nm,case).
- 核心推理: .mt0 多 measure 块解析 (leak_pmos=AVG i(xpm0) / hold_sig=v(hold) / int_pmos=INTEG -i(xpm1)) + .op operating point 块解析 (per-instance vth/ids) + dv 从 case 目录名 `dv%+05.2f` 解析 + IR drop = 1.0 - hold_sig + leak_res_equiv = ir_drop/R_RING.

**为何 L1 静态 (非 L2.live)**: .75 PDK lib + finesim 可达, 但 bench 1_tran.sp 在生产路径 /rundata/m2701/ (沙箱 Permission denied), 无法真跑 finesim 取实测 .mt0/.op. 判分对象 = parser 正确性 (结构/字段/数值), 诚实披露 L1. (taskA 闭环 W 调谐 = sim 闭环, 排除出 case.)

**资产 A**: sample_a/case_{dv_m05,dv0,dv_p05}/ 的 .mt0 + .op (3 点 reduced, 忠实 FineSim 格式) + prompt.txt + AI_USAGE.md.
**hidden B** (embedded in check.py): case_{dv_m10,dv_p08,dv_p10}/ 的 .mt0 + .op (不同 dv/不同 measure 值/不同 op vth, 防 hardcode; 3 点 != A 的 3 点).
**ref** = `mt0_sweep_parser_ref.py` (从 shared_sim.py read_mt0/read_op + step1_sim.py 重建, 纯标准库 py3.6+).

**check.py 断言草案 (≥12)**:
① zip 无泄漏 + 含 mt0_sweep_parser.py
② py_compile exit 0
③ B 跑 exit 0 产出 step1.csv 非空
④ header 16 列齐全 (dv,vth0,vth1,ids0,ids1,leak,leak_res_equiv,ration,hold,ir_drop_mv,intpower,intpower_abs,w_um,l_nm,case)
⑤ 行数 == B case 数 (3)
⑥ dv 从目录名解析正确 (与目录名 dv%+05.2f 一致, 排序)
⑦ 每行 leak = .mt0 leak_pmos 值 (独立 oracle 解析, float 容差 1e-9)
⑧ 每行 hold = .mt0 hold_sig 值
⑨ 每行 intpower = .mt0 int_pmos 值
⑩ 每行 vth0/vth1 = .op xpm0.main/xpm1.main vth 值
⑪ ir_drop_mv = (1.0 - hold) * 1e3 计算正确
⑫ leak_res_equiv = (1.0 - hold) / R_RING 计算正确 (R_RING 从 config 读)
⑬ 防硬编码: A 的 dv 值 (-0.05/0.0/+0.05) 与 A 的数值字面量不出现
⑭ 3 seed × 随机抽 2 行 × 5 字段逐字段一致
⑮ 幂等: 跑两次字节一致
⑯ 单 case convert (只给 1 case dir) exit 0 产 1 行

## 注意事项 (下轮兑现)

- FineSim .mt0 格式不同于 HSPICE .mt0 — 须从 trace read_files tool_result 抓真样例确认 (msg 附近 step1_sim.py 跑完后 read_files cases_step1/dv*/...mt0). 下轮先 grep trace 找 .mt0 真文.
- .op 格式: FineSim operating point, per-instance 块. 亦须抓真样例.
- R_RING 值从 shared_sim.py 抓.
- 与既有 B case 区分: ncbiq(lis2csv .lis x/y 子表 wide_table) / gas3x(_delvto 符号 patch) / 5f0z7(L retune k). 本 case = FineSim .mt0 measure 块 + .op operating point 双解析 + dv-sweep 聚合, 解析对象与产出表结构均异.
