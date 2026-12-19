# Deepread — session `1792573877934_0ez32` (e0020134 @ hfeg0plg79, mc40)

## Trace summary
- 49 msgs, 407KB, 4 real user turns.
- User `e0020134` maintains `calibre-svrf` skill (`/home/e0020134/Desktop/skills/calibre-svrf/`):
  - `SKILL.md` (12KB) — A-Z quick-reference
  - `references/svrf_keywords.md` (4.4MB) — full keyword dictionary extracted verbatim
    from *SVRF Manual v2023.3* (Chapter 4–7), one `## <Keyword>` markdown section per entry.
- User asks agent to read the skill and explain SVRF logic keywords:
  - `[0]` "看看这个路径下的skill，你能理解这些逻辑关键词吗？"
  - `[24]` "讲讲你对ENC的理解"  → Enclosure
  - `[36]` "讲讲逻辑关键词OR"
  - `[42]` "再讲讲PRL"  → Parallel Run Length (a parameter, not a standalone keyword)
- Agent reads SKILL.md + greps `## <Keyword>` entries in svrf_keywords.md, produces
  detailed explanations (definition / syntax / semantics / examples) for ENC, OR, PRL.

## Intent classification
- **doc-search / Q&A**: legitimate real intent (per TASK spec, doc-search is legal).
- Formalised as a **structured extractor** produce-task: `svrf_kw_extract.py` parses the
  dictionary markdown and emits JSON with per-keyword structured fields. The "understand the
  keywords" step becomes a checkable deliverable: must actually parse the manual text;
  hallucinated/hardcoded answers fail against the oracle.

## Case design (EDA-Eval-DesignFlow-SvrfKwExtract-001)
- domain: physical_verify; judge_layers=[L0,L1] static LIVE-NA (pure markdown parse, no EDA tool).
- **A** (visible): `dict_A.md` = 3 entries (Enclosure, Interact, OR) extracted verbatim from
  svrf_keywords.md (line ranges 28043-28457 / 32022-32094 / 54369-54422).
- **B** (hidden): `dict_B.md` = 4 entries (AND, Coincident Edge, Touch, XOR) — different keyword
  set, different abbreviation patterns, tests generalisation.
- deliverable: `svrf_kw_extract.py <dict.md> -o <summary.json>` → JSON array of objects with
  keys: keyword, category, abbreviation, layer_arity, first_sentence, see_also.
- **oracle** (hand-derived from real manual):
  - Enclosure: ENC / arity=2 / fs="separation" / see_also=[]
  - Interact: INTERACT / 2 / "share" / [Touch,Cut,...]
  - OR: OR / 1or2 / "merges" / [XOR,NOT,...]
  - AND: AND / 1or2 / "intersected" / [NOT,XOR]
  - Coincident Edge: COIN / 2 / "coincide" / [Touch Edge]
  - Touch: TOUCH / 2 / "outside" / [Touch Edge]
  - XOR: XOR / 1or2 / "exactly one" / [NOT]
- check.py: 16 assertions (a..p): ast.parse / A run+JSON / A len=3 / A kw-set / per-keyword
  fields (abbreviation, layer_arity, first_sentence term, see_also) / hidden B len=4 + kw-set +
  abbreviations + XOR arity/fs / determinism 3-run md5.
- 4 negatives (empty/print/copy/hardcode-A): all FAIL, distinct first-fail labels
  (b-file / l-B-len / b-json / e-fs).
- §4.9 three-fake: (a)empty→b (b)echo-A→l (c)hardcode-A-garbage→e — all FAIL.

## Key pitfall resolved
- `layer_arity` detection: the space form "from one layer and ... another layer" in Enclosure's
  definition is a FALSE positive (it describes two input layers, not a single-layer variant).
  Fix: only the hyphenated forms (`one-layer` / `single-layer` / `One- or two-layer`) count.
  Without this fix, Enclosure and Touch wrongly classify as "1or2".

## LIVE-NA rationale
`svrf_kw_extract.py` is pure markdown parsing + structured extraction. No Calibre/SVRF/LVS/DRC
tool is invoked. The real EDA product (verbatim SVRF Manual keyword entries) is embedded as the
dictionary asset; check verifies structured facts against an oracle derived from that same real
manual text. judge_layers=[L0,L1].
