#!/usr/bin/env python3
"""TB 2.1 7-way 报告生成器（arm0-5 + arm6 = qiming 英文）。

2026-12-27 用户令：语言普适性 ablation 5/6 路 → 合成 7-way 报告。TB 组用 89 题口径，
格式对齐 report_harness_6way_doubao_pro_500_1211_doubao6x500_zh.html 风格。

7 臂 = zhulong×4（无policy low/medium + policy low/medium）+ cline-patched + qiming 中文
      + qiming 英文（--lang en，唯一自变量增量 = system prompt 语言）。

判分口径（与 eval_terminalbench_6x89.sh / gen_report_tb_arm6_vs_arm5.py 一致）：
  result.json → verifier_result.rewards.reward == 1.0（task_name 去 __hash）⇒ pass
  exception_info is not None ⇒ infra（不计入能力 Pass@1，铁律 2）
  只认最新 job 目录（全量轮），跨轮去重（canary 轮不叠加）。

输出：run/reports/report_harness_7way_doubao_tb89_1219_doubao_tb6x89_zh.html
"""
import json, glob, os
from math import comb, erfc, sqrt
from pathlib import Path
from datetime import datetime

HERE = Path(__file__).resolve().parent
JOBS_ROOT = HERE / "terminalbench"
RUN_REPORTS = HERE.parent / "reports"

MODEL = "doubao-seed-2.0-pro-cloud"
N_OFF = 89
RUN_TAG = "1219_doubao_tb6x89"
ARM6_RUN_TAG = "1222_doubao_tb6x89_arm6_en"

# arm 0-5 与 SWE-bench 6×500 一致；arm6 = qiming 英文
CONFIGS = [
    {"arm": 0, "disp": "zhulong-none-low", "harness": "zhulong", "policy": "none", "thinking": "low", "lang": ""},
    {"arm": 1, "disp": "zhulong-none-medium", "harness": "zhulong", "policy": "none", "thinking": "medium", "lang": ""},
    {"arm": 2, "disp": "zhulong-policy-low", "harness": "zhulong", "policy": "policy", "thinking": "low", "lang": ""},
    {"arm": 3, "disp": "zhulong-policy-medium", "harness": "zhulong", "policy": "policy", "thinking": "medium", "lang": ""},
    {"arm": 4, "disp": "cline-patched-medium", "harness": "cline-patched", "policy": "none", "thinking": "medium", "lang": ""},
    {"arm": 5, "disp": "qiming", "harness": "qiming", "policy": "none", "thinking": "none", "lang": "zh"},
    {"arm": 6, "disp": "qiming-en", "harness": "qiming", "policy": "none", "thinking": "none", "lang": "en"},
]

SUSPECT = {"zhulong-none-low", "zhulong-none-medium"}


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return b, c, 0.0, 1.0
    k = min(b, c)
    p = 2 * sum(comb(n, i) for i in range(k + 1)) * (0.5 ** n)
    p = min(p, 1.0)
    chi2 = 0.0
    if n >= 25:
        chi2 = abs(b - c) ** 2 / n
        p = erfc(sqrt(chi2 / 2))
    return b, c, round(chi2, 3), round(p, 4)


def jobs_dir_for(cfg):
    if cfg["arm"] == 6:
        return JOBS_ROOT / f"jobs_arm6_{ARM6_RUN_TAG}"
    return JOBS_ROOT / f"jobs_arm{cfg['arm']}_{RUN_TAG}"


def scan_tasks(cfg):
    """返回 (pass:set, fail:set, infra:set)。只认最新 job 目录，跨轮去重。"""
    jd = jobs_dir_for(cfg)
    pset, fset, iset = set(), set(), set()
    if not jd.is_dir():
        return pset, fset, iset
    rounds = sorted(d for d in jd.iterdir() if d.is_dir())
    if not rounds:
        return pset, fset, iset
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
            iset.add(task)
            continue
        vr = r.get("verifier_result")
        if vr is None:
            iset.add(task)
            continue
        rew = vr.get("rewards", {}).get("reward")
        if rew == 1.0:
            pset.add(task)
        else:
            fset.add(task)
    return pset, fset, iset


def main():
    arms = {}
    for cfg in CONFIGS:
        p, f, i = scan_tasks(cfg)
        arms[cfg["arm"]] = {"pass": p, "fail": f, "infra": i, "cfg": cfg}

    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    rows_html = ""
    ordered = sorted(CONFIGS, key=lambda c: -(len(arms[c["arm"]]["pass"]) / N_OFF))
    for cfg in ordered:
        a = arms[cfg["arm"]]
        p, f, i = a["pass"], a["fail"], a["infra"]
        dn = len(p) + len(f)  # 非 infra 分母
        rate = len(p) / N_OFF * 100.0
        rate_noninfra = len(p) / dn * 100.0 if dn else 0.0
        cfgstr = f"{cfg['harness']}/{cfg['policy']}/{cfg['thinking']}"
        if cfg["arm"] == 5:
            cfgstr += "（中文）"
        elif cfg["arm"] == 6:
            cfgstr += "（英文）"
        flag = '<span style="color:#b7791f;font-weight:700">suspect/RCA</span>' if cfg["disp"] in SUSPECT else ""
        rows_html += (
            f"<tr><td>arm{cfg['arm']}</td><td>{cfgstr}</td><td>{N_OFF}</td>"
            f"<td>{len(p)}/{N_OFF}</td><td><strong>{rate:.1f}%</strong></td>"
            f"<td>{dn}</td><td>{rate_noninfra:.1f}%</td><td>{len(i)}</td><td>{flag}</td></tr>\n"
        )

    # 核心结论
    a5 = arms[5]; a6 = arms[6]
    p5, f5 = a5["pass"], a5["fail"]
    p6, f6 = a6["pass"], a6["fail"]
    r5 = len(p5) / (len(p5) + len(f5)) * 100.0
    r6 = len(p6) / (len(p6) + len(f6)) * 100.0
    delta = r6 - r5
    b = len(f5 & p6)      # 救回：zh fail → en pass
    c = len(p5 & f6)      # 退化：zh pass → en fail
    d = len(f5 & f6)      # 双 fail
    zh_fail_total = b + d
    rescue = b / zh_fail_total * 100.0 if zh_fail_total else 0.0
    bb, cc, chi2, p = mcnemar_exact(b, c)
    sig = "显著" if p < 0.05 else "不显著"

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>7-way 消融实验报告（Terminal-Bench 2.1 · 89 题 · {MODEL} · arm0-5 + arm6=Qiming 英文）</title>
<style>
body {{ font-family: -apple-system, "Segoe UI", Roboto, "Noto Sans SC", sans-serif;
       max-width: 1400px; margin: 0 auto; padding: 20px; color: #222; line-height: 1.6; }}
h1 {{ color: #1a3a5c; border-bottom: 3px solid #1a3a5c; padding-bottom: 8px; font-size: 1.5em; }}
h2 {{ color: #1a3a5c; margin-top: 32px; font-size: 1.2em; border-left: 4px solid #4a90d9; padding-left: 10px; }}
table {{ border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 0.85em; }}
th, td {{ border: 1px solid #ccc; padding: 5px 8px; text-align: center; }}
th {{ background: #1a3a5c; color: #fff; font-weight: 600; }}
tr:nth-child(even) {{ background: #f4f7fa; }}
.note {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 10px 14px; margin: 12px 0; font-size: 0.9em; }}
.obs {{ background: #e8f5e9; border-left: 4px solid #4caf50; padding: 10px 14px; margin: 10px 0; font-size: 0.9em; }}
.meta {{ color: #666; font-size: 0.85em; margin-bottom: 16px; }}
</style></head><body>
<h1>7-way 消融实验报告（Terminal-Bench 2.1 · 89 题 · {MODEL} · arm0-5 + arm6=Qiming 英文）</h1>

<div class="meta">
生成时间：{now} ｜ 模型：{MODEL} ｜ Run Tag：{RUN_TAG}（arm0-5） / {ARM6_RUN_TAG}（arm6） ｜ 评测集：Terminal-Bench 2.1 官方 {N_OFF} 题<br>
arm0-3 = zhulong（policy x thinking 2×2=4）；arm4 = cline-patched 基线；arm5 = Qiming 中文基线；<b>arm6 = Qiming 英文</b>。
唯一自变量 = harness / policy / thinking；arm6 相对 arm5 的唯一自变量增量 = system prompt 语言（en 逐字等价翻译）。
</div>

<h2>核心结论</h2>
<div class="obs" style="background:#e6f7ff;border-left-color:#1890ff">
<p><strong>1. 语言（arm6 英文 vs arm5 中文）</strong>：英文评分比中文 {delta:+.1f}pp（{r5:.1f}%→{r6:.1f}%），
救回率 {rescue:.1f}%（{b}/{zh_fail_total}，中文 fail→英文 pass），退化 {c}，
McNemar 配对 b={b}/c={c} p={p} ⇒ {sig}。</p>
<p><strong>2. 口径</strong>：harbor 判分 reward==1.0；exception_info⇒infra 单列（不计入能力 Pass@1，铁律 2）；只认最新 job 目录（全量轮）跨轮去重。</p>
</div>

<h2>主表：7 臂 Pass@1（{RUN_TAG} + {ARM6_RUN_TAG}，{N_OFF} 题）</h2>
<table>
<thead><tr><th>臂</th><th>配置</th><th>n</th><th>Pass@1</th><th>通过率(89)</th>
<th>非infra分母</th><th>通过率(非infra)</th><th>infra 异常数</th><th>标注</th></tr></thead>
<tbody>{rows_html}</tbody></table>
<div class="meta">
Pass@1 分母 = 官方 89 题（含 infra）；非infra口径 = 89−infra 异常数。<br>
⚠️ zhulong-none-low / zhulong-none-medium 标记 suspect（RCA 2026-12-15：该两臂无命令执行工具，
agent 的 shell 调用被逐条拒绝，属 harness 配置缺陷，非能力差异）。
</div>

<div class="note"><p><strong>归档信息</strong>：TB 2.1 走 harbor 框架，交互轨迹 / result.json 落 NFS：<br>
• arm0-5：<code>terminalbench/jobs_arm&lt;id&gt;_{RUN_TAG}/</code><br>
• arm6（qiming 英文）：<code>terminalbench/jobs_arm6_{ARM6_RUN_TAG}/</code><br>
官方题集：<code>~/terminal-bench/</code>（89 dirs）。如需评测轨迹请联系 Paul Liu。</p></div>

</body></html>"""

    out = RUN_REPORTS / f"report_harness_7way_doubao_tb89_{RUN_TAG}_zh.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)

    summary = {
        "model": MODEL, "denom": N_OFF, "run_tag": RUN_TAG, "arm6_run_tag": ARM6_RUN_TAG,
        "n_arms": len(CONFIGS), "generated": now,
        "rows": [
            {"arm": cfg["arm"], "disp": cfg["disp"], "harness": cfg["harness"],
             "policy": cfg["policy"], "thinking": cfg["thinking"], "lang": cfg["lang"],
             "pass": len(arms[cfg["arm"]]["pass"]),
             "fail": len(arms[cfg["arm"]]["fail"]),
             "infra": len(arms[cfg["arm"]]["infra"])}
            for cfg in CONFIGS
        ],
        "arm6_vs_arm5": {"b_rescue": b, "c_degrade": c, "rescue_rate_pct": round(rescue, 1),
                          "mcnemar_p": p, "verdict": sig},
    }
    jout = HERE / "reports" / f"ablation_7way_doubao_tb89_{RUN_TAG}_summary.json"
    jout.parent.mkdir(parents=True, exist_ok=True)
    jout.write_text(json.dumps(summary, indent=2, ensure_ascii=False))

    print(f"[gen_report_tb_7way] {out} ({len(html)}B)")
    print(f"  arm5 中文={r5:.1f}% ({len(p5)}/{len(p5)+len(f5)})  arm6 英文={r6:.1f}% ({len(p6)}/{len(p6)+len(f6)})  delta={delta:+.1f}pp")
    print(f"  救回 b={b} 退化 c={c} 救回率={rescue:.1f}%  McNemar p={p}  sig={sig}")
    for cfg in ordered:
        a = arms[cfg["arm"]]
        print(f"  arm{cfg['arm']} {cfg['disp']:22s} pass={len(a['pass'])}/{N_OFF}  infra={len(a['infra'])}")


if __name__ == "__main__":
    main()
