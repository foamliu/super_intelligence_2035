# DrcDeckOptimize 通病A calibre probe — r2194 (2026-12-06)

## 目标 case
- **C/EDA-Eval-DesignFlow-DrcDeckOptimize-001** — `metadata.status: retired` (r1645 dedup;
  retire_note: same trace 1791444783469_mwoue + same user intent as **A/DRCDeckOpt-001**;
  A-side stricter 17 assertions vs C-side 15; retire weaker C-side; check_same_sha=0).
- ⚠️ **C-side is RETIRED → excluded from build_jsonl → 通病A upgrade has NO effect on C-side.**
  本次 probe 实现了完整 check_live 设计并 .75 端到端验证，但因 case 已 retired，**全部改动已回滚**。
  **A/DRCDeckOpt-001 是 active 方（17 断言），通病A 升级应由 A shard 承担**（非 C 域）。

## 通病A 病害（.75 hfhds201 calibre v2020.1_36.18 端到端确认）
deliverable = `drc_deck_optimizer.py` 修改 DDR5TOP DFM Calibre DRC deck（R_C_MT2_F_01_M /
R_C_M0C_ENC_01_H/02_H / R_C_PCU_S_06_H）。静态 15 conds a-o 仅 regex 匹配优化 token 出现，
不验 SVRF 语法 → 候选可 emit 结构坏 deck 过静态。

### 3 类 calibre 拒绝模式（静态全盲）
1. **NUM3** — `SIZE MT2_CORE BY -0.35 UNDEROVER`（负数 + UNDEROVER 非法）。
   - `SIZE ... BY 0.35 UNDEROVER`（正）→ COMPILE_OK
   - `SIZE ... BY -0.35`（负，无 UNDEROVER）→ COMPILE_OK（负数无 UNDEROVER 合法！）
   - `SIZE ... BY -0.35 UNDEROVER`（负 + UNDEROVER）→ COMPILE_FAIL NUM3
   - **REF bug**: gold solver 原 emit `mt2_inner = SIZE MT2_CORE BY -0.35 UNDEROVER` → calibre 拒。
     修法: drop UNDEROVER on shrink line (`SIZE MT2_CORE BY -0.35`)；静态 cond(f) 仍匹配子串。
2. **RES2** — undefined layer name（e.g. 硬编 M0_Final 在 B deck 仅定义 M0C_Remain → RES2）。
   控制牙: drop `M0C_sub = M0C_Total INTERACT mt2_edge` 定义行 → A0 引用未定义 M0C_sub → RES2。
3. **SYN8** — unpaired brace（e.g. ENC_01_H 闭合 `}` 缺失）。

### judge-built preamble（valid SVRF，已 .75 验证 COMPILE_OK）
关键: 原 deck 用 `X = LAYER MAP 100 DATATYPE == 0`（**非法** → SPC2/OLS1）。judge preamble 用
`LAYER MAP <n> DATATYPE 0 <n> LAYER <name> <n>`（valid）。preamble 含:
```
PRECISION 5000 / LAYOUT SYSTEM GDSII / LAYOUT PATH "AAAA.gds" / LAYOUT PRIMARY "AAAA"
LAYER MAP 100..302 (M0C_CORE/ADD/ARRAY/Second/Remain, MT2_CORE, PCU_CORE, PCall, BORD_CORE)
M0C_First = OR ... / M0C_Total = OR ... / PC_Total = PCall AND BORD_CORE
M0_Final = COPY M0C_Remain   # ★ A deck 用 M0_Final, B deck 用 M0C_Remain (同 GDS 104)；
                              #   cross-input anti-hardcode 必须在 preamble 同时定义两个名
```
wrap_compile.sh: `touch AAAA.gds; timeout 120 calibre -drc "$deck"`; COMPILE_OK =
log 含 "STANDARD VERIFICATION RULE FILE COMPILATION MODULE COMPLETED" 且无 "ERROR: Error "。

### check_live 4 conds q/r/s/t（设计已验证，因 retired 未落库）
- q 控制牙: preamble + golden_B blocks 去掉 M0C_sub 定义 → 必 COMPILE_FAIL(RES2)；否则 env_skip
- r golden: fixed-ref B 输出 4 blocks + preamble → 必 COMPILE_OK；否则 env_skip
- s 候选 B: 候选 B 输出 4 blocks + preamble → 必 COMPILE_OK（主通病A牙）
- t 候选 A 跨输入: 候选 A 输出 4 blocks + preamble → 必 COMPILE_OK（反硬编: A=M0_Final B=M0C_Remain）

### .75 端到端自验结果（probe session shardC_20261206-c-probe）
- golden_fixed (B, shrink drop UNDEROVER) → COMPILE_OK ✅
- golden_fixed (A, M0_Final in preamble) → COMPILE_OK ✅
- controlA (M0C_sub def dropped) → COMPILE_FAIL RES2 "undefined layer name: M0C_sub" ✅
- controlB (ENC_01_H unbalanced brace) → COMPILE_FAIL SYN8 "unpaired left brace" ✅
- 静态 selftest (reverted HEAD check.py): ref PASS + 6 neg FAIL 5-distinct + §4.9 trio 3-distinct ✅

## 给 A shard 的移交要点（A/DRCDeckOpt-001 通病A 升级）
1. A-side 17 断言（比 C-side 15 多 2）。非侵入包装: 原 check → `_check_static_impl` 一字不动
   + `check_static` 3-tuple + `check_live(deliverable,workdir,sess)` 4 conds + `check()` compat。
2. **必先验 A-side gold solver 是否同样 emit `-0.35 UNDEROVER`**（若是，同法 drop UNDEROVER 修 ref）。
3. **必先验 A-side 是否也 status=retired**（若 A-side 也 retired 则整族 dead，跳过）。
4. preamble + control body + wrap_compile.sh 见本笔记（可直接复用）。
5. cross-input: A deck 用 M0_Final / B deck 用 M0C_Remain — preamble 必须同时定义两个名
   (`M0_Final = COPY M0C_Remain`)，否则 cond t 永误 FAIL。
6. check_live 提取 4 优化规则块用现有 `_find_rule_block` helper（按 rule 名定位，brace depth 配对）。
7. 登记台账 `designflow/live_eval_changes.tsv` 一行；judge_layers [L0,L1]->[L0,L1,L2.live]，k +4。

## 本轮 C shard 处置
- C-side case retired → **0 改动落库**（全部回滚到 HEAD）。
- 本笔记为 reusable probe 产出，移交 A shard。
- C shard LIVE-UPGRADE 心跳不变（本轮 0 upgrade 落库）。
