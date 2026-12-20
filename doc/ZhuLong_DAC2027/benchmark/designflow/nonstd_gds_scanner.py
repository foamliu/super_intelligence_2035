#!/usr/bin/env python3
"""Comprehensive scan of all GDS fixtures under assets/.

Classifies each .gds file and flags non-standard binary GDSII that real EDA
tools (calibre/argus) reject, per C_shard_calibre_deadlock_analysis_20261208.md.

Detection model
---------------
Each file is classified by `file_type`:
  - empty       : < 4 bytes
  - text_mock   : not binary GDSII (text stub / "%GDS% mock" / "GDSII FAKE" /
                  "GDSII\\x00..." placeholder). These belong to pure-Python NA
                  cases; they are NOT "non-standard GDSII needing regeneration"
                  — they are deliberately fake and consumed only by text parsers.
  - binary      : real GDSII record stream (first record length sane + record
                  type in valid set).

For binary files we walk records and report:
  - header_version   : first 2 bytes of HEADER (0x00) body, read regardless of
                       declared dtype (so malformed-HEADER files still yield a
                       version). None if no HEADER record.
  - header_malformed : True if HEADER dtype != 0x02 OR HEADER rlen != 6
                       (standard HEADER = len 6, dtype 0x02, 2-byte version).
  - n_type11 (ENDEL) : count of record type 0x11 (standard end-element).
  - n_type12         : count of record type 0x12 (SNAME in standard; or
                       mis-emitted ENDEL in the non-standard writer).
  - endel_nonstd     : True iff n_type11==0 AND n_type12>0 (writer emitted 0x12
                       as the end-element marker; no real ENDEL exists).
  - nonstd           : True iff (header_version is not None and != 600)
                       OR endel_nonstd.   [header_malformed alone is NOT auto-
                       nonstd — version may still be 600; flagged for review]

role (best-effort path classification):
  hidden_B  : path contains /hidden/
  chk_artifact : path contains 'pgl_chk_' or '/tmp' (check-run output, not a
                 fixture the candidate receives)
  canonical : otherwise (the A-side fixture)
"""
import os, sys, struct

BENCH = "/nasdata/app.e0031982/code/EDA-Flow-Bench"
ASSETS = os.path.join(BENCH, "benchmarks/EDA-Eval-DesignFlow/assets")
CASES = os.path.join(BENCH, "benchmarks/EDA-Eval-DesignFlow/cases")
VALID_RTYPES = set(range(0x00, 0x3A))  # generous; GDSII record types < 0x3A

def shard_of(case_id):
    for s in ("A", "B", "C", "D"):
        if os.path.exists(os.path.join(CASES, s, case_id + ".json")):
            return s
    return "?"

def role_of(rel):
    if "/hidden/" in rel or rel.startswith("hidden/"):
        return "hidden_B"
    low = rel.lower()
    if "pgl_chk_" in low or "/tmp" in low:
        return "chk_artifact"
    return "canonical"

def classify_and_parse(path):
    try:
        with open(path, "rb") as f:
            data = f.read()
    except Exception as e:
        return {"file_type": "empty", "err": f"open:{e}"}
    n = len(data)
    if n < 4:
        return {"file_type": "empty", "err": "too small", "size": n}
    # binary vs text_mock: is the first record a sane binary GDSII record?
    rlen = struct.unpack(">H", data[0:2])[0]
    rtype = data[2] if n > 2 else 0xFF
    is_binary = (4 <= rlen <= n) and (rtype in VALID_RTYPES)
    info = {
        "file_type": "binary" if is_binary else "text_mock",
        "size": n, "header_version": None, "header_malformed": False,
        "n_recs": 0, "n_type11": 0, "n_type12": 0, "endel_nonstd": False,
        "parse_ok": True, "err": "",
    }
    if not is_binary:
        return info
    i = 0
    while i + 4 <= n:
        rlen = struct.unpack(">H", data[i:i+2])[0]
        if rlen < 4 or i + rlen > n:
            info["parse_ok"] = False
            info["err"] = f"bad rlen {rlen} at {i}"
            break
        rtype = data[i+2]
        rdt = data[i+3]
        body = data[i+4:i+rlen]
        info["n_recs"] += 1
        if rtype == 0x11:
            info["n_type11"] += 1
        elif rtype == 0x12:
            info["n_type12"] += 1
        if rtype == 0x00:  # HEADER
            if len(body) >= 2:
                info["header_version"] = struct.unpack(">H", body[:2])[0]
            if rdt != 0x02 or rlen != 6:
                info["header_malformed"] = True
        i += rlen
        if rtype == 0x04:  # ENDLIB
            break
    info["endel_nonstd"] = (info["n_type12"] > 0 and info["n_type11"] == 0)
    return info

def main():
    out = sys.stdout
    cols = ["case_id", "shard", "gds_relpath", "role", "file_type", "size_b",
            "header_version", "header_malformed", "n_recs", "n_type11_endel",
            "n_type12", "endel_nonstd", "nonstd", "parse_ok", "err", "reason"]
    out.write("\t".join(cols) + "\n")
    gds_files = []
    for root, dirs, files in os.walk(ASSETS):
        for fn in files:
            if fn.lower().endswith(".gds"):
                gds_files.append(os.path.join(root, fn))
    gds_files.sort()
    for path in gds_files:
        rel = os.path.relpath(path, ASSETS)
        case_id = rel.split(os.sep)[0]
        shard = shard_of(case_id)
        role = role_of(rel)
        info = classify_and_parse(path)
        hv = info.get("header_version")
        hv_s = "" if hv is None else str(hv)
        nonstd = False
        reasons = []
        if info["file_type"] == "binary":
            if hv is not None and hv != 600:
                nonstd = True
                reasons.append(f"HEADER_version={hv}(!=600)")
            if info["endel_nonstd"]:
                nonstd = True
                reasons.append(f"ENDEL=0x12(n12={info['n_type12']},n11=0)")
            if info["header_malformed"] and not nonstd:
                reasons.append("HEADER_malformed(dtype/len;version=%s)" % hv_s)
        flag = "NONSTD" if nonstd else "OK"
        row = [case_id, shard, rel, role, info["file_type"], str(info.get("size", "")),
               hv_s, str(info.get("header_malformed", "")), str(info.get("n_recs", "")),
               str(info.get("n_type11", "")), str(info.get("n_type12", "")),
               str(info.get("endel_nonstd", "")), flag, str(info.get("parse_ok", "")),
               info.get("err", ""), ";".join(reasons)]
        out.write("\t".join(row) + "\n")

if __name__ == "__main__":
    main()
