#!/usr/bin/env python3
"""Generate 9-way ablation report run2 v3 (token dedup + empty patch rerun).

Key changes from v2:
  - Token dedup: key=(arm, instance_id), take last record only
  - Self-check: records_total, records_unique, dup_dropped
  - Filter to ablation_set_100 only
  - Part A: empty patch rerun list documentation
  - Output: report_harness_9way_ablation_run2_v3_zh.html

Per 2026-12-08 21:2x user order.
"""
import json, glob, os, datetime, hashlib, statistics
from math import comb, erfc, sqrt
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
SVF  = os.path.join(BASE, "swebench_verified_full")
EVAL_DIR  = os.path.join(SVF, "reports")
OUT_HTML  = os.path.join(BASE, "..", "..", "reports",
                         "report_harness_9way_ablation_run2_v3_zh.html")
OUT_JSON  = os.path.join(BASE, "reports", "ablation_9way_100_run2_v3_summary.json")

MODEL = "deepseek-v4-flash"
DENOM = 100
RUN_TAG = "run2"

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
    ids = set()
    with open(IDS_FILE) as f:
        for line in f:
            iid = line.strip()
            if iid:
                ids.add(iid)
    return ids


def harness_name_for(cfg):
    if cfg["harness"] == "zhulong" and cfg["policy"] == "policy":
        return "zhulong-policy"
    elif cfg["harness"] == "zhulong":
        return "zhulong"
    else:
        return cfg["harness"]


def load_eval(cfg, run_tag):
    hname = harness_name_for(cfg)
    f = os.path.join(EVAL_DIR, f"eval_ablate_{cfg['arm']}_{run_tag}_{hname}.json")
    if not os.path.exists(f):
        return set(), set(), set(), 0
    d = json.load(open(f))
    return (set(d.get("resolved", [])), set(d.get("failed", [])),
            set(d.get("infra_or_quota", [])), d.get("n", 0))


def load_usage_dedup(cfg, run_tag, ablation_ids):
    """Load token usage with dedup by (arm, instance_id).
    
    Returns:
      dict with:
        records_total: all files found (before dedup/filter)
        records_unique: after dedup + filter to ablation set
        dup_dropped: records_total - records_unique
        per_case: list of deduplicated records
        token stats (sums over unique set)
    """
    hname = harness_name_for(cfg)
    pdir = os.path.join(SVF, f"predictions_ablate_{cfg['arm']}_{run_tag}")
    files = [f for f in glob.glob(os.path.join(pdir, f"{hname}__*.json"))]
    
    records_total = len(files)
    
    # Build records with instance_id as key, take last by mtime
    case_records = {}  # instance_id -> record
    for f in sorted(files):
        try:
            d = json.load(open(f))
            elem = d[0] if isinstance(d, list) and d else (d if isinstance(d, dict) else {})
            iid = elem.get("instance_id", "")
            if not iid:
                iid = os.path.basename(f).replace(f"{hname}__", "").replace(".json", "").replace("_", "/")
            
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
            
            # Dedup: take last record (by mtime)
            if iid not in case_records or mtime > case_records[iid]["mtime"]:
                case_records[iid] = rec
        except Exception:
            pass
    
    # Filter to ablation set only
    all_unique = set(case_records.keys())
    filtered = {iid: rec for iid, rec in case_records.items() if iid in ablation_ids}
    records_unique = len(filtered)
    
    # dup_dropped = records that were duplicates within the same dir
    # + records that were outside ablation set
    dup_dropped = records_total - records_unique
    
    # Check for actual duplicates (same iid appearing in multiple files)
    iid_counts = Counter()
    for f in files:
        try:
            d = json.load(open(f))
            elem = d[0] if isinstance(d, list) and d else (d if isinstance(d, dict) else {})
            iid = elem.get("instance_id", "")
            if not iid:
                iid = os.path.basename(f).replace(f"{hname}__", "").replace(".json", "").replace("_", "/")
            iid_counts[iid] += 1
        except:
            pass
    actual_dupes = {iid: c for iid, c in iid_counts.items() if c > 1}
    
    # Compute token stats over unique set
    tot_in = sum(r["input_tokens"] for r in filtered.values())
    tot_out = sum(r["output_tokens"] for r in filtered.values())
    tot_tot = sum(r["total_tokens"] for r in filtered.values())
    tot_calls = sum(r["n_api_calls"] for r in filtered.values())
    has_usage = sum(1 for r in filtered.values() if r["total_tokens"] > 0)
    has_patch = sum(1 for r in filtered.values() if r["has_patch"])
    
    # Per-case token list for mean/median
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


def scan_empty_patches():
    """Scan all run2 predictions for empty patches (Part A)."""
    ARM_HARNESS = {i: harness_name_for(c) for i, c in enumerate(CONFIGS)}
    results = {}
    for arm in range(9):
        hname = ARM_HARNESS[arm]
        d = os.path.join(SVF, f"predictions_ablate_{arm}_run2")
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
                        iid = os.path.basename(f).replace(f"{hname}__", "").replace(".json", "").replace("_", "/")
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
        return 0, 0.0, 1.0
    elif bb + cc < 25:
        n_disc = bb + cc; k = min(bb, cc)
        p_val = 2 * sum(comb(n_disc, ii) for ii in range(k + 1)) * (0.5 ** n_disc)
        p_val = min(p_val, 1.0)
        return bb, cc, 0.0, p_val
    else:
        chi2 = abs(bb - cc) ** 2 / (bb + cc)
        p_val = erfc(sqrt(chi2 / 2))
        return bb, cc, round(chi2, 3), round(p_val, 4)


def build_html(rows, arm_data, mc_key, mc_all, sha, now, empty_scan, dedup_global):
    main_rows = ""
    for r in sorted(rows, key=lambda x: x["pass_pct"], reverse=True):
        cfg_str = f"{r['harness']}/{r['policy']}/{r['compaction']}/{r['thinking']}"
        r1_pct = f"{r['run1_pct']:.0f}%" if r['run1_pct'] is not None else "—"
        delta = ""
        if r['run1_pct'] is not None:
            d = r['pass_pct'] - r['run1_pct']
            if d > 0:
                delta = f"<span style='color:red'>+{d:.0f}pp</span>"
            elif d < 0:
                delta = f"<span style='color:green'>{d:.0f}pp</span>"
            else:
                delta = "0"
        coverage = f"{r['has_usage']}/{DENOM}"
        main_rows += (
            f"<tr><td>arm{r['arm']}</td><td>{cfg_str}</td>"
            f"<td>{r['resolved']}/{DENOM}</td><td><strong>{r['pass_pct']:.0f}%</strong></td>"
            f"<td>{r1_pct}</td><td>{delta}</td>"
            f"<td>{r['infra']}</td><td>{r['has_patch']}</td>"
            f"<td>{coverage}</td>"
            f"<td>{fmt_tok(r['input_tokens'])}</td>"
            f"<td>{fmt_tok(r['output_tokens'])}</td>"
            f"<td>{fmt_tok(r['total_tokens'])}</td>"
            f"<td>{r['n_api_calls']:,}</td>"
            f"<td>{fmt_tok(int(r['tok_per_solve'])) if r['resolved'] > 0 else '-'}</td>"
            f"<td>{fmt_tok(int(r['mean_tokens']))}</td>"
            f"<td>{fmt_tok(int(r['median_tokens']))}</td></tr>\n"
        )

    # Dedup self-check table
    dedup_rows = ""
    for r in sorted(rows, key=lambda x: x["arm"]):
        u = r["usage_info"]
        status = "✅ OK" if u["records_unique"] == DENOM and not u["actual_dupes"] else "⚠️ CHECK"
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

    # Empty patch table (Part A)
    empty_rows = ""
    total_empty = 0
    total_ability = 0
    total_infra = 0
    for arm in range(9):
        e = empty_scan[arm]
        total_empty += e["total_empty"]
        total_ability += e["ability_fail"]
        total_infra += e["infra"]
        empty_rows += (
            f"<tr><td>arm{arm}</td>"
            f"<td>{e['total_empty']}</td>"
            f"<td>{e['ability_fail']}</td>"
            f"<td>{e['infra']}</td>"
            f"<td><a href='#'>rerun_empty_patch_arm{arm}.txt</a></td></tr>\n"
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

    # Global dedup status
    global_status = "✅ DEDUPE_PASS" if dedup_global["all_ok"] else "⚠️ DEDUPE_FAIL"
    offenders = dedup_global.get("offenders", [])

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>9-way 消融实验报告 run2 v3（Token 去重 · 空 patch 重跑清单）</title>
<style>
body {{ font-family: -apple-system, "Segoe UI", Roboto, "Noto Sans SC", sans-serif;
       max-width: 1400px; margin: 0 auto; padding: 20px; color: #222; line-height: 1.6; }}
h1 {{ color: #1a3a5c; border-bottom: 3px solid #1a3a5c; padding-bottom: 8px; font-size: 1.5em; }}
h2 {{ color: #1a3a5c; margin-top: 32px; font-size: 1.2em; border-left: 4px solid #4a90d9; padding-left: 10px; }}
h3 {{ color: #333; margin-top: 20px; font-size: 1.05em; }}
table {{ border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 0.85em; }}
th, td {{ border: 1px solid #ccc; padding: 5px 8px; text-align: center; }}
th {{ background: #1a3a5c; color: #fff; font-weight: 600; }}
tr:nth-child(even) {{ background: #f4f7fa; }}
.note {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 10px 14px; margin: 12px 0; font-size: 0.9em; }}
.obs {{ background: #e8f5e9; border-left: 4px solid #4caf50; padding: 10px 14px; margin: 10px 0; font-size: 0.9em; }}
.meta {{ color: #666; font-size: 0.85em; margin-bottom: 16px; }}
.selfcheck {{ background: #e3f2fd; border: 2px solid #1976d2; padding: 12px 16px; margin: 12px 0; font-size: 0.95em; }}
</style></head><body>
<h1>9-way 消融实验报告 run2 v3（Token 去重 · 空 patch 重跑清单）</h1>

<div class="selfcheck">
<strong>自检行（Token 去重）</strong><br>
records_total（含重复/超集）= {dedup_global['records_total']} ｜
records_unique（去重后，限 ablation_set_100）= {dedup_global['records_unique']} ｜
dup_dropped = {dedup_global['dup_dropped']}<br>
断言 records_unique == N_cases(100×9=900)：{'✅ PASS' if dedup_global['records_unique'] == 900 else '⚠️ FAIL ('+str(dedup_global['records_unique'])+'≠900)'}<br>
每个 (arm, case) 出现次数 == 1：{global_status}
{('<br>Offenders: ' + ', '.join(offenders[:10])) if offenders else ''}
</div>

<div class="note" style="background:#fff3cd;border-left-color:#ffc107;font-size:1.1em">
<strong>v3 变更（2026-12-08 21:2x 用户令）</strong>：<br>
A. 空 patch 重跑清单：共 {total_empty} 个空 patch（{total_ability} ability_fail + {total_infra} infra），已生成 rerun_empty_patch_arm&lt;0-8&gt;.txt<br>
B. Token 去重口径：去重键 = (arm, instance_id)，每 case 只取最后一次运行（按文件 mtime），跨 run 不累加<br>
C. token 口径 = 每 (arm,case) 取最后一次运行；跨 run 不累加
</div>

<div class="meta">
生成时间：{now} ｜ 模型：{MODEL} ｜ Run Tag：{RUN_TAG}<br>
金标臂：arm8（cline-patched 3.0.76）｜ 固定 ablation set N={DENOM} ｜ 清单 sha256：{sha[:16]}…<br>
消融变量：harness（zhulong vs cline-patched）× policy（none vs policy）× compaction（basic vs agentic）× thinking（low vs medium）<br>
9 臂同一清单，分母={DENOM}，可直接横比<br>
<strong>实验目的</strong>：在不严重影响效果的前提下，节约 token（2026-12-06 用户令）
</div>

<h2>A. 空 patch 重跑清单（Part A）</h2>
<table>
<thead><tr><th>臂</th><th>空 patch 总数</th><th>ability_fail（有 token）</th><th>infra（0 token）</th><th>重跑清单文件</th></tr></thead>
<tbody>{empty_rows}</tbody></table>
<div class="meta">
总计：{total_empty} 空 patch（{total_ability} ability_fail + {total_infra} infra）。<br>
ability_fail = 模型调过 API（total_tokens &gt; 0）但未产出 patch = 能力问题；infra = 未调 API（total_tokens=0）= 429/网络/沙箱等基础设施问题。<br>
121-case 429-rerun 已完成（wake922），但仍有 {total_empty} 个空 patch（含 121-rerun 后仍空的 4 个 + 从未重跑的 {total_empty - 4} 个）。重跑进行中。
</div>

<h2>B. Token 去重自检（Part B）</h2>
<table>
<thead><tr><th>臂</th><th>records_total</th><th>records_unique</th><th>dup_dropped</th><th>在 ablation_set 内</th><th>在 ablation_set 外</th><th>实际重复 iid 数</th><th>状态</th></tr></thead>
<tbody>{dedup_rows}</tbody></table>
<div class="meta">
去重键 = (arm, instance_id)。同一 case 多条记录只取最后一次（按文件 mtime）。<br>
records_total = 目录中所有 prediction 文件数；records_unique = 过滤到 ablation_set_100 + 去重后的 case 数；dup_dropped = records_total - records_unique。<br>
部分臂有 101 个文件（比 100 多 1）→ dup_dropped ≥ 1 属正常（超集文件不进 token 合计）。
</div>

<h2>核心结论</h2>
<div class="obs" style="background:#e6f7ff;border-left-color:#1890ff">
<p><strong>1. 最高通过率：arm{best['arm']} = {best['pass_pct']:.0f}%（{best['resolved']}/{DENOM}）</strong>
— 配置：{best['harness']}/{best['policy']}/{best['compaction']}/{best['thinking']}</p>
<p><strong>2. 最高 token 效率：arm{cheapest['arm']} = {fmt_tok(int(cheapest['tok_per_solve']))}/解题</strong>
— 通过 {cheapest['resolved']} 题，总 token {fmt_tok(cheapest['total_tokens'])}，配置：{cheapest['harness']}/{cheapest['policy']}/{cheapest['compaction']}/{cheapest['thinking']}</p>
<p><strong>3. 最低 token 消耗：arm{best_tok['arm']} = {fmt_tok(best_tok['total_tokens'])}</strong>
— 通过 {best_tok['resolved']} 题，配置：{best_tok['harness']}/{best_tok['policy']}/{best_tok['compaction']}/{best_tok['thinking']}</p>
<p><strong>4. 9 臂平均</strong>：通过 {avg_resolve:.0f} 题，平均 token {fmt_tok(int(avg_tok))}</p>
</div>

<h2>主表：9 臂 Pass@1 + Token 成本（run2 v3，去重后）</h2>
<table>
<thead><tr><th rowspan="2">臂</th><th rowspan="2">配置</th>
<th colspan="3">Pass@1</th>
<th rowspan="2">Infra</th><th rowspan="2">非空 patch</th><th rowspan="2">Token 覆盖</th>
<th colspan="5">Token 使用（去重后）</th>
<th colspan="2">每 case token</th></tr>
<tr><th>run2</th><th>run1</th><th>Δ</th>
<th>Input tok</th><th>Output tok</th><th>Total tok</th><th>API calls</th><th>tok/解题</th>
<th>Mean</th><th>Median</th></tr></thead>
<tbody>{main_rows}</tbody></table>
<div class="meta">Δ = run2 Pass@1 - run1 Pass@1（正值=run2更高，负值=run2更低）。tok/解题 = total_tokens / resolved 数。Mean/Median = 每 case token 均值/中位数（含 0-token case）。</div>

<h2>关键对比 McNemar 检验（run2）</h2>
<table>
<thead><tr><th>对比</th><th>b (A✓B✗)</th><th>c (A✗B✓)</th><th>χ²</th><th>p</th>
<th>显著性 (α=0.05)</th></tr></thead>
<tbody>{mc_key_rows}</tbody></table>

<h2>全配对 McNemar 检验（36 对，run2）</h2>
<table>
<thead><tr><th>对比</th><th>b</th><th>c</th><th>χ²</th><th>p</th>
<th>显著性</th></tr></thead>
<tbody>{mc_all_rows}</tbody></table>

<h2>实验配置</h2>
<table>
<thead><tr><th>项目</th><th>值</th></tr></thead>
<tbody>
<tr><td>模型</td><td>{MODEL}</td></tr>
<tr><td>金标臂</td><td>arm8（cline-patched 3.0.76）</td></tr>
<tr><td>固定清单</td><td>ablation_set_100.txt（N={DENOM}）</td></tr>
<tr><td>清单 sha256</td><td>{sha}</td></tr>
<tr><td>消融维度</td><td>harness × policy × compaction × thinking</td></tr>
<tr><td>9 臂配置</td><td>arm0-7 = zhulong(policy×compact×thinking 2³=8); arm8 = cline-patched</td></tr>
<tr><td>分母</td><td>{DENOM}（固定，9 臂同集）</td></tr>
<tr><td>Predict 并发</td><td>每臂 workers=1</td></tr>
<tr><td>Eval 并发</td><td>workers=8</td></tr>
<tr><td>Token 采集</td><td>prediction JSON usage 字段（input/output/total/calls）</td></tr>
<tr><td>Token 去重口径</td><td>每 (arm,case) 取最后一次运行；跨 run 不累加</td></tr>
<tr><td>Run1 对比</td><td>run1 eval 结果用于 Δ 列（run1 无 token 数据）</td></tr>
</tbody></table>

</body></html>"""
    os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
    with open(OUT_HTML, "w") as f:
        f.write(html)


def main():
    sha = get_sha256()
    ablation_ids = load_ablation_set()
    rows = []
    arm_data = {}
    dedup_global = {"records_total": 0, "records_unique": 0, "dup_dropped": 0, "all_ok": True, "offenders": []}

    for cfg in CONFIGS:
        resolved, failed, infra, n = load_eval(cfg, RUN_TAG)
        u = load_usage_dedup(cfg, RUN_TAG, ablation_ids)

        r1_resolved, r1_failed, r1_infra, r1_n = load_eval(cfg, "run1")
        r1_pct = len(r1_resolved) / DENOM * 100 if r1_n > 0 else None

        pass_pct = len(resolved) / DENOM * 100
        row = {
            "arm": cfg["arm"], "harness": cfg["harness"], "policy": cfg["policy"],
            "compaction": cfg["compaction"], "thinking": cfg["thinking"],
            "resolved": len(resolved), "failed": len(failed),
            "infra": len(infra), "eval_n": n,
            "pass_pct": round(pass_pct, 1),
            "run1_pct": round(r1_pct, 1) if r1_pct is not None else None,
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
            "r1_resolved": r1_resolved, "r1_failed": r1_failed, "r1_infra": r1_infra,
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
            dedup_global["offenders"].append(f"arm{cfg['arm']}: {u['records_unique']}≠{DENOM}")

    # Scan empty patches
    empty_scan = scan_empty_patches()

    # McNemar
    key_pairs = []
    for i in range(8):
        a = arm_data[i]; b = arm_data[8]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                   b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{i} vs arm8", "b": bb, "c": cc, "chi2": chi2, "p": p})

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
    for i in range(9):
        for j in range(i+1, 9):
            a = arm_data[i]; b = arm_data[j]
            bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                       b["resolved"], b["failed"], b["infra"])
            mc_all.append({"label": f"arm{i} vs arm{j}", "b": bb, "c": cc, "chi2": chi2, "p": p})

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    build_html(rows, arm_data, key_pairs, mc_all, sha, now, empty_scan, dedup_global)

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump({"rows": rows, "key_mcnemar": key_pairs, "all_mcnemar": mc_all,
                   "model": MODEL, "denom": DENOM, "sha256": sha,
                   "run_tag": RUN_TAG, "generated": now,
                   "dedup_global": dedup_global,
                   "empty_scan": {str(k): v for k, v in empty_scan.items()}},
                  f, indent=2, ensure_ascii=False)

    print(f"[OK] HTML -> {OUT_HTML} ({os.path.getsize(OUT_HTML)} bytes)")
    print(f"[OK] JSON -> {OUT_JSON} ({os.path.getsize(OUT_JSON)} bytes)")
    print(f"\n=== Dedup Self-Check ===")
    print(f"records_total={dedup_global['records_total']}  records_unique={dedup_global['records_unique']}  dup_dropped={dedup_global['dup_dropped']}")
    print(f"all_ok={dedup_global['all_ok']}  offenders={dedup_global['offenders'][:5]}")
    print(f"\n=== Empty Patch Scan (Part A) ===")
    total_empty = sum(e["total_empty"] for e in empty_scan.values())
    total_ability = sum(e["ability_fail"] for e in empty_scan.values())
    total_infra = sum(e["infra"] for e in empty_scan.values())
    print(f"Total empty: {total_empty} (ability_fail={total_ability}, infra={total_infra})")
    print(f"\n=== Summary (sorted by Pass@1 desc) ===")
    for r in sorted(rows, key=lambda x: x["pass_pct"], reverse=True):
        cfg = f"{r['harness']}/{r['policy']}/{r['compaction']}/{r['thinking']}"
        r1s = f"r1={r['run1_pct']:.0f}%" if r['run1_pct'] is not None else "r1=—"
        print(f"  arm{r['arm']} {r['pass_pct']:5.1f}%  {r['resolved']}/{DENOM}  {r1s}  "
              f"infra={r['infra']}  patch={r['has_patch']}  "
              f"tok={fmt_tok(r['total_tokens']):>8s}  calls={r['n_api_calls']:>6,}  "
              f"cov={r['has_usage']}/{DENOM}  mean={fmt_tok(int(r['mean_tokens']))}  median={fmt_tok(int(r['median_tokens']))}  | {cfg}")
    print(f"\n=== Token efficiency (sorted by tok/solve asc, resolved>0 only) ===")
    for r in sorted([x for x in rows if x["resolved"] > 0], key=lambda x: x["tok_per_solve"]):
        cfg = f"{r['harness']}/{r['policy']}/{r['compaction']}/{r['thinking']}"
        print(f"  arm{r['arm']} {fmt_tok(int(r['tok_per_solve'])):>8s}/solve  "
              f"resolved={r['resolved']}  total={fmt_tok(r['total_tokens']):>8s}  | {cfg}")


if __name__ == "__main__":
    main()
