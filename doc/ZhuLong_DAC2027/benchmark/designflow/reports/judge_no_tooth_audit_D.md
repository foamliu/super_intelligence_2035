# D shard 判分无牙 (always-PASS) 契约 bug 审计报告

**日期**: 2026-12-09
**触发**: 2026-11-24 运维令「判分契约修复」(strict contract: 仅 `return True` / `return {'pass':True}` / `return {'ok':True}` 算 PASS)
**严重性**: 🔴 CRITICAL — 违反任务初衷 #2「判分要有牙」。受影响 case 的 `check()` 始终 `return True`，harness 判 PASS，**任何提交都过**（含空壳/只打印期望/删核心逻辑三假）。

## 1. Bug 模式

受影响 case 的 `check()` 末尾为：

```python
        passed = len(failures) == 0   # 或 all(...) 等正确判定
        return True                   # ← BUG: 丢弃 passed，恒返回 True
```

- **harness 侧**: `check(deliverable, workdir)` 返回 `True` → strict contract 判 **PASS** → 判分无牙（任何提交都过）。
- **CLI 侧 (`__main__`)**: 多数 case 做 `ok, fails = check(...)` 解包一个 bool → `TypeError` 崩溃 → CLI 恒报 FAIL（假象，非真实判分）。`negative_selftest.py` 因此「假性通过」(negs 因崩溃而 FAIL)，但 distinct-label 检查为 0 → selftest 实为 FAIL。

## 2. 修复手法（非侵入，契约合规，保留 CLI 细节）

1. `def check(...)` → `def _check_impl(...)`（原逻辑一字不动）
2. 末尾 `return True` → `return passed, <failures|assertions>`（返回二元组）
3. 新增 harness 入口 `def check(deliverable, workdir=None): return _check_impl(deliverable, workdir)[0]`（返回 bool，契约合规）
4. `__main__` 中 `check(...)` → `_check_impl(...)`（保留解包 + 失败明细打印，negative_selftest 恢复有效）

**只改返回值形状，不改断言逻辑/条数/严格度**（符合 2026-11-24 契约令）。

## 3. 本轮已修复（3 条，均 waveform 域，已 e2e 自验）

| case_id | domain | k | 修复 | 自验 |
|---|---|---|---|---|
| EDA-Eval-DesignFlow-Wr2dqEdgeMeas-001 | waveform | 15 | return True→return passed,failures + check() wrapper + _check_impl | neg_selftest PASS (8 negs FAIL, 6 distinct labels) / ref PASS 15/15 / SKIP_RUN=1 deploy clean / sha8=1b4c35df |
| EDA-Eval-DesignFlow-Wr4thCkMeas-001 | waveform | 14 | 同上 | neg_selftest PASS (8 negs FAIL) / ref PASS 14/14 / SKIP_RUN=1 deploy clean / sha8=505d9f2d |
| EDA-Eval-DesignFlow-WaveformEdgeDiffStat-001 | waveform | 12 | return True→return passed,assertions + check() wrapper + _check_impl | neg_selftest PASS (3 negs FAIL, intended letters) / ref passed=True 12/12 / SKIP_RUN=1 deploy clean / sha8=f50ea9f4 |

## 4. 待修嫌疑清单（47 条，需逐条核验后同法修复）

扫描判据（精确）: 无 `_check_static_impl`（非 LIVE-UPGRADED）+ 有 `passed =` 赋值 + 有 bare `return True` + 无 `return passed`。

⚠️ 注意：扫描为**嫌疑**，非确诊。部分 case 的 bare `return True` 可能在 helper 而非 `check()` 末尾。**每条修复前必须读 `check()` 末尾确认** `return True` 是其最终返回。优先级：waveform（§7.4 红线域）> analog_context > schematic_netlist；k 已知且 ≥12 的优先。

| # | case_id | domain | k_check | 备注 |
|---|---|---|---|---|
| 1 | EDA-Eval-DesignFlow-BitlinePrechargeRootCauseQA-001 | waveform | ? | 红线域 |
| 2 | EDA-Eval-DesignFlow-FsdbHierFaninTrace-001 | waveform | ? | 红线域 |
| 3 | EDA-Eval-DesignFlow-SimFailDiagnose-001 | waveform | ? | 红线域 |
| 4 | EDA-Eval-DesignFlow-WaveCmosAvg45-001 | waveform | ? | 红线域 |
| 5 | EDA-Eval-DesignFlow-WvFsdbReaderV2Gen-001 | waveform | 14 | 红线域 |
| 6 | EDA-Eval-DesignFlow-WvLdqPadShiftCmp-001 | waveform | ? | 红线域 |
| 7 | EDA-Eval-DesignFlow-CapPropsCalc-001 | analog_context | ? | |
| 8 | EDA-Eval-DesignFlow-IddLeakRank-001 | analog_context | ? | |
| 9 | EDA-Eval-DesignFlow-InstFuncDiagFix-001 | analog_context | ? | |
| 10 | EDA-Eval-DesignFlow-Itf2CsvConvert-001 | analog_context | ? | |
| 11 | EDA-Eval-DesignFlow-OtaSimReport-001 | analog_context | ? | |
| 12 | EDA-Eval-DesignFlow-PexNodeCapExtract-001 | analog_context | ? | |
| 13 | EDA-Eval-DesignFlow-PowerSupplyHierInventory-001 | analog_context | ? | |
| 14 | EDA-Eval-DesignFlow-ScriptCatalogQA-001 | analog_context | ? | __main__ unpack |
| 15 | EDA-Eval-DesignFlow-SimFailTimeoutDiagQA-001 | analog_context | ? | |
| 16 | EDA-Eval-DesignFlow-SpfRccShieldDiff-001 | analog_context | ? | |
| 17 | EDA-Eval-DesignFlow-SvFmonitorFmtDiagQA-001 | analog_context | ? | |
| 18 | EDA-Eval-DesignFlow-SvdbSignalSummary-001 | analog_context | ? | |
| 19 | EDA-Eval-DesignFlow-VamCosimEnvBuild-001 | schematic_netlist | 15 | __main__ unpack |
| 20 | EDA-Eval-DesignFlow-CdlXistorAudit-001 | schematic_netlist | ? | |
| 21 | EDA-Eval-DesignFlow-CompressNetlistToggle-001 | schematic_netlist | ? | |
| 22 | EDA-Eval-DesignFlow-DecqaRwaBusCount-001 | schematic_netlist | ? | |
| 23 | EDA-Eval-DesignFlow-DspfRcNetAnalyzeProduce-001 | schematic_netlist | 16 | |
| 24 | EDA-Eval-DesignFlow-LatchFFExtract-001 | schematic_netlist | ? | |
| 25 | EDA-Eval-DesignFlow-Lp6CfgFormatConvertProduce-001 | schematic_netlist | 13 | |
| 26 | EDA-Eval-DesignFlow-Mt0TimingWindowCheckProduce-001 | schematic_netlist | ? | |
| 27 | EDA-Eval-DesignFlow-NetlistCellReplace-001 | schematic_netlist | ? | |
| 28 | EDA-Eval-DesignFlow-NetlistCsvExtract-001 | schematic_netlist | ? | |
| 29 | EDA-Eval-DesignFlow-NetlistPortClean-001 | schematic_netlist | ? | |
| 30 | EDA-Eval-DesignFlow-NetlistSimSubmitProduce-001 | schematic_netlist | 12 | |
| 31 | EDA-Eval-DesignFlow-NetlistSvPair-001 | schematic_netlist | ? | |
| 32 | EDA-Eval-DesignFlow-PatternParamAudit-001 | schematic_netlist | ? | |
| 33 | EDA-Eval-DesignFlow-PromptRuleInhPrefixFixQA-001 | schematic_netlist | ? | |
| 34 | EDA-Eval-DesignFlow-PwrSpVSrcBitExpand-001 | schematic_netlist | ? | |
| 35 | EDA-Eval-DesignFlow-PyAetherPortPerfDiagQA-001 | schematic_netlist | ? | |
| 36 | EDA-Eval-DesignFlow-RailMapMissingAudit-001 | schematic_netlist | 14 | |
| 37 | EDA-Eval-DesignFlow-RcNetResistanceCalc-001 | schematic_netlist | ? | |
| 38 | EDA-Eval-DesignFlow-RcVizTool-001 | schematic_netlist | 15 | |
| 39 | EDA-Eval-DesignFlow-SPFResistorLayerDiffQA-001 | schematic_netlist | ? | |
| 40 | EDA-Eval-DesignFlow-SenseAmpBuild-001 | schematic_netlist | ? | |
| 41 | EDA-Eval-DesignFlow-SpPathRewriteProduce-001 | schematic_netlist | ? | |
| 42 | EDA-Eval-DesignFlow-SpiceMeasGroupExpand-001 | schematic_netlist | ? | |
| 43 | EDA-Eval-DesignFlow-SpiceMeasInject-001 | schematic_netlist | ? | |
| 44 | EDA-Eval-DesignFlow-TscodecompTruthTable-001 | schematic_netlist | ? | |
| 45 | EDA-Eval-DesignFlow-ValidateInputsNetlistCheckProduce-001 | schematic_netlist | ? | |
| 46 | EDA-Eval-DesignFlow-VdleqCellHierExtract-001 | schematic_netlist | ? | |
| 47 | EDA-Eval-DesignFlow-SpSweepDeckGen-001 | spice_sim | ? | |

## 5. 复现命令（任一嫌疑 case）

```bash
cd /nasdata/app.e0031982/code/EDA-Flow-Bench/benchmarks/EDA-Eval-DesignFlow
# 确认 bug: 看 check() 末尾是否 'return True' 而非 'return passed'
python3 -c "
import json,re
cid='<case_id>'
d=json.load(open('cases/D/%s.json'%cid))
t=d['test']
lines=t.split(chr(10))
for i,l in enumerate(lines):
    if re.match(r'def check\(',l): print('def check @',i+1)
    if re.match(r'^\s*passed\s*=',l): print('passed= @',i+1,l)
    if re.match(r'^\s*return True\s*$',l): print('return True @',i+1,l)
"
# 修后自验
cd reference/<case_id>
python3 negative_selftest.py   # 期望 NEG_SELFTEST PASS (negs FAIL, distinct labels ≥2)
python3 check.py <ref_submit>.zip <asset_workdir>  # 期望 PASS k/k
```

## 6. 节奏

- 本轮（r2403）: 修 3 waveform 已确认 case + 本报告。
- 后续轮: 每轮抽 3-5 条（waveform 优先），逐条读 check() 末尾确认 → 同法修复 → neg_selftest + ref 自验 → 同步 JSON+sha8 → 累计至 47 条清零。
- 修复不与 non-Lite 三分类冲突（契约修复是判分底线，优先于 L2.live 升级）。
