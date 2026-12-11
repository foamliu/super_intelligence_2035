#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成「BaiZe-2B 预训练 L1+L2 能力评测」中文 HTML 报告（幂等）。

- L1（常识推理 8 集）：读取 lm_eval_results/gguf_iter_<iter>_fixed_8set/results.json
  （llama.cpp 修复分支 build 5dc38db00 产出），harness-standard 口径。
- L2（复杂推理 6 集）：读取 lm_eval_results/hf_iter_<iter>_l2/l2_summary.json
  （HF transformers 直跑，limit=100）。

报告只保留三块：
  ① 评测配置（无「检查点」列，任务集标注 L1 8 个 + L2 6 个，参照线仅 MiniCPM5-2B）；
  ② L1+L2 能力 vs step 折线图（线性轴，非 log）；
  ③ L1+L2 能力表格（L1/L2 对齐的 410k–440k 四个点）。

0 <script> / 0 外链 / 0 CDN / 标签配平 / 幂等（可随评测进度反复刷新）。
纯标准库实现（无 numpy / scipy 依赖）。
"""
import json
import os
import math
import datetime
import html

RUN_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(RUN_DIR)  # doc/BaiZe-ISEDA2027

RESULTS_BASE = os.environ.get(
    "BAIZE_RESULTS_BASE",
    "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/lm_eval_results",
)
CKPT_DIR_FMT = os.environ.get("BAIZE_CKPT_DIR_FMT", "gguf_iter_{it}_fixed_8set")
L2_DIR_FMT = os.environ.get("BAIZE_L2_DIR_FMT", "hf_iter_{it}_l2")
REPORT_PATH = os.environ.get(
    "BAIZE_REPORT_PATH",
    os.path.join(PROJECT_ROOT, "reports", "report_pretrain_llamacpp_scaling_zh.html"),
)

# L1：常识推理 8 集（llama.cpp）
TASKS = [
    ("arc_challenge", "ARC-C"), ("arc_easy", "ARC-E"), ("boolq", "BoolQ"),
    ("hellaswag", "HellaSwag"), ("openbookqa", "OpenBookQA"), ("piqa", "PIQA"),
    ("sciq", "SciQ"), ("winogrande", "Winogrande"),
]
TASK_KEYS = [t[0] for t in TASKS]

# L2：复杂推理 6 集（HF transformers，limit=100）
L2_TASKS = [
    ("gsm8k", "GSM8K"), ("math", "MATH"), ("humaneval", "HumanEval"),
    ("mbpp", "MBPP"), ("bbh", "BBH"), ("mmlu", "MMLU"),
]
L2_TASK_KEYS = [t[0] for t in L2_TASKS]

# harness-standard 口径：ARC-C/E/HellaSwag/OBQA/PIQA/SciQ 取 acc_norm，
# BoolQ/Winogrande 取 acc（lm_eval 不产出 acc_norm）。
NORM_TASKS = {"arc_challenge", "arc_easy", "hellaswag", "openbookqa", "piqa", "sciq"}

# MiniCPM5-2B 参照线：TODO（待补 L1 8 集 Avg / L2 6 集 Avg，口径 = harness-standard / limit=100）。
# 未补前不绘制参照线，仅在评测配置中占位。
MINICPM5_2B_REF = {"l1_avg": 0.66125, "l2_avg": 0.5850000000000001}


def task_harness_metric(tkey, tv):
    """返回该任务 harness-standard 口径分数；acc_norm 缺失则回退 acc。"""
    if tkey in NORM_TASKS:
        v = tv.get("acc_norm")
        if v is not None:
            return v
    return tv.get("acc")


def discover_iters():
    """动态扫描 RESULTS_BASE，找出所有已落盘 results.json 的 gguf_iter_<n>_fixed_8set。"""
    found = set()
    try:
        for name in os.listdir(RESULTS_BASE):
            if name.startswith("gguf_iter_") and name.endswith("_fixed_8set"):
                mid = name[len("gguf_iter_"):-len("_fixed_8set")]
                if mid.isdigit():
                    rp = os.path.join(RESULTS_BASE, name, "results.json")
                    if os.path.isfile(rp):
                        found.add(int(mid))
    except Exception:
        pass
    return found


def discover_l2_iters():
    """扫描 RESULTS_BASE，找出所有已落盘 l2_summary.json 的 hf_iter_<n>_l2。"""
    found = set()
    try:
        for name in os.listdir(RESULTS_BASE):
            if name.startswith("hf_iter_") and name.endswith("_l2"):
                mid = name[len("hf_iter_"):-len("_l2")]
                if mid.isdigit():
                    rp = os.path.join(RESULTS_BASE, name, "l2_summary.json")
                    if os.path.isfile(rp):
                        found.add(int(mid))
    except Exception:
        pass
    return found


def esc(s):
    return html.escape(str(s))


def fmt_pct(v):
    return f"{v*100:.2f}%" if v is not None and not (isinstance(v, float) and math.isnan(v)) else "N/A"


def fmt_tok(b):
    if b >= 1e12:
        return f"{b/1e12:.2f}T"
    if b >= 1e9:
        return f"{b/1e9:.2f}B"
    if b >= 1e6:
        return f"{b/1e6:.2f}M"
    return f"{b:.0f}"


def _is_nan_result(d):
    sciq = d.get("results", {}).get("sciq", {})
    return sciq.get("acc,none") == 0.0 and sciq.get("acc_stderr,none") == 0.0


def load_results():
    out = {}
    for it in sorted(discover_iters()):
        dpath = os.path.join(RESULTS_BASE, CKPT_DIR_FMT.format(it=it), "results.json")
        if not os.path.isfile(dpath):
            continue
        try:
            d = json.load(open(dpath))
        except Exception as e:
            print(f"[warn] cannot parse {dpath}: {e}")
            continue
        if _is_nan_result(d):
            print(f"[skip] {dpath}: NaN-overwritten (sciq=0.0, stderr=0.0) — invalid")
            continue
        res = {}
        for tkey in TASK_KEYS:
            if tkey in d.get("results", {}):
                tv = d["results"][tkey]
                res[tkey] = {"acc": tv.get("acc,none"),
                             "acc_norm": tv.get("acc_norm,none"),
                             "acc_stderr": tv.get("acc_stderr,none")}
        if res:
            out[it] = res
    return out


def load_l2_results():
    out = {}
    for it in sorted(discover_l2_iters()):
        spath = os.path.join(RESULTS_BASE, L2_DIR_FMT.format(it=it), "l2_summary.json")
        if not os.path.isfile(spath):
            continue
        try:
            d = json.load(open(spath))
        except Exception as e:
            print(f"[warn] cannot parse {spath}: {e}")
            continue
        res = {}
        for tkey in L2_TASK_KEYS:
            if tkey in d.get("results", {}):
                res[tkey] = d["results"][tkey].get("acc")
        if res:
            out[it] = res
    return out


def avg_acc(ckpt_res):
    """L1 harness-standard Avg：6 集取 acc_norm + BoolQ/Winogrande 取 acc。"""
    vals = [task_harness_metric(k, v) for k, v in ckpt_res.items()
            if task_harness_metric(k, v) is not None]
    return sum(vals) / len(vals) if vals else None


def avg_l2(ckpt_res):
    """L2 Avg：6 集取 acc。"""
    vals = [v for v in ckpt_res.values() if v is not None]
    return sum(vals) / len(vals) if vals else None


# ---------- SVG 曲线（线性 x 轴）----------
def build_capability_svg(l1_data, l2_data):
    W, H = 900, 560
    ml, mr, mt, mb = 70, 150, 40, 60
    pw, ph = W - ml - mr, H - mt - mb

    l1_pts = [(it, avg_acc(l1_data[it])) for it in sorted(l1_data) if avg_acc(l1_data[it]) is not None]
    l2_pts = [(it, avg_l2(l2_data[it])) for it in sorted(l2_data) if avg_l2(l2_data[it]) is not None]
    if not l1_pts and not l2_pts:
        return "<p style='color:#64748b;text-align:center'>（暂无已完成检查点，曲线待评测结束后刷新）</p>"

    all_x = [p[0] for p in l1_pts] + [p[0] for p in l2_pts]
    all_y = [p[1] for p in l1_pts] + [p[1] for p in l2_pts]
    if MINICPM5_2B_REF:
        if MINICPM5_2B_REF.get("l1_avg") is not None:
            all_y.append(MINICPM5_2B_REF["l1_avg"])
        if MINICPM5_2B_REF.get("l2_avg") is not None:
            all_y.append(MINICPM5_2B_REF["l2_avg"])

    x_min, x_max = min(all_x), max(all_x)
    x_pad = (x_max - x_min) * 0.04 if x_max > x_min else x_max * 0.05
    x_min = max(0, x_min - x_pad)
    x_max += x_pad

    y_max = max(all_y) if all_y else 1.0
    y_max = max(0.5, y_max * 1.15)
    y_min = 0.0

    def sx(x):
        return ml + (x - x_min) / (x_max - x_min) * pw
    def sy(y):
        return mt + (1 - (y - y_min) / (y_max - y_min)) * ph

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" style="font-family:monospace;background:#fff">']
    svg.append(f'<rect width="{W}" height="{H}" fill="white"/>')

    # y 轴网格（每 10pp）
    gy = 0.0
    while gy <= y_max + 1e-9:
        py = sy(gy)
        svg.append(f'<line x1="{ml}" y1="{py:.1f}" x2="{W-mr}" y2="{py:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        svg.append(f'<text x="{ml-6}" y="{py+3:.1f}" font-size="10" fill="#64748b" text-anchor="end">{gy*100:.0f}%</text>')
        gy += 0.10

    # x 轴网格（每 100k）
    step_tick = 100000
    xv = 0
    while xv <= x_max:
        if xv >= x_min:
            px = sx(xv)
            svg.append(f'<line x1="{px:.1f}" y1="{mt}" x2="{px:.1f}" y2="{H-mb}" stroke="#e2e8f0" stroke-width="1"/>')
            lab = f"{xv//1000}k" if xv < 1000000 else f"{xv/1e6:.1f}M"
            svg.append(f'<text x="{px:.1f}" y="{H-mb+16}" font-size="10" fill="#64748b" text-anchor="middle">{lab}</text>')
        xv += step_tick

    svg.append(f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{H-mb}" stroke="#334155" stroke-width="1.5"/>')
    svg.append(f'<line x1="{ml}" y1="{H-mb}" x2="{W-mr}" y2="{H-mb}" stroke="#334155" stroke-width="1.5"/>')
    svg.append(f'<text x="{ml+pw/2:.0f}" y="{H-18}" font-size="11" fill="#334155" text-anchor="middle">训练步数 iter（线性轴）</text>')
    svg.append(f'<text x="18" y="{mt+ph/2:.0f}" font-size="11" fill="#334155" text-anchor="middle" transform="rotate(-90 18 {mt+ph/2:.0f})">Avg acc（%）</text>')

    # L1 曲线（蓝）
    if len(l1_pts) >= 2:
        pl = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in l1_pts)
        svg.append(f'<polyline points="{pl}" fill="none" stroke="#1d4ed8" stroke-width="2.5"/>')
    for x, y in l1_pts:
        svg.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="3" fill="#1d4ed8"/>')

    # L2 曲线（橙）
    if len(l2_pts) >= 2:
        pl = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in l2_pts)
        svg.append(f'<polyline points="{pl}" fill="none" stroke="#ea580c" stroke-width="2.5"/>')
    for x, y in l2_pts:
        svg.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="4" fill="#ea580c"/>')
        svg.append(f'<text x="{sx(x):.1f}" y="{sy(y)-8:.1f}" font-size="10" fill="#ea580c" text-anchor="middle">{y*100:.1f}%</text>')

    # MiniCPM5-2B 参照线（若已补值）
    if MINICPM5_2B_REF:
        for key, col in [("l1_avg", "#16a34a"), ("l2_avg", "#9333ea")]:
            v = MINICPM5_2B_REF.get(key)
            if v is not None:
                py = sy(v)
                svg.append(f'<line x1="{ml}" y1="{py:.1f}" x2="{W-mr}" y2="{py:.1f}" stroke="{col}" stroke-width="1.2" stroke-dasharray="3,3"/>')

    # 图例
    ly = mt + 14
    legend = [
        ("#1d4ed8", "L1 Avg（常识推理 8 集）", "line"),
        ("#ea580c", "L2 Avg（复杂推理 6 集）", "line"),
    ]
    if MINICPM5_2B_REF:
        if MINICPM5_2B_REF.get("l1_avg") is not None:
            legend.append(("#16a34a", "MiniCPM5-2B L1", "dash"))
        if MINICPM5_2B_REF.get("l2_avg") is not None:
            legend.append(("#9333ea", "MiniCPM5-2B L2", "dash"))
    for col, lab, sty in legend:
        if sty == "line":
            svg.append(f'<line x1="{W-mr+8}" y1="{ly}" x2="{W-mr+24}" y2="{ly}" stroke="{col}" stroke-width="2"/>')
        else:
            svg.append(f'<line x1="{W-mr+8}" y1="{ly}" x2="{W-mr+24}" y2="{ly}" stroke="{col}" stroke-width="1.5" stroke-dasharray="3,3"/>')
        svg.append(f'<text x="{W-mr+28}" y="{ly+3}" font-size="9" fill="#334155">{esc(lab)}</text>')
        ly += 16
    svg.append("</svg>")
    return "\n".join(svg)


CSS = """
body{font-family:-apple-system,"Microsoft YaHei",sans-serif;margin:0 auto;padding:20px;
background:#f8fafc;color:#1e293b;max-width:1180px;line-height:1.6}
h1{color:#1e40af;border-bottom:3px solid #3b82f6;padding-bottom:10px;font-size:22px}
h2{color:#334155;margin-top:28px;font-size:18px;border-bottom:1px solid #cbd5e1;padding-bottom:5px}
table{border-collapse:collapse;width:100%;margin:14px 0;font-size:12.5px}
th,td{border:1px solid #cbd5e1;padding:5px 8px;text-align:center}
th{background:#475569;color:white}
tr:nth-child(even){background:#f1f5f9}
.avg{background:#dbeafe;font-weight:bold}
.l1h{background:#dbeafe}
.l2h{background:#fed7aa}
.na{color:#94a3b8}
.card{background:white;border:1px solid #e2e8f0;border-radius:8px;padding:14px 18px;margin:14px 0}
.chart{text-align:center;margin:18px 0}
.small{font-size:11px;color:#64748b}
code{background:#f1f5f9;padding:1px 5px;border-radius:3px;font-size:12px}
.foot{margin-top:30px;padding-top:12px;border-top:1px solid #e2e8f0;font-size:11px;color:#94a3b8;text-align:center}
"""


def build_html(l1_data, l2_data, now_str):
    l1_iters = sorted(l1_data)
    l2_iters = sorted(l2_data)
    aligned = sorted(set(l1_iters) & set(l2_iters))

    h = []
    h.append("<!DOCTYPE html><html lang='zh-CN'><head><meta charset='UTF-8'>")
    h.append("<title>BaiZe-2B 预训练 L1+L2 能力评测</title>")
    h.append(f"<style>{CSS}</style></head><body>")
    h.append("<h1>BaiZe-2B 预训练 L1+L2 能力评测</h1>")
    h.append(f"<p class='small'>生成时间：{esc(now_str)}　|　L1 {len(l1_iters)} ckpt（{l1_iters[0] if l1_iters else '—'}~{l1_iters[-1] if l1_iters else '—'}）　|　"
             f"L2 {len(l2_iters)} ckpt（{', '.join(str(i) for i in l2_iters) or '—'}）　|　zero-shot <code>limit=100</code></p>")

    # ① 评测配置
    h.append("<div class='card'><h2>① 评测配置</h2><table>")
    h.append("<tr><th>项目</th><th>说明</th></tr>")
    h.append("<tr><td>模型</td><td>BaiZe-2B（Mamba2-hybrid，2.22B 参数）</td></tr>")
    h.append("<tr><td>后端</td><td>L1：llama.cpp（GGUF F16）；L2：HF transformers</td></tr>")
    h.append("<tr><td>任务集</td><td><strong>L1 8 个</strong>（ARC-C / ARC-E / BoolQ / HellaSwag / OpenBookQA / PIQA / SciQ / Winogrande）"
             " + <strong>L2 6 个</strong>（GSM8K / MATH / HumanEval / MBPP / BBH / MMLU）</td></tr>")
    ref_cell = "MiniCPM5-2B" + ("（TODO：待补 L1/L2 数值）" if not MINICPM5_2B_REF else "")
    h.append(f"<tr><td>参照线</td><td>{ref_cell}</td></tr>")
    h.append("<tr><td>每任务样本</td><td><code>limit=100</code>（非全量），acc_stderr ≈ ±4.5%，"
             "<strong>Avg 趋势比单集绝对值更可信</strong></td></tr>")
    h.append("</table></div>")

    # ② 折线图
    h.append("<div class='card'><h2>② L1+L2 能力 vs step 折线图</h2>")
    h.append("<div class='chart'>" + build_capability_svg(l1_data, l2_data) + "</div>")
    l2_range = f"{l2_iters[0]//1000}k–{l2_iters[-1]//1000}k" if l2_iters else "—"
    h.append("<p class='small' style='text-align:center'>图1：L1 Avg（8 集常识推理，蓝）与 L2 Avg（6 集复杂推理，橙）随训练步数变化（线性轴）。"
             f"L2 有 {len(l2_iters)} 个整万检查点（{l2_range}）有评测。</p>")
    h.append("</div>")

    # ③ 能力表格
    h.append("<div class='card'><h2>③ L1+L2 能力表格</h2>")
    if not aligned:
        h.append("<p class='small'>L1/L2 暂无对齐的检查点，待评测结束后刷新。</p>")
    else:
        h.append("<table><tr><th>iter</th>")
        h.append("<th colspan='8' class='l1h'>L1 · 常识推理 8 集</th>")
        h.append("<th class='l1h'>L1 Avg</th>")
        h.append("<th colspan='6' class='l2h'>L2 · 复杂推理 6 集</th>")
        h.append("<th class='l2h'>L2 Avg</th></tr>")
        h.append("<tr><th></th>")
        for _, tn in TASKS:
            h.append(f"<th>{tn}</th>")
        h.append("<th class='avg'></th>")
        for _, tn in L2_TASKS:
            h.append(f"<th>{tn}</th>")
        h.append("<th class='avg'></th></tr>")
        for it in aligned:
            ck = l1_data[it]
            ck2 = l2_data[it]
            a = avg_acc(ck)
            a2 = avg_l2(ck2)
            h.append(f"<tr><td><strong>iter_{it}</strong></td>")
            for tkey, _ in TASKS:
                v = task_harness_metric(tkey, ck[tkey]) if tkey in ck else None
                h.append(f"<td>{v*100:.1f}</td>" if v is not None else "<td class='na'>—</td>")
            h.append(f"<td class='avg'>{a*100:.2f}</td>")
            for tkey, _ in L2_TASKS:
                v = ck2.get(tkey)
                h.append(f"<td>{v*100:.1f}</td>" if v is not None else "<td class='na'>—</td>")
            h.append(f"<td class='avg'>{a2*100:.2f}</td></tr>")
        h.append("</table>")
        h.append("<p class='small'>注：L1 取 harness-standard 口径（ARC-C/E/HellaSwag/OBQA/PIQA/SciQ 取 acc_norm，"
                 "BoolQ/Winogrande 取 acc）；L2 取 acc。均为 <code>limit=100</code>。"
                 f"L1 有 {len(l1_iters)} 个检查点（{l1_iters[0]//1000}k–{l1_iters[-1]//1000}k），本表仅列出与 L2 对齐的整万检查点。</p>")
    h.append("</div>")

    h.append(f"<div class='foot'>报告生成器：<code>run/gen_llamacpp_scaling_report.py</code>（幂等，可随评测进度反复刷新）"
             f"　|　L1 数据源：<code>gguf_iter_*_fixed_8set/results.json</code>　|　L2 数据源：<code>hf_iter_*_l2/l2_summary.json</code>"
             f"　|　{esc(now_str)}</div>")
    h.append("</body></html>")
    return "\n".join(h)


def _data_timestamp(l1_data, l2_data):
    mtimes = []
    for it in l1_data:
        dpath = os.path.join(RESULTS_BASE, CKPT_DIR_FMT.format(it=it), "results.json")
        if os.path.isfile(dpath):
            mtimes.append(os.path.getmtime(dpath))
    for it in l2_data:
        spath = os.path.join(RESULTS_BASE, L2_DIR_FMT.format(it=it), "l2_summary.json")
        if os.path.isfile(spath):
            mtimes.append(os.path.getmtime(spath))
    if not mtimes:
        return "（待评测数据就绪后刷新）"
    return datetime.datetime.fromtimestamp(max(mtimes)).strftime("%Y-%m-%d %H:%M:%S")


def main():
    l1_data = load_results()
    l2_data = load_l2_results()
    now_str = _data_timestamp(l1_data, l2_data)
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(build_html(l1_data, l2_data, now_str))
    sz = os.path.getsize(REPORT_PATH)
    print(f"[OK] {REPORT_PATH}  ({sz} B, L1={len(l1_data)} ckpt, L2={len(l2_data)} ckpt)")
    aligned = sorted(set(l1_data) & set(l2_data))
    for it in aligned:
        print(f"  iter_{it}: L1 Avg={fmt_pct(avg_acc(l1_data[it]))}  L2 Avg={fmt_pct(avg_l2(l2_data[it]))}")


if __name__ == "__main__":
    main()
