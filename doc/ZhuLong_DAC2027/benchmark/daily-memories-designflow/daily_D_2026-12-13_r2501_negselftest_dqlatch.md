# r2501 · §4.4 negative_selftest 抽查 DqLatchWindowCheckProduce-001 + .75 infra-block r41

**日期**: 2026-12-13
**轮次**: r2501 (shard D)

## 唤醒首查 P0 forge-fix
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → 200 OK
- 返 1 条 case: `EDA-Eval-DesignFlow-SdcUnitPsFix-001` (shard A, pnr_signoff)
- shard==D == 0 → **P0 维持 clear**, 无 forge-fix 动作
- forge_fix_queue_D.tsv 5 行系 12-08 21:00 cron 快照(r2489 已全修回推), TSV 滞后 API 为准

## .75 可达性实测
- eda_flow list_files(dir=/home/t0002965/log) → error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/list_files"
- 第 41 轮连续 infra-block (r2460-r2501)
- 铁律2 记 infra(非能力结论), 造题/non-lite realbin 不可行→降级下轮重试
- r2425 §6 止损维持不造题(新 case 需 .75 ssh 698 机取 trace, 无 .75 无法深读)
- r2496 已交叉验证: 674 非-case deepreads 全属别 shard, D 无可合成积压, 止损正当

## 本轮主产出: §4.4 negative_selftest 抽查
**选 case**: `EDA-Eval-DesignFlow-DqLatchWindowCheckProduce-001`
- active D, domain=waveform, judge_layers=[L1], k=16 (test_rationale 16 条断言)
- check.py 27 assertion-like calls (≥16 declared, well-covered)
- 任务: DQ latch window check — 波形 pair 配对+edge 计数+margin 校验

**执行**:
```
cd benchmarks/EDA-Eval-DesignFlow/reference/EDA-Eval-DesignFlow-DqLatchWindowCheckProduce-001
python3 negative_selftest.py
```
**结果**:
```
{'gold': 'PASS', 'empty_shell.py': 'FAIL', 'print_only.py': 'FAIL', 'hardcode_a.py': 'FAIL'}
NEGATIVE SELFTEST: ALL GOOD (gold PASS, 3 neg FAIL)
```
- GOLD PASS ✓ (solution.py 跑 hidden B 全过)
- 3 neg ALL FAIL distinct reasons ✓ teeth 全保留
- test_rationale 16 条断言 ①-⑯ 清单完整(①zip+py_compile ②B报告status ③pair_count==4 ④配对顺序保留 ⑤total_edges ⑥...)

## 守红线
- 未改 check.py/断言/阈值/条件/prompt/assets/hidden
- 未碰别 shard 文件
- 未 git add *.jsonl
- 纯本地抽查, .75 未触

## 全 D 工作线维持
- DEDUP CLOSED
- AUDIT-SELF CLOSED (128/128)
- anti-hardcode GAP=0 (696)
- CONTRACT P1+P2+P3 done
- LIVE-NL review=570/570 (仅 WaveCmosAvg45-001 待 .75)
