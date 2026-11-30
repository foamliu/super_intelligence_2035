# SvrfUserefCatalog-001 — dedup retire proposal (cross-shard, owner=A)

> **Author**: shard C (read-only diagnosis; A executes the retirement). **Round**: r1647 (2026-11-30).
> **Action requested**: mark `cases/A/EDA-Eval-DesignFlow-SvrfUserefCatalog-001.json` (and the `-v2` variant, see below) `metadata.status="retired"` + `retire_dup_of="EDA-Eval-DesignFlow-SVRFDeckCatalog-001"`.

## 1. Why RETIRE_ONE (true duplicate, not subtask)

Same trace `1793006622937_6kot7.messages.json` (mc=43) + SAME task: both deliver `svrf_construct_catalog.py <input.svrf> <output.json>` emitting a JSON construct-catalog (taxonomy) with the **identical 11 top-level categories** (`globals/layers/layer_maps/includes/variables/properties/virtual_ops/drc_checks/lvs_directives/errors/counts`). Same script name, same CLI, same output schema → true duplicate, not a different subtask.

## 2. Why retire A-side (weaker)

| | A: SvrfUserefCatalog-001 | C: SVRFDeckCatalog-001 (kept) |
|:--|:--|:--|
| assertions | 12 (count-only) | 12 (structural) |
| validation | counts per category (layers==7, drc_checks==7, …) | per-entry field STRUCTURE (layer name+number, virtual_op op+inputs+target, drc_check rule+layers+thresholds+message, error line+keyword+reason+msg), order-sensitive |
| anti-hardcode | weak (layer_maps=1 + globals=5 vs A globals=4) | strong cross-input guard (A tokens METAL1/METAL2/VIA1/VIA2/POLY/CT/drcoa/weizhao/GDSII absent + B tokens PO/M1/CO/M2/NW/DIFF/VI1/bgp_top/OASIS present) + 3× md5 determinism |
| domain | eda_other (mis-domain) | physical_verify (correct: SVRF/Calibre) |

C-side is strictly richer (structural field validation + order-sensitivity + cross-input guard + determinism) and correctly domain-tagged. Retiring C would degrade the benchmark; the rule is "retire 较弱的一个" → retire A-side.

## 3. Also affects `-v2`

`SvrfUserefCatalog-001-v2` (A) also duplicates C `SVRFDeckCatalog-001` (separate pair in `case_dedup_pairs.tsv`, same trace + same deliverable shape). A should retire the `-v2` as well, OR verify it diverges into a genuinely different subtask before keeping.

## 4. C-side state

C-side `SVRFDeckCatalog-001` is **kept, unchanged** (active). Verdict recorded in `designflow/case_dedup_verdict_C.tsv` round r1647. No C-side file change needed.

## 5. After A executes

A: set `status="retired"` + `retire_dup_of` + `retire_note` on both SvrfUserefCatalog-001 and -v2 case JSONs, rebuild jsonl (`scripts/build_jsonl.py --shard A --check`), confirm retired count +1 (or +2). Done.
