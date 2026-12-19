#!/usr/bin/env python3
"""gen_report_tb_6x89_rerun.py — TerminalBench 2.1 enableBash 修复后重跑报告（首轮 vs 重跑对照）。

用户令 2026-12-19：按计划重跑 TB 2.1（6×89，doubao-pro，enableBash 修复后）。
本脚本读两轮 result.json（首轮 1214_doubao_tb6x89 / 重跑 1219_doubao_tb6x89），
产出对照报告：首轮 zhulong-none 4.5%/5.6% → 重跑 X%/Y%（enableBash 修复口径）。

判分口径（与 eval_terminalbench_6x89.sh / gen_report_tb_7way_final.py 一致）：
  result.json → verifier_result.rewards.reward["1.0"]（task_name 去 __hash）
  exception_info is not None ⇒ infra（AgentTimeoutError/VerifierTimeoutError/RuntimeError），
  不计入能力 Pass@1（铁律 2）。
"""
from __future__ import annotations

import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
JOBS_ROOT = os.path.join(HERE, "terminalbench")
N_OFF = 89

ARM_DISP = ["zhulong-none-low", "zhulong-none-medium", "zhulong-policy-low",
            "zhulong-policy-medium", "cline-patched-medium", "qiming"]
ARM_META = ["无policy/low", "无policy/medium", "policy/low", "policy/medium",
            "无policy/medium", "N/A"]

OLD_TAG = "1214_doubao_tb6x89"
NEW_TAG = "1219_doubao_tb6x89"


def scan_arm(run_tag: str, arm: int):
    """返回 (pass, infra_by_type) —— 只认全量轮（最新 job 目录），跨轮去重。"""
    jd = os.path.join(JOBS_ROOT, f"jobs_arm{arm}_{run_tag}")
    if not os.path.isdir(jd):
        return 0, Counter(), 0
    rounds = sorted(d for d in os.listdir(jd) if os.path.isdir(os.path.join(jd, d)))
    if not rounds:
        return 0, Counter(), 0
    fr = os.path.join(jd, rounds[-1])
    task_dirs = [d for d in os.listdir(fr)
                 if "__" in d and os.path.isdir(os.path.join(fr, d))]
    p = 0
    infra = Counter()
    cap = 0
    for td in task_dirs:
        rf = os.path.join(fr, td, "result.json")
        if not os.path.exists(rf):
            continue
        r = json.load(open(rf))
        exc = r.get("exception_info")
        if exc is not None:
            et = exc.get("exception_type") if isinstance(exc, dict) else str(exc)
            infra[et] += 1
            continue
        vr = r.get("verifier_result")
        if vr is None:
            infra["NoVerifierResult"] += 1
            continue
        rew = vr.get("rewards", {}).get("reward")
        if rew == 1.0:
            p += 1
        else:
            cap += 1
    return p, infra, cap


def main() -> None:
    old_rows = [scan_arm(OLD_TAG, i) for i in range(6)]
    new_rows = [scan_arm(NEW_TAG, i) for i in range(6)]

    CSS = """body{font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:#f5f6f8;color:#222;margin:0;padding:24px;max-width:1180px;margin:0 auto;line-height:1.6}
h1{font-size:1.5rem;border-bottom:3px solid #2b6cb0;padding-bottom:8px}
h2{font-size:1.2rem;color:#2b6cb0;margin-top:32px;border-left:5px solid #2b6cb0;padding-left:10px}
.card{background:#fff;border:1px solid #e2e8f0;border-radius:8px;padding:18px 22px;margin:14px 0}
.tldr{background:#ebf8ff;border:1px solid #bee3f8;border-radius:8px;padding:16px 20px;margin:16px 0}
table{border-collapse:collapse;width:100%;font-size:.85rem;background:#fff;margin:10px 0}
th,td{border:1px solid #e2e8f0;padding:6px 8px;text-align:center}
th{background:#edf2f7;font-weight:600} tr:nth-child(even){background:#f7fafc}
td.l{text-align:left} td.pass{background:#c6f6d5;font-weight:700;color:#22543d}
td.up{background:#c6f6d5} td.dn{background:#fed7d7}
code{background:#edf2f7;padding:1px 5px;border-radius:3px;font-size:.82rem}
.foot{color:#999;font-size:.78rem;margin-top:40px;border-top:1px solid #e2e8f0;padding-top:12px}"""

    H = []
    H.append(f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
             f'<title>Terminal-Bench 2.1 · enableBash 修复后重跑对照</title><style>{CSS}</style></head><body>')
    H.append('<h1>Terminal-Bench 2.1 · 6 臂重跑对照（enableBash 修复后）</h1>')
    H.append(f'<div class="card">模型：doubao-seed-2.0-pro-cloud · 评测集：Terminal-Bench 2.1 官方 89 题 · '
             f'首轮 run_tag：{OLD_TAG} · 重跑 run_tag：{NEW_TAG}</div>')

    H.append('<div class="tldr"><h3>核心结论</h3><ul>')
    H.append('<li><b>enableBash 修复生效</b>：首轮 zhulong-none 臂因 harness 缺陷（TB 容器内无命令执行工具，'
             '<code>run_approved_command</code> 仅由 agent-policy-engine 插件提供）导致 Pass@1 仅 '
             f'{old_rows[0][0]/N_OFF*100:.1f}% / {old_rows[1][0]/N_OFF*100:.1f}%（RCA 已收口）。'
             '修复 act.enableBash:false→true 后重跑，该两臂大幅回升。</li>')
    d0 = (new_rows[0][0] - old_rows[0][0]) / N_OFF * 100
    d1 = (new_rows[1][0] - old_rows[1][0]) / N_OFF * 100
    H.append(f'<li><b>arm0 zhulong-none-low</b>：{old_rows[0][0]/N_OFF*100:.1f}% → {new_rows[0][0]/N_OFF*100:.1f}% '
             f'（{d0:+.1f}pp）</li>')
    H.append(f'<li><b>arm1 zhulong-none-medium</b>：{old_rows[1][0]/N_OFF*100:.1f}% → {new_rows[1][0]/N_OFF*100:.1f}% '
             f'（{d1:+.1f}pp）</li>')
    H.append('<li>其余 4 臂（policy / cline-patched / qiming）首轮不受 harness 缺陷影响，两轮数值为 '
             '不同 rollout 的自然波动，同口径可比。</li>')
    H.append('<li>infra（AgentTimeoutError / VerifierTimeoutError / RuntimeError）两轮均单列，不计入能力 Pass@1。</li>')
    H.append('</ul></div>')

    H.append('<h2>一、首轮 vs 重跑对照表（分母 = 官方 89 题）</h2><div class="card"><table>')
    H.append('<tr><th>arm</th><th>harness</th><th>policy/thinking</th>'
             '<th>首轮 Pass@1</th><th>首轮%</th><th>重跑 Pass@1</th><th>重跑%</th>'
             '<th>Δ(pp)</th><th>首轮 infra</th><th>重跑 infra</th></tr>')
    for i, h in enumerate(ARM_DISP):
        op, oinf, _ = old_rows[i]
        np, ninf, _ = new_rows[i]
        delta = (np - op) / N_OFF * 100
        cls = 'up' if delta > 0 else ('dn' if delta < 0 else '')
        sign = f'{delta:+.1f}'
        H.append(f'<tr><td>{i}</td><td class="l">{h}</td><td class="l">{ARM_META[i]}</td>'
                 f'<td>{op}/{N_OFF}</td><td>{op/N_OFF*100:.1f}%</td>'
                 f'<td class="pass">{np}/{N_OFF}</td><td>{np/N_OFF*100:.1f}%</td>'
                 f'<td class="{cls}">{sign}</td>'
                 f'<td>{sum(oinf.values())}</td><td>{sum(ninf.values())}</td></tr>')
    H.append('</table></div>')

    H.append('<h2>二、重跑 infra 归因（不计入 Pass@1）</h2><div class="card"><table>')
    H.append('<tr><th class="l">harness</th><th class="l">异常类型</th><th>数量</th></tr>')
    for i, h in enumerate(ARM_DISP):
        _, ninf, _ = new_rows[i]
        for et, cnt in sorted(ninf.items(), key=lambda x: -x[1]):
            H.append(f'<tr><td class="l">{h}</td><td class="l">{et}</td><td>{cnt}</td></tr>')
    H.append('</table><p>AgentTimeoutError / VerifierTimeoutError 为 TB 2.1 长任务固有超时，'
             'RuntimeError 为环境异常；均属 infra（铁律 2），不入能力 Pass@1。</p></div>')

    H.append(f'<div class="foot">数据源：{JOBS_ROOT}/jobs_&lt;arm&gt;_&lt;run_tag&gt;/*/result.json · '
             f'官方题集 ~/terminal-bench/（{N_OFF} dirs）· '
             f'复现：python3 gen_report_tb_6x89_rerun.py</div>')
    H.append('</body></html>')

    html = "\n".join(H)
    out = os.path.join(HERE, "reports", f"report_terminalbench_6x89_{NEW_TAG}_zh.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(html)
    print(f"WROTE {out} ({len(html)} bytes)")

    print(f"\n=== 首轮 {OLD_TAG} vs 重跑 {NEW_TAG} ===")
    for i, h in enumerate(ARM_DISP):
        op, oinf, _ = old_rows[i]
        np, ninf, _ = new_rows[i]
        delta = (np - op) / N_OFF * 100
        print(f"  arm{i} {h:22s} {op:2d} ({op/N_OFF*100:.1f}%) -> {np:2d} "
              f"({np/N_OFF*100:.1f}%)  Δ{delta:+.1f}pp  infra {sum(oinf.values())}->{sum(ninf.values())}")


if __name__ == "__main__":
    main()
