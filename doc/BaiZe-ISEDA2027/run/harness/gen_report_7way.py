#!/usr/bin/env python3
"""Generate 7-way ablation report (arm0-5 + arm6 = Qiming 英文).

2026-12-27 用户令：语言普适性 ablation —— 把已完成的 5/6 路（TB/deepseek/kimi/glm/flash）
合成 1 份 7-way 报告，格式对齐 gen_report_6way_doubao_pro_500.py（参考报告
report_harness_6way_deepseek_v4_pro_500_1213_deepseek6x500_zh.html）。

7 臂 = arm0-3 zhulong(policy×thinking 2×2) + arm4 cline-patched + arm5 qiming 中文基线
      + arm6 qiming 英文（--lang en，唯一自变量增量 = system prompt 语言）。

环境变量（相对 6way 新增 HARNESS_ARM6_RUN_TAG）：
  HARNESS_REPORT_MODEL   模型名
  HARNESS_RUN_TAG        arm0-5 的 run_tag（6way 同批）
  HARNESS_ARM6_RUN_TAG   arm6 的 run_tag（如 1222_deepseek6x500_arm6_en）
  HARNESS_REPORT_SLUG    报告 slug（如 deepseek_v4_pro）

输出：
  run/reports/report_harness_7way_<slug>_500_<run_tag>_zh.html
  run/harness/reports/ablation_7way_<slug>_500_<run_tag>_summary.json
"""
import json, glob, os, datetime, hashlib, statistics, subprocess
from math import comb, erfc, sqrt
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
SVF  = os.path.join(BASE, "swebench_verified_full")
EVAL_DIR  = os.path.join(SVF, "reports")
MODEL = os.environ.get("HARNESS_REPORT_MODEL", "deepseek-v4-pro-cloud")
DENOM = 500
RUN_TAG = os.environ.get("HARNESS_RUN_TAG", "1213_deepseek6x500")
ARM6_RUN_TAG = os.environ.get("HARNESS_ARM6_RUN_TAG", "1222_deepseek6x500_arm6_en")
REPORT_SLUG = os.environ.get("HARNESS_REPORT_SLUG", "deepseek_v4_pro")
N_ARMS = 9

OUT_HTML  = os.path.join(BASE, "..", "reports",
                         f"report_harness_7way_{REPORT_SLUG}_500_{RUN_TAG}_zh.html")
OUT_JSON  = os.path.join(BASE, "reports", f"ablation_7way_{REPORT_SLUG}_500_{RUN_TAG}_summary.json")

CONFIGS = [
    {"arm": 0, "harness": "zhulong", "policy": "none", "thinking": "low"},
    {"arm": 1, "harness": "zhulong", "policy": "none", "thinking": "medium"},
    {"arm": 2, "harness": "zhulong", "policy": "policy", "thinking": "low"},
    {"arm": 3, "harness": "zhulong", "policy": "policy", "thinking": "medium"},
    {"arm": 4, "harness": "cline-patched", "policy": "none", "thinking": "medium"},
    {"arm": 5, "harness": "qiming", "policy": "none", "thinking": "none", "lang": "zh"},
    {"arm": 6, "harness": "qiming", "policy": "none", "thinking": "none", "lang": "en"},
    {"arm": 7, "harness": "opencode", "policy": "none", "thinking": "default"},
    {"arm": 8, "harness": "pi", "policy": "none", "thinking": "default"},
]

IDS_FILE = os.path.join(SVF, "verified_500_ids.txt")


def get_sha256():
    if not os.path.exists(IDS_FILE):
        return "N/A"
    h = hashlib.sha256()
    with open(IDS_FILE, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


TRACES_ROOT = os.environ.get(
    "HARNESS_TRACES_ROOT", "/nas_inference/app.e0031982/harness_traces")
ARCHIVE_SCRIPT = os.path.join(BASE, "archive_traces_by_runtag.py")


def load_archive_info(run_tag):
    manifest_path = os.path.join(TRACES_ROOT, "archive", f"trace_archive_{run_tag}.json")
    try:
        if os.path.exists(manifest_path):
            with open(manifest_path) as f:
                return json.load(f)
        proc = subprocess.run(
            ["python3", ARCHIVE_SCRIPT, "--run-tag", run_tag],
            capture_output=True, text=True, timeout=1800)
        if os.path.exists(manifest_path):
            with open(manifest_path) as f:
                return json.load(f)
        return {"run_tag": run_tag, "error": "archive script failed",
                "stderr": proc.stderr[-2000:]}
    except Exception as e:
        return {"run_tag": run_tag, "error": str(e)}


def fmt_bytes(n):
    if n is None:
        return "-"
    n = int(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
        n /= 1024
    return f"{n} B"


def render_archive_html(archive_info, arm6_tag):
    if not archive_info or archive_info.get("error"):
        err = (archive_info or {}).get("error", "no archive info")
        body = f"<div class='note'><p><strong>【归档信息】打包 trace 不可用</strong>：{err}。</p></div>"
        return body
    rows_html = ""
    for c in archive_info.get("coverage", []):
        rows_html += (f"<tr><td>{c['arm']}</td><td><code>{c['harness_dir']}</code></td>"
                      f"<td>{c['cases']}</td><td>{fmt_bytes(c['bytes'])}</td></tr>\n")
    archive_file = archive_info.get("archive_file")
    if archive_file:
        archive_line = (f"<p><strong>打包 trace</strong>：<code>{archive_file}</code> "
                        f"（{fmt_bytes(archive_info.get('archive_bytes'))}，SHA256 <code>{archive_info.get('archive_sha256')}</code>）</p>")
    else:
        archive_line = "<p><strong>打包 trace</strong>：未生成 tarball（仅清单）。</p>"
    return f"""
<div class="note">
{archive_line}
<p><strong>覆盖范围</strong>：run_tag=<code>{archive_info.get('run_tag')}</code>（arm0-5），
arm={len(archive_info.get('coverage', []))}，case 总数={archive_info.get('total_cases')}，
trace 总大小={fmt_bytes(archive_info.get('total_bytes'))}。</p>
<table class="table" style="width:100%;font-size:12px;">
<tr><th>arm</th><th>trace 目录</th><th>case 数</th><th>大小</th></tr>
{rows_html}
</table>
<p>arm6（qiming 英文）trace 单独隔离：<code>qiming_arm6_sessions_{arm6_tag}</code>（NFS，按 run_tag 隔离）。</p>
</div>"""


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
    if cfg.get("pred_dir"):
        return os.path.join(SVF, cfg["pred_dir"])
    if cfg["arm"] == 6:
        return os.path.join(SVF, f"predictions_ablate_arm6_{ARM6_RUN_TAG}")
    if cfg["arm"] == 7:
        return os.path.join(SVF, f"predictions_ablate_arm7_{RUN_TAG}_opencode")
    if cfg["arm"] == 8:
        return os.path.join(SVF, f"predictions_ablate_arm8_{RUN_TAG}_pi")
    if cfg["harness"] == "qiming":
        return os.path.join(SVF, f"predictions_ablate_arm{cfg['arm']}_{RUN_TAG}")
    return os.path.join(SVF, f"predictions_ablate_{cfg['arm']}_{RUN_TAG}")


def load_eval(cfg):
    arm = cfg["arm"]
    if arm == 6:
        f = os.path.join(EVAL_DIR, f"eval_ablate_arm6_{ARM6_RUN_TAG}.json")
    elif arm == 7:
        f = os.path.join(EVAL_DIR, f"eval_ablate_arm7_{RUN_TAG}_opencode.json")
    elif arm == 8:
        f = os.path.join(EVAL_DIR, f"eval_ablate_arm8_{RUN_TAG}_pi.json")
    else:
        hname = harness_name_for(cfg)
        f = os.path.join(EVAL_DIR, f"eval_ablate_{arm}_{RUN_TAG}_{hname}.json")
    if not os.path.exists(f):
        return set(), set(), set(), 0
    d = json.load(open(f))
    return (set(d.get("resolved", [])), set(d.get("failed", [])),
            set(x.split("(")[0] for x in d.get("infra_or_quota", [])), d.get("n", 0))


def load_usage_dedup(cfg, ablation_ids):
    hname = harness_name_for(cfg)
    pdir = pred_dir_for(cfg)
    # arm7/8: load from merged predict file (no individual per-instance files)
    if cfg["arm"] in (7, 8):
        merged_f = os.path.join(EVAL_DIR, f"predict_ablate_arm{cfg['arm']}_{RUN_TAG}_{hname}.json")
        if os.path.exists(merged_f):
            try:
                preds = json.load(open(merged_f))
                case_records = {}
                for r in preds:
                    iid = r.get("instance_id", "")
                    if not iid or iid not in ablation_ids:
                        continue
                    inp = r.get("input_tokens", 0) or 0
                    out = r.get("output_tokens", 0) or 0
                    tt = inp + out
                    cl = 0  # n_api_calls not in merged format
                    patch_nonempty = r.get("model_patch_len", 0) > 0
                    case_records[iid] = {"instance_id": iid,
                        "input_tokens": inp, "output_tokens": out,
                        "total_tokens": tt, "n_api_calls": cl,
                        "has_patch": patch_nonempty, "mtime": 0}
                tot_in = sum(r["input_tokens"] for r in case_records.values())
                tot_out = sum(r["output_tokens"] for r in case_records.values())
                tot_tot = sum(r["total_tokens"] for r in case_records.values())
                has_usage = sum(1 for r in case_records.values() if r["total_tokens"] > 0)
                has_patch = sum(1 for r in case_records.values() if r["has_patch"])
                case_tokens = [r["total_tokens"] for r in case_records.values()]
                return {
                    "records_total": len(preds), "records_unique": len(case_records),
                    "dup_dropped": 0, "actual_dupes": {},
                    "has_usage": has_usage, "has_patch": has_patch,
                    "input_tokens": tot_in, "output_tokens": tot_out,
                    "total_tokens": tot_tot, "n_api_calls": 0,
                    "mean_tokens": statistics.mean(case_tokens) if case_tokens else 0,
                    "median_tokens": statistics.median(case_tokens) if case_tokens else 0,
                    "per_case": [case_records[iid] for iid in sorted(case_records.keys())],
                    "n_in_ablation": len(case_records), "n_outside_ablation": 0,
                }
            except Exception:
                pass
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
            rec = {"instance_id": iid, "input_tokens": inp, "output_tokens": out,
                   "total_tokens": tt, "n_api_calls": cl, "has_patch": patch_nonempty,
                   "mtime": mtime, "file": os.path.basename(f)}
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
        except Exception:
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
        "records_total": records_total, "records_unique": records_unique,
        "dup_dropped": dup_dropped, "actual_dupes": actual_dupes,
        "has_usage": has_usage, "has_patch": has_patch,
        "input_tokens": tot_in, "output_tokens": tot_out, "total_tokens": tot_tot,
        "n_api_calls": tot_calls, "mean_tokens": mean_tok, "median_tokens": median_tok,
        "per_case": [filtered[iid] for iid in sorted(filtered.keys())],
        "n_in_ablation": len(all_unique & ablation_ids),
        "n_outside_ablation": len(all_unique - ablation_ids),
    }


def scan_policy_audit(run_tag):
    import re
    results = {}
    for arm in range(N_ARMS):
        results[arm] = {"files": 0, "plugin_ready": 0, "deny": 0, "allow": 0,
                        "deny_rc": 0, "allow_rc": 0, "status": "NO_AUDIT"}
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
        results[arm]["deny_rc"] += sum(1 for ln in text.splitlines() if '"toolName":"run_commands"' in ln and '"decision":"deny"' in ln)
        results[arm]["allow_rc"] += sum(1 for ln in text.splitlines() if '"toolName":"run_commands"' in ln and '"decision":"allow"' in ln)
    for f in glob.glob("/tmp/cline_policy_*/policy_audit.ndjson"):
        try:
            text = open(f, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        if run_tag not in text:
            continue
        results[4]["files"] += 1
        if '"plugin.ready"' in text:
            results[4]["plugin_ready"] += 1
        results[4]["deny"] += text.count('"decision":"deny"')
        results[4]["allow"] += text.count('"decision":"allow"')
    for arm in range(N_ARMS):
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
        empty, empty_ability, empty_infra = [], [], []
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
            except Exception:
                pass
        results[arm] = {"total_empty": len(empty), "ability_fail": len(empty_ability),
                        "infra": len(empty_infra), "cases": empty}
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


def build_html(rows, arm_data, mc_key, mc_all, sha, now, empty_scan, policy_audit, archive_info):
    policy_status_html = " ".join(
        f"arm{a}=<b>{policy_audit[a]['status']}</b>;" for a in sorted(policy_audit)
    )
    archive_html = render_archive_html(archive_info, ARM6_RUN_TAG)
    main_rows = ""
    for r in sorted(rows, key=lambda x: x["pass_pct"], reverse=True):
        cfg_str = f"{r['harness']}/{r['policy']}/{r['thinking']}"
        if r["arm"] == 5:
            cfg_str += "（中文）"
        elif r["arm"] == 6:
            cfg_str += "（英文）"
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

    qiming_row = next((r for r in rows if r["arm"] == 5), None)
    arm6_row = next((r for r in rows if r["arm"] == 6), None)
    zhulong_best_row = next((r for r in rows if r["arm"] == 3), None)
    zhulong_rows = [r for r in rows if r["harness"] == "zhulong"]

    def grp_agg(key_fn):
        g = {}
        for r in zhulong_rows:
            g.setdefault(key_fn(r), []).append(r)
        return {k: {"pass": sum(r["pass_pct"] for r in rs) / len(rs),
                    "tok": sum(r["total_tokens"] for r in rs) / len(rs)}
                for k, rs in g.items()}

    pol_g = grp_agg(lambda r: r["policy"])
    think_g = grp_agg(lambda r: r["thinking"])

    # arm6 vs arm5 语言对比
    lang_html = ""
    if qiming_row and arm6_row:
        a5 = arm_data[5]; a6 = arm_data[6]
        b = len(a5["failed"] & a6["resolved"])
        c = len(a5["resolved"] & a6["failed"])
        zh_fail_total = len(a5["failed"])
        rescue = (b / zh_fail_total * 100.0) if zh_fail_total else 0.0
        bb, cc, chi2, p = mcnemar(a5["resolved"], a5["failed"], a5["infra"],
                                  a6["resolved"], a6["failed"], a6["infra"])
        sig = "显著" if p < 0.05 else "不显著"
        lang_html = (
            f"<p><strong>5. 语言（arm6 英文 vs arm5 中文）</strong>：英文评分比中文 "
            f"{arm6_row['pass_pct']-qiming_row['pass_pct']:+.1f}pp（{qiming_row['pass_pct']:.1f}%→{arm6_row['pass_pct']:.1f}%），"
            f"救回率 {rescue:.1f}%（{b}/{zh_fail_total}，中文 fail→英文 pass），退化 {c}，"
            f"McNemar 配对 b={b}/c={c} p={p} ⇒ {sig}。</p>"
        )

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>9-way 消融实验报告（500 cases · {MODEL} · arm0-5 + arm6=Qiming 英文 + arm7=opencode + arm8=Pi）</title>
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
<h1>9-way 消融实验报告（500 cases · {MODEL} · arm0-5 + arm6=Qiming 英文 + arm7=opencode + arm8=Pi）</h1>

<div class="meta">
生成时间：{now} ｜ 模型：{MODEL} ｜ Run Tag：{RUN_TAG}（arm0-5） / {ARM6_RUN_TAG}（arm6） ｜ 固定 ablation set N={DENOM} ｜ 清单 sha256：{sha[:16]}...<br>
arm0-3 = zhulong（policy x thinking 2×2=4）；arm4 = cline-patched 基线；arm5 = Qiming 中文基线；<b>arm6 = Qiming 英文</b>。
唯一自变量 = harness / policy / thinking；arm6 相对 arm5 的唯一自变量增量 = system prompt 语言（en 逐字等价翻译，commit 08a3ec3）。
</div>

<div class="selfcheck"><strong>Policy 配置动态校验（防再犯机制①）</strong>：{policy_status_html}</div>

<h2>核心结论</h2>
<div class="obs" style="background:#e6f7ff;border-left-color:#1890ff">
<p><strong>1. Policy 引擎</strong>：有 policy 评分比无 policy 高 {pol_g['policy']['pass']-pol_g['none']['pass']:+.1f}pp，token 用量省 {100*(pol_g['none']['tok']-pol_g['policy']['tok'])/pol_g['none']['tok']:.1f}%。</p>
<p><strong>2. Thinking</strong>：medium 评分比 low 高 {think_g['medium']['pass']-think_g['low']['pass']:+.1f}pp，token 增 {100*(think_g['medium']['tok']-think_g['low']['tok'])/think_g['low']['tok']:.1f}%。</p>
<p><strong>3. cline-patched 基线（arm4）</strong>：评分比 zhulong 最强臂 arm3 高 {next((r for r in rows if r['arm']==4))['pass_pct']-zhulong_best_row['pass_pct']:+.1f}pp，token 用量省 {100*(zhulong_best_row['total_tokens']-next((r for r in rows if r['arm']==4))['total_tokens'])/zhulong_best_row['total_tokens']:.1f}%。</p>
<p><strong>4. Qiming 基线（arm5，中文）</strong>：评分比 arm3 高 {qiming_row['pass_pct']-zhulong_best_row['pass_pct']:+.1f}pp，token 用量省 {100*(zhulong_best_row['total_tokens']-qiming_row['total_tokens'])/zhulong_best_row['total_tokens']:.1f}%。</p>
{lang_html}
</div>

<h2>主表：9 臂 Pass@1 + Token 成本（{RUN_TAG} + {ARM6_RUN_TAG}，{DENOM} cases，去重后）</h2>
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
tok/解题 = total_tokens / resolved 数。Mean/Median = 每 case token 均值/中位数（含 0-token case）。arm6 的 ERROR/ABSENT/空patch/token 与 arm0-5 同口径（eval_ablate_arm6_* 的 infra_or_quota 计入 ERROR 列）。
</div>

<h2>归档信息</h2>
{archive_html}
<div class="note"><p>本次 7×500 评测的 agent 交互轨迹 / session / audit log 一律落 NFS 持久盘（用户令 2026-12-11）：<br>
• <strong>cline/zhulong session data</strong>：<code>/nas_inference/app.e0031982/harness_traces/cline_data_ablate_&lt;id&gt;_{RUN_TAG}/</code><br>
• <strong>qiming（arm5 中文）session</strong>：<code>/nas_inference/app.e0031982/harness_traces/qiming_arm5_sessions_{RUN_TAG}/</code><br>
• <strong>qiming（arm6 英文）session</strong>：<code>/nas_inference/app.e0031982/harness_traces/qiming_arm6_sessions_{ARM6_RUN_TAG}/</code><br>
• <strong>policy audit</strong>：<code>/tmp/zhulong_policy_*/policy_audit.ndjson</code>（arm2/3）、<code>/tmp/cline_policy_*/policy_audit.ndjson</code>（arm4 应为空）<br>
• <strong>git workdir</strong>（可 re-clone，非留档）：<code>/dev/shm/harness_verified_full_ablate_&lt;id&gt;_{RUN_TAG}/workdirs/</code><br>
如需评测轨迹或 audit log 进行深入分析，请联系 Paul Liu。</p></div>

</body></html>"""
    os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
    with open(OUT_HTML, "w") as f:
        f.write(html)


def arm5_pct_note(row):
    return f"{row['pass_pct']:.1f}%"


def main():
    sha = get_sha256()
    ablation_ids, ablation_list = load_ablation_set()
    ablation_set = set(ablation_list)
    rows = []
    arm_data = {}
    dedup_global = {"records_total": 0, "records_unique": 0, "dup_dropped": 0, "all_ok": True, "offenders": []}
    empty_scan = scan_empty_patches(RUN_TAG)

    for cfg in CONFIGS:
        resolved, failed, infra, n = load_eval(cfg)
        u = load_usage_dedup(cfg, ablation_set)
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
            except Exception:
                pass
        absent = len(ablation_set - pred_iids)
        e = empty_scan.get(cfg["arm"], {"total_empty": 0, "ability_fail": 0, "infra": 0})
        pass_pct = len(resolved) / DENOM * 100 if DENOM > 0 else 0
        row = {
            "arm": cfg["arm"], "harness": cfg["harness"], "policy": cfg["policy"],
            "thinking": cfg["thinking"], "lang": cfg.get("lang", ""),
            "n": DENOM, "resolved": len(resolved), "failed": len(failed),
            "error_count": len(infra), "absent": absent,
            "empty_patch": e["total_empty"], "empty_infra": e["infra"],
            "empty_ability": e["ability_fail"], "eval_n": n,
            "pass_pct": round(pass_pct, 1),
            "has_patch": u["has_patch"], "has_usage": u["has_usage"],
            "input_tokens": u["input_tokens"], "output_tokens": u["output_tokens"],
            "total_tokens": u["total_tokens"], "n_api_calls": u["n_api_calls"],
            "tok_per_solve": u["total_tokens"] / len(resolved) if len(resolved) > 0 else 0,
            "mean_tokens": u["mean_tokens"], "median_tokens": u["median_tokens"],
            "usage_info": u,
        }
        rows.append(row)
        arm_data[cfg["arm"]] = {"resolved": resolved, "failed": failed, "infra": infra, "n": n, "usage": u, "cfg": cfg}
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
    for a_i, b_i in [(0, 2), (1, 3)]:
        a = arm_data[a_i]; b = arm_data[b_i]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"], b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{a_i} vs arm{b_i} (policy)", "b": bb, "c": cc, "chi2": chi2, "p": p})
    for a_i, b_i in [(0, 1), (2, 3)]:
        a = arm_data[a_i]; b = arm_data[b_i]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"], b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{a_i} vs arm{b_i} (thinking)", "b": bb, "c": cc, "chi2": chi2, "p": p})
    for i in range(4):
        a = arm_data[i]; b = arm_data[4]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"], b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{i} vs arm4 (cline)", "b": bb, "c": cc, "chi2": chi2, "p": p})
    for i in range(6):
        a = arm_data[i]; b = arm_data[5]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"], b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{i} vs arm5 (Qiming 中文)", "b": bb, "c": cc, "chi2": chi2, "p": p})
    # arm6 vs 各臂
    for i in range(6):
        a = arm_data[i]; b = arm_data[6]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"], b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{i} vs arm6 (Qiming 英文)", "b": bb, "c": cc, "chi2": chi2, "p": p})

    mc_all = []
    for i in range(N_ARMS):
        for j in range(i+1, N_ARMS):
            a = arm_data[i]; b = arm_data[j]
            bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"], b["resolved"], b["failed"], b["infra"])
            mc_all.append({"label": f"arm{i} vs arm{j}", "b": bb, "c": cc, "chi2": chi2, "p": p})

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    policy_audit = scan_policy_audit(RUN_TAG)
    archive_info = load_archive_info(RUN_TAG)
    build_html(rows, arm_data, key_pairs, mc_all, sha, now, empty_scan, policy_audit, archive_info)

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump({"rows": rows, "key_mcnemar": key_pairs, "all_mcnemar": mc_all,
                   "model": MODEL, "denom": DENOM, "sha256": sha,
                   "run_tag": RUN_TAG, "arm6_run_tag": ARM6_RUN_TAG,
                   "n_arms": N_ARMS, "generated": now,
                   "dedup_global": dedup_global,
                   "policy_audit": {str(k): v for k, v in policy_audit.items()},
                   "empty_scan": {str(k): v for k, v in empty_scan.items()}},
                  f, indent=2, ensure_ascii=False)

    print(f"[OK] HTML -> {OUT_HTML} ({os.path.getsize(OUT_HTML)} bytes)")
    print(f"[OK] JSON -> {OUT_JSON} ({os.path.getsize(OUT_JSON)} bytes)")
    print(f"\n=== Summary (sorted by Pass@1 desc) ===")
    for r in sorted(rows, key=lambda x: x["pass_pct"], reverse=True):
        cfg = f"{r['harness']}/{r['policy']}/{r['thinking']}/{r.get('lang','')}"
        print(f"  arm{r['arm']} {r['pass_pct']:5.1f}%  {r['resolved']}/{DENOM}  "
              f"ERROR={r['error_count']}  ABSENT={r['absent']}  "
              f"empty={r['empty_patch']}(infra={r['empty_infra']})  "
              f"tok={fmt_tok(r['total_tokens']):>8s}  | {cfg}")


if __name__ == "__main__":
    main()
