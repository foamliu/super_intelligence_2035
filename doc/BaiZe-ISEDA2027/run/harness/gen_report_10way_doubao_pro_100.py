#!/usr/bin/env python3
"""Generate 10-way ablation report (100 cases, arm0-8 + arm9=Qiming, doubao-seed-2.0-pro-cloud).

Per 2026-12-10 user order: 10x100 report = arm0-arm8 + arm9=Qiming,
same 100-case list, same eval, same denominator, model=doubao-seed-2.0-pro-cloud.

Output:
  - run/reports/report_harness_10way_doubao_pro_100_zh.html
  - run/harness/reports/ablation_10way_doubao_pro_100_summary.json

Columns per arm: n / resolved / Pass@1 / ERROR / ABSENT / 空patch(infra) / token
Token dedup: key=(arm, instance_id), take last record by mtime.
"""
import json, glob, os, datetime, hashlib, statistics
from math import comb, erfc, sqrt
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
SVF  = os.path.join(BASE, "swebench_verified_full")
EVAL_DIR  = os.path.join(SVF, "reports")
OUT_HTML  = os.path.join(BASE, "..", "reports",
                         "report_harness_10way_doubao_pro_100_zh.html")
OUT_JSON  = os.path.join(BASE, "reports", "ablation_10way_doubao_pro_100_summary.json")

MODEL = "doubao-seed-2.0-pro-cloud"
DENOM = 100
RUN_TAG = "doubao10x100"
N_ARMS = 10

CONFIGS = [
    {"arm": 0, "harness": "zhulong", "policy": "none", "compaction": "basic", "thinking": "low"},
    {"arm": 1, "harness": "zhulong", "policy": "none", "compaction": "basic", "thinking": "medium"},
    {"arm": 2, "harness": "zhulong", "policy": "none", "compaction": "agentic", "thinking": "low"},
    {"arm": 3, "harness": "zhulong", "policy": "none", "compaction": "agentic", "thinking": "medium"},
    {"arm": 4, "harness": "zhulong", "policy": "policy", "compaction": "basic", "thinking": "low"},
    {"arm": 5, "harness": "zhulong", "policy": "policy", "compaction": "basic", "thinking": "medium"},
    {"arm": 6, "harness": "zhulong", "policy": "policy", "compaction": "agentic", "thinking": "low"},
    {"arm": 7, "harness": "zhulong", "policy": "policy", "compaction": "agentic", "thinking": "medium"},
    {"arm": 8, "harness": "cline-patched", "policy": "none", "compaction": "basic", "thinking": "medium"},
    {"arm": 9, "harness": "qiming", "policy": "none", "compaction": "none", "thinking": "none",
     "pred_dir": "predictions_ablate_arm9_doubao10x100"},
]

IDS_FILE = os.path.join(SVF, "ablation_set_100.txt")


def get_sha256():
    if not os.path.exists(IDS_FILE):
        return "N/A"
    h = hashlib.sha256()
    with open(IDS_FILE, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def load_ablation_set():
    ids = []
    with open(IDS_FILE) as f:
        for line in f:
            iid = line.strip()
            if iid:
                ids.append(iid)
    return set(ids), ids


def harness_name_for(cfg):
    if cfg["harness"] == "zhulong" and cfg["policy"] == "policy":
        return "zhulong-policy"
    return cfg["harness"]


def pred_dir_for(cfg):
    if "pred_dir" in cfg:
        return os.path.join(SVF, cfg["pred_dir"])
    return os.path.join(SVF, f"predictions_ablate_{cfg['arm']}_{RUN_TAG}")


def load_eval(cfg, run_tag):
    hname = harness_name_for(cfg)
    f = os.path.join(EVAL_DIR, f"eval_ablate_{cfg['arm']}_{run_tag}_{hname}.json")
    if not os.path.exists(f):
        return set(), set(), set(), 0
    d = json.load(open(f))
    return (set(d.get("resolved", [])), set(d.get("failed", [])),
            set(d.get("infra_or_quota", [])), d.get("n", 0))


def load_usage_dedup(cfg, run_tag, ablation_ids):
    hname = harness_name_for(cfg)
    pdir = pred_dir_for(cfg)
    files = [f for f in glob.glob(os.path.join(pdir, f"{hname}__*.json"))]

    records_total = len(files)

    case_records = {}
    for f in sorted(files):
        try:
            d = json.load(open(f))
            elem = d[0] if isinstance(d, list) and d else (d if isinstance(d, dict) else {})
            iid = elem.get("instance_id", "")
            if not iid:
                iid = os.path.basename(f).replace(f"{hname}__", "").replace(".json", "")

            u = elem.get("usage", {}) or {}
            if isinstance(u, list):
                u = u[0] if u else {}
            inp = u.get("input_tokens", 0) or 0
            out = u.get("output_tokens", 0) or 0
            tt  = u.get("total_tokens", 0) or (inp + out)
            cl  = u.get("n_api_calls", u.get("api_calls", 0)) or 0
            patch_nonempty = bool((elem.get("model_patch", "") or "").strip())

            mtime = os.path.getmtime(f)
            rec = {
                "instance_id": iid,
                "input_tokens": inp,
                "output_tokens": out,
                "total_tokens": tt,
                "n_api_calls": cl,
                "has_patch": patch_nonempty,
                "mtime": mtime,
                "file": os.path.basename(f),
            }

            if iid not in case_records or mtime > case_records[iid]["mtime"]:
                case_records[iid] = rec
        except Exception:
            pass

    all_unique = set(case_records.keys())
    filtered = {iid: rec for iid, rec in case_records.items() if iid in ablation_ids}
    records_unique = len(filtered)
    dup_dropped = records_total - records_unique

    iid_counts = Counter()
    for f in files:
        try:
            d = json.load(open(f))
            elem = d[0] if isinstance(d, list) and d else (d if isinstance(d, dict) else {})
            iid = elem.get("instance_id", "")
            if not iid:
                iid = os.path.basename(f).replace(f"{hname}__", "").replace(".json", "")
            iid_counts[iid] += 1
        except:
            pass
    actual_dupes = {iid: c for iid, c in iid_counts.items() if c > 1}

    tot_in = sum(r["input_tokens"] for r in filtered.values())
    tot_out = sum(r["output_tokens"] for r in filtered.values())
    tot_tot = sum(r["total_tokens"] for r in filtered.values())
    tot_calls = sum(r["n_api_calls"] for r in filtered.values())
    has_usage = sum(1 for r in filtered.values() if r["total_tokens"] > 0)
    has_patch = sum(1 for r in filtered.values() if r["has_patch"])

    case_tokens = [r["total_tokens"] for r in filtered.values()]
    mean_tok = statistics.mean(case_tokens) if case_tokens else 0
    median_tok = statistics.median(case_tokens) if case_tokens else 0

    return {
        "records_total": records_total,
        "records_unique": records_unique,
        "dup_dropped": dup_dropped,
        "actual_dupes": actual_dupes,
        "has_usage": has_usage,
        "has_patch": has_patch,
        "input_tokens": tot_in,
        "output_tokens": tot_out,
        "total_tokens": tot_tot,
        "n_api_calls": tot_calls,
        "mean_tokens": mean_tok,
        "median_tokens": median_tok,
        "per_case": [filtered[iid] for iid in sorted(filtered.keys())],
        "n_in_ablation": len(all_unique & ablation_ids),
        "n_outside_ablation": len(all_unique - ablation_ids),
    }


def scan_policy_audit(run_tag):
    """防再犯机制① (2026-12-10 用户令): 从 policy_audit.ndjson 动态统计每臂 policy 状态。

    唯一证据 = trace 中的 plugin.ready + deny/allow 计数（不是 env 存在）。
    返回: {arm: {"files": n, "plugin_ready": n, "deny": n, "allow": n,
                 "deny_rc": n, "allow_rc": n, "status": ...}}
    """
    import re
    results = {}
    for arm in range(10):
        results[arm] = {"files": 0, "plugin_ready": 0, "deny": 0, "allow": 0,
                        "deny_rc": 0, "allow_rc": 0, "status": "NO_AUDIT"}
    # policy arms 4-7 use /tmp/zhulong_policy_*/policy_audit.ndjson
    for f in glob.glob("/tmp/zhulong_policy_*/policy_audit.ndjson"):
        try:
            text = open(f, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        if run_tag not in text:
            continue
        m = re.search(r"ablate_(\d+)_" + run_tag, text)
        if not m:
            continue
        arm = int(m.group(1))
        if arm not in results:
            continue
        results[arm]["files"] += 1
        if '"plugin.ready"' in text:
            results[arm]["plugin_ready"] += 1
        results[arm]["deny"] += text.count('"decision":"deny"')
        results[arm]["allow"] += text.count('"decision":"allow"')
        results[arm]["deny_rc"] += text.count('"toolName":"run_commands"') and \
            sum(1 for ln in text.splitlines() if '"toolName":"run_commands"' in ln and '"decision":"deny"' in ln)
        results[arm]["allow_rc"] += sum(1 for ln in text.splitlines() if '"toolName":"run_commands"' in ln and '"decision":"allow"' in ln)
    # no-policy arm8 uses /tmp/cline_policy_*/policy_audit.ndjson (should be 0 for current run)
    for f in glob.glob("/tmp/cline_policy_*/policy_audit.ndjson"):
        try:
            text = open(f, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        if run_tag not in text:
            continue
        results[8]["files"] += 1
        if '"plugin.ready"' in text:
            results[8]["plugin_ready"] += 1
        results[8]["deny"] += text.count('"decision":"deny"')
        results[8]["allow"] += text.count('"decision":"allow"')
    # arm0-3, arm9: no policy (zhulong / qiming) → no audit expected
    for arm in range(10):
        cfg = CONFIGS[arm]
        has_policy = (cfg["harness"] == "zhulong" and cfg["policy"] == "policy")
        r = results[arm]
        if has_policy:
            if r["files"] == 0:
                r["status"] = "INVALID (no audit for policy arm)"
            elif r["plugin_ready"] < r["files"]:
                r["status"] = f"MISMATCH (plugin.ready={r['plugin_ready']}<files={r['files']})"
            elif r["allow_rc"] > 0:
                r["status"] = "INVALID (run_commands allow>0)"
            elif r["deny"] == 0:
                r["status"] = "WARN (policy loaded but 0 deny)"
            else:
                r["status"] = f"OK (ready={r['plugin_ready']} deny={r['deny']})"
        else:
            if r["files"] == 0:
                r["status"] = "OK (no audit, no policy)"
            else:
                r["status"] = f"INVALID ({r['files']} audit on no-policy arm)"
    return results


def scan_empty_patches(run_tag):
    results = {}
    for cfg in CONFIGS:
        arm = cfg["arm"]
        hname = harness_name_for(cfg)
        d = pred_dir_for(cfg)
        files = glob.glob(os.path.join(d, f"{hname}__*.json"))
        empty = []
        empty_ability = []
        empty_infra = []
        for f in files:
            try:
                data = json.load(open(f))
                if isinstance(data, list):
                    data = data[0] if data else {}
                if not isinstance(data, dict):
                    continue
                patch = data.get("model_patch", "")
                if not patch or not patch.strip():
                    iid = data.get("instance_id", "")
                    if not iid:
                        iid = os.path.basename(f).replace(f"{hname}__", "").replace(".json", "")
                    usage = data.get("usage", {})
                    if isinstance(usage, list):
                        usage = usage[0] if usage else {}
                    total_tok = usage.get("total_tokens", 0) or 0
                    empty.append(iid)
                    if total_tok > 0:
                        empty_ability.append(iid)
                    else:
                        empty_infra.append(iid)
            except:
                pass
        results[arm] = {
            "total_empty": len(empty),
            "ability_fail": len(empty_ability),
            "infra": len(empty_infra),
            "cases": empty,
        }
    return results


def fmt_tok(n):
    if n == 0: return "0"
    if n >= 1_000_000_000: return f"{n/1e9:.2f}B"
    if n >= 1_000_000: return f"{n/1e6:.1f}M"
    if n >= 1_000: return f"{n/1e3:.1f}K"
    return str(n)


def mcnemar(resolved_a, failed_a, infra_a, resolved_b, failed_b, infra_b):
    exclude = infra_a | infra_b
    universe = (resolved_a | failed_a) & (resolved_b | failed_b) - exclude
    bb = len(resolved_a & universe - resolved_b)
    cc = len(resolved_b & universe - resolved_a)
    if bb + cc == 0:
        return 0, 0, 0.0, 1.0
    elif bb + cc < 25:
        n_disc = bb + cc; k = min(bb, cc)
        p_val = 2 * sum(comb(n_disc, ii) for ii in range(k + 1)) * (0.5 ** n_disc)
        p_val = min(p_val, 1.0)
        return bb, cc, 0.0, p_val
    else:
        chi2 = abs(bb - cc) ** 2 / (bb + cc)
        p_val = erfc(sqrt(chi2 / 2))
        return bb, cc, round(chi2, 3), round(p_val, 4)


def build_html(rows, arm_data, mc_key, mc_all, sha, now, empty_scan, dedup_global, policy_audit):
    policy_status_html = " ".join(
        f"arm{a}=<b>{policy_audit[a]['status']}</b>;" for a in sorted(policy_audit)
    )
    main_rows = ""
    for r in sorted(rows, key=lambda x: x["pass_pct"], reverse=True):
        cfg_str = f"{r['harness']}/{r['policy']}/{r['compaction']}/{r['thinking']}"
        coverage = f"{r['has_usage']}/{DENOM}"
        empty_infra_str = f"{r['empty_patch']}({r['empty_infra']})"
        main_rows += (
            f"<tr><td>arm{r['arm']}</td><td>{cfg_str}</td>"
            f"<td>{r['n']}</td>"
            f"<td>{r['resolved']}/{DENOM}</td><td><strong>{r['pass_pct']:.1f}%</strong></td>"
            f"<td>{r['error_count']}</td>"
            f"<td>{r['absent']}</td>"
            f"<td>{empty_infra_str}</td>"
            f"<td>{coverage}</td>"
            f"<td>{fmt_tok(r['input_tokens'])}</td>"
            f"<td>{fmt_tok(r['output_tokens'])}</td>"
            f"<td>{fmt_tok(r['total_tokens'])}</td>"
            f"<td>{r['n_api_calls']:,}</td>"
            f"<td>{fmt_tok(int(r['tok_per_solve'])) if r['resolved'] > 0 else '-'}</td>"
            f"<td>{fmt_tok(int(r['mean_tokens']))}</td>"
            f"<td>{fmt_tok(int(r['median_tokens']))}</td></tr>\n"
        )

    dedup_rows = ""
    for r in sorted(rows, key=lambda x: x["arm"]):
        u = r["usage_info"]
        status = "OK" if u["records_unique"] == DENOM and not u["actual_dupes"] else "CHECK"
        dedup_rows += (
            f"<tr><td>arm{r['arm']}</td>"
            f"<td>{u['records_total']}</td>"
            f"<td>{u['records_unique']}</td>"
            f"<td>{u['dup_dropped']}</td>"
            f"<td>{u['n_in_ablation']}</td>"
            f"<td>{u['n_outside_ablation']}</td>"
            f"<td>{len(u['actual_dupes'])}</td>"
            f"<td>{status}</td></tr>\n"
        )

    empty_rows = ""
    total_empty = 0
    total_ability = 0
    total_infra = 0
    for cfg in CONFIGS:
        arm = cfg["arm"]
        e = empty_scan.get(arm, {"total_empty": 0, "ability_fail": 0, "infra": 0})
        total_empty += e["total_empty"]
        total_ability += e["ability_fail"]
        total_infra += e["infra"]
        empty_rows += (
            f"<tr><td>arm{arm}</td>"
            f"<td>{e['total_empty']}</td>"
            f"<td>{e['ability_fail']}</td>"
            f"<td>{e['infra']}</td></tr>\n"
        )

    mc_key_rows = ""
    for m in mc_key:
        sig = "显著" if m["p"] < 0.05 else "不显著"
        color = "#d32f2f" if m["p"] < 0.05 else "#666"
        mc_key_rows += (
            f"<tr><td>{m['label']}</td><td>{m['b']}</td><td>{m['c']}</td>"
            f"<td>{m['chi2']:.3f}</td><td style='color:{color}'>{m['p']:.4f}</td><td style='color:{color}'>{sig}</td></tr>\n"
        )

    mc_all_rows = ""
    for m in mc_all:
        sig = "显著" if m["p"] < 0.05 else "不显著"
        mc_all_rows += (
            f"<tr><td>{m['label']}</td><td>{m['b']}</td><td>{m['c']}</td>"
            f"<td>{m['chi2']:.3f}</td><td>{m['p']:.4f}</td><td>{sig}</td></tr>\n"
        )

    best = max(rows, key=lambda x: x["pass_pct"])
    cheapest = min((r for r in rows if r["resolved"] > 0), key=lambda x: x["tok_per_solve"])
    best_tok = min((r for r in rows if r["resolved"] > 0), key=lambda x: x["total_tokens"])
    avg_tok = sum(r["total_tokens"] for r in rows) / len(rows) if rows else 0
    avg_resolve = sum(r["resolved"] for r in rows) / len(rows) if rows else 0

    qiming_row = next((r for r in rows if r["arm"] == 9), None)
    arm8_row = next((r for r in rows if r["arm"] == 8), None)

    global_status = "DEDUPE_PASS" if dedup_global["all_ok"] else "DEDUPE_FAIL"
    offenders = dedup_global.get("offenders", [])

    expected_total = DENOM * N_ARMS

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>10-way 消融实验报告（100 cases · doubao-seed-2.0-pro-cloud · arm0-8 + arm9=Qiming）</title>
<style>
body {{ font-family: -apple-system, "Segoe UI", Roboto, "Noto Sans SC", sans-serif;
       max-width: 1400px; margin: 0 auto; padding: 20px; color: #222; line-height: 1.6; }}
h1 {{ color: #1a3a5c; border-bottom: 3px solid #1a3a5c; padding-bottom: 8px; font-size: 1.5em; }}
h2 {{ color: #1a3a5c; margin-top: 32px; font-size: 1.2em; border-left: 4px solid #4a90d9; padding-left: 10px; }}
table {{ border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 0.85em; }}
th, td {{ border: 1px solid #ccc; padding: 5px 8px; text-align: center; }}
th {{ background: #1a3a5c; color: #fff; font-weight: 600; }}
tr:nth-child(even) {{ background: #f4f7fa; }}
.note {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 10px 14px; margin: 12px 0; font-size: 0.9em; }}
.obs {{ background: #e8f5e9; border-left: 4px solid #4caf50; padding: 10px 14px; margin: 10px 0; font-size: 0.9em; }}
.meta {{ color: #666; font-size: 0.85em; margin-bottom: 16px; }}
.selfcheck {{ background: #e3f2fd; border: 2px solid #1976d2; padding: 12px 16px; margin: 12px 0; font-size: 0.95em; }}
</style></head><body>
<h1>10-way 消融实验报告（100 cases · doubao-seed-2.0-pro-cloud · arm0-8 + arm9=Qiming）</h1>

<div class="selfcheck">
<strong>自检行（Token 去重）</strong><br>
records_total（含重复/超集）= {dedup_global['records_total']} ｜
records_unique（去重后，限 ablation_set_100）= {dedup_global['records_unique']} ｜
dup_dropped = {dedup_global['dup_dropped']}<br>
断言 records_unique == N_cases(100x10={expected_total})：{'PASS' if dedup_global['records_unique'] == expected_total else 'FAIL ('+str(dedup_global['records_unique'])+'!='+str(expected_total)+')'}<br>
每个 (arm, case) 出现次数 == 1：{global_status}
{('<br>Offenders: ' + ', '.join(offenders[:10])) if offenders else ''}
</div>

<div class="meta">
生成时间：{now} ｜ 模型：{MODEL} ｜ Run Tag：{RUN_TAG}<br>
金标臂：arm8（cline-patched 3.0.76）｜ 新增臂：arm9（Qiming）｜ 固定 ablation set N={DENOM} ｜ 清单 sha256：{sha[:16]}...<br>
arm0-7 = zhulong（policy x compact x thinking 2^3=8）；arm8 = cline-patched；arm9 = Qiming（https://github.com/foamliu/Qiming）<br>
10 臂同一清单，分母={DENOM}，可直接横比。唯一自变量 = harness<br>
<strong>Policy 引擎状态（动态，来自 policy_audit.ndjson 统计，非硬编码）</strong>：{policy_status_html}<br>
<strong>token 口径 = 每 (arm,case) 取最后一次运行；跨 run 不累加</strong><br>
六元组口径：harness+版本 / model={MODEL} / workers=8(predict)+8(eval) / N={DENOM} / timeout=1800s / 清单 sha256={sha[:16]}...
</div>

<h2>A. 空 patch 扫描（Part A）</h2>
<table>
<thead><tr><th>臂</th><th>空 patch 总数</th><th>ability_fail（有 token）</th><th>infra（0 token）</th></tr></thead>
<tbody>{empty_rows}</tbody></table>
<div class="meta">
总计：{total_empty} 空 patch（{total_ability} ability_fail + {total_infra} infra）。<br>
ability_fail = 模型调过 API（total_tokens &gt; 0）但未产出 patch = 能力问题；infra = 未调 API（total_tokens=0）= 429/网络/沙箱等基础设施问题。
</div>

<h2>B. Token 去重自检（Part B）</h2>
<table>
<thead><tr><th>臂</th><th>records_total</th><th>records_unique</th><th>dup_dropped</th><th>在 ablation_set 内</th><th>在 ablation_set 外</th><th>实际重复 iid 数</th><th>状态</th></tr></thead>
<tbody>{dedup_rows}</tbody></table>

<h2>核心结论</h2>
<div class="obs" style="background:#e6f7ff;border-left-color:#1890ff">
<p><strong>1. 最高通过率：arm{best['arm']} = {best['pass_pct']:.1f}%（{best['resolved']}/{DENOM}）</strong>
— 配置：{best['harness']}/{best['policy']}/{best['compaction']}/{best['thinking']}</p>
<p><strong>2. 最高 token 效率：arm{cheapest['arm']} = {fmt_tok(int(cheapest['tok_per_solve']))}/解题</strong>
— 通过 {cheapest['resolved']} 题，总 token {fmt_tok(cheapest['total_tokens'])}，配置：{cheapest['harness']}/{cheapest['policy']}/{cheapest['compaction']}/{cheapest['thinking']}</p>
<p><strong>3. 最低 token 消耗：arm{best_tok['arm']} = {fmt_tok(best_tok['total_tokens'])}</strong>
— 通过 {best_tok['resolved']} 题</p>
<p><strong>4. 10 臂平均</strong>：通过 {avg_resolve:.0f} 题，平均 token {fmt_tok(int(avg_tok))}</p>
""" + (f"""<p><strong>5. Qiming vs 金标 arm8</strong>：Qiming {qiming_row['pass_pct']:.1f}%（{qiming_row['resolved']}/{DENOM}）vs arm8 {arm8_row['pass_pct']:.1f}%（{arm8_row['resolved']}/{DENOM}）</p>""" if qiming_row and arm8_row else "") + f"""
</div>

<h2>主表：10 臂 Pass@1 + Token 成本（{RUN_TAG}，{DENOM} cases，去重后）</h2>
<table>
<thead><tr><th rowspan="2">臂</th><th rowspan="2">配置</th><th rowspan="2">n</th>
<th colspan="2">Pass@1</th>
<th rowspan="2">ERROR</th><th rowspan="2">ABSENT</th><th rowspan="2">空patch(infra)</th><th rowspan="2">Token 覆盖</th>
<th colspan="5">Token 使用（去重后）</th>
<th colspan="2">每 case token</th></tr>
<tr><th>resolved</th><th>Pass@1</th>
<th>Input tok</th><th>Output tok</th><th>Total tok</th><th>API calls</th><th>tok/解题</th>
<th>Mean</th><th>Median</th></tr></thead>
<tbody>{main_rows}</tbody></table>
<div class="meta">
ERROR = eval 容器基础设施失败数（eval JSON infra_or_quota）；ABSENT = 缺失 prediction 文件数（n - 实际文件数）；空patch(infra) = prediction 存在但 patch 为空（其中 infra = total_tokens=0 的子集）。<br>
tok/解题 = total_tokens / resolved 数。Mean/Median = 每 case token 均值/中位数（含 0-token case）。
</div>

<h2>关键对比 McNemar 检验</h2>
<table>
<thead><tr><th>对比</th><th>b (A pass B fail)</th><th>c (A fail B pass)</th><th>chi2</th><th>p</th>
<th>显著性 (alpha=0.05)</th></tr></thead>
<tbody>{mc_key_rows}</tbody></table>

<h2>全配对 McNemar 检验（{N_ARMS*(N_ARMS-1)//2} 对）</h2>
<table>
<thead><tr><th>对比</th><th>b</th><th>c</th><th>chi2</th><th>p</th>
<th>显著性</th></tr></thead>
<tbody>{mc_all_rows}</tbody></table>

<h2>实验配置</h2>
<table>
<thead><tr><th>项目</th><th>值</th></tr></thead>
<tbody>
<tr><td>模型</td><td>{MODEL}</td></tr>
<tr><td>金标臂</td><td>arm8（cline-patched 3.0.76）</td></tr>
<tr><td>新增臂</td><td>arm9（Qiming, https://github.com/foamliu/Qiming）</td></tr>
<tr><td>固定清单</td><td>ablation_set_100.txt（N={DENOM}）</td></tr>
<tr><td>清单 sha256</td><td>{sha}</td></tr>
<tr><td>消融维度</td><td>arm0-7: harness x policy x compaction x thinking; arm8: cline-patched; arm9: Qiming</td></tr>
<tr><td>10 臂配置</td><td>arm0-7 = zhulong(2^3=8); arm8 = cline-patched; arm9 = Qiming</td></tr>
<tr><td>分母</td><td>{DENOM}（固定，10 臂同集）</td></tr>
<tr><td>Predict 并发</td><td>每臂 workers=8</td></tr>
<tr><td>Eval 并发</td><td>workers=8</td></tr>
<tr><td>Token 采集</td><td>prediction JSON usage 字段（input/output/total/calls）</td></tr>
<tr><td>Token 去重口径</td><td>每 (arm,case) 取最后一次运行；跨 run 不累加</td></tr>
<tr><td>Predict timeout</td><td>1800s</td></tr>
<tr><td>Policy 引擎修复</td><td>{policy_status_html}</td></tr>
<tr><td>Qiming 配置</td><td>maxTurns=400, bashTimeoutMs=600000, maxOutputTokens=32000, contextWindow=1M</td></tr>
</tbody></table>

</body></html>"""
    os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
    with open(OUT_HTML, "w") as f:
        f.write(html)


def main():
    sha = get_sha256()
    ablation_ids, ablation_list = load_ablation_set()
    ablation_set = set(ablation_list)
    rows = []
    arm_data = {}
    dedup_global = {"records_total": 0, "records_unique": 0, "dup_dropped": 0, "all_ok": True, "offenders": []}

    empty_scan = scan_empty_patches(RUN_TAG)

    for cfg in CONFIGS:
        resolved, failed, infra, n = load_eval(cfg, RUN_TAG)
        u = load_usage_dedup(cfg, RUN_TAG, ablation_set)

        hname = harness_name_for(cfg)
        pdir = pred_dir_for(cfg)
        pred_files = glob.glob(os.path.join(pdir, f"{hname}__*.json"))
        pred_iids = set()
        for f in pred_files:
            try:
                d = json.load(open(f))
                elem = d[0] if isinstance(d, list) and d else (d if isinstance(d, dict) else {})
                iid = elem.get("instance_id", "")
                if not iid:
                    iid = os.path.basename(f).replace(f"{hname}__", "").replace(".json", "")
                pred_iids.add(iid)
            except:
                pass
        absent = len(ablation_set - pred_iids)

        e = empty_scan.get(cfg["arm"], {"total_empty": 0, "ability_fail": 0, "infra": 0})

        pass_pct = len(resolved) / DENOM * 100 if DENOM > 0 else 0
        row = {
            "arm": cfg["arm"], "harness": cfg["harness"], "policy": cfg["policy"],
            "compaction": cfg["compaction"], "thinking": cfg["thinking"],
            "n": DENOM,
            "resolved": len(resolved), "failed": len(failed),
            "error_count": len(infra),
            "absent": absent,
            "empty_patch": e["total_empty"],
            "empty_infra": e["infra"],
            "empty_ability": e["ability_fail"],
            "eval_n": n,
            "pass_pct": round(pass_pct, 1),
            "has_patch": u["has_patch"], "has_usage": u["has_usage"],
            "input_tokens": u["input_tokens"],
            "output_tokens": u["output_tokens"],
            "total_tokens": u["total_tokens"], "n_api_calls": u["n_api_calls"],
            "tok_per_solve": u["total_tokens"] / len(resolved) if len(resolved) > 0 else 0,
            "mean_tokens": u["mean_tokens"],
            "median_tokens": u["median_tokens"],
            "usage_info": u,
        }
        rows.append(row)
        arm_data[cfg["arm"]] = {
            "resolved": resolved, "failed": failed, "infra": infra, "n": n,
            "usage": u, "cfg": cfg,
        }

        dedup_global["records_total"] += u["records_total"]
        dedup_global["records_unique"] += u["records_unique"]
        dedup_global["dup_dropped"] += u["dup_dropped"]
        if u["actual_dupes"]:
            dedup_global["all_ok"] = False
            for iid in u["actual_dupes"]:
                dedup_global["offenders"].append(f"arm{cfg['arm']}/{iid}")
        if u["records_unique"] != DENOM:
            dedup_global["all_ok"] = False
            dedup_global["offenders"].append(f"arm{cfg['arm']}: {u['records_unique']}!={DENOM}")

    key_pairs = []

    for i in range(8):
        a = arm_data[i]; b = arm_data[8]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                   b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{i} vs arm8 (gold)", "b": bb, "c": cc, "chi2": chi2, "p": p})

    for i in range(9):
        a = arm_data[i]; b = arm_data[9]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                   b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{i} vs arm9 (Qiming)", "b": bb, "c": cc, "chi2": chi2, "p": p})

    for a_i, b_i in [(0,4),(1,5),(2,6),(3,7)]:
        a = arm_data[a_i]; b = arm_data[b_i]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                   b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{a_i} vs arm{b_i} (policy)", "b": bb, "c": cc, "chi2": chi2, "p": p})

    for a_i, b_i in [(0,2),(1,3),(4,6),(5,7)]:
        a = arm_data[a_i]; b = arm_data[b_i]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                   b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{a_i} vs arm{b_i} (compaction)", "b": bb, "c": cc, "chi2": chi2, "p": p})

    for a_i, b_i in [(0,1),(2,3),(4,5),(6,7)]:
        a = arm_data[a_i]; b = arm_data[b_i]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                   b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{a_i} vs arm{b_i} (thinking)", "b": bb, "c": cc, "chi2": chi2, "p": p})

    mc_all = []
    for i in range(N_ARMS):
        for j in range(i+1, N_ARMS):
            a = arm_data[i]; b = arm_data[j]
            bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                       b["resolved"], b["failed"], b["infra"])
            mc_all.append({"label": f"arm{i} vs arm{j}", "b": bb, "c": cc, "chi2": chi2, "p": p})

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    policy_audit = scan_policy_audit(RUN_TAG)
    build_html(rows, arm_data, key_pairs, mc_all, sha, now, empty_scan, dedup_global, policy_audit)

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump({"rows": rows, "key_mcnemar": key_pairs, "all_mcnemar": mc_all,
                   "model": MODEL, "denom": DENOM, "sha256": sha,
                   "run_tag": RUN_TAG, "n_arms": N_ARMS, "generated": now,
                   "dedup_global": dedup_global,
                   "policy_audit": {str(k): v for k, v in policy_audit.items()},
                   "empty_scan": {str(k): v for k, v in empty_scan.items()}},
                  f, indent=2, ensure_ascii=False)

    print(f"[OK] HTML -> {OUT_HTML} ({os.path.getsize(OUT_HTML)} bytes)")
    print(f"[OK] JSON -> {OUT_JSON} ({os.path.getsize(OUT_JSON)} bytes)")
    print(f"\n=== Dedup Self-Check ===")
    print(f"records_total={dedup_global['records_total']}  records_unique={dedup_global['records_unique']}  dup_dropped={dedup_global['dup_dropped']}")
    print(f"all_ok={dedup_global['all_ok']}  offenders={dedup_global['offenders'][:5]}")
    print(f"\n=== Empty Patch Scan ===")
    total_empty = sum(e["total_empty"] for e in empty_scan.values())
    total_ability = sum(e["ability_fail"] for e in empty_scan.values())
    total_infra = sum(e["infra"] for e in empty_scan.values())
    print(f"Total empty: {total_empty} (ability_fail={total_ability}, infra={total_infra})")
    print(f"\n=== Summary (sorted by Pass@1 desc) ===")
    for r in sorted(rows, key=lambda x: x["pass_pct"], reverse=True):
        cfg = f"{r['harness']}/{r['policy']}/{r['compaction']}/{r['thinking']}"
        print(f"  arm{r['arm']} {r['pass_pct']:5.1f}%  {r['resolved']}/{DENOM}  "
              f"ERROR={r['error_count']}  ABSENT={r['absent']}  "
              f"empty={r['empty_patch']}(infra={r['empty_infra']})  "
              f"tok={fmt_tok(r['total_tokens']):>8s}  calls={r['n_api_calls']:>6,}  "
              f"cov={r['has_usage']}/{DENOM}  | {cfg}")


if __name__ == "__main__":
    main()
