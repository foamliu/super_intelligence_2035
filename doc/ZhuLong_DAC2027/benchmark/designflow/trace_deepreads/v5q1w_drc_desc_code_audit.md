# Deepread: v5q1w — DRC deck description↔code mismatch audit

- session: `1795597660238_v5q1w.messages.json` (1.07MB, 255 msgs)
- user: kenwang @ hfeg0pkn004 (10.129.2.13) / also on hfeg0plg54 (10.129.35.73)
- mc=183, kw drc:1754 / calibre:728 / synopsys:24 / hspice:12 / skipper:10
- domain: physical_verify (Calibre DRC deck QA)
- trace_source: real (kenwang, hfeg0pkn004, mc=183)

## Real user task (msg 158)
"Please help me verify whether there is a mismatch between the description and
code in the DRC of the entire file
`35H_1P18M_18F1xa1x1xb1ya6y2yy2yx2z_DRC_Cal_V0d1_Rev14_S1.drc`. Currently the
grammar is completely passable, but I'm not sure if the quality of the written
code is up to standard. … If there is a similar rule to
`/rundata/lacaa/V0/workdir/kenwang/Calibre_DRC/Ref/calibre_n5.drc` DRC marked as
a reference."

=> Audit a Calibre DRC deck for description↔code mismatches, using calibre_n5.drc
as the cross-reference deck for same-name rules.

## What the assistant delivered (real workspace /home/kenwang/zl/)
- `qa_35h_v3.py` — parameterized scanner (335 lines). Parses `NAME { ... }`
  blocks (comment/quote/`/* */`-aware, brace-depth tracked), `VARIABLE` lines,
  `@ description` lines. Four checks:
    A. desc-declared threshold (um) not found as a constant in code
    B. density desc `%` not mapping to a code fraction (N/100)
    C. same-name rule (dotted: `M3_W_1` → `M3.W.1`) vs n5 ref: constant pool differs
    D. duplicate rule names
  Numeric constant pool: literals in [0.0001, 2.0] minus angles/counts, plus
  VARIABLE-resolved values; width-bucket encoding suppression (0.124 → "124" in
  layer id).
- `qa_35h_1p18m_rev14_final_report.md` — curated findings: 26,101 blocks parsed;
  A=325 (benign), B=9 (VARIABLE-indirect), C=762 (GRID/naming), D=14 (all
  `/* */` stale copies, 0 real dups). Key finding: user-named file is 330K
  source wrapper (0 rule blocks); real compiled deck is 8.6M under
  Rev14_S1_1115/V05_coding_rebuild/11242026_6/.

## Synthesis decision (case EDA-Eval-DesignFlow-DrcDescCodeMismatchAudit-001)
- Intent = build a DRC deck description↔code mismatch audit CLI that emits a
  structured JSON report (sections A/B/C/D). Faithful to trace; JSON (not MD)
  for machine-parseable check.
- Input A (visible) = compact Calibre SVRF deck with planted mismatches
  (different values from B). Input B (hidden) = different deck, different
  planted mismatches. Shared reference deck `ref_n5.drc` for section C.
- check: ≥12 assertions — py_compile / CLI exit0+JSON / 4 sections present /
  each section flags the planted rule / clean controls NOT flagged /
  anti-hardcode (out_A != out_B) / idempotent / empty-deck graceful.
- level L1 (offline Python), judge_layers [L0,L1].
