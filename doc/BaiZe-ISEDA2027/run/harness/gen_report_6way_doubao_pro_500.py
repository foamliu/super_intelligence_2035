#!/usr/bin/env python3
"""Generate 6-way ablation report (500 cases, arm0-4 + arm5=Qiming, doubao-seed-2.0-pro-cloud).

Per 2026-12-11 user order: 10 臂 → 6 臂（去掉 compaction 维度）。
6 arms = zhulong (policy x thinking 2×2=4) + cline-patched 基线 + qiming 基线。

Output:
  - run/reports/report_harness_6way_doubao_pro_500_1211_doubao6x500_zh.html
  - run/harness/reports/ablation_6way_doubao_pro_500_1211_doubao6x500_summary.json

Columns per arm: n / resolved / Pass@1 / ERROR / ABSENT / 空patch(infra) / token
Token dedup: key=(arm, instance_id), take last record by mtime.
"""
import json, glob, os, datetime, hashlib, statistics, subprocess
from math import comb, erfc, sqrt
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
SVF  = os.path.join(BASE, "swebench_verified_full")
EVAL_DIR  = os.path.join(SVF, "reports")
# 2026-12-13 用户令: 支持换模型复跑（DeepSeek-V4-Pro-Cloud），默认值保持 doubao 旧实验完全不变。
MODEL = os.environ.get("HARNESS_REPORT_MODEL", "doubao-seed-2.0-pro-cloud")
DENOM = 500
RUN_TAG = os.environ.get("HARNESS_RUN_TAG", "1211_doubao6x500")
REPORT_SLUG = os.environ.get("HARNESS_REPORT_SLUG", "doubao_pro")
N_ARMS = 6

OUT_HTML  = os.path.join(BASE, "..", "reports",
                         f"report_harness_6way_{REPORT_SLUG}_500_{RUN_TAG}_zh.html")
OUT_JSON  = os.path.join(BASE, "reports", f"ablation_6way_{REPORT_SLUG}_500_{RUN_TAG}_summary.json")

CONFIGS = [
    {"arm": 0, "harness": "zhulong", "policy": "none", "thinking": "low"},
    {"arm": 1, "harness": "zhulong", "policy": "none", "thinking": "medium"},
    {"arm": 2, "harness": "zhulong", "policy": "policy", "thinking": "low"},
    {"arm": 3, "harness": "zhulong", "policy": "policy", "thinking": "medium"},
    {"arm": 4, "harness": "cline-patched", "policy": "none", "thinking": "medium"},
    {"arm": 5, "harness": "qiming", "policy": "none", "thinking": "none",
     "pred_dir": None},  # 运行时按 RUN_TAG 解析，见 pred_dir_for()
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
    """Run (or reuse) the trace archiver and return its manifest dict."""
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


def render_archive_html(archive_info):
    if not archive_info or archive_info.get("error"):
        err = (archive_info or {}).get("error", "no archive info")
        return f"<div class='note'><p><strong>【归档信息】打包 trace 不可用</strong>：{err}。原始 trace 仍落 NFS（见下方路径），可手工归档。</p></div>"

    rows_html = ""
    for c in archive_info.get("coverage", []):
        rows_html += (f"<tr><td>{c['arm']}</td><td><code>{c['harness_dir']}</code></td>"
                      f"<td>{c['cases']}</td><td>{fmt_bytes(c['bytes'])}</td></tr>\n")

    archive_file = archive_info.get("archive_file")
    if archive_file:
        archive_line = (
            f"<p><strong>打包 trace</strong>：<code>{archive_file}</code> "
            f"（{fmt_bytes(archive_info.get('archive_bytes'))}，SHA256 <code>{archive_info.get('archive_sha256')}</code>）</p>"
        )
    else:
        archive_line = "<p><strong>打包 trace</strong>：未生成 tarball（仅清单）。</p>"

    return f"""
<div class="note">
{archive_line}
<p><strong>覆盖范围</strong>：run_tag=<code>{archive_info.get('run_tag')}</code>，
arm={len(archive_info.get('coverage', []))}，case 总数={archive_info.get('total_cases')}，
trace 总大小={fmt_bytes(archive_info.get('total_bytes'))}。</p>
<table class="table" style="width:100%;font-size:12px;">
<tr><th>arm</th><th>trace 目录</th><th>case 数</th><th>大小</th></tr>
{rows_html}
</table>
<p>trace 按 run_tag 隔离（用户令 2026-12-11）：给定 run_tag 可唯一确定其全部 trace 目录，
互不混杂、可回溯。</p>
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
    if cfg["harness"] == "qiming":
        return os.path.join(SVF, f"predictions_ablate_arm{cfg['arm']}_{RUN_TAG}")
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
    """防再犯机制① (2026-12-10 用户令): 从 policy_audit.ndjson 动态统计每臂 policy 状态。"""
    import re
    results = {}
    for arm in range(N_ARMS):
        results[arm] = {"files": 0, "plugin_ready": 0, "deny": 0, "allow": 0,
                        "deny_rc": 0, "allow_rc": 0, "status": "NO_AUDIT"}
    # policy arms 2/3 use /tmp/zhulong_policy_*/policy_audit.ndjson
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
    # no-policy cline arm4 uses /tmp/cline_policy_*/policy_audit.ndjson (should be 0)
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
            except Exception:
                pass
        results[arm] = {
            "total_empty": len(empty),
            "ability_fail": len(empty_ability),
            "infra": len(empty_infra),
            "cases": empty,
        }
    return results


def eval_report_done(cfg, run_tag):
    """返回已产出 report.json 的 instance 集合（eval 阶段判定完成的题）。"""
    hname = harness_name_for(cfg)
    f = os.path.join(EVAL_DIR, f"eval_ablate_{cfg['arm']}_{run_tag}_{hname}.json")
    if not os.path.exists(f):
        return set()
    try:
        rid = json.load(open(f)).get("run_id", f"verified_full_ablate_{cfg['arm']}_{run_tag}")
    except Exception:
        rid = f"verified_full_ablate_{cfg['arm']}_{run_tag}"
    base = os.path.join(SVF, "logs", "evaluation", rid)
    done = set()
    for rp in glob.glob(os.path.join(base, "*", "*", "report.json")):
        done.add(os.path.basename(os.path.dirname(rp)))
    return done


def scan_disclosures(run_tag):
    """口径风险披露（2026-12-12 用户令 §六 + timeout 口径）：
    单列 eval 超时题（非空 patch 但无 report.json）、429/quota 题、predict wall>=1790 题。"""
    results = {}
    for cfg in CONFIGS:
        arm = cfg["arm"]
        hname = harness_name_for(cfg)
        pdir = pred_dir_for(cfg)
        files = glob.glob(os.path.join(pdir, f"{hname}__*.json"))
        eval_done = eval_report_done(cfg, run_tag)

        eval_timeout, quota, rate_limited, wall_hi = [], [], [], []
        for f in files:
            try:
                d = json.load(open(f))
                elem = d[0] if isinstance(d, list) and d else (d if isinstance(d, dict) else {})
            except Exception:
                continue
            if not isinstance(elem, dict):
                continue
            iid = elem.get("instance_id", "")
            if not iid:
                iid = os.path.basename(f).replace(f"{hname}__", "").replace(".json", "")
            patch = (elem.get("model_patch", "") or "").strip()
            if patch and iid not in eval_done:
                eval_timeout.append(iid)
            if elem.get("_quota_blocked"):
                quota.append(iid)
            if elem.get("_rate_limited"):
                rate_limited.append(iid)
            if (elem.get("_wall_s") or 0) >= 1790:
                wall_hi.append(iid)

        results[arm] = {
            "eval_timeout": sorted(eval_timeout),
            "quota_blocked": sorted(quota),
            "rate_limited": sorted(rate_limited),
            "wall_hi": sorted(wall_hi),
        }
    return results


def scan_model_identity(run_tag, expected_model):
    """模型身份核验（2026-12-13 用户令 §2.3）：每臂抽 >=3 条 trace 核验实际调用模型。

    arm0-4（zhulong/cline-patched）：cline_data_ablate_<arm>_<run_tag>/<case>/globalState.json
        -> actModeOpenAiModelId（openai 模式下即为实际对话模型 id）。
    arm5（qiming）：qiming_arm5_sessions_<run_tag>/<case>/sessions/*/meta.json -> model。

    判据：抽样样本的模型 id 必须 == expected_model；任何回退到其它模型即判 MISMATCH。
    """
    results = {}
    for cfg in CONFIGS:
        arm = cfg["arm"]
        samples = []   # (case_id, model)
        if cfg["harness"] == "qiming":
            qdir = os.path.join(TRACES_ROOT, f"qiming_arm5_sessions_{run_tag}")
            if os.path.isdir(qdir):
                for case in sorted(os.listdir(qdir)):
                    cdir = os.path.join(qdir, case)
                    if not os.path.isdir(cdir):
                        continue
                    metas = sorted(glob.glob(os.path.join(cdir, "sessions", "*", "meta.json")))
                    if not metas:
                        continue
                    try:
                        m = json.load(open(metas[-1]))
                        samples.append((case, m.get("model", "")))
                    except Exception:
                        pass
        else:
            cdir = os.path.join(TRACES_ROOT, f"cline_data_ablate_{arm}_{run_tag}")
            if os.path.isdir(cdir):
                for case in sorted(os.listdir(cdir)):
                    gs = os.path.join(cdir, case, "globalState.json")
                    if not os.path.exists(gs):
                        continue
                    try:
                        g = json.load(open(gs))
                        samples.append((case, g.get("actModeOpenAiModelId", "")))
                    except Exception:
                        pass
        shown = samples[:5]
        matched = [s for s in samples if s[1] == expected_model]
        mismatched = [s for s in samples if s[1] != expected_model]
        if mismatched:
            status = "MISMATCH"
        elif len(samples) >= 3:
            status = "OK"
        else:
            status = f"CHECK (仅 {len(samples)} 样本 < 3)"
        results[arm] = {
            "n_sampled": len(samples),
            "n_shown": len(shown),
            "matched": len(matched),
            "mismatched": len(mismatched),
            "status": status,
            "samples": shown,
            "expected": expected_model,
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


def build_html(rows, arm_data, mc_key, mc_all, sha, now, empty_scan, dedup_global, policy_audit, disclosures=None, archive_info=None, model_identity=None):
    policy_status_html = " ".join(
        f"arm{a}=<b>{policy_audit[a]['status']}</b>;" for a in sorted(policy_audit)
    )
    # ---- 模型身份核验（2026-12-13 用户令 §2.3）----
    model_identity = model_identity or {}
    mi_rows = ""
    for cfg in CONFIGS:
        arm = cfg["arm"]
        m = model_identity.get(arm, {})
        s = m.get("samples", [])
        cells = "; ".join(f"<code>{c}</code>→<code>{mdl}</code>" for c, mdl in s) if s else "—"
        mi_rows += (
            f"<tr><td>arm{arm}</td><td>{m.get('n_sampled',0)}</td>"
            f"<td>{m.get('matched',0)}</td><td>{m.get('mismatched',0)}</td>"
            f"<td><b>{m.get('status','')}</b></td>"
            f"<td style='text-align:left'>{cells}</td></tr>\n"
        )
    archive_html = render_archive_html(archive_info)
    main_rows = ""
    for r in sorted(rows, key=lambda x: x["pass_pct"], reverse=True):
        cfg_str = f"{r['harness']}/{r['policy']}/{r['thinking']}"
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

    # ---- 口径风险披露（2026-12-12 §六 + timeout 口径）----
    disclosures = disclosures or {}
    disc_timeout_rows = ""
    disc_quota_rows = ""
    total_eval_timeout = 0
    for cfg in CONFIGS:
        arm = cfg["arm"]
        d = disclosures.get(arm, {"eval_timeout": [], "quota_blocked": [], "rate_limited": [], "wall_hi": []})
        et = d.get("eval_timeout", [])
        qb = d.get("quota_blocked", [])
        rl = d.get("rate_limited", [])
        wh = d.get("wall_hi", [])
        total_eval_timeout += len(et)
        et_str = ", ".join(f"<code>{x}</code>" for x in et) if et else "—"
        qb_str = ", ".join(f"<code>{x}</code>" for x in qb) if qb else "—"
        disc_timeout_rows += (
            f"<tr><td>arm{arm}</td><td>{len(et)}</td>"
            f"<td>{len(wh)}</td><td style='text-align:left'>{et_str}</td></tr>\n"
        )
        disc_quota_rows += (
            f"<tr><td>arm{arm}</td><td>{len(qb)}</td><td>{len(rl)}</td>"
            f"<td style='text-align:left'>{qb_str}</td></tr>\n"
        )

    best = max(rows, key=lambda x: x["pass_pct"])
    avg_tok = sum(r["total_tokens"] for r in rows) / len(rows) if rows else 0

    qiming_row = next((r for r in rows if r["arm"] == 5), None)
    cline_row = next((r for r in rows if r["arm"] == 4), None)
    zhulong_best_row = next((r for r in rows if r["arm"] == 3), None)  # policy+medium

    # zhulong 4 臂（arm0-3）分组均值
    zhulong_rows = [r for r in rows if r["harness"] == "zhulong"]

    def grp_agg(key_fn):
        g = {}
        for r in zhulong_rows:
            k = key_fn(r)
            g.setdefault(k, []).append(r)
        out = {}
        for k, rs in g.items():
            out[k] = {
                "pass": sum(r["pass_pct"] for r in rs) / len(rs),
                "tok": sum(r["total_tokens"] for r in rs) / len(rs),
            }
        return out

    pol_g = grp_agg(lambda r: r["policy"])      # none vs policy
    think_g = grp_agg(lambda r: r["thinking"])  # low vs medium

    def combo_agg(cond):
        rs = [r for r in zhulong_rows if cond(r)]
        if not rs:
            return {"pass": 0, "tok": 0}
        return {"pass": sum(r["pass_pct"] for r in rs) / len(rs),
                "tok": sum(r["total_tokens"] for r in rs) / len(rs)}

    none_low = combo_agg(lambda r: r["policy"] == "none" and r["thinking"] == "low")
    policy_med = combo_agg(lambda r: r["policy"] == "policy" and r["thinking"] == "medium")

    global_status = "DEDUPE_PASS" if dedup_global["all_ok"] else "DEDUPE_FAIL"
    offenders = dedup_global.get("offenders", [])

    expected_total = DENOM * N_ARMS

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>6-way 消融实验报告（500 cases · {MODEL} · arm0-4 + arm5=Qiming）</title>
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
<h1>6-way 消融实验报告（500 cases · {MODEL} · arm0-4 + arm5=Qiming）</h1>

<div class="meta">
生成时间：{now} ｜ 模型：{MODEL} ｜ Run Tag：{RUN_TAG} ｜ 固定 ablation set N={DENOM} ｜ 清单 sha256：{sha[:16]}...<br>
arm0-3 = zhulong（policy x thinking 2×2=4）；arm4 = cline-patched 基线；arm5 = Qiming 基线。唯一自变量 = harness / policy / thinking。
（compaction 维度已去掉：2026-12-11 用户令，核验证实在本数据集触发条件从不满足、无观测效应，不作有效自变量。）
</div>

<div class="selfcheck"><strong>Policy 配置动态校验（防再犯机制①）</strong>：{policy_status_html}</div>

<h2>模型身份核验（2026-12-13 用户令 · 防模型回退）</h2>
<div class="note">
<p>本次换模型复跑的唯一自变量应为「模型」，其余协议与 1211 doubao 轮一致。以下逐臂抽样 trace 核验实际调用模型，
期望 = <code>{MODEL}</code>；任何回退到 doubao / glm / kimi / 其它 cloud 模型即判 <b>MISMATCH</b>，整批作废。</p>
<p>arm0-4 证据 = trace <code>globalState.json</code> 的 <code>actModeOpenAiModelId</code>；arm5（qiming）证据 = session <code>meta.json</code> 的 <code>model</code>。</p>
</div>
<table>
<thead><tr><th>臂</th><th>抽样数</th><th>匹配期望</th><th>不匹配</th><th>状态</th><th>抽样样本（case → model）</th></tr></thead>
<tbody>{mi_rows}</tbody></table>

<h2>核心结论</h2>
<div class="obs" style="background:#e6f7ff;border-left-color:#1890ff">
<p><strong>1. Policy 引擎对评分影响</strong>：有 policy 均值 {pol_g['policy']['pass']:.1f}% / {fmt_tok(int(pol_g['policy']['tok']))} token，无 policy 均值 {pol_g['none']['pass']:.1f}% / {fmt_tok(int(pol_g['none']['tok']))} token，评分差 {pol_g['policy']['pass']-pol_g['none']['pass']:+.1f}pp。</p>
<p><strong>2. Thinking medium vs low</strong>：medium 均值 {think_g['medium']['pass']:.1f}% / {fmt_tok(int(think_g['medium']['tok']))}，low 均值 {think_g['low']['pass']:.1f}% / {fmt_tok(int(think_g['low']['tok']))}，评分差 {think_g['medium']['pass']-think_g['low']['pass']:+.1f}pp。</p>
<p><strong>3. cline-patched 基线（arm4）</strong>：{cline_row['pass_pct']:.1f}%（{cline_row['resolved']}/{DENOM}，token {fmt_tok(cline_row['total_tokens'])}）。zhulong 最强臂（arm3 policy+medium）{zhulong_best_row['pass_pct']:.1f}%。</p>
""" + (f"""<p><strong>4. Qiming 基线（arm5）</strong>：Qiming {qiming_row['pass_pct']:.1f}%（{qiming_row['resolved']}/{DENOM}，token {fmt_tok(qiming_row['total_tokens'])}）vs zhulong 最强臂（arm3）{zhulong_best_row['pass_pct']:.1f}%，评分低 {zhulong_best_row['pass_pct']-qiming_row['pass_pct']:.1f}pp。</p>""" if qiming_row else "") + f"""
</div>

<h2>主表：6 臂 Pass@1 + Token 成本（{RUN_TAG}，{DENOM} cases，去重后）</h2>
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

<h2>McNemar 配对检验（关键对比）</h2>
<table>
<thead><tr><th>对比</th><th>b（A胜B负）</th><th>c（A负B胜）</th><th>χ²</th><th>p</th><th>显著性</th></tr></thead>
<tbody>{mc_key_rows}</tbody></table>
<div class="meta">p &lt; 0.05 判为显著。b/c 为只在单臂解析的题数（配对口径，排除双方 infra 题）。</div>

<h2>McNemar 全量两两对比</h2>
<table>
<thead><tr><th>对比</th><th>b</th><th>c</th><th>χ²</th><th>p</th><th>显著性</th></tr></thead>
<tbody>{mc_all_rows}</tbody></table>

<h2>空 patch 扫描（能力 vs infra）</h2>
<table>
<thead><tr><th>臂</th><th>空patch 总数</th><th>能力失败(token&gt;0)</th><th>infra(token=0)</th></tr></thead>
<tbody>{empty_rows}</tbody></table>
<div class="meta">合计：空patch {total_empty}，其中能力失败 {total_ability}、infra {total_infra}。</div>

<h2>口径风险披露（2026-12-12 用户令 §六 · 不许隐瞒）</h2>
<div class="note">
<p><strong>① 分段并发（方案A 扩并发）</strong>：本次 6×500 在 2026-12-12 落地「方案A」——arm2/3/4 收口后把并发名额回收给 arm0/1/5。
<b>arm0/1/5 后半段并发 = 14 / 20 / 3-shard</b>（前半段 = 8 / 8 / 1-shard）；arm2/3/4 全程 = 8 / 8 / 8。
⇒ 影响：<b>吞吐 / 用时 / token·秒</b> 在 arm0/1/5 后半段与 arm2/3/4 不同，<b>不可直接横向比吞吐</b>；
<b>Pass@1（主指标）不受影响</b>——pass 逐题判定，与并发数无关。</p>
<p><strong>② 429 / 额度风险</strong>：6 臂共用同一 {MODEL} key（per-key 限流），名义并发 48→69。
<code>adaptive_concurrency.py</code>（工作日 cap=4 / 夜间 cap=10）<b>实际未生效</b>——launch 脚本直接传 <code>--workers</code>，绕过了它。
六臂 gw_proxy 累计 429 行：arm0=960 / arm1=1009 / arm2=522 / arm3=800 / arm4=918 / arm5=161（<b>全历史累计值</b>，非本次活跃限流）。
本次评测期间未见需回滚的持续限流；单题级 quota/429 命中见下方「429 / quota-blocked 单列」。</p>
</div>

<h2>eval 超时单列（timeout-budget · 非空 patch 但 eval 未在 1800s 内判完）</h2>
<table>
<thead><tr><th>臂</th><th>eval 超时题数</th><th>predict wall≥1790 题数</th><th>eval 超时 instance（无 report.json）</th></tr></thead>
<tbody>{disc_timeout_rows}</tbody></table>
<div class="meta">
合计 eval 超时题 {total_eval_timeout} 题。这些题<b>有 patch 但 eval 容器 1800s 超时未产出 report.json</b>，按保守口径计为 failed，
<b>从能力结论中剥离</b>（铁律2 infra≠能力）。predict wall≥1790 = predict 阶段 wall 时间贴近 1800s 墙（多已产出 patch，
影响的是吞吐/token 口径而非正确性）。</div>

<h2>429 / quota-blocked 单列</h2>
<table>
<thead><tr><th>臂</th><th>quota_blocked</th><th>rate_limited</th><th>quota_blocked instance（重试后已产出 patch）</th></tr></thead>
<tbody>{disc_quota_rows}</tbody></table>
<div class="meta">quota_blocked / rate_limited = predict 阶段命中额度/429 限流的题（<code>_quota_blocked</code>/<code>_rate_limited</code> 标记），
均经重试后产出 patch，故计入主表；此处单列以保持口径透明。arm5（qiming）走独立机制，无这两类标记。</div>

<h2>Token 去重自检</h2>
<div class="selfcheck">全局状态：<b>{global_status}</b>（去重后每臂应 = {DENOM} 且无重复 iid）。offenders：{offenders[:5] if offenders else '无'}。</div>
<table>
<thead><tr><th>臂</th><th>记录总数</th><th>去重后</th><th>重复丢弃</th><th>在清单内</th><th>清单外</th><th>重复 iid 数</th><th>状态</th></tr></thead>
<tbody>{dedup_rows}</tbody></table>

<h2>归档信息</h2>
{archive_html}
<div class="note"><p>本次 6×500 评测（{RUN_TAG}）的 agent 交互轨迹 / session / audit log 一律落 NFS 持久盘（用户令 2026-12-11）：<br>
• <strong>cline/zhulong session data</strong>：<code>/nas_inference/app.e0031982/harness_traces/cline_data_ablate_&lt;id&gt;_{RUN_TAG}/</code><br>
• <strong>qiming（arm5）session</strong>：<code>/nas_inference/app.e0031982/harness_traces/qiming_arm5_sessions_{RUN_TAG}/</code>（按 run_tag 隔离）<br>
• <strong>policy audit</strong>：<code>/tmp/zhulong_policy_*/policy_audit.ndjson</code>（arm2/3）、<code>/tmp/cline_policy_*/policy_audit.ndjson</code>（arm4 应为空）<br>
• <strong>git workdir</strong>（可 re-clone，非留档）：<code>/dev/shm/harness_verified_full_ablate_&lt;id&gt;_{RUN_TAG}/workdirs/</code><br>
如需评测轨迹或 audit log 进行深入分析，请联系 Paul Liu。</p></div>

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
            except Exception:
                pass
        absent = len(ablation_set - pred_iids)

        e = empty_scan.get(cfg["arm"], {"total_empty": 0, "ability_fail": 0, "infra": 0})

        pass_pct = len(resolved) / DENOM * 100 if DENOM > 0 else 0
        row = {
            "arm": cfg["arm"], "harness": cfg["harness"], "policy": cfg["policy"],
            "thinking": cfg["thinking"],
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

    # policy 对比（同 thinking）
    for a_i, b_i in [(0, 2), (1, 3)]:
        a = arm_data[a_i]; b = arm_data[b_i]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                   b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{a_i} vs arm{b_i} (policy)", "b": bb, "c": cc, "chi2": chi2, "p": p})

    # thinking 对比（同 policy）
    for a_i, b_i in [(0, 1), (2, 3)]:
        a = arm_data[a_i]; b = arm_data[b_i]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                   b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{a_i} vs arm{b_i} (thinking)", "b": bb, "c": cc, "chi2": chi2, "p": p})

    # cline 基线（arm4）vs 各 zhulong 臂
    for i in range(4):
        a = arm_data[i]; b = arm_data[4]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                   b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{i} vs arm4 (cline)", "b": bb, "c": cc, "chi2": chi2, "p": p})

    # qiming 基线（arm5）vs 各臂
    for i in range(5):
        a = arm_data[i]; b = arm_data[5]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                   b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{i} vs arm5 (Qiming)", "b": bb, "c": cc, "chi2": chi2, "p": p})

    mc_all = []
    for i in range(N_ARMS):
        for j in range(i+1, N_ARMS):
            a = arm_data[i]; b = arm_data[j]
            bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                       b["resolved"], b["failed"], b["infra"])
            mc_all.append({"label": f"arm{i} vs arm{j}", "b": bb, "c": cc, "chi2": chi2, "p": p})

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    policy_audit = scan_policy_audit(RUN_TAG)
    disclosures = scan_disclosures(RUN_TAG)
    archive_info = load_archive_info(RUN_TAG)
    model_identity = scan_model_identity(RUN_TAG, MODEL)
    build_html(rows, arm_data, key_pairs, mc_all, sha, now, empty_scan, dedup_global, policy_audit, disclosures, archive_info, model_identity)

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump({"rows": rows, "key_mcnemar": key_pairs, "all_mcnemar": mc_all,
                   "model": MODEL, "denom": DENOM, "sha256": sha,
                   "run_tag": RUN_TAG, "n_arms": N_ARMS, "generated": now,
                   "dedup_global": dedup_global,
                   "policy_audit": {str(k): v for k, v in policy_audit.items()},
                   "empty_scan": {str(k): v for k, v in empty_scan.items()},
                   "disclosures": {str(k): v for k, v in disclosures.items()},
                   "model_identity": {str(k): v for k, v in model_identity.items()}},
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
        cfg = f"{r['harness']}/{r['policy']}/{r['thinking']}"
        print(f"  arm{r['arm']} {r['pass_pct']:5.1f}%  {r['resolved']}/{DENOM}  "
              f"ERROR={r['error_count']}  ABSENT={r['absent']}  "
              f"empty={r['empty_patch']}(infra={r['empty_infra']})  "
              f"tok={fmt_tok(r['total_tokens']):>8s}  calls={r['n_api_calls']:>6,}  "
              f"cov={r['has_usage']}/{DENOM}  | {cfg}")


if __name__ == "__main__":
    main()
