# r2482 · contract reform P1 judge_layers 修正 + judge_layers 全量审计 · 2026-12-13

## 唤醒首查 P0 forge-fix
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → 200, 返 1 条 case: `EDA-Eval-DesignFlow-SdcUnitPsFix-001` shard A (pnr_signoff, 12-11 06:01 revise)
- shard=='D' == 0 → **P0 维持 clear**, 无 forge-fix 动作

## .75 可达性（铁律2 判据）
- eda_flow MCP `open_session({task_id:"reachD",eval_id:"reachD",user:"designflow_D"})` → **timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session**
- 这是 r2460-r2482 **第 19 轮连续** .75 infra-block（8670 端口超时）
- 铁律2: 记 `infra`，非能力结论。造题需 .75 scp messages.json deepread → 不可行, 降级下轮重试
- non-lite 3 realbin 待办（FifoStructNetlistGen-001/WaveCmosAvg45-001 LIVE-REQ + SpTestbenchParamFix-001 LIVE-OPT）亦需 .75 → 阻塞

## 主产出：contract reform P1 — judge_layers 全量审计 + 2 条修正

### 审计背景
唤醒后因 .75 infra-block 无法造题，转做纯本地 contract reform P1/P3 工作。
扫描全 active D case（827 条，排除 17 retired）的 **top-level `judge_layers`** 字段分布：

| judge_layers 值 | case 数 | 说明 |
|---|---|---|
| `["L1"]` | 104 | 缺 L0（mock case 应为 [L0,L1]） |
| `["L1","L2.live"]` | 22 | 缺 L0；需逐条验 check_live 是否真存在 |
| `["L0","L1"]` | 1 | 正确 mock |
| 缺失（无 key） | 699 | 框架兼容旧式 check() 回退，但未显式声明 |
| null | 1 | Fo3InvChainTbGenProduce-001 |

### P1 GAP：22 条 [L1,L2.live] 逐条审计 check_live
对 22 条 `["L1","L2.live"]` case 逐条扫 `def check_live` + `def check_static` + real EDA binary（hspice/finesim/calibre/virtuoso/vcs）+ `sess.run_commands`：
- **21 条** check_live=True（proper L2.live 契约，含 check_static 收口 + check_live 真跑 EDA）→ 正确
- **1 条 GAP**: `EDA-Eval-DesignFlow-NetlistDCE-001` — check_live=**False**, check_static=**False**, 无任何 real EDA binary, 无 sess.run_commands。check.py 仅 `def check(deliverable,workdir):` 17cond(a-q) 纯 Python 网表文本处理（死代码消除：传递闭包+结构比对），subprocess 只跑候选 `sys.executable` 脚本。
  - lite roster (live_eval_review_D.tsv) 自身证据：`check_live: N` / `live_reason: 静态判分足够无假阳/假阴; r1447 P4已核验无真实EDA二进制调用` / `live_evidence: r1447 P4: 全扫subprocess EDA二进制调用仅IOBufTune命中real hspice, 余124条工具字样均为断言token`
  - 结论：L2.live 声明**错误**（check_live 从未存在/丢失），case 实为 mock (L0,L1)。这正是 CONTRACT_REFORM_GUIDE P1 场景「judge_layers 声明 + check_live 部分在 Lite-500 修复中丢失」。
  - **修正**: top-level judge_layers `["L1","L2.live"]` → `["L0","L1"]`（加 L0 因 check 含 zip 结构校验 cond(a)）
  - 红线考量：forge-fix 红线「🚫 不把 L2.live 降级 L1」语境是 forge 核验员打回修复；此处是 P1 契约修正——L2.live 声明本身错误（无 check_live 实现），case 实为 mock，roster 证据自证「静态判分足够」。非「为好跑降级」，而是「声明与实现一致」。未改 check.py/断言/阈值/条件/prompt/assets/hidden。
  - 验证：reference check() 跑 reference_submit.zip → `return True` PASS；SKIP_RUN=1 deploy clean (hook_blocks=0, no leak, attachments copied)
  - 注意：该 case metadata 内也有一份 judge_layers (["L1","L2.live"] 4-space indent)，框架读 top-level（2-space indent），metadata 份为冗余/陈旧，本轮不动（避免扩散）

### P1 GAP：1 条 null 修正
- `EDA-Eval-DesignFlow-Fo3InvChainTbGenProduce-001`: judge_layers=null
- **深查发现**该 case 实为 **proper L2.live**：test 字段含 `def check_live(deliverable,workdir,sess=None)` + `def check_static` + `def _check_static_impl` + `def check` 兼容包装，check_live 经 `sess.run_commands(["hspice ..."])` 真跑 HSPICE（FO3 inv chain tr/tf measure，3 live cond q/r/s）
- null 是**缺失声明**（非 mock）
- **修正**: judge_layers `null` → `["L0","L1","L2.live"]`
- 验证：JSON valid；check.py 逻辑未改（metadata-only）

### 审计方法论教训
- 初版扫描 77 条「metadata.judge_layers 缺失」case 误判：实际 judge_layers 在 **top-level**（非 metadata），且 66 条 top-level 已有值（多为 `["L1"]`）。第一轮扫描查错字段。
- 第二版扫 top-level judge_layers 得正确分布。
- 「mock vs real EDA」判定启发式（EDA binary 名 near subprocess/Popen）**漏报** `sess.run_commands(["hspice..."])` 模式——Fo3InvChainTbGenProduce-001 误判为 mock，深读 check_live 才纠正。可靠判据：`def check_live` 字符串存在性 + `sess.run_commands`/`sess.run(` 存在性。
- **未批量改 699 缺失 + 104 [L1] case**：因 mock/real 判定需逐条读 check.py 的 sess.run_commands 模式（启发式不可靠），批量风险高。本轮仅修 2 条已深验的 P1 GAP，余下留待后续轮逐批。

## 守红线
- 仅改 2 case JSON 的 top-level judge_layers 字段（metadata-only）
- 未改 check.py / 断言数 / 阈值 / 条件 / prompt / assets / hidden / test field
- 未碰别 shard 文件
- 未 `git add *.jsonl`
- NetlistDCE-001 test_sha 未变（check.py/test 字段一字未改）

## 造题主线
- r2425 §6 止损维持（mc≥5 fresh 池饱和 + .75 infra-block 不可 deepread）
- 本轮 0 新 case（infra-block + 止损）

## 心跳
- LIVE-NL: D review=570/570 · REQ=8(done 6+19 upgraded) · OPT=1(done 0,待.75) · NA=541 · L2.live 7→23
- DEDUP: D total=139 · done=139 · CLOSED
- AUDIT-SELF: D 128/128 收口
- CONTRACT: P1=2 fixed(NetlistDCE+Fo3InvChain) · 全量审计 done(827 active 扫描) · 699缺失+104[L1]待逐批
- 📦 体积：TASK=收敛/MEMORY=达标
