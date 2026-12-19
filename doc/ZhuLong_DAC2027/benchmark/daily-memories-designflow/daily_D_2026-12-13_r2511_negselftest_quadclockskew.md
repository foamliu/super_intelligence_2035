# daily_D r2511 — §4.4 negative_selftest 抽查 QuadClockSkewMeasureProduce-001 (2026-12-13)

## 唤醒首查 (P0 forge-fix)
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 200, 返 1 条 case:
  - `EDA-Eval-DesignFlow-SdcUnitPsFix-001` (shard A, pnr_signoff, revise 2026-12-11 06:01)
- `shard=='D'` 条数 = 0 → **P0 维持 clear**, 无 forge-fix 动作.

## 交叉核验 forge_fix_queue_D.tsv (stale 快照)
- TSV 是 2026-12-08 21:00 cron 快照, 列 5 条 D 待修:
  DecoderLogicNetlistProduce / AutoCellFlow / CellVerilogExtract / ClosureDeckBuilder / CmlMp5SweepCurrentAnalysisQA
- 抽 ClosureDeckBuilder-001 check.py 核验 → `rmtree` 已补:
  - static 层 L210 mkdtemp → L453-454 `finally: shutil.rmtree(work, ignore_errors=True)`
  - live 层 L596 mkdtemp → L669-670 `finally: shutil.rmtree(work, ignore_errors=True)`
- 证实 5 条前轮(r2448)已修 + 回推 forge (POST /fix 200 OK), TSV 滞后, **API 为准 P0 clear**.

## .75 可达性实测 (铁律2)
- `eda_flow.open_session({task_id:'reach', eval_id:'reach'})` → 133901ms 后返回:
  `error_log: "timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"`
- 第 51 轮连续 infra-block (r2460-r2511), 记 `infra` (非能力结论).
- 影响: 造题 (新 case 需 .75 ssh 698 机取 trace 深读) / non-lite realbin 不可行 → 降级下轮重试.
- r2425 §6 止损维持不造题 (r2496 已交叉验证 674 非-case deepreads 全属别 shard, D 无可合成积压, 止损正当).

## 本轮主产出: §4.4 negative_selftest 抽查
**case**: `EDA-Eval-DesignFlow-QuadClockSkewMeasureProduce-001`
- active D, domain=waveform, judge_layers=[L1] (静态, 本地可跑, 不依赖 .75)
- k=15 (test_rationale "15 条断言：①…⑮" 清单完整, k 与 check() 独立条件数对齐)
- trace_source: kaixuanx / hfeg0plg57 / 1795412904589_hmqj3.messages.json / mc=80
- real_task_summary: 用户打开 ALPS 仿真波形, 统计 4 相时钟 (CLKDIV2HF4/8/12/16→I/Q/IB/QB) skew/duty/tr/tf 写进仿真脚本

### GOLD solve.py → check() 验证
- `check(submit.zip, workdir)` 返回 `{"pass": true, "detail": "all 15 conds checked", "conds":[...]}`
- 15 条 cond (a-o) 全 `ok=true`: a=zip含quad_clock_meas.py / b=py_compile rc=0 / c=A run rc=0+report / d=phases keys / e=duty==gold / f=tr==gold / g=tf==gold / h=rise-crossing scan sanity / i=skew I->Q / j=skew I->IB / k=skew I->QB / l-n=… / o=…
- **GOLD PASS = True** ✓ (判分契约合规: dict 含 pass 键)

### negative_selftest.py 验证 (5 neg)
| neg | pass | first_fail | 击穿说明 |
|---|---|---|---|
| fake_empty.py | False | c | 空壳无输出, A run rc!=0/report 缺失 |
| fake_print_only.py | False | d | 只打印不计算, phases keys 缺失 |
| fake_core_deleted.py | False | e | 删核心逻辑, duty!=gold |
| fake_no_sp_append.py | False | l | rise-crossing scan sanity 失败 |
| fake_hardcode_a.py | False | n | 硬编码 A 值无视 B 输入, skew I->QB!=gold |

- `ALL_FAIL=True`, `distinct=5`, first_fails=['c','d','e','l','n']
- **5/5 correctly FAIL, teeth 独立可区分, 全保留** ✓
- 覆盖 §4.9 三假 (print_only / core_deleted / hardcode_a) + 2 额外 neg

## 守红线
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden
- 未碰别 shard 文件
- 未 `git add *.jsonl`
- check.py 返回 dict{pass,detail,conds} 判分契约合规

## 全 D 工作线状态
- DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0(696)
- CONTRACT P1+P2+P3 done
- LIVE-NL review=570/570 (仅 WaveCmosAvg45-001 待 .75)

## 体积
- TASK=42KB (只读, 超红线不可改) / MEMORY=31266B (<32KB 达标)
- 本轮归档 r2457+r2459+r2509 流水原文 → ARCHIVE_OPERATOR_DESIGNFLOW_D.md「归档批次 r2511-释体积」+「r2511b-r2509释体积」释体积

WAITING: 0 · DEBT: 0
