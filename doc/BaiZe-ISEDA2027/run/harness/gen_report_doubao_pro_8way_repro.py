#!/usr/bin/env python3
"""Generate report_harness_doubao_pro_8way_repro_zh.html — run1 vs run2 复现性对比报告.

Self-contained Chinese HTML, 0 scripts, 0 external links.
Reads:
  - run1 eval: eval_doubao_pro_{harness}_run1.json  (baseline, 11-27 闭环结果)
  - run2 eval: eval_doubao_pro_{harness}.json        (复现重跑结果)
Produces:
  - 逐路 run1 Pass% / run2 Pass% / Δ 对比表
  - 逐题 resolved 翻转矩阵 (run1✗→run2✓ / run1✓→run2✗ / 两轮均✓ / 两轮均✗)
  - 复现性结论
"""
import json, os, datetime

REPORT_DIR = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/reports"
EVAL_DIR   = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full/reports"
NOW  = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
R_ID = os.environ.get("ROUND", "R3100")

HARNESSES = [
    "cline-patched", "codex", "opencode", "claude-code",
    "pi", "hermes", "deepseek-harness", "zhulong",
]
DISPLAY = {
    "cline-patched":     "zhulong(cline-patched)",
    "deepseek-harness":  "deepseek",
    "zhulong":           "zhulong(no policy)",
}
VERSIONS = {
    "cline-patched":     "3.0.76",
    "codex":             "0.172.0",
    "opencode":          "v1.19.6",
    "claude-code":       "2.1.332",
    "pi":                "1.6.1",
    "hermes":            "v0.23.3+ (git.e0dcc39)",
    "deepseek-harness":  "0.2.2rc2",
    "zhulong":           "git.main (no policy)",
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
    rows.append({
        "harness":      disp(h),
        "code":         h,
        "version":      VERSIONS.get(h, "?"),
        "r1_resolved":  r1_resolved, "r1_n": r1_n, "r1_pct": r1_pct,
        "r2_resolved":  r2_resolved, "r2_n": r2_n, "r2_pct": r2_pct,
        "delta_pp":     delta_pp,
        "flip":         flip, "flip_detail": flip_detail,
        "has_r2_eval":  has_r2_eval,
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
    main_rows += (
        f"<tr><td>{i}</td><td><strong>{esc(r['harness'])}</strong></td>"
        f"<td>{esc(r['version'])}</td>"
        f"<td>{r['r1_resolved']}/500</td><td>{r['r1_pct']:.1f}%</td>"
        f"<td>{r2_cell}</td><td>{r2_pct_cell}</td>"
        f"<td style=\"{delta_color}\"><strong>{delta_cell}</strong></td></tr>\n"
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
    conclusion_html += (
        f"<div class=\"note\"><p><strong>总体复现性总结</strong>：</p><ul>"
        f"<li>8 路最大 |Δ| = <strong>{max_d:.1f}pp</strong>，平均 |Δ| = <strong>{avg_d:.1f}pp</strong></li>"
        f"<li>8 路合计翻转题数 = <strong>{all_flips}</strong> 题</li>"
        f"<li>SWE-bench Verified agent 评测的 run-to-run 噪声主要来自 LLM 采样随机性"
        f"（temperature&gt;0 时同一 prompt 产生不同 patch）及 infra 波动（quota/git fetch 超时等）。</li>"
        f"<li>判定标准：Δ&lt;1pp 且翻转≤5题=高度可复现；Δ&lt;3pp 且翻转≤15题=基本可复现；否则方差较大。</li>"
        f"</ul></div>\n"
    )
else:
    done_count = sum(1 for r in rows if r["has_r2_eval"])
    conclusion_html = f"<div class=\"note\"><p>run2 eval 尚未全部完成（{done_count}/8 路已有 eval）。待全部完成后将自动生成复现性结论。</p></div>\n"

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
<p><strong>8 路</strong>：cline 3.0.76 / codex 0.172.0 / opencode v1.19.6 / claude-code 2.1.332 / pi 1.6.1 / hermes git.e0dcc39 / deepseek-harness 0.2.2rc2 / zhulong(no policy)</p>
<p><strong>题集</strong>：SWE-bench Verified 500 题　|　<strong>分母</strong>：恒 500　|　<strong>生成时间</strong>：{NOW}（{R_ID}）</p>
<p><strong>run1</strong> = 2026-11-27 闭环结果（基准）　|　<strong>run2</strong> = 2026-11-29 复现重跑（完全相同的 harness/版本/参数/gw_proxy/评测协议）</p>
<p><strong>cline 配置</strong>：compaction=basic · thinking=low · checkpoint=off</p>
</div>

<h2 style="font-size:1.4em;border-left:8px solid #e74c3c">★ 主表 · run1 vs run2 逐路 Pass% 对比（按 run1 Pass% 降序）</h2>
<table style="font-size:1.05em">
<thead><tr><th>#</th><th>Harness</th><th>版本</th><th>run1 Resolved/500</th><th>run1 Pass%</th><th>run2 Resolved/500</th><th>run2 Pass%</th><th>Δ (pp)</th></tr></thead>
<tbody>
{main_rows}
</tbody></table>
<div class="note"><p>Pass% = resolved/500。Δ = run2 Pass% − run1 Pass%（百分点）。绿色=Δ&lt;1pp（高度稳定），橙色=Δ&lt;3pp（中等波动），红色=Δ≥3pp（显著方差）。</p></div>

<h2>2. 逐题 resolved 翻转矩阵</h2>
<table>
<thead><tr><th>Harness</th><th>两轮均✓</th><th>run1✓→run2✗<br>（回退）</th><th>run1✗→run2✓<br>（新通过）</th><th>两轮均✗</th><th>总题数</th><th>一致性%</th></tr></thead>
<tbody>
{flip_rows}
</tbody></table>
<div class="note"><p>一致性 = (两轮均✓ + 两轮均✗) / 总题数 × 100。翻转 = run1✓→run2✗ + run1✗→run2✓。</p></div>

<h3>翻转题目明细</h3>
{flip_detail_html}

<h2>3. 复现性结论</h2>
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
    print(f"  {r['harness']} v{r['version']}: r1={r['r1_resolved']}/500 ({r['r1_pct']:.1f}%)  {r2_str}  {delta_str}")
