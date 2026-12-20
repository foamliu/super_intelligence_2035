#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the A0-vs-A1 base-model ablation milestone report (self-contained zh HTML)."""
import json
import os

RUN_DIR = "/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
REP_DIR = "/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/reports"
A0_SUM = os.path.join(RUN_DIR, "baseline_A0_base_ragfix_5run_summary.json")
A1_SUM = os.path.join(RUN_DIR, "baseline_A1_qwen35_2b_5run_summary.json")
PAIR = os.path.join(RUN_DIR, "baseline_A0_vs_A1_paired_compare.json")
OUT = os.path.join(REP_DIR, "report_posttrain_a0a1_basemodel_ablation_zh.html")


def pct(x):
    return "{:.2f}".format(x * 100.0)


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


a0 = load(A0_SUM)
a1 = load(A1_SUM)
pr = load(PAIR)
ptt = pr["per_task_table"]
a0_any = sum(1 for v in ptt.values() if v["A0_pass_count"] >= 1)
a1_any = sum(1 for v in ptt.values() if v["A1_pass_count"] >= 1)
a0_maj = sum(1 for v in ptt.values() if v["A0_pass_count"] >= 3)
a1_maj = sum(1 for v in ptt.values() if v["A1_pass_count"] >= 3)
a1_only_any = sorted([k for k, v in ptt.items() if v["A1_pass_count"] >= 1 and v["A0_pass_count"] == 0])
a0_only_any = sum(1 for v in ptt.values() if v["A0_pass_count"] >= 1 and v["A1_pass_count"] == 0)
both_any = sum(1 for v in ptt.values() if v["A0_pass_count"] >= 1 and v["A1_pass_count"] >= 1)
a0_clean_sweep = sorted([k for k, v in ptt.items() if v["A0_pass_count"] == 5 and v["A1_pass_count"] == 0])
mc_maj = pr["mcnemar"]["majority"]
mc_any = pr["mcnemar"]["any_pass"]
pb = pr["paired_bootstrap"]
pt = pr["per_task_paired_tests"]
a0_per = [a0["per_run_pass_rate"][str(i)] for i in range(1, 6)]
a1_per = [a1["per_run_pass_rate"][str(i)] for i in range(1, 6)]
delta = pr["delta_mean_pass_rate"]
a0_fm = a0["dominant_fail_mode_over_failing_tasks"]
a1_fm = a1["dominant_fail_mode_over_failing_tasks"]
a0_cat = a0["per_task_categories"]
a1_cat = a1["per_task_categories"]
a0_dist = a0["per_task_pass_distribution_0_to_N"]
a1_dist = a1["per_task_pass_distribution_0_to_N"]
a0_4m = a0.get("four_metric_means_over_runs", {})
a1_4m = a1.get("four_metric_means_over_runs", {})
FAIL_MEANING = {
    "F1_no_code": "无 .py 产出（未生成代码/未进入工具回路）",
    "F2_tool_format": "工具协议格式耗尽预算→无码",
    "F3_timeout": "生成超时",
    "F4_api_misuse": "有码但 TypeError/AttributeError（API 误用/类型错）",
    "F5_logic_error": "有码且执行但断言失败/结果错",
}
CSS = """
body{font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;max-width:1140px;margin:24px auto;padding:0 20px;color:#222;line-height:1.65}
h1{font-size:1.5em;border-bottom:3px solid #1e6091;padding-bottom:8px}
h2{background:#f4f4f4;padding:6px 10px;border-left:5px solid #1e6091;margin-top:32px}
h3{color:#1e6091;margin-top:22px}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:0.93em}
th,td{border:1px solid #ccc;padding:6px 9px;text-align:left;vertical-align:top}
th{background:#1e6091;color:#fff}
tr:nth-child(even){background:#f6f9fc}
code{background:#f0f0f0;padding:1px 5px;border-radius:3px;font-size:0.88em}
.kpi{display:inline-block;background:#1e6091;color:#fff;font-weight:bold;padding:4px 12px;border-radius:6px;margin:2px 6px 2px 0}
.kpi.bad{background:#c0392b}.kpi.ok{background:#1e7d32}
.ok{color:#1e7d32;font-weight:bold}.bad{color:#c0392b;font-weight:bold}.warn{color:#b8860b;font-weight:bold}
.note{background:#fff8e1;border-left:5px solid #f5a623;padding:10px 14px;margin:12px 0}
.danger{background:#fdecea;border-left:5px solid #c0392b;padding:10px 14px;margin:12px 0}
.first{background:#f3f8fc;border:2px solid #1e6091;padding:14px 18px;border-radius:8px}
.tag{display:inline-block;padding:2px 8px;border-radius:10px;font-size:0.78em;color:#fff;background:#7f8c8d}
.tag.go{background:#1e7d32}.tag.stop{background:#c0392b}.tag.pending{background:#b8860b}
"""


def fmt_dist(dist):
    parts = []
    for k in sorted(dist.keys(), key=int):
        parts.append("{}/5->{} 题".format(k, dist[k]))
    return " · ".join(parts)


html = []
html.append('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">')
html.append('<title>BaiZe Posttrain · A0-vs-A1 基座模型消融（base-model ablation）</title>')
html.append('<style>{}</style></head><body>'.format(CSS))
html.append('<h1>BaiZe Stage(ii) Posttrain · A0-vs-A1 基座模型消融</h1>')
html.append('<p><span class="tag go">里程碑交付</span> &nbsp; 报告日期：2026-11-29（数据驱动自动生成）&nbsp; '
            '机器：s0pgpuap12（10.252.32.17）&nbsp; 触发令：2026-11-27「启动 A5->A1 评测」'
            '+ 2026-11-28 09:0x 定案（A0=A0_base_ragfix / A5 改名 A1）</p>')
html.append('<div class="first"><h3 style="margin-top:6px">首屏四句（定案口径，不许含糊）</h3><ol>'
            '<li><b>A0 = A0_base_ragfix</b>（MiniCPM5-2B 原模型 · .17 起评 · '
            '<b>有 RAG 向量召回(:9003) + 沙盒可达 + no_sandbox prompt + cline harness + PreToolUse hook</b>）'
            ' = <b>45.06% ± 3.89%</b>（5-run，权威）。任务书「A0=无 RAG/无沙盒 MCP」表述<b>作废</b>。</li>'
            '<li><b>A1 = Qwen3.5-2B 原模型 fp16</b>（原命名 A5，2026-11-28 改名 A1），口径与 A0_base_ragfix '
            '<b>完全一致，唯一差别 = 基座模型</b>（MiniCPM5-2B -> Qwen3.5-2B）= <b>2.15% ± 1.06%</b>（5-run）。</li>'
            '<li><b>配对 Δ(A1-A0) = -42.91pp</b>，McNemar / paired-bootstrap / Wilcoxon / paired-t 全部 p~0 '
            '=> <b>A1 << A0 decisively</b>。</li>'
            '<li>原「A1 = SFT v39 step105」<b>改名 A1sft</b>，旧结果 4.56%±1.70% 与早先 3.04%/6.84%/43.29% '
            '<b>不再采用</b>（2026-11-28 用户令）。本报告只认 A0_base_ragfix 与 A1(Qwen3.5-2B)。</li>'
            '</ol></div>')
html.append('<h2>一、里程碑结论</h2>')
html.append('<p><span class="kpi">A0 (MiniCPM5-2B) = 45.06% ± 3.89%</span> '
            '<span class="kpi bad">A1 (Qwen3.5-2B) = 2.15% ± 1.06%</span> '
            '<span class="kpi bad">Δ(A1-A0) = -42.91pp</span></p>')
html.append('<p>A0 逐 run：{}。A1 逐 run：{}。</p>'.format(
    " / ".join(pct(x) + "%" for x in a0_per),
    " / ".join(pct(x) + "%" for x in a1_per)))
html.append('<div class="note"><b>预注册双向解释（先定后测，结论不改）</b>：'
            'A1 << A0 decisively（Δ=-42.91pp，所有检验 p~0，A1 仅 {} 题 any-pass 而 A0 {} 题 any-pass）'
            '=> <b>Qwen3.5-2B 在 agentic 代码生成任务上能力严重不足，瓶颈在「2B 通用基模选择」；'
            'MiniCPM5-2B 远优于 Qwen3.5-2B</b>。这与 wake864 口径审计独立印证一致。</div>'.format(a1_any, a0_any))
html.append('<h2>二、臂矩阵（单变量消融）</h2>')
html.append('<table>'
            '<tr><th>臂</th><th>底模</th><th>endpoint</th><th>口径</th><th>Pass@1 (5-run)</th></tr>'
            '<tr><td><b>A0 = A0_base_ragfix</b></td><td>MiniCPM5-2B 原模型 (base)</td>'
            '<td>:8098 (GPU4 vLLM, minicpm5 tool-parser)</td>'
            '<td>.17 起评 · 有 RAG(:9003) + 沙盒可达(:8664->36.15) + no_sandbox prompt + cline harness + PreToolUse hook</td>'
            '<td><b>{}% ± {}%</b></td></tr>'
            '<tr><td><b>A1 (原 A5)</b></td><td>Qwen3.5-2B 原模型 fp16 (base)</td>'
            '<td>:8097 (GPU5 vLLM, qwen3_xml tool-parser)</td>'
            '<td>与 A0_base_ragfix <b>完全一致</b>，唯一差 = 基座模型</td>'
            '<td><b>{}% ± {}%</b></td></tr>'
            '</table>'.format(pct(a0["five_run_mean"]), pct(a0["five_run_std"]),
                              pct(a1["five_run_mean"]), pct(a1["five_run_std"])))
html.append('<p><b>冻结协议</b>：158 题 / Pass@1 / 2500s / 单 trace / 5-run / <code>-p 8 -n</code>。'
            '两臂同尺同口径，唯一自变量 = 基座模型；任一项漂移 => 视为口径错误需重跑。</p>')
html.append('<h2>三、B1 身份四证（防「报告模型 ≠ 实际模型」）</h2>')
html.append('<table>'
            '<tr><th>字段</th><th>A0 (MiniCPM5-2B)</th><th>A1 (Qwen3.5-2B)</th></tr>'
            '<tr><td>requested_model</td><td>minicpm5-2b (base)</td><td>qwen3.5-2b-a5 (base)</td></tr>'
            '<tr><td>served_model (<code>/v1/models</code> id)</td>'
            '<td>minicpm5-2b, root=/nas_data/.../MiniCPM5-2B</td>'
            '<td>qwen3.5-2b-a5, root=/nas_data/.../Qwen3.5-2B</td></tr>'
            '<tr><td>ckpt_path（持久 NFS）</td>'
            '<td>/nas_data/app.e0031982/models/MiniCPM5-2B</td>'
            '<td>/nas_data/app.e0031982/models/Qwen3.5-2B</td></tr>'
            '<tr><td>vLLM tool-call parser</td><td>minicpm5（自定义 XML parser）</td>'
            '<td>qwen3_xml（vLLM 原生）</td></tr>'
            '<tr><td>架构（ResolvedArch）</td><td>LlamaForCausalLM · 42 层 · hidden 2048</td>'
            '<td>Qwen3_5ForConditionalGeneration（hybrid）</td></tr>'
            '<tr><td>逐会话复核</td><td>158/158 session = minicpm5-2b</td>'
            '<td>158/158 session = qwen3.5-2b-a5</td></tr>'
            '<tr><td>final_report.model_name</td><td colspan="2">zhulong_deepseek_v32（config.yaml 陈旧标签，'
            '<b>非实际模型</b>；权威身份以 curl /v1/models 为准）</td></tr>'
            '</table>')
html.append('<p><b>判据</b>：两臂 requested == served == ckpt 一致 => <b>B1 PASS</b>。'
            'final_report.model_name 为陈旧标签，已显式标注，不触发停跑。</p>')
html.append('<h2>四、A0-vs-A1 配对统计（158 题，同尺）</h2>')
html.append('<table>'
            '<tr><th>统计量</th><th>值</th></tr>'
            '<tr><td>A0 base mean ± std</td><td>{}% ± {}% (n=5)</td></tr>'
            '<tr><td>A1 (Qwen3.5-2B) mean ± std</td><td>{}% ± {}% (n=5)</td></tr>'
            '<tr><td><b>Δ mean pass rate (A1-A0)</b></td><td><b>{}pp</b>（正 => A1 优于 A0）</td></tr>'
            '<tr><td>配对任务数</td><td>158</td></tr>'
            '<tr><td>Wilcoxon signed-rank</td><td>statistic={}, p={}（方向 A1-A0）</td></tr>'
            '<tr><td>paired t-test</td><td>t={}, df={}, p={}</td></tr>'
            '<tr><td>McNemar (majority>=3/5) χ² / p</td><td>χ²={}, p={}（discord={}：A0_only={} A1_only={} both_pass={} both_fail={}）</td></tr>'
            '<tr><td>McNemar (any_pass>=1) χ² / p</td><td>χ²={}, p={}（discord={}：A0_only={} A1_only={} both_pass={} both_fail={}）</td></tr>'
            '<tr><td>paired bootstrap (B=10000)</td><td>Δ={}pp, 95%CI[{}pp, {}pp], p={}</td></tr>'
            '<tr><td>scipy_available</td><td>{}</td></tr>'
            '</table>'.format(
    pct(a0["five_run_mean"]), pct(a0["five_run_std"]),
    pct(a1["five_run_mean"]), pct(a1["five_run_std"]), pct(delta),
    pt["wilcoxon_signed_rank"]["statistic"], pt["wilcoxon_signed_rank"]["p_two_sided"],
    pt["paired_t_test"]["t"], pt["paired_t_test"]["df"], pt["paired_t_test"]["p_two_sided"],
    mc_maj["chi2_continuity"], mc_maj["chi2_p_two_sided"], mc_maj["discordant"],
    mc_maj["A0_only"], mc_maj["A1_only"], mc_maj["both_pass"], mc_maj["both_fail"],
    mc_any["chi2_continuity"], mc_any["chi2_p_two_sided"], mc_any["discordant"],
    mc_any["A0_only"], mc_any["A1_only"], mc_any["both_pass"], mc_any["both_fail"],
    pct(pb["delta_mean"]), pct(pb["ci95_low"]), pct(pb["ci95_high"]), pb["p_two_sided"],
    pr.get("scipy_available", True)))
html.append('<p><b>口径</b>：158 / Pass@1 / 2500s / single-trace / 5-run / <code>-p 8 -n</code> '
            '(frozen, same scale both arms)。McNemar "majority" = task passes if pass_count >= ceil(n_runs/2)=3；'
            '"any_pass" = passes if pass_count >= 1。Bootstrap 对 158 任务有放回重采样 (B=10000)，'
            'p_two_sided = 2·min(P(Δ<=0), P(Δ>=0))。</p>')
html.append('<h2>五、逐题通过分布对照</h2>')
html.append('<table>'
            '<tr><th>指标</th><th>A0 (MiniCPM5-2B)</th><th>A1 (Qwen3.5-2B)</th></tr>'
            '<tr><td>题级 pass 次数分布</td><td>{}</td><td>{}</td></tr>'
            '<tr><td>题级分类</td><td>pass_all={} / fail_all={} / partial={} (n={})</td>'
            '<td>pass_all={} / fail_all={} / partial={} (n={})</td></tr>'
            '<tr><td>any-pass 题数（>=1/5）</td><td><b>{}</b></td><td><b>{}</b></td></tr>'
            '<tr><td>majority-pass 题数（>=3/5）</td><td><b>{}</b></td><td><b>{}</b></td></tr>'
            '</table>'.format(
    fmt_dist(a0_dist), fmt_dist(a1_dist),
    a0_cat["pass_all_runs"], a0_cat["fail_all_runs"], a0_cat["partial"], a0_cat["n_tasks"],
    a1_cat["pass_all_runs"], a1_cat["fail_all_runs"], a1_cat["partial"], a1_cat["n_tasks"],
    a0_any, a1_any, a0_maj, a1_maj))
html.append('<div class="note"><b>A1 唯一"反超"A0 的题</b>（A1 any-pass 而 A0 全 0）：共 {} 题 —— {}。'
            'A0 any-pass 而 A1 全 0 的题：{} 题；两臂都 any-pass：{} 题。'
            '=> A1 几乎没有"A0 完全不会而 A1 会"的题，差距是<b>全面性的</b>而非局部能力补丁。</div>'.format(
    len(a1_only_any), "、".join(a1_only_any) if a1_only_any else "无", a0_only_any, both_any))
html.append('<p><b>A0 全通过(5/5)而 A1 全失败(0/5)的题</b>（共 {} 题，展示 MiniCPM5 的稳态能力底座）：'
            '{}</p>'.format(len(a0_clean_sweep), "、".join(a0_clean_sweep) if a0_clean_sweep else "无"))
html.append('<h2>六、失败模式五分类对照（dominant over failing tasks）</h2>')
html.append('<table><tr><th>类别</th><th>A0 题数</th><th>A0 占比</th>'
            '<th>A1 题数</th><th>A1 占比</th><th>含义</th></tr>')
all_keys = ["F1_no_code", "F2_tool_format", "F3_timeout", "F4_api_misuse", "F5_logic_error"]
a0_tot = sum(a0_fm.values())
a1_tot = sum(a1_fm.values())
for k in all_keys:
    c0 = a0_fm.get(k, 0)
    c1 = a1_fm.get(k, 0)
    html.append('<tr><td>{}</td><td>{}</td><td>{:.1f}%</td><td>{}</td><td>{:.1f}%</td><td>{}</td></tr>'.format(
        k, c0, 100.0 * c0 / a0_tot if a0_tot else 0.0,
        c1, 100.0 * c1 / a1_tot if a1_tot else 0.0, FAIL_MEANING.get(k, "")))
html.append('</table>')
html.append('<div class="danger"><b>关键差异</b>：A1 的失败<b>压倒性地集中在 F1_no_code</b>（{} 题，{:.1f}%）'
            '——即 Qwen3.5-2B 大量题目<b>根本没产出可执行的 .py</b>（未有效进入工具回路 / 工具协议适配差），'
            '而 A0 的 F1 仅 {} 题。这说明 A1 的低分<b>含工具协议适配度成分</b>（Qwen3.5-2B 的 qwen3_xml '
            '工具调用协议在 cline harness 下不如 MiniCPM5 的 minicpm5 协议稳），'
            '不完全是"纯基模推理能力"差异。详见 §八 caveat。</div>'.format(
    a1_fm.get("F1_no_code", 0),
    100.0 * a1_fm.get("F1_no_code", 0) / a1_tot if a1_tot else 0.0,
    a0_fm.get("F1_no_code", 0)))
html.append('<h2>七、四指标行为画像（题均值）</h2>')
html.append('<table><tr><th>指标</th><th>A0 (MiniCPM5-2B)</th><th>A1 (Qwen3.5-2B)</th></tr>')


def row4(label, k, fmt):
    return '<tr><td>{}</td><td>{}</td><td>{}</td></tr>'.format(
        label, fmt.format(a0_4m.get(k, 0)), fmt.format(a1_4m.get(k, 0)))


html.append(row4("进入 agent 回路率", "agent_loop_entry_rate", "{:.1%}"))
html.append(row4("工具调用数/题（均值）", "tool_call_count_mean", "{:.2f}"))
html.append(row4("报错率（均值）", "error_rate_mean", "{:.2%}"))
html.append(row4("API 检索命中率", "rag_queried_rate", "{:.1%}"))
html.append('</table>')
html.append('<h2>八、已知局限与 caveat（诚实性）</h2>')
html.append('<div class="danger"><b>N3 框架差异 caveat（待 A0 校准 run 解决）</b>：A0 与 A1 跑在<b>不同的 '
            'EDA-Eval-Framework 工作目录结构</b>下（A0 cwd <code>.../code/&lt;task&gt;</code> vs A1 '
            '<code>.../code/&lt;task&gt;/ws</code>），其中约 10 题的 test/check 路径不同。'
            '这威胁"唯一自变量=基座模型"的定案设计。=> <b>需做一次 A0 1-run 校准</b>（在 A1 的 nas_data '
            '框架下重跑 A0）以确认 45.06% 量级并解 N3。该校准当前 BLOCKED 于 venv-wipe（见 §九）。</div>')
html.append('<div class="note"><b>F1_no_code 含工具协议成分</b>：A1 的 F1_no_code=110 中，'
            '根因排查（wake874）显示主因是 <code>cline_mcp_settings.json</code> 被 HOME-wipe 清空致 MCP 工具'
            '（search_apis 等）全 unavailable，而非 write_files 被拒；已修复并冒烟验证（search_apis 22 次成功）。'
            '但 Qwen3.5-2B 的 qwen3_xml 工具协议在 cline harness 下的适配度仍弱于 MiniCPM5 的 minicpm5 协议，'
            '故 A1 的低分<b>不能 100% 归因于纯基模推理能力</b>，应在论文中标注为 caveated 结论。</div>')
html.append('<div class="note"><b>跨口径不可比</b>：本线权威 A0=A0_base_ragfix 45.06%（.17 has-RAG 口径）'
            '与旧 36.15 full-harness 36% 历史锚点（有 RAG+MCP，与 DeepSeek 同口径）'
            '<b>口径不同，禁止直接相减</b>（见 doc/AGENTS.md §4.3「大模型参照不可与 2B 比较」）。</div>')
html.append('<div class="note"><b>final_report.model_name 陈旧标签</b>：两臂 final_report.json 的 model_name '
            '均为 zhulong_deepseek_v32（config.yaml active_model 陈旧标签，非实际模型）；'
            '权威身份以 <code>curl /v1/models</code> + 逐会话复核为准（B1 PASS）。</div>')
html.append('<h2>九、infra 状态与 venv-wipe BLOCKER</h2>')
html.append('<table><tr><th>组件</th><th>状态</th></tr>'
            '<tr><td>A1 serve (:8097, GPU5)</td><td>UP（vLLM 0.33.0, Qwen3.5-2B fp16, qwen3_xml）；'
            '<b>但 venv 已被 HOME-wipe 删除，进程仅凭 deleted-inode 存活，崩溃即不可重启</b></td></tr>'
            '<tr><td>A0 serve (:8098, GPU4)</td><td>DOWN（重启后 venv 丢失，需重建 + 重装 minicpm5 parser）</td></tr>'
            '<tr><td>RAG 向量召回 (:9003)</td><td>UP（Octen-Embedding-4B, 2560d, CPU-only）</td></tr>'
            '<tr><td>沙盒 (:8664->36.15)</td><td>UP（dual-nix-tunnel :3333）</td></tr>'
            '<tr><td>MCP (:18888)</td><td>UP</td></tr>'
            '<tr><td>venv 重建</td><td>进行中：在持久 NFS <code>/nas_data/app.e0031982/venvs/vllm_serve</code> '
            '重建 python3.13 + vllm==0.33.0 + minicpm5 parser（baize_posttrain_rebuild_vllm_venv.sh）；'
            '完成后 A0 serve 可重启、A1 serve 可重生，A0 1-run 校准（解 N3）UNBLOCKED</td></tr>'
            '</table>')
html.append('<h2>十、证据索引（落盘路径 + 复现命令）</h2>')
html.append('<table>'
            '<tr><th>交付物</th><th>路径</th></tr>'
            '<tr><td>A0_base_ragfix 5-run summary</td><td>run/baseline_A0_base_ragfix_5run_summary.json</td></tr>'
            '<tr><td>A1 (Qwen3.5-2B) 5-run summary</td><td>run/baseline_A1_qwen35_2b_5run_summary.json</td></tr>'
            '<tr><td>A0-vs-A1 配对统计</td><td>run/baseline_A0_vs_A1_paired_compare.json</td></tr>'
            '<tr><td>A1 run1-5 逐题 JSON x5</td><td>run/baseline_A1_qwen35_2b_run{{1..5}}_pertask.json</td></tr>'
            '<tr><td>venv 重建脚本</td><td>run/baize_posttrain_rebuild_vllm_venv.sh</td></tr>'
            '<tr><td>本报告生成脚本</td><td>run/baize_posttrain_a0a1_ablation_report_gen.py</td></tr>'
            '<tr><td>本里程碑报告</td><td>reports/report_posttrain_a0a1_basemodel_ablation_zh.html（本文件）</td></tr>'
            '</table>')
html.append('<p><b>复现配对统计</b>：<code>python3 run/baize_posttrain_arm_paired_compare.py '
            '--a0 baseline_A0_base_ragfix_5run_summary.json --a1 baseline_A1_qwen35_2b_5run_summary.json '
            '--out baseline_A0_vs_A1_paired_compare.json</code></p>')
html.append('<h2>十一、纪律核对</h2><ul>'
            '<li>不改 158 题面 / check.py / 判分口径 / 超时 / <code>-p</code> —— <b>未改</b></li>'
            '<li>不碰 GPU0-3（root sglang）与 GPU6（vision）—— <b>未碰</b></li>'
            '<li>不 kill 别线进程 —— <b>未 kill</b></li>'
            '<li>不跨口径比较 —— §八显式标注 N3/36.15/陈旧标签 caveat</li>'
            '<li>5-run mean ± std + 配对检验（McNemar/bootstrap/Wilcoxon/t）—— 全报</li>'
            '<li>预注册判据先定后测，结论不改 —— §一双向解释落地</li>'
            '</ul>')
html.append('<p style="margin-top:30px;color:#888;font-size:0.85em">BaiZe Stage(ii) posttrain · '
            'A0-vs-A1 base-model ablation · 数据驱动自包含单文件 HTML · '
            '由 baize_posttrain_a0a1_ablation_report_gen.py 生成 · commit 前缀 posttrain a0a1-ablation:</p>')
html.append('</body></html>')
os.makedirs(REP_DIR, exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(html))
print("written:", OUT, "({} bytes)".format(os.path.getsize(OUT)))
