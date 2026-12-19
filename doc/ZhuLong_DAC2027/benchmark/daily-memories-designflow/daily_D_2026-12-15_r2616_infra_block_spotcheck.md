# daily D 2026-12-15 r2616 — infra-block 心跳轮 + §4.4 offline spot-check NlchkNetlistAudit-001

## 本轮决策
- P0 forge-fix: GET /api/fixing HTTP 200 返 cases=[] (本机 fetch OK) + forge_fix_queue_D.tsv 仅 header(0 data rows) → shard D P0=0 维持 clear(自 r2449 起持续). P0 清空, 回原工作流.
- 原工作流(本轮任务卡): 造 1 条 case. 但 .75 infra-block r155[open_session timeout(600s)@:8670 本轮亲测] + D deepread backlog 枯竭(r2615 复扫确认 32 D-domain 全已 case/parked) → 新 case 造题不可行, 降级为 infra-block 心跳轮 + §4.4 offline spot-check(同 r2604-r2615 模式). 铁律 2 记 infra, 非能力结论.

## §4.4 offline spot-check: EDA-Eval-DesignFlow-NlchkNetlistAudit-001
- domain: schematic_netlist · judge_layers=[L1] · L1-only offline SPICE netlist 连通性审计 nlchk 6-defect(multi_driver/undriven/unmatched_def/singleton_net/unused_def/unused_global) parse+JSON report, 真跑 subprocess w/ hidden B cross-check.
- trace_source: taodu@hfeg0pkn005 / session 1791806895348_xyqtl.messages.json / mc=77 / real_task_summary 完整(分析 /apps/cad/bin/nlchk 网表检查脚本框架/逻辑/算法/速度).

### 发现: check_sha256 drift
- metadata.check_sha256=5fccc6a2 / check_size=6365 (stale, Nov29 contract reform 前)
- disk check.py 实际 sha=0fe0cbfb / size=6483 (check.py 改 dict 返回 {'pass':True,'detail':...} +118B 后未 re-sync metadata)
- test field == check.py full content (3-way sha consistent after fix)

### metadata-fix (drift correction, check.py 零改)
- k_check: None -> 12
- k_rationale: None -> 12
- check_sha256: 5fccc6a2(stale) -> 0fe0cbfb (actual disk)
- check_size: 6365 -> 6483
- byte_sync_sha: 5fccc6a2 -> 0fe0cbfb
- byte_sync_size: 6365 -> 6483
- test_sha256: None -> 0fe0cbfb (test field == check.py)
- test_rationale: 12 markers ①..⑫ 已存对齐 check.py conds a-l 12 组, 不改.
- check.py 逻辑/断言/阈值 零改(sha 0fe0cbfb MATCH前后, 仅 metadata 字段补全+drift 修正).

### ROBUST 验证
- negative_selftest GREEN: ref PASS GOLD 12/12 a-l (VERDICT:PASS, return {'pass':True}) + 5 neg 全 FAIL distinct first-fail:
  - nlchk_audit_empty.py -> FAIL@d (out_B.json missing top-level keys, empty shell)
  - nlchk_audit_print.py -> FAIL@k (hardcodes B counts incl qg net, A anti-hardcode guard 击穿)
  - nlchk_audit_nosingleton.py -> FAIL@h (singleton_net=0 != 5)
  - nlchk_audit_onlymulti.py -> FAIL@f (undriven=0 != 5)
  - nlchk_audit_hardcodeA.py -> FAIL@g (B unmatched_def=1 != 2, hardcodes A)
- §4.9 三假 全 FAIL(均非 True):
  - §4.9a core_deleted = empty -> FAIL@d
  - §4.9b print_only = print -> FAIL@k
  - §4.9c hardcode_a = hardcodeA -> FAIL@g
- anti-hardcode A∩B 结构性不相交:
  - A=netlist_A.sp: GLOBAL vdd,vss,gnd / DEFs INV,NAND2,NOR2,BUFO / 9 USE X1-X9 / multi_driver netH / unmatched AND2×1 / singleton 6 / unused_def BUFO / unused_global gnd / net names netA-netL
  - B=hidden netlist_B.sp: GLOBAL vdd,vss,vbb / DEFs INV,XOR2,DFF / 8 USE Y1-Y8 / multi_driver qg / unmatched OR2,OR3×2 / singleton 5 / unused_def DFF / unused_global vbb / net names pb,qb,pc,qc,qd,qe,qf,qg,qh
  - A∩B GLOBAL/DEFs(仅 INV 共享)/multi_driver net/unmatched/unused_def/instance prefix/net names 全异
  - hardcode_a injects A counts -> cond g(B unmatched=2)击穿 + cond k(A guard unmatched=1 singleton=6)击穿
- k_check=12(a-l)=k_rationale 12(①..⑫)对齐 check.py conds 12 组
- 3-way sha consistent: disk check.py==test field==metadata.check_sha256==test_sha256 == 0fe0cbfb, 无 drift

### SKIP_RUN=1 run_one.sh 验证
- full-name task_id lookup OK (case found in D jsonl 812 case)
- workdir clean (no check.py/reference/hidden)
- workdir leak 自检通过
- attachments copied: nlchk.py, netlist_A.sp, task_brief.md
- verdict=FAIL only because SKIP_RUN=1 (cline 未跑, 无 submit.zip) — 预期, 非 defect

## 登记
- live_eval_changes.tsv 追加一行(metadata-fix drift correction)

## 闭环
- .75 infra-block r155 维持(自 r2462 起持续, 非能力结论, 铁律 2 记 infra)
- shard D P0=0 全清
- 全 D 工作线 CLOSED[DEDUP/CONTRACT P1+P2+P3/LIVE-NL 570/570, 仅 WaveCmosAvg45-001 待.75 waveview/AUDIT-SELF 121/121]
- D deepread backlog 枯竭维持
- WAITING: 0 · DEBT: 0
