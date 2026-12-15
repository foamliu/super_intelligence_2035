# daily D 2026-12-15 r2605 — infra-block 心跳轮 + §4.4 offline spot-check A2dThreshDiagProduce-001

## 本轮摘要
- **P0 forge-fix**: GET /api/fixing HTTP 200 返 cases=[] → shard D=0 P0 维持 clear(自 r2449 起持续)。
- **.75 infra-block r144**: 本轮亲测 eda_flow open_session timeout(600s) talking to sandbox @ :8670，EDA sandbox 后端 wedge，铁律 2 记 infra，非能力结论，自 r2462 起持续。
- **§4.4 offline spot-check**: A2dThreshDiagProduce-001(analog_context, judge_layers=[L1]) ROBUST。
- **metadata-fix**: k_check/k_rationale None→16/16, check_sha256/check_size None→2ec41bc9.../8626, test_sha256 None(stub), test_rationale 16 markers ①..⑯ 已存对齐 check.py cond 1-16, 只增不减, check.py 零改。

## spot-check 详情
- **case**: EDA-Eval-DesignFlow-A2dThreshDiagProduce-001 (analog_context, L1-only offline)
- **任务**: DDR6 DSCQA tCLK2DQO FSM autocheck 调试 — 写 a2d_diag.py 解析 dumpFSDB XVAL + 阈值配置, 模拟 A2D 转换, 找永不跳变信号并归因 root_cause
- **negative_selftest**: GREEN — gold PASS True + 3 neg(empty_shell/print_expected/hardcode_a) 全 FAIL distinct
- **REF check() self-test**: PASS True (reference solve.py, 16/16 cond)
- **§4.9 三假**: 全 FAIL(均非 return True)
  - empty_shell=§4.9a → cond2 a2d_diag.py not found
  - print_expected=§4.9b → cond6 signal_count mismatch or cond8 max_v mismatch
  - hardcode_a=§4.9c → 硬编码 A 的 6 sigs 被 cond6 击穿(B 有 8 sigs)
- **anti-hardcode A∩B 结构性不相交**:
  - A=assets/A2dThreshDiagProduce-001 dumpfsdb_A.txt 6 sigs{dq0_0,dq1_0,dq3_0,ck_t,dqstin,stg1_p} + threshold_A.conf{default0.5,dqstin0.15,stg1_p0.3}
  - B=hidden dumpfsdb_B.txt 8 sigs{dq2_1,dq4_1,dq5_1,ck_c,dqs_t,vref_s,stb_x,bg_p} + threshold_B.conf{default0.5,dqs_t0.12}
  - 信号名/数量/override 维度全异, A∩B sigs=∅, hardcode_a 被 cond6(len 6≠8)/cond7(B-only names missing)击穿
- **k_check=16(cond 1-16)=k_rationale 16(①..⑯)对齐**
- **check.py sha**: 2ec41bc97a0c9a86dfe973019ab27d59f1b099ee5c71eb16c706d0534ac71a7a == metadata.check_sha256 无 drift
- **test field**: stub(297B 'def check(deliverable, workdir): # see reference/.../check.py', framework 按 run_one.sh 用 REF_DIR/check.py 判分)
- **check.py 断言零改**

## 注
- 本 case task_id=全名 EDA-Eval-DesignFlow-A2dThreshDiagProduce-001(非短名约定), run_one.sh 短名 lookup 不命中=pre-existing 命名问题, 非 metadata-fix 引入, 本轮不动 task_id(结构变更超 metadata-fix 范围)。
- 全 D 工作线 CLOSED[DEDUP/anti-hardcode GAP=0/CONTRACT P1+P2+P3/LIVE-NL 570/570, 仅 WaveCmosAvg45-001 待.75 waveview/AUDIT-SELF 121/121]。

## 提交
- super_intelligence_2035 main: MEMORY_DESIGNFLOW_D.md + daily_D_2026-12-15_r2605
- EDA-Flow-Bench master: cases/D/EDA-Eval-DesignFlow-A2dThreshDiagProduce-001.json (metadata-only)
