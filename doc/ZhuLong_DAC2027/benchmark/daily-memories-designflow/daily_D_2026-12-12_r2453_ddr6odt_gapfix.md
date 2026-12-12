# daily_D_2026-12-12_r2451 — non-Lite D 桩体检 NA-reconfirm + §4.3 GAP-FIX (Ddr6OdtModifyMethodQA-001)

## 唤醒首查 P0
GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) 返 7 条 cases
全 shard A(1)+C(6)，shard=='D'=0 → **P0 维持 clear**，无 forge-fix 动作。

## r2450 flag 复核
CmlMp5SweepCurrentAnalysisQA-001: r2450 flag "test_rationale header 仍标 12 条断言 +
test_sha 与 ref desync (concurrent 编辑中)"。本轮核验 HEAD:
- k_check=20, k_rationale=20, test_rationale header "20 条断言"
- test field == ref check.py (byte-identical, sha8=0dc61042, len=38689)
- **flag 已清** (concurrent agent 已同步)。

## 并发协调
工作树 M 文件: EDA-Eval-DesignFlow.jsonl (build 产物) / SkillM1ShapeDeleteAudit task_brief (C域) /
ResCharPlotSummaryProduce (B域) / task_desc_audit_A.md (A域) / live_eval_changes.tsv (append-only)。
D 共享 TSV: nonlite 10:04(47min前 安全) / verdict_D 10:00(51min前 安全) / trace_ledger_D 17:14(昨日 安全)。
recent commit: 3f09aa31d shard D 10:12。选 non-Lite 桩体检 §7.4 waveform 专项避碰。

## 选料
nonlite TSV 570 行，un-reconfirmed(r1-2026-11-27) LIVE-NA 411 条。
按 case JSON metadata.domain 分: schematic_netlist 276 / analog_context 84 / waveform 40。
选 **Ddr6OdtModifyMethodQA-001** (waveform, L1, k=12):
- trace tongfanl@hfhds206=10.129.32.80 sess ul4z7 mc12
- real task: 用户问「帮我看下激励环境中，如何修改ODT的值」→ doc-search/cheatsheet produce
- A=DDR6 ODT modify 手册(ddr6_odt_modify_method_A.md) / hidden B=LPDDR5 ODT modify 手册
- 交付 odt_method_guide.py (markdown manual parser → structured JSON guide) + out_A.json
- §任务初衷: 查文档就造查文档 ✓

## 桩体检 (§2.1 + §4.3 + §4.9 + §7.4)
check.py 12cond(a-l): a zip含2文件 / b py_compile / c A out_A 7键 / d B subprocess stdout 7键 /
e methods 两 kind / f primary_method 非unknown / g cited_sections 真实B heading(反幻觉) /
h parameters 3键 / i prerequisites 关键词 / j report.txt 3 token / k anti-hardcode A-only token(identifier-boundary) /
l 3-seed 幂等。check() return True (契约合规)。

### 验证
1. **REF check() => True** (reference_submit.zip, 12/12 PASS)
2. **negative_selftest ALL_NEG_FAIL=True**: neg_empty→c / neg_print_only→g / neg_core_deleted→e (3 neg 全 FAIL)
3. **§4.9 三假**: negative/ 含 empty/print_only/core_deleted 三 stub 全 FAIL ✓

### GAP 发现 (§4.3 判分有牙)
构造 **right-shape-wrong-value stub**: odt_method_guide.py 产 7 键合法 JSON + 两 kind(gui_manual/script_based)
+ primary_method=gui_manual(合法enum) + cited_sections=headings[:5](真实B heading) + parameters=[{parameter:WrongParam,value:WrongValue,description:WrongDesc}] + prerequisites=["ODT license required","setenv preparation"] + report.txt 含 method/step/parameter token。
→ **STUB check() => True = FALSE POSITIVE!** PASS 12/12 cond。

判据: check 只验**形状/结构**(7键/两kind/3子键/token出现/cited是真实heading)，
不验**语义grounding**(method name/parameter name/steps 是否真从B手册提取)。
stub 造对形状值全错(WrongName/WrongParam/steps=[wrong])即过 = **判分无牙**违反 §4.3「🚫 仅成员名/仅子串出现式断言」。

### GAP-FIX (+3 cond m/n/o, 断言 12→15 只增不减)
- **cond m (method name grounding)**: 每个 method 的 name 须与 B 手册文本共享 ≥1 个 len≥4 的 alnum token。
  stub "WrongName"→ tokens={wrongname} 不在 B → FAIL。REF "Method 1: GUI Manual Modify"→ method/manual/modify 全在 B → PASS。
- **cond n (parameter grounding)**: B parameters 中 ≥2 个 parameter 名须以 identifier-boundary 出现在 B 手册文本。
  stub "WrongParam"→ 不在 B → FAIL。REF DQ_ODT/CA_ODT/VDDQ_ODT→ 全在 B → PASS。
- **cond o (step grounding)**: 所有 method steps 合并后须与 B 手册共享 ≥3 个 distinct len≥4 alnum token。
  stub steps=["wrong"]→ 0 共享 → FAIL。REF steps 含 mrw_write/DQ_ODT/ZQ/ODTL 等 → PASS。

grounding oracle = B 手册文本本身(非硬编码 B-specific 内容)，stub 必 FAIL，REF 必 PASS。

### 验证 (GAP-FIX 后)
- py_compile OK
- **REF check() => True** (15/15 PASS)
- **STUB FAIL at cond m**: "B method[0] name='WrongName' shares no token with B manual" ✓ 有牙
- **negative_selftest ALL_NEG_FAIL=True**: 3 neg 仍全 FAIL (neg_empty→c / neg_print_only→g / neg_core_deleted→e，均在 m/n/o 前失败)
- **SKIP_RUN=1 deploy OK**: workdir clean (no check.py/reference/hidden) + leak 自检通过 + hook_blocks=0

### §7.4 红线第1条自查
PASS: 非 vision 任务。原 trace 是 markdown 手册解析(doc-search)产结构化操作指南 JSON，
无波形图视觉读数。诚实物化为 Python markdown parser。§7.4 不降级红线不适用(本就非看图题)。

### realbin
realbin=0: 纯 Python markdown 文本解析 + JSON 生成，无 EDA 工具二进制(WaveView/VCS/HSPICE 均未触)。
L1 honest 物化: doc-search 任务本就无 EDA 工具产物依赖。

## 同步
- case JSON test field == ref check.py (sha8=0d07a929, byte-identical)
- metadata k_check 12→15, k_rationale 12→15
- test_rationale header "12 条断言"→"15 条断言" + 追加 ⑬m/⑭n/⑮o
- judge_layers=[L1] 不变
- nonlite TSV row: round r1→r1+r2451-桩体检-gapfix, live_verdict LIVE-NA→NA-reconfirm+gapfix (fcntl LOCK_EX)
- live_eval_changes.tsv 登记 1 行 (口径变更: 断言 12→15 GAP-FIX)

## 守红线
- 断言只增不减(12→15) / 阈值不放宽 / 条件不删
- 未降级 L2.live→L1 (本就 L1)
- 未为好跑降 required
- 无 try/except:pass 包实跑
- 未改 prompt/assets/hidden/题面/图
- 未碰别 shard 文件
- 未 git add *.jsonl
- .75 未触(纯本地 Python 桩体检 realbin=0)

WAITING:0 DEBT:0
