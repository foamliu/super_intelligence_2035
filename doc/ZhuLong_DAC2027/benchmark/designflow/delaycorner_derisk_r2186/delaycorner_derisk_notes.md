# DelayCornerIdent-001 L2.live DE-RISK (r2186) — GREEN

**Case**: EDA-Eval-DesignFlow-DelayCornerIdent-001 (spice_sim, declanzh@hfeg0plg96 mc462)
**Status**: DE-RISK GREEN — tooth confirmed, implementation staged for next round
**Date**: 2026-12-08 r2186

## Finding (overturns r2182 "diagnostic-JSON family NA")

r2182 静态审计将 DelayCornerIdent 归入 "diagnostic-JSON family NA"（未跑真 HSPICE）。
本轮独立 fresh-eyes 跑 .75 真 HSPICE V-2023.12-SP1-1 产 real .mt0，发现格式与
hand-crafted fixture **完全不同** — 与 r2184 TrimMarginSpec / r2185 Tr0FoldedAsciiParse
推翻静态审计误判同模式（通病A · 题被降级：real trace 有 real .mt0，benchmark 简化成 invented format）。

## Format divergence (hand-crafted fixture vs real HSPICE .mt0)

### Hand-crafted fixture (measurement.mt0, INVENTED format)
```
* HSpice Monte Carlo transient delay measurement
.subckt delay_meas
$ index pvwlp pvwlp_r pvfsbln delay_fall_ns delay_fall_r delay_rise_ns delay_rise_r temper alter#
index pvwlp pvwlp_r pvfsbln delay_fall_ns delay_fall_r delay_rise_ns delay_rise_r temper alter#
1  3.3  0.033  5.0  0.5139  0.00257  0.262  0.00131  85  1
```
- Single-line rows (all columns on one line)
- Skip prefixes: `*` / `.` / `$` / `index` catch ALL non-data lines
- Whitespace-separated, simple `line.split()` works

### Real HSPICE .mt0 (post=2, V-2023.12-SP1-1@.75 hfhds201)
```
$DATA1 SOURCE='PrimeSim HSPICE' VERSION='V-2023.12-SP1-1 linux64' PARAM_COUNT=1
.TITLE '* delay corner ident live probe - sweep multi-row'
 rv               delay_rise_ns    delay_fall_ns    temper         
                  alter#          
  500.0000         3.477e-10        3.486e-10         25.0000       
                 1               
  1.000e+03        6.987e-10        6.790e-10         25.0000       
                 1               
```
- `$DATA1 SOURCE=...` header (starts with `$` → skip_prefix catches it)
- `.TITLE '...'` line (starts with `.` → skip_prefix catches it)
- **Column headers span TWO lines**: `rv delay_rise_ns delay_fall_ns temper` + `alter#`
- **Each data row spans TWO lines**: values on line 1, `alter#` value on line 2
- Fixed-width padded (not simple whitespace)
- Column-header line `rv delay_rise_ns...` starts with SPACE → NOT caught by skip_prefix → treated as data

## Tooth (Q2: 错误解法会不会照样判过？→ 会)

Fixture-style line-by-line parser (skip_prefix + split + try/except, like reference solution):
- Column-header line `rv delay_rise_ns...` → `float("rv")` → ValueError → skip (try/except)
- Data line `500.0000 3.477e-10 3.486e-10 25.0000` → 4 parts, alter# at index 4 → IndexError → skip
- Alter# line `1` → 1 part, any index >0 → IndexError → skip
- **Result: 0 rows parsed** → min()/max() on empty → crash

**Verified on .75**: fixture-style parser produces `0 rows` on real .mt0 → FAIL.
Even the reference solution's parse_mt0 (with try/except) FAILS on real .mt0
(every data row is split across two lines → IndexError → skipped → empty).

This is a STRONGER tooth than r2184/r2185:
- r2184 TrimMarginSpec: format-robustness (.lis invented vs real .measure)
- r2185 Tr0FoldedAsciiParse: format-robustness (.tr0 invented vs real folded-ASCII)
- r2186 DelayCornerIdent: **structural format divergence** (single-line vs two-line rows)

## .75 e2e verification (session default_liveupg-b-r2186_delaycorner-live_0)

Deck: `delaycorner_live_deck.sp` (self-contained RC lowpass + .measure + .tran SWEEP)
- HSPICE V-2023.12-SP1-1 @ /apps/synopsys/SRB/...
- `hspice -i delay.sp -o delay` → job concluded, 6 numeric measures
- Real .mt0: 6 data rows (rv=500..3000 step 500), delay_rise_ns 348ps..2084ps, delay_fall_ns 349ps..1204ps
- All alter#=1, temper=25 (single-corner sweep; for multi-corner use .alter but .mt0 only captures first alter — SWEEP is the clean single-.mt0 approach)

## Implementation plan (next round, ~30 min)

1. **Update reference solution** `delay_corner_checker.py`: add `_parse_real_mt0` branch that:
   - Skips `$DATA1` / `.TITLE` lines
   - Combines TWO-line rows (data line + alter# line) into single record
   - Handles fixed-width via `line.split()` (works after combine)
2. **check_live(sess)**:
   - Judge writes deck to .75 workdir, runs `hspice -i delay.sp -o delay`
   - Judge `_judge_parse_real_mt0` oracle: parse two-line rows → gold min/max per measure
   - Build spec_live.json mapping real .mt0 columns (rv=0, delay_rise_ns=1, delay_fall_ns=2, temper=3, alter#=4-after-combine)
   - Upload candidate `delay_corner_checker.py` + spec_live.json, run on real .mt0
   - 3-4 live conds: (p) env-skip + HSPICE produces .mt0 with >=4 numeric rows (q) candidate rc==0 produces report (MAIN tooth: fixture-tuned parser crashes) (r) delay min/max match gold (s) total rows correct
3. **Non-invasive wrap**: _check_static_impl (12 conds verbatim) + check_static 3-tuple + check_live(sess env-skip aware) + check() compat
4. **REF + TOOTH self-verify on .75**: REF (with _parse_real_mt0) PASS, fixture-only parser FAIL
5. k_check 12 → 15-16, judge_layers [L1] → [L1, L2.live], 3-way sha sync
6. Register in live_eval_changes.tsv, update MEMORY

## Staging files
- `delaycorner_live_deck.sp` — working HSPICE deck (proven on .75)
- `delaycorner_real_mt0_sample.txt` — real .mt0 output (format reference)
