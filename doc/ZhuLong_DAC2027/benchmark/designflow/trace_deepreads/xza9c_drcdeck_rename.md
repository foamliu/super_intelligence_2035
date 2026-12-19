# Deepread: xza9c — jaychen DRC deck token-rename (CHENXING prefix/suffix)

## trace_source
- user: jaychen
- host: hfeg0pkn005
- session_file: `1795572780344_xza9c.messages.json` (705 msgs, 2.8MB)
- match_count: 827 (drc:2078; calibre:574; pex:47; pdk:36; aether:9; gdsii:5; .gds:5)
- real deck: `/home/jaychen/workspace/3DIC_DRC/calibreDRC.rule` → output `calibreDRC_CHENXING.rule`
- domain: physical_verify (Calibre DRC deck transform), C shard

## Real user intent (consolidated from U1–U673)
Write **one** parameterized Python script (`generate_chenxing.py`, stdlib) that takes a Calibre DRC deck and a tag (`CHENXING`) and renames **all user-defined named tokens** so the deck can coexist with the original in one flow without name clash. The rename evolved through corrections; final spec:

1. **RULE block names** — `PCM_S_002_00 { ... }` → add **prefix** `CHENXING_` → `CHENXING_PCM_S_002_00 { ... }`.
   - Initially suffix (`_CHENXING`), user flipped to **prefix** at U191 ("把_CHENXING加到前面").
   - Single-line rules too: `DEBUG_NDIF_RES_BODY { COPY NDIF_RES_BODY_CHENXING }` → rule header `DEBUG_NDIF_RES_BODY` must also get prefix (U349 bug).
2. **VARIABLE tokens** — `VARIABLE\t_PGRES_S_009_00_\t\t\t0.103` → rename the var **name** with **suffix** `_CHENXING` (preserve trailing `_`): `_PGRES_S_009_00_CHENXING_`.
   - String-list vars too: `VARIABLE extPWR "vdd1!" "vddq!" ...` → `extPWR_CHENXING` (U137).
   - Digit-leading vars: `00CASE1_LV` → `00CASE1_LV_CHENXING` (U381, was missed).
3. **GROUP names** — `GROUP CELL CELL_?` → `GROUP CHENXING_CELL CHENXING_CELL_?` (prefix on group name AND pattern, U251).
4. **Derived layer names** — top-level `name = ...` derived layers get suffix; e.g. `V3_width_LargeThen_0.01` was missed (U309). Global derived layers vs local must be distinguished (U0 context note).
5. **Net-assignment LHS dotted names** — `vdd1.M1 = WITH TEXT M1NET "vdd1!" ...` → `vdd1.M1_CHENXING` (U407). Also `M1.vdd1 = NET AREA RATIO ...` → `M1.vdd1_CHENXING` (U436). These are `<pin>.<net>` style names on LHS of `=`.
6. **Reference consistency** — every renamed token's **references** (in `@desc` value tags like `[value: ^_PCM_S_002_00_]`, in EXT/AREA expressions, in COPY/REGION refs, in NET AREA RATIO operand lists) must be renamed consistently so the deck still resolves.
7. **No double-suffix** — U407: `vdd1.M1` got `_CHENXING` twice → must be idempotent (skip if already tagged).

Final ask (U462/U652): consolidate ALL transforms into ONE script, delete the ~100 scratch .py files, so the user can run it on other decks.

## Deck format samples (from session)
```
PCM_S_002_00 {
    @ Min - PCM_CHENXING space [value: ^_PCM_S_002_00_]
    EXT PCM_CHENXING < _PCM_S_002_00_ ABUT<90 SINGULAR REGION
}
VARIABLE	_PGRES_S_009_00_		0.103
VARIABLE extPWR	   "vdd1!" "vddq!" "vddqca!" "vcc!" "vdll!"
GROUP  CELL  CELL_?
DEBUG_NDIF_RES_BODY { COPY NDIF_RES_BODY_CHENXING }
vdd1.M1 = WITH TEXT M1NET "vdd1!" M1_pin PRIMARY ONLY
M1.vdd1 = NET AREA RATIO M1NET OVER vdd1.M1 vdd1.M2 ... vdd1.FPA > 0
```

## Case design (synthesize next round)
- **task_id**: `EDA-Eval-DesignFlow-DrcDeckTokenRename-001`
- **type**: L1 produce (pure stdlib text transform, no real EDA tool) → `judge_layers=[L0,L1]`
- **A (visible)**: `task_brief.md` (the 7 rename rules + prefix/suffix mode spec + deck grammar sketch) + `deckA.rule` (small synthetic deck ~25 lines: 3 RULE blocks w/ refs, 4 VARIABLEs incl. digit-leading + string-list, 1 GROUP, 2 derived layers, 2 net-assignment LHS dotted names, 1 already-tagged token for idempotency).
- **hidden B**: `deckB.rule` (larger, ~50 lines, DIFFERENT rule/var/layer names, planted edge cases: already-tagged token, single-line rule, digit-leading var, dotted LHS, a reference inside @desc value tag, a NET AREA RATIO operand list) + `scenario_B.json` (expected renamed names + counts + mode=prefix/suffix).
- **SUT deliverable**: `drc_deck_rename.py` — argparse `--deck`, `--tag`, `--mode {prefix,suffix}`, `--out`; reads deck, renames all 7 token classes w/ reference consistency + idempotency, writes transformed deck.
- **check.py assertions (≥10)**:
  a. zip 唯一 .py + py_compile + 纯 stdlib
  b. argparse(--deck/--tag/--mode/--out) + 不硬编码 A 的 tag/CHENXING/rule 名
  c. B prefix 模式: RULE 块头加 `TAG_` 前缀 (3+ 块全命中)
  d. B VARIABLE 名加 `_TAG` 后缀 (含 digit-leading + string-list)
  e. B GROUP 名 + 模式均加前缀
  f. B 派生层名加后缀
  g. B 网络赋值 LHS dotted 名加 `_TAG` 后缀
  h. 引用一致性: @desc value tag 内 + EXT/COPY 操作数内引用同步改名
  i. 幂等性: 已带 tag 的 token 不重复加 (B 含 1 个已标记 token)
  j. cross-input 守卫: 输出不含 A 专属 token, 亦不含字面量 "CHENXING" (用 B 自己的 tag)
  k. 确定性: 两次运行字节一致
  l. 反退化: 输出行数与输入一致 (非空输出), 且改名 token 数 ≥ 阈值
- **negatives**: naive_empty / print_expected / deleted_core 全 FAIL
- **判分原理**: check.py 自带 B deck + tag, 跑 SUT 脚本生成 deck, 解析校验改名 (regex/结构化字段比对, 非文本相似).

## Dedup vs existing C deck-family cases
- `DrcDeckSuffixXform-001` (hpbeng, 5qxes): suffix **+ 层号偏移** (full deck conflict-avoidance w/ layer renumber). **不同**: 本 case 是 prefix/suffix token-rename (rule/variable/group/derived-layer/net-LHS), **无层号偏移**, 多 token 类 + 引用一致性 + 幂等性。
- `DrcDeckCodeDescAudit` / `RuleProvenanceExtract` / `RuleCompare` / `SummaryCountCompare` / `SvrfDeckStructureAnalyze`: 全不同角度 (audit/compare/structure, 非 rename transform).
- 无重叠 ✓.

## Status
- DEBT: 1 case 未合成 (本轮选料耗尽预算, 已 claim + 深读, 下轮直接合成).
