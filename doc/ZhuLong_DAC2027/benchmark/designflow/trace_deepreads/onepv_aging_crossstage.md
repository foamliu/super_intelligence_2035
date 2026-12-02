# Deep-read: 1795069974535_onepv (tongfanl @ hfeg0plg99, mc82)

## 来源
- session: `1795069974535_onepv.messages.json` (1.36MB, 321 msgs)
- scan: `ssh_eda_search_20261130_041358/summary.tsv` (hspice-leading, non-wel/joeyl/t0002965)
- keywords: netlist:861; waveview:23; pyaether:21; aether:11; hspice:10; verilog:5; rtl:3; skipper:2
- 跨 4-shard ledger sids(5008) 去重 → fresh（B 台账未用过）
- 兑现 case: `EDA-Eval-DesignFlow-AgingCrossStagePairCompareProduce-001` (shard B, spice_sim, L1)

## 真实任务
tongfanl 在 hfeg0plg99 上对 **DSCQA Aging（老化）仿真矩阵**（FineSim/PrimeSim，
`MatrixRun_Netlist_SpfBA_20261106PM_DDR6TOP_PowerFill_V0d9_Rev02_t01_COMPRESS_Aging`）
做**跨阶段(Pre↔Step2)结果对比**。MatrixRun 文件夹下每个 vector = 一个 `primesim.<name>[_step2]`
子目录，用内部工具 `bmatrix_tf` 解析 `compare.rep`：
- `bmatrix_tf -A` → 逐 vector 的 Pass/Fail 状态
- `bmatrix_tf -F -count` → `Total Error Count`（解析 compare.rep）

**两类对比**：
1. 类型一（老化诱导新失败）：Pre=Pass & Step2=Fail。Step2 名 = `primesim.<name>_step2`，
   去 `_step2` 后缀与 Pre 配对。assistant 跑 47 文件夹（Pre+ODT_Pre+21 个 _step2）收集状态缓存，
   找到 4 个 Poststress vector（集中在 HTOL/LTOL_1008hr）。
2. 类型二（一致失败错误数对比）：Pre=Fail & Step2=Fail，对比二者 `Total Error Count` 是否一致，
   不一致要报告。

## 关键纠错（红线来源）
用户 msg83/206/214 纠错：报告的类型一/二必须**只建立在「Step2 Sim 真正跑完」的 vector 上**
——有 `compare.rep`、无 `.running`、`bmatrix_tf -dir` 判 Pass/Fail。有 `.running`/`wait_for_eageba`
的（如 HTOL Poststress005 TT，目录有 `.running`+`wait_for_eageba.sh`，job 被 re-submit）**不得**
当 Pass/Fail 下结论。assistant 之前信任 `bmatrix_tf -A` 的 "Fail" 标签而没独立核验 sim 是否跑完，
导致误报。后把「跑完门」红线固化进 `Aging_sim_debug` skill 的 `aging_analyze.py`（逐条 finished
核验）和 SKILL.md 正文第 4 条红线。

assistant 在 editor quoting 上反复挣扎（msg245-300 多次 corrupt `aging_analyze.py` 的正则行，
最终用 Python writer 脚本绕过 editor），与本 case 无关（本 case reframe 后纯标准库文本解析）。

## Reframe（便携化）
活体 `/rundata/dscqa_sim/...` 项目树 + 内部 `bmatrix_tf` 工具 + PrimeSim/FineSim license 不便携。
抽**跨阶段配对 + 类型一/二分类 + 跑完门**内核为便携 produce：
- 输入 = MatrixRun 树（Pre/ + Step2/，primesim.<vec>[_step2]/ job 目录，内含 `compare.rep` +
  可选 `.running`）。`compare.rep` 用真实格式子集：`Compare Result: PASS|FAIL` +
  `Total Error Count: N`。
- 跑完门 = 无 `.running` + 有可解析 `compare.rep`。**陷阱**：`.running` + 过期 `compare.rep`
  （FAIL）同时存在 → 仍判未跑完（真实坑）。
- 配对 = Step2 `primesim.<vec>_step2` 去 `_step2` ↔ Pre `primesim.<vec>`。
- 分类：TYPE1=PASS→FAIL（方向性）；TYPE2=FAIL/FAIL 且 err 不同；FAIL/FAIL 同 err=consistent；
  FAIL→PASS=recovered；PASS→PASS=healthy。配对但任一侧未跑完→excluded。

## 有牙设计
- hidden tree_B（names w01-w10）≠ visible A（v01-v10），values/counts 全异。
- 牙齿①方向性：B w01 (FAIL→PASS) 不得进 type1。
- 牙齿②同 err：B w04 (FAIL/FAIL err=5/5) 不得进 type2。
- 牙齿③跑完门：B w07（.running + 过期 FAIL compare.rep）必须 excluded，不得进 type1。
- 14 断言独立重算 expected_B + expected_A，跑 SUT on B + round-trip A。

## 与已有 case 区分
- `AgingSimMatrixProgressProduce-001`（r1671 tuh6e）= sim-matrix **进度状态聚合**
  (done/running/failed/not_started，从 si.out/finesim.elog)。
- `MatrixrunAgingNr2SplitProduce-001` = nr2 split。
- `AgingDirSeparateTransform`/`AgingScriptAnalyze`/`PumpcoreAgingDeckGen` = 异内核。
- 本 case = **跨阶段 vector 级配对 + 类型一/二分类 + 跑完门**，内核全异。

## selftest
- solve.py GOLD: PASS (A 报告 type1={v02}/type2={v03(3,7)}/excluded={v06,v07,v08}；B type1={w02,w03}/type2={w05(6,9),w06(2,8)}/excluded={w07,w08})
- 5 negatives 全 FAIL：empty(无输出)/hardcoded_A(type1={v02}≠{w02,w03})/ignore_gate(w07 进 type1)/skip_type2(type2=∅)/bidirectional_type1(w01 进 type1)
- SKIP_RUN=1 框架自验：3 附件部署 + 无 check.py/reference/hidden 泄漏 ✓
