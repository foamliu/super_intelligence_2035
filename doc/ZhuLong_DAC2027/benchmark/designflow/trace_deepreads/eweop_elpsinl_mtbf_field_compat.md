# eweop — elpsinl MTBF metastability field-compat (deepread)

**session**: `1796004636747_eweop.json` · user `elpsinl` (e0029495) · host `hfeg0pkn003` · mc57 · domain spice_sim/characterization
**source path**: `/proj/lacaa/TV1_digital/workdir/elpsinl/LIB/tmp/20261028/plan_b/`
**scp'd to**: `.75:/tmp/sess_b/1796004636747_eweop.json` (77 msg-pairs)

## real task (GUM#4, the produce task)
> 把 calc_mtbf.py 的字段读取修正（对齐 post_slave*.py 的 delta_v），让链路能跑通

Plan B MTBF 测量链路（doc C.2 + eq.6），三步：
- Step2 master (`gen_master.py`+`post_master.py`): 扫数据沿 td，测固定时刻电压 `v(XDUT.ml_b) AT=t`，电压域量斜率 → 拟合 T0/A/Vmeta/Twm。
- Step1 slave (`gen_slave.py`+`post_slave.py`/`post_slave_v2.py`): 用理想电压源 `VINJ XDUT.ml_b 0 'VT'` 钉内部节点扫 VT，测 Q 电压 → 拟合接收带 delta_v/T0s/vmeta_s。
- Step3 `calc_mtbf.py` (无仿真): 读 master_fit.json + slave_fit.json，合成 `ts_ff=duty/fc`, `tw_ff=A·exp(-ts_ff/T0)`, `S_ff=2·v_sd/tw_ff`, `band=delta_hi+delta_lo`, `Tff=band/S_ff`, `MTBF=1/(Tff·Fd·Fc)`。CLI: `--master --slave --fc --duty --json --md --png`。

## bug
1. **字段不兼容 (KeyError)**: `post_slave*.py` 落盘新格式 `delta_v`/`T0s_ns`/`vmeta_s`/`v_hi_v`/`v_lo_v` (对称接收带, 单 delta_v)；但 `calc_mtbf.py` 读旧格式 `delta_hi_v`/`delta_lo_v`/`c_hi_ns`/`c_lo_ns`/`T0_hi_ns`/`T0_lo_ns`/`T0_avg_ns` (早已不存在) → `compute()` 里 `slave["delta_hi_v"]` KeyError。
2. **下溢 ZeroDivisionError**: 真实 out 数据接收带 `delta≈1e-149 V` (亚稳态窗口 fs~as 量级) → `Tff≈1e-337 ns` → `Tff·1e-9·Fd·Fc` 双精度下溢为 0 → `mtbf_lib.mtbf_seconds()` `1.0/(0)` ZeroDivisionError。
3. **make_figure 崩**: 退化数据 MTBF=inf/nan，matplotlib loglog/semilogy `tight_layout()` NaN→ValueError (次要)。

## fix (trace-faithful, 经 fix_calc_mtbf.py / fix_mtbf_lib.py / fix_make_figure.py 三脚本)
1. 加兼容辅助函数 `slave_delta(slave)` (优先 delta_v, 旧字段回退) / `slave_t0s_ns(slave)` (T0s_ns→T0_avg_ns) / `delta_from_t0s(v_sd,ts,t0s)`；`compute()`/`sensitivity()`/`main()`(3站点)/`write_report()` 共 7 处替换走兼容函数。sensitivity T0s 扰动按 `delta=Vsd·exp(-ts_avail/T0s)` 重传播 delta_v。
2. `mtbf_seconds()`: `d=tw·fd·fc; if d==0.0: return inf; return 1/d`。
3. `make_figure()`: 两面板对 inf/nan 做 `np.isfinite` 掩膜。

## portability 评估
- 纯 numpy + 标准库 (json/argparse/math)，无 hspice/PDK/Aether 依赖 (calc 层只吃 fit JSON)。
- 自包含 [L0,L1] produce 型，Python-only 动态验证 (本地 numpy 即可，无需 .75 hspice)。
- 便携 ✓ (对比 a36vu = Aether Q&A 非便携)。

## 合成预案 (已交付 r1745)
`EDA-Eval-DesignFlow-MtbfFieldCompatProduce-001` (char [L0,L1], 12cond):
- 输入 A = buggy calc_mtbf.py + buggy mtbf_lib.py + out/master_fit.json + out/slave_fit.json (退化 delta~1e-149) + task_brief.md
- SUT 须: 字段兼容 (slave_delta/slave_t0s_ns) + 下溢护栏 (mtbf_seconds→inf) → 端到端跑通产 json+md
- hidden B = 不同 corner (VDD=0.9/T0=50ps/delta_v=0.02 非退化 → 有限 MTBF~17.3s) 防硬编码；sample A 退化 → inf (验下溢护栏)
- check.py 12 断言 (a-f 静态 AST/正则: py_compile/slave_delta 定义/slave_t0s_ns 定义/无直接旧字段/mtbf_seconds 护栏/无 c_*T0_*; g-l 动态: 隐藏B 退出0+json/mtbf_s 有限范围/md 非空/sample-A inf/sensitivity>=8/tff>0&band>0)
- 4 neg (empty_shell/print_only/no_underflow_guard/format_ignored) + negative_selftest，全 FAIL，ref PASS
- **本地自验 ALL GREEN** (Python3.12+numpy，纯 numpy 无需 matplotlib；check_dynamic 不传 --png)

## 关键 artifact (trace 取得)
- fix_calc_mtbf.py 7 处 old→new 替换 (精确复刻进 reference/calc_mtbf.py)
- fix_mtbf_lib.py mtbf_seconds old→new (复刻进 reference/mtbf_lib.py)
- validate_calc_mtbf.py 端到端验证 (跑 out/ 真实 JSON)
- 真实数值: Vmeta=0.346459V, Twm=-2.2584ps, T0=1.9439ps, A=0.010977ns, vmeta_s=0.361095V, T0s=2.443ps, delta_v~2.16e-149 (退化)
