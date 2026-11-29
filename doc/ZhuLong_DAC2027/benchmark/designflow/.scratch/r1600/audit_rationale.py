import json, os, re, sys, glob
CASE_DIR = "/nasdata/app.e0031982/code/EDA-Flow-Bench/benchmarks/EDA-Eval-DesignFlow/cases/C"
CIRCLED = re.compile(r"[\u2460-\u2473\u3251-\u325f\u32b1-\u32bf]")
LEAD_K = re.compile(r"^\s*(\d+)\s*\u6761\u65ad\u8a00")
def audit_one(path):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except Exception as e:
        return ("JSON_ERR", str(e))
    md = d.get("metadata", {}) or {}
    tr = md.get("test_rationale", "")
    if not tr:
        return ("NO_RATIONALE", "")
    m = LEAD_K.match(tr)
    k = int(m.group(1)) if m else None
    markers = CIRCLED.findall(tr)
    nmark = len(markers)
    consistent = (k is not None and k == nmark)
    min_ok = (k is not None and k >= 8)
    return (k, nmark, consistent, min_ok, tr[:90].replace("\n"," "))
def main():
    paths = sorted(glob.glob(os.path.join(CASE_DIR, "*.json")), key=os.path.getmtime, reverse=True)[:30]
    bad = []
    for p in paths:
        cid = os.path.basename(p).replace(".json","")
        res = audit_one(p)
        if res[0] in ("JSON_ERR","NO_RATIONALE"):
            bad.append((cid, res)); print(f"FAIL {cid}: {res}"); continue
        k, nmark, consistent, min_ok, preview = res
        status = "OK" if (consistent and min_ok) else "BAD"
        if status == "BAD": bad.append((cid, res))
        print(f"{status:4} {cid}: k={k} markers={nmark} consistent={consistent} min8={min_ok} | {preview}")
    print(f"\n=== {len(paths)} audited, {len(bad)} bad ===")
    return 0 if not bad else 1
if __name__ == "__main__":
    sys.exit(main())
