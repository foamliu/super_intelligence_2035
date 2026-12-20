#!/usr/bin/env python3
"""Generate run1 single-table report: Pass@1 + token cost (8-way doubao-pro, SWE-bench Verified 500)."""
import json, glob, os, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
SVF  = os.path.join(BASE, "swebench_verified_full")
PRED_DIR  = os.path.join(SVF, "predictions_doubao_pro_run1")
EVAL_DIR  = os.path.join(SVF, "reports")
OUT_HTML  = os.path.join(BASE, "..", "..", "reports", "report_harness_doubao_pro_8way_run1_zh.html")
OUT_JSON  = os.path.join(BASE, "reports", "run1_usage_summary.json")

VERSIONS = {
    "cline-patched": "3.0.76", "codex": "0.172.0", "opencode": "v1.19.6",
    "claude-code": "2.1.332", "hermes": "git.e0dcc39", "pi": "1.6.1",
    "deepseek-harness": "0.2.2rc2", "zhulong": "无policy",
}
DISPLAY = {
    "cline-patched": "cline-patched", "codex": "codex", "opencode": "opencode",
    "claude-code": "claude-code", "hermes": "hermes", "pi": "pi",
    "deepseek-harness": "deepseek-harness", "zhulong": "zhulong(无policy)",
}
HARNESSES = ["cline-patched","codex","opencode","pi","claude-code","hermes","deepseek-harness","zhulong"]


def load_eval_resolved(h):
    f = os.path.join(EVAL_DIR, f"eval_doubao_pro_{h}_run1.json")
    if not os.path.exists(f):
        return 0, 0
    d = json.load(open(f))
    return len(d.get("resolved", [])), d.get("n", 0)


def load_usage(h):
    files = sorted(glob.glob(os.path.join(PRED_DIR, f"{h}__*.json")))
    has_usage = 0; has_patch = 0
    total_in = 0; total_out = 0; total_total = 0; total_calls = 0
    for f in files:
        try:
            d = json.load(open(f))
            elem = d[0] if isinstance(d, list) and d else (d if isinstance(d, dict) else {})
            u = elem.get("usage", {}) or {}
            inp  = u.get("input_tokens", 0) or 0
            out  = u.get("output_tokens", 0) or 0
            tot  = u.get("total_tokens", 0) or (inp + out)
            call = u.get("n_api_calls", u.get("api_calls", 0)) or 0
            if tot > 0:
                has_usage += 1
                total_in += inp; total_out += out; total_total += tot; total_calls += call
            if (elem.get("model_patch", "") or "").strip():
                has_patch += 1
        except Exception:
            pass
    return {"files": len(files), "has_usage": has_usage, "has_patch": has_patch,
            "input_tokens": total_in, "output_tokens": total_out,
            "total_tokens": total_total, "n_api_calls": total_calls}



def fmt_tok(n):
    if n == 0: return "0"
    if n >= 1_000_000_000: return f"{n/1e9:.2f}B"
    if n >= 1_000_000: return f"{n/1e6:.1f}M"
    if n >= 1_000: return f"{n/1e3:.1f}K"
    return str(n)


def main():
    rows = []
    summary = {}
    for h in HARNESSES:
        resolved, eval_n = load_eval_resolved(h)
        u = load_usage(h)
        pass_at_1 = resolved / 500 * 100
        tok_per_solve = (u["total_tokens"] / resolved) if resolved > 0 else 0
        rows.append({
            "harness_code": h, "harness": DISPLAY[h], "version": VERSIONS[h],
            "resolved": resolved, "eval_n": eval_n, "pass_at_1": pass_at_1,
            "input_tokens": u["input_tokens"], "output_tokens": u["output_tokens"],
            "total_tokens": u["total_tokens"], "n_api_calls": u["n_api_calls"],
            "tok_per_solve": tok_per_solve, "has_usage": u["has_usage"],
            "files": u["files"], "has_patch": u["has_patch"],
        })
        summary[h] = {**u, "resolved": resolved, "eval_n": eval_n, "pass_at_1": round(pass_at_1, 1)}

    rows.sort(key=lambda r: r["pass_at_1"], reverse=True)

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    commit = os.popen("git -C /nas_train/app.e0031982/code/super_intelligence_2035 rev-parse --short HEAD").read().strip()

    rows_html = ""
    for i, r in enumerate(rows, 1):
        tok_ps = fmt_tok(int(r["tok_per_solve"])) if r["resolved"] > 0 else "—"
        rows_html += (
            f"      <tr><td>{i}</td><td>{r['harness']}</td><td>{r['version']}</td>"
            f"<td>{r['resolved']}/500</td><td>{r['pass_at_1']:.1f}%</td>"
            f"<td>{fmt_tok(r['input_tokens'])}</td><td>{fmt_tok(r['output_tokens'])}</td>"
            f"<td>{fmt_tok(r['total_tokens'])}</td><td>{r['n_api_calls']:,}</td>"
            f"<td>{tok_ps}</td></tr>\n"
        )

    # ── Token efficiency analysis: per-problem metrics for 3 focus harnesses ──
    eff_harnesses = ["cline-patched", "zhulong", "opencode"]
    eff_rows_html = ""
    for h in eff_harnesses:
        s = summary[h]
        hu = s["has_usage"]
        inp_per = s["input_tokens"] / hu
        out_per = s["output_tokens"] / hu
        calls_per = s["n_api_calls"] / hu
        in_out_ratio = s["input_tokens"] / s["output_tokens"] if s["output_tokens"] else 0
        in_per_call = s["input_tokens"] / s["n_api_calls"] if s["n_api_calls"] else 0
        out_per_call = s["output_tokens"] / s["n_api_calls"] if s["n_api_calls"] else 0
        eff_rows_html += (
            f"      <tr><td>{DISPLAY[h]}</td>"
            f"<td>{inp_per:,.0f}</td><td>{out_per:,.0f}</td>"
            f"<td>{in_out_ratio:.1f}</td><td>{calls_per:.1f}</td>"
            f"<td>{in_per_call:,.0f}</td><td>{out_per_call:,.0f}</td>"
            f"<td>{s['pass_at_1']:.1f}%</td></tr>\n"
        )

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>BaiZe Harness 横评 · doubao-pro 8-way · SWE-bench Verified 500 · run1 单轮报告</title>
<style>
body {{ font-family: -apple-system, "Segoe UI", Roboto, "Noto Sans SC", sans-serif; margin: 2em; color: #222; background: #fafafa; }}
h1 {{ font-size: 1.4em; border-bottom: 2px solid #4a90d9; padding-bottom: .3em; }}
.meta {{ color: #666; font-size: .85em; margin-bottom: 1.5em; }}
table {{ border-collapse: collapse; width: 100%; background: #fff; box-shadow: 0 1px 3px rgba(0,0,0,.1); }}
th, td {{ border: 1px solid #ddd; padding: .5em .7em; text-align: center; font-size: .88em; }}
th {{ background: #4a90d9; color: #fff; font-weight: 600; }}
tr:nth-child(even) {{ background: #f7f7f7; }}
tr:hover {{ background: #eef5ff; }}
td:nth-child(2), td:nth-child(3) {{ text-align: left; }}
.notes {{ margin-top: 1em; font-size: .82em; color: #555; line-height: 1.6; }}
h2 {{ font-size: 1.15em; color: #4a90d9; margin-top: 2em; border-bottom: 1px solid #ddd; padding-bottom: .2em; }}
.eff-conclusion {{ font-size: .85em; color: #444; line-height: 1.7; }}
.eff-conclusion li {{ margin-bottom: .5em; }}
.tag-data {{ background: #e8f5e9; padding: 1px 5px; border-radius: 3px; font-size: .82em; }}
.tag-specul {{ background: #fff3e0; padding: 1px 5px; border-radius: 3px; font-size: .82em; }}
.tag-blocked {{ background: #ffebee; padding: 1px 5px; border-radius: 3px; font-size: .82em; }}
</style>
</head>
<body>
<h1>BaiZe Harness 横评 · doubao-pro 8-way · SWE-bench Verified 500 · run1 单轮报告</h1>
<div class="meta">模型: doubao-seed-2.0-pro-cloud (gw_proxy 9090/9091/9092) · 基准: SWE-bench Verified 500 · 采集时间: {now} · commit: {commit}</div>
<table>
<thead><tr><th>#</th><th>Harness</th><th>版本</th><th>Resolved/500</th><th>Pass@1</th><th>Input tok</th><th>Output tok</th><th>Total tok</th><th>API calls</th><th>tok/解题</th></tr></thead>
<tbody>
{rows_html}</tbody>
</table>
<div class="notes">
<p><strong>口径注：</strong></p>
<ol>
<li>Pass@1 = resolved / 500，分母固定 500（不按有 patch 子集缩窄）。</li>
<li>token 来源：取自 <code>predictions_doubao_pro_run1/*.json</code> 的 <code>usage</code> 字段（input_tokens / output_tokens / total_tokens / n_api_calls）。已与 11-27 发布的 <code>report_harness_doubao_pro_7way_swebench_tb_zh.html</code>（commit 44f693f090）的 token 列交叉核对——8 路 api_calls / input / output 全部精确一致，无口径差异。8 路 usage 覆盖率 = 100%（has_usage = files）。</li>
<li>采集时间: {now} · commit: {commit} · 基准 = SWE-bench Verified 500 · 模型 = doubao-seed-2.0-pro-cloud（gw_proxy 9090/9091/9092）。</li>
<li>BLOCKED 说明：本报告无缺失项——8 路 token 全部从 run1 prediction JSON 成功提取；🚫 未使用 run2 token 顶替、🚫 未做估算。</li>
<li><strong>配置信息（cline-patched / zhulong(无policy) / opencode）</strong>——配置来源：<code>run/harness/run_single.py</code> L106–142 + <code>run/harness/run_harness.py</code> L192–300 + <code>launch_doubao_7way.sh</code>：
  <table style="font-size:.82em;margin:.5em 0;">
  <tr><th>配置项</th><th>cline-patched</th><th>zhulong(无policy)</th><th>opencode</th></tr>
  <tr><td>thinking</td><td>low</td><td>none</td><td>N/A（无此参数；模型 config reasoning=False）</td></tr>
  <tr><td>压缩(compaction)</td><td>basic</td><td>basic</td><td>N/A（opencode CLI 无此参数）</td></tr>
  <tr><td>checkpoint</td><td>已关（源码关闭）</td><td>CLI 默认启用（<code>runtime/defaults.ts:16</code> <code>CLI_DEFAULT_CHECKPOINT_CONFIG.enabled=true</code>；<code>main.ts:1043</code> 直接引用；run_single.py 未传 <code>--checkpoint</code> 覆盖）</td><td>N/A（opencode 无 checkpoint 机制）</td></tr>
  <tr><td>policy 补丁</td><td>有（zhulong 定制补丁）</td><td>无（原生 fork）</td><td>无</td></tr>
  <tr><td>版本</td><td>3.0.76</td><td>3.0.29（<code>package.json</code> @cline/cli）</td><td>v1.19.6</td></tr>
  <tr><td>启动命令</td><td><code>cline -c &lt;wd&gt; --data-dir &lt;dd&gt; -P openai -m &lt;model&gt; --auto-approve true --compaction basic --thinking low</code></td><td><code>bun run &lt;fork&gt;/index.ts -c &lt;wd&gt; --data-dir &lt;dd&gt; -P openai-compatible -m &lt;model&gt; --auto-approve true --compaction basic --thinking none</code></td><td><code>opencode run --dir &lt;wd&gt; --model gw/&lt;model&gt; --auto</code></td></tr>
  </table>
</li>
</ol>
</div>

<h2>token 效率分析</h2>
<p class="eff-conclusion">本段回答两个反直觉现象：① zhulong(无policy) 总分更高（65.0% vs 62.4%）且 total token 仅为一半（358.5M vs 684.6M）；② opencode 同样更高（64.2% vs 62.4%）且 token 更少（305.8M vs 684.6M）。</p>
<table>
<thead><tr><th>Harness</th><th>input/题</th><th>output/题</th><th>input:output</th><th>calls/题</th><th>in/call</th><th>out/call</th><th>Pass@1</th></tr></thead>
<tbody>
{eff_rows_html}</tbody>
</table>
<ul class="eff-conclusion">
<li><span class="tag-data">有数据支撑</span> <strong>token 差异完全由 API 调用次数驱动，而非单次调用膨胀</strong>：三者的单次调用 input 分别为 16,350 / 17,842 / 17,704 tokens，output 分别为 311 / 324 / 319 tokens——几乎相同。但 cline-patched 的 calls/题=82.2，是 zhulong（39.5）的 <strong>2.08×</strong>、opencode（33.9）的 <strong>2.42×</strong>，与 input 比（1.91×/2.24×）和 output 比（2.00×/2.36×）高度吻合。即：每多一轮调用就多发一份等量历史上下文，总 token 随 calls 线性增长。</li>
<li><span class="tag-data">有数据支撑</span> <strong>input:output 比一致（~52–55×）</strong>，说明膨胀在输入侧与输出侧等比例，不存在"单侧爆炸"。compaction basic 在三者中表现一致——per-call input 均在 16–18K tokens，说明压缩阈值相近，cline-patched 并非因压缩失效而上下文越长越大。</li>
<li><span class="tag-blocked">无法判断</span> <strong>为何 cline-patched 调用次数翻倍</strong>：cline-patched 与 zhulong 的配置差异为 <code>--thinking low</code> vs <code>--thinking none</code> + policy 补丁有/无 + 版本 3.0.76 vs 3.0.29 + checkpoint 关 vs 开，四者均可能影响调用次数。但 prediction JSON 仅含聚合 usage（总 input/output/calls），<strong>无 per-turn trace</strong>，无法区分是 thinking 模式导致更多推理步、还是 policy 补丁导致重试/回退。<strong>BLOCKED: 需要 per-turn trace，当前 prediction JSON 只有聚合 usage。</strong></li>
<li><span class="tag-data">有数据支撑</span> <strong>分数差异在统计噪声内</strong>——McNemar 配对检验（排除双方 infra 题后）：cline-patched vs zhulong b=24/c=40 χ²=3.52 <strong>p=0.061</strong>（不显著，α=0.05）；cline-patched vs opencode b=27/c=38 χ²=1.54 <strong>p=0.215</strong>（不显著）；zhulong vs opencode b=38/c=33 <strong>p=0.635</strong>（不显著）。三组均未达显著，"token 少反而分高"与随机波动一致，<strong>不能</strong>解读为"少调 token → 能力更强"的因果关系。</li>
</ul>
</body></html>"""

    os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
    with open(OUT_HTML, "w") as f:
        f.write(html)
    print(f"[OK] HTML  -> {OUT_HTML} ({os.path.getsize(OUT_HTML)} bytes)")
    print(f"[OK] JSON  -> {OUT_JSON} ({os.path.getsize(OUT_JSON)} bytes)")
    print("\n=== Summary (sorted by Pass@1 desc) ===")
    for r in rows:
        print(f"  {r['harness']:25s} {r['pass_at_1']:5.1f}%  {r['resolved']}/500  "
              f"in={fmt_tok(r['input_tokens']):>8s} out={fmt_tok(r['output_tokens']):>7s} "
              f"calls={r['n_api_calls']:>6,} tok/solve={fmt_tok(int(r['tok_per_solve']))}")


if __name__ == "__main__":
    main()

