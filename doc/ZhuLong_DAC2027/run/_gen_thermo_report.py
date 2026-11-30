#!/usr/bin/env python3
"""Regenerate reports/report_edafb_lite500_thermometer_zh.html from
retro JSON + status files + live_eval_changes.tsv. Idempotent."""
import json, os, html

RUN = os.path.dirname(os.path.abspath(__file__))
REP = os.path.join(RUN, "reports")
RETRO = json.load(open(os.path.join(REP, "thermo_clean_retro_summary.json")))
STATUS_DIR = "/nasdata/app.e0031982/code/EDA-Flow-Bench/eval"
LIVE_TSV = "/nasdata/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/benchmark/designflow/live_eval_changes.tsv"

def counts(r):
    f = os.path.join(STATUS_DIR, f"status_thermo_r{r}.jsonl")
    if not os.path.exists(f):
        return dict(n=0, p=0, fail=0, err=0, dec=0, fuse=0, pa=0.0)
    n=p=fail=e=fu=0
    for line in open(f):
        d=json.loads(line); n+=1
        v=d.get("verdict","")
        if v=="PASS": p+=1
        elif v=="FAIL": fail+=1
        elif v=="ERROR": e+=1
        if d.get("infra_fail",0): fu+=1
    dec=n-e
    return dict(n=n,p=p,fail=fail,err=e,dec=dec,fuse=fu,pa=(p/dec*100 if dec else 0.0))

rows=[]
for rd in RETRO["rounds"]:
    r=rd["round"]; c=counts(r)
    rows.append(dict(r=r, sc=rd["start_commit"], et=rd["end_ts"], st=rd["new_status"], **c))

# SVG geometry
W=720; LM=42; BW=30; GAP=22; STEP=BW+GAP  # 52
n=len(rows)
svg_w=max(W, LM + n*STEP + 18)
# y axis: 0..20%, 188..46
def y(pct):
    return 188 - (pct/20.0)*(188-46)

parts=[f'<svg width="{svg_w}" height="260" viewBox="0 0 {svg_w} 260" font-family="sans-serif">']
parts.append('<line x1="42" y1="188" x2="%d" y2="188" stroke="#bbb"/>' % (LM + n*STEP))
parts.append('<text x="36" y="192" text-anchor="end" font-size="10" fill="#888">0%</text>')
parts.append('<text x="36" y="46" text-anchor="end" font-size="10" fill="#888">20%</text>')
color={"CLEAN":"#2e7d32","MIXED":"#f9a825","VOID":"#c62828"}
for i,row in enumerate(rows):
    x=LM + i*STEP
    h=188-y(row["pa"])
    fill=color.get(row["st"],"#90a4ae")
    yt=y(row["pa"])
    parts.append(f'<rect x="{x}" y="{yt:.1f}" width="{BW}" height="{h:.1f}" fill="{fill}" rx="3"/>')
    parts.append(f'<text x="{x+BW/2:.1f}" y="{yt-5:.1f}" text-anchor="middle" font-size="11" fill="#222">{row["pa"]:.1f}%</text>')
    parts.append(f'<text x="{x+BW/2:.1f}" y="202" text-anchor="middle" font-size="11" fill="#444">r{row["r"]}</text>')
    parts.append(f'<text x="{x+BW/2:.1f}" y="216" text-anchor="middle" font-size="9" fill="#888">{row["sc"][:12]}</text>')
parts.append("</svg>")

# table
def esc(s): return html.escape(str(s))
trows=[]
for row in rows:
    cls={"CLEAN":"st-clean","MIXED":"st-mixed","VOID":"st-void"}.get(row["st"],"st-unk")
    # end_ts format: "2026-11-30T23:25:34+08:00" -> "11-30 23:25"
    et=row["et"]
    try:
        et_short=et[5:10].replace("-","-")+" "+et[11:16]
    except: et_short=et
    trows.append(
        f'<tr><td>r{row["r"]}</td><td>{esc(et_short)}</td><td class="{cls}">{row["st"]}</td>'
        f'<td>{row["p"]}</td><td>{row["fail"]}</td><td>{row["err"]}</td><td>{row["dec"]}</td>'
        f'<td><b>{row["pa"]:.2f}%</b></td><td>{row["fuse"]}</td>'
        f'<td><code>{row["sc"][:12]}</code></td></tr>'
    )
table="\n".join(trows)

# 3-run section
cleans=[r for r in rows if r["st"]=="CLEAN"]
import statistics
if len(cleans)>=3:
    vals=[r["pa"] for r in cleans]
    m=statistics.mean(vals); s=statistics.stdev(vals)
    sec3=f'<p><b>CLEAN 轮（Lite-only 口径）</b>：{len(cleans)} 个（{", ".join("r"+str(r["r"]) for r in cleans)}）· {m:.2f}% ± {s:.2f}%（入论文 3-run mean±std）。</p>'
else:
    cleans_str=", ".join(f"r{r['r']}={r['pa']:.2f}%" for r in cleans)
    sec3=f'<p><b>CLEAN 轮（Lite-only 口径）</b>：仅 {len(cleans)} 个（{cleans_str}）· <b>不足 3 轮，不入论文 3-run mean±std</b>· 继续体温计循环等凑齐第 3 个 CLEAN 轮。</p>'
sec3+='<p class="note">新判据（2026-11-30 用户令）：CLEAN = 0 FUSE 且本轮期间 Lite-500 判分文件无实质变化（git log 触及 Lite-500 case 目录的 commit = 0 且 live_eval_changes 中 Lite-500 行 = 0）。non-Lite 池活动不计入。</p>'

# live_eval timeline last 12
live=[]
if os.path.exists(LIVE_TSV):
    with open(LIVE_TSV) as fh:
        all_lines=[l.rstrip("\n") for l in fh if l.strip()]
    for l in all_lines[-12:]:
        f=l.split("\t")
        ts=f[0] if len(f)>0 else ""
        sh=f[1] if len(f)>1 else ""
        cid=f[2] if len(f)>2 else ""
        live.append(f'<tr><td>{esc(ts)}</td><td>{esc(sh)}</td><td>{esc(cid)}</td></tr>')
live_tbl="\n".join(live)

html_doc=f'''<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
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
<b>停止</b>：仅用户令「停体温计」才停。🚫 体温计轮入论文 3-run；论文数字取「同一 repo_commit 下 3 个 CLEAN 轮」mean±std。
</div>

<h2>滚动 Pass@1 曲线</h2>
<div class="legend">
<span><span class="sw" style="background:#2e7d32"></span>CLEAN（入 3-run）</span>
<span><span class="sw" style="background:#f9a825"></span>MIXED（单列·不入 3-run）</span>
<span><span class="sw" style="background:#c62828"></span>VOID（作废）</span>
<span><span class="sw" style="background:#90a4ae"></span>未标注</span>
</div>
{"".join(parts)}
<p class="note">注：r1 为首轮；后续轮次自动追加。柱顶=Pass@1%，柱下=r 轮号 + repo_commit 前 12 位。VOID 轮（r6/r9 status 文件已清理）按 0% 绘制。</p>

<h2>逐轮明细</h2>
<table>
<tr><th>轮</th><th>收口时间</th><th>状态</th><th>PASS</th><th>FAIL</th><th>ERROR</th><th>decided</th><th>Pass@1</th><th>FUSE/额度/熔断</th><th>repo_commit</th></tr>
{table}
</table>
<p class="note">状态判定（<b>Lite-only 口径 · 2026-11-30 用户令</b>）：CLEAN=0 FUSE 且本轮期间 Lite-500 判分文件无实质变化（git log 触及 Lite-500 case 目录 commit=0 且 live_eval_changes 中 Lite-500 行=0）；MIXED=本轮期间 Lite-500 判分文件有实质变化；VOID=FUSE/额度耗尽/熔断/harness bug（VOID 优先）。non-Lite 池活动不计入。回溯详见 <code>reports/thermo_clean_criteria_audit.md</code> §5。</p>

<h2>3-run 收敛</h2>
{sec3}

<h2>designflow live_eval_changes.tsv 时间线（最近 12 条）</h2>
<table>
<tr><th>时间</th><th>shard</th><th>case_id</th></tr>
{live_tbl}
</table>
<p class="note">每次 designflow 改判分登记一行；与某轮 run 窗口重叠 ⇒ 该轮标 MIXED。</p>

<div class="note" style="margin-top:24px">报告生成：2026-11-30 23:30 · zhulong 体温计线 · 单文件自包含（0 外链 0 script，曲线为内联 SVG）· 数据源 eval/status_thermo_r*.jsonl + reports/thermo_clean_retro_summary.json</div>
</body></html>'''

out=os.path.join(REP,"report_edafb_lite500_thermometer_zh.html")
open(out,"w").write(html_doc)
print(f"wrote {out} ({len(html_doc)} bytes)")
print(f"rounds={len(rows)} cleans={len(cleans)}")
