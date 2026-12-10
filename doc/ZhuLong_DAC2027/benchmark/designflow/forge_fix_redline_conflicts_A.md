# P0 Forge-Fix 红线冲突报告 · shard A · 2026-12-10 r2205

> **触发**：P0 forge-fix 队列（`GET /api/fixing`）2026-12-10 15:00 快照含 **7 条 shard A** 待修 case。深读 revise_comment 后发现其中 **4 条的核验员诉求与本仓 TASK.md「修复红线（铁律）」直接冲突**，需 benchmark 负责人裁决后再执行。
> **状态**：agent 未执行这 4 条（遵循「不可协商」红线），暂留 fixing 状态，不 POST /fix（不谎报已修）。
> **并行**：另 3 条（MuxForceSynthScript-001 / MkfileUnknownVarFailFastQA-001 / NetlistFailCellPrune-001）由并发 r2205 session 处理，本报告不涉及。

---

## 红线原文（TASK.md P0 第 3 条，不可协商）

> **修复红线**（铁律）：断言条数只增不减、阈值不放宽、条件不删；🚫 不把 `L2.live` 降级 `L1`；🚫 不为「好跑」把 required 降 optional；🚫 `try/except: pass` 包实跑断言。

## 冲突 case 清单（4 条）

| case_id | domain | revise_at | 核验员诉求 | 冲突点 |
|:--|:--|:--|:--|:--|
| EDA-Eval-DesignFlow-PevaveTaskSvDiffAnalyzeQA-001 | digital | 12-10 07:13 | 把 15 条断言精简为 6 条（删 9 条、合并 1 条） | 断言条数只增不减（15→6 违规） |
| EDA-Eval-DesignFlow-PortCatch-001 | digital | 12-10 07:10 | 19 条→5 条核心；删除全部 live 代码；cond r 降层进静态；judge_layers L2.live→L1 | 断言只增不减（19→5）+ 🚫 L2.live 降 L1 |
| EDA-Eval-DesignFlow-PortClsFix-001 | digital | 12-10 07:29 | 「断言该删除的删除，该合并的合并，精简断言」（13 条→更少） | 断言条数只增不减 |
| EDA-Eval-DesignFlow-RailCollapseCheck-001 | eda_other | 12-10 07:24 | 「L2.live 牵强，整体降 L1，删除 L2.live 有关内容；减少断言数量（重复的合并或删除）」 | 🚫 L2.live 降 L1 + 断言只增不减 |

## 附加问题：PevaveTaskSvDiffAnalyzeQA-001 comment 与 case_id 不匹配

该 case 的 revise_comment 第 3 节「case JSON 改动清单」指向文件 `cases/A/EDA-Eval-DesignFlow-PkgVarPassDutTb-001-v2.json`，与 case_id `PevaveTaskSvDiffAnalyzeQA-001` 不一致。疑似核验员粘贴错误（comment 正文全篇讲 PkgVarPassDutTb 的 6 条断言重写）。**即使红线允许，此条也无法确定改哪个 case 文件**，需核验员澄清。

## 冲突本质

核验员（forge 平台）系统性要求「精简断言 / 降级 L2.live」，而 TASK.md 红线明确「断言只增不减 / 🚫 L2.live 降 L1」。两种权威冲突：

- **红线视角**：断言只增不减 + 不降级是 benchmark 质量护栏，防止 agent 单方面削弱 case 牙口。agent 不得越线。
- **核验员视角**：over-asserted / L2.live 牵强的 case 应精简，否则 brittle / 名不副实。

## 待裁决（需 benchmark 负责人定调）

1. **断言精简**：核验员明确要求「减少/合并断言」时，agent 是否可执行？（红线字面禁止；但核验员是 forge 质量门，其明确指令是否构成红线例外？）
2. **L2.live 降 L1**：核验员判定「L2.live 牵强」要求降级时，agent 是否可执行？（红线明令 🚫；但「牵强的 L2.live」保留是否反而损害 benchmark 真实性？）
3. **PevaveTaskSvDiffAnalyzeQA-001**：comment 与 case_id 不匹配，需核验员重新出具正确 comment。

## 建议处置（裁决前）

- 4 条 case 暂留 `fixing` 状态，agent 不擅自执行红线违规改动，也不 POST /fix 谎报已修。
- 若裁决为「核验员指令优先」：agent 按各 comment 执行（含断言精简 + L2.live 降级），并在 MEMORY 标注「依裁决越过红线」。
- 若裁决为「红线优先」：agent 向 forge 回写 fix_note 说明红线冲突，请核验员改提「断言不减、L2.live 不降」的等价诉求（如：合并冗余但补新增断言维持总数、强化 L2.live 使其不牵强）。
- **折中建议**（若负责人认可）：对「断言冗余」类——允许合并重复断言，但必须同步新增等量或更多独立断言，保持 k_check 只增不减；对「L2.live 牵强」类——不降级，改为强化 live 判据（移除牵强条件、补真实工具产物校验），保持 judge_layers 含 L2.live。

---

> 本报告由 shard A r2205 session 生成。并发 r2205 session 正在处理另 3 条 P0 case + audit_A 持久化，本文件为新增独立文件，无碰撞风险。
