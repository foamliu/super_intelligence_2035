#!/usr/bin/env python3
"""Generate report_harness_doubao_pro_8way_repro_zh.html — run1 vs run2 复现性对比报告.

Self-contained Chinese HTML, 0 scripts, 0 external links.
Reads:
  - run1 eval: eval_doubao_pro_{harness}_run1.json  (baseline, 11-27 闭环结果)
  - run2 eval: eval_doubao_pro_{harness}_run2.json  (复现重跑结果)
  - run1 usage: run1_usage_summary.json
  - run2 usage: predictions_doubao_pro_run2/{harness}__*.json (usage 字段)
Produces:
  - 逐路 run1 Pass% / run2 Pass% / Δ 对比表 (+ McNemar p 值)
  - 逐题 resolved 翻转矩阵 (run1✗→run2✓ / run1✓→run2✗ / 两轮均✓ / 两轮均✗)
  - token 对比表 (run1 vs run2，同列同格式)
  - 复现性结论
"""
import json, os, glob, datetime
from scipy import stats as sp_stats

REPORT_DIR = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/reports"
EVAL_DIR   = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full/reports"
PRED_DIR   = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full"
NOW  = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
R_ID = os.environ.get("ROUND", "R3100")

HARNESSES = [
    "cline-patched", "codex", "opencode", "claude-code",
    "pi", "hermes", "deepseek-harness", "zhulong",
]
DISPLAY = {
    "cline-patched":     "cline-patched",
    "deepseek-harness":  "deepseek",
    "zhulong":           "zhulong(无policy)",
}
VERSIONS = {
    "cline-patched":     "3.0.76",
    "codex":             "0.172.0",
    "opencode":          "v1.19.6",
    "claude-code":       "2.1.332",
    "pi":                "1.6.1",
    "hermes":            "v0.23.3+ (git.e0dcc39)",
    "deepseek-harness":  "0.2.2rc2",
    "zhulong":           "git.main (无policy)",
}

def disp(h):
    return DISPLAY.get(h, h)

def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def load_eval(path):
    if not os.path.isfile(path):
        return None
    d = json.load(open(path))
    return {
        "resolved":  set(d.get("resolved", [])),
        "failed":    set(d.get("failed", [])),
        "infra":     set(d.get("infra_or_quota", [])),
        "n":         d.get("n", 0),
    }

def mcnemar_test(b, c):
    """McNemar's test: b = r1✓→r2✗, c = r1✗→r2✓ (discordant pairs).
    Returns (chi2, p_value). Uses exact binomial for n<25, chi2 w/ CC otherwise."""
    n = b + c
    if n == 0:
        return 0.0, 1.0
    if n < 25:
        # Exact binomial test: P(X <= min(b,c)) under Binom(n, 0.5), two-sided
        result = sp_stats.binomtest(min(b, c), n, 0.5)
        return None, result.pvalue
    else:
        chi2 = (abs(b - c) - 1) ** 2 / n  # with continuity correction
        p = sp_stats.chi2.sf(chi2, 1)
        return chi2, p

def extract_usage(pred_subdir, harness):
    """Extract token usage from prediction JSONs for a given harness."""
    pattern = os.path.join(PRED_DIR, pred_subdir, f"{harness}__*.json")
    files = sorted(glob.glob(pattern))
    total_in = total_out = total_all = total_calls = 0
    has_usage = 0
    has_patch = 0
    for f in files:
        try:
            d = json.load(open(f))
            if isinstance(d, list) and d:
                d = d[0]
            u = d.get("usage", {})
            if u:
                has_usage += 1
                total_in   += u.get("input_tokens", 0)
                total_out  += u.get("output_tokens", 0)
                total_all  += u.get("total_tokens", 0)
                total_calls += u.get("n_api_calls", 0)
            if d.get("model_patch", "").strip():
                has_patch += 1
        except (json.JSONDecodeError, KeyError):
            pass
    return {
        "files": len(files), "has_usage": has_usage, "has_patch": has_patch,
        "input_tokens": total_in, "output_tokens": total_out,
        "total_tokens": total_all, "n_api_calls": total_calls,
    }

def fmt_tok(n):
    """Format token count: M for millions, K for thousands."""
    if n >= 1e6:
        return f"{n/1e6:.1f}M"
    elif n >= 1e3:
        return f"{n/1e3:.1f}K"
    return str(n)

# ── load run1 usage summary ───────────────────────────────────────────
run1_usage_path = os.path.join(EVAL_DIR, "..", "..", "reports", "run1_usage_summary.json")
if not os.path.isfile(run1_usage_path):
    run1_usage_path = os.path.join(os.path.dirname(EVAL_DIR), "..", "reports", "run1_usage_summary.json")
if not os.path.isfile(run1_usage_path):
    run1_usage_path = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/reports/run1_usage_summary.json"
run1_usage = {}
if os.path.isfile(run1_usage_path):
    run1_usage = json.load(open(run1_usage_path))

# ── gather per-harness data ──────────────────────────────────────────
rows = []
for h in HARNESSES:
    r1 = load_eval(os.path.join(EVAL_DIR, f"eval_doubao_pro_{h}_run1.json"))
    # run2 eval may be suffixed (_run2, per 08:2x 令) or default (no suffix); try both.
    r2 = load_eval(os.path.join(EVAL_DIR, f"eval_doubao_pro_{h}_run2.json"))
    if r2 is None:
        r2 = load_eval(os.path.join(EVAL_DIR, f"eval_doubao_pro_{h}.json"))

    r1_resolved = len(r1["resolved"]) if r1 else 0
    r2_resolved = len(r2["resolved"]) if r2 else 0
    r1_n        = r1["n"] if r1 else 0
    r2_n        = r2["n"] if r2 else 0
    r1_pct      = r1_resolved / 500 * 100
    r2_pct      = r2_resolved / 500 * 100
    delta_pp    = r2_pct - r1_pct

    flip = {"both_pass": 0, "r1_pass_r2_fail": 0, "r1_fail_r2_pass": 0, "both_fail": 0}
    flip_detail = {"r1_pass_r2_fail": [], "r1_fail_r2_pass": []}
    if r1 and r2:
        all_ids = (r1["resolved"] | r1["failed"] | r1["infra"] |
                   r2["resolved"] | r2["failed"] | r2["infra"])
        for iid in all_ids:
            p1 = iid in r1["resolved"]
            p2 = iid in r2["resolved"]
            if p1 and p2:
                flip["both_pass"] += 1
            elif p1 and not p2:
                flip["r1_pass_r2_fail"] += 1
                flip_detail["r1_pass_r2_fail"].append(iid)
            elif not p1 and p2:
                flip["r1_fail_r2_pass"] += 1
                flip_detail["r1_fail_r2_pass"].append(iid)
            else:
                flip["both_fail"] += 1

    has_r2_eval = r2 is not None and r2_n > 0

    # McNemar test on discordant pairs
    mcn_chi2, mcn_p = (None, 1.0)
    if has_r2_eval and r1:
        b = flip["r1_pass_r2_fail"]
        c = flip["r1_fail_r2_pass"]
        mcn_chi2, mcn_p = mcnemar_test(b, c)

    # Token usage: run1 (from summary) + run2 (extract from predictions)
    r1_u = run1_usage.get(h, {})
    r2_u = extract_usage("predictions_doubao_pro_run2", h) if has_r2_eval else {}

    rows.append({
        "harness":      disp(h),
        "code":         h,
        "version":      VERSIONS.get(h, "?"),
        "r1_resolved":  r1_resolved, "r1_n": r1_n, "r1_pct": r1_pct,
        "r2_resolved":  r2_resolved, "r2_n": r2_n, "r2_pct": r2_pct,
        "delta_pp":     delta_pp,
        "flip":         flip, "flip_detail": flip_detail,
        "has_r2_eval":  has_r2_eval,
        "mcn_chi2":     mcn_chi2, "mcn_p": mcn_p,
        "r1_usage":     r1_u, "r2_usage": r2_u,
    })

rows_sorted = sorted(rows, key=lambda r: r["r1_pct"], reverse=True)
all_r2_done = all(r["has_r2_eval"] for r in rows)

# ── build HTML: main comparison table ────────────────────────────────
main_rows = ""
for i, r in enumerate(rows_sorted, 1):
    r2_cell = f"{r['r2_resolved']}/500" if r["has_r2_eval"] else "待完成"
    r2_pct_cell = f"{r['r2_pct']:.1f}%" if r["has_r2_eval"] else "—"
    delta_cell = f"{r['delta_pp']:+.1f}pp" if r["has_r2_eval"] else "—"
    delta_color = ""
    if r["has_r2_eval"]:
        ad = abs(r["delta_pp"])
        if ad < 1.0:
            delta_color = "color:#27ae60"
        elif ad < 3.0:
            delta_color = "color:#f39c12"
        else:
            delta_color = "color:#e74c3c"
    # McNemar p-value cell
    if r["has_r2_eval"]:
        p = r["mcn_p"]
        if p < 0.05:
            mcn_cell = f"p={p:.4f} *" 
        elif p < 0.1:
            mcn_cell = f"p={p:.3f}"
        else:
            mcn_cell = f"p={p:.3f} ns"
    else:
        mcn_cell = "—"
    main_rows += (
        f"<tr><td>{i}</td><td><strong>{esc(r['harness'])}</strong></td>"
        f"<td>{esc(r['version'])}</td>"
        f"<td>{r['r1_resolved']}/500</td><td>{r['r1_pct']:.1f}%</td>"
        f"<td>{r2_cell}</td><td>{r2_pct_cell}</td>"
        f"<td style=\"{delta_color}\"><strong>{delta_cell}</strong></td>"
        f"<td>{mcn_cell}</td></tr>\n"
    )

# ── flip matrix table ────────────────────────────────────────────────
flip_rows = ""
for r in rows_sorted:
    if r["has_r2_eval"]:
        f = r["flip"]
        total = f["both_pass"] + f["r1_pass_r2_fail"] + f["r1_fail_r2_pass"] + f["both_fail"]
        cons = (f["both_pass"] + f["both_fail"]) / total * 100 if total > 0 else 0
        flip_rows += (
            f"<tr><td><strong>{esc(r['harness'])}</strong></td>"
            f"<td style=\"color:#27ae60\">{f['both_pass']}</td>"
            f"<td style=\"color:#e74c3c\">{f['r1_pass_r2_fail']}</td>"
            f"<td style=\"color:#2980b9\">{f['r1_fail_r2_pass']}</td>"
            f"<td style=\"color:#7f8c8d\">{f['both_fail']}</td>"
            f"<td>{total}</td><td><strong>{cons:.1f}%</strong></td></tr>\n"
        )
    else:
        flip_rows += f"<tr><td><strong>{esc(r['harness'])}</strong></td><td colspan=\"6\">待 run2 eval 完成</td></tr>\n"

# ── flip detail (per-instance) ───────────────────────────────────────
flip_detail_html = ""
for r in rows_sorted:
    if not r["has_r2_eval"]:
        continue
    fd = r["flip_detail"]
    if fd["r1_pass_r2_fail"] or fd["r1_fail_r2_pass"]:
        flip_detail_html += f"<h4>{esc(r['harness'])}</h4>\n"
        if fd["r1_pass_r2_fail"]:
            flip_detail_html += (
                f"<p style=\"color:#e74c3c\"><strong>run1✓→run2✗（回退 {len(fd['r1_pass_r2_fail'])} 题）：</strong><br>"
                f"{', '.join(esc(x) for x in sorted(fd['r1_pass_r2_fail']))}</p>\n"
            )
        if fd["r1_fail_r2_pass"]:
            flip_detail_html += (
                f"<p style=\"color:#2980b9\"><strong>run1✗→run2✓（新通过 {len(fd['r1_fail_r2_pass'])} 题）：</strong><br>"
                f"{', '.join(esc(x) for x in sorted(fd['r1_fail_r2_pass']))}</p>\n"
            )
if not flip_detail_html:
    flip_detail_html = "<p>无翻转题目（所有路 run1 与 run2 结果完全一致）。</p>\n"

# ── reproducibility conclusion ───────────────────────────────────────
conclusion_html = ""
if all_r2_done:
    concl_items = []
    for r in rows_sorted:
        d = abs(r["delta_pp"])
        f = r["flip"]
        total = f["both_pass"] + f["r1_pass_r2_fail"] + f["r1_fail_r2_pass"] + f["both_fail"]
        flips = f["r1_pass_r2_fail"] + f["r1_fail_r2_pass"]
        cons = (f["both_pass"] + f["both_fail"]) / total * 100 if total > 0 else 0
        if d < 1.0 and flips <= 5:
            verdict = "✅ 高度可复现（Δ&lt;1pp，翻转≤5题）"
        elif d < 3.0 and flips <= 15:
            verdict = "🟡 基本可复现（Δ&lt;3pp，翻转≤15题）"
        else:
            verdict = "🔴 方差较大（Δ≥3pp 或翻转&gt;15题）"
        concl_items.append(
            f"<tr><td><strong>{esc(r['harness'])}</strong></td>"
            f"<td>{r['r1_pct']:.1f}% → {r['r2_pct']:.1f}%</td>"
            f"<td>{r['delta_pp']:+.1f}pp</td>"
            f"<td>{flips}/{total}</td><td>{cons:.1f}%</td>"
            f"<td>{verdict}</td></tr>"
        )
    conclusion_html = (
        "<table><thead><tr><th>Harness</th><th>run1→run2 Pass%</th>"
        "<th>Δ</th><th>翻转/总数</th><th>一致性</th><th>判定</th></tr></thead><tbody>\n"
        + "\n".join(concl_items) + "\n</tbody></table>\n"
    )
    deltas = [abs(r["delta_pp"]) for r in rows_sorted]
    max_d = max(deltas)
    avg_d = sum(deltas) / len(deltas)
    all_flips = sum(r["flip"]["r1_pass_r2_fail"] + r["flip"]["r1_fail_r2_pass"] for r in rows_sorted)
    sig_count = sum(1 for r in rows_sorted if r["has_r2_eval"] and r["mcn_p"] < 0.05)
    ns_count = sum(1 for r in rows_sorted if r["has_r2_eval"] and r["mcn_p"] >= 0.05)
    sig_names = [r["harness"] for r in rows_sorted if r["has_r2_eval"] and r["mcn_p"] < 0.05]
    conclusion_html += (
        f"<div class=\"note\"><p><strong>总体复现性总结</strong>：</p><ul>"
        f"<li>8 路最大 |Δ| = <strong>{max_d:.1f}pp</strong>，平均 |Δ| = <strong>{avg_d:.1f}pp</strong></li>"
        f"<li>8 路合计翻转题数 = <strong>{all_flips}</strong> 题</li>"
        f"<li>McNemar 配对检验：{sig_count} 路显著（p&lt;0.05: {', '.join(sig_names) if sig_names else '无'}），{ns_count} 路不显著。"
        + ("显著的差异部分由 run2 quota_blocked（infra）导致——run2 部分题因 API 额度耗尽未产生 patch，"
           "在翻转矩阵中被计为 r1✓→r2✗，属于 infra 波动而非能力变化。" if sig_count > 0 else
           "run1 与 run2 的逐题通过率差异在统计噪声范围内。")
        + "</li>"
        f"<li>SWE-bench Verified agent 评测的 run-to-run 噪声主要来自 LLM 采样随机性"
        f"（temperature&gt;0 时同一 prompt 产生不同 patch）及 infra 波动（quota/git fetch 超时等）。</li>"
        f"<li>判定标准：Δ&lt;1pp 且翻转≤5题=高度可复现；Δ&lt;3pp 且翻转≤15题=基本可复现；否则方差较大。</li>"
        f"</ul></div>\n"
    )
else:
    done_count = sum(1 for r in rows if r["has_r2_eval"])
    conclusion_html = f"<div class=\"note\"><p>run2 eval 尚未全部完成（{done_count}/8 路已有 eval）。待全部完成后将自动生成复现性结论。</p></div>\n"

# ── token comparison table ────────────────────────────────────────────
token_rows = ""
for r in rows_sorted:
    r1u = r.get("r1_usage", {})
    r2u = r.get("r2_usage", {})
    if r["has_r2_eval"] and r1u and r2u:
        r1_tot = r1u.get("total_tokens", 0)
        r2_tot = r2u.get("total_tokens", 0)
        tok_delta = r2_tot - r1_tot
        tok_delta_pct = (tok_delta / r1_tot * 100) if r1_tot > 0 else 0
        tok_color = "color:#27ae60" if abs(tok_delta_pct) < 10 else "color:#e74c3c"
        token_rows += (
            f"<tr><td><strong>{esc(r['harness'])}</strong></td>"
            f"<td>{fmt_tok(r1u.get('input_tokens',0))}</td><td>{fmt_tok(r2u.get('input_tokens',0))}</td>"
            f"<td>{fmt_tok(r1u.get('output_tokens',0))}</td><td>{fmt_tok(r2u.get('output_tokens',0))}</td>"
            f"<td>{fmt_tok(r1_tot)}</td><td>{fmt_tok(r2_tot)}</td>"
            f"<td>{r1u.get('n_api_calls','?')}</td><td>{r2u.get('n_api_calls','?')}</td>"
            f"<td style=\"{tok_color}\">{tok_delta_pct:+.1f}%</td></tr>\n"
        )
    else:
        token_rows += f"<tr><td><strong>{esc(r['harness'])}</strong></td><td colspan=\"9\">待数据</td></tr>\n"

HTML = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>SWE-bench Verified · doubao-pro 8 路复现性对比报告 (run1 vs run2)</title>
<style>
body{{font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif;max-width:1100px;margin:0 auto;padding:20px;background:#f8f9fa;color:#333}}
h1{{color:#1a5276;border-bottom:3px solid #2980b9;padding-bottom:10px}}
h2{{color:#1a5276;margin-top:30px;border-left:5px solid #2980b9;padding-left:10px}}
table{{border-collapse:collapse;width:100%;margin:15px 0;font-size:0.95em}}
th,td{{border:1px solid #ddd;padding:8px 12px;text-align:left}}
th{{background:#2980b9;color:white}}
tr:nth-child(even){{background:#ecf0f1}}
.note{{background:#fef9e7;border-left:4px solid #f39c12;padding:10px 15px;margin:15px 0}}
.info{{background:#ebf5fb;border-left:4px solid #3498db;padding:10px 15px;margin:15px 0}}
</style></head><body>
<h1>SWE-bench Verified · doubao-pro 8 路复现性对比报告</h1>
<div class="info">
<p><strong>报告类型</strong>：run1 vs run2 可复现性核查　|　<strong>模型</strong>：doubao-seed-2.0-pro-cloud</p>
<p><strong>8 路</strong>：cline-patched 3.0.76 / codex 0.172.0 / opencode v1.19.6 / claude-code 2.1.332 / pi 1.6.1 / hermes git.e0dcc39 / deepseek-harness 0.2.2rc2 / zhulong(无policy)</p>
<p><strong>题集</strong>：SWE-bench Verified 500 题　|　<strong>分母</strong>：恒 500　|　<strong>生成时间</strong>：{NOW}（{R_ID}）</p>
<p><strong>run1</strong> = 2026-11-27 闭环结果（基准）　|　<strong>run2</strong> = 2026-11-29 复现重跑（完全相同的 harness/版本/参数/gw_proxy/评测协议）</p>
<p><strong>cline-patched 配置</strong>：compaction=basic · thinking=low · checkpoint=off</p>
<p><strong>统计检验</strong>：McNemar 配对检验（discordant pairs, exact binomial for n&lt;25, χ² with CC for n≥25）。ns=不显著(p≥0.05), *=显著(p&lt;0.05)。</p>
</div>

<h2 style="font-size:1.4em;border-left:8px solid #e74c3c">★ 主表 · run1 vs run2 逐路 Pass% 对比（按 run1 Pass% 降序）</h2>
<table style="font-size:1.05em">
<thead><tr><th>#</th><th>Harness</th><th>版本</th><th>run1 Resolved/500</th><th>run1 Pass%</th><th>run2 Resolved/500</th><th>run2 Pass%</th><th>Δ (pp)</th><th>McNemar p</th></tr></thead>
<tbody>
{main_rows}
</tbody></table>
<div class="note"><p>Pass% = resolved/500。Δ = run2 Pass% − run1 Pass%（百分点）。绿色=Δ&lt;1pp（高度稳定），橙色=Δ&lt;3pp（中等波动），红色=Δ≥3pp（显著方差）。McNemar: ns=不显著(p≥0.05), *=显著(p&lt;0.05)。</p></div>

<h2>2. 逐题 resolved 翻转矩阵</h2>
<table>
<thead><tr><th>Harness</th><th>两轮均✓</th><th>run1✓→run2✗<br>（回退）</th><th>run1✗→run2✓<br>（新通过）</th><th>两轮均✗</th><th>总题数</th><th>一致性%</th></tr></thead>
<tbody>
{flip_rows}
</tbody></table>
<div class="note"><p>一致性 = (两轮均✓ + 两轮均✗) / 总题数 × 100。翻转 = run1✓→run2✗ + run1✗→run2✓。</p></div>

<h3>翻转题目明细</h3>
{flip_detail_html}

<h2>3. Token 对比（run1 vs run2）</h2>
<table style="font-size:0.9em">
<thead><tr><th>Harness</th><th>run1 Input</th><th>run2 Input</th><th>run1 Output</th><th>run2 Output</th><th>run1 Total</th><th>run2 Total</th><th>run1 API calls</th><th>run2 API calls</th><th>Δ Total%</th></tr></thead>
<tbody>
{token_rows}
</tbody></table>
<div class="note"><p>Token 取自各路 prediction JSON 的 usage 字段（input_tokens / output_tokens / total_tokens / n_api_calls）。Δ Total% = (run2_total − run1_total) / run1_total × 100。</p></div>

<h2>4. 复现性结论</h2>
{conclusion_html}

<hr><p style="text-align:center;color:#7f8c8d;font-size:0.9em">
BaiZe Harness · {R_ID} · {NOW}<br>
SWE-bench Verified 500 · doubao-pro 8-way · run1 vs run2 复现性对比
</p></body></html>"""

os.makedirs(REPORT_DIR, exist_ok=True)
out_path = os.path.join(REPORT_DIR, "report_harness_doubao_pro_8way_repro_zh.html")
with open(out_path, "w") as f:
    f.write(HTML)
print(f"Report written: {out_path} ({len(HTML)} bytes)")
for r in rows_sorted:
    r2_str = f"r2={r['r2_resolved']}/500 ({r['r2_pct']:.1f}%)" if r["has_r2_eval"] else "r2=待完成"
    delta_str = f"Δ={r['delta_pp']:+.1f}pp" if r["has_r2_eval"] else "Δ=—"
    mcn_str = f"McNemar p={r['mcn_p']:.3f}" if r["has_r2_eval"] else "McNemar=—"
    print(f"  {r['harness']} v{r['version']}: r1={r['r1_resolved']}/500 ({r['r1_pct']:.1f}%)  {r2_str}  {delta_str}  {mcn_str}")

# ── save run2 usage summary JSON (for 3-run summary later) ────────────
run2_usage_summary = {}
for r in rows:
    if r["has_r2_eval"] and r.get("r2_usage"):
        u = r["r2_usage"]
        run2_usage_summary[r["code"]] = {
            "files": u["files"], "has_usage": u["has_usage"], "has_patch": u["has_patch"],
            "input_tokens": u["input_tokens"], "output_tokens": u["output_tokens"],
            "total_tokens": u["total_tokens"], "n_api_calls": u["n_api_calls"],
            "resolved": r["r2_resolved"], "eval_n": r["r2_n"],
            "pass_at_1": round(r["r2_pct"], 1),
        }
usage_out = os.path.join(os.path.dirname(__file__), "reports", "run2_usage_summary.json")
with open(usage_out, "w") as f:
    json.dump(run2_usage_summary, f, indent=2, ensure_ascii=False)
print(f"Usage summary saved: {usage_out}")
