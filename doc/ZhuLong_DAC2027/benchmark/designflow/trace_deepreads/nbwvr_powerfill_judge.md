# Deepread: nbwvr — cuij PowerFill skill session

- slug: `1796113980265_nbwvr` user `cuij` host `hfeg0pkn002` mc 323
- agent: lead (deepseek-v41-flash-eda), 369 msgs, 2026-12-01
- domain: pg_layout (power-metal fill / widen — PowerFill)
- trace_source: cuij / hfeg0pkn002 / 1796113980265_nbwvr.messages.json / mc323

## 用户意图
cuij 维护一个 PowerFill skill（`/home/cuij/rules/skills/aether_powerfill_runner/`，后改名 `cxmt_cad_runPowerFill`），把 Aether 的 power-metal fill/widen 工具（`genPowerFill.py` tkinter GUI）变成"设参数 + 一次调用 + 按谓词验证"的无 GUI 流程。session 里他：注册 skill 到 `~/.cline/skills/`、给参数 Q1-Q4（StrmInLib=cuij_powerfill / Convert=1 / Power Name="VCC! VSS!" / Speed Mode=16）跑 test_20261128 与 test_20261201、加 "POWER FILL Agent" 关键字触发词、加跑完提示词、再跑一遍。

## Skill 核心：Step 3 判据表（predicate by predicate）+ 新鲜度闸门
PowerFill 不看"GDS 产出了"，逐条 grep 源码硬编码的谓词串：

| Step | 成功谓词（verbatim） | 失败/位置 |
|---|---|---|
| Stream out | Aether: `Messages:        0 errors,` / Virtuoso: `Translation completed. '0' error(s)` | strmOut.log |
| Short check | `^ERROR` 缺席；`DRC RuleCheck <name> COMPLETED. Number of Results = 0` | run_short.log |
| Short circuit | `WARNING: Short circuit. Label A ... Label B` 缺席（源码 exit(1)） | run_short.log |
| Power fill DRC | `DRC RuleCheck OUT1 COMPLETED` | run.log |
| Clip（BlockName 设了才查） | `Cell count` 出现且 >1，否则 `Block Cell ... appear at topcell less one time` | run_tcl.log |
| Stream in | Aether: `Messages:        0 errors` 且非 `Empty library` / Virtuoso: `Translation completed. '0' error(s)` 且非 `The input Stream/GDSII file is empty...` | strmIn.log |
| pcell conversion | `cxmt_layout_convertYlayerToPcell` completed 且 `<cell>_output_summary.log` 非空 | convertYlayerToPcell.log |
| FastXOR | `SUMMARY REPORT FILE = ` hit xor.log；`xor.rule.summary` **无 via-layer diff**：`grep -iE "^RULECHECK (V[12]A|[CV][T12345]).drawing.*TOTAL Result Count = [1-9]"` 返回空 | fastxor/xor.log, xor.rule.summary |
| Empty metal | grep run.log：`M<n>_<power> (HIER TYP=1 CFG=1 HGC=0 FGC=0` 命中=该层**未生成** | run.log |
| Overall | `[INFO] Power fill finished, check lib-><lib>, cell-><cell>` (Aether) | — |

**新鲜度闸门（核心反坑）**：同一 cell 跑两次时 runDir 不清理，旧 `xor.rule.summary` 会让 FastXOR 行假 PASS。判据：T0 = `strmOut.log` mtime；每个被 grep 的产物须 `mtime > T0`（严格大于）。不新鲜 = 未验证 ≠ PASS。只有 `fastxor/xor.log` 和 `xor.rule.summary` 都新于 T0，FastXOR 行才作数。

**via-layer vs metal/y-layer**：metal(M1-M5) 和 y-layer(y0/y3-y9) 的 XOR 差异是**期望且正确**的（powerfill 改金属、pcell 转换消耗 y mark）；只有 **via-layer**(V1A/V2A/CT1-5/VT1-5) 非零才是真失败。

## 真实判据输出（MSG 160，2026-12-01 test_20261128 run，全 PASS）
- T0 之后产物：fastxor/ 17:01、convertYlayerToPcell.log 17:01、output_summary 5040B 17:01:01、strmIn.log 17:00 —— 全新于 strmOut
- strmOut: `Messages:        0 errors, 9 warnings`
- run_short: ^ERROR=0, Short circuit=0, 10 rules (M1-M5 × NET/TR) all `Number of Results = 0`
- run.log: `DRC RuleCheck OUT1 COMPLETED. Number of Results = 0 (0)`
- strmIn: `Messages:        0 errors, 18 warnings`, Empty library=0
- convertYlayerToPcell: `Succeeded: Finished organizing\ncomplete in 12.10 seconds`
- FastXOR: `SUMMARY REPORT FILE =` hit=1; via-layer diff=(none) PASS; metal M1=16/M2=18/M3=21/M4=15/M5=8; y: y0=11/y3=58/y4=66/y5=62/y6=21/y8=1/y9=2
- empty metal: M3_VCC / M4_VCC / M5_VCC / M5_VSS (HGC=0 FGC=0)
- result: test_20261128_auto_pgfill/layout/layout.oa 48092 bytes 17:01:16

## 抽离的离线可判分子任务
**PowerFill run judge**：把一次 powerfill run 的产物（日志内容 + 文件 mtime + 参数）喂给分析器 `judge_powerfill_run(artifacts, mtimes, params)->dict`，离线应用 Step 3 谓词表 + 新鲜度闸门，返回结构化判决（逐 step status + freshness + via_layer_diffs + empty_metal_layers + overall_pass）。SUT 须正确处理：双 backend 串差异、convert=0 时 pcell/fastxor skip、block_name 缺席时 clip skip、stale fastxor 降级为 fail（新鲜度闸门）、via-layer 与 metal/y-layer 的区分。

A=真实 test_20261128 aether convert=1 全 PASS；B=hidden 失败 run（short circuit + stale fastxor 带 via diff）；B2=hidden virtuoso convert=0 + block_name clip 全 PASS。A≠B≠B2 反硬编。
