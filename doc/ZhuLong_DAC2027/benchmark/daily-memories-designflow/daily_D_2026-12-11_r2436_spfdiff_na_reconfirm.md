# daily_D_2026-12-11 r2436 — non-Lite D §2.1 桩体检 NA-reconfirm · SpfLineDiffProduce-001

## 唤醒首查 P0
`GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) 返 10 条 cases
(by_shard: A=8, C=2), **shard D=0** → P0 forge-fix D 维持 clear（API 为准；TSV 快照仅表头滞后）。
无 forge-fix 动作。.75 REACH_OK（eda_flow MCP open_session/run_commands 秒级，r2425 已证，本轮未需 .75）。

## 并发协调
工作树重度并发：多 agent 在修 forge A/C 队列 10 条（MuxForceSynthScript/PevaveTaskSvDiffAnalyzeQA/
PortCatch/RailCollapseCheck/RandStimVecFix/RedhawkGenInputs/AetherCellInstPatternBuild/AutoViaPFAudit）。
shard-D 共享 TSV（case_dedup_verdict_D.tsv / live_eval_review_nonlite_D.tsv / live_eval_changes.tsv /
discuss/D.md）工作树 M 态，mtime 03:56:26（唤醒前 ~90s）= **并发 D agent 活跃写入中**。
本轮避碰：选 non-Lite schematic_netlist 域 SpfLineDiffProduce-001（r2-2026-11-29 旧 NA 判，
非 r2430/r2431 覆盖的 BboxHier/CslBl/EyeAperture/FMFreqVsT），read-only 桩体检，
**不写共享 TSV**（tag 推迟，同 r2421/r2431 策略），仅写本 daily + MEMORY append。
fresh-pool（summary.tsv 高 mc D-domain）r2425 实证饱和 → 按 §6 止损转非新候选产出。

## 选料
SpfLineDiffProduce-001：non-Lite D，schematic_netlist，judge_layers=[L1]，
trace_source=shaoli@hfeg0plg86 sess 1794117940808_gy1mi mc113（SPF 网表快照逐行对比），
r2-2026-11-29 旧判 LIVE-NA（"deliverable=脚本/报告, check 跑候选(subprocess)+独立断言 SPF diff
结构+anti-hardcode 源码扫描, 无真实 EDA 工具二进制调用"）。旧 P4 关键词结论不作数，一律复验（§2.1 桩体检）。

## §2.1 桩体检证据

**check.py 结构**：16 独立条件 (a-p)。gold 重算走独立路径（itertools.zip_longest + index 枚举），
与参考解 spf_diff_ref.py 的 while-loop 不同 → buggy port 无法靠镜像参考结构通过。
anti-hardcode 扫候选源码（剥 comments/strings/docstrings via tokenize）查 A-only literal tokens。
subprocess 跑候选 on specA(可见) + specB(hidden) → 验 report 格式(--- L / +++ L / > L / < L markers)
+ 行号(实际 1-based) + summary 7 keys 值 + trim 行为 + total_diffs=sum + B 交叉 + anti-hardcode。

**① REF 16/16 PASS** ✓（negative_selftest.py + check.py __main__ 双证：a-p 全 Y）

**② §4.9 三假 ALL FAIL，distinct first-fails** ✓
- empty_stub        → FAIL first-fail=c（不产 report/summary）
- print_only        → FAIL first-fail=d（identical 输入未报 identical=true/0 diffs）
- core_deleted      → FAIL first-fail=e（无 --- L/+++ L markers）
- 三假 distinct first-fails = {c, d, e} ✓

**③ 6 negatives ALL FAIL，all-neg-FAIL=True** ✓
（empty/print_only/core_deleted/hardcode_a/buggy_linecnt/no_summary；hardcode_a FAIL at f=行号错+o 反硬编码命中）

**④ 右形错值 stub FAIL（判分有牙核心证）** ✓
自构 stub：产对全部文件（spf_diff.py + diff_report.txt + summary.json 7 keys 全齐 + --- L/+++ L/> L/< L markers 全对），
但数值全填 999 + 不 honor trim。实测：
`RIGHT-SHAPE-WRONG-VALUE stub: FAIL(good) a:Y b:Y c:Y d:N e:Y f:N g:N h:N i:N j:N k:N l:Y m:N n:N o:Y p:N`
FAIL 9 conds（d/f/g/h/i/j/k/m/n/p）= 全部值校验条件 → check 验值非仅形状 = **有牙** ✓

**⑤ realbin=0** ✓：pure Python SPF 文本逐行 diff，subprocess 跑 sys.executable（候选 Python 脚本），
gold 重算纯 Python itertools，无任何真实 EDA 工具二进制调用。SPF 是已抽取文本，line-by-line diff 纯计算。
（诚实离线化：原 trace 是 SPF 快照对比，本就无 EDA 工具运行需求）

**⑥ §7.4 红线第 1 条 PASS** ✓：非 vision 任务（文本 diff，无图像/波形图读取），无看图降级风险。

## 判据
判分不实质依赖真实 EDA 工具产物（纯 Python 文本 diff 即可）+ 诚实离线化 + check 有牙（右形错值 FAIL 9 cond）
+ 三假全 FAIL + §7.4 非看图 → **LIVE-NA reconfirm**（与 r2-2026-11-29 旧判一致，无 GAP）。

## 旁注（非本轮修复对象）
- check.py `return (passed, detail)` 元组返回 → 2026-11-24 判分契约运维令范畴（tuple→return True/False），
  非桩体检分类问题（桩体检直调 check() 解包元组正常）；不影响 LIVE-NA 判定，留待判分契约修复轮处理。
- case JSON metadata.k_check/k_rationale=None（check.py 实有 16 cond），属 metadata 补全范畴，非本轮对象。

## 红线守
未改 check.py/断言/阈值/条件/prompt/assets/case JSON，未碰别 shard 文件，未写共享 TSV（concurrent active），
无口径变更不登记 live_eval_changes.tsv。仅写本 daily + MEMORY append。

## 心跳
LIVE-NL: D review=44/485 · SpfLineDiffProduce-001 NA-reconfirm（TSV tag 推迟待 contention 消）
DEDUP: D total=139 · done=50（r2429 裁 3 对已落地）
P0 forge-fix: D queue=0 维持 clear
