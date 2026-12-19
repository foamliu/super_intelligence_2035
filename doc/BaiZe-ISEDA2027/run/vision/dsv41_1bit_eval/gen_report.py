#!/usr/bin/env python3
"""Generate Chinese HTML report + summary JSON for DSV41 1-bit L2 eval."""
import json, os, sys, glob, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS_BASE = HERE.parent.parent / "l2_eval_20261216" / "results"
REPORT_DIR = HERE.parent.parent / "reports"
REPORT_DIR.mkdir(exist_ok=True)

TASKS = ["gsm8k", "math", "humaneval", "mbpp", "bbh", "mmlu"]
KEY = {
    "gsm8k": "accuracy", "math": "accuracy", "mmlu": "accuracy",
    "humaneval": "pass_at_1", "mbpp": "pass_at_1",
    "bbh": "overall_accuracy",
}
TASK_CN = {
    "gsm8k": "GSM8K", "math": "MATH", "humaneval": "HumanEval",
    "mbpp": "MBPP", "bbh": "BBH", "mmlu": "MMLU",
}

THROUGHPUT_CONFIGS = [
    {"config": "ggml-org 基线 (ngl24 ncmoe8, 无spec 无mlock)", "gen_ts": 7.4, "load": "~173", "note": "12-17 原基线"},
    {"config": "ik_llama.cpp (ngl24 ncmoe8, 无spec 无mlock)", "gen_ts": 8.68, "load": "~186", "note": "+17%, AVX-512 IQ1_S kernel"},
    {"config": "ik_llama.cpp (ngl27 ncmoe10, 无spec 无mlock)", "gen_ts": 9.5, "load": "~186-191", "note": "+28% vs 基线"},
    {"config": "ggml-org 全优化 (ngl27 ncmoe10 +spec +mlock +numa)", "gen_ts": 15.3, "load": "~177", "note": "峰值, 需sudo mlock + DSpark spec"},
    {"config": "ggml-org build-ggml (ngl27 ncmoe10 +spec +numa, 无mlock)", "gen_ts": 10.7, "load": "~183", "note": "当前server配置, mlock不可用"},
]

def load_results():
    data = {}
    for t in TASKS:
        p = RESULTS_BASE / f"dsv41_1bit_{t}" / "results.json"
        if p.exists():
            with open(p) as f:
                d = json.load(f)
            if d.get("task") == t and not d.get("error"):
                data[t] = d
    return data

def gen_html(results):
    rows = []
    scores = []
    for t in TASKS:
        d = results.get(t)
        if d:
            k = KEY[t]
            v = d.get(k)
            if v is not None:
                pct = f"{v*100:.1f}%"
                scores.append(v)
                detail = f"({d.get('correct','?')}/{d.get('total','?')})"
                if t in ("gsm8k","math","mmlu"):
                    detail = f"({d.get('correct','?')}/{d.get('total','?')})"
                elif t in ("humaneval","mbpp"):
                    detail = f"({d.get('passed','?')}/{d.get('total','?')})"
                elif t == "bbh":
                    detail = f"({d.get('correct','?')}/{d.get('total','?')})"
                rows.append(f"<tr><td>{TASK_CN[t]}</td><td>{pct}</td><td>{detail}</td><td>{d.get('limit','?')}</td></tr>")
            else:
                rows.append(f"<tr><td>{TASK_CN[t]}</td><td colspan='3' style='color:#999'>无有效分数</td></tr>")
        else:
            rows.append(f"<tr><td>{TASK_CN[t]}</td><td colspan='3' style='color:#999'>未完成</td></tr>")
    l2_avg = f"{sum(scores)/len(scores)*100:.1f}%" if scores else "N/A"

    # throughput table
    th_rows = ""
    for c in THROUGHPUT_CONFIGS:
        th_rows += f"<tr><td>{c['config']}</td><td>{c['gen_ts']}</td><td>{c['load']}</td><td>{c['note']}</td></tr>"

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<title>DeepSeek-V4.1 1-bit (UD-IQ1_S) 评测报告</title>
<style>
body {{ font-family: -apple-system, 'Microsoft YaHei', sans-serif; margin: 40px; background: #f5f5f5; }}
h1 {{ color: #333; }} h2 {{ color: #444; border-bottom: 2px solid #ddd; padding-bottom: 8px; }}
table {{ border-collapse: collapse; width: 100%; margin: 16px 0; background: white; }}
th, td {{ border: 1px solid #ddd; padding: 10px 14px; text-align: left; }}
th {{ background: #4CAF50; color: white; }}
tr:nth-child(even) {{ background: #f9f9f9; }}
.summary {{ background: #e8f5e9; padding: 16px; border-radius: 8px; margin: 16px 0; }}
.metric {{ font-size: 2em; font-weight: bold; color: #2E7D32; }}
.note {{ color: #666; font-size: 0.9em; }}
</style></head><body>
<h1>DeepSeek-V4.1 1-bit (UD-IQ1_S) 评测报告</h1>
<p class="note">生成时间：{time.strftime('%Y-%m-%d %H:%M:%S')}<br>
模型：DeepSeek-V4.1-Flash-1214 UD-IQ1_S (5 shard, 232.98GB)<br>
Draft: dspark-DeepSeek-V4.1-Flash-1214-Q8_0 (7.97GB)<br>
机器：10.252.32.17 (Xeon 8358 Ice Lake, 668GB RAM)<br>
Server: llama.cpp build-ggml, port 8188, ngl27 ncmoe10 + DSpark spec + q8kv + numa</p>

<div class="summary">
<h2>L2 六集总览</h2>
<p>L2 平均分：<span class="metric">{l2_avg}</span></p>
</div>

<h2>逐任务结果</h2>
<table><thead><tr><th>任务</th><th>分数</th><th>明细</th><th>题量</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>

<h2>推理吞吐对比（vision 线历史配置）</h2>
<table><thead><tr><th>配置</th><th>gen t/s</th><th>系统负载</th><th>备注</th></tr></thead>
<tbody>{th_rows}</tbody></table>
<p class="note">注：gen t/s = token generation throughput (单 slot)。负载 >180 时 posttrain SFT 在 GPU4-5 运行，会争抢 CPU/内存带宽。<br>
峰值 15.3 t/s 需要 sudo mlock（vision 账号无 sudo）+ DSpark speculative decoding 同时启用。</p>

<h2>SWE-bench Verified Mini</h2>
<p class="note">状态：BLOCKED — .17 缺少 cline harness 基础设施（/nas_train/harness_work 不存在、gw_proxy.py 缺失）。
swebench pip 已安装但 predict 阶段需要 cline agent + 完整 harness_work 目录。<br>
L2 评测运行期间 4 slot 全占，无法并行跑 cline agent（cline 连接超时已验证）。</p>

</body></html>"""
    return html

def gen_summary_json(results):
    scores = {}
    for t in TASKS:
        d = results.get(t)
        if d:
            k = KEY[t]
            v = d.get(k)
            if v is not None:
                scores[t] = v
    l2_avg = sum(scores.values())/len(scores) if scores else None
    return {
        "model": "DeepSeek-V4.1-Flash-1214-UD-IQ1_S",
        "quant": "UD-IQ1_S (1-bit, 5 shard, 232.98GB)",
        "draft": "dspark-DeepSeek-V4.1-Flash-1214-Q8_0",
        "server": "llama.cpp build-ggml, ngl27 ncmoe10 + DSpark spec + q8kv + numa",
        "machine": "10.252.32.17",
        "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
        "l2_avg": l2_avg,
        "l2_scores": scores,
        "throughput_best_gen_ts": 15.3,
        "throughput_current_gen_ts": 10.7,
        "swebench_status": "BLOCKED: missing cline harness infra on .17",
    }

def main():
    results = load_results()
    n_done = len(results)
    print(f"Loaded {n_done}/6 task results")
    for t in TASKS:
        d = results.get(t)
        if d:
            k = KEY[t]
            v = d.get(k)
            print(f"  {t}: {v*100:.1f}%" if v is not None else f"  {t}: no score")
        else:
            print(f"  {t}: not done")

    html = gen_html(results)
    html_path = REPORT_DIR / "report_dsv41_1bit_eval_zh.html"
    html_path.write_text(html, encoding="utf-8")
    print(f"\nHTML report → {html_path}")

    summary = gen_summary_json(results)
    json_path = REPORT_DIR / "dsv41_1bit_eval_summary.json"
    json_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Summary JSON → {json_path}")

if __name__ == "__main__":
    main()
