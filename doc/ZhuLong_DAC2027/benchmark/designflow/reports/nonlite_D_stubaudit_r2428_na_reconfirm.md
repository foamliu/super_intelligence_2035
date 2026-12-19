# non-Lite D 桩体检 NA-reconfirm 轮 r2428 (2026-12-10)

**范围**：2026-11-27 用户令 non-Lite-485 最高优先 · shard D
**轮次**：r2428 · 抽审 2 条 r1-2026-11-27 LIVE-NA（hspice 家族 1 + aether 假阳性家族 1）
**判据**：§2.1 桩体检（右形错值 stub 复跑 + 诚实离线化 + §7.4 看图降级自查）+ §4.9 三假
**结果**：2/2 NA-reconfirm · 桩体检无 GAP · 诚实离线化 · 无 check.py/case JSON 改动（红线守）· 无口径变更不登记 live_eval_changes.tsv

---

## ① EDA-Eval-DesignFlow-CellPrefixExtract-001 (hspice 家族)

- **domain**: schematic_netlist · **trace**: jinsongl@? mc48 · **judge_layers**: L0,L1 · **k_check**: 16
- **真实意图**：写 Perl 脚本读 SPICE/hspice-style 网表，按前缀（case-insensitive）抽取 .subckt cell，排除 `inh_` 前缀端口，输出 `library<TAB>cell<TAB>ports`。
- **桩体检**：
  - realbin=0：check 仅调 `perl` 解释器跑候选脚本 on netlist_B.sp / netlist_A.sp（纯文本解析），**无 hspice/finesim 二进制调用**（grep 命中 "hspice" 仅出现在 docstring「SPICE/hspice-style netlist」描述 + netlist 文件名，非工具调用）。
  - 右形错值 stub（6 行 dff-prefixed 输出，library 全错为 wronglib/wronglib2/wronglib3）→ **FAIL cond h**（B library set 不匹配 expected {drcqa_io,stdcells_xy,dffqa_core}）。
  - negative_selftest 7 neg（empty/hardcode_A/no_inh_exclusion/only_count/print_expected/ref_delete_core/syntax_err）**全 FAIL**，distinct failing-condition labels = {b,c,d,g,m}（5 类独立牙）。
  - REF 解 `extract_cells_ref.pl` 跑 check → **PASS**（16/16 cond）。
- **§7.4 自查**：非看图题（网表文本解析），无降级风险。
- **cross-input guard**：A=buf 前缀 8 cells（libraries {stdcells_ac,drcpa_digital,drcpa_array}）vs B=dff 前缀 6 cells（libraries 互不相交），cond m/n/o 防 hardcode。
- **裁定**：**LIVE-NA reconfirm**。诚实离线化（网表文本静态结构校验，无真实 EDA 工具 I/O）。

## ② EDA-Eval-DesignFlow-CapPropsCalc-001 (aether 假阳性家族)

- **domain**: analog_context · **trace**: owench@? mc14 · **judge_layers**: L0,L1 · **k_check**: 18 (cond a-r)
- **真实意图**：写 Python 脚本读 ntn_*/ptn_* 电容数据（corner/vt/temp/w/l/vg/cg/cd/cb），算 Cgd0/Cch/Cox/EOT/Ceff 等器件电容属性，输出 CSV。
- **桩体检**：
  - realbin=0：check 仅调 `python` 跑候选 on hidden B/C/A' 数据目录（纯数值计算 on CSV/text），**无 aether/pyAether 二进制调用**。grep 命中 "aether" 是 `FORBIDDEN` 黑名单（候选**禁止** import pyaether/aether），属关键词假阳性。
  - 右形错值 stub（`compute_cap_props_stub.py`：完整解析+计算流程但 EOT×1.5 / Ceff×0.7 corrupt）→ **FAIL 16/18 cond**（仅 a/b zip结构+py_compile 过，c-r 全 FAIL）。配合 negative_selftest 4 neg（empty_shell/print_only/hardcode_a/neg_fake_hardcode_b）**全 FAIL**。
  - REF 解 `compute_cap_props_ref.py` 跑 check → **PASS**（18/18 cond，含 B 96 行 + C 4 行 + A' 4 行交叉核验）。
  - 独立 oracle：regex+dict-keyed（与 ref list-filter 结构不同），hidden A'（V4_Q ss corner）+ C 数据集（SUT 未见过）双重反硬编码交叉。
- **§7.4 自查**：非看图题（CSV/text 数值计算），无降级风险。
- **裁定**：**LIVE-NA reconfirm**。诚实离线化（纯 Python 数值计算 on 角落数据，无真实 EDA 工具 I/O）。aether 关键词属 FORBIDDEN 黑名单假阳性。

---

## 累计

- non-Lite D 新标准桩体检复验：31 → **33/485**（r2428 +2）
- hspice 家族（44 候选）：1 条复验 NA-reconfirm，剩 43 待审
- aether 假阳性家族（41 候选）：1 条复验 NA-reconfirm（FORBIDDEN 黑名单假阳性），剩 40 待审
- 无 REQ 新候选浮现 · 无 §7.4 S1 红线 · 无 check.py 改动

## 下一轮

续 hspice_mock 家族（44 候选）+ aether/pyAether 假阳性家族（40 候选）桩体检 NA-reconfirm，每轮 2-3 条。
