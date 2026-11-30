# trace_deepread: kpi05 (1795510463895_kpi05) — LPDDR6 JEDEC KG ODECC/ECS table extraction

- **session**: 1795510463895_kpi05.messages.json
- **user/host**: eva1li @ hfeg0pkn003
- **mc**: 43 (verilog:845;netlist:9;rtl:6;systemverilog:2;.def:1) — kw 误导，真实任务是 JEDEC KG 查询
- **size**: 831876 bytes, 194 msgs
- **claim**: r1811 (digital), 2026-12-01
- **status**: DEBT（深读完成，合成让位 time budget；下轮交付）

## 真实任务（user msg[0]）
> 从JEDEC文档中抽取on-die ecc功能点，并描述检查点，生成出表格

agent 用 `lpddr6-jedec-kg` skill（知识图谱 YAML）查 LPDDR6 spec，写 Python 脚本扫 mode_registers.yaml / states.yaml / rules.yaml，产出 ODECC 功能点 + 检查点表格。session 后段用户继续问 nACU（激活计数器更新）等其它话题——多主题咨询会话，case 取**第一个子任务（ODECC 表）**。

## KG 源（.75 共享挂载，可作 attachment）
`/apps/imctf/cad/ai/agent/system_config/current/skills/lpddr6-jedec-kg/_internal/instances/`
- mode_registers.yaml (121KB) — 含 ECC/ODECC/ECS MR 定义
- states.yaml (2.7MB)
- rules.yaml (802KB)
- procedures.yaml (27KB)
- timing_parameters.yaml (283KB)
- counters.yaml, dramconfigs.yaml, commands.yaml

### ECC/ODECC/ECS 命中（mode_registers.yaml grep）
- L1327 `Write Link ECC Mode`
- L1339 `RECC/REDC (Read Link ECC/EDC Mode)`
- L3563/3664 `Write Link ECC MBE Fault / Write Link EDC SBE/MBE Fault`
- L3569/3670 `Write Link ECC SBE Correction Attempted`
- L3575/3676 `On-die ECC MBE Fault`
- L3799 `Auto ECS On`
- L3805 `ECS Reset`
- L3811 `ECS Flag Reset`
- L3817 `Auto ECS State Entry`
- L3823 `Manual ECS On` / `ECS support` (Table 382 — ECS MR Information Summary Table)
- L3848 spec conflict: MR111 OP[3] Auto ECS State Entry vs OP[5] (Notes 矛盾，主定义行作 golden)
- L3879 `ECS CE Address Log Update Support`
- L3885 `On-die ECC MBE fault source indicator`
- L3891 `ECS UE Flag`
- L3897 `ECS CE Flag`
- Table 381 — ECS Error Types; Table 382 — ECS MR Information Summary Table

## 造题蓝图（下轮直接合成）
- **task_id**: EDA-Eval-DesignFlow-OdeccEcsTable-001
- **domain**: digital（JEDEC spec 抽取；A shard）
- **档**: B 档 synthesized（A 档 trace-faithful：用 user 原话「从JEDEC文档中抽取on-die ecc功能点，并描述检查点，生成出表格」）
- **prompt**: 用户原话 + 给出 KG instances 目录路径，要求产出 ODECC/ECS 功能点表格（markdown 或 CSV）
- **attachment A（可见）**: mode_registers.yaml 的 **ECS MR 子集**（MR111/MR112 等含 ECS/ODECC 字段的切片，~2-3KB）+ Table 381/382 引用
- **hidden B**: mode_registers.yaml 的**另一切片**（Link ECC MR + On-die ECC MBE 字段，不同 MR/OP），结构与 A 不同（不同 MR 编号、不同 OP 位、不同 function 名）
- **deliverable**: outputs/submit.zip 内含 odecc_table.md（markdown 表）+ odecc_table.csv
- **check()（≥8 断言）**：
  1. zip 解开含 odecc_table.md + odecc_table.csv 两文件
  2. 表格行数 ≥ N（B 中隐藏的 ODECC/ECS 功能点数）
  3. 含 `On-die ECC` 字串（ODECC 主题）
  4. 含 `ECS` 字串
  5. csv 可被 csv.reader 解析，列数一致
  6. 表格含 B 中隐藏的特定 MR 编号（如 MR111）及其 OP 位定义
  7. 含 `Auto ECS` / `Manual ECS` 两个 ECS 模式
  8. 含 `MBE`（multi-bit error）故障类型
  9. 含 `CE Flag` / `UE Flag` 字段
  10. 退化提交（空壳/只 print 期望/删核心）全 FAIL
- **真跑**: subprocess 解 zip + python csv 解析候选表 + 与 B 隐藏字段比对
- **随机化**: B 中抽 3 个 MR 的 OP 定义随机顺序校验
- **negative**: (a) 空壳 (b) 只 print "On-die ECC table done" (c) 删核心列的表

## 自验清单（下轮）
- reference 解跑 check() PASS
- 三假提交全 FAIL
- negative_selftest.py 全 FAIL

## 子任务去重声明（1-trace-1-case 互斥）
本 trace 仅取 ODECC 表子任务。若后续有人在本 trace 造 nACU 解释题，须在 case JSON metadata 声明 subtask_id + sibling_cases。
