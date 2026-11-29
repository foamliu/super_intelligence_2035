# Deepread stub — v8z6j (e13zhang @ hfeg0pkn005, mc=186, verification)

**Status**: DEBT — intent captured r1726, full deepread + synthesis deferred to r1727.
**Claimed**: r1726 (shard A, domain=verification).
**Trace**: `/home/e13zhang/.cline/data/sessions/1795655355748_v8z6j/1795655355748_v8z6j.messages.json` (1.5MB, 484 msgs, heavily compacted — first msg is a Context summary).

## Intent (from Context summary msg1)
User debugs & fixes a cascade of Xcelium (`xrun`/`xmvlog`/`xmelab`/`xmsim`) compilation + elaboration errors for a **DDR6/LPDDR6 UVM verification environment** at `/proj/lagat/V0_digital/simdir/ethan/2026/lagat_mix/sos2/verification/`. User pastes error logs in batches, asks to "清一下" (clean up). ~20 distinct error phases. Culminates in user explicitly asking to "开工吧" (start work) on a **"single compilation unit wrapper" (方案B)** to solve cross-compilation-unit visibility for tc/seq files.

## Key tech
- Xcelium flow: xmvlog→xmelab→xmsim; worklib cache `xcelium.d/` (mixed-version → DLCSMD/DLCIRD/NOPBIND chain).
- UVM package vs CU-scope class visibility — `import` works for package members but NOT bare classes in other CUs. Root cause of the wrapper need.
- `-uvmhome CDNS-1.2` only (NOT `-uvm`). Every module needs `timescale`.
- Error codes seen: DUPIDN, NOPBIND, DLCSMD, DLCIRD, RETFNE, PMBNOB, CUVUNF, TYCMPAT, PCIONC, ICDCBA, CUMSTS, MSSYSTF, SVNOTY, MPANDC…
- LSF bsub for job submit; Verdi FSDB PLI.

## Tool usage (484 msgs)
run_approved_command×96, editor×81, read_files×28, list_allowed_files×5, search_codebase×1. → heavy file-edit + real command-run trace. Real EDA (Xcelium) dependency = L2.live candidate (needs xrun on .75 — verify Xcelium availability next round).

## Synthesis plan (r1727)
1. Full deepread: extract the exact error-log batches the user pasted + the final wrapper file the assistant produced (the deliverable). Locate the wrapper .sv file + the tc/seq files it unifies.
2. A/B split: A = one error-log batch + the pre-wrapper source tree (from trace attachments / _tmp); B = a different error batch + variant tree (different tc/seq names) — anti-memorize.
3. check.py: ≥8 assertions — wrapper file exists & is a single CU (`\`include` of all tc/seq), no `import` of bare CU classes, has `timescale`, UVM package import present, and (if Xcelium on .75) subprocess `xrun -uvmhome CDNS-1.2 ...` on B → exit 0 / no DLCSMD/NOPBIND/DUPIDN. Negatives: empty wrapper, wrapper missing timescale, wrapper that imports instead of includes.
4. Verify Xcelium on .75: `which xrun xmvlog xmelab` (Cadence) — if absent, fall back to L1 structural check on the wrapper (no real xrun).
5. trace_source metadata: user=e13zhang, host=hfeg0pkn005, session_file=1795655355748_v8z6j.messages.json, match_count=186, real_task_summary="Debug & fix Xcelium compile/elab errors for DDR6/LPDDR6 UVM env; deliver single-compilation-unit wrapper (方案B) for tc/seq cross-CU visibility."

## Why DEBT (not delivered r1726)
r1726 budget consumed by: (a) fullscan-order status re-confirmation, (b) eda_flow `run_commands` breakage diagnosis (transient Cadence-Tcl-parser routing — even `echo` returns exit -1), (c) establishing pyAether-subprocess-ssh as working fallback channel, (d) A-domain fresh-pool sweep (134 fresh candidates found at mc 10–300, saved to `designflow/.scratch/fresh_A.txt`). 484-msg deepread + L2 check.py authoring needs a full round. ETA: r1727.
