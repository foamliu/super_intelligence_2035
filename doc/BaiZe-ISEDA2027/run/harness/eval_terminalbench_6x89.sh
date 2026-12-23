#!/bin/bash
# eval_terminalbench_6x89.sh — TerminalBench 2.1 6×89 评测收口（parse harbor result.json → 报告）
#
# 用法：bash eval_terminalbench_6x89.sh <RUN_TAG> [MODEL]
#   例：bash eval_terminalbench_6x89.sh 1214_doubao_tb6x89 doubao-seed-2.0-pro-cloud
#
# 判分口径（与 gen_report_tb_7way_final.py 一致）：
#   result.json → stats.evals.*.reward_stats.reward["1.0"]（task_name 去掉 __hash 后缀）
#   infra（429/quota/超时/环境异常）单列，不计入能力 Pass@1。

set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
JOBS_ROOT="$HERE/terminalbench"
RUN_TAG="${1:?用法: bash $0 <RUN_TAG> [MODEL]}"
MODEL="${2:-doubao-seed-2.0-pro-cloud}"

ARMS=("zhulong" "zhulong" "zhulong-policy" "zhulong-policy" "cline-patched" "qiming")
ARM_DISP=("zhulong-none-low" "zhulong-none-medium" "zhulong-policy-low" "zhulong-policy-medium" "cline-patched-medium" "qiming")
ARM_META=("无policy/low" "无policy/medium" "policy/low" "policy/medium" "无policy/medium" "N/A")

python3 - "$RUN_TAG" "$MODEL" "$JOBS_ROOT" "$HERE" <<'PYEOF'
import json, glob, os, sys
from math import comb

run_tag, model, jobs_root, here = sys.argv[1:5]
# arm key = 唯一臂名（arm_disp），jobs dir 按 arm 下标 jobs_arm<i>_<run_tag>（launch 脚本写入）
arm_disp = ["zhulong-none-low","zhulong-none-medium","zhulong-policy-low","zhulong-policy-medium","cline-patched-medium","qiming"]
arm_meta = ["无policy/low","无policy/medium","policy/low","policy/medium","无policy/medium","N/A"]

TB_DIR = os.path.expanduser("~/terminal-bench")
official = sorted(d for d in os.listdir(TB_DIR)
                  if os.path.isdir(os.path.join(TB_DIR, d)) and not d.startswith("."))
N_OFF = len(official)  # 89

matrix = {}; errstat = {}; cover = {}
for i, h in enumerate(arm_disp):
    errstat[h] = {}
    jd = f"{jobs_root}/jobs_arm{i}_{run_tag}"
    # 去重计数（2026-12-14 用户令）：只认「全量轮（最新 job 目录）」，跨轮/多 json 不重复叠加。
    # 每臂 job 目录下有 3 个子目录（canary 11-40 / canary 12-07 / 全量 13-44），取最新一个 = 全量轮。
    rounds = sorted(d for d in glob.glob(f"{jd}/*") if os.path.isdir(d))
    full_round = rounds[-1] if rounds else None
    cover[h] = 0
    if full_round:
        # 全量轮内的 task 目录（`*__*`）按 task_name 去重 = 完成数
        task_dirs = [d for d in os.listdir(full_round)
                     if "__" in d and os.path.isdir(os.path.join(full_round, d))]
        cover[h] = len(task_dirs)
        for td in task_dirs:
            rf = os.path.join(full_round, td, "result.json")
            if not os.path.exists(rf):
                continue
            r = json.load(open(rf))
            b = r.get("task_name") or td.split("__")[0]
            exc = r.get("exception_info")
            vr = r.get("verifier_result")
            if exc is not None:
                # infra：异常不计入能力 Pass@1，单列（铁律 2）
                et = exc.get("exception_type") if isinstance(exc, dict) else (
                    exc if isinstance(exc, str) else "AgentError")
                errstat[h][et] = errstat[h].get(et, 0) + 1
                matrix.setdefault(b, {}).setdefault(h, 0)
                continue
            if vr is None:
                matrix.setdefault(b, {}).setdefault(h, 0)
                continue
            rew = vr.get("rewards", {}).get("reward")
            if rew == 1.0:
                matrix.setdefault(b, {})[h] = 1
            else:
                matrix.setdefault(b, {}).setdefault(h, 0)
tasks = sorted(matrix.keys())
N_EVAL = len(tasks)
MISSING = sorted(set(official) - set(tasks))
for t in official:
    matrix.setdefault(t, {})

def rate(h): return sum(1 for t in tasks if matrix[t].get(h) == 1)

# 2026-12-15 RCA：zhulong-none 臂（arm0/1）无命令执行工具（run_approved_command 仅由
# agent-policy-engine 插件提供），agent 的 shell 调用被逐条拒绝（unavailable tool）。
# 该臂数字标 suspect，不得用于 policy 消融 / 能力结论，修复重跑后再出数。
SUSPECT = {"zhulong-none-low", "zhulong-none-medium"}

def mcnemar(a, b):
    n01 = sum(1 for t in tasks if matrix[t].get(a) == 0 and matrix[t].get(b) == 1)
    n10 = sum(1 for t in tasks if matrix[t].get(a) == 1 and matrix[t].get(b) == 0)
    n = n01 + n10
    if n == 0: return 1.0, n01, n10
    p = 2 * sum(comb(n, i) for i in range(min(n01, n10) + 1)) / (2 ** n)
    return p, n01, n10

def sig(p):
    if p < 0.001: return f'{p:.4f} ***'
    if p < 0.01: return f'{p:.4f} **'
    if p < 0.05: return f'{p:.4f} *'
    return f'{p:.4f} ns'

CSS = """body{font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:#f5f6f8;color:#222;margin:0;padding:24px;max-width:1180px;margin:0 auto;line-height:1.6}
h1{font-size:1.5rem;border-bottom:3px solid #2b6cb0;padding-bottom:8px}
h2{font-size:1.2rem;color:#2b6cb0;margin-top:32px;border-left:5px solid #2b6cb0;padding-left:10px}
.card{background:#fff;border:1px solid #e2e8f0;border-radius:8px;padding:18px 22px;margin:14px 0}
.tldr{background:#ebf8ff;border:1px solid #bee3f8;border-radius:8px;padding:16px 20px;margin:16px 0}
table{border-collapse:collapse;width:100%;font-size:.85rem;background:#fff;margin:10px 0}
th,td{border:1px solid #e2e8f0;padding:6px 8px;text-align:center}
th{background:#edf2f7;font-weight:600} tr:nth-child(even){background:#f7fafc}
td.l{text-align:left} td.pass{background:#c6f6d5;font-weight:700;color:#22543d}
code{background:#edf2f7;padding:1px 5px;border-radius:3px;font-size:.82rem}
.foot{color:#999;font-size:.78rem;margin-top:40px;border-top:1px solid #e2e8f0;padding-top:12px}"""

H = []
H.append(f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>Terminal-Bench 2.1 · 6 臂横评</title><style>{CSS}</style></head><body>')
H.append(f'<h1>Terminal-Bench 2.1 · 6 臂横评报告</h1>')
H.append(f'<div class="card">生成时间：{run_tag} · 模型：{model} · 评测集：Terminal-Bench 2.1 官方 {N_OFF} 题（可评测 {N_EVAL}，缺镜像 {MISSING if MISSING else "无"}）</div>')
H.append(f'<div class="tldr"><h3>6 臂与 SWE-bench 6×500 一致：</h3><ul>'
        f'<li>zhulong ×4（无 policy low/medium + policy low/medium）+ cline-patched + qiming</li>'
        f'<li>判分：harbor verifier reward["1.0"]（task_name 去 __hash），infra（429/quota/超时）单列不计入能力 Pass@1</li>'
        f'<li>⚠️ <b>zhulong-none-low / zhulong-none-medium 标记 suspect（pending RCA）</b>：'
        f'RCA（2026-12-15）证实该两臂无命令执行工具（<code>run_approved_command</code> 仅由 agent-policy-engine 插件提供），'
        f'agent 的 shell 调用被逐条拒绝（unavailable tool，arm0=98 次 / arm1=93 次），无法在容器内执行任何命令。'
        f'故其 Pass@1 属 harness 配置缺陷，非能力差异，<b>不得</b>用于「有无 policy」消融或模型能力结论，修复重跑后再出数。</li></ul></div>')

H.append('<h2>一、结果总表（分母 = 官方 89 题；非infra口径 = 89−infra）</h2><div class="card"><table>')
H.append('<tr><th>arm</th><th>harness</th><th>policy/thinking</th><th>Pass@1 (89)</th><th>通过率</th><th>Pass@1 (非infra)</th><th>通过率(非infra)</th><th>异常数</th><th>标注</th></tr>')
rows = []
for i, h in enumerate(arm_disp):
    r = rate(h)
    rows.append((r, i, h))
for r, i, h in sorted(rows, reverse=True):
    es = sum(errstat[h].values())
    dn = N_OFF - es
    flag = '<span style="color:#b7791f;font-weight:700">suspect/RCA</span>' if h in SUSPECT else ''
    H.append(f'<tr><td>{i}</td><td class="l">{h}</td><td class="l">{arm_meta[i]}</td>'
             f'<td class="pass">{r}/{N_OFF}</td><td>{r/N_OFF*100:.1f}%</td>'
             f'<td>{r}/{dn}</td><td>{r/dn*100:.1f}%</td><td>{es}</td><td>{flag}</td></tr>')
H.append('</table></div>')

H.append('<h2>二、逐题配对 McNemar（可评测子集）</h2><div class="card"><table>')
H.append('<tr><th class="l">A</th><th class="l">B</th><th>A失B过</th><th>A过B失</th><th>p</th></tr>')
for i in range(6):
    for j in range(i + 1, 6):
        p, n01, n10 = mcnemar(arm_disp[i], arm_disp[j])
        H.append(f'<tr><td class="l">{arm_disp[i]}</td><td class="l">{arm_disp[j]}</td><td>{n01}</td><td>{n10}</td><td>{sig(p)}</td></tr>')
H.append('</table></div>')

H.append('<h2>三、异常（infra）归因</h2><div class="card"><table>')
H.append('<tr><th class="l">harness</th><th class="l">异常类型</th><th>数量</th></tr>')
for h in arm_disp:
    for et, cnt in sorted(errstat[h].items(), key=lambda x: -x[1]):
        H.append(f'<tr><td class="l">{h}</td><td class="l">{et}</td><td>{cnt}</td></tr>')
H.append('</table><p>infra 异常（429/quota/timeout/env）不计入 Pass@1（铁律 2）。</p></div>')

H.append(f'<div class="foot">数据源：{jobs_root}/jobs_&lt;harness&gt;_{run_tag}/*/result.json · 官方题集 ~/terminal-bench/（{N_OFF} dirs）。</div>')
H.append('</body></html>')
html = "\n".join(H)
out = os.path.join(here, "reports", f"report_terminalbench_6x89_{run_tag}_zh.html")
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w").write(html)
print(f"WROTE {out} ({len(html)} bytes)")

# 控制台 summary
print(f"\n=== TerminalBench 6x89 summary ({run_tag}) ===")
for i, h in enumerate(arm_disp):
    r = rate(h)
    es = sum(errstat[h].values())
    dn = N_OFF - es
    flag = ' [SUSPECT]' if h in SUSPECT else ''
    print(f"  arm{i} {arm_disp[i]:22s} {r}/{N_OFF} ({r/N_OFF*100:.1f}%)  非infra {r}/{dn} ({r/dn*100:.1f}%)  err={es}{flag}")
PYEOF
