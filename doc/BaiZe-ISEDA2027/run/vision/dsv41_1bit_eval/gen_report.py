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
    {"config": "ik_llama.cpp (ngl24 ncmoe8, 无spec 无mlock)", "gen_ts": 8.68, "load": "~186", "note": "+17%, AVX-512 IQ1_S kernel (PR #2714)"},
    {"config": "ik_llama.cpp (ngl27 ncmoe10, 无spec 无mlock)", "gen_ts": 9.5, "load": "~186-191", "note": "+28% vs 基线"},
    {"config": "ggml-org 全优化 (ngl27 ncmoe10 +spec +mlock +numa)", "gen_ts": "15.0-15.6", "load": "~177", "note": "已知最高, vision 现有权限实测, 无需sudo"},
    {"config": "ggml-org build-ggml (ngl27 ncmoe10 +spec +numa +mlock)", "gen_ts": "10.7-15.3", "load": "~177-188", "note": "当前server配置 (load依赖: 低load=15.3, 高load=10.7)"},
]

def load_results():
    data = {}
    for t in TASKS:
        p = RESULTS_BASE / f"dsv41_1bit_{t}" / "results.json"
        if p.exists():
            with open(p) as f:
                d = json.load(f)
            task_val = d.get("task")
            if (task_val == t or task_val == f"{t}-500") and not d.get("error"):
                data[t] = d
    return data

def load_swebench_results():
    swebench_section = "<h2>SWE-bench Verified Mini</h2>\n"
    # Try multiple result locations
    mini_summary = HERE / "swebench_mini_summary.json"
    mini_results = HERE / "swebench_mini_results.json"
    swebench_dir = HERE / "swebench" / "results_v2"
    final_path = swebench_dir / "final_summary.json"
    summary_path = swebench_dir / "summary.json"
    
    # Try swebench_mini_summary.json first (agentic cline approach)
    if mini_summary.exists():
        d = json.loads(mini_summary.read_text())
        resolved = d.get("resolved", 0)
        total = d.get("total", 0)
        rate = d.get("resolved_pct", 0) / 100 if d.get("resolved_pct", 0) > 1 else d.get("resolved_pct", 0)
        no_patch = d.get("no_patch", 0)
        infra = d.get("infra", 0)
        swebench_section += f"""<div class="summary"><p>SWE-bench Verified Mini resolved@1：<span class="metric">{resolved}/{total} ({rate*100:.1f}%)</span></p></div>
<p class="note">方法：agentic（cline → llama-server :8188），cline 探索代码库并生成 patch<br>
数据集：SWE-bench Verified Mini = 50 题（官方 Mini 子集，MariusHobbhahn/swe-bench-verified-mini，k-means+LP 选取，仅 django+sphinx 仓库；已核验 50 instance_id 与官方完全一致）<br>
评测环境：Docker (swebench harness), 本机 .17<br>
cline 参数：--auto-approve true --compaction basic --thinking low, timeout=1800s<br>
失败分类：no_patch={no_patch} infra={infra}</p>
<table><thead><tr><th>instance_id</th><th>resolved</th><th>patch_bytes</th><th>wall (s)</th><th>status</th><th>failure_reason</th></tr></thead><tbody>"""
        for r in d.get("results", []):
            iid = r.get("instance_id", "?")
            res = "✅" if r.get("resolved") else "❌"
            pl = r.get("patch_bytes", 0)
            wall = r.get("predict_wall_s", 0)
            status = r.get("status", "?")
            err = r.get("failure_reason", "")
            swebench_section += f"\n<tr><td>{iid}</td><td>{res}</td><td>{pl}</td><td>{wall}</td><td>{status}</td><td>{err}</td></tr>"
        swebench_section += "\n</tbody></table>"
        return swebench_section, {"resolved": resolved, "total": total, "resolved_rate": rate}
    
    # Try intermediate results (still running)
    if mini_results.exists():
        results = json.loads(mini_results.read_text())
        resolved = sum(1 for r in results if r.get("resolved"))
        total = len(results)
        swebench_section += f"""<div class="summary"><p>SWE-bench Verified Mini resolved@1（进行中）：<span class="metric">{resolved}/{total}</span></p></div>
<table><thead><tr><th>instance_id</th><th>resolved</th><th>patch_bytes</th><th>wall (s)</th><th>status</th><th>failure_reason</th></tr></thead><tbody>"""
        for r in results:
            iid = r.get("instance_id", "?")
            res = "✅" if r.get("resolved") else "❌"
            pl = r.get("patch_bytes", 0)
            wall = r.get("predict_wall_s", 0)
            status = r.get("status", "?")
            err = r.get("failure_reason", "")
            swebench_section += f"\n<tr><td>{iid}</td><td>{res}</td><td>{pl}</td><td>{wall}</td><td>{status}</td><td>{err}</td></tr>"
        swebench_section += "\n</tbody></table>"
        return swebench_section, {"resolved": resolved, "total": total, "resolved_rate": resolved/total if total else 0}
    
    swebench_section += "<p class='note'>状态：未完成 / 进行中</p>"
    return swebench_section, None

def gen_html(results, swebench_section=""):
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

    swebench_section_inner = swebench_section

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
已知最高 = 15.0–15.6 t/s（ggml-org 全优化 + mmap+mlock + DSpark spec），vision 现有权限实测，无需 sudo。<br>
当前评测 server 配置 = ngl27 ncmoe10 + DSpark spec + q8kv + numa + mmap+mlock（load 依赖：低 load ~177 = 15.3 t/s，高 load ~188 = 10.7 t/s）。</p>

{swebench_section_inner}

<h2>口径与复现命令</h2>
<h3>模型与服务端</h3>
<pre>模型: DeepSeek-V4.1-Flash-1214 UD-IQ1_S (5 shard, 232.98GB)
  路径: /nas_data/app.e0031982/models/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/UD-IQ1_S/
Draft: dspark-DeepSeek-V4.1-Flash-1214-Q8_0
  路径: /nas_data/app.e0031982/models/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/dspark-DeepSeek-V4.1-Flash-1214-Q8_0.gguf
Server: ~/llama.cpp/build-ggml/bin/llama-server
  端口: 127.0.0.1:8188
  参数: -ngl 27 -ncmoe 10 -ctk q8_0 -ctv q8_0 -td 16 -fa on
        --moe-cache-cpu-share 0.95 --numa distribute --load-mode mmap+mlock
        -md $DRAFT --spec-type draft-dspark -ngld 0 --spec-draft-n-max 3 --spec-draft-n-min 1
        -t 32 -c 65536 -np 1</pre>

<h3>L2 六集</h3>
<pre>脚本: vision/dsv41_1bit_eval/l2_openai_adapter.py
口径: limit=100, temperature=0, completion endpoint (/v1/completions)
  GSM8K: 4-shot, max_tokens=512
  MATH: 4-shot, max_tokens=512
  HumanEval: 0-shot, max_tokens=512 (subprocess 测试)
  MBPP: 0-shot, max_tokens=512 (subprocess 测试)
  BBH: 3-shot (boolean_expressions only, 对齐 posttrain 口径), max_tokens=256
  MMLU: 5-shot generation, max_tokens=32
参照(跨模型不可直接比): base 23.5 / 最佳SFT 27.0 / MiniCPM5-2B 58.5</pre>

<h3>SWE-bench Verified Mini</h3>
<pre>脚本: vision/dsv41_1bit_eval/swebench_mini_predict_eval.py
数据集: SWE-bench Verified Mini = 50 题 (官方 Mini 子集, MariusHobbhahn/swe-bench-verified-mini)
方法: agentic (cline → llama-server :8188), cline 探索代码库并生成 patch
  cline 参数: --auto-approve true --compaction basic --thinking low, timeout=1800s
判分: swebench.harness.run_evaluation (Docker, timeout=900s)
口径: 官方 SWE-bench Verified Mini (50 instance_id 已核验与 HF 数据集完全一致)</pre>

</body></html>"""
    return html

def gen_summary_json(results, swebench_data=None):
    scores = {}
    for t in TASKS:
        d = results.get(t)
        if d:
            k = KEY[t]
            v = d.get(k)
            if v is not None:
                scores[t] = v
    l2_avg = sum(scores.values())/len(scores) if scores else None
    summary = {
        "model": "DeepSeek-V4.1-Flash-1214-UD-IQ1_S",
        "quant": "UD-IQ1_S (1-bit, 5 shard, 232.98GB)",
        "draft": "dspark-DeepSeek-V4.1-Flash-1214-Q8_0",
        "server": "llama.cpp build-ggml, ngl27 ncmoe10 + DSpark spec + q8kv + numa + mmap+mlock",
        "machine": "10.252.32.17",
        "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
        "l2_avg": l2_avg,
        "l2_scores": scores,
        "throughput_best_gen_ts": "15.0-15.6",
        "throughput_best_config": "ggml-org build-ggml, ngl27 ncmoe10 + DSpark spec + q8kv + numa + mmap+mlock (no sudo needed)",
        "throughput_ik_llama_gen_ts": 9.5,
        "swebench_status": "done" if swebench_data else "pending",
    }
    if swebench_data:
        summary["swebench_resolved"] = swebench_data.get("resolved", 0)
        summary["swebench_total"] = swebench_data.get("total", 0)
        summary["swebench_resolved_rate"] = swebench_data.get("resolved_rate", 0)
    return summary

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

    swebench_section, swebench_data = load_swebench_results()
    html = gen_html(results, swebench_section)
    html_path = REPORT_DIR / "report_dsv41_1bit_eval_zh.html"
    html_path.write_text(html, encoding="utf-8")
    print(f"\nHTML report → {html_path}")

    summary = gen_summary_json(results, swebench_data)
    json_path = REPORT_DIR / "dsv41_1bit_eval_summary.json"
    json_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Summary JSON → {json_path}")

if __name__ == "__main__":
    main()
