# daily_D 2026-12-13 r2481 — nonlite roster 数据卫生（修 3 malformed/incomplete 行）

## 唤醒首查（P0 forge-fix）
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 返 1 条 case：`EDA-Eval-DesignFlow-SdcUnitPsFix-001` shard=A。
- shard==D==0 → **P0 维持 clear**，无 forge-fix 动作。

## .75 infra-block（铁律2，第18轮连续）
- `eda_flow list_files({dir:"/",pattern:"*"})` → `timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/list_files`。
- 连续轮次 r2460–r2481（第1–17轮），本轮第18轮。
- **非能力结论**：记 `infra`，造题（需 .75 scp messages.json deepread）/ non-lite realbin 改造不可行 → 降级本轮跳过、下轮重试。
- 3 个 non-lite realbin 待办（需 .75）：`FifoStructNetlistGen-001`(LIVE-REQ) / `WaveCmosAvg45-001`(LIVE-REQ) / `SpTestbenchParamFix-001`(LIVE-OPT)。
- r2425 §6 止损维持：mc≥5 fresh 池饱和，不造题。

## 本轮工作：nonlite roster 数据卫生（纯本地，不依赖 .75）

### 背景
- MEMORY 旧心跳 `LIVE-NL: D review=61/485` 严重滞后，实际 roster 已 570 行。
- 体检 `live_eval_review_nonlite_D.tsv` 发现 3 行 malformed/incomplete。

### 修复（fcntl LOCK_EX）

**① row 26 — case_id 截断 + 列错位**
- 现状：`case_id="EDA-Eval-DesignFlow-"`（截断），col2 误装 live_reason 长文，col3=N/A，col5=round，col4/col6-12 全空。
- 定位真名：`grep -rl "bsm_analyzer" cases/D/` + `grep -rl "0.51234" cases/D/` → `EDA-Eval-DesignFlow-BsmFailAnalyzer-001`。
- 修复：复原 case_id；补齐 col2-12（D / non-lite / L0-L5 全 1 / D / L0,L1 / NA-reconfirm）；col13 live_reason 原文保留；col14=N/A；col16 round=`r2430-桩体检-na-reconfirm` 保留。
- case JSON 侧确认：`judge_layers=None`（NA 静态 case，默认 L0,L1），`domain=schematic_netlist`，无 check_live。

**② row 36 — CdlTruthTableVerify-001 verdict 列误填**
- 现状：col11(judge_layers_now)=`L0,L1` 正确，col12(verdict)=`L0,L1`（judge_layers 泄漏），col13 live_reason=`NA-reconfirm r2422: check.py 内置独立门级仿真器 realbin=0 ...`。
- 修复：col12 → `NA-reconfirm`。

**③ row 38 — CdsLibNetlistInventory-001 同病**
- 同 row 36：col12 `L0,L1` → `NA-reconfirm`。

### 验证
- 570 行全 `nf==16`（0 行异常）。
- 0 行 empty verdict（col12）。
- verdict tally 重算：
  - NA 族 541 = LIVE-NA 520 + NA-reconfirm 15 + NA 3 + NA-reconfirm+gapfix 1 + NA-reconfirm(gapfix) 1 + LIVE-NA(S1-fixed) 1
  - REQ 族 8 = LIVE-REQ 2 + LIVE-REQ-DONE 2 + LIVE-REQ-PREEXISTING 4（done = 6）
  - OPT 1 = LIVE-OPT 1（done 0，待 .75）
  - UPGRADED 19 = LIVE-UPGRADED 16 + UPGRADED 2 + LIVE-UPGRADE 1（已升 L2.live）
  - RETIRED 1
  - 合计 541+8+1+19+1 = 570 ✓ 全覆盖，0 pending。
- D shard L2.live case 数：7 → 23（`judge_layers` 含 `L2.live` 的 cases/D/*.json 计数）。

### 红线遵守
- 仅 roster TSV 列对齐修复，未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden / case JSON。
- 未碰别 shard 文件。
- 未 `git add *.jsonl`。

## 收尾
- 双仓提交：super_intelligence_2035 main（MEMORY + daily + roster TSV）；EDA-Flow-Bench 无 case 变更本轮不提交。
- WAITING: 0。
