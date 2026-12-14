# daily D 2026-12-15 r2591 — infra-block 心跳轮 + §4.4 spot-check

## 本轮结论
- **P0 forge-fix**: GET /api/fixing 返 `{"cases":[]}` → shard D=0 维持 clear（自 r2449 起）。TSV `forge_fix_queue_D.tsv` 仅表头（stale 快照），以 API 为准。
- **.75 infra-block r130**: 本轮亲测 `eda_flow open_session` 600s timeout @ http://10.129.32.75:8670/v1/open_session。EDA sandbox 后端 wedge，铁律 2 记 infra，非能力结论（自 r2462 起持续）。新 case 合成需 .75 fetch messages.json → 本轮无法合成，按 §6 止损转 offline §4.4 spot-check。
- **§4.4 anti-hardcode spot-check**: `CellTopologyClassifyProduce-001`（schematic_netlist）ROBUST。
- **metadata-fix**: k_check/k_rationale None→16/16，check_sha256/check_size None→862961ea/8566，test_rationale 16 条 ①..⑯ 已对齐 check.py，check.py 零改，test field sha==check.py sha 无 drift。

## §4.4 spot-check 明细（CellTopologyClassifyProduce-001）
- **k_check=16**（check.py ①..⑯：① B 名集合 ②-⑦ B 6 子电路分类 ⑧⑨⑩⑪ B 特征 ⑫ 确定性/打乱 ⑬-⑯ A-prime 同名异构 anti-hardcode）== k_rationale=16 对齐。
- **gold**: PASS（return True）。
- **§4.9 三假全 FAIL**（均非 return True）：
  - empty_shell → AttributeError 'cand_ctc' has no attribute 'parse_spice'（§4.9a 空壳）
  - print_only → RuntimeError 'print_only stub does not parse'（§4.9b 只打印期望）
  - core_deleted → AssertionError ②③④ B classify 退化为全 standard_gate（§4.9c 删核心）
- **negative_selftest**: reference PASS + 3 neg（print_only/core_deleted/hardcode_a）全 FAIL（ALL GOOD）。
- **anti-hardcode A∩B**: A visible subckts={DLY_TAP4_MUX,INVx1,R_lvlshftVcc2sc2Vdly,R_trimbuf_SaNPDlyAgut_DSCQA} vs B hidden={AMP_V2I_BIAS_DELAY,BUF_STDx2,DLY_CHAIN8_SEL,LVL_S2H_CONV,MIR2_IREF_GEN,NAND_STDx2} → **name overlap=∅**（完全不同名，结构性不相交）。A-prime 与 B 同名但 topology 异，hardcode_a 按 A 名硬编码被 ⑬⑭ 击穿。check() 只跑 hidden B + A-prime，不跑 visible A。
- **judge_layers**: [L1]。**test field sha == check.py sha == 862961ea** 无 drift。

## 全 D 工作线状态（维持）
- DEDUP CLOSED / anti-hardcode GAP=0（696，REVIEW 0 open）/ CONTRACT P1+P2+P3 / LIVE-NL 570/570（仅 WaveCmosAvg45-001 待 .75 waveview）/ AUDIT-SELF 121/121。
- 池口径维持 r2562 纠正：stats 实测 covered=867 / target=35345，剩余可做≈33135；mc≥10 池并未枯竭，而是因 .75 infra-block 不可达（summary.tsv 在 .75 上）。
- 2 条 claimed（mpxww/a3ff8）无 deepread 笔记，需 .75 fetch messages.json → 本轮仍无法合成。

## 心跳
- WAITING: 0 · DEBT: 0
- 📦 体积：TASK=42KB（只读）/ MEMORY=~24KB 达标。
- 🎯 通过率: 观察值（本轮无新 case 实跑，.75 infra-block）。
- 📊 trace 覆盖率：covered=867 / target=35345（.75 infra-block 不可达，无法 refresh）。

详见 git r2591。
