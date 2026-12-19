# Deepread: 9djrb — ULVT delvto netlist modification

- **session**: `1795587809309_9djrb` (joeyl @ hfeg0plg53)
- **match_count**: 267 (netlist:1161, hspice:116, opamp:24) — D-pure
- **scanned**: 2026-11-30 04:13:58 summary on .75 (ssh_eda_search_20261130_041358)
- **messages**: 178 msgs / 734 KB
- **case**: `EDA-Eval-DesignFlow-UlvtDelvtoNetlistProduce-001` (schematic_netlist, L1, produce)

## Real task

joeyl is a DRAM analog circuit engineer evaluating Vth-offset impact on DDR4
Bias / CML_C2C / Solo_Divider / WCKTop / Divider_and_C2C / WCKTop_1124HF
circuits. He uses an internal Python tool `/home/joeyl/ulvt_delvto/reduce_vth.py`
(~313 lines) to batch-append / replace `_delvto=<value>` on ULVT device
instances (model `pulvt_ckt` = PMOS ULVT, `nulvt_ckt` = NMOS ULVT) in HSPICE
netlists, in order to simulate Vth shifts in SPICE.

Key insight joeyl discovered and corrected mid-session:
- **PMOS (pulvt_ckt) Vth offset must be POSITIVE** (e.g. +0.2V) — PMOS
  threshold voltage is itself positive.
- **NMOS (nulvt_ckt) Vth offset must be NEGATIVE** (e.g. -0.2V) — NMOS
  threshold voltage is itself negative.
- He initially used a single global `delvto`, then switched to
  `delvto_by_model` to set per-model values with the correct sign.
- Multiple iterations with different delvto values: -0.2, -0.1, +0.2, 0.05.

## Why offline reframe

- Real production netlists live under `/rundata/m2701/V0_DDR4/...` with no read
  access from the sandbox.
- The real `reduce_vth.py` is internal IP and must not enter the sandbox.
→ L1-offline produce reframe: synthesize minimal HSPICE netlists (A visible +
B hidden) that preserve the core transformation logic (per-model _delvto
append/replace on X-instances, ULVT-only, idempotent, line-count-preserving).

## Case design

- **A (visible, attachments/artifacts_A)**: 2 `pulvt_ckt` + 2 `nulvt_ckt` +
  2 non-ULVT (nlvt/plvt). config delvto_by_model = pulvt_ckt:+0.2, nulvt_ckt:-0.2.
- **B (hidden, regenerated in check.py)**: 3 `pulvt_ckt` + 3 `nulvt_ckt` +
  2 non-ULVT. B contains a `.subckt` body with X-instances inside (tests
  hierarchical handling). config delvto_by_model = pulvt_ckt:+0.1, nulvt_ckt:-0.1.
- A and B have **disjoint device counts** (2+2 vs 3+3) AND **disjoint delvto
  values** (+0.2/-0.2 vs +0.1/-0.1) → anti-hardcode cross-check: a script that
  hardcodes B's values fails A, and vice versa.

## check.py (14 assertions, k_check == k_rationale == 14)

Self-contained: regenerates A+B netlists+configs from embedded strings. Runs
SUT `modify_delvto.py` on B (primary judgement) and A (anti-hardcode).

① zip exists ② contains modify_delvto.py ③ py_compile ④ B SUT exit 0
⑤ B output non-empty ⑥ B by_model 3+3 ⑦ B pulvt _delvto=+0.1 ⑧ B nulvt _delvto=-0.1
⑨ B non-ULVT untouched ⑩ B line-count unchanged ⑪ B idempotent ⑫ B no double _delvto
⑬ A anti-hardcode count 2+2 ⑭ A anti-hardcode value +0.2/-0.2

## Self-verify

- REF: PASS ✓
- empty: FAIL ⑤ (B output empty)
- print_only: FAIL ⑤ (B output empty)
- core_deleted (copy input→output): FAIL ⑦ (pulvt delvto vals [None,None,None])
- hardcode_B_values (blind append +0.1/-0.1): FAIL ⑪ (idempotency — 2nd run appends again)

## Operational notes

- This session hit a **concurrent-agent race**: the bench-shardC (8adee744a) and
  bench-shardD (e63c716c4) cron jobs swept my untracked case files into commits
  at 03:17/03:18, then a concurrent git operation wiped my working tree. Case
  was recovered from git history (already committed by the cron sweep).
- A prior r1996 attempt (VthReduceProduce-001, same trace 9djrb) was reframed
  into UlvtDelvtoNetlistProduce-001; the prior ledger claim
  (1795587809309_9djrb) was parked as superseded to preserve 1-trace-1-case.
