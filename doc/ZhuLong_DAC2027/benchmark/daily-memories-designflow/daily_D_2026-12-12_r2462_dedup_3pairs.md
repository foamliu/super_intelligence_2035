# daily_D 2026-12-12 r2462 — DEDUP case 级去重裁决 3 对（stand-down 避碰轮）

## 唤醒首查（P0 forge-fix）
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 返 1 条 cases，全 shard A（SdcUnitPsFix-001 pnr_signoff）。
- `shard=='D'` 过滤 = **0** → P0 维持 clear，无 forge-fix 动作。

## .75 可达性
- `eda_flow.list_files({dir:"/"})` → timeout 600s talking to sandbox @8670（同 r2460/r2461）。
- 铁律2：记 **infra**（非能力结论）。造题需 .75 scp messages.json deepread 本轮不可行 → 降级跳过造题主线，下轮重试。
- r2425 §6 止损维持：mc≥5 fresh 池饱和，不造题。

## 并发避碰
- 工作树核查：cases/D 无并发 agent M 文件（仅 main jsonl build 产物 M + 2 .scratch 删除，非 D 侧）。
- 选 DEDUP 纯本地无 .75 作业（与 r2457/r2460/r2461 同模式）。

## 本轮主产出：DEDUP case 级去重裁决 3 对（全 SUBTASK_KEEP，D 侧 metadata-only）

重算 truly pending D-involving 对（frozenset 无序匹配）= 58 对，全 SAME_TRACE_SUBTASK，全 csa=0。
按 pj 升序 + 清晰不同子任务优先，选 3 对（other-side 均已挂 subtask_id+sibling，D 侧补挂即完成双向链接，无需 discuss/D.md）：

### ① dedup-r2462-1: ChPulseRespGen-001 (D/analog_context) ↔ TxRonSize-001 (B/spice_sim)
- 同 session `1792647604577_xv1ip` (alenxu@10.129.2.12/hfeg0pkn003 mc186，DDR5 TX PODL channel IO char)。
- D = build FineSim single-pulse channel TB (PWL 1-UI pulse → S2p channel → RX AC-coupling load → .TRAN) run + quantify main cursor h0 + ISI tails；gen_chpulse.py 19cond L1+L2.live。
- B = HSPICE TX driver PMOS/NMOS 线性区 Ron 提取 (VDS→10mV, Ron=VDS/|Id|) + 按 Ron∝1/W_total sizing 命中 120Ω；spice_sim L1+L2.live。
- 交付物不同（channel 脉冲响应 TB+ISI 度量 vs TX driver Ron sizing）。pj=0.000 csa=0。
- B 侧已挂 subtask_id=`xv1ip-tx-ron-size-sizing`+sibling=[ChPulseRespGen-001]；D 侧本轮加 subtask_id=`xv1ip-ch-pulse-resp-gen`+sibling=[TxRonSize-001] 完成双向链接。
- D 侧 action: metadata-only（test sha 8f28d13f / prompt sha d413d15b **UNCHANGED**）。

### ② dedup-r2462-2: CellCrtVw-001 (D/schematic_netlist) ↔ SchDigitalAnalogClassify-001 (C/layout_aether)
- 同 session `1792983877054_kkfsf` (jcgu@hfeg0pin003 mc242，ztest library Aether pyAether session)。
- D = 在 ztest library 下创建新 cell test_ai/layout (dbNewCellView+aeOpenDesign)；gen_create_cell.py 15cond L1。
- C = 用 pyAether 分析 ztest/AF_AryDecCtrl 与 ztest/AG_Bandgap 的 schematic 是数字还是模拟 (dbOpenCV+aeDesignIsSchematic+逐 master 枚举)；layout_aether L1。
- 交付物不同（create-cell-view vs schematic-digital-analog-classify）。pj=0.008 csa=0。
- C 侧已挂 subtask_id=`kkfsf-sch-digital-analog-classify`+sibling=[CellCrtVw-001]；D 侧本轮加 subtask_id=`kkfsf-cell-create-view`+sibling=[SchDigitalAnalogClassify-001] 完成双向链接。
- D 侧 action: metadata-only（test sha a949dd78 / prompt sha 0a50e950 **UNCHANGED**）。

### ③ dedup-r2462-3: NetlistBisectLocalize-001 (D/schematic_netlist) ↔ DeadLoopScan-001 (A/verification)
- 同 session `1792042618272_wl9i4` (xingx@hfeg0pkn002 mc290，DDGOA LPDDR5 verilog compile/elab session)。
- D = DDR5 LP5 整芯片 Verilog netlist 编译耗时二分定位（49MB netlist，~69min vs ~25min，parse_children.py 切块并行 elaborate 找吃掉大部分时间的子模块）；schematic_netlist L1。
- A = LPDDR5 DLDO SV bind 文件 global_dldo_bind.sv 死循环排查（只读检查 2827 行，92 forever + 4 死循环候选 busy-wait/零延时自旋）；verification L1。
- 交付物不同（compile-time bisection localization vs dead-loop scan）。pj=0.014 csa=0。
- A 侧已挂 subtask_id=`wl9i4-sv-deadloop-scan`；D 侧本轮加 subtask_id=`wl9i4-netlist-compile-bisect-localize`+sibling=[DeadLoopScan-001] 完成双向链接。
- D 侧 action: metadata-only（test sha 093d7518 / prompt sha 67c339ef **UNCHANGED**）。

## 验证
- 3 JSON valid + test/prompt sha 双验 UNCHANGED + subtask_id/sibling_cases 正确。
- `scripts/build_jsonl.py --shard D` → 816 case，3 case 仍 IN active（status/retired 字段均无）。
- verdict_D.tsv +3 行 fcntl LOCK_EX（无 @shard-B/C/A note 需求，other-side 双向链接已 pre-existing）。

## 守红线
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden / 题面 / 图。
- 仅 D 侧 metadata-only（subtask_id + sibling_cases）。
- 未碰别 shard case，未 git add *.jsonl，.75 未触（纯本地）。

## 心跳
- LIVE-NL: D review=61/485 · REQ=2(done 1) · OPT=2 · NA=34 · 判分契约-GAP-FIX=7
- DEDUP: D total=139 · done=95 · RETIRE_ONE=38 · SUBTASK_KEEP=55 · pending=55
- AUDIT-SELF: D 128/128 收口
- 📦 体积：TASK=收敛 / MEMORY=达标
- WAITING:0 DEBT:0
