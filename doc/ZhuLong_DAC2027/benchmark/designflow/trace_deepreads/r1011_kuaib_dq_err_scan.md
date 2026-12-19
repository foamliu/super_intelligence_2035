# r1011 Deepread: kuaib (DQ_Err scan produce-task)

## Trace source
- session: 1795065974673_kuaib.messages.json
- user: chaor @ hfeg0pkn002
- mc: 27, keywords: verilog:164;pyaether:15 (clean A-pure digital)
- fresh-diff: 6 fresh from 776 digA cands (scan ssh_eda_search_20261123_064315, ledger 5536 sids)

## User intent (verbatim)
"帮我检查下面目录中所有文件夹下的log文件 A_Summary.rpt和B_Summary.rpt，如果其中有DQ_Err:不是0的，告诉我目录"
Path: /proj/dscqa/V0/simdir/verilog/chaor/verilog.ddr6.dscqa.0825new/1118_TT_regression

## Trace gold (msg #37, check_dq_err.py)
Agent wrote a Python script that:
1. os.walk(base) recursively
2. Finds A_Summary.rpt and B_Summary.rpt
3. Regex `DQ_Err\s*:\s*(-?\d+)` extracts value
4. If val != 0, records (rel_dir, filename, val, line)
5. Prints all found entries or "all zero" message

## Agent findings (msg #43)
- 2 dirs with DQ_Err != 0:
  1. hrt_LFSR_mode_hrt_LFSR_mode_for2psd.X2P3_11600_dualpsd (20 A + 26 B errors)
  2. reset.X2P6_11600 (2 A errors)
- Remaining 33 dirs: all DQ_Err = 0

## Report format (msg #24)
```
Global_Seed is 5257346
==================================================
Passed: >>>  PowerUp    DQ_Err:0, DQS_t_Err:0, ...
Failed: >>>  PDX sync...    DQ_Err:0, ..., CACSCK_ODT_Err:800, Monitor_Err:0
==================================================
            Total Pattern:  4
            Failed Pattern: 1
            Passed Pattern: 3
```

## Case synthesis
- Generalized: scan_dq_err.py <root_dir> <output_json>
- A fixture: tree_A.tar.gz (11 dirs, 19 files, 2 error dirs trace-faithful)
- Hidden B: tree_B.tar.gz (12 dirs, 21 files, 3 error dirs all different from A)
- Anti-hardcode: B dir names (data_eye_2d/gear_down/self_refresh_abort) ≠ A (hrt_LFSR_mode/reset); B DQ_Err values disjoint from A
- check.py: 18 assertions (k=18≥8)
- Ref PASS 18/18 + 3 negs FAIL + E2E PASS
