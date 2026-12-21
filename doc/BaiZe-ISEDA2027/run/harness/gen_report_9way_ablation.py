#!/usr/bin/env python3
"""Generate 9-way ablation report (9 arms x 100 fixed cases).

SWE-bench Verified, model=deepseek-v4-flash, golden arm=arm8(cline-patched).
Fixed ablation set N=100 (sha256=a88158d2...).
Output: self-contained Chinese HTML (0 script, 0 external links).
"""
import json, glob, os, datetime, hashlib
from math import comb, erfc, sqrt

BASE = os.path.dirname(os.path.abspath(__file__))
SVF  = os.path.join(BASE, "swebench_verified_full")
EVAL_DIR  = os.path.join(SVF, "reports")
OUT_HTML  = os.path.join(BASE, "..", "..", "reports",
                         "report_harness_9way_ablation_100_zh.html")
OUT_JSON  = os.path.join(BASE, "reports", "ablation_9way_100_summary.json")

MODEL = "deepseek-v4-flash"
DENOM = 100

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


def load_eval(cfg):
    hname = harness_name_for(cfg)
    f = os.path.join(EVAL_DIR, f"eval_ablate_{cfg['arm']}_run1_{hname}.json")
    if not os.path.exists(f):
        return set(), set(), set(), 0
    d = json.load(open(f))
    return (set(d.get("resolved", [])), set(d.get("failed", [])),
            set(d.get("infra_or_quota", [])), d.get("n", 0))


def load_usage(cfg):
    hname = harness_name_for(cfg)
    pdir = os.path.join(SVF, f"predictions_ablate_{cfg['arm']}_run1")
    files = [f for f in glob.glob(os.path.join(pdir, f"{hname}__*.json"))]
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


def mcnemar(resolved_a, failed_a, infra_a, resolved_b, failed_b, infra_b):
    exclude = infra_a | infra_b
    universe = (resolved_a | failed_a) & (resolved_b | failed_b) - exclude
    bb = len(resolved_a & universe - resolved_b)
    cc = len(resolved_b & universe - resolved_a)
    if bb + cc == 0:
        return 0, 0.0, 1.0, "不显著"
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
        main_rows += (
            f"<tr><td>arm{r['arm']}</td><td>{cfg_str}</td>"
            f"<td>{r['resolved']}/{DENOM}</td><td><strong>{r['pass_pct']:.0f}%</strong></td>"
            f"<td>{r['eval_n']}</td><td>{r['infra']}</td><td>{r['has_patch']}</td>"
            f"<td>{fmt_tok(r['total_tokens'])}</td><td>{r['n_api_calls']:,}</td>"
            f"<td>{fmt_tok(int(r['tok_per_solve'])) if r['resolved'] > 0 else '-'}</td></tr>\n"
        )

    mc_key_rows = ""
    for m in mc_key:
        sig = "显著" if m["p"] < 0.05 else "不显著"
        mc_key_rows += (
            f"<tr><td>{m['label']}</td><td>{m['b']}</td><td>{m['c']}</td>"
            f"<td>{m['chi2']:.3f}</td><td>{m['p']:.4f}</td><td>{sig}</td></tr>\n"
        )

    mc_all_rows = ""
    for m in mc_all:
        sig = "显著" if m["p"] < 0.05 else "不显著"
        mc_all_rows += (
            f"<tr><td>{m['label']}</td><td>{m['b']}</td><td>{m['c']}</td>"
            f"<td>{m['chi2']:.3f}</td><td>{m['p']:.4f}</td><td>{sig}</td></tr>\n"
        )

    best = max(rows, key=lambda x: x["pass_pct"])
    worst = min(rows, key=lambda x: x["pass_pct"])

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>9-way 消融实验报告（固定 100 清单）</title>
<style>
body {{ font-family: -apple-system, "Segoe UI", Roboto, "Noto Sans SC", sans-serif;
       max-width: 1200px; margin: 0 auto; padding: 20px; color: #222; line-height: 1.6; }}
h1 {{ color: #1a3a5c; border-bottom: 3px solid #1a3a5c; padding-bottom: 8px; font-size: 1.5em; }}
h2 {{ color: #1a3a5c; margin-top: 32px; font-size: 1.2em; border-left: 4px solid #4a90d9; padding-left: 10px; }}
h3 {{ color: #333; margin-top: 20px; font-size: 1.05em; }}
table {{ border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 0.88em; }}
th, td {{ border: 1px solid #ccc; padding: 5px 8px; text-align: center; }}
th {{ background: #1a3a5c; color: #fff; font-weight: 600; }}
tr:nth-child(even) {{ background: #f4f7fa; }}
.note {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 10px 14px; margin: 12px 0; font-size: 0.9em; }}
.obs {{ background: #e8f5e9; border-left: 4px solid #4caf50; padding: 10px 14px; margin: 10px 0; font-size: 0.9em; }}
.meta {{ color: #666; font-size: 0.85em; margin-bottom: 16px; }}
</style></head><body>
<h1>9-way 消融实验报告（固定 100 清单）</h1>
<div class="meta">
  生成时间：{now} ｜ 模型：{MODEL}<br>
  金标臂：arm8（cline-patched 3.0.76）｜ 固定 ablation set N={DENOM} ｜ 清单 sha256：{sha[:16]}…<br>
  消融变量：harness（zhulong vs cline-patched）× policy（none vs policy）× compaction（basic vs agentic）× thinking（low vs medium）<br>
  9 臂同一清单，分母={DENOM}，可直接横比
</div>
<div class="note">
  <strong>口径说明</strong>：金标清单取自 arm8（非空 patch 最多）触及的前 100 个 instance_id，
  9 臂统一跑此清单（<code>--ids-file</code>）。
  空 patch 仍入 eval（分母修复 commit 04d584eef6），无 report.json 的 iid 记 failed。
  infra≠能力：429/git-checkout 导致的空 patch 不计入能力结论。
</div>

<h2>核心结论</h2>
<div class="obs" style="background:#e6f7ff;border-left-color:#1890ff">
<p><strong>1. 最高通过率：arm{best['arm']} = {best['pass_pct']:.0f}%（{best['resolved']}/{DENOM}）</strong>
— 配置：{best['harness']}/{best['policy']}/{best['compaction']}/{best['thinking']}</p>
<p><strong>2. 最低通过率：arm{worst['arm']} = {worst['pass_pct']:.0f}%（{worst['resolved']}/{DENOM}）</strong>
— 配置：{worst['harness']}/{worst['policy']}/{worst['compaction']}/{worst['thinking']}</p>
<p><strong>3. 金标臂 arm8（cline-patched）= {next(r['pass_pct'] for r in rows if r['arm']==8):.0f}%</strong>
— 作为基准对照，其余 8 臂（zhulong 变体）与其比较可评估配置差异。</p>
</div>

<h2>主表：9 臂 Pass@1 与 Token 成本</h2>
<table>
<thead><tr><th>臂</th><th>配置（harness/policy/compaction/thinking）</th>
<th>Resolved</th><th>Pass@1</th><th>Eval N</th><th>Infra</th><th>非空 patch</th>
<th>Total tok</th><th>API calls</th><th>tok/解题</th></tr></thead>
<tbody>{main_rows}</tbody></table>

<h2>关键对比 McNemar 检验</h2>
<table>
<thead><tr><th>对比</th><th>b (A✓B✗)</th><th>c (A✗B✓)</th><th>χ²</th><th>p</th>
<th>显著性 (α=0.05)</th></tr></thead>
<tbody>{mc_key_rows}</tbody></table>

<h2>全配对 McNemar 检验（36 对）</h2>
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
<tr><td>gw_proxy</td><td>9090（loop）/ 9100（9 臂共用）</td></tr>
<tr><td>429 限流</td><td>上游 per-key ~8.7%（非共享代理自拥塞）</td></tr>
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
        resolved, failed, infra, n = load_eval(cfg)
        u = load_usage(cfg)
        pass_pct = len(resolved) / DENOM * 100
        row = {
            "arm": cfg["arm"], "harness": cfg["harness"], "policy": cfg["policy"],
            "compaction": cfg["compaction"], "thinking": cfg["thinking"],
            "resolved": len(resolved), "failed": len(failed),
            "infra": len(infra), "eval_n": n,
            "pass_pct": round(pass_pct, 1),
            "has_patch": u["has_patch"], "files": u["files"],
            "total_tokens": u["total_tokens"], "n_api_calls": u["n_api_calls"],
            "tok_per_solve": u["total_tokens"] / len(resolved) if len(resolved) > 0 else 0,
        }
        rows.append(row)
        arm_data[cfg["arm"]] = {
            "resolved": resolved, "failed": failed, "infra": infra, "n": n, "usage": u, "cfg": cfg
        }

    # Key comparisons: each zhulong arm vs arm8 (golden), plus policy/compaction/thinking pairs
    key_pairs = []
    for i in range(8):
        a = arm_data[i]; b = arm_data[8]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                   b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{i} vs arm8", "b": bb, "c": cc, "chi2": chi2, "p": p})

    # Policy effect: arm0 vs arm4, arm1 vs arm5, arm2 vs arm6, arm3 vs arm7
    for a_i, b_i in [(0,4),(1,5),(2,6),(3,7)]:
        a = arm_data[a_i]; b = arm_data[b_i]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                   b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{a_i} vs arm{b_i} (policy)", "b": bb, "c": cc, "chi2": chi2, "p": p})

    # Compaction effect: arm0 vs arm2, arm1 vs arm3, arm4 vs arm6, arm5 vs arm7
    for a_i, b_i in [(0,2),(1,3),(4,6),(5,7)]:
        a = arm_data[a_i]; b = arm_data[b_i]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                   b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{a_i} vs arm{b_i} (compaction)", "b": bb, "c": cc, "chi2": chi2, "p": p})

    # Thinking effect: arm0 vs arm1, arm2 vs arm3, arm4 vs arm5, arm6 vs arm7
    for a_i, b_i in [(0,1),(2,3),(4,5),(6,7)]:
        a = arm_data[a_i]; b = arm_data[b_i]
        bb, cc, chi2, p = mcnemar(a["resolved"], a["failed"], a["infra"],
                                   b["resolved"], b["failed"], b["infra"])
        key_pairs.append({"label": f"arm{a_i} vs arm{b_i} (thinking)", "b": bb, "c": cc, "chi2": chi2, "p": p})

    # All 36 pairwise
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
                   "model": MODEL, "denom": DENOM, "sha256": sha, "generated": now},
                  f, indent=2, ensure_ascii=False)

    print(f"[OK] HTML -> {OUT_HTML} ({os.path.getsize(OUT_HTML)} bytes)")
    print(f"[OK] JSON -> {OUT_JSON} ({os.path.getsize(OUT_JSON)} bytes)")
    print(f"\n=== Summary (sorted by Pass@1 desc) ===")
    for r in sorted(rows, key=lambda x: x["pass_pct"], reverse=True):
        cfg = f"{r['harness']}/{r['policy']}/{r['compaction']}/{r['thinking']}"
        print(f"  arm{r['arm']} {r['pass_pct']:5.1f}%  {r['resolved']}/{DENOM}  "
              f"infra={r['infra']}  patch={r['has_patch']}  tok={fmt_tok(r['total_tokens']):>8s}  "
              f"calls={r['n_api_calls']:>6,}  | {cfg}")
    print(f"\n=== Key McNemar ===")
    for m in key_pairs:
        sig = "显著" if m["p"] < 0.05 else "不显著"
        print(f"  {m['label']:30s}  b={m['b']:3d} c={m['c']:3d}  "
              f"chi2={m['chi2']:.3f}  p={m['p']:.4f}  {sig}")


if __name__ == "__main__":
    main()
