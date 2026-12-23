#!/usr/bin/env python3
"""arm6 vs arm5（qiming 英文 vs 中文）单路配对报告生成器。

2026-12-23 用户令：arm6 六路独立收口，单路报告 = arm6 predictions + 同组 arm5 中文基线，
配对 McNemar（同 instance_id zh vs en）+ 救回率 + 逐题对照，落 run/reports/。

读取：
  --en-eval  swebench_verified_full/reports/eval_ablate_arm6_<tag>.json（arm6 = qiming --lang en）
  --zh-eval  swebench_verified_full/reports/eval_ablate_5_<原组>.json（arm5 = qiming 中文基线）

计算（同一批 instance_id 配对）：
  arm5 / arm6 Pass@1（n=500）
  救回 b = arm5 fail → arm6 pass；退化 c = arm5 pass → arm6 fail
  救回率 = b / (arm5 fail 总数)；McNemar 配对 p（b vs c）
  逐题对照表（zh status / en status）

预注册判据（2026-12-22 用户令，跑完不改）：
  某组救回显著且 McNemar p<0.05 ⇒ 语言在该组也是重要变量；仅 flash 显著 ⇒ flash 特有；多组显著 ⇒ 跨模型普适。
"""
from __future__ import annotations
import argparse, json
from math import comb, erfc, sqrt
from pathlib import Path
from datetime import datetime

HERE = Path(__file__).resolve().parent
REPORTS = HERE / "swebench_verified_full" / "reports"
RUN_REPORTS = HERE.parent / "reports"   # doc/BaiZe-ISEDA2027/run/reports (人读 HTML)


def load_json(p: Path):
    return json.loads(p.read_text())


def mcnemar_exact(b: int, c: int):
    n_disc = b + c
    if n_disc == 0:
        return b, c, 0.0, 1.0
    k = min(b, c)
    p = 2 * sum(comb(n_disc, i) for i in range(k + 1)) * (0.5 ** n_disc)
    p = min(p, 1.0)
    chi2 = 0.0
    if n_disc >= 25:
        chi2 = abs(b - c) ** 2 / n_disc
        p = erfc(sqrt(chi2 / 2))
    return b, c, round(chi2, 3), round(p, 4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--en-eval", required=True)
    ap.add_argument("--zh-eval", required=True)
    ap.add_argument("--model", required=True, help="模型名，如 deepseek-v4-pro-cloud")
    ap.add_argument("--run-tag", required=True)
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--out", required=False)
    args = ap.parse_args()

    en = load_json(Path(args.en_eval))
    zh = load_json(Path(args.zh_eval))

    zh_res = set(zh.get("resolved", []))
    zh_fail = set(zh.get("failed", []))
    zh_infra = set(x.split("(")[0] for x in zh.get("infra_or_quota", []))
    en_res = set(en.get("resolved", []))
    en_fail = set(en.get("failed", []))
    en_infra = set(x.split("(")[0] for x in en.get("infra_or_quota", []))

    # 配对全集 = 双方已判分的实例（arm5 中文基线 n=500 + arm6 en）
    all_ids = sorted(zh_res | zh_fail | en_res | en_fail | en_infra)
    n = len(all_ids)

    # 独立 Pass@1（各自非 infra 分母）
    arm5_pass = len(zh_res)
    arm6_pass = len(en_res)
    arm5_n = len(zh_res) + len(zh_fail)
    arm6_n = len(en_res) + len(en_fail)
    arm5_rate = arm5_pass / arm5_n * 100.0 if arm5_n else 0.0
    arm6_rate = arm6_pass / arm6_n * 100.0 if arm6_n else 0.0
    delta = arm6_rate - arm5_rate

    # 配对四格（仅在双方都非 infra 的实例上配对 McNemar）
    paired = (zh_res | zh_fail) & (en_res | en_fail)
    a = len(zh_res & en_res)        # 双 pass
    b = len(zh_fail & en_res)       # 救回：zh fail → en pass
    c = len(zh_res & en_fail)       # 退化：zh pass → en fail
    d = len(zh_fail & en_fail)      # 双 fail

    zh_fail_total = b + d
    rescue_rate = (b / zh_fail_total * 100.0) if zh_fail_total else 0.0
    b_mc, c_mc, chi2, p = mcnemar_exact(b, c)

    # 判据：救回方向 + 显著性
    if b > c and p < 0.05:
        verdict = f"语言在该组是重要变量（救回 b={b} 显著且 McNemar p={p}<0.05）"
        vcls = "good"
    elif b < c and p < 0.05:
        verdict = f"英文反而退化（退化 c={c} 显著，McNemar p={p}<0.05）"
        vcls = "warn"
    else:
        verdict = f"语言在该组不显著（McNemar p={p}≥0.05）"
        vcls = ""

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def st(idset, i):
        if i in zh_res: return "pass"
        if i in zh_fail: return "fail"
        return "?"
    rows = ""
    for i in all_ids:
        zs = "pass" if i in zh_res else "fail"
        es = "pass" if i in en_res else ("infra" if i in en_infra else "fail")
        cls = ""
        if zs == "fail" and es == "pass":
            cls = "style='background:#e8f5e9'"
        elif zs == "pass" and es == "fail":
            cls = "style='background:#ffebee'"
        rows += f"<tr {cls}><td><code>{i}</code></td><td>{zs}</td><td>{es}</td></tr>\n"

    out = Path(args.out) if args.out else RUN_REPORTS / f"report_arm6_en_vs_arm5_{args.run_tag}_zh.html"

    html = f"""<!DOCTYPE html>
<html lang="zh"><head><meta charset="utf-8">
<title>arm6(英文) vs arm5(中文) · qiming · {args.model}</title>
<style>
body{{font-family:-apple-system,'Segoe UI',sans-serif;margin:2rem;color:#222;max-width:1100px}}
h1{{font-size:1.4rem}} h2{{font-size:1.1rem;margin-top:1.5rem}}
table{{border-collapse:collapse;width:100%;font-size:.85rem}}
th,td{{border:1px solid #ddd;padding:4px 8px;text-align:left}}
th{{background:#f5f5f5}} code{{font-size:.8rem}}
.meta{{color:#666;font-size:.8rem}} .verdict{{font-size:1rem;font-weight:600;margin:.5rem 0}}
.good{{color:#2e7d32}} .warn{{color:#c62828}}
</style></head><body>
<h1>arm6（qiming 英文）vs arm5（qiming 中文）· {args.model}</h1>
<div class="meta">生成时间 {now} · 模型 {args.model} · run_tag {args.run_tag} · N={n} · 唯一自变量=system prompt 语言（en 逐字等价翻译 commit 08a3ec3）</div>
<div class="meta">同批 instance_id 配对（zh vs en）· 同 check.py / 同 timeout 1800 / 同 maxTurns / 同判分</div>

<h2>核心结论</h2>
<div class="verdict">arm5 中文 Pass@1 = <b>{arm5_rate:.1f}%</b>（{arm5_pass}/{arm5_n}）· arm6 英文 Pass@1 = <b>{arm6_rate:.1f}%</b>（{arm6_pass}/{arm6_n}）· Δ = <b>{delta:+.1f}pp</b></div>
<div class="verdict">救回率 = <b>{rescue_rate:.1f}%</b>（{b}/{zh_fail_total}，arm5 fail → arm6 pass）· 退化 {c}（arm5 pass → arm6 fail）</div>
<div class="verdict">McNemar 配对：b={b_mc} c={c_mc} χ²={chi2} p={p}</div>
<div class="verdict">判定：<span class="{vcls}">{verdict}</span></div>
<div class="meta">预注册判据（12-22）：救回显著且 p&lt;0.05 ⇒ 语言该组重要；仅 flash 显著 ⇒ flash 特有；多组显著 ⇒ 跨模型普适。</div>

<h2>逐题对照表（zh vs en）</h2>
<table><tr><th>instance_id</th><th>zh(arm5)</th><th>en(arm6)</th></tr>
{rows}</table>

<h2>口径</h2>
<div class="meta">zh 基线 = {args.zh_eval}（resolved={arm5_pass}）· en = {args.en_eval}（resolved={arm6_pass}）。en infra {len(en_infra)} 题已单列（不入 Pass@1 分母）。</div>
</body></html>"""

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    print(f"[gen_report_arm6] {out} ({len(html)}B)")
    print(f"  arm5={arm5_pass}/{arm5_n}={arm5_rate:.1f}%  arm6={arm6_pass}/{arm6_n}={arm6_rate:.1f}%  delta={delta:+.1f}pp")
    print(f"  救回 b={b} 退化 c={c} 救回率={rescue_rate:.1f}%  McNemar p={p}")
    print(f"  verdict: {verdict}")


if __name__ == "__main__":
    main()
