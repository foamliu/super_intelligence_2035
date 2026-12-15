# daily_D r2612 (2026-12-15) — infra-block 心跳轮 + §4.4 offline spot-check BitlinePrechargeRootCauseQA-001

## 环境
- .75 infra-block r151: eda_flow open_session timeout(600s)@:8670, 本轮亲测 132s 返 timeout talking to sandbox. 非能力结论, 铁律 2 记 infra (自 r2462 起持续).
- P0 forge-fix: GET /api/fixing HTTP 200 返 11 cases (全 shard A+B, D=0). shard D P0 维持 clear (自 r2449 起持续).

## 本轮产出 (offline, 不依赖 .75)
- §4.4 offline spot-check + metadata-fix: **EDA-Eval-DesignFlow-BitlinePrechargeRootCauseQA-001** (waveform, judge_layers=[L1])
- task: DRAM bitline sense-amp 预充电 root-cause 诊断 — 解析 sa_netlist.sp 拓扑 (source_param/source_net/sa_subckt/precharge/ocen/iso transistors/top_instance/target_port) + 观测电压匹配 + root_cause 文本接地, 真跑 subprocess w/ hidden B + 嵌入 A-prime 第三 namespace cross-check.

### §4.4 验证 (全 ROBUST)
- check.py CONDITIONS=18, test_rationale 18 markers ①..⑱ 对齐.
- negative_selftest GREEN: 3 neg (neg_fake_print_only / neg_fake_core_deleted / neg_fake_hardcode_b) 全 FAIL, distinct 16 fail-letters {c..r}.
- REF gold PASS 18/18 (candidate_ref.py on A → check.py on hidden B).
- §4.9 三假全 FAIL (均非 return True): §4.9a=core_deleted empty shell→c..r / §4.9b=print_only pre-baked B-gold→k,o,p,q,r / §4.9c=hardcode_b B-hardcode stub→o,p,q,r (A-prime cross).
- anti-hardcode A∩B∩A-prime 三 namespace 结构性不相交:
  - A = {mat0_bla_tar / SA_unit / vad2,pvad2,vvad2 / SaBla / PreEq,OcEn,Iso0 / XI37, observed 475mV@22ns@98C}
  - B = hidden {m0_bla_tgt / SnsAmpU / vdp2,pvdp2 / preqG,ocenG,isoG / XI38, observed 525mV@30ns@95C}
  - A-prime = embedded in check.py {z0_pwa_tgt / PwcSnsZ / pvpc,vpc! / XJ9, observed 612mV@22ns}
  - A∩B∩A-prime token sets = ∅. hardcode_b stub emits B values pvdp2/vdp2!/SnsAmpU/XI38 → FAIL@A-prime cross conds n-r (oracle pvpc/vpc!/PwcSnsZ/XJ9). hardcode_a would leak A-only tokens → FAIL@cond⑫ anti-hardcode word-boundary.

### metadata-fix (只增不减, check.py 零改)
- k_check / k_rationale: None → 18 / 18
- check_size: drift 23264 → 23275 corrected (check_sha256 fc259994 未变, file mtime re-stat)
- test_sha256: None → fc259994 (test field == check.py full content, 3-way sha consistent)
- test_rationale 18 markers ①..⑱ 已存对齐 check.py CONDITIONS 18.
- judge_layers=[L1] 零动, 断言/阈值零动.

### 自验
- SKIP_RUN=1 run_one.sh short-name BitlinePrechargeRootCauseQA-001: workdir clean + leak 自检通过, attachments copied {stimulus.sp, sa_netlist.sp, question.json, task_brief.md}, build D jsonl 812 case OK.
- full-name lookup 不命中 = pre-existing 命名约定 (task_id field 短名), 非 metadata-fix 引入.

## 登记
- live_eval_changes.tsv 追加一行.

## 结论
- shard D P0=0 全清. 全 D 工作线 CLOSED. 本轮 = infra-block 心跳轮 + offline §4.4 spot-check, 无新 case 产出 (.75 blocked 无法 fetch 真实 trace messages.json).
