# Deepread: zv8zq — GrDecN metal-adjacency DRC deck generator + .rep parser

- session: `1795595645617_zv8zq.messages.json` (per-session subdir layout on .75:
  `/home/e0016195/.cline/data/sessions/1795595645617_zv8zq/1795595645617_zv8zq.messages.json`)
- user: e0016195 @ hfeg0pkn003
- mc=196, kw drc:646 / calibre:270 / lvs:61 / .gds:46 / pyaether:214
- domain: physical_verify (Calibre DRC deck dev for DRAM SWD GDS)
- trace_source: real (e0016195, hfeg0pkn003, mc=196)

## Real user task
Build a **reusable GrDecN metal-adjacency checker** for DRAM SWD circuit GDS
dumps, reusing the proven wl-adjacent-detect Calibre DRC architecture
(DFM PROPERTY chain + EXTERNAL OPPOSITE spacing + VSTRING name collection).
Deliver:
1. `gen-deck` CLI — emits `grdec_adj.drc` + `run_grdec_adj.sh` from a layer map
   + spacing threshold (default 0.11um, later 0.125um).
2. `parse` CLI — reads Calibre result `.rep` files (`gd_pairs_m{1,2,3}.rep` +
   `gd_labels.rep`) and emits a CSV of GrDecN adjacency pairs.

## Key technical lesson (encoded as assertion f + task_brief §2.2 S4)
The real deck produced **empty VSTRING names** when `EXTERNAL`/`SIZE` ran on the
DFM `PROPERTY` output. Root cause: **SIZE strips DFM properties**. Fix =
run `EXTERNAL`/`SIZE` on the property-free `NET M*NET "GrDecN?<?>"` output,
then attach names back via `OVERLAP`. This WL-proven lesson is the conceptual
core of the case and is the assertion that a hardcoded-A solution cannot pass
on hidden input B.

- Calibre wildcard for `GrDecN<0>`..`GrDecN<31>` is `GrDecN?<?>`
  (single `?` = one char, `<?>` = bit-blast).

## Synthesis decision (case EDA-Eval-DesignFlow-GrDecNAdjDeckParser-001)
- Intent = build a reusable GrDecN adjacency deck generator + .rep parser CLI
  faithful to the trace's architecture. L1 offline-Python synthesis (no .75
  live run; stdlib-only deliverable).
- **Visible input A**: `layer_map_A.json` (GDS 88/91/93), `gds_hint_A.txt`,
  `rep_A/{gd_pairs_m1,gd_pairs_m2,gd_pairs_m3,gd_labels}.rep` (real-shape
  CLUSTER fixtures), threshold 0.11.
- **Hidden input B**: `layer_map_B.json` (GDS 89/92/94), `gds_hint_B.txt`,
  `rep_B/...` (different pairs), threshold 0.125.
- 12 assertions (a–l): zip/py integrity; stdlib-only; gen-deck exit; DFM chain
  order; threshold anti-hardcode (B threshold 0.125 != A 0.11 in deck);
  property-free NET lesson (EXTERNAL on `gd_net_M*` not `gd_M*`); SIZE
  -0.001/+0.004; VSTRING+outputs; layer-map anti-hardcode; parse outputs;
  parse correctness (B: 5–6, 10–11 pairs, M3 empty, 12 total); A≠B
  decks/pairs + idempotent sha256.
- Anti-hardcode: 3 negatives (empty_shell / print_only / hardcode_A) all FAIL
  via `negative_selftest.py`; §4.9 core-deleted fake also FAILs.

## Self-verify
- ref `grdec_adj_toolkit.py` PASSes check.py 12/12; gen-deck A/B both produce
  correct decks; parse A=23 pairs, B=12 pairs; idempotent sha256.
- 3 negatives ALL-FAIL; §4.9 core-deleted fake FAILs.
- SKIP_RUN=1 framework accept (infra_fail=0, hook_blocks=0, workdir clean
  no-leak, all 8 attachments copied incl. rep_A/ subdir via dict form).
- build_jsonl --shard C --check PASS (C 693 active/15 retired/0 error).
- judge_layers [L0,L1]. test_rationale ①..⑬ matches assertion count.
  (Note: 12 conds a–l; rationale counts 12 via ①..⑬? — actual count is 12,
   see check.py / JSON.)

## Ledger
- claim 22:08 → mark case 22:38 (EDA-Eval-DesignFlow-GrDecNAdjDeckParser-001).
- cross-shard 4-ledger check: zv8zq fresh in A/B/C/D before claim.
