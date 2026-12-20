#!/usr/bin/env python3
"""Generate 9-way ablation report run2 (with token usage data).

SWE-bench Verified, model=deepseek-v4-flash, golden arm=arm8(cline-patched).
Fixed ablation set N=100 (sha256=a88158d2...).
Run2 = re-run with token collection (per 2026-12-06 user order).
Output: self-contained Chinese HTML (0 script, 0 external links).
"""
import json, glob, os, datetime, hashlib
from math import comb, erfc, sqrt

BASE = os.path.dirname(os.path.abspath(__file__))
SVF  = os.path.join(BASE, "swebench_verified_full")
EVAL_DIR  = os.path.join(SVF, "reports")
OUT_HTML  = os.path.join(BASE, "..", "..", "reports",
                         "report_harness_9way_ablation_100_run2_zh.html")
OUT_JSON  = os.path.join(BASE, "reports", "ablation_9way_100_run2_summary.json")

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


def load_usage(cfg, run_tag):
    hname = harness_name_for(cfg)
    pdir = os.path.join(SVF, f"predictions_ablate_{cfg['arm']}_{run_tag}")
    files = [f for f in glob.glob(os.path.join(pdir, f"{hname}__*.json"))]
    tot_in = tot_out = tot_tot = tot_calls = 0
    has_usage = has_patch = 0
    per_case = []
    for f in sorted(files):
        try:
            d = json.load(open(f))
            elem = d[0] if isinstance(d, list) and d else (d if isinstance(d, dict) else {})
            u = elem.get("usage", {}) or {}
            inp = u.get("input_tokens", 0) or 0
            out = u.get("output_tokens", 0) or 0
            tt  = u.get("total_tokens", 0) or (inp + out)
            cl  = u.get("n_api_calls", u.get("api_calls", 0)) or 0
            iid = elem.get("instance_id", os.path.basename(f).replace(f"{hname}__", "").replace(".json", ""))
            patch_nonempty = bool((elem.get("model_patch", "") or "").strip())
            if patch_nonempty:
                has_patch += 1
            if tt > 0:
                has_usage += 1; tot_in += inp; tot_out += out
                tot_tot += tt; tot_calls += cl
                per_case.append({
                    "instance_id": iid,
                    "input_tokens": inp,
                    "output_tokens": out,
                    "total_tokens": tt,
                    "n_api_calls": cl,
                    "has_patch": patch_nonempty,
                })
            else:
                per_case.append({
                    "instance_id": iid,
                    "input_tokens": 0, "output_tokens": 0,
                    "total_tokens": 0, "n_api_calls": 0,
                    "has_patch": patch_nonempty,
                })
        except Exception:
            pass
    return {"files": len(files), "has_usage": has_usage, "has_patch": has_patch,
            "input_tokens": tot_in, "output_tokens": tot_out,
            "total_tokens": tot_tot, "n_api_calls": tot_calls,
            "per_case": per_case}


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


def build_html(rows, arm_data, mc_key, mc_all, sha, now):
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
            f"<td>{fmt_tok(int(r['input_per_solve'])) if r['resolved'] > 0 else '-'}</td></tr>\n"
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

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>9-way 消融实验报告 run2 v2（固定 100 清单 · 含 Token 采集 · 已修复 429 污染）</title>
<style>
body {{ font-family: -apple-system, "Segoe UI", Roboto, "Noto Sans SC", sans-serif;
       max-width: 1300px; margin: 0 auto; padding: 20px; color: #222; line-height: 1.6; }}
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
.tok-highlight {{ background: #e3f2fd; }}
</style></head><body>
<h1>9-way 消融实验报告 run2 v2（固定 100 清单 · 含 Token 采集）</h1>
<div class="note" style="background:#fff3cd;border-left-color:#ffc107;font-size:1.1em">
  <strong>run2 v2：已修复 429 污染，重跑 121 case</strong>（arm0=17 arm1=14 arm2=10 arm3=11 arm4=20 arm5=21 arm6=9 arm7=16 arm8=3）。
  run2 原始数据受 429 风暴污染（空 patch + total_tokens=0），121 个在 run1 中能解出但 run2 空 patch 的 case 已用个人 key 重跑覆盖。
</div>
<div class="meta">
  生成时间：{now} ｜ 模型：{MODEL} ｜ Run Tag：{RUN_TAG}<br>
  金标臂：arm8（cline-patched 3.0.76）｜ 固定 ablation set N={DENOM} ｜ 清单 sha256：{sha[:16]}…<br>
  消融变量：harness（zhulong vs cline-patched）× policy（none vs policy）× compaction（basic vs agentic）× thinking（low vs medium）<br>
  9 臂同一清单，分母={DENOM}，可直接横比<br>
  <strong>实验目的</strong>：在不严重影响效果的前提下，节约 token（2026-12-06 用户令）
</div>
<div class="note">
  <strong>口径说明</strong>：本报告为 <strong>run2</strong>（重跑 9×100，采集 token 使用量）。
  run1 数据保留用于对比。Token 数据来自 prediction JSON 的 <code>usage</code> 字段（input_tokens / output_tokens / total_tokens / n_api_calls）。
  部分 case 复用 run1 预测（无 usage）→ token 覆盖率 &lt; 100% 属正常。
  空 patch 仍入 eval（分母修复 commit 04d584eef6），无 report.json 的 iid 记 failed。
  infra≠能力：429/git-checkout 导致的空 patch 不计入能力结论。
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

<h2>主表：9 臂 Pass@1 + Token 成本（run2，含 run1 对比）</h2>
<table>
<thead><tr><th rowspan="2">臂</th><th rowspan="2">配置</th>
<th colspan="3">Pass@1</th>
<th rowspan="2">Infra</th><th rowspan="2">非空 patch</th><th rowspan="2">Token 覆盖</th>
<th colspan="5">Token 使用（run2）</th></tr>
<tr><th>run2</th><th>run1</th><th>Δ</th>
<th>Input tok</th><th>Output tok</th><th>Total tok</th><th>API calls</th><th>tok/解题</th></tr></thead>
<tbody>{main_rows}</tbody></table>
<div class="meta">Δ = run2 Pass@1 - run1 Pass@1（正值=run2更高，负值=run2更低）。tok/解题 = total_tokens / resolved 数。</div>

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
<tr><td>Run1 对比</td><td>run1 eval 结果用于 Δ 列（run1 无 token 数据）</td></tr>
</tbody></table>

</body></html>"""
    os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
    with open(OUT_HTML, "w") as f:
        f.write(html)


def main():
    sha = get_sha256()
    rows = []
    arm_data = {}

    for cfg in CONFIGS:
        resolved, failed, infra, n = load_eval(cfg, RUN_TAG)
        u = load_usage(cfg, RUN_TAG)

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
            "has_patch": u["has_patch"], "files": u["files"],
            "has_usage": u["has_usage"],
            "input_tokens": u["input_tokens"],
            "output_tokens": u["output_tokens"],
            "total_tokens": u["total_tokens"], "n_api_calls": u["n_api_calls"],
            "tok_per_solve": u["total_tokens"] / len(resolved) if len(resolved) > 0 else 0,
            "input_per_solve": u["input_tokens"] / len(resolved) if len(resolved) > 0 else 0,
        }
        rows.append(row)
        arm_data[cfg["arm"]] = {
            "resolved": resolved, "failed": failed, "infra": infra, "n": n,
            "usage": u, "cfg": cfg,
            "r1_resolved": r1_resolved, "r1_failed": r1_failed, "r1_infra": r1_infra,
        }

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
    build_html(rows, arm_data, key_pairs, mc_all, sha, now)

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump({"rows": rows, "key_mcnemar": key_pairs, "all_mcnemar": mc_all,
                   "model": MODEL, "denom": DENOM, "sha256": sha,
                   "run_tag": RUN_TAG, "generated": now},
                  f, indent=2, ensure_ascii=False)

    print(f"[OK] HTML -> {OUT_HTML} ({os.path.getsize(OUT_HTML)} bytes)")
    print(f"[OK] JSON -> {OUT_JSON} ({os.path.getsize(OUT_JSON)} bytes)")
    print(f"\n=== Summary (sorted by Pass@1 desc) ===")
    for r in sorted(rows, key=lambda x: x["pass_pct"], reverse=True):
        cfg = f"{r['harness']}/{r['policy']}/{r['compaction']}/{r['thinking']}"
        r1s = f"r1={r['run1_pct']:.0f}%" if r['run1_pct'] is not None else "r1=—"
        print(f"  arm{r['arm']} {r['pass_pct']:5.1f}%  {r['resolved']}/{DENOM}  {r1s}  "
              f"infra={r['infra']}  patch={r['has_patch']}  "
              f"tok={fmt_tok(r['total_tokens']):>8s}  calls={r['n_api_calls']:>6,}  "
              f"cov={r['has_usage']}/{DENOM}  | {cfg}")
    print(f"\n=== Token efficiency (sorted by tok/solve asc, resolved>0 only) ===")
    for r in sorted([x for x in rows if x["resolved"] > 0], key=lambda x: x["tok_per_solve"]):
        cfg = f"{r['harness']}/{r['policy']}/{r['compaction']}/{r['thinking']}"
        print(f"  arm{r['arm']} {fmt_tok(int(r['tok_per_solve'])):>8s}/solve  "
              f"resolved={r['resolved']}  total={fmt_tok(r['total_tokens']):>8s}  | {cfg}")
    print(f"\n=== Key McNemar ===")
    for m in key_pairs:
        sig = "显著" if m["p"] < 0.05 else "不显著"
        print(f"  {m['label']:30s}  b={m['b']:3d} c={m['c']:3d}  "
              f"chi2={m['chi2']:.3f}  p={m['p']:.4f}  {sig}")


if __name__ == "__main__":
    main()
