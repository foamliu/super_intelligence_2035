# trace_deepread: 1788769962156_byhbr (xinqiaoz @ hfeg0plg56, mc=60)

## trace 概览
- session: `1788769962156_byhbr.messages.json`（96782 bytes, 15 msgs）
- user: xinqiaoz · host: hfeg0plg56 · domain: physical_verify (PDK QA 系统)
- 关键词: drc:207 pdk:173 calibre:75 lvs:5 pex:3
- 台账状态: r1753 claim → case (EDA-Eval-DesignFlow-PdkMigrationPhase0Report-001)

## 用户真实意图（原话）
> Read the file at /home/xinqiaoz/PDK_QA/pdkQaSystem/migration_package/README.md, then follow the instructions in /home/xinqiaoz/PDK_QA/pdkQaSystem/migration_package/MIGRATION_SOP.md to complete the task. Do not skip phases, do not complete all phases at once.

执行 PDK QA 系统协作框架迁移的 **Phase 0（环境建立）**：把 `phase1/` 协作资产就位到仓库根、逐项核对环境（git 仓库/三层代码 DRC·common·IMCP/DrcQa.py/Calibre/INSTRUCTIONS 中文规则/规则文档就位），产出 `PHASE0_REPORT.md`，严守 Phase 0 边界（不进 Phase 1 代码理解）。

## assistant 工具链
1. read_files README.md + MIGRATION_SOP.md
2. read_files MIGRATION_SOP.md (中段 100-145 行，Phase 0/1 细节)
3. read_files phase1/INSTRUCTIONS.md + phase1/rules/index.md
4. run_commands: ls pdkQaSystem / phase1/rules / phase1/docs / phase1/business_background
5. run_commands: cp phase1/{INSTRUCTIONS.md,rules,docs,business_background} → 仓库根；ls 验证
6. run_commands: 确认 DrcQa.py(32499B)/common/IMCP 完整(SoftPlug 在)/git 单仓/Calibre 在 PATH
7. run_commands: grep '必须使用中文' INSTRUCTIONS.md (line 23) / cat .gitignore / git status
8. run_commands: cat > PHASE0_REPORT.md (80 行报告)

## 关键产物 / 事实
- 单一 git 仓库，toplevel=仓库根
- 三层代码：DRC/ common/ IMCP/（IMCP 是 → /apps/imctf/.../IMCP/ 符号链接，完整含 SoftPlug）
- DRC/DrcQa.py 存在，32499 字节；DRC 子目录 text/ pattern/ report/
- common/ 含 Checker.py、deckInfo/、designManual/
- Calibre: /apps/mentor/calibre/2020.1_36/aoi_cal_2020.1_36.18/bin/calibre，VCO=aok vs aoi 告警
- INSTRUCTIONS.md「必须使用中文」规则在第 23 行
- rules/ 6 条核心规则；docs/ 6 项；business_background/ 3 份
- 本阶段未做 git 提交

## case 合成决策
- 任务形态 = SOP 分阶段执行 + 环境核对报告（合法真实意图：flow-driving / env-setup / doc-following）
- 沙箱访问不了 hfeg0plg56，故把「环境核对」抽象为读「仓库环境快照 JSON」生成机器可解析 Phase 0 报告的生成器 gen_phase0_report.py
- L0+L1（离线 Python，无需真 EDA 工具；Calibre 等已结构化进快照）
- hidden B 用不同快照（非单一 git 仓库/IMCP 精简无 SoftPlug/DrcQa 28814B/Calibre 2022.4 无 VCO 告警/中文规则行 31/规则 4 条/文档 4 项/业务背景 2 份）验反硬编
- 16 条断言（c0-c15），含 c13 反硬编（A 的 32499/aoi_cal_2020.1_36.18/VCO=aok vs aoi/中文规则行 23 不得泄漏进 B 报告）+ c14 Phase 0 边界
- 3 neg 全 CAUGHT（empty_stub→c0, print_only→c2, core_deleted→c4），first_fail 三档 distinct
- ref solve → check PASS；submit_ref.zip 建好
