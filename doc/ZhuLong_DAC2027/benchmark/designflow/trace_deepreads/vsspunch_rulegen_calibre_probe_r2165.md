# VssPunchRuleGen-001 — Calibre SVRF 实跑探针 (r2165, 2026-12-06)

> **目的**：验证 r2163 §3 check_live 设计的 GDS-text 合成 + calibre 编译路径，
> 为 check_live-only L2.live 升级去风险。
> **结论**：r2163「VssPunchRuleGen-001 是干净 check_live-only 候选，reference 已用真 SVRF 语法」
> 结论被**部分推翻**——golden_B.rule 虽无虚构 FILL MODE 语法（r2163 对），
> 但含 4 行**死标量变量声明**（`HOLE_X/HOLE_Y/HOLE_PITCH/ENC = <num>`），
> 真 calibre -drc 拒绝编译（SYN1/SYN3），check.py 16 静态 regex 全过（通病A 牙真实存在）。
> L2.live 升级需先做小 reference 修复（删 4 死行）再 check_live。

## 0. 探针方法（.75 hfhds201 eda_flow session）
1. 本地 stdlib 合成最小 GDSII（cell `pwr_top`：M1 box 88/0 + M2 box 91/0 + V1 box 90/0
   + TEXT `vss!` on M1_pin 88/251 + M2_pin 91/251，precision 2000，408 bytes）。
2. sed golden_B.rule 模板把 LAYOUT PATH / out_gds 指到 workdir。
3. `calibre -drc -turbo -hier probe.rule`（v2020.1_36.18 @ /apps/mentor/calibre/...）。

## 1. 实测结论（逐 variant）

| variant | 改动 | calibre exit | SVRF compile | 错误 |
|:--|:--|:--|:--|:--|
| probe.rule (原 golden_B 模板) | 无 | 4 | ❌ FAIL | `SYN3 line 21 ENC = 0.003 missing name preceding =` |
| probe2.rule | `ENC` → `ENC_VAL` | 4 | ❌ FAIL | `SYN1 line 18 HOLE_X = 0.06 unrecognized operation` |
| probe3.rule | 删 4 死标量行 (HOLE_X/Y/PITCH/ENC_VAL) | 4 | ✅ **PASS** | `STANDARD VERIFICATION RULE FILE COMPILATION MODULE COMPLETED`；后续仅 `Cannot determine DRC RESULTS DATABASE`（runtime config 错，非 SVRF 语法错）|

**根因**：golden_B.rule 的 4 行 `HOLE_X/HOLE_Y/HOLE_PITCH/ENC = <num>` 是**死标量变量声明**
（值从未被引用，via_region/RECTFILL/STEP 全用字面量）。Calibre SVRF 不支持这种裸标量赋值：
- `ENC` 是 SVRF 保留关键字（enclosure 检查操作）→ SYN3
- `HOLE_X/HOLE_Y/HOLE_PITCH` 被当 operation 名解析失败 → SYN1

check.py 16 条静态 regex 只检查字面值出现（如 `RECTFILL 0 0 0.06 0.08`），
**不检查整份 deck 是否 SVRF 合法**——故 golden_B.rule 静态全过、真 calibre 拒绝。
这正是通病A 的牙（真实 trace 跑 calibre DRC，benchmark 降级为静态 regex）。

## 2. GDS-text 合成路径验证
- 本地 stdlib 合成 GDSII（408 bytes，含 TEXT 记录）成功。
- calibre 成功读取该 GDS（SVRF compile 阶段不报 GDS 错；probe3 已进入 licensing 阶段）。
- **GDS-text 合成方案可行**（r2163 §3 难点「GDSII TEXT 记录合成」已去风险）。

## 3. 修正后的 L2.live 升级路径（r2163 §3 → r2165 修正）
r2163 说「check_live-only 增量，不需重写 reference」——**部分错误**。实际需：

### 3a. reference 小修复（删 4 死行，非重写）
- `golden_solution.py` L84-87：删除 4 行 `W("HOLE_X = ...")` 等（或改为纯注释行 `// HOLE_X = ...`）。
- `golden_A.rule` / `golden_B.rule` / `golden_B2.rule` / `golden_B3.rule`：删除对应 4 行。
- check.py 的 16 条静态断言**不受影响**（它们断言 RECTFILL/STEP/via_region 字面值，不断言死变量）。
- 自验：fixed golden_solution.py 生成 out_A.rule == fixed golden_A.rule；check.py 16 条仍全过。

### 3b. check_live 设计（4 条 live 断言 q-t）
非侵入包装：原 `check`（16 条 a-p）→ `_check_static_impl` 一字不动 + `check_static` 收口
（现有 check_static wrapper 复用）+ `_check_live_impl(sess)` 新增 + `check()` 兼容 dict。

`_check_live_impl(sess)`：
1. 提取候选 `gen_vss_punch_rule.py` from submit.zip；在 .75 跑它 on config_B → out_B.rule。
2. 在 .75 用 stdlib 合成最小 GDSII（cell `<B.primary>`：M1 box + M2 box + V1 box
   + TEXT `<B.net>` on M1_pin + M2_pin，gds 号取自 config_B.layers）。
3. sed out_B.rule 把 LAYOUT PATH / out_gds 指到 workdir 临时路径。
4. `calibre -drc -turbo -hier out_B.rule` → 断言：
   - **q_live**：SVRF compile 阶段无 SYN/INP/OLS/LAY/LOC/TYP/NUM 错（grep `ERROR: Error ... on line`，
     允许 `Cannot determine DRC RESULTS DATABASE` / layout-not-found 类 runtime 错）。
   - **r_live**：fixed golden_B.rule（judge 内置）同样 compile 无 SVRF 错（sanity baseline）。
   - **s_live**：候选 out_B2.rule（config_B2 跑）也 compile 无 SVRF 错（杀 B-only 硬编码）。
   - **t_live**：live_neg（known-bad deck，如把 `DFM SPEC FILL SHAPE` 改 `DFM SPEC FILL SHAP` 拼写错）
     静态全过 16 条但 calibre 必编译 FAIL（证明 live 层有牙）。
5. 工具缺失（calibre 不可达）→ env_skip（WARN），不阻塞 check_static。

### 3c. case JSON 更新
- `test`：check.py 同步（含 _check_live_impl）。
- `judge_layers`：`[L0,L1]` → `[L0,L1,L2.live]`。
- `test_rationale`：16 → 20（16 static + 4 live）；k_check 同步。
- 3-way sha 同步（JSON.test == check.py == metadata.test_md5）。
- `live_eval_changes.tsv` 追加登记行。

## 4. 预算评估
- reference 小修复（删 4 行 × 5 文件）：5 min。
- check_live（4 断言）+ GDS-text 合成函数：15 min。
- .75 端到端自验（ref compile PASS / live_neg compile FAIL / env-skip 本机）：10 min。
- case JSON + 3-way sha + 登记 + commit：10 min。
- **总 ~40 min**（独立 dedicated 周期，符合 r2163 预算估计）。

## 5. 本轮处置
- 未触任何 case JSON / check.py / reference / golden（纯探针）。
- 推翻 r2163「干净 check_live-only」结论：实际需先小 reference 修复（删 4 死行）。
- GDS-text 合成难点已去风险。
- .75 session 已 declare_done + close。
