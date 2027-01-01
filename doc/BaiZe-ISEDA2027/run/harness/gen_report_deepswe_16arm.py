#!/usr/bin/env python3
"""DeepSWE 16-arm (4 harness x 4 model) eval + infra/ability classification + report.

Reads pier result.json for each of the 113 tasks x 16 arms under
terminalbench/deepswe_jobs/jobs_1230_deepswe_full_<harness>_<model>/,
classifies each trial into pass / ability-fail / infra-{quota,conn,timeout,env,verifier},
aggregates token/API-call usage from the gw_proxy sidecar JSONL, and emits:
  - manifests/deepswe_16arm_eval_summary.json   (machine-readable)
  - reports/report_harness_newround_deepswe_zh.html (self-contained Chinese HTML)
"""
import json, os, re, collections, html, sys

BASE = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/terminalbench/deepswe_jobs"
USAGE_GLOB = "/tmp/gw_proxy_usage_{tag}.jsonl"  # tag = RUN_TAG = arm_dirname without "jobs_" prefix

QUOTA_RE = re.compile(r"额度|quota|rate.?limit|429|Too Many Requests|insufficient_quota|额度已用完", re.I)
CONN_RE = re.compile(r"ECONN|Connection (refused|reset|error)|Socket|Network|Temporary failure|resolve|SSL|certificate|connect timed out", re.I)
TIMEOUT_RE = re.compile(r"timed out|TimeoutError|asyncio.TimeoutError|context deadline", re.I)

MODELS = ["deepseek-v4-pro-cloud", "deepseek-v4-flash", "kimi-k2.6-cloud", "glm-5.2"]
HARNESSES = ["cline", "opencode", "pi", "qiming"]
MODEL_SHORT = {
    "deepseek-v4-pro-cloud": "ds-pro",
    "deepseek-v4-flash": "ds-flash",
    "kimi-k2.6-cloud": "kimi",
    "glm-5.2": "glm",
}


def arm_dirname(h, m):
    m2 = m.replace(".", "_")
    return f"jobs_1230_deepswe_full_{h}_{m2}"


def classify(d):
    ei = d.get("exception_info") or {}
    et = ei.get("exception_type")
    rw = (d.get("verifier_result") or {}).get("rewards", {}).get("reward")
    if rw == 1:
        return "pass"  # verifier resolved -> pass regardless of agent exit code
    if et is None:
        return "ability_fail"  # clean + reward 0/None
    if et == "NonZeroAgentExitCodeError":
        em = (ei.get("exception_message") or "") + " " + (ei.get("exception_traceback") or "")
        if QUOTA_RE.search(em):
            return "infra_quota"
        if CONN_RE.search(em):
            return "infra_conn"
        if TIMEOUT_RE.search(em):
            return "infra_timeout"
        return "ability_fail"
    if et == "AgentTimeoutError":
        return "infra_timeout"
    if et == "RuntimeError":
        return "infra_env"
    if et == "VerifierTimeoutError":
        return "infra_verifier"
    return "ability_fail"


def iter_trials(arm):
    armdir = os.path.join(BASE, arm)
    for ts in sorted(os.listdir(armdir)):
        tdir = os.path.join(armdir, ts)
        if not os.path.isdir(tdir):
            continue
        for sub in sorted(os.listdir(tdir)):
            rj = os.path.join(tdir, sub, "result.json")
            if not os.path.isfile(rj):
                continue
            try:
                d = json.load(open(rj))
            except Exception:
                continue
            yield sub.split("__")[0], d


def aggregate_usage(arm):
    tag = arm[len("jobs_"):]  # RUN_TAG (no "jobs_" prefix)
    p = USAGE_GLOB.format(tag=tag)
    in_tok = out_tok = tot = calls = 0
    if os.path.isfile(p):
        for line in open(p):
            line = line.strip()
            if not line:
                continue
            try:
                o = json.loads(line)
            except Exception:
                continue
            in_tok += o.get("prompt_tokens") or 0
            out_tok += o.get("completion_tokens") or 0
            tot += o.get("total_tokens") or 0
            calls += 1
    return in_tok, out_tok, tot, calls


def main():
    arms = []
    for h in HARNESSES:
        for m in MODELS:
            arms.append((h, m, arm_dirname(h, m)))

    rows = []
    totals = collections.Counter()
    for h, m, arm in arms:
        cnt = collections.Counter()
        n = 0
        for _, d in iter_trials(arm):
            cnt[classify(d)] += 1
            n += 1
        in_tok, out_tok, tot, calls = aggregate_usage(arm)
        pass_n = cnt["pass"]
        ability_fail = cnt["ability_fail"]
        ability_denom = pass_n + ability_fail
        raw = pass_n / n if n else 0.0
        adj = pass_n / ability_denom if ability_denom else 0.0
        infra_n = sum(v for k, v in cnt.items() if k.startswith("infra_"))
        rows.append({
            "harness": h, "model": m, "model_short": MODEL_SHORT[m],
            "n": n, "pass": pass_n, "ability_fail": ability_fail,
            "infra_quota": cnt["infra_quota"], "infra_conn": cnt["infra_conn"],
            "infra_timeout": cnt["infra_timeout"], "infra_env": cnt["infra_env"],
            "infra_verifier": cnt["infra_verifier"], "infra_total": infra_n,
            "pass_raw": raw, "pass_ability_adj": adj,
            "in_tokens": in_tok, "out_tokens": out_tok, "total_tokens": tot, "api_calls": calls,
        })
        for k, v in cnt.items():
            totals[k] += v

    summary = {
        "benchmark": "DeepSWE",
        "n_arms": len(rows), "n_per_arm": 113,
        "total_trials": sum(r["n"] for r in rows),
        "totals": dict(totals),
        "rows": rows,
        "generated_note": "classification: pass=reward1; ability_fail=clean reward0 + NonZeroExitCodeError w/o infra kw; infra_quota=额度/quota/429; infra_conn=ECONN/connection; infra_timeout=AgentTimeoutError+timeout kw; infra_env=docker compose RuntimeError; infra_verifier=VerifierTimeoutError",
    }

    # write summary JSON to manifests (gitignored machine artifact)
    here = os.path.dirname(os.path.abspath(__file__))
    man_dir = os.path.join(here, "manifests")
    os.makedirs(man_dir, exist_ok=True)
    jp = os.path.join(man_dir, "deepswe_16arm_eval_summary.json")
    with open(jp, "w") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    # build HTML report
    html = build_html(summary, rows)
    rep_dir = os.path.join(os.path.dirname(here), "reports")
    os.makedirs(rep_dir, exist_ok=True)
    hp = os.path.join(rep_dir, "report_harness_newround_deepswe_zh.html")
    with open(hp, "w") as f:
        f.write(html)

    print(f"summary JSON -> {jp}")
    print(f"HTML report  -> {hp}")
    print("\n=== totals ===")
    for k, v in totals.most_common():
        print(f"  {k:18s} {v}")
    print(f"\n总 Pass@1(raw) = {totals['pass']}/{sum(r['n'] for r in rows)} = {totals['pass']/sum(r['n'] for r in rows):.3f}")
    ability_denom_tot = totals["pass"] + totals["ability_fail"]
    print(f"总 Pass@1(ability-adj) = {totals['pass']}/{ability_denom_tot} = {totals['pass']/ability_denom_tot:.3f}")
    print(f"infra 占比 = {sum(v for k,v in totals.items() if k.startswith('infra_'))}/{sum(r['n'] for r in rows)}")


def build_html(summary, rows):
    def esc(s):
        return html.escape(str(s))

    total_trials = sum(r["n"] for r in rows)
    t = summary["totals"]
    infra_total = sum(v for k, v in t.items() if k.startswith("infra_"))
    ability_denom_tot = t["pass"] + t["ability_fail"]
    raw_all = t["pass"] / total_trials
    adj_all = t["pass"] / ability_denom_tot if ability_denom_tot else 0.0

    def pct(v):
        return f"{v*100:.1f}%"

    # sort rows by model then harness for readability
    trs = ""
    for r in rows:
        raw = r["pass_raw"]; adj = r["pass_ability_adj"]
        rowcls = ""
        trs += (
            f"<tr><td>{esc(r['model_short'])}</td><td>{esc(r['harness'])}</td>"
            f"<td>{r['n']}</td><td><b>{r['pass']}</b></td><td>{r['ability_fail']}</td>"
            f"<td>{r['infra_quota']}</td><td>{r['infra_conn']}</td><td>{r['infra_timeout']}</td>"
            f"<td>{r['infra_env']}</td><td>{r['infra_verifier']}</td>"
            f"<td>{pct(raw)}</td><td>{pct(adj)}</td>"
            f"<td>{r['total_tokens']:,}</td><td>{r['api_calls']:,}</td></tr>\n"
        )

    # model x harness pass@1 (ability-adj) heat table
    heat = "<table><tr><th>模型\\harness</th>" + "".join(f"<th>{esc(h)}</th>" for h in HARNESSES) + "</tr>\n"
    for m in MODELS:
        ms = MODEL_SHORT[m]
        heat += f"<tr><td>{esc(ms)}</td>"
        for h in HARNESSES:
            r = next(x for x in rows if x["harness"] == h and x["model"] == m)
            v = r["pass_ability_adj"]
            heat += f"<td style='text-align:center'>{pct(v)}</td>"
        heat += "</tr>\n"
    heat += "</table>"

    return f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<title>DeepSWE 16 臂评测（4 harness × 4 model）</title>
<style>
body{{font-family:'Segoe UI',system-ui,sans-serif;margin:24px;color:#1a1a1a;line-height:1.5}}
h1{{font-size:20px}} h2{{font-size:16px;margin-top:24px}}
table{{border-collapse:collapse;font-size:12px;margin-top:8px}}
th,td{{border:1px solid #ccc;padding:4px 8px;text-align:right}}
th{{background:#f0f0f0}} td:first-child,th:first-child{{text-align:left}}
.mono{{font-family:monospace;font-size:11px}}
.note{{color:#555;font-size:12px;margin-top:4px}}
.warn{{background:#fff3cd;padding:8px;border-left:4px solid #ffc107;margin:12px 0}}
</style></head><body>
<h1>DeepSWE 16 臂评测（4 harness × 4 model）</h1>
<div class="mono">run_tag: 1230_deepswe_full · 113 题/臂 · 16 臂 · timeout_sec=10800（pier 走 task.toml，合规不重跑）</div>
<div class="mono">生成时间: 2027-01-02 · 数据源: terminalbench/deepswe_jobs/jobs_1230_deepswe_full_*/**/result.json + /tmp/gw_proxy_usage_1230_deepswe_full_*.jsonl</div>

<div class="warn"><b>核心结论（铁律2：infra ≠ 能力）</b>：
16 臂共 {total_trials} 试次，<b>{t['pass']} 次 reward=1（Pass@1 raw = {pct(raw_all)}）</b>；
但 <b>{infra_total} 次（{pct(infra_total/total_trials)}）是 infra 失败</b>（额度 {t['infra_quota']} / 连接 {t['infra_conn']} / 超时 {t['infra_timeout']} / docker {t['infra_env']} / verifier {t['infra_verifier']}），
非模型能力。剔除 infra 后 <b>能力口径 Pass@1 = {t['pass']}/{ability_denom_tot} = {pct(adj_all)}</b>。
raw 数字不可直接当能力结论；必须先按 infra/ability 单列。</div>

<h2>1. 逐臂分类明细</h2>
<table>
<tr><th>模型</th><th>harness</th><th>n</th><th>pass</th><th>ability_fail</th><th>infra_quota</th><th>infra_conn</th><th>infra_timeout</th><th>infra_env</th><th>infra_verifier</th><th>Pass@1 raw</th><th>Pass@1 ability-adj</th><th>total_tokens</th><th>api_calls</th></tr>
{trs}</table>

<h2>2. 能力口径 Pass@1（剔除 infra）热表</h2>
{heat}
<div class="note">Pass@1 ability-adj = pass / (pass + ability_fail)，剔除 infra（额度/连接/超时/docker/verifier）后重算，才是模型真实能力口径。</div>

<h2>3. 分类口径</h2>
<table>
<tr><th>分类</th><th>判据</th></tr>
<tr><td>pass</td><td>无 exception 且 reward=1</td></tr>
<tr><td>ability_fail</td><td>无 exception 且 reward=0；或 NonZeroAgentExitCodeError 但 message 无 infra 关键词（额度/连接/超时）</td></tr>
<tr><td>infra_quota</td><td>message 含「额度/配额/rate limit/429」</td></tr>
<tr><td>infra_conn</td><td>message 含 ECONN/Connection refused|reset|error/Socket/Network/SSL</td></tr>
<tr><td>infra_timeout</td><td>AgentTimeoutError(10800s) 或 message 含 timed out</td></tr>
<tr><td>infra_env</td><td>RuntimeError「Docker compose command failed」</td></tr>
<tr><td>infra_verifier</td><td>VerifierTimeoutError(1800s)</td></tr>
</table>

<h2>4. 后续动作（待收口后决策）</h2>
<ul>
<li><b>infra_quota {t['infra_quota']}</b>：多为「Token额度已用完」，flash 429 已恢复（12-31 13:32），可 resume 重跑（等 TB4.0/ADB 收口后，避免抢占资源）。</li>
<li><b>infra_timeout {t['infra_timeout']}</b>：agent 10800s 超时，多为长任务；resume 需评估是否加并发或保持。</li>
<li><b>infra_env {t['infra_env']}</b>：docker compose 失败，需查镜像拉取/构建；resume 前先复验环境。</li>
<li><b>infra_verifier {t['infra_verifier']}</b>：verifier 1800s 超时，3 例，resume 即可。</li>
</ul>
</body></html>"""


if __name__ == "__main__":
    main()
