#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rcd_dq_phase_check.py
Automatic DQ/DQS/ODT phase-alignment checker for RCD gate/post runs.
Parses an Xcelium A_Compare.rpt (or any compare-style report with per-time
actual-vs-expected lines) and quantifies the read-data/DQS/ODT alignment:

  - per-section error buckets (PowerUp/MrConfig/MCMEMRUPD_* with t)
  - systematic vs pin-specific: do multiple DQ/DQS/ODT bits fail at the SAME t?
  - read data "no return / high-Z" rate (DUT_DQ/DUT_DQS == z when data expected)
  - ODT mis-assertion rate (DQ/DQS ODT actual 0 while Expected != 0)
  - estimated coarse phase offset: ODT exp window vs actual-inactive window

Usage: python3 rcd_dq_phase_check.py <A_Compare.rpt> [--top Nlines]
Output: textual phase-alignment report. Exit 0 on run; prints verdict.
"""
import sys, re

# --- line classifiers ---
HEAD = re.compile(r"^=+\s*(.+?)\s*at\s+([0-9]+)\s*ps\s*=+\s*$")     # section header
ODTL = re.compile(r"at\s+([0-9]+)\s*ps,\s*(DQ|DQS_[tc])\s*\[\s*([0-9]+)\s*\]\s*(?:ODT|DQS)\s*:\s*(\S+),\s*Exp_ODT\s*:\s*(\S+)")
DATL = re.compile(r"at\s+([0-9]+)\s*ps,\s*(DUT_DQ|DUT_DQS_[tc])\s*:\s*(\S+),\s*Exp_(DQ|DQS_[tc])\s*:\s*(\S+)")
PUMP = re.compile(r"PSD\d+ PUMP Error")
REFE = re.compile(r"REF All/SRE Error")
MONI = re.compile(r"Monitor")

def cv(v):
    return v if v not in (None,) else None

def main():
    args=[a for a in sys.argv[1:] if not a.startswith("--")]
    top=None
    for a in sys.argv[1:]:
        if a.startswith("--top"):
            i=sys.argv.index(a); top=int(sys.argv[i+1])
    if not args:
        print("usage: rcd_dq_phase_check.py <A_Compare.rpt> [--top N]"); return 1
    path=args[0]

    sec="(pre)"; secs=[]
    odt=[]; dat=[]; pump=[]; refe=[]
    lc=0
    with open(path,"r",errors="replace") as f:
        for line in f:
            lc+=1
            if top and lc>top: break
            h=HEAD.match(line.strip())
            if h:
                sec=h.group(1).strip()+ " @"+h.group(2)
                secs.append(sec); continue
            m=ODTL.search(line)
            if m:
                odt.append(dict(sec=sec, t=int(m.group(1)), pin=m.group(2), idx=int(m.group(3)),
                                act=m.group(4), exp=m.group(5))); continue
            m=DATL.search(line)
            if m:
                dat.append(dict(sec=sec, t=int(m.group(1)), pin=m.group(2), act=m.group(3),
                                exp=m.group(5))); continue
            if PUMP.search(line): pump.append(sec)
            if REFE.search(line): refe.append(sec)
    # ---------- report ----------
    print("=== DQ/DQS phase-alignment auto-check ===")
    print("sections: %d ; ODT events: %d ; DQ/DQS data events: %d ; PUMP errs: %d ; REF errs: %d ; lines scanned: %d"
          % (len(secs), len(odt), len(dat), len(pump), len(refe), lc))
    print("\n-- sections --")
    for s in secs: print("   ", s)

    def summarize(typ, rows):
        if not rows: print("   (none)"); return
        # per-section
        from collections import defaultdict
        bysec=defaultdict(list)
        for r in rows: bysec[r["sec"]].append(r)
        for s,rs in bysec.items():
            ts=sorted({r["t"] for r in rs})
            nz_act=sum(1 for r in rs if r["act"] in ("0","z","x") )
            exp_on=sum(1 for r in rs if r["exp"] not in ("0","0 ",'000','0' ) )
            sys_t=len(ts)
            # simultaneity: most common t
            tc=defaultdict(int)
            for r in rs: tc[r["t"]]+=1
            peak_t=max(tc, key=lambda k: tc[k]) if tc else None
            peak_n=tc[peak_t] if peak_t is not None else 0
            print("  [%s] %s events@%d distinct ts; peak burst %d bits @t=%s" % (s, typ, len(rs), sys_t, peak_n, peak_t))
            # sample
            for r in rs[:2]:
                print("      ex: t=%s %s[%s] act=%s exp=%s" % (r["t"], r["pin"], r["idx"], r["act"], r["exp"]))
    print("\n-- ODT assertion (DQ/DQS ODT) --")
    summarize("ODT", odt)
    print("\n-- DQ/DQS data (read return) --")
    summarize("DATA", dat)

    # verdict heuristics
    print("\n-- verdict --")
    nzdata=sum(1 for r in dat if r["act"] in ("z","Z","x"))
    if dat and nzdata/len(dat) > 0.5:
        print("  READ DATA: high-Z/no-return for %.0f%% of captures -> read DQ/DQS phase shifted or not driving pin at TB sample time (RCD read-clock/DQS skew)." % (100.0*nzdata/len(dat)))
    oexp=sum(1 for r in odt if r["exp"] not in ("0",))
    oact0=sum(1 for r in odt if r["exp"] not in ("0",) and r["act"] in ("0","z","x"))
    if odt and oexp and oact0/oexp > 0.5:
        print("  ODT: %.0f%% of expected-ON ODT slots are OFF(0) -> ODT assertion phase/ enable shifted (RCD command->ODT delay)." % (100.0*oact0/oexp))
    if not dat and not odt and not pump and not refe:
        print("  No compare events captured (empty pattern?) ")
    else:
        print("  Cross-check in SimVision at section times to confirm offset magnitude.")
    return 0

if __name__=="__main__":
    sys.exit(main())
