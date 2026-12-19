# Forge Fix L2 Upgrade Batch — C Shard 6 Cases (2026-12-12)

> 核验员 2026-12-11 打回 6 条 C shard case，全部要求 L1→L2.live 升级（真实 EDA 执行）。
> 本笔记是下轮 full-budget session 的施工指导。

## 6 条待修 case

| # | case_id | domain | revise 要点 | EDA 工具 | 现状 |
|:--|:--|:--|:--|:--|:--|
| 1 | Gds2Lef-001 | layout_aether | Skipper/pyAether 真跑 GDS→LEF | pyAether/Skipper | jl=[L1], 无 check_live, k=None |
| 2 | LayoutNonUniformScale-001 | layout_virtuoso | 交付件改 .il，真 Virtuoso 执行缩放 | Virtuoso SKILL | jl=[L1], check_live=stub(LIVE-NA return True), 需重写 prompt+check_live+reference |
| 3 | PGAssemblyLVS-001 | pg_layout | 真跑 LVS | Calibre LVS / Virtuoso | jl=[L1], 无 check_live, k=None |
| 4 | SchWireRebuildGen-001 | layout_virtuoso | 交付件 .il 真跑 Virtuoso | Virtuoso SKILL | jl=[L1], 无 check_live, k=None |
| 5 | ScmosCrossProbeCsvGen-001 | layout_aether | pyAether 真跑 hierarchy 遍历 | pyAether | jl=[L1], 无 check_live, k=None |
| 6 | SkillM1ShapeDeleteAudit-001 | layout_virtuoso | SKILL 真跑删 M1 shapes（注意 copy lib 到 session） | Virtuoso SKILL | jl=[L1], 无 check_live, k=18 |

## 施工优先级（按 tractability）

### Tier 1（Virtuoso SKILL errset-load 模式，已有 AutoViaPFAudit-001 先例）
- **SkillM1ShapeDeleteAudit-001**（k=18 已有，pattern = AutoViaPFAudit 同款 errset load + Virtuoso IC617）
  - 注意 revise_comment：copy 库到 session 避免删公共库
  - check_live: session 内 dbCreateLib + dbNewCellView + dbCrtRect(M1 layer) → load candidate .il → dbGetShapes 验证 M1 shapes 已删
- **LayoutNonUniformScale-001**（check_live stub 已存在需重写）
  - prompt 改交付件 = leNonUniformScale.il（非纯 Python）
  - check_live: session 内建 cellview + shapes → load .il → 验证坐标缩放（X×1.1, Y×0.9）
- **SchWireRebuildGen-001**（manifest → .il → 真跑 Virtuoso）

### Tier 2（pyAether 模式，MEMORY r2430 recipe 可用）
- **ScmosCrossProbeCsvGen-001**（pyAether hierarchy 遍历 I_C_Top → 实例路径 CSV）
  - r2430 recipe: attachTechLib="basic" + dbNewCellView + dbCrtInst + readback via cv2.instances
  - 注意 readback 需同 session（跨 session lib 未注册）
- **Gds2Lef-001**（Skipper + pyAether GDS→LEF）

### Tier 3（最重，需 Calibre LVS 真跑）
- **PGAssemblyLVS-001**（pg_layout LVS，需 calibre -lvs 真跑）

## 每条 L2 升级标准步骤（~30-40 min/case）

1. 读 trace + 现有 case（prompt/assets/check.py/reference/negatives）
2. 重写 prompt：交付件改 EDA 脚本（.il / .py），描述真跑场景
3. check_live 非侵入包装：原 check → _check_static_impl 不动 + check_static 收口 + check_live(sess) 新增
4. judge_layers → ['L0','L1','L2.live']
5. reference：真 EDA 脚本（.il / .py）
6. ≥2 negatives（empty_shell / live_neg_broken）
7. .75 eda_flow run_code 自验：ref PASS + negs FAIL
8. test 字段同步 + k_check 更新
9. fixture_norm_gate + negative_selftest
10. live_eval_changes.tsv 登记
11. forge POST /fix

## 本轮处置

- **StarrcReleaseNoteGen-001**：✅ 已修（纯 L1 判分硬化，k 14→18，o/p/q/r 实跑断言，forge pending）
- **CalDrcDeckLint-001**：✅ 已修（concurrent session，CP_RAM_RC env-skip + circular_dep 粒度声明，forge pending）
- **AutoViaPFAudit-001**：✅ 已修（concurrent session，5 key names 披露，forge pending）
- **DrcPatternPkgGen-001**：✅ 已修（concurrent session，y-direction 契约披露，forge pending）
- **DRCDeckWinClean-001**（forge case_id=AutoViaGen-001）：✅ 已修（concurrent session，10-key schema，negative_selftest contract fix by C，forge pending）
- **6 L2 upgrades**：⏳ defer 下轮 full-budget session（每条 ~30-40min，本轮预算不足；🚫 不推半成品 fix_note）
