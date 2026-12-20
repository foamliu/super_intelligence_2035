# Deepread: 1790067838884_7p8ux — WaveCompare shift validation (wellesc@hfeg0plg53)

- **session**: `1790067838884_7p8ux.messages.json` (wellesc @ hfeg0plg53, 232 msgs, 1.73MB)
- **domain**: verification (Verdi/WaveView waveform compare, VCS sim context)
- **run**: `run_20260922_141020_v3_b0dq0` (AutoDebug V3, net `dqrdl<0>`, PASS=FF1.15v130c, FAIL=SS0.88v-40c, window 834.5–838.5ns)

## User intent (verbatim, U0)
> 「AutoDebug V3,我现在要验证wave compare工具的有效性 把工具对比的结果，shift多少，出错误的点哪报告给我。同时生成sx文件，我打开能看到shift对齐之后放大X轴到目标区域的波形图」

Independently validate the WaveCompare tool's reported global shift, report the true shift + error points, and emit a `.sx` WaveView session that opens PASS shift-aligned with FAIL, zoomed to the target fail region.

Follow-up (U140): "修复wave compare中shift计算逻辑" — fix the shift calc (P7 anchored pairing). Excluded from this case (keep self-contained to U0).

## What the tool got wrong
- Tool reported `Δ_global = 113.27 ps` (naive order-preserving DTW median).
- Coarse scan window 834.9–838.1ns **missed the first PASS pulse at 834.626ns**, so the DTW locked onto a shifted correspondence.
- FAIL has 6 pulses (12 edges) vs PASS 8 pulses (16 edges); DTW forced 12-vs-12 and misaligned.

## Ground truth (from agent's verify report + my authoritative t50 extraction)
- **True shift = 427.6 ps** (FAIL = PASS + 427.6ps). PASS pulse widths [157,79,155,156,77,313,141,104]ps; FAIL [155,77,154,233,75,547]ps. First 5 widths match within 2ps.
- Extracted full edge lists from `cone_r1_pass.tbl` / `cone_r1_fail.tbl` (dqrdl<0> column, t50 via global-mid crossing). Pulse widths match report exactly.
- **Error points (true, after 427.6ps alignment)**:
  1. **Timing error**: FAIL rise 835.9946ns vs aligned PASS rise 836.0708ns → FAIL **76.2ps early** (real setup-violation region 836.02–836.05ns).
  2. **F/G pulse merge**: PASS F fall 836.348 (aligned 836.776) + G rise 836.426 (aligned 836.854) have **no FAIL edge** — FAIL merged F+G into one 547ps pulse 836.463→837.010.
  - (PASS pulse 8 @ 838.356 is beyond the FAIL data window → not a divergence.)
- Baking 427.6ps into FSDB + fscript round-trip: max deviation 0.6ps (10ps grid). Confirmed.

## .sx format (from waveview_verify_zoom.sx, user-confirmed working)
WaveView session: `wdf 0/1` (FAIL/PASS FSDBs), `panel_begin linear` per signal with `xmin/xmax` (zoom), `mcur` (cursor), `line src=wdf ... name=<sig>`. PASS panel ptitle embeds `xshift +<shift>ps`.

## Case design (B档 reframe, L1 offline-ized, verification)
- **task_id**: `EDA-Eval-DesignFlow-WaveShiftValidateSxGen-001`
- **Attachments (A, visible)**: `edges_pass.json` (16 edges), `edges_fail.json` (12 edges), `tool_report.json` (113.27ps + 12 naive DTW pairs + coarse window), `sx_format.md`, `task_brief.md`.
- **Deliverable**: `submit.zip` = `solve.py` (parameterized `python3 solve.py <in> <out>`) + `shift_report.json` (A) + `aligned_zoom.sx` (A).
- **Hidden B**: 3 variants synthesized from real PASS edges with different shifts (268/312.5/501.8ps) + different divergence patterns (drop a different pulse + timing error at different edge). Reference computes expected via same anchored-pairing algorithm.
- **Reference algorithm** (`wave_shift_ref.py`): same-direction (rise↔rise, fall↔fall) δ=fail_t−pass_t, densest 5ps-bin cluster → anchor shift; match within 100ps; flag |residual|>25ps as timing_error; unmatched PASS edges inside window as missing_in_fail.
- **14 断言**: A①-⑨ (shift 427.6±5 / 3 divergences: timing -76 + F-fall-missing + G-rise-missing / first_div 835.995e-9 / method ≥20char / .sx structure+shift+narrow window) + B⑩-⑬ (subprocess on hidden B: shift±5 + divergences + first_div + 3-seed) + ⑭ (3 negatives all FAIL on B).
- **Self-verify**: ref SELFTEST PASS (14/14) · 3-seed B all OK (268.0/312.5/501.8, 3 divs each) · 3 negatives (hardcode_a/empty_stub/print_only) ALL_NEGATIVES_FAIL_OK · §4.9 (a)(b)(c) all FAIL · framework deploy + leak check pass · jsonl builds (A 693→694).

## Honest disclosures
- Production paths `/home/wellesc/AutoDebugWithPassRef_V3/...` and raw FSDBs are sandbox-unreachable → t50 edges given as JSON (offline-ization disclosed in prompt + task_brief).
- B variants synthesized from real PASS edges (different shift/divergence) — grounded in real data, different values/structure.
- 1-trace-1-case: 7p8ux fresh (not in any ledger). No sibling cases.
