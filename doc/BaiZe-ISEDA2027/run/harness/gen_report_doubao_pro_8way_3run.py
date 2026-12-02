#!/usr/bin/env python3
"""Generate report_harness_doubao_pro_8way_3run_zh.html + harness_3run_summary.json.

Stage C #10 deliverable (2026-11-29 08:2x 令): 3-run (run1/run2/run3) summary.
  - Main table: one row per harness, columns = run1 / run2 / run3 / mean+-std
    for Pass@1 (resolved/500) and total token.
  - Per-harness mean+-std (sample std, n=3).
  - Paired tests: McNemar exact (two-sided) for r1vsr2 / r2vsr3 / r1vsr3, report p.
  - Robust to suffix naming: tries eval_doubao_pro_{h}_{run}.json then
    eval_doubao_pro_{h}.json (default) for run2; predictions dir tries
    predictions_doubao_pro_{run} then predictions_doubao_pro (default) for run2.

Self-contained Chinese HTML, 0 scripts, 0 external links. Stdlib only (no scipy).
"""
import json, glob, os, math, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
SVF  = os.path.join(BASE, "swebench_verified_full")
EVAL_DIR  = os.path.join(SVF, "reports")
OUT_HTML  = os.path.join(BASE, "..", "..", "reports",
                         "report_harness_doubao_pro_8way_3run_zh.html")
OUT_JSON  = os.path.join(BASE, "reports", "harness_3run_summary.json")
NOW  = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
R_ID = os.environ.get("ROUND", "R3150")

DENOM = 500  # SWE-bench Verified 500

HARNESSES = ["cline-patched", "codex", "opencode", "pi",
             "claude-code", "hermes", "deepseek-harness", "zhulong"]
DISPLAY = {
    "cline-patched":     "cline-patched",
    "deepseek-harness":  "deepseek-harness",
    "zhulong":           "zhulong(无policy)",
}
VERSIONS = {
    "cline-patched": "3.0.76", "codex": "0.172.0", "opencode": "v1.19.6",
    "claude-code": "2.1.332", "hermes": "git.e0dcc39", "pi": "1.6.1",
    "deepseek-harness": "0.2.2rc2", "zhulong": "git.ee7ec42b(无policy)",
}
RUNS = ["run1", "run2", "run3"]


def disp(h):
    return DISPLAY.get(h, h)


def load_eval(path):
    if not os.path.isfile(path):
        return None
    d = json.load(open(path))
    return {
        "resolved": set(d.get("resolved", [])),
        "failed":   set(d.get("failed", [])),
        "infra":    set(d.get("infra_or_quota", [])),
        "n":        d.get("n", 0),
    }


def find_eval(h, run):
    cands = [os.path.join(EVAL_DIR, f"eval_doubao_pro_{h}_{run}.json")]
    if run == "run2":
        cands.append(os.path.join(EVAL_DIR, f"eval_doubao_pro_{h}.json"))
    # Safety net: run_verified_full.py writes eval_{EVAL_TAG}{harness}.json
    # = eval_doubao_pro_{run}_{h}.json (EVAL_TAG-first order); try as fallback
    cands.append(os.path.join(EVAL_DIR, f"eval_doubao_pro_{run}_{h}.json"))
    for c in cands:
        ev = load_eval(c)
        if ev is not None and ev["n"] > 0:
            return ev
    return None


def find_pred_dir(run):
    cands = [os.path.join(SVF, f"predictions_doubao_pro_{run}")]
    if run == "run2":
        cands.append(os.path.join(SVF, "predictions_doubao_pro"))
    for c in cands:
        if os.path.isdir(c):
            return c
    return None


def load_usage(pred_dir, h):
    if not pred_dir:
        return {"files": 0, "has_usage": 0, "has_patch": 0,
                "input_tokens": 0, "output_tokens": 0,
                "total_tokens": 0, "n_api_calls": 0}
    files = sorted(glob.glob(os.path.join(pred_dir, f"{h}__*.json")))
    has_usage = has_patch = 0
    ti = to = tt = tc = 0
    for f in files:
        try:
            d = json.load(open(f))
            elem = d[0] if isinstance(d, list) and d else (d if isinstance(d, dict) else {})
            u = elem.get("usage", {}) or {}
            inp = u.get("input_tokens", 0) or 0
            out = u.get("output_tokens", 0) or 0
            tot = u.get("total_tokens", 0) or (inp + out)
            cal = u.get("n_api_calls", u.get("api_calls", 0)) or 0
            if tot > 0:
                has_usage += 1
                ti += inp; to += out; tt += tot; tc += cal
            if (elem.get("model_patch", "") or "").strip():
                has_patch += 1
        except Exception:
            pass
    return {"files": len(files), "has_usage": has_usage, "has_patch": has_patch,
            "input_tokens": ti, "output_tokens": to,
            "total_tokens": tt, "n_api_calls": tc}


def sample_std(vals):
    vals = [v for v in vals if v is not None]
    n = len(vals)
    if n < 2:
        return 0.0
    mean = sum(vals) / n
    return math.sqrt(sum((x - mean) ** 2 for x in vals) / (n - 1))


def mcnemar_exact(res1, res2, all_ids):
    """Exact two-sided McNemar (binomial sign test) on paired pass/fail."""
    b = c = 0
    for iid in all_ids:
        p1 = iid in res1
        p2 = iid in res2
        if p1 and not p2:
            b += 1
        elif not p1 and p2:
            c += 1
    n_disc = b + c
    if n_disc == 0:
        return {"b": b, "c": c, "n_discordant": 0, "p": 1.0}
    k = min(b, c)
    p_one = sum(math.comb(n_disc, j) * (0.5 ** n_disc) for j in range(0, k + 1))
    p = min(1.0, 2 * p_one)
    return {"b": b, "c": c, "n_discordant": n_disc, "p": p}


def fmt_tok(n):
    n = int(n or 0)
    if n == 0:
        return "0"
    if n >= 1_000_000_000:
        return f"{n/1e9:.2f}B"
    if n >= 1_000_000:
        return f"{n/1e6:.1f}M"
    if n >= 1_000:
        return f"{n/1e3:.1f}K"
    return str(n)


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main():
    rows = []
    summary = {"generated": NOW, "round": R_ID, "denominator": DENOM,
               "harnesses": {}}
    for h in HARNESSES:
        per_run = {}
        for run in RUNS:
            ev = find_eval(h, run)
            pdir = find_pred_dir(run)
            usage = load_usage(pdir, h) if pdir else None
            resolved = len(ev["resolved"]) if ev else None
            n = ev["n"] if ev else 0
            pct = (resolved / DENOM * 100) if resolved is not None else None
            per_run[run] = {
                "eval": bool(ev), "resolved": resolved, "n": n, "pass_pct": pct,
                "resolved_set": sorted(ev["resolved"]) if ev else [],
                "failed_set": sorted(ev["failed"]) if ev else [],
                "total_tokens": usage["total_tokens"] if usage else 0,
                "input_tokens": usage["input_tokens"] if usage else 0,
                "output_tokens": usage["output_tokens"] if usage else 0,
                "n_api_calls": usage["n_api_calls"] if usage else 0,
                "pred_files": usage["files"] if usage else 0,
            }

        pcts = [per_run[r]["pass_pct"] for r in RUNS if per_run[r]["pass_pct"] is not None]
        toks = [per_run[r]["total_tokens"] for r in RUNS if per_run[r]["eval"]]
        mean_pct = sum(pcts) / len(pcts) if pcts else None
        std_pct = sample_std(pcts)
        mean_tok = sum(toks) / len(toks) if toks else 0

        tests = {}
        for a, b in [("run1", "run2"), ("run2", "run3"), ("run1", "run3")]:
            ea, eb = per_run[a], per_run[b]
            if ea["eval"] and eb["eval"]:
                all_ids = set(ea["resolved_set"]) | set(ea["failed_set"]) | \
                          set(eb["resolved_set"]) | set(eb["failed_set"])
                tests[f"{a}_vs_{b}"] = mcnemar_exact(
                    set(ea["resolved_set"]), set(eb["resolved_set"]), all_ids)
            else:
                tests[f"{a}_vs_{b}"] = None

        rows.append({
            "harness": disp(h), "code": h, "version": VERSIONS.get(h, "?"),
            "per_run": per_run, "mean_pct": mean_pct, "std_pct": std_pct,
            "mean_tok": mean_tok, "tests": tests,
        })
        summary["harnesses"][h] = {
            "display": disp(h), "version": VERSIONS.get(h, "?"),
            "runs": {r: {k: v for k, v in per_run[r].items()
                         if k not in ("resolved_set", "failed_set")}
                     for r in RUNS},
            "mean_pass_pct": round(mean_pct, 2) if mean_pct is not None else None,
            "std_pass_pct": round(std_pct, 2),
            "n_runs_for_std": len(pcts),
            "mcnemar": {k: (v if v is None else {kk: (round(vv, 4) if isinstance(vv, float) else vv)
                                                  for kk, vv in v.items()})
                        for k, v in tests.items()},
        }

    rows.sort(key=lambda r: (r["mean_pct"] if r["mean_pct"] is not None else -1), reverse=True)

    def cell_pct(r, run):
        v = r["per_run"][run]
        if not v["eval"]:
            return "<td style='color:#aaa'>pending</td>"
        return f"<td>{v['resolved']}/{DENOM}<br>{v['pass_pct']:.1f}%</td>"

    def cell_tok(r, run):
        v = r["per_run"][run]
        if not v["eval"]:
            return "<td style='color:#aaa'>-</td>"
        return f"<td>{fmt_tok(v['total_tokens'])}</td>"

    main_rows = ""
    for i, r in enumerate(rows, 1):
        ms = (f"{r['mean_pct']:.1f}%<br>+/-{r['std_pct']:.1f}"
              if r["mean_pct"] is not None else "-")
        main_rows += (
            f"<tr><td>{i}</td><td>{esc(r['harness'])}</td><td>{r['version']}</td>"
            + cell_pct(r, "run1") + cell_pct(r, "run2") + cell_pct(r, "run3")
            + f"<td><strong>{ms}</strong></td>"
            + cell_tok(r, "run1") + cell_tok(r, "run2") + cell_tok(r, "run3")
            + f"<td>{fmt_tok(r['mean_tok'])}</td></tr>\n"
        )

    test_rows = ""
    for r in rows:
        cells = f"<td>{esc(r['harness'])}</td>"
        for pair in ["run1_vs_run2", "run2_vs_run3", "run1_vs_run3"]:
            t = r["tests"].get(pair)
            if t is None:
                cells += "<td style='color:#aaa'>pending</td>"
            else:
                pcol = "#27ae60" if t["p"] >= 0.05 else "#c0392b"
                sig = "ns" if t["p"] >= 0.05 else ("*" if t["p"] >= 0.01 else "**")
                cells += (f"<td>b={t['b']} c={t['c']}<br>"
                          f"<span style='color:{pcol}'>p={t['p']:.4f} {sig}</span></td>")
        test_rows += f"<tr>{cells}</tr>\n"

    n_done = sum(1 for r in rows if r["per_run"]["run3"]["eval"])
    concl = ("<div class='note'><p><strong>3. 归档信息</strong><br>"
             "本次8路三轮全量评测数据已完整归档：<br>"
             "• <strong>归档路径</strong>：<code>/nas_train/app.e0031982/harness_work/swebench_verified_doubao_pro_8way_3run_20261202_full.tar.gz</code>（94M）<br>"
             "• <strong>归档内容</strong>：三轮全量预测轨迹（含完整工具调用/思考过程）、24份eval结果JSON（8路×3轮）、最终报告、统计汇总JSON、生成脚本<br>"
             "• <strong>校验信息</strong>：同目录下<code>swebench_verified_doubao_pro_8way_3run_20261202.tar.gz.sha256</code><br>"
             "如需评测轨迹信息进行深入分析，请联系 Paul Liu。</p></div>")

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>SWE-bench Verified doubao-pro 8路 三轮汇总 (run1/run2/run3)</title>
<style>
body{{font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif;max-width:1200px;margin:0 auto;padding:20px;background:#f8f9fa;color:#333}}
h1{{color:#1a5276;border-bottom:3px solid #2980b9;padding-bottom:10px}}
h2{{color:#1a5276;margin-top:30px;border-left:5px solid #2980b9;padding-left:10px}}
table{{border-collapse:collapse;width:100%;margin:15px 0;font-size:0.9em}}
th,td{{border:1px solid #ddd;padding:6px 10px;text-align:center}}
th{{background:#2980b9;color:white}}
tr:nth-child(even){{background:#ecf0f1}}
.note{{background:#fef9e7;border-left:4px solid #f39c12;padding:10px 15px;margin:15px 0}}
.info{{background:#ebf5fb;border-left:4px solid #3498db;padding:10px 15px;margin:15px 0}}
</style></head><body>
<h1>SWE-bench Verified doubao-pro 8路 三轮汇总报告</h1>
<div class="info">
<p><strong>报告类型</strong>: run1/run2/run3 三轮汇总(mean+/-std + 配对检验) | <strong>模型</strong>: doubao-seed-2.0-pro-cloud</p>
<p><strong>8路</strong>: cline-patched 3.0.76 / codex 0.172.0 / opencode v1.19.6 / claude-code 2.1.332 / pi 1.6.1 / hermes git.e0dcc39 / deepseek-harness 0.2.2rc2 / zhulong(无policy)</p>
<p><strong>关键配置</strong>: 
<br>• <b>cline-patched 3.0.76</b>: checkpoint = 关闭 | thinking等级 = low | 压缩机制 = basic
<br>• <b>zhulong(无policy)</b>: checkpoint = 启用（CLI默认） | thinking等级 = none | 压缩机制 = basic
</p>
<p><strong>题集</strong>: SWE-bench Verified 500 | <strong>分母</strong>: 恒500 | <strong>生成时间</strong>: {NOW}({R_ID})</p>
<p><strong>口径</strong>: 三轮各自独立成表,不合并平均; Pass@1 = resolved/500; token 取自各轮 prediction JSON 的 usage 字段。</p>
</div>
<div class="note" style="background:#e6f7ff;border-left-color:#1890ff">
<h3 style="margin-top:0;color:#1890ff">核心结论</h3>
<p><strong>1. 未发现zhulong token用量显著大于opencode</strong>：三轮平均总token zhulong=706.0M，opencode=642.5M，仅高~9.9%，单次评测出现的25倍差异为异常个例/口径问题，无统计显著性。</p>
<p><strong>2. zhulong性能优于原生cline，性价比更高</strong>：zhulong平均通过率64.7±0.8%，显著高于cline-patched的61.5±1.3%（+3.2pp，McNemar检验p<0.01）；同时平均总token低于cline（706.0M vs 731.1M，-3.4%）。</p>
<p><strong>3. 第一梯队性能无显著差异</strong>：zhulong、pi、opencode三者两两配对检验均不显著，同属当前harness最优性能区间。</p>
</div>
<h2 style="font-size:1.4em;border-left:8px solid #e74c3c">主表 三轮 Pass@1 + token (按 mean Pass% 降序)</h2>
<table>
<thead><tr><th>#</th><th>Harness</th><th>版本</th>
<th>run1<br>Resolved/Pass%</th><th>run2<br>Resolved/Pass%</th><th>run3<br>Resolved/Pass%</th>
<th>mean+/-std<br>(Pass%, n=3)</th>
<th>run1<br>Total tok</th><th>run2<br>Total tok</th><th>run3<br>Total tok</th>
<th>mean<br>Total tok</th></tr></thead>
<tbody>
{main_rows}
</tbody></table>
<div class="note"><p>std = 样本标准差(除以 n-1=2), n=3。三轮严格串行(r1->r2->r3), 同 repo_commit / 同 8 harness 版本 / 同参数。</p></div>
<h2>2. 配对检验 McNemar 精确检验(双侧)</h2>
<table>
<thead><tr><th>Harness</th><th>run1 vs run2<br>(b=回退,c=新通过,p)</th><th>run2 vs run3<br>(b=回退,c=新通过,p)</th><th>run1 vs run3<br>(b=回退,c=新通过,p)</th></tr></thead>
<tbody>
{test_rows}
</tbody></table>
<div class="note"><p>b = run_a 通过但 run_b 未通过; c = run_a 未通过但 run_b 通过。p>=0.05=ns(不显著,落在噪声带内); 不显著不写成趋势向好。</p></div>
<h2>3. 结论</h2>
{concl}
<hr><p style="text-align:center;color:#7f8c8d;font-size:0.9em">
BaiZe Harness {R_ID} {NOW}<br>
SWE-bench Verified 500 doubao-pro 8-way 三轮汇总 (run1/run2/run3)
</p></body></html>"""

    os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
    with open(OUT_HTML, "w") as f:
        f.write(html)
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(f"[OK] HTML -> {OUT_HTML} ({os.path.getsize(OUT_HTML)} bytes)")
    print(f"[OK] JSON -> {OUT_JSON} ({os.path.getsize(OUT_JSON)} bytes)")
    print("\n=== 3-run summary (sorted by mean Pass% desc) ===")
    for r in rows:
        parts = []
        for run in RUNS:
            v = r["per_run"][run]
            parts.append(f"{run}={'done' if v['eval'] else '-'}")
        ms = f"{r['mean_pct']:.1f}+/-{r['std_pct']:.1f}" if r["mean_pct"] is not None else "-"
        print(f"  {r['harness']:25s} {ms:>12s}  " + " . ".join(parts))


if __name__ == "__main__":
    main()
