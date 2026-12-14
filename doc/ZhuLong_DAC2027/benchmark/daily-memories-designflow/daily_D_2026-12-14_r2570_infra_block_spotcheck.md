# r2570 · 2026-12-14 · shard D · infra-block 心跳轮 + §4.4 offline spot-check

## P0 forge-fix（最高优先）
- `GET http://10.251.36.15:8890/api/fixing` header `Authorization: Bearer forge-agent-2026`
- 返回 `{"cases":[]}` —— **全清**（含 shard D=0）。
- shard D P0 维持 clear（自 r2449 起持续）。

## .75 可达性判据（AGENTS.md §2）
- 亲测 `eda_flow.list_files({dir:"/home/t0002965/log"})` → 600s timeout @ `http://10.129.32.75:8670/v1/list_files`。
- 判定：`.75` infra-block **r109**（自 r2462 起持续，EDA sandbox 后端 wedge）。
- 按铁律 2 记 `infra`，**非能力结论**，本轮降级跳过需 .75 的工作（fetch messages.json / scan summary.tsv / 实跑 sim），下轮重试。
- 池口径维持 r2562 纠正：mc≥10 池并未枯竭，而是因 .75 infra-block 不可达（summary.tsv 在 .75 上）。

## §4.4 offline spot-check：NetlistSimFlowGenProduce-001
case: `benchmarks/EDA-Eval-DesignFlow/reference/EDA-Eval-DesignFlow-NetlistSimFlowGenProduce-001/`

### negative_selftest（3 neg）
```
empty.py:         FAIL (expected)
print_only.py:    FAIL (expected)
core_removed.py:  FAIL (expected)
NEGATIVE_SELFTEST_PASS: all 3 negatives correctly FAIL check()
```

### gold / reference solution
- `netlist_sim_flow_gen.py` 打 submit.zip → `check.py` → `ALL_PASS: 10/10 assertions passed (a-j)` ✓

### hardcode_a v2（调全 pyAether API 但 bake A's ANA_LIB/AMP_TOP）
- 构造一个 generator：读 spec 但把 A 的 lib/cell 硬编码进 gen_script.py（调全 emyInitAether/aeOpenDesign/aeGetCurDesign/mdeGetCurrentLibCellView/dmExportNetlist/seGuiShowNetlist/seGuiRunSimulation）。
- 结果：**FAIL @ assertion (f)** —— `B design lib='DRV_LIB' not found in gen_script.py`。
- 即 anti-hardcode (h) 防线在 (f) 之前先命中（(f) 要求 B 值出现，hardcode_a 没传播 B 值 → FAIL）。anti-hardcode 防线实测有效。

### A/B 结构性相交核验
- spec_a: `{lib:ANA_LIB, cell:AMP_TOP, view:schematic, simulator:finesim, steps:[init,open,verify,netlist,show,run,report], switches:{run_sim:true,show_netlist:true}, init_mode:-adv}`
- spec_b: `{lib:DRV_LIB, cell:OSC_CORE, view:schematic, simulator:hspice, steps:[init,open,verify,netlist,run,report], switches:{run_sim:true,show_netlist:false}, init_mode:-default}`
- 6 维全异（lib/cell/simulator/steps/switches/init_mode），非只换文件名。✓

### 判定
**ROBUST** —— gold PASS、3 neg 全 FAIL、hardcode_a FAIL、A/B 结构性相交、10 断言（a-j）独立可失败。

## 全 D 工作线状态（维持）
- DEDUP：CLOSED
- anti-hardcode：GAP=0（696 case，REVIEW 0 open）
- CONTRACT：P1+P2+P3 done
- LIVE-NL：570/570（仅 WaveCmosAvg45-001 待 .75 waveview）
- AUDIT-SELF：121/121 Lite-500 D 审完

## 本轮产出
- 无新 case / 无 D 代码变更（infra-block，§4.4 spot-check 为只读核验）。
- 体积：TASK=42KB（只读）/ MEMORY=~31.4KB 达标。

## 下一轮
- 继续 .75 可达性自测；恢复后从 2 条 claimed(mpxww/a3ff8) 取 messages.json 合成。
