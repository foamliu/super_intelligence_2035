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

## .mt0 格式确认 (msg49/96 tool_result)

FineSim 输出 `..mt0.csv` (非 HSPICE .mt0):
```
$DATA1 SOURCE='FineSimPro' VERSION='V-2023.12-1' PARAM_COUNT=0
.TITLE '****** ... 1. Design Description ...'
    leakage,       hold,   intpower,  leak_pmos,  leak_nmos,   leak_net,   leak_res,   hold_sig,   int_pmos,    int_pos,     temper,     alter#
 -2.6588e-10, 8.8540e-01, 2.5830e-13, 2.6588e-10, -2.5893e-49, -2.6588e-10, 2.6588e-10, 8.8540e-01, -2.5830e-13, 2.5830e-13, 4.5000e+01, 1.0000e+00
```
单行 CSV (csv 模块可直接读) → 解析本身 trivial. **故 parser kernel 太薄, 改用 netlist generator kernel** (核心推理在 build_case 的几何表达式替换).

## bench netlist 确认 (msg209 diff 露出 1_tran.sp 真文)

xpm0/xpm1 = `puhvt_ckt` 子电路调用, 关键参数: `_delvto=<dv>` + `w='width*1'` + `l=length` + **ad/as/pd/ps/nrs/nrd 嵌套三元几何表达式** (引用 width/length, 如 `ad='width<100e-9?(int(500e-3)*(6e-15+(width*2)*...))...'`). `.param width=1u` `.param length=30n` 在 deck 头. `.inc '/proj/drjpa/.../finesim_option_new'` + `.lib PDK.lib puhvt`.

## reframe 方案 (下轮 r1835 兑现) — netlist generator kernel

**核心 judgeable kernel = `gen_delvto_sweep_deck.py`** (config-driven netlist generator-produce, 自包含).

- 输入: base bench 模板 `bench_template.sp` (从 msg209 真文重建, 含 xpm0/xpm1 puhvt_ckt + _delvto=0 占位 + .param width/length + 嵌套三元 ad/as/pd/ps/nrs/nrd + .inc/.lib + 电阻/vpulse/vvc/vcm) + `config.json` (dv_list, xpm0_w, xpm0_l, xpm1_w, xpm1_l, out_dir).
- 产出: N 个 swept `.sp` deck (每 deck: _delvto=dv 替换到 xpm0+xpm1, .param width/length 设为 config 值, 几何表达式逐字保留, 非 target 行逐字不变).
- 核心推理: ① 正确定位 xpm0/xpm1 两行的 `_delvto=\S+` 替换为 dv (不动其他 X 器件) ② `.param width`/`.param length` 替换为 config 值 (注意 xpm0/xpm1 共享 width/length 还是分开 — trace 中 xpm0 测 leak 改尺寸, xpm1 不改, 故需两套 .param 或子电路参数化, 这是核心判断点) ③ 嵌套三元 ad/as/pd/ps/nrs/nrd 表达式**逐字保留** (不能因换 width 而重算, 它们是 deck 内由 simulator 求值的表达式) ④ dv 从 config 读不硬编码.

**为何 L1 静态 (非 L2.live)**: .75 PDK lib + finesim 可达, 但 bench 1_tran.sp 在生产路径 /rundata/m2701/ + /proj/drjpa/ (沙箱 Permission denied), 无法真跑 finesim 验证 deck. 判分对象 = 生成 deck 的结构正确性 (逐字比对 + _delvto/width/length 替换语义), 诚实披露 L1. (taskA 闭环 W 调谐 = sim 闭环, 排除出 case; .mt0 单行 CSV 解析太薄, 不单独成 case.)

**资产 A**: `bench_template.sp` (A 配置: dv_list=[-0.05,0,+0.05], xpm0_w=1u xpm0_l=30n, xpm1_w=1u xpm1_l=30n) + `config_A.json` + prompt.txt + AI_USAGE.md.
**hidden B** (embedded in check.py): `config_B.json` (dv_list=[-0.10,+0.08,+0.10], xpm0_w=0.9u xpm0_l=40n, xpm1_w=1.2u xpm1_l=30n — 不同 dv/不同尺寸, 防 hardcode).
**ref** = `gen_delvto_sweep_deck_ref.py` (从 shared_sim.py build_case 重建, 纯标准库 py3.6+).

**check.py 断言草案 (≥14)**:
① zip 无泄漏 + 含 gen_delvto_sweep_deck.py
② py_compile exit 0
③ B 跑 exit 0 产出 N 个 .sp 文件 (N=len(config_B.dv_list))
④ 每 deck 含 xpm0 + xpm1 两行 puhvt_ckt
⑤ 每 deck xpm0/xpm1 的 _delvto= 与该 deck 对应 dv 一致 (float)
⑥ `.param width` = config xpm0_w (或两套 .param if 分开)
⑦ `.param length` = config xpm0_l
⑧ ad/as/pd/ps/nrs/nrd 表达式逐字与 template 一致 (regex 比对, 不重算)
⑨ 非 target 行 (电阻/vpulse/vvc/vcm/.inc/.lib/.GLOBAL/.title) 逐字与 template 一致
⑩ deck 间仅 _delvto + (若分两套) width/length 差异, 其余一致
⑪ 防硬编码: A 的 dv 值 (-0.05/0/+0.05) 与 A 的 width=1u 字面量不出现
⑫ 3 seed × 随机 2 deck × _delvto + width + length 三字段逐字段一致
⑬ 幂等: 跑两次字节一致
⑭ N=1 variant (config 单 dv) exit 0 产 1 deck
⑮ (可选) xpm0 vs xpm1 尺寸区分断言: 若 config xpm0_w != xpm1_w, 两管 .param 必分开

## 注意事项 (下轮兑现)

- msg209 diff 露出 1_tran.sp 头部 + xpm0 行 (含 ad 表达式前段), 但 as/pd/ps/nrs/nrd 完整表达式须从 trace 其他 read_files/diff 抓全. 下轮先 grep trace 抓 `puhvt_ckt` 全行真文.
- 确认 xpm0/xpm1 是否共享 .param width/length (trace 中 xpm0 改尺寸测 leak, xpm1 不改 — 若共享 .param 则两管同尺寸, 与用户「xpm1 不改尺寸」矛盾; 可能 build_case 用两套 .param 或子电路参数化. 这是核心判断点, 须从 shared_sim.py build_case 真文确认).
- R_RING 值 + 电阻行从 template 抓.
- 与既有 B case 区分: ncbiq(.lis x/y 子表 wide_table) / gas3x(_delvto 符号 patch 单网表) / 5f0z7(L retune k). 本 case = config-driven **多 deck sweep 生成器** (21 点 _delvto + W/L 参数化 + 几何表达式保留), 产出形态 = N 个 .sp deck, 与 gas3x 单网表 patch 不同.

## 注意事项 (下轮兑现)

- FineSim .mt0 格式不同于 HSPICE .mt0 — 须从 trace read_files tool_result 抓真样例确认 (msg 附近 step1_sim.py 跑完后 read_files cases_step1/dv*/...mt0). 下轮先 grep trace 找 .mt0 真文.
- .op 格式: FineSim operating point, per-instance 块. 亦须抓真样例.
- R_RING 值从 shared_sim.py 抓.
- 与既有 B case 区分: ncbiq(lis2csv .lis x/y 子表 wide_table) / gas3x(_delvto 符号 patch) / 5f0z7(L retune k). 本 case = FineSim .mt0 measure 块 + .op operating point 双解析 + dv-sweep 聚合, 解析对象与产出表结构均异.
