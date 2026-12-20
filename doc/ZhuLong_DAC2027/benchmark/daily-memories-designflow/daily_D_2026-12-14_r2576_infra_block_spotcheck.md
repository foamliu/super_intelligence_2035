# daily_D r2576 · 2026-12-14 · infra-block 心跳轮 + §4.4 offline spot-check

## P0 forge-fix（最高优先）
- `GET http://10.251.36.15:8890/api/fixing` HTTP 200，返 `cases=[9 条]`，**全部 shard A**（VirtuosoToolLocator / WlMonitorLogicViewAnalyze 等）。
- **shard D P0=0 维持 clear**（以 API 为准，自 r2449 起持续）。本轮无需修。

## .75 可达性（铁律 2）
- `eda_flow.open_session` 亲测：133s 返回，`error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"`。
- 判定：**.75 infra-block r115**（EDA sandbox 后端 :8670 wedge，自 r2462 起持续）。
- 铁律 2：记 `infra`，**非能力结论**。.75 本身可达性只看 eda_flow MCP，ssh/ping 不算。本轮因 infra-block 无法做 sim 真跑 / .75 fetch messages.json / scan summary.tsv。
- 影响：2 条 claimed（mpxww/a3ff8）无 deepread 笔记，需 .75 fetch messages.json → 本轮仍无法合成；WaveCmosAvg45-001 待 .75 waveview → 继续挂起。

## §4.4 offline spot-check：AnalogGroupRoleInfer-001（schematic_netlist）
- **case**：`cases/D/EDA-Eval-DesignFlow-AnalogGroupRoleInfer-001.json`，domain=schematic_netlist，metadata.judge_layers=['L1']（合规）。
- **check.py**：16 条独立条件 a-p，`return True` 收口（判分契约合规）。
- **gold check()**：`reference_submit.zip` → **CHECK PASS** ✓
- **negative_selftest**：5 neg 全 FAIL，**distinct first-fail**：
  - empty_shell → FAIL @ cond b（B-run 不产文件）
  - hardcode_a → FAIL @ cond d（cell_name=VwlpRefAmpIP≠MILLER_B，硬编码 A 答案在 B 上露馅）
  - print_expected → FAIL @ cond i（match_flag 群 <2 members）
  - ref_core_deleted → FAIL @ cond g（group dict 缺字段）
  - naive_stub → FAIL @ cond h（group.type 非法枚举）
  - reference → PASS ✓
  - **ALL NEGATIVES FAIL CORRECTLY, REF PASSES**
- **§4.9 三假**：print_expected(print_only) / ref_core_deleted(core_deleted) / hardcode_a → **全 FAIL** ✓
- **anti-hardcode (n)**：A-run cross-check（A-run cell_name==VwlpRefAmpIP 验候选能泛化到 A）+ A_LITERALS 源码泄漏检测（13 个 A 专属字面量）。hardcode_a 在 (d) 先被 B 判分打掉（B 期望 MILLER_B），(n) 是第二道闸。✓
- **check 只判 B/B2**：b-m/o/p 全在 B/B2 上，(n) 跑 A 仅作 anti-hardcode 守卫，不作判分。✓
- **A/B/B2 结构性不相交**：A=si_A.sp(cell VwlpRefAmpIP) / B=si_B.sp(cell MILLER_B, 5 groups, 9 devices) / B2=si_B2.sp(cell FCASCODE_B2, 3 groups, 0 dummy)。不同 cell / 不同 group 数 / 不同 device 数。✓
- **test_rationale k=16** 对齐 check() 16 条 a-p。✓
- **结论**：ROBUST，**check.py 零改**，无需修。EDA-Flow-Bench 零改（纯 spot-check）。

## 全 D 工作线体检
- DEDUP：CLOSED
- anti-hardcode：GAP=0（696 audited，REVIEW 0 open）
- CONTRACT：P1+P2+P3 done
- LIVE-NL：570/570 reviewed（仅 WaveCmosAvg45-001 待 .75 waveview）
- AUDIT-SELF：121/121 Lite-500 D 审完

## 收尾
- MEMORY_D：心跳 r2575→r2576，流水追加。
- EDA-Flow-Bench：零改（纯 spot-check，无 case 改动）。
- 双仓提交：super_intelligence_2035 main（MEMORY + daily）。
- WAITING: 0
