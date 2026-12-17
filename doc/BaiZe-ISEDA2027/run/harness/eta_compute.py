#!/usr/bin/env python3
"""Compute per-group/arm ETA from落盘 snapshots (T2=09:52, T3=19:57, T4=now).
速度 = (valid_Tb - valid_Ta) / delta_h，两个真实时间点，全部可追到 manifests 落盘文件。
输出 eta_t4_20261217.json + 供 MEMORY 使用的摘要行。
"""
import json, glob, os, time, datetime

BASE = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness"
SDIR = os.path.join(BASE, "swebench_verified_full")
MDIR = os.path.join(BASE, "manifests")

GROUPS = {
    "1213_deepseek6x500": ["0", "1", "2", "3", "4", "arm5"],
    "1214_qwen3827b6x500": ["0", "1", "2", "3", "4", "arm5"],
    "1214_kimik266x500": ["0", "1", "2", "3", "4", "arm5"],
    "1214_glm526x500": ["0", "1", "2", "3", "4", "arm5"],
    "1214_deepseekv4flash6x500": ["0", "1", "2", "3", "4", "arm5"],
}

def armdir(g, a):
    pfx = "arm5" if a == "arm5" else a
    return os.path.join(SDIR, f"predictions_ablate_{pfx}_{g}")

def classify_now(g, a):
    d = armdir(g, a)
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
    now_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now))

    # load T2 (full manifest 09:52) -> valid_at_T2 per arm
    t2 = json.load(open(os.path.join(MDIR, "eta_measured_20261217.json")))
    t2_epoch = 1797472338  # T2 = 2026-12-17 09:52:18
    # load T3 (eta_t3_20261217.json 19:57) -> valid_at_T3
    t3 = json.load(open(os.path.join(MDIR, "eta_t3_20261217.json")))
    t3_epoch = 1797508643  # 19:57:23

    out = {
        "generated_at": now_str,
        "T4_epoch": int(now),
        "windows": {
            "T2_09h52": t2_epoch,
            "T3_19h57": t3_epoch,
            "T4_now": int(now),
            "dt_T2_T4_h": round((now - t2_epoch) / 3600, 3),
            "dt_T3_T4_h": round((now - t3_epoch) / 3600, 3),
        },
        "eval_fixed_h": 6.0,
        "groups": {},
    }

    summary_lines = []
    for g, arms in GROUPS.items():
        out["groups"][g] = {}
        g_eta = {}
        for a in arms:
            v, i, c, latest = classify_now(g, a)
            t2key = ("arm" + a) if a != "arm5" else "arm5"
            vt2 = t2["groups"][g][t2key]["valid_total"]
            vt3 = t3["groups"][g][a]["valid"]
            wr = max(0, 500 - v - i - c) + i  # pending + infra(resume)
            # speeds
            spd_2_4 = (v - vt2) / ((now - t2_epoch) / 3600)
            spd_3_4 = (v - vt3) / ((now - t3_epoch) / 3600)
            spd_2_4 = max(spd_2_4, 0.0)
            spd_3_4 = max(spd_3_4, 0.0)
            out["groups"][g][a] = {
                "valid_T2": vt2, "valid_T3": vt3, "valid_T4": v,
                "infra": i, "cap": c,
                "pending": max(0, 500 - v - i - c),
                "work_remaining": wr,
                "spd_T2T4_h": round(spd_2_4, 2),
                "spd_T3T4_h": round(spd_3_4, 2),
                "latest_mtime": time.strftime("%m-%d %H:%M", time.localtime(latest)),
            }
            if wr > 0:
                # ETA hours using both speeds (fastest = max speed, slowest = min speed>0)
                spd_hi = max(spd_2_4, spd_3_4)
                spd_lo = min([s for s in (spd_2_4, spd_3_4) if s > 0] or [spd_hi])
                if spd_lo > 0:
                    eta_fast_h = wr / spd_hi
                    eta_slow_h = wr / spd_lo
                else:
                    eta_fast_h = eta_slow_h = float("inf")
                g_eta[a] = {"wr": wr, "fast_h": eta_fast_h, "slow_h": eta_slow_h,
                            "spd_hi": spd_hi, "spd_lo": spd_lo}
            else:
                g_eta[a] = {"wr": 0, "fast_h": 0, "slow_h": 0, "spd_hi": 0, "spd_lo": 0}

        # group close ETA = max over arms of (fast/slow)
        if g_eta:
            fast_h = max(x["fast_h"] for x in g_eta.values())
            slow_h = max(x["slow_h"] for x in g_eta.values())
            bottleneck = max(g_eta.items(), key=lambda kv: kv[1]["wr"])
            out["groups"][g]["_summary"] = {
                "close_fast_h": round(fast_h, 1), "close_slow_h": round(slow_h, 1),
                "close_fast_at": time.strftime("%m-%d %H:%M", time.localtime(now + fast_h * 3600)),
                "close_slow_at": time.strftime("%m-%d %H:%M", time.localtime(now + slow_h * 3600)),
                "report_fast_at": time.strftime("%m-%d %H:%M", time.localtime(now + (fast_h + 6) * 3600)),
                "report_slow_at": time.strftime("%m-%d %H:%M", time.localtime(now + (slow_h + 6) * 3600)),
                "bottleneck_arm": bottleneck[0], "bottleneck_wr": bottleneck[1]["wr"],
            }
            s = out["groups"][g]["_summary"]
            summary_lines.append(
                f"{g}: 收口 {s['close_fast_h']}h~{s['close_slow_h']}h ({s['close_fast_at']}~{s['close_slow_at']}) "
                f"/ 报告 {s['report_fast_at']}~{s['report_slow_at']} · 瓶颈 {s['bottleneck_arm']}(wr={s['bottleneck_wr']})"
            )

    with open(os.path.join(MDIR, "eta_t4_20261217.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(json.dumps(out, ensure_ascii=False, indent=2))
    print("\n===== SUMMARY =====")
    for l in summary_lines:
        print(l)

if __name__ == "__main__":
    main()
