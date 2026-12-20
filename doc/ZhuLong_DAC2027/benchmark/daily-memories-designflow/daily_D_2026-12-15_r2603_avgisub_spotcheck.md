# daily D 2026-12-15 r2603 — AvgIsubCompareProduce-001 §4.4 spot-check

## 本轮摘要
- **P0 forge-fix**: GET /api/fixing HTTP 200 返 `{"cases":[]}` → shard D P0=0 全清(自 r2449 持续)。
- **.75 infra-block r142**: eda_flow open_session timeout(600s) talking to sandbox @ :8670, 实测确认, 铁律 2 记 infra, 非能力结论, 自 r2462 持续。
- **本轮产出**: infra-block 心跳轮 + §4.4 offline spot-check AvgIsubCompareProduce-001(waveform) ROBUST + metadata-fix。

## §4.4 spot-check: AvgIsubCompareProduce-001
- **case**: EDA-Eval-DesignFlow-AvgIsubCompareProduce-001, domain=waveform, judge_layers=[L1]
- **任务**: WaveView Tcl sx_* 工作流, 两文件 xi* 子模块 isub(sig) 稳态窗口梯形积分平均 + 对比表(L1 offline, sx_* mock 真跑 subprocess)
- **check.py**: 14 条独立条件(a-n): ①tclsh rc=0 ②proc 定义 ③sx_wdf_info opened ④sx_current_sim_file 两句柄 ⑤sx_signal 通配 ⑥sx_signal 逐模块 ⑦sx_get_name ⑧sx_wave_to_list>=2×mods ⑨不得仅 meas_average ⑩表行数>=mods ⑪每模块在表 ⑫avg1/avg2 匹配 ⑬delta% 正确 ⑭字典序输出

### 验证结果
- **negative_selftest GREEN**: 4 neg(empty/naive/core_deleted/meas_average_only)全 FAIL distinct
- **REF check() PASS True**: reference avg_isub_compare.tcl 跑通
- **§4.9 三假 + hardcode_a 全 FAIL**:
  - empty(§4.9a) → cond a rc!=0
  - print_only(§4.9b, 打印 A 值) → cond c/e/f 击穿(no sx_wdf_info, wildcard *isub(vdd_core) not called)
  - core_deleted(§4.9c) → cond a
  - hardcode_a(定义 proc 硬编码 A 的 xi_dl_*+xi87 模块与 A 数值) → cond c/e/f/k/l 击穿(B 的 xi_pd_*/isub(vdd_core) 全缺)
- **anti-hardcode A∩B 结构性不相交**:
  - A=config_A: sig isub(inh_vdpg), 18 xi_dl_*+xi87 mods, t0=400ns/t1=800ns
  - B=hidden b_spec: sig isub(vdd_core), 12 xi_pd_* mods, t0=200ns/t1=600ns, v1/v2 全异
  - signal/modules/window/数值维度全异, hardcode_a 必 FAIL

### metadata-fix (只增不减, check.py 断言零改)
- k_check: None → 14
- k_rationale: None → 14
- check_sha256: None → c8c5c657842f940715eae3d53d8a472f7adc8a2a8fcdc2305884c3af84c996d2
- check_size: None → 15789
- test_rationale 14 markers ①..⑭ 已存对齐 check.py cond a-n 14 组
- test field=stub(36B 'def check(deliverable, workdir): ...', framework 按 run_one.sh 用 REF_DIR/check.py 判分)
- check.py sha == metadata.check_sha256 无 drift

### 框架自验
- `SKIP_RUN=1 eval/run_one.sh EDA-Eval-DesignFlow-AvgIsubCompareProduce-001 --shard D` → case 加载干净(hook 部署/workdir 建立/attachments 复制 OK), verdict=FAIL 仅因 SKIP_RUN 跳过 cline 无 submit.zip(预期)

## MEMORY 释体积
- 归档 r2495-r2576 共 ~60 轮 individual pointer → 单条 batch pointer(29604B 达标, 原 34397B 超限)

## 状态
- WAITING: 0 · DEBT: 0
- 全 D 工作线 CLOSED[DEDUP/anti-hardcode GAP=0/CONTRACT P1+P2+P3/LIVE-NL 570/570, 仅 WaveCmosAvg45-001 待.75 waveview/AUDIT-SELF 121/121]
- 📦 体积: TASK=42KB(只读)/MEMORY=28.9KB 达标
