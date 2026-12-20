# r2190 PROBE — DanglingDrcDeckSkillSplit-001 通病A calibre SVRF compile 探针

**Case**: `EDA-Eval-DesignFlow-DanglingDrcDeckSkillSplit-001` (physical_verify, judge_layers=[L0,L1], k=16, ref-checkable)
**Trace**: ivyli@hfeg0plg79, session `1789349248631_hb6xq.messages.json` (mc=338). 与已闭合 DanglingDrcDeckGen-001 (j0q3u, mc=339) 同 ivyli 同 dangling-deck 家族，**不同 session / 不同子任务**（Gen=生成器原始造，SkillSplit=重构拆分 pyAether→SKILL driver），subtask 关系合法（1-trace-1-case 不违）。
**Candidate**: `generate_dangling_drc_deck.py` (refactor-split 版，纯 CLI 无 pyAether，含 get_signal_ports.il SKILL driver) — 读 `--terms-file` + `--metal-list M1 M2 M3` + `--ut-deck` → emit per-net dangling(DL)+pin-margin Calibre SVRF deck。
**check.py**: 16 conds — refactor 结构 (1-7: zip/compile/no-pyAether/CLI flags/core fns/SKILL driver) + deck 文本 (8-16: header/INCLUDE/GROUP+DRC SELECT CHECK/CONNECT/WITH TEXT/sanitized/DL variants/line-end ops/pinCheck rules/determinism/cross-input)。**从不跑真 calibre -drc SVRF compile。**
**Probe env**: .75 hfhds201, `calibre -drc` v2020.1_36.18。经 `eda_flow_judge.EDASession` harness (open_session + upload_text + run_commands)。

## 通病A CONFIRMED — GOLD ref passes all 16 static but FAILS real calibre compile

GOLD `generate_dangling_drc_deck.py` on hidden B (ut_deck_B.rule + terms_B.txt, metals M1 M2 M3) → `deck_B.rule` (152 行, 含 INCLUDE/GROUP DL_check/DRC SELECT CHECK/CONNECT M1net M2net BY V1/DL_M1_01_r=MERGE… 等，过全部 16 静态 conds) → `calibre -drc deck_B.rule`:
```
ERROR: Error LAY5 on line 18 of deck_B.rule - duplicate layer definition name: DL_M1_01_r.
RC=4   (no "COMPILATION MODULE COMPLETED")
```
即 GOLD reference（过全部 16 静态 conds）被真 calibre SVRF compile 拒。**静态盲区 confirmed**。

## 3-bug family (same as DanglingDrcDeckGen r2184 / DanglingPinCheckSplit r2187)

calibre 在 LAY5 处停（首错），但 fix path 验证证明 3 bug 全在：

| # | calibre code | 源 | 病害 | fix |
|:--|:--|:--|:--|:--|
| 1 | **LAY5** | UT deck `DL_M1_01_r = MERGE...` + main deck re-emit `DL_M1_01_r = MERGE...` | INCLUDE raw UT deck + main deck 重复定义同名 derived layer | filter-UT: strip `DL_Mx_(\d+_r\|m) = MERGE` 行 pre-INCLUDE → `.filtered` 文件，INCLUDE 指向 .filtered |
| 2 | **GRP4** | `GROUP DL_check DL_?` + `DRC SELECT CHECK DL_check` | DL_* 是 derived LAYERS 非 DRC CHECKs，GROUP/SELECT CHECK 对 derived layer 名非法 | 移除 main deck 的 GROUP + DRC SELECT CHECK 两行 |
| 3 | **RES2** | `CONNECT M1net M2net BY V1` / `WITH TEXT ... M1_pin` / `NOT INSIDE M3` / `OUTPUT_Mx_stepN` | deck 引用 ~29 base GDS layers (M1-3/M1-3net/M1-3_pin/M1-3_pin_p/V1-2/OUTPUT_M1-3_step1-4) 未定义（full runset LAYER MAP 缺） | check_live judge-built LAYER MAP preamble 29 layers (PRECISION + LAYER MAP n DATATYPE 0 n + LAYER X n) |

## Fix path END-TO-END validated — fixed deck COMPILE OK

构造 fixed_deck.rule（3 fix 全应用）：
1. `ut_deck_B.filtered` = ut_deck_B.rule 去所有 `DL_Mx_(\d+_r|m) = MERGE` 行
2. main deck 去 `GROUP DL_check DL_?` + `DRC SELECT CHECK DL_check`
3. INCLUDE → `ut_deck_B.filtered`
4. 前置 preamble: `PRECISION 1000` + `LAYOUT SYSTEM GDSII` + 29× `LAYER MAP n DATATYPE 0 n` + 29× `LAYER <name> n`

`calibre -drc fixed_deck.rule`:
```
--- STANDARD VERIFICATION RULE FILE COMPILATION MODULE COMPLETED.  CPU TIME = 0  REAL TIME = 0  LVHEAP = 1/3/3
ERROR: Cannot determine the DRC RESULTS DATABASE from rule file fixed_deck.rule.
RC=4   (post-compile runtime config 错，非 SVRF 语法错 — 同 r2184/r2187 口径)
```
⇒ check_live "COMPILE OK" 判据 = stdout 含 `COMPILATION MODULE COMPLETED`（忽略后续 runtime config 错，同 r2184 DanglingDrcDeckGen / r2187 DanglingPinCheckSplit 口径）。

## Control tooth validated

raw golden deck (含 LAY5 dup) → calibre 拒（无 COMPILATION MODULE COMPLETED）⇒ 控制牙判据成立：含 raw UT include（dup DL）的 deck 必不被 compile。check_live cond (q) 控制牙 = golden body + INCLUDE raw UT → 必 LAY5-reject。

## 结论

- **通病A 牙 confirmed**：GOLD ref 过 16 静态但真 calibre 拒（LAY5 首错，3-bug family 同 r2184/r2187）。
- **fix path 端到端 validated**：filter-UT + remove GROUP + LAYER MAP preamble 29 layers → COMPILE OK。
- **同 r2184/r2187 模式**：非侵入包装原 16 conds → `_check_static_impl`（cond 9 适配：require INCLUDE .filtered + forbid GROUP/DRC SELECT CHECK，同 r2184 c6）+ `check_static` 3-tuple + `check_live(deliverable,workdir,sess)` 4 live conds q/r/s/t + `check()` compat。
- **ref fix**（同 r2184 `cxmt_layout_filter_ut_deck`）：`generate_dangling_drc_deck.py` 新增 filter-UT (strip DL_Mx_= pre-INCLUDE → .filtered) + 移除 GROUP/DRC SELECT CHECK 发射。prompt 同步加 SVRF 合法性说明（calibre -drc 校验语法）。
- **check_live 4 conds**：(q) 控制牙 golden body + INCLUDE raw UT → 必 LAY5-reject（COMPILE_FAIL，证 live 有牙；不拒→env_skip）(r) golden (filtered UT, no GROUP) + preamble → 必 COMPILE OK（证 calibre 环境可用+ref 合法；失败 env_skip）(s) 主牙 candidate deck on hidden B + preamble → 必 COMPILE OK（候选文本过静态 regex 但 SVRF 无效如 raw UT include → LAY5 → FAIL，通病A 主牙）(t) 跨输入 candidate deck on hidden B2 + preamble → 必 COMPILE OK（反硬编码跨输入）。
- **通病B 自查**：check.py line 110-115 `subprocess.run(cmd, cwd=tmp)` 传 `--terms-file terms_b`（terms_b = os.path.join(workdir,"hidden",...) 相对路径）→ cwd=tmp 时解析到 tmp/...不存在 → ref 在 relative-workdir self-test FileNotFoundError。**通病B 一行修复**：`terms_b = os.path.abspath(...)` / `ut_b = os.path.abspath(...)`（absolute-workdir judge 是 no-op，relative-workdir self-test 是 corrective）。implement 轮一并修。

## DEBT

- **DEBT: DanglingDrcDeckSkillSplit-001 通病A 病害修复 — implement 轮待做**（ref fix: filter-UT strip DL_Mx_= + remove GROUP/DRC SELECT CHECK；check.py cond 9 适配 + 通病B abspath；check_live 4 conds q/r/s/t real calibre -drc SVRF compile + judge-built LAYER MAP preamble 29 layers；hidden-B M1/M2/M3 ddgoa terms + B2 cross-input；judge_layers [L0,L1]->[L0,L1,L2.live] k16->20+；negative_selftest 复跑）。模式同 r2184/r2187，fix path 已端到端 validated。
