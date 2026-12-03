# Deepread: 1796008869929_nyjv2 — ulvt delvto netlist mod (DUP, parked)

**Session**: 1796008869929_nyjv2 (joeyl @ hfeahpc504, mc=280)
**Scan**: 20261203_130235 summary.tsv, domain=spice_sim (netlist:1203;hspice:119;opamp:24)
**Claimed + parked**: r1808 (2026-12-04) — **DUP of heavily-mined joeyl ulvt_delvto family**
**Total msgs**: 188

## 任务概述
joeyl 用自建工具 `/home/joeyl/ulvt_delvto/reduce_vth.py` + `config.cfg` 给 DDR4 FineSim/HSPICE 抽出的多个子块 netlist (Bias / CML_C2C / Solo_Divider / WCKTop / Divider_and_C2C / WCKTop_1124HF) 的 ULVT 器件实例语句末尾追加 `_delvto=<值>`：
- 迭代多轮 vth=-0.2 → -0.1 → 0.05
- **关键修正**：PMOS(pulvt_ckt) 与 NMOS(nulvt_ckt) 阈值移动方向相反 → 工具扩展为 `delvto_by_model`（pulvt→+0.2, nulvt→-0.2）
- 每轮 copy netlist → 改 config → 跑 reduce_vth.py → verify_model_delvto.py 校验

## 为何判 DUP（不造题）
本 session 与 B shard 已有 **9+ case** 属同一 joeyl `ulvt_delvto/reduce_vth.py` 家族，trace_source 同用户同工具同 DDR4 netlist 集：
- `DelvtoPmosNmosSignPatch-001` (joeyl, sess 914l2) — **完全覆盖** nyjv2 的核心新颖点（PMOS+/NMOS- 符号修正）
- `DelvtoNetlistMod-001` (joeyl, sess w8iq4) — 同迭代序列 vth -0.2→-0.1→0.0
- `UlvtDelvtoNetlistModifierProduce-001` (joeyl, sess mpcdi) — 同工具同 netlist 集
- `DelvtoInjector-001` / `ULVTDelvtoNetlistMod-001` / `UlvtDelvtoInject-001` / `DelvtoNetlistModifier-001` / `DelvtoPatchProduce-001` / `DelvtoNetlistShift-001` — 同族

r1805 已记录「9djrb=已 mined VthReduceProduce 家族(joeyl hfeg0plg80 全集群 parked dup)」。nyjv2 是同族跨主机(hfeahpc504)重复，parked 不重审。

## 本轮池饱和结论
经 .75 eda_flow fresh-pool 扫描(20261203_130235 summary.tsv, spice 关键词 120 候选):
- 全部 hspice-dominant 候选(r06g9/2r5hm/zh2fc/f0vya/s2f9d/5avp0/e9m7f/mymt8/hyep6/ap4dl/djml8/34f03/314mt) 均已在某 shard 台账动过(cased/parked)
- 跨 4 shard 全 fresh 的 spice 候选仅 nyjv2 一条 → dup family
- 其余 fresh 候选为 layout/waveform/PEX 域(归 C/D shard): f80vd/fqrc2/2tppk(pex) / r8wsr/e7rah/my769/zf4a5/wj4ab/qss7u(drc) / 6iq8v/ci2w1/h8kg9(waveview)
⇒ B spice_sim/characterization 池饱和，本轮 0 case（不凑 weak/dup case）
