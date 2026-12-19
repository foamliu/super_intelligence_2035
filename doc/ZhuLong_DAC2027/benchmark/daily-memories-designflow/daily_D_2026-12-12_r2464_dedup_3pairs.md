# r2464 — DEDUP case 级去重裁决 3 对轮 (2026-11-30 用户令, 2026-12-12)

## 唤醒首查 (P0 forge-fix)
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) 返 1 条 case 全 shard A
  (SdcUnitPsFix-001 pnr_signoff), `shard=='D'==0` → **P0 维持 clear**, 无 forge-fix 动作。
  (TSV 5 行 12-08 旧 r2410-r2418b 已修完 pending; API 为准。)

## .75 infra-block (铁律2 记 infra 非能力结论)
- `eda_flow list_files("/")` timeout 600s @8670 (同 r2460-r2463, 第 5 轮连续)。
- 影响: 造题需 .75 scp messages.json deepread 不可行 → 降级跳过造题主线下轮重试;
  L2.live real-run 不可行。r2425 §6 止损维持 (mc≥5 fresh 池饱和不造题)。
- 判据: .75 可达性看 eda_flow MCP (§2), 当前 infra-block 记 infra, 不写成能力结论。

## 并发避碰
- 工作树 EDA-Flow-Bench: cases/D clean (M 文件均他域 A/C + build jsonl);
  super_intelligence_2035: M 文件均他域 A (MEMORY_A/ARCHIVE_A/daily_A) + untracked 非本 shard。
- 共享 D TSV mtime 稳定 (verdict_D 11:34 / nonlite 10:04 / trace_ledger_D 昨 17:14), 选 DEDUP 纯本地无 .75。

## 重算 truly pending
- D-relevant pairs 139, verdicts 已录 97 → truly pending 53 (全 SAME_TRACE_SUBTASK, csa=0, frozenset 无序匹配)。
- 按 verdict_hint 优先级 + pj 降序选 top 3。

## 本轮 3 对裁决

### P1 dedup-r2464-1: CmlDividerSweepTbGen-001(B/spice_sim) ↔ CmlDivSwingVarSizingQA-001(D/analog_context) → SUBTASK_KEEP
- 同 session 1794481033621_h3vpf (joeyl@hfeg0pkn004=10.129.2.13 mc131) 但**不同子任务**:
  - B-shard CmlDividerSweepTbGen-001 (spice_sim L1+L2.live k=14) = SWING×Vref 5-corner 扫描 **TB 生成器**
    (write run_swvref.py gen 12 sweep TBs, real hspice)。
  - D-shard CmlDivSwingVarSizingQA-001 (analog_context L1 k=16) = sizing **Q&A**「有办法细调管子尺寸
    减小 swing varation 吗」analysis from handoff + 5corner_swing。
- 不同交付物 (sweep TB files vs sizing analysis JSON)。pj=0.067 csa=0。
- B-side 已挂 subtask_id=h3vpf-cml-divider-sweep-tbgen + sibling=[CmlDivSwingVarSizingQA-001];
  D-side 本轮加 subtask_id=h3vpf-cml-div-swing-var-sizing-qa + sibling=[CmlDividerSweepTbGen-001] 完成双向链接。
- D-side action: metadata-only (test sha 48ac0ab3 UNCHANGED)。

### P2 dedup-r2464-2: Lp6CfgFormatConvert-001(A/verification) ↔ Lp6CfgFormatConvertProduce-001(D/schematic_netlist) → RETIRE_ONE retire D
- **TRUE DUP** (scan mis-tag SUBTASK, pj=0.064)。同 trace 1794885045965_6f9zc mike, **byte-identical**
  用户原话「想把这个目录下的.cfg改成当前lpvecgen脚本适应的模式」。
- 两 case 均=convert_cfg.py 把旧 8 列逗号 cfg 转新 8 列空格 cfg 格式。
- A-side A/Lp6CfgFormatConvert-001 (verification L1 k=20) **更强**: 更丰富的真实 config 目录树转换
  (7 .cfg.new / MCP dual-width x24 / cov_ 子目录 / NoBnk 注释保留 / 幂等 2nd-run hash match / anti-hardcode A-only token)
  且**域正确** (verification, 这是 finesim sim-cfg 维护非 netlist)。
- D-side Lp6CfgFormatConvertProduce-001 (schematic_netlist L1 k=13) 更弱 (简化 R1-R8 reimpl) + **域错误**
  (schematic_netlist 标在一个 verification 任务上)。
- **RETIRE_ONE retire D** (mine, nonlite) EXECUTED metadata.status=retired r2464。
  build_jsonl D 815→814 confirmed, A kept。均 nonlite 无 Lite-500, 无退一补一。
- metadata-only: test sha 535d57a6 UNCHANGED, prompt/assets/hidden UNCHANGED。

### P3 dedup-r2464-3: PinPrefixIncrRename-001(C/layout_aether) ↔ BatchPinPrefixInc-001(D/schematic_netlist) → SUBTASK_KEEP
- 同 session 1795253044250_ab6ck (joeyli@mc301) 但**不同交付物侧重**:
  - C-shard PinPrefixIncrRename-001 (layout_aether L1) = pyAether py3 **3 层** (rename_plan 纯逻辑 given
    prefix/delta/suffix/num_digits + pyAether run() glue aeGetCurDesign/emyCdbaNS/terminals + F7 hotkey 绑定)。
  - D-shard BatchPinPrefixInc-001 (schematic_netlist L1 k=16) = **离线** batch_rename_pins.py 带
    auto-inference of leading/number_width/suffix from pin names + group-consistency validation + rename plan JSON。
- 不同侧重 (EDA integration+hotkey vs auto-inference+validation algorithm)。pj=0.063 csa=0。
- C-side 已挂 subtask_id=ab6ck-pin-prefix-incr-rename + sibling=[BatchPinPrefixInc-001] (C-shard 既裁决 KEEP);
  D-side 本轮加 subtask_id=ab6ck-batch-pin-prefix-inc + sibling=[PinPrefixIncrRename-001] 完成双向链接。
- D-side action: metadata-only (test sha e54be032 UNCHANGED)。

## 验证
- 3 JSON valid + test sha 双验 UNCHANGED (48ac0ab3 / 535d57a6 / e54be032)。
- build_jsonl D 815→814 (retired Lp6CfgFormatConvertProduce 排除 confirmed)。
- verdict_D.tsv +3 行 fcntl LOCK_EX (dedup-r2464-1/2/3), 总 97→100。
- live_eval_changes.tsv +1 行 (RETIRE 口径变更, fcntl LOCK_EX)。

## 守红线
- 仅 D 侧 metadata-only (subtask_id/sibling/status/retired_reason), 未改 check.py/断言/阈值/条件/prompt/assets/hidden/题面/图。
- 未碰别 shard case (只读 A/B/C case JSON+check.py 裁决, 未修改)。
- 未 git add *.jsonl (build 产物)。
- .75 未触 (纯本地 DEDUP)。

## 心跳更新
- DEDUP: D total=139 · done=100 · RETIRE_ONE=42 · SUBTASK_KEEP=57 · pending=50
- LIVE-NL / AUDIT-SELF / CONTRACT 维持。
- WAITING: 0 · DEBT: 0
