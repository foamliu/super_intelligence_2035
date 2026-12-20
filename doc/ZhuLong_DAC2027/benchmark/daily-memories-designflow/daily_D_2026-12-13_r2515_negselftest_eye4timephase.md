# r2515 — §4.4 抽查 Eye4TimePhaseMeasureProduce-001 + .75 infra-block r55

**日期**: 2026-12-13
**shard**: D (netlist_wave)
**主产出**: §4.4 negative_selftest 抽查 Eye4TimePhaseMeasureProduce-001 → GAP=0 健康

## P0 forge-fix 复核

唤醒首查 `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026):
- 返回 1 条: `EDA-Eval-DesignFlow-SdcUnitPsFix-001` (shard=A, domain=pnr_signoff, revise 2026-12-11 06:01)
- **shard==D==0 → P0 维持 clear**, 无 forge-fix 动作
- TSV `forge_fix_queue_D.tsv` 5 条是 12-08 cron 快照(r2448 已修完回推 forge), 以 API 为准(TSV 滞后)

## .75 可达性实测 (铁律2 infra 记录)

```
eda_flow open_session(task_id=reach, eval_id=reach-d-r2515)
→ 133s 后返 error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"
```

第 55 轮连续 infra-block (r2460-r2515)。铁律2 记 infra(非能力结论):
- 造题/non-lite realbin/WaveCmosAvg45 L2.live 不可行 → 降级下轮重试
- r2425 §6 止损维持不造题(新 case 需 .75 ssh 698 机取 trace; r2496 交叉验证 674 非-case deepreads 全属别 shard, D 无可合成积压, 止损正当)

## 本轮主产出: §4.4 抽查 Eye4TimePhaseMeasureProduce-001

**case**: `EDA-Eval-DesignFlow-Eye4TimePhaseMeasureProduce-001`
- domain: waveform, judge_layers=[L1], status=active
- trace: chengk / hfeg0pkn001 / mc=73 (trace vou9a, msg37: "ui=3e-9 时测量的四个时间应该都小于这个值")
- 任务: 用户 chengk 的眼图 4 相位时间测量 spec — phase=fmod(t_abs,ui) 折叠到眼图相位域, t1=min ref-FALL phase, t2=first base-RISE phase>t1, t3=max ref-FALL phase, t4=first base-FALL phase>t3, 全 <ui 验收, ref-RISE/base-CROSS 为 decoy 忽略, 记 t1/t3 source_abs 证 fmod 应用

### 判分体检

| 项 | 结果 |
|---|---|
| reference/check.py sha | eff60c902345 (9247B) — test field 为 shim import 模式 (df951314ff21, 362B, `from check import check as _check`) |
| judge_layers | [L1] 一致 ✓ |
| 独立条件数 | 12 (assertion 1-12) |
| test_rationale k | 12 == check 独立条件数 12 ✓ |

### hidden B anti-hardcode 设计

| 输入 | A (SUT 可见) | B (hidden, check 只跑 B) |
|---|---|---|
| edges signal | rdecctoctrli, drecc1 | drectli, drecc2 |
| ui | 3.0 | 2.5 |
| vref | 0.45 | 0.40 |
| edge rows | 19 | 16 |
| abs-time 范围 | 15-19 ns | 0.2-8 ns |
| signal 名交集 | ∅ (token-disjoint) ✓ | |

**注入 logic traps**:
1. fmod trap: t1 来自 largest-abs ref-FALL (8.005ns), t3 来自 smallest-abs (0.60ns) → 非 fmod 的 min-abs/max-abs 选择器双错
2. first-greater selection trap: base-RISE phases [0.2,1.5,2.1] → t2=1.5 严格内点; base-FALL [0.4,1.9,2.3] → t4=1.9 严格内点 → max/min 选择器 FAIL

### negative_selftest

3 fakes 全 FAIL (rc=1), distinct:
- `fake_print_only.py` → FAIL (correct)
- `fake_core_deleted.py` → FAIL (correct)
- `fake_hardcode_a.py` → FAIL (correct) — 被 cond 12 (t1_source_abs/t3_source_abs 比对 gold) 捕获: 硬编码 A 的 source_abs (15.663/18.705) 在 B 上 (8.005/0.60) FAIL

§4.9 三假 (print_only/core_deleted/hardcode_a) trio 全 FAIL ✓

### REF solve 验证

`reference/solve.py` + tcl(含 sx_create_eye/sx_create_scan/sx_fetch_x) 打包 submit.zip → check.py:
```
CHECK PASS  (12/12 assertions ok)
```

### SKIP_RUN=1 deploy

`SKIP_RUN=1 eval/run_one.sh EDA-Eval-DesignFlow-Eye4TimePhaseMeasureProduce-001 --shard D`:
- workdir leak 自检通过 ✓
- attachments copied: edges_A.csv, config_A.cfg, task_brief.md ✓
- build_jsonl D = 812 case ✓
- verdict=FAIL (预期: cline 未跑, 无 submit.zip)

## 结论

**GAP=0 健康**, 无需改动。守红线: 未改 check.py/断言/阈值/条件/prompt/assets/hidden, 未碰别 shard, 未 git add *.jsonl。

## 全 D 工作线状态

- DEDUP: CLOSED
- AUDIT-SELF: CLOSED (128/128)
- anti-hardcode: GAP=0 (696)
- CONTRACT: P1+P2+P3 done
- LIVE-NL: review=570/570 (仅 WaveCmosAvg45-001 待 .75)
