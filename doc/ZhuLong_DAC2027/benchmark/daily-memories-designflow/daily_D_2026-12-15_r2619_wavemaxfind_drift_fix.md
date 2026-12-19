# Daily D 2026-12-15 r2619 — WaveMaxFind-001 test-field-vs-disk drift fix

## Context
- .75 infra-block r158 (open_session timeout 600s @ :8670, non-ability per 铁律2)
- P0 forge fix queue: shard D=0 (GET /api/fixing → 1 case all shard C)
- D deepread backlog exhausted (r2493 stop-loss + r2615 rescan)
- → infra-block heartbeat round + §4.4 offline spot-check

## Case: EDA-Eval-DesignFlow-WaveMaxFind-001 (waveform, judge_layers=[L1])
**image-required PNG→CSV damped-sinusoid extrema reading (vision 线核心评测对象)**

### GAP found: test-field-vs-disk drift (BROKEN case)
2026-11-14 image-required restoration updated:
- task_brief.md (→ read wave_vb_A.png, produce wv_summary.csv)
- hidden_manifest.json (→ image_required:true, text waveforms removed)
- test field in case JSON (→ image CSV 12cond a-l design with oracle subprocess)

But did NOT sync to disk:
- reference/WaveMaxFind-001/check.py (still OLD text-waveform CLI script design, 15cond a-o, refs deleted waveform_vb.txt/waveform_out.txt/waveform_xa.txt)
- gen_wave_max_ref.py (still text parser)
- reference_submit.zip (still contains gen_wave_max.py, not CSV)
- negatives/* (still script-based)

**Result: ref FAILED check.py 12/15 conds** (subprocess on non-existent text files → rc≠0 → cascade FAIL)

### Fix
1. disk check.py sync == test field (image-required CSV 12cond a-l, oracle subprocess recompute from embedded A_PARAMS)
2. reference_submit.zip rebuild (wv_summary.csv with oracle A values: v(vb),1.0,0.0,0.260933,0.490982,0.739067,0.6,1.0)
3. 8 negatives rewrite as CSV-based
4. negative_selftest.py rewrite (CSV→zip wv_summary.csv packaging)
5. metadata sync (check_sha256/check_size/test_sha256 3-way)

### Verification
- ref check() PASS True ✓
- negative_selftest GREEN (8/8 FAIL, distinct first-fail: b/b/b/e/d/g/d/g) ✓
- §4.9 trio (empty_shell→b / print_a→e / hardcode_signal→d) all FAIL distinct ✓
- anti-hardcode A∩B disjoint (v(vb) vs v(out), all numerics distinct) ✓
- SKIP_RUN=1 run_one.sh: workdir clean, no leak, D jsonl 812 case OK ✓
- k_check=12=k_rationale 12, judge_layers=[L1], sha 3-way consistent ✓
