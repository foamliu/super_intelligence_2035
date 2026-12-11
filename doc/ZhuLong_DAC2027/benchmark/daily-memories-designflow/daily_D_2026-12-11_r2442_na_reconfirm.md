# daily_D 2026-12-11 r2442 — non-Lite D 桩体检 NA-reconfirm 2 条轮 (analog_context)

## 唤醒 & P0
- 唤醒首查 `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 返 22 条 cases
  (shard A:多数 / B:1 / C:若干), `shard=='D' = 0` → **P0 维持 clear**, 无 forge-fix 动作。
- TSV 快照 `forge_fix_queue_D.tsv` 为 12-08 旧快照(r2410-r2418b 已修完 7 条全 pending 待复审), 以 API 为准。

## 并发协调
- 工作树重度并发: `live_eval_review_nonlite_D.tsv` mtime 16:27 活跃写入(并发 shard-D agent);
  EDA-Flow-Bench 仓 shard A/C forge-fix cases + 多个 D agent in-flight 文件(__pycache__/_extract/_outB.v 等残留)。
- 避碰策略(r2421/r2431/r2441 同款): 选 2 条 r1-stale-NA **analog_context** 域桩体检(避开近期 waveform/schematic_netlist 专项),
  **不写共享 TSV**(tag 推迟待 contention 消), 仅写 daily + MEMORY。无 check.py/case JSON 改动(NA-reconfirm no GAP) →
  不登记 live_eval_changes.tsv, 不提交 EDA-Flow-Bench 仓。

## 桩体检 2 条 (analog_context 域)

### ① CrackMonAnadigSwitchVerify-001 [NA-reconfirm no GAP]
- trace: daiweilu@hfeg0pgn145 mc210, vf998 sister-turn U#48, 验证 cm0_ts_CrackMonEn (SealRingDetIP)
  1-bit complementary dual-enable analog/digital path switch (gate-level netlist 解析)
- judge_layers=[L1], k=19 (a-s), test field synced sha8=5d59100f size=24353 ✓
- **contract**: `return True` + `_fail()`(raise AssertionError) 模式 — **COMPLIANT** (非 record()+return-True GAP,
  每个失败条件直接 raise, return True 仅在全过时到达)
- check 19cond(a-s): subprocess 跑候选 on hidden B(crackmon_anadig_B.v) + 独立 _gt_parse_* oracle 重算
  (latch/enable/analog/digital/mux/parent/truth_table) + anti-hardcode(cond f testmode==cm0_ts_TmonEn +
  cond p A-only 16 token 不泄漏 + cond q B-only 15 token 必出现 + cond p sibling-B token 不串) +
  3-seed 确定性(cond r) + A-gold cross-check(cond s)
- 验证: REF self-test **CHECK PASS** ✓; negative_selftest 3 neg ALL FAIL(NEG_RC=0):
  fake_empty→(b 脚本<800B), fake_print_expected→(f testmode anti-hardcode), fake_core_deleted→(i enable_signal) ✓
- **right-shape-wrong-value stub**: 解析 B 取 testmode 正确(cm0_ts_TmonEn 过 cond f) + 产合法 10-key JSON +
  verification_signals 含全 15 B-only token(过 cond q) + 无 A-only token(过 cond p), 但 latch.cell/output_net/
  enable_signal/analog_subblock/digital_subblock/mux/parent/truth_table 值全错 → **FAIL at cond g**
  (latch.output_net='wrongNet_99' expected 'cmOut7') ✓ 证 check 验**语义值**非仅形状=有牙
- realbin=0(纯 Python regex 解析 .v 网表文本, 无 EDA 工具二进制); §7.4 PASS(非 vision, 网表文本解析无看图降级)
- 判据=判分不实质依赖真实 EDA 工具产物(文本解析即可)+诚实离线化+check 有牙 → **LIVE-NA reconfirm**(与 r1 一致, 无 GAP)

### ② CmpEmPolyThkCalc-001 [NA-reconfirm no GAP]
- trace: zhiguo1w@hfeg0plg76 mc56, CMP QA EM 多项式 THK 计算工具 CLI 封装(读 poly_coeffs+config →
  block-range 多项式 THK(W,D) 计算 → 输出 CSV)
- judge_layers=[L1], k_check=14, test field synced sha8=7740c25b size=12548 ✓
- **contract**: `{"pass": passed==total, "score":..., "assertions":[...]}` dict 模式 — **COMPLIANT**
- check 14cond(01-14): SUT 发现 + py_compile+禁用 import(numpy/pandas/scipy/subprocess等) +
  源码不泄漏 B/C 系数字面量 + A CSV 存在/12行/4W×3D 集合/THK 值匹配 oracle/行序 + anti-hardcode B(cond 09) +
  anti-hardcode C(cond 10) + 3-seed 确定性(cond 11) + 内嵌 §4.9 三假测试(cond 12-14: empty/print/core_removed)
- 验证: REF(ref_solution.py) **pass=True score=1.0** ✓; negative_selftest 3 neg ALL FAIL +
  positive control PASS(negative_wrong_formula→0.786, negative_wrong_block→0.929, negative_constant_stub→0.786) ✓
- **right-shape-wrong-value stub**: 产合法 12-row CSV + header Width,Density,THK + W={0.1,0.2,0.3,0.4} +
  D={0.0,0.5,1.0} + 行序正确(过 cond 04/05/06/08/11), 但 THK 恒=9.99(错值) →
  **FAIL at cond 07 (A THK values) + 09 (B anti-hardcode) + 10 (C anti-hardcode)**, pass=False score=0.786 ✓
  证 check 验**THK 计算值**非仅形状=有牙
- realbin=0(纯 Python 多项式数值计算, 无 EDA 工具二进制); §7.4 PASS(非 vision, 数值 CSV 计算无看图降级)
- ⚠ packaging-gap(非判分 GAP): reference_submit.zip 缺失(ref_solution.py 存在, negative_selftest 直接用
  ref_solution.py 打包测试; §4.4 negative/ 含 3 neg + selftest = 合规; 判分本身有牙 REF 能 PASS)
- 判据=判分不实质依赖真实 EDA 工具产物(纯 Python 计算)+诚实离线化+check 有牙 → **LIVE-NA reconfirm**(与 r1 一致, 无 GAP)

## 守红线
- 未改 check.py/断言/阈值/条件/prompt/assets/case JSON, 未碰别 shard 文件, 未 git add *.jsonl,
  NA-reconfirm no GAP 无口径变更不登记 live_eval_changes.tsv, 不写共享 TSV(contention 避碰)。
- .75 REACH_OK 维持(本轮纯 Python 本地验证 realbin=0 未触发 .75)。

## 心跳更新
- review 57→59/485, NA 33→35。判分契约-GAP-FIX 维持 3(CrackMon/CmpEm 均非 GAP:前者 return True+raise 合规,
  后者 dict{pass} 合规)。metadata-sync gap 记注(CrackMon k_check=None/CmpEm test_sha8=None, 留待 metadata-sync 专轮)。
