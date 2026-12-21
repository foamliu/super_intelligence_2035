#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_gen_thermo_report.py — 体温计滚动曲线 HTML 报告生成器（单文件自包含，0 外链 0 script）

从 reports/thermo_clean_retro_summary.json + eval/status_thermo_r*.jsonl +
benchmark/designflow/live_eval_changes.tsv 重建 report_edafb_lite500_thermometer_zh.html。

用法：python3 run/_gen_thermo_report.py
"""
import json, os, csv, subprocess
from datetime import datetime, timezone, timedelta

ZL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDA_REPO = "/nasdata/app.e0031982/code/EDA-Flow-Bench"
SUMMARY = os.path.join(ZL_ROOT, "run", "reports", "thermo_clean_retro_summary.json")
LIVE_TSV = os.path.join(ZL_ROOT, "benchmark", "designflow", "live_eval_changes.tsv")
OUT = os.path.join(ZL_ROOT, "run", "reports", "report_edafb_lite500_thermometer_zh.html")
TZ_CN = timezone(timedelta(hours=8))

# r1~r16 收口时间 + Pass@1（从 status_thermo_r*.jsonl 实算；VOID 轮标 0%）
# 收口时间来源：status file mtime / .state / .meta
ROUND_META = {
    1:  ("11-27 09:33", "e7a9b669c3c0"),
    2:  ("11-27 14:32", "2771644fb607"),
    3:  ("11-28 01:15", "924a14db4017"),
    4:  ("11-28 09:37", "8ca2f94125c4"),
    5:  ("11-28 18:44", "f91941c56d36"),
    6:  ("11-28 20:14", "bbe79cca3929"),
    7:  ("11-29 05:28", "1f43fcafcabd"),
    8:  ("11-29 06:52", "ecdec41705f3"),
    9:  ("11-29 12:54", "28545670b9b3"),
    10: ("11-29 13:48", "4685673144e4"),
    11: ("11-29 14:49", "35ae7e7fac3a"),
    12: ("11-29 16:12", "1d0a3e910061"),
    13: ("11-30 03:14", "01da9358796d"),
    14: ("11-30 12:41", "495b72f9eedd"),
    15: ("11-30 23:06", "2f838fa2fc29"),
    16: ("12-01 09:02", "6a5e0f0762e1"),
    17: ("12-01 19:30", "cdd8b41b"),
    18: ("12-02 05:06", "7818094dde2"),
    19: ("12-02 21:57", "9d921947b3"),
    20: ("12-03 08:02", "8b728934e"),
    21: ("12-03 19:05", "4849b68f05"),
    22: ("12-04 05:14", "3652177f84"),
    23: ("12-04 17:54", "39e9c31e9"),
    24: ("12-05 04:40", "afbe8e3ed9"),
    25: ("12-05 14:58", "20e48451c"),
    26: ("12-06 00:31", "6b3da3b6b"),
    27: ("12-06 00:50", "BLOCKED"),     # r27 BLOCKED 缺 deepseek-v4-pro-cloud key·无数据
    28: ("12-06 09:58", "31734dc77393"),
    29: ("12-06 19:42", "275322d3c1"),
    30: ("12-07 05:28", "bdf149c55"),
    31: ("12-07 15:49", "90db3f41d9"),
    32: ("12-08 00:05", "VOID"),     # r32 VOID·deepseek-v4-pro-cloud 临时轮·FUSE/额度·无 live status
    33: ("12-08 09:07", "f9f7e391d3"),
    34: ("12-08 10:55", "VOID"),     # r34 VOID·auth-mismatch infra 腐败（rogue auth_guard 切 deepseek key）·仅 10 行·不入曲线
    35: ("12-08 21:22", "cf8fe949e5"),  # ABA baseline A · 19.06% · MIXED
    36: ("12-09 08:01", "20b7af2e23"),  # cimi 干预失效（hook 白名单缺 research__）·不得作有效 B 臂·r36b 替代
    "36b": ("12-09 20:17", "34b721f7e9"),  # ABA 干预臂 B 重跑（hook 已修+cline 3.0.76）·16.94% · MIXED
    37: ("12-09 14:00", "f836d3c8bf"),  # ABA 回基线 A' · 18.16% · MIXED
    38: ("12-10 02:18", "19e29c203"),  # 正常温度计循环 · 18.70% · MIXED
    39: ("12-10 09:59", "ceefb26e2"),  # 正常温度计循环 · 17.14% · MIXED
    40: ("12-10 16:35", "fcb45b6c3"),  # 正常温度计循环 · 16.70% · MIXED
    41: ("12-10 17:47", "f2e4166f2"),  # VOID·额度耗尽·仅 21/500 judged·infra(铁律2)·不拼接不计入
    42: ("12-11 00:58", "fc3383a01"),  # 正常温度计循环 · 17.35% · CLEAN（Lite-500 check.py 总哈希不变·0 Lite-500 live_eval 行·0 FUSE）
    43: ("12-11 06:13", "f56fe577d16b"),  # 正常温度计循环 · 17.31% · MIXED（21 commit 中 8 触及 Lite-500 判分·4 改 check.py·designflow forge-fix）·r43 vs r42 McNemar p=1.0 无漂移
}

def count_status(r):
    p = os.path.join(EDA_REPO, "eval", f"status_thermo_r{r}.jsonl")
    if not os.path.exists(p):
        return (0, 0, 0, 0, 0.0)
    from collections import Counter
    c = Counter()
    with open(p) as f:
        for line in f:
            try:
                d = json.loads(line)
                c[d.get("verdict") or d.get("status")] += 1
            except: pass
    pas = c.get("PASS", 0); fai = c.get("FAIL", 0); err = c.get("ERROR", 0); ab = c.get("ABSENT", 0)
    decided = pas + fai
    rate = 100.0 * pas / decided if decided else 0.0
    return (pas, fai, err, ab, rate)

def load_summary():
    return json.load(open(SUMMARY))

def load_live_recent(n=12):
    rows = []
    if not os.path.exists(LIVE_TSV):
        return rows
    with open(LIVE_TSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            rows.append(row)
    # sort by ts desc, take n
    rows.sort(key=lambda r: r.get("ts", ""), reverse=True)
    return rows[:n]

def bar_color(status):
    return {"CLEAN": "#2e7d32", "MIXED": "#f9a825", "VOID": "#c62828"}.get(status, "#90a4ae")

def gen_svg(rounds_data):
    n = len(rounds_data)
    W = max(840, 60 + n * 52 + 30)
    H = 260
    svg = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="sans-serif">']
    svg.append(f'<line x1="42" y1="188" x2="{W-18}" y2="188" stroke="#bbb"/>')
    svg.append('<text x="36" y="192" text-anchor="end" font-size="10" fill="#888">0%</text>')
    svg.append('<text x="36" y="46" text-anchor="end" font-size="10" fill="#888">20%</text>')
    for i, r in enumerate(rounds_data):
        x = 42 + i * 52
        rate = r["rate"]
        h = rate / 20.0 * 108
        y = 188 - h
        col = bar_color(r["status"])
        svg.append(f'<rect x="{x}" y="{y:.1f}" width="30" height="{h:.1f}" fill="{col}" rx="3"/>')
        svg.append(f'<text x="{x+15:.1f}" y="{y-5:.1f}" text-anchor="middle" font-size="11" fill="#222">{rate:.1f}%</text>')
        svg.append(f'<text x="{x+15:.1f}" y="202" text-anchor="middle" font-size="11" fill="#444">r{r["r"]}</text>')
        svg.append(f'<text x="{x+15:.1f}" y="216" text-anchor="middle" font-size="9" fill="#888">{r["commit"][:12]}</text>')
    svg.append('</svg>')
    return "".join(svg)

def main():
    summ = load_summary()
    rounds_data = []
    for rd in summ["rounds"]:
        r = rd["round"]
        end_ts, commit = ROUND_META.get(r, ("?", "?" * 12))
        pas, fai, err, ab, rate = count_status(r)
        # VOID 轮按 0% 绘制（不入曲线），即便有 poisoned/部分 status 文件也不计
        if rd.get("new_status") == "VOID":
            pas = fai = err = ab = 0; rate = 0.0
        rounds_data.append({
            "r": r, "end_ts": end_ts, "commit": commit,
            "pas": pas, "fai": fai, "err": err, "ab": ab,
            "rate": rate, "status": rd["new_status"],
        })
    clean = [r for r in rounds_data if r["status"] == "CLEAN"]
    live_rows = load_live_recent(12)
    now = datetime.now(TZ_CN).strftime("%Y-%m-%d %H:%M")

    # build table rows
    rows_html = []
    for r in rounds_data:
        st_cls = {"CLEAN": "st-clean", "MIXED": "st-mixed", "VOID": "st-void"}.get(r["status"], "st-unk")
        rows_html.append(
            f'<tr><td>r{r["r"]}</td><td>{r["end_ts"]}</td><td class="{st_cls}">{r["status"]}</td>'
            f'<td>{r["pas"]}</td><td>{r["fai"]}</td><td>{r["err"]}</td>'
            f'<td>{r["pas"]+r["fai"]}</td><td><b>{r["rate"]:.2f}%</b></td><td>0</td>'
            f'<td><code>{r["commit"]}</code></td></tr>'
        )

    # 3-run section — 2026-12-02 用户令：不再追求 3-run CLEAN / 不回填论文，仅保留 CLEAN 轮清单作单轮标签汇总
    if len(clean) >= 3:
        run3 = (f'<p><b>CLEAN 轮（Lite-only 口径 · 单轮状态标签）</b>：{len(clean)} 个（'
                + ", ".join(f'r{r["r"]}={r["rate"]:.2f}%' for r in clean)
                + f'）。职责收窄后不再计算 3-run mean±std。</p>')
    else:
        run3 = (f'<p><b>CLEAN 轮（Lite-only 口径 · 单轮状态标签）</b>：仅 {len(clean)} 个（'
                + ", ".join(f'r{r["r"]}={r["rate"]:.2f}%' for r in clean)
                + f'）。职责收窄后不再计算 3-run mean±std。</p>')

    # live_eval timeline
    live_html = []
    for row in live_rows:
        ts = row.get("ts", "")
        shard = row.get("shard", "")
        cid = row.get("case_id", "")
        live_html.append(f'<tr><td>{ts}</td><td>{shard}</td><td>{cid}</td></tr>')

    svg = gen_svg(rounds_data)

    html = f'''<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<title>EDA-Flow-Bench Lite-500 体温计 · doubao-pro 滚动曲线</title>
<style>
body{{font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#222;max-width:980px;margin:24px auto;padding:0 20px;line-height:1.55}}
h1{{font-size:20px;border-bottom:2px solid #1565c0;padding-bottom:8px}}
h2{{font-size:16px;margin-top:28px;color:#1565c0}}
table{{border-collapse:collapse;width:100%;font-size:13px;margin:10px 0}}
th,td{{border:1px solid #ddd;padding:6px 8px;text-align:center}}
th{{background:#eef5fb;color:#0d47a1}}
code{{font-size:11px;color:#555}}
.st-clean{{color:#2e7d32;font-weight:bold}}.st-mixed{{color:#f9a825;font-weight:bold}}.st-void{{color:#c62828;font-weight:bold}}.st-unk{{color:#90a4ae}}
.box{{background:#f6f8fa;border-left:4px solid #1565c0;padding:10px 14px;margin:12px 0;font-size:13px}}
.legend span{{display:inline-block;margin-right:14px;font-size:12px}}.sw{{display:inline-block;width:12px;height:12px;border-radius:2px;vertical-align:middle;margin-right:4px}}
.note{{font-size:12px;color:#666}}
</style></head><body>
<h1>🌡️ EDA-Flow-Bench Lite-500 体温计 · doubao-pro 滚动曲线</h1>
<div class="box">
<b>固定量</b>：model=<code>doubao-seed-2.0-pro-cloud</code>（thinking low / reasoning.enabled=false / maxTokens=16384）· workers=4 · 500 cases · 同一 harness<br>
<b>唯一自变量</b> = EDA-Flow-Bench 的 repo state（designflow 的修复）。曲线变化即 designflow 改动的净效果。<br>
<b>职责收窄（2026-12-02 用户令）</b>：zhulong 只维护温度计，不追求 3-run CLEAN / 不回填论文。CLEAN/MIXED/VOID 仅作单轮状态标签。停止仅用户令。
</div>

<h2>滚动 Pass@1 曲线</h2>
<div class="legend">
<span><span class="sw" style="background:#2e7d32"></span>CLEAN</span>
<span><span class="sw" style="background:#f9a825"></span>MIXED</span>
<span><span class="sw" style="background:#c62828"></span>VOID（作废）</span>
<span><span class="sw" style="background:#90a4ae"></span>BLOCKED（缺凭据/无数据）</span>
</div>
{svg}
<p class="note">注：柱顶=Pass@1%，柱下=r 轮号 + repo_commit 前 12 位。VOID 轮按 0% 绘制。</p>

<h2>逐轮明细</h2>
<table>
<tr><th>轮</th><th>收口时间</th><th>状态</th><th>PASS</th><th>FAIL</th><th>ERROR</th><th>decided</th><th>Pass@1</th><th>FUSE/额度/熔断</th><th>repo_commit</th></tr>
{"".join(rows_html)}
</table>
<p class="note">状态判定（<b>Lite-only 口径 · 2026-11-30 用户令</b>）：CLEAN=0 FUSE 且本轮期间 Lite-500 判分文件无实质变化（git log 触及 Lite-500 case 目录 commit=0 且 live_eval_changes 中 Lite-500 行=0）；MIXED=本轮期间 Lite-500 判分文件有实质变化；VOID=FUSE/额度耗尽/熔断/harness bug（VOID 优先）。non-Lite 池活动不计入。回溯详见 <code>reports/thermo_clean_criteria_audit.md</code> §5 + <code>reports/thermo_clean_retro_summary.json</code>。</p>

<h2>CLEAN 轮汇总（单轮状态标签 · 不入论文）</h2>
{run3}
<p class="note">新判据（2026-11-30 用户令）：CLEAN = 0 FUSE 且本轮期间 Lite-500 判分文件无实质变化（git log 触及 Lite-500 case 目录的 commit = 0 且 live_eval_changes 中 Lite-500 行 = 0）。non-Lite 池活动不计入。2026-12-02 用户令：zhulong 职责收窄为只维护温度计，不再追求 3-run CLEAN / 不回填论文。</p>

<h2>designflow live_eval_changes.tsv 时间线（最近 12 条）</h2>
<table>
<tr><th>时间</th><th>shard</th><th>case_id</th></tr>
{"".join(live_html)}
</table>
<p class="note">每次 designflow 改判分登记一行；与某轮 run 窗口重叠 ⇒ 该轮标 MIXED。</p>

<div class="note" style="margin-top:24px">报告生成：{now} · zhulong 体温计线 · 单文件自包含（0 外链 0 script，曲线为内联 SVG）· 数据源 eval/status_thermo_r*.jsonl + reports/thermo_clean_retro_summary.json</div>
</body></html>'''
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[done] wrote {OUT} ({len(html)} bytes, {len(rounds_data)} rounds, {len(clean)} CLEAN)")

if __name__ == "__main__":
    main()
