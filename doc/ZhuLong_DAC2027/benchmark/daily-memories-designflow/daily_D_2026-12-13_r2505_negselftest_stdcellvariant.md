# daily_D 2026-12-13 r2505 — §4.4 negative_selftest 抽查 StdcellVariantSpecExtract-001 + .75 infra-block r45

## 唤醒首查（P0 forge-fix）
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 200
- 返回 1 条 case: `EDA-Eval-DesignFlow-SdcUnitPsFix-001` shard=A domain=pnr_signoff, revise 2026-12-11 06:01
- shard=='D' 条数 = 0 → **P0 维持 clear**, 无 forge-fix 动作
- TSV `designflow/forge_fix_queue_D.tsv` 残留 5 行 2026-12-08 stale（r2448 已修完回推 forge, 以 API 实时为准）

## .75 可达性实测（AGENTS.md §2 判据）
- `tools["eda_flow"].list_files({dir:"/home/t0002965/log"})` dt=133s
- error_log: `timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/list_files`
- **第 45 轮连续 infra-block** (r2460-r2505)，铁律 2 记 infra（非能力结论）
- 影响：造题（需 .75 ssh 698 机取 trace）/ non-lite realbin / L2.live 验证 不可行 → 降级下轮重试
- r2425 §6 止损维持不造题（r2496 已交叉验证 674 非-case deepreads 全属别 shard, D 无可合成积压, 止损正当）

## 本轮主产出：§4.4 negative_selftest 抽查
- 目标：`EDA-Eval-DesignFlow-StdcellVariantSpecExtract-001`
  - active D, domain=schematic_netlist, judge_layers=[L1, L2.live], k=19
  - trace jiashengz@hfeg0pkn004 mc=540
  - real_task_summary: 用 stdcell-from-netlist skill 在 Aether/pyAether 中按网表+placement guide 在 R1ba1 库逐 cell 构建 schematic/symbol, 固化变体 W/L 提取(wp/lp 静默失败坑)
- `reference/EDA-Eval-DesignFlow-StdcellVariantSpecExtract-001/negative_selftest.py` 运行结果：

```
=== Reference ===
  result: PASS (rc=0)
=== negative_empty (expect FAIL @ c) ===         → rc=1, first-fail=c   ✓
=== negative_core_deleted (expect FAIL @ d) ===  → rc=1, first-fail=d   ✓
=== negative_no_default (expect FAIL @ h) ===    → rc=1, first-fail=h   ✓
=== negative_no_normalize (expect FAIL @ j) ===  → rc=1, first-fail=j   ✓
=== negative_print_only (expect FAIL @ k) ===    → rc=1, first-fail=k   ✓
=== negative_hardcode_a (expect FAIL @ l) ===    → rc=1, first-fail=l   ✓
All tests passed: ref PASS + 6 negatives FAIL with distinct first-fail labels ['c', 'd', 'h', 'j', 'k', 'l']
```

- 结论：GOLD ref solve.py PASS + 6 static negatives ALL FAIL w/ distinct first-failing cond → **teeth 全保留 ✓**
- 第 7 neg `live_neg_ab_memorize.py` 为 live 层，需 .75 infra-block 静态自测排除，符合设计（同 Fo3InvChain 模式）
- test_rationale 19 条断言 ①-⑲ 清单完整（①submit.zip 可解含 parse_stdcell_lib.py+report_A.json ②py_compile ③解析器在 netlist_A exit0+report valid+cell 集合匹配 …）

## 守红线
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden
- 未碰别 shard 文件
- 未 `git add *.jsonl`

## 全 D 工作线状态
- DEDUP: CLOSED
- AUDIT-SELF: CLOSED (128/128)
- anti-hardcode: GAP=0 (696)
- CONTRACT: P1+P2+P3 done
- LIVE-NL: review=570/570（仅 WaveCmosAvg45-001 待 .75）

## 体积
- TASK=42KB（只读超红线不可改）/ MEMORY=31KB（达标）
