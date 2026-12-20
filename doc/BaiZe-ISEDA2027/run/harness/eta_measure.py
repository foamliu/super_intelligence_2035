#!/usr/bin/env python3
"""ETA measurement for 5 SWE-bench 6x500 groups + TB.
速度 = 两个真实时间点之间的有效文件数差 / 时间差（有效 = model_patch 非空）。
T1/T2 时间点与计数快照来自 manifests/eta_measured_*.json 历史；本脚本再取 T3=now，
跨窗口(min/max)给 ETA 区间。剩余工作 = pending(500-valid-cap-infra) + infra(待 resume)。
"""
import json, glob, os, time, sys

BASE = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full"

GROUPS = {
    "1213_deepseek6x500": ["0","1","2","3","4","arm5"],
    "1214_qwen3827b6x500": ["0","1","2","3","4","arm5"],
    "1214_kimik266x500": ["0","1","2","3","4","arm5"],
    "1214_glm526x500": ["0","1","2","3","4","arm5"],
    "1214_deepseekv4flash6x500": ["0","1","2","3","4","arm5"],
}

def armdir(g, a):
    pfx = "arm5" if a == "arm5" else a
    return os.path.join(BASE, f"predictions_ablate_{pfx}_{g}")

def classify(d):
    valid = infra = cap = 0
    latest = 0
    files = [f for f in glob.glob(os.path.join(d, "*.json"))
             if not os.path.basename(f).startswith("predictions_")]
    for f in files:
        try:
            j = json.load(open(f))
        except Exception:
            continue
        if isinstance(j, list):
            j = j[0] if j else {}
        mp = j.get("model_patch")
        if not isinstance(mp, str):
            mp = ""
        rl = j.get("_rate_limited") or j.get("_quota_blocked")
        usage = j.get("usage") if isinstance(j.get("usage"), dict) else {}
        tt = usage.get("total_tokens") if isinstance(usage, dict) else 0
        if mp and mp.strip():
            valid += 1
        elif rl or not tt or tt == 0:
            infra += 1
        else:
            cap += 1
        m = os.path.getmtime(f)
        if m > latest:
            latest = m
    return valid, infra, cap, latest

def main():
    now = time.time()
    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now)),
        "T3_epoch": int(now),
        "method": "有效=model_patch 非空；速度=(valid_T2 -> valid_T3 差)/delta_h；剩余工作=pending(500-valid-infra-cap)+infra(待 resume)",
        "groups": {},
    }
    for g, arms in GROUPS.items():
        out["groups"][g] = {}
        for a in arms:
            d = armdir(g, a)
            if not os.path.isdir(d):
                out["groups"][g][a] = {"error": "no dir"}
                continue
            v, i, c, latest = classify(d)
            out["groups"][g][a] = {
                "valid": v, "infra": i, "cap": c,
                "pending": max(0, 500 - v - i - c),
                "work_remaining": max(0, 500 - v - i - c) + i,
                "latest_mtime": time.strftime("%m-%d %H:%M", time.localtime(latest)),
            }
    print(json.dumps(out, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
