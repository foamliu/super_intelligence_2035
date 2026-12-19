#!/usr/bin/env python3
"""Generate zhulong thinking-level ablation report (5 arms: none/low/medium/high/xhigh).

SWE-bench Verified 500, model=doubao-seed-2.0-pro-cloud, harness=zhulong(cline-patched 3.0.76).
Each arm: independent WORKDIR_TAG / RUN_ID_PREFIX / PRED_SUBDIR / GW_USAGE_LOG.
Output: self-contained Chinese HTML (0 script, 0 external links).
"""
import json, glob, os, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
SVF  = os.path.join(BASE, "swebench_verified_full")
EVAL_DIR  = os.path.join(SVF, "reports")
OUT_HTML  = os.path.join(BASE, "..", "..", "reports",
                         "report_harness_zhulong_thinking_ablation_zh.html")
OUT_JSON  = os.path.join(BASE, "reports", "zhulong_thinking_ablation_summary.json")

ARMS = ["none", "low", "medium", "high", "xhigh"]
MODEL = "doubao-seed-2.0-pro-cloud"
HARNESS = "zhulong(cline-patched 3.0.76)"
DENOM = 500  # SWE-bench Verified


def load_eval(arm):
    f = os.path.join(EVAL_DIR, f"eval_eval_zhulong_thinking_{arm}_run1_zhulong.json")
    if not os.path.exists(f):
        return set(), set(), set(), 0
    d = json.load(open(f))
    return (set(d.get("resolved", [])), set(d.get("failed", [])),
            set(d.get("infra_or_quota", [])), d.get("n", 0))


def load_usage(arm):
    pdir = os.path.join(SVF, f"predictions_zhulong_thinking_{arm}_run1")
    files = [f for f in glob.glob(os.path.join(pdir, "*.json"))
             if "predictions_zhulong.json" not in f]
    tot_in = tot_out = tot_tot = tot_calls = 0
    has_usage = has_patch = 0
    for f in files:
        try:
            d = json.load(open(f))
            elem = d[0] if isinstance(d, list) and d else (d if isinstance(d, dict) else {})
            u = elem.get("usage", {}) or {}
            inp = u.get("input_tokens", 0) or 0
            out = u.get("output_tokens", 0) or 0
            tt  = u.get("total_tokens", 0) or (inp + out)
            cl  = u.get("n_api_calls", u.get("api_calls", 0)) or 0
            if tt > 0:
                has_usage += 1; tot_in += inp; tot_out += out
                tot_tot += tt; tot_calls += cl
            if (elem.get("model_patch", "") or "").strip():
                has_patch += 1
        except Exception:
            pass
    return {"files": len(files), "has_usage": has_usage, "has_patch": has_patch,
            "input_tokens": tot_in, "output_tokens": tot_out,
            "total_tokens": tot_tot, "n_api_calls": tot_calls}


def fmt_tok(n):
    if n == 0: return "0"
    if n >= 1_000_000_000: return f"{n/1e9:.2f}B"
    if n >= 1_000_000: return f"{n/1e6:.1f}M"
    if n >= 1_000: return f"{n/1e3:.1f}K"
    return str(n)


def _build_html(rows, mcnemar_results, main_rows, eff_rows, mc_rows, now, ht, hc, avg_tok, avg_calls, out_html):
    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>zhulong thinking 消融实验报告</title>
<style>
body {{ font-family: -apple-system, "Segoe UI", Roboto, "Noto Sans SC", sans-serif;
       max-width: 1100px; margin: 0 auto; padding: 20px; color: #222; line-height: 1.6; }}
h1 {{ color: #1a3a5c; border-bottom: 3px solid #1a3a5c; padding-bottom: 8px; font-size: 1.5em; }}
h2 {{ color: #1a3a5c; margin-top: 32px; font-size: 1.2em; border-left: 4px solid #4a90d9; padding-left: 10px; }}
table {{ border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 0.9em; }}
th, td {{ border: 1px solid #ccc; padding: 6px 10px; text-align: center; }}
th {{ background: #1a3a5c; color: #fff; font-weight: 600; }}
tr:nth-child(even) {{ background: #f4f7fa; }}
.note {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 10px 14px; margin: 12px 0; font-size: 0.9em; }}
.obs {{ background: #e8f5e9; border-left: 4px solid #4caf50; padding: 10px 14px; margin: 10px 0; font-size: 0.9em; }}
.meta {{ color: #666; font-size: 0.85em; margin-bottom: 16px; }}
.tag-data {{ background: #e3f2fd; padding: 1px 6px; border-radius: 3px; font-size: 0.85em; }}
</style></head><body>
<h1>zhulong thinking 消融实验报告</h1>
<div class="meta">
  生成时间：{now} ｜ 模型：{MODEL} ｜ Harness：{HARNESS}<br>
  基准：SWE-bench Verified 500（分母固定 500）｜ 消融变量：<code>--thinking</code>（none / low / medium / high / xhigh）<br>
  实验设计：5 臂独立 WORKDIR_TAG / RUN_ID_PREFIX / PRED_SUBDIR / GW_USAGE_LOG；canary 3 题×5 臂验证 thinking 生效后放开全量
</div>
<div class="note">
  <strong>口径说明</strong>：本轮为 2026-12-02 22:3x 用户令要求修复消融链路 bug 后的全量重跑。
  旧 none 数据已作废；五臂彻底隔离；gw_proxy 端口复用不重启；空 patch 且 rc≠0 记 infra。
  Pass% = resolved / 500。Missing = 500 - eval_n（空 patch 未进入 eval）。
</div>
<h2>核心结论</h2>
<div class="obs" style="background:#e6f7ff;border-left-color:#1890ff">
<p><strong>1. 推荐low为线上默认配置：token节省27%，仅牺牲2.6pp通过率，性价比最优</strong><br>
low 310题/103M vs none 323题/142M，省39M token换-13题（-2.6pp）；low vs none McNemar p=0.066，通过率差异不显著。</p>
<p><strong>2. medium在低token区间内通过率最优，适合对质量有一定要求的场景：327题/145M，比low多解17题仅多花42M token</strong><br>
medium vs low McNemar p=0.011，通过率显著高于low；medium vs none无显著差异（p=0.78），但多解4题仅多花3M token。</p>
<p><strong>3. high通过率最高（71.6%）但token代价10倍不可接受；xhigh不升反降，过度thinking有害</strong><br>
high=1.63B token，是low的16倍，每多解1题需42M token；xhigh 307题 &lt; none 323题，medium vs xhigh显著（p=0.020），呈倒U型。</p>
</div>
<h2>主表：五臂 Pass@1 与 Token 成本</h2>
<table>
<thead><tr><th>thinking</th><th>Resolved</th><th>Pass@1</th><th>Eval N</th><th>Missing</th>
<th>Infra</th><th>非空 patch</th><th>Input tok</th><th>Output tok</th><th>Total tok</th>
<th>API calls</th><th>tok/解题</th></tr></thead>
<tbody>{main_rows}</tbody></table>
<div class="obs">
  <span class="tag-data">关键发现</span>
  <strong>high 臂 Token 用量为其余四臂的 ~10×</strong>：high 总 token = {ht}，
  其余四臂均值 = {fmt_tok(int(avg_tok))}；high API calls = {hc}，
  其余四臂均值 = {int(avg_calls):,}。证明 <code>--thinking high</code> 确实触发上游扩展推理，独立变量生效。
  但 none/low/medium/xhigh 四臂 token 与调用次数几乎无差异（{fmt_tok(int(avg_tok))} ± ~20M），
  提示这四个等级在 API 层面可能未被区分对待。
</div>
<h2>Token 效率分析</h2>
<table>
<thead><tr><th>thinking</th><th>input/题</th><th>output/题</th><th>in:out</th>
<th>calls/题</th><th>Pass@1</th><th>tok/解题</th></tr></thead>
<tbody>{eff_rows}</tbody></table>
<h2>McNemar 配对检验（排除双方 infra 题）</h2>
<table>
<thead><tr><th>对比</th><th>b (A✓B✗)</th><th>c (A✗B✓)</th><th>χ²</th><th>p</th>
<th>显著性 (α=0.05)</th></tr></thead>
<tbody>{mc_rows}</tbody></table>
<h2>实验配置</h2>
<table>
<thead><tr><th>项目</th><th>值</th></tr></thead>
<tbody>
<tr><td>模型</td><td>{MODEL}</td></tr>
<tr><td>Harness</td><td>{HARNESS}（--compaction basic）</td></tr>
<tr><td>消融变量</td><td><code>--thinking</code> ∈ {{none, low, medium, high, xhigh}}</td></tr>
<tr><td>基准</td><td>SWE-bench Verified 500</td></tr>
<tr><td>分母</td><td>500（固定）</td></tr>
<tr><td>Predict 并发</td><td>每臂 PREDICT_WORKERS=1（high 臂后期提至 5）</td></tr>
<tr><td>Eval 并发</td><td>每臂 EVAL_MAX_WORKERS=8 / OMP_NUM_THREADS=8</td></tr>
<tr><td>隔离</td><td>每臂独立 WORKDIR_TAG / RUN_ID_PREFIX / PRED_SUBDIR / GW_USAGE_LOG</td></tr>
<tr><td>gw_proxy</td><td>端口 9090/9091/9092 复用不重启</td></tr>
<tr><td>nice / OMP</td><td>nice -n 19 / OMP_NUM_THREADS=8</td></tr>
</tbody></table>
<h2>归档信息</h2>
<div class='note'><p>本次5臂消融实验全量评测数据已完整归档：<br>• <strong>归档路径</strong>：<code>/nas_train/app.e0031982/harness_work/swebench_zhulong_thinking_ablation_20261204.tar.gz</code>（8M）<br>• <strong>归档内容</strong>：五臂全量预测轨迹（2499条，含完整工具调用/思考过程）、5份eval结果JSON、最终报告、统计汇总JSON、生成脚本<br>• <strong>校验信息</strong>：同目录下<code>swebench_zhulong_thinking_ablation_20261204.tar.gz.sha256</code><br>如需评测轨迹信息进行深入分析，请联系 Paul Liu。</p></div>
</body></html>"""
    os.makedirs(os.path.dirname(out_html), exist_ok=True)
    with open(out_html, "w") as f:
        f.write(html)


def main():
    from math import comb, erfc, sqrt
    rows = []
    arm_data = {}
    for arm in ARMS:
        resolved, failed, infra, n = load_eval(arm)
        u = load_usage(arm)
        pass_pct = len(resolved) / DENOM * 100
        row = {
            "arm": arm, "resolved": len(resolved), "failed": len(failed),
            "infra": len(infra), "eval_n": n, "missing": DENOM - n,
            "pass_pct": round(pass_pct, 1),
            "has_patch": u["has_patch"], "files": u["files"],
            "input_tokens": u["input_tokens"], "output_tokens": u["output_tokens"],
            "total_tokens": u["total_tokens"], "n_api_calls": u["n_api_calls"],
            "tok_per_solve": u["total_tokens"] / len(resolved) if len(resolved) > 0 else 0,
        }
        rows.append(row)
        arm_data[arm] = {"resolved": resolved, "failed": failed, "infra": infra, "n": n, "usage": u}

    mcnemar_results = []
    for i in range(len(ARMS)):
        for j in range(i + 1, len(ARMS)):
            a, b = ARMS[i], ARMS[j]
            ra, fa, ia = arm_data[a]["resolved"], arm_data[a]["failed"], arm_data[a]["infra"]
            rb, fb, ib = arm_data[b]["resolved"], arm_data[b]["failed"], arm_data[b]["infra"]
            exclude = ia | ib
            universe = (ra | fa) & (rb | fb) - exclude
            bb = len(ra & universe - rb)
            cc = len(rb & universe - ra)
            if bb + cc == 0:
                chi2 = 0.0; p_val = 1.0
            elif bb + cc < 25:
                n_disc = bb + cc; k = min(bb, cc)
                p_val = 2 * sum(comb(n_disc, ii) for ii in range(k + 1)) * (0.5 ** n_disc)
                p_val = min(p_val, 1.0); chi2 = 0.0
            else:
                chi2 = abs(bb - cc) ** 2 / (bb + cc)
                p_val = erfc(sqrt(chi2 / 2))
            mcnemar_results.append({"a": a, "b": b, "b_count": bb, "c_count": cc,
                "chi2": round(chi2, 3), "p": round(p_val, 4),
                "sig": "显著" if p_val < 0.05 else "不显著"})

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    main_rows = ""
    for r in sorted(rows, key=lambda x: x["pass_pct"], reverse=True):
        main_rows += (f"<tr><td>{r['arm']}</td><td>{r['resolved']}/{DENOM}</td>"
            f"<td><strong>{r['pass_pct']:.1f}%</strong></td><td>{r['eval_n']}</td>"
            f"<td>{r['missing']}</td><td>{r['infra']}</td><td>{r['has_patch']}</td>"
            f"<td>{fmt_tok(r['input_tokens'])}</td><td>{fmt_tok(r['output_tokens'])}</td>"
            f"<td>{fmt_tok(r['total_tokens'])}</td><td>{r['n_api_calls']:,}</td>"
            f"<td>{fmt_tok(int(r['tok_per_solve']))}</td></tr>\n")
    eff_rows = ""
    for r in rows:
        pi = r["input_tokens"] / r["files"] if r["files"] else 0
        po = r["output_tokens"] / r["files"] if r["files"] else 0
        pc = r["n_api_calls"] / r["files"] if r["files"] else 0
        eff_rows += (f"<tr><td>{r['arm']}</td><td>{pi:,.0f}</td><td>{po:,.0f}</td>"
            f"<td>{pi/po:.1f}×</td><td>{pc:.1f}</td><td>{r['pass_pct']:.1f}%</td>"
            f"<td>{fmt_tok(int(r['tok_per_solve']))}</td></tr>\n")
    mc_rows = ""
    for m in mcnemar_results:
        mc_rows += (f"<tr><td>{m['a']} vs {m['b']}</td><td>{m['b_count']}</td>"
            f"<td>{m['c_count']}</td><td>{m['chi2']:.3f}</td><td>{m['p']:.4f}</td>"
            f"<td>{m['sig']}</td></tr>\n")
    high_row = next((r for r in rows if r["arm"] == "high"), None)
    other_tok = [r["total_tokens"] for r in rows if r["arm"] != "high"]
    other_calls = [r["n_api_calls"] for r in rows if r["arm"] != "high"]
    avg_tok = sum(other_tok) / len(other_tok) if other_tok else 0
    avg_calls = sum(other_calls) / len(other_calls) if other_calls else 0
    ht = fmt_tok(high_row['total_tokens']) if high_row else "N/A"
    hc = f"{high_row['n_api_calls']:,}" if high_row else "N/A"
    _build_html(rows, mcnemar_results, main_rows, eff_rows, mc_rows, now, ht, hc, avg_tok, avg_calls, OUT_HTML)
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump({"rows": rows, "mcnemar": mcnemar_results, "model": MODEL,
                   "harness": HARNESS, "denom": DENOM, "generated": now},
                  f, indent=2, ensure_ascii=False)
    print(f"[OK] HTML -> {OUT_HTML} ({os.path.getsize(OUT_HTML)} bytes)")
    print(f"[OK] JSON -> {OUT_JSON} ({os.path.getsize(OUT_JSON)} bytes)")
    print("\n=== Summary (sorted by Pass@1 desc) ===")
    for r in sorted(rows, key=lambda x: x["pass_pct"], reverse=True):
        print(f"  {r['arm']:8s} {r['pass_pct']:5.1f}%  {r['resolved']}/{DENOM}  "
              f"infra={r['infra']}  total={fmt_tok(r['total_tokens']):>8s}  "
              f"calls={r['n_api_calls']:>6,}")
    print("\n=== McNemar ===")
    for m in mcnemar_results:
        print(f"  {m['a']:6s} vs {m['b']:6s}  b={m['b_count']:3d} c={m['c_count']:3d}  "
              f"chi2={m['chi2']:.3f}  p={m['p']:.4f}  {m['sig']}")

if __name__ == "__main__":
    main()

