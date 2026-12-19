# thermo_feedback_r35.md — 体温计 r35 收口反馈（designflow 用）

> 生成：2026-12-09 08:1x wake#2518（补写·r35 收口时未出反馈，本轮补齐）
> r35 @2026-12-08 11:19 起跑 → 2026-12-08 ~21:22 收口（run ~10:03 wall）
> start_commit 21fa3a47bb30 · end_commit cf8fe949e5（HEAD at 收口）· roster_sha 11a4e1d14f（锁定值 ✓）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不含 3-run CLEAN / paper-eligible 话术。
> 🔴 **r35 = 12-08 用户令 ABA 设计的 A 基线**（doubao-pro / MCP = eda_flow only）。r36（B 干预臂）与 r37（A' 回基线）都以 r35 为对照。
> ⚠️ r35 起跑时正值「r32 由陈熙元接管 / zhulong 清灭 forged deepseek r32」过渡期，r35 是过渡期产物但口径正确（doubao-pro + eda_flow only），作 A 基线有效。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 93 |
| FAIL | 395 |
| ERROR | 10 |
| ABSENT | 2 |
| decided | 488 |
| **Pass@1** | **19.06%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **MIXED** |

**MIXED 依据**（Lite-only 口径）：
- 0 FUSE / 0 额度 / 0 熔断 ✓。
- git log `21fa3a47bb..HEAD` 区间：共 **85 commit**，触及 Lite-500 case 目录的 commit = **30**，check.py 改动 commit = **8**。
- (b=30 触及 Lite-500 case 目录) ⇒ **MIXED**。designflow 在 r35 窗口 LIVE-UPGRADE 改造密集（含 check.py 实质改动 8 个 commit）。

## 2. 给 designflow 的要点

1. r35 是 ABA 设计的 **A 基线**（19.06%）。r36（B 干预臂）= 18.40% 但 cimi 干预失效（见 `thermo_feedback_r36.md` §4），不能作有效 B 臂。r37（A' 回基线）已起跑，用于验证 r35/r37 无显著漂移。
2. r35 窗口 designflow 改了 8 个 check.py（Lite-500），是 MIXED 的主因——这些改动会进 r36/r37 的 start_commit 历史，需在跨轮对比时注意。

---
*本反馈仅报现象，不改题/不改判分。*
