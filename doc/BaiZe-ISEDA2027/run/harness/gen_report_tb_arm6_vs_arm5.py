#!/usr/bin/env python3
"""TB 2.1 arm6（qiming 英文）vs arm5（qiming 中文）单路配对报告生成器。

2026-12-23 用户令：TB 组（89 题）同理，arm6 vs arm5 配对 McNemar + 救回率 + 逐题对照。
TB 走 harbor 框架（QimingTB --lang en），判分口径与 eval_terminalbench_6x89.sh 一致：
  result.json → verifier_result.rewards.reward["1.0"]（task_name 去 __hash）
  exception_info is not None ⇒ infra（不计入能力 Pass@1，铁律 2）
  只认全量轮（最新 job 目录），跨轮去重（canary 轮不叠加）。

用法:
  python3 gen_report_tb_arm6_vs_arm5.py [--zh-dir jobs_arm5_1219_doubao_tb6x89] \
      [--en-dir jobs_arm6_1222_doubao_tb6x89_arm6_en] [--n 89] [--out <html>]
"""
from __future__ import annotations
import argparse, json, os
from collections import Counter
from math import comb, erfc, sqrt
from pathlib import Path
from datetime import datetime

HERE = Path(__file__).resolve().parent
JOBS_ROOT = HERE / "terminalbench"
RUN_REPORTS = HERE.parent / "reports"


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


def scan_tasks(jobs_dir: str):
    """返回 dict[task_name] = 'pass' | 'fail' | 'infra'。只认最新 job 目录，跨轮去重。"""
    jd = Path(jobs_dir)
    out = {}
    if not jd.is_dir():
        return out
    rounds = sorted(d for d in jd.iterdir() if d.is_dir())
    if not rounds:
        return out
    fr = rounds[-1]
    for td in fr.iterdir():
        if not td.is_dir() or "__" not in td.name:
            continue
        task = td.name.split("__")[0]
        rf = td / "result.json"
        if not rf.exists():
            continue
        try:
            r = json.loads(rf.read_text())
        except Exception:
            continue
        exc = r.get("exception_info")
        if exc is not None:
            out[task] = "infra"
            continue
        vr = r.get("verifier_result")
        if vr is None:
            out[task] = "infra"
            continue
        rew = vr.get("rewards", {}).get("reward")
        out[task] = "pass" if rew == 1.0 else "fail"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zh-dir", default=str(JOBS_ROOT / "jobs_arm5_1219_doubao_tb6x89"))
    ap.add_argument("--en-dir", default=str(JOBS_ROOT / "jobs_arm6_1222_doubao_tb6x89_arm6_en"))
    ap.add_argument("--n", type=int, default=89)
    ap.add_argument("--out", default=str(RUN_REPORTS / "report_tb_arm6_en_vs_arm5_zh.html"))
    args = ap.parse_args()

    zh = scan_tasks(args.zh_dir)
    en = scan_tasks(args.en_dir)

    tasks = sorted(set(zh) | set(en))
    n = len(tasks)
    if n == 0:
        print("ABORT: no tasks found (dirs missing or empty)"); return

    def status(m, t):
        return m.get(t, "?")

    zh_infra = [t for t in tasks if status(zh, t) == "infra"]
    en_infra = [t for t in tasks if status(en, t) == "infra"]

    # 独立 Pass@1（各自非 infra 分母）
    zh_valid = [t for t in tasks if status(zh, t) in ("pass", "fail")]
    en_valid = [t for t in tasks if status(en, t) in ("pass", "fail")]
    zh_pass = sum(1 for t in zh_valid if status(zh, t) == "pass")
    en_pass = sum(1 for t in en_valid if status(en, t) == "pass")
    zh_n = len(zh_valid)
    en_n = len(en_valid)
    zh_rate = zh_pass / zh_n * 100.0 if zh_n else 0.0
    en_rate = en_pass / en_n * 100.0 if en_n else 0.0
    delta = en_rate - zh_rate

    # 配对四格（仅在双方都非 infra 的 task 上配对 McNemar）
    paired = [t for t in tasks if status(zh, t) in ("pass", "fail") and status(en, t) in ("pass", "fail")]
    a = b = c = d = 0
    for t in paired:
        zs, es = status(zh, t), status(en, t)
        if zs == "pass" and es == "pass": a += 1
        elif zs == "fail" and es == "pass": b += 1
        elif zs == "pass" and es == "fail": c += 1
        elif zs == "fail" and es == "fail": d += 1

    zh_fail_total = b + d
    rescue_rate = (b / zh_fail_total * 100.0) if zh_fail_total else 0.0
    b_mc, c_mc, chi2, p = mcnemar_exact(b, c)

    if b > c and p < 0.05:
        verdict = f"语言在 TB 组是重要变量（救回 b={b} 显著且 McNemar p={p}<0.05）"
        vcls = "good"
    elif b < c and p < 0.05:
        verdict = f"英文反而退化（退化 c={c} 显著，McNemar p={p}<0.05）"
        vcls = "warn"
    else:
        verdict = f"语言在 TB 组不显著（McNemar p={p}≥0.05）"
        vcls = ""

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    rows = ""
    for t in tasks:
        zs, es = status(zh, t), status(en, t)
        cls = ""
        if zs == "fail" and es == "pass":
            cls = "style='background:#e8f5e9'"
        elif zs == "pass" and es == "fail":
            cls = "style='background:#ffebee'"
        rows += f"<tr {cls}><td><code>{t}</code></td><td>{zs}</td><td>{es}</td></tr>\n"

    html = f"""<!DOCTYPE html>
<html lang="zh"><head><meta charset="utf-8">
<title>TB 2.1 arm6(英文) vs arm5(中文) · qiming · doubao</title>
<style>
body{{font-family:-apple-system,'Segoe UI',sans-serif;margin:2rem;color:#222;max-width:1100px}}
h1{{font-size:1.4rem}} h2{{font-size:1.1rem;margin-top:1.5rem}}
table{{border-collapse:collapse;width:100%;font-size:.85rem}}
th,td{{border:1px solid #ddd;padding:4px 8px;text-align:left}}
th{{background:#f5f5f5}} code{{font-size:.8rem}}
.meta{{color:#666;font-size:.8rem}} .verdict{{font-size:1rem;font-weight:600;margin:.5rem 0}}
.good{{color:#2e7d32}} .warn{{color:#c62828}}
</style></head><body>
<h1>TB 2.1 arm6（qiming 英文）vs arm5（qiming 中文）· doubao-seed-2.0-pro-cloud</h1>
<div class="meta">生成时间 {now} · 模型 doubao-seed-2.0-pro-cloud · 评测集 Terminal-Bench 2.1 官方 {args.n} 题 · 唯一自变量=system prompt 语言（en 逐字等价翻译）</div>
<div class="meta">同批 task 配对（zh vs en）· harbor 框架 QimingTB --lang en · 判分=reward 1.0</div>

<h2>核心结论</h2>
<div class="verdict">arm5 中文 Pass@1 = <b>{zh_rate:.1f}%</b>（{zh_pass}/{zh_n}）· arm6 英文 Pass@1 = <b>{en_rate:.1f}%</b>（{en_pass}/{en_n}）· Δ = <b>{delta:+.1f}pp</b></div>
<div class="verdict">救回率 = <b>{rescue_rate:.1f}%</b>（{b}/{zh_fail_total}，arm5 fail → arm6 pass）· 退化 {c}（arm5 pass → arm6 fail）</div>
<div class="verdict">McNemar 配对：b={b_mc} c={c_mc} χ²={chi2} p={p}</div>
<div class="verdict">判定：<span class="{vcls}">{verdict}</span></div>
<div class="meta">en infra {len(en_infra)} 题已单列（不入 Pass@1 分母）；跨轮去重（只认最新 job 目录）。</div>

<h2>逐题对照表（zh vs en）</h2>
<table><tr><th>task</th><th>zh(arm5)</th><th>en(arm6)</th></tr>
{rows}</table>

<h2>口径</h2>
<div class="meta">zh 基线 = {args.zh_dir}（resolved={zh_pass}）· en = {args.en_dir}（resolved={en_pass}）。exception_info⇒infra 单列；reward==1.0⇒pass。</div>
</body></html>"""

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    print(f"[gen_report_tb_arm6] {out} ({len(html)}B)")
    print(f"  tasks配对 n={len(paired)}  arm5={zh_pass}/{zh_n}={zh_rate:.1f}%  arm6={en_pass}/{en_n}={en_rate:.1f}%  delta={delta:+.1f}pp")
    print(f"  救回 b={b} 退化 c={c} 救回率={rescue_rate:.1f}%  McNemar p={p}  zh_infra={len(zh_infra)} en_infra={len(en_infra)}")
    print(f"  verdict: {verdict}")


if __name__ == "__main__":
    main()
