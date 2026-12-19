# daily_D_2026-12-11_r2434_ccr_netlist — 造题 CcrNetlistConnExtractProduce-001 DELIVERY

**Round**: r2434 · **Shard**: D · **Date**: 2026-12-11 · **Type**: 造题 DELIVERY

## 唤醒首查
- GET /api/fixing → 11 条 cases 全 shard A(9)/C(2), shard D=0 P0 clear

## 选料
- .75 summary 20261210_083538 扫 D-domain top40, batch-check 4-shard 台账仅 2 fresh(epv1b/vxc1y)
- 选 1796784752296_epv1b [chloezh@hfhds201 mc497 schematic_netlist D-pure], claim D 台账

## 深读
- CCRTop fullchip netlist signal connectivity extraction
- agent 产 netlist_conn_extract.py 解析 AETHER-SE SPICE 提 per-module signal connectivity
- 判 L1 离线 Python (realbin=0); 生产 netlist 权限拒 → 合成 AETHER-SE fixture
- 深读笔记: designflow/trace_deepreads/epv1b_ccr_netlist_signal_extract.md

## 合成 fixture
- A ccr_fullchip_A.sp: 14 subckt, CCRTop, inh_vcc/inh_vss
- B ccr_fullchip_B.sp: 13 subckt, RDRTop, inh_vdd/inh_gnd (结构不相交 anti-hardcode)
- direction inference via stdcell port-position mapping (inv/buf/and2/nor2)

## check.py 14cond (a-n, judge_layers=[L0,L1])
a zip+py_compile / b run-on-B+json / c 13 modules / d RDRTop / e 2 power nets / f CCRTop absent / g>=10 inst / h inv/buf dir / i and2/nor2 dir / j inh_vdd power / k inh_gnd power / l RDRTop+inh_vdd / m RDRTop+inh_gnd / n net count>0
- REF 14/14 PASS, sha ea5b0947

## 负例
- 3 neg (empty/print_only/hardcode_a) ALL FAIL distinct, negative_selftest ALL_NEG_FAIL=True

## §5 自验
- SKIP_RUN=1 deploy OK: attachments copied, leak-clean, verdict=FAIL(预期)
- k_check=14=k_rationale (>=8 门槛)

## 守红线
- 仅新增 cases/D/+assets/+reference/, 未碰并发文件, 未改别 shard, 断言只增不减

## 收尾
- ledger mark case, live_eval_changes.tsv 登记, eda_flow close_session
- 注: 并发 agent batch commit 已含全部 EDA-Flow-Bench + super_intelligence 文件;
  本 daily 文件用 _ccr_netlist 后缀避免与并发 agent r2434 daily 命名碰撞
