# daily_D 2026-12-15 r2587 — infra-block 心跳轮 + §4.4 spot-check

## 本轮判定
- **P0 forge-fix**：GET /api/fixing → `{"cases":[]}`，shard D=0 维持 clear（自 r2449 起持续）。
- **.75 可达性**：eda_flow `open_session` 亲测 600s timeout @ http://10.129.32.75:8670/v1/open_session → infra-block **r126**（自 r2462 起持续，EDA sandbox 后端 wedge）。铁律 2 记 infra，非能力结论。主 loop（summary.tsv 在 .75、scp messages.json）本轮不可行 → 转做 offline §4.4 spot-check。

## §4.4 offline spot-check: NetlistGateInventory-001 (schematic_netlist, L1)
**case**: `cases/D/EDA-Eval-DesignFlow-NetlistGateInventory-001.json` — 网表门单元清册：SUT 解析 SPICE netlist（Library header / .SUBCKT 块 / GATE_LIBS 过滤 / base-name min-size 去重 / 2-level MOS flatten + TECHLIB 参数代入 / PMOS-NMOS 配对 | 分隔 / 电压域从 inh_ rail 推断），输出 gates.csv。

**ROBUST 验证（全过）**：
- gold ref (gen_gates_ref.py 打 submit.zip) → check.py 返 **True**（PASS 契约合规）。
- negative_selftest 4 neg(empty_shell/print_only/core_removed/hardcode_a) 全 FAIL（correct），NEG_RC=4/4。
- §4.9 三假(print_only/core_removed/hardcode_a) 全 FAIL。
- k_check=16（check.py a-p 16 逻辑断言组，含 c/m run-produces 早返回 raise）= k_rationale=16 对齐。
- judge_layers=[L1]（offline，不依赖 .75），合规。
- anti-hardcode A∩B∩C=∅ 结构性不相交：
  - A(visible)=GS family: invGS/nand2GS/nor2GS/aoi21GS + _CoM 后缀
  - B(hidden)=CS family: invCS/nand3CS/nor3CS/oai21CS + _WL 后缀
  - C(hidden, 跨输入)=LV family: invLV/nor2LV/aoi21LV/mx2LV + _PG 后缀
  - comm A∩B = 空（无公共 subckt）
  - C 跨输入反硬编码 cond n/o/p：cell 全不同 + 电压域 VPCSG（B 中无此域）+ aoi21LVx1_PG MOS oracle 比对
- check.py 零改；test field sha256 == check.py sha256 == 4ddc7db5…无 drift。

**metadata-fix**: k_check/k_rationale/check_sha256/check_size None→16/16/4ddc7db56ba047d619c5e3eaa793c70956e4c30f4321ff6d73d9ad659275071d/13370。

## 提交
- EDA-Flow-Bench master: `designflow shard D #r2587: NetlistGateInventory-001 metadata-fix (16/16) + spot-check ROBUST`
- super_intelligence_2035 main: MEMORY + daily r2587

## 心跳
- WAITING: 0 · DEBT: 0
- 📦 体积：TASK=42KB(只读)/MEMORY=~31.4KB
- .75 infra-block r126；shard D P0=0 全清。
