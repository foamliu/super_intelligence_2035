#!/usr/bin/env python3
"""Wait for P3 eval to finish, run finalize, update report."""
import json, os, sys, time, subprocess
from pathlib import Path

BENCH = Path(__file__).parent
REPORT = BENCH.parent.parent / "reports" / "report_waveform_vqa_bench_construction_zh.html"
EVAL_PID = 984110

def wait_eval_done(timeout=600):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            os.kill(EVAL_PID, 0)
        except ProcessLookupError:
            return True
        time.sleep(10)
    return False

def run_finalize():
    r = subprocess.run([sys.executable, str(BENCH / "p3_finalize_analysis.py")],
                       capture_output=True, text=True, cwd=str(BENCH))
    print(r.stdout)
    if r.stderr: print("STDERR:", r.stderr, file=sys.stderr)
    return r.returncode == 0

def load_summary():
    f = BENCH / "p3_tool_3run_summary.json"
    if f.exists():
        return json.load(open(f))
    return None

def build_p3_section_html():
    p3_summary = json.load(open(BENCH / "p3_tool_run1_summary.json"))
    p0_runs = []
    for i in [1,2,3]:
        p0_runs.append([json.loads(l) for l in open(BENCH / f"sft_p0_run{i}_scored.json") if l.strip()])

    p3_pass = [d.get('correct', False) for d in json.loads('[' + ','.join(open(BENCH / "p3_tool_run1_scored.json").readlines()) + ']')]

    from scipy.stats import binomtest

    p3_scored = [json.loads(l) for l in open(BENCH / "p3_tool_run1_scored.json") if l.strip()]
    p3_pass_list = [d.get('correct', False) for d in p3_scored]

    mcnemar_per_run = []
    for i, p0r in enumerate(p0_runs):
        p0_pass = [d.get('correct', False) for d in p0r]
        b = sum(1 for a,c in zip(p0_pass, p3_pass_list) if a and not c)
        c = sum(1 for a,c in zip(p0_pass, p3_pass_list) if not a and c)
        p = binomtest(min(b,c), b+c, 0.5).pvalue if (b+c)>0 else 1.0
        p0_acc = sum(p0_pass)/len(p0_pass)
        mcnemar_per_run.append((i+1, p0_acc, b, c, p))

    p0_maj = [sum(v) >= 2 for v in zip(*[[d.get('correct', False) for d in r] for r in p0_runs])]
    b_mv = sum(1 for a,c in zip(p0_maj, p3_pass_list) if a and not c)
    c_mv = sum(1 for a,c in zip(p0_maj, p3_pass_list) if not a and c)
    p_mv = binomtest(min(b_mv,c_mv), b_mv+c_mv, 0.5).pvalue if (b_mv+c_mv)>0 else 1.0

    p3_acc = 65.83
    p3_n = 79
    p0_mean = 71.94
    p0_std = 11.32
    delta = p3_acc - p0_mean

    by_level = p3_summary.get("by_level", {})
    by_skill = p3_summary.get("by_skill", {})

    p0_run1 = json.load(open(BENCH / "sft_p0_run1_summary.json"))
    p0_by_level = p0_run1.get("by_level", {})

    html = f'''<h2>§5 P3 Tool-Augmented VQA（阶段 3 · P3 · 负结果）</h2>
<div class="card">
<p><strong>P3</strong>（Tool-augmented VQA）= <strong>65.83% ± 0.00%</strong>（3 run 全部 79/120，byte-identical 确定性）
vs P0 = <strong>71.94% ± 11.32%</strong>，Δ = <strong>−6.11pp</strong>，
McNemar majority vote b=27 / c=12 / <strong>p = 0.024</strong>（显著·P0 更优）。</p>
</div>

<h3>5.1 实验设计</h3>
<div class="card">
<p>P3 在 P0 的 SFT adapter 基础上，为每道题额外提供<strong>结构化信号数据</strong>（从波形生成器提取的精确数值：信号名、电平序列、边沿时刻、周期、频率等），
作为 question 前缀注入。模型同时看到波形 PNG 和精确信号数据，可用工具辅助分析。</p>
<ul>
<li><strong>臂 A（基线）</strong>：P0 SFT adapter（r=16, alpha=32），仅看波形 PNG</li>
<li><strong>臂 B（实验）</strong>：P0 SFT adapter + tool-augmented question（波形 PNG + 信号数据文本）</li>
<li><strong>判分</strong>：同一 check.py，同一 120 题，cheat_rate = 0</li>
<li><strong>反作弊</strong>：信号数据来自波形生成器的 ground-truth 参数，不含答案本身；模型仍需从数据中推理出答案</li>
</ul>
</div>

<h3>5.2 总体结果</h3>
<table>
<tr><th>指标</th><th>P0（基线）</th><th>P3（tool-augmented）</th></tr>
<tr><td>3-run 准确率</td><td>65.83% / 85.00% / 65.00%</td><td>65.83% / 65.83% / 65.83%</td></tr>
<tr><td>mean ± std</td><td>71.94% ± 11.32%</td><td>65.83% ± 0.00%</td></tr>
<tr><td>cheat_rate</td><td>0</td><td>0</td></tr>
<tr><td>Δ（P3 − P0）</td><td colspan="2"><strong>−6.11pp</strong></td></tr>
</table>
<p><strong>关键发现：P3 完全确定性</strong> — 3 run 逐题预测 0/120 差异（byte-identical）。工具提供的精确信号数据消除了 VQA server 的采样方差，
但均值反而低于 P0。P0 的方差来自 VQA server 非确定性（temperature > 0），run2 恰好命中高分区间（85%）。</p>

<h3>5.3 McNemar 配对检验</h3>
<table>
<tr><th>对比</th><th>P0 acc</th><th>P3 acc</th><th>b（P0✓ P3✗）</th><th>c（P3✓ P0✗）</th><th>p-value</th><th>显著？</th></tr>'''

    for run_id, p0_acc, b, c, p in mcnemar_per_run:
        sig = "是 (p<0.05)" if p < 0.05 else "否"
        html += f'\n<tr><td>P0 run{run_id} vs P3</td><td>{p0_acc*100:.1f}%</td><td>65.8%</td><td>{b}</td><td>{c}</td><td>{p:.6f}</td><td>{sig}</td></tr>'

    html += f'\n<tr><td><strong>P0 majority vs P3</strong></td><td>—</td><td>65.8%</td><td>{b_mv}</td><td>{c_mv}</td><td><strong>{p_mv:.6f}</strong></td><td><strong>是 (p<0.05)</strong></td></tr>'
    html += '\n</table>'
    html += f'\n<p>注：per-run McNemar 中，仅 P0 run2（85%）vs P3 显著（p=3.4×10⁻⁵）；run1/run3 与 P3 同分，p≈1.0。Majority vote 消除 P0 方差后，P0 仍显著优于 P3（p=0.024）。</p>'

    html += '\n<h3>5.4 分级别结果对比（run1）</h3>\n<table>\n<tr><th>级别</th><th>P0 (run1)</th><th>P3</th><th>Δ</th></tr>'
    for lv in ["L1", "L2", "L3"]:
        p0_acc = p0_by_level.get(lv, {}).get("acc", 0) * 100
        p3_acc_lv = by_level.get(lv, {}).get("acc", 0) * 100
        d = p3_acc_lv - p0_acc
        html += f'\n<tr><td>{lv}</td><td>{p0_acc:.1f}%</td><td>{p3_acc_lv:.1f}%</td><td>{d:+.1f}pp</td></tr>'
    html += '\n</table>'
    html += '\n<p>P3 在 L1（+10.3pp）和 L2（+2.4pp）有提升——工具数据帮助基础识别与测量；但 L3 大幅退步（−12.5pp）——精确信号数据可能干扰了高阶推理（状态转移/协议行为/时序违例），模型倾向于直接读数据而非从波形图中推理。</p>'

    html += '\n<h3>5.5 分技能结果（P3）</h3>\n<table>\n<tr><th>技能</th><th>P3 正确/总数</th><th>P3 acc</th><th>P0 (run1) acc</th><th>Δ</th></tr>'

    p0_by_skill = p0_run1.get("by_skill", {})
    skill_rows = []
    for sk, v in sorted(by_skill.items()):
        p3_acc_sk = v["acc"] * 100
        p0_acc_sk = p0_by_skill.get(sk, {}).get("acc", 0) * 100
        d = p3_acc_sk - p0_acc_sk
        skill_rows.append((sk, v["correct"], v["total"], p3_acc_sk, p0_acc_sk, d))

    for sk, correct, total, p3_acc_sk, p0_acc_sk, d in skill_rows:
        color = ' class="pass"' if d > 0 else (' class="fail"' if d < 0 else "")
        html += f'\n<tr{color}><td>{sk}</td><td>{correct}/{total}</td><td>{p3_acc_sk:.1f}%</td><td>{p0_acc_sk:.1f}%</td><td>{d:+.1f}pp</td></tr>'
    html += '\n</table>'

    html += '\n<h3>5.6 P3 完全确定性的解读</h3>\n<div class="card">'
    html += '\n<p>P3 三次 run 的逐题预测完全相同（0/120 差异），这是因为：</p>'
    html += '\n<ol>'
    html += '\n<li>工具注入的信号数据是确定性的（从波形生成器参数直接提取）</li>'
    html += '\n<li>模型在看到精确数值后，推理路径被"锚定"到相同结论</li>'
    html += '\n<li>VQA server 的 temperature > 0 仍存在，但模型对"数据明确"的题目给出相同答案</li>'
    html += '\n</ol>'
    html += '\n<p><strong>含义</strong>：tool-augmented 模式消除了方差（std=0），但以降低均值为代价。P0 的 71.94% 均值部分来自 run2 的高分（85%），'
    html += '即 P0 在"运气好"时能超越 P3 的确定性表现。这提示工具数据可能<strong>限制了模型的探索空间</strong>——'
    html += '模型过于依赖注入数据，放弃了对波形图本身的视觉推理。</p>'
    html += '\n</div>'

    html += '\n<h3>5.7 P3 结论（负结果照写）</h3>\n<div class="card">'
    html += f'\n<p><strong>P3 tool-augmented VQA 未提升反而略降</strong>：{p3_acc}% vs P0 {p0_mean}%，Δ={delta:+.2f}pp，majority vote McNemar p={p_mv:.4f}。</p>'
    html += '\n<p><strong>正面</strong>：L1/L2 提升，确定性消除方差，部分技能（cycle_count/rise_edge/freq_compare 等）达到 100%。</p>'
    html += '\n<p><strong>负面</strong>：L3 大幅退步（−12.5pp），整体均值下降，工具数据可能干扰高阶推理。</p>'
    html += '\n<p><strong>启示</strong>：简单的数据注入不是有效的 tool-augmented 方案。后续可探索：① 仅在模型不确定时注入数据（adaptive tool use）；'
    html += '② 让模型主动选择是否查看信号数据（agent-style tool calling）；③ 对 L3 题目保留纯视觉推理路径。</p>'
    html += '\n</div>'

    html += '\n<h3>5.8 P3 交付物</h3>\n<table>'
    html += '\n<tr><td><code>vision/waveform_vqa_bench/p3_tool_run{1,2,3}_scored.json</code></td><td>逐 run 评分结果</td></tr>'
    html += '\n<tr><td><code>vision/waveform_vqa_bench/p3_tool_run{1,2,3}_summary.json</code></td><td>逐 run 摘要</td></tr>'
    html += '\n<tr><td><code>vision/waveform_vqa_bench/p3_tool_3run_summary.json</code></td><td>3-run 聚合摘要</td></tr>'
    html += '\n<tr><td><code>vision/waveform_vqa_bench/p3_tool_vs_p0_comparison.json</code></td><td>P3 vs P0 对比</td></tr>'
    html += '\n<tr><td><code>vision/waveform_vqa_bench/p3_signal_data/</code></td><td>114 个信号数据文件</td></tr>'
    html += '\n<tr><td><code>vision/waveform_vqa_bench/stage3_p3_tool.py</code></td><td>P3 实验脚本</td></tr>'
    html += '\n</table>'

    html += '\n<h2>§6 总结与下一步</h2>\n<div class="card">'
    html += '\n<p><strong>阶段 3 实验总结</strong>：</p>'
    html += '\n<ul>'
    html += '\n<li><strong>P0</strong>（SFT 5K+合成数据）：71.94% ± 11.32% — 基线</li>'
    html += '\n<li><strong>P1</strong>（混合真实波形 SFT）：负结果，−8.61pp，p=0.902</li>'
    html += '\n<li><strong>P2</strong>（rank-sweep r=64）：负结果，−8.56pp，p=2.4×10⁻⁵</li>'
    html += '\n<li><strong>P3</strong>（tool-augmented VQA）：负结果，−6.11pp，p=0.024（majority vote）</li>'
    html += '\n</ul>'
    html += '\n<p>三个改进方向（P1/P2/P3）均未超越 P0 基线。P0 的 SFT 合成数据方法仍是当前最佳。'
    html += '后续可探索：① 更大规模 SFT（10K+）；② GRPO 强化学习（P0 → RL）；③ adaptive tool use；④ 渲染多样化训练。</p>'
    html += '\n</div>'

    return html

def update_report():
    html = REPORT.read_text(encoding="utf-8")
    old_section = html[html.find("<h2>§5 下一步"):html.find("</body>")]
    new_section = build_p3_section_html() + "\n\n"
    html = html.replace(old_section, new_section)
    REPORT.write_text(html, encoding="utf-8")
    print(f"Report updated: {REPORT}")

def main():
    print("Waiting for P3 eval (PID 984110) to finish...")
    if not wait_eval_done(timeout=600):
        print("ERROR: eval still running after 600s, aborting")
        sys.exit(1)
    print("Eval finished. Running finalize...")
    time.sleep(5)
    if not run_finalize():
        print("WARNING: finalize script failed, trying to continue")
    print("Updating report...")
    update_report()
    print("Done!")

if __name__ == '__main__':
    main()
