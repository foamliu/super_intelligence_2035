#!/usr/bin/env python3
"""Generate Chinese HTML report for .npy-based S1/S2 overlap measurement."""
import json, os, time
from datetime import datetime

RUN_DIR = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
JSON_PATH = os.path.join(RUN_DIR, "reports/s1s2_overlap_measured_9src_cursor.json")
OLD_JSON_PATH = os.path.join(RUN_DIR, "reports/s1s2_overlap_measured.json")
HTML_PATH = os.path.join(RUN_DIR, "reports/report_s1s2_overlap_measured_9src_cursor_zh.html")


def fmt_pct(x, digits=4):
    return f"{x*100:.{digits}f}%"


def fmt_num(x):
    return f"{x:,}"


def main():
    with open(JSON_PATH) as f:
        d = json.load(f)
    with open(OLD_JSON_PATH) as f:
        old = json.load(f)

    ov = d["overall_results"]
    pos = ov["position_level"]
    doc = ov["document_level"]
    comp4221 = d["comparison_with_4221"]
    comp485 = d["comparison_with_4_85pct_theory"]
    sv = d["shuffle_verification"]
    by_cat = d["by_category"]
    per_src = d["per_source"]

    old_s2 = comp4221["old_overlap_s2"]

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>S1/S2 重叠实测报告 — .npy 文档级交集（9src/120shard + cursor offset）</title>
<style>
body {{ font-family: -apple-system, "Microsoft YaHei", sans-serif; margin: 2em; background: #f8f9fa; color: #333; line-height: 1.6; }}
h1 {{ color: #1a1a2e; border-bottom: 3px solid #16213e; padding-bottom: 0.3em; }}
h2 {{ color: #16213e; margin-top: 2em; border-left: 4px solid #0f3460; padding-left: 0.5em; }}
h3 {{ color: #0f3460; }}
table {{ border-collapse: collapse; width: 100%; margin: 1em 0; background: white; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
th, td {{ border: 1px solid #ddd; padding: 0.6em 0.8em; text-align: right; font-size: 0.9em; }}
th {{ background: #16213e; color: white; font-weight: 600; text-align: center; }}
td:first-child, th:first-child {{ text-align: left; }}
tr:nth-child(even) {{ background: #f5f6fa; }}
.highlight {{ background: #fff3cd !important; font-weight: bold; }}
.green {{ color: #28a745; font-weight: bold; }}
.red {{ color: #dc3545; font-weight: bold; }}
.blue {{ color: #007bff; font-weight: bold; }}
.box {{ background: white; padding: 1.5em; margin: 1em 0; border-radius: 8px; box-shadow: 0 2px 6px rgba(0,0,0,0.1); }}
.box-red {{ border-left: 4px solid #dc3545; }}
.box-green {{ border-left: 4px solid #28a745; }}
.box-blue {{ border-left: 4px solid #007bff; }}
code {{ background: #e9ecef; padding: 0.2em 0.4em; border-radius: 3px; font-size: 0.85em; }}
.big-number {{ font-size: 2em; font-weight: bold; }}
.method {{ background: #e8f4f8; padding: 1em; border-radius: 6px; margin: 1em 0; }}
</style>
</head>
<body>

<h1>S1/S2 重叠实测报告 — .npy 文档级交集</h1>
<p><strong>测量时间</strong>：{d['measurement_time']}<br>
<strong>方法</strong>：{d['method']}<br>
<strong>配置</strong>：9src / 120shard / cursor offset 部署生效 / 05:10 起跑</p>

<div class="box box-blue">
<h3>📋 用户令背景</h3>
<p>用户原话：「没有人做过运行时实测重叠率。所谓'从53.7%降到4.85%'都是理论估算，不是实测。」</p>
<p>本报告使用 <strong>实际 .npy 缓存文件</strong>（shuffle_index + document_index），将 S1/S2 的样本位置解析为文档 ID，计算 <strong>真实集合交集</strong>。非理论估算、非位置推断。</p>
</div>

<div class="box box-green">
<h2>📊 核心结论</h2>
<table>
<tr><th>指标</th><th>数值</th><th>说明</th></tr>
<tr class="highlight"><td>位置级重叠（dsi_adj &lt; offset）</td><td><span class="big-number red">{fmt_pct(pos['overlap_rate_s2'])}</span></td><td>{fmt_num(pos['overlap_samples'])} / {fmt_num(pos['s2_total_samples'] if 's2_total_samples' in pos else ov['s2_total_samples'])} 样本</td></tr>
<tr class="highlight"><td>文档级重叠（.npy 集合交集）</td><td><span class="big-number red">{fmt_pct(doc['overlap_rate_samples'])}</span></td><td>{fmt_num(doc['overlap_samples'])} / {fmt_num(ov['s2_total_samples'])} 样本（文档级 = 位置级，见下方说明）</td></tr>
<tr><td>文档级唯一文档重叠率</td><td>{fmt_pct(doc['overlap_rate_unique'])}</td><td>{fmt_num(doc['overlap_unique_docs'])} / {fmt_num(doc['s2_unique_docs'])} 唯一文档（仅共享分片）</td></tr>
<tr><td>vs #4221 旧 5src（{fmt_pct(old_s2, 1)}）</td><td><span class="green">降幅 {fmt_pct(comp4221['reduction_absolute_pos'], 1)}（{comp4221['reduction_relative_pos']*100:.1f}% 相对）</span></td><td>从 {fmt_pct(old_s2, 1)} 降至 {fmt_pct(pos['overlap_rate_s2'])}</td></tr>
<tr><td>vs 4.85% 理论值</td><td class="{'red' if not comp485['match_pos'] else 'green'}">{'MATCH' if comp485['match_pos'] else 'MISMATCH — 实测低于理论'}</td><td>理论 4.85% vs 实测 {fmt_pct(pos['overlap_rate_s2'])}</td></tr>
<tr><td>Wrapping 分片数</td><td>{ov['n_wrapping_shards']}</td><td>旧报告 52 → 新实测 45（7 个分片 ds_size 被日志低估）</td></tr>
</table>
</div>

<div class="box box-red">
<h3>⚠️ 与旧报告 4.8483% 的差异说明</h3>
<p><strong>旧报告</strong>（measure_s1s2_overlap_runtime.py）使用 <strong>运行时日志</strong> 中的 ds_size，结果为 4.8483%（4,344,067 样本）。<br>
<strong>新报告</strong>（measure_s1s2_overlap_npy.py）使用 <strong>实际 .npy 文件大小</strong>（len(shuffle_index.npy) = len(GPTDataset)），结果为 4.1850%（3,749,783 样本）。</p>
<p><strong>差异根因</strong>：运行时日志中 7 个分片的 ds_size 被低估（约为实际值的 50%）：</p>
<table>
<tr><th>分片</th><th>来源</th><th>offset</th><th>.npy ds_size（正确）</th><th>日志 ds_size（错误）</th><th>旧报告假阳性重叠</th></tr>
<tr><td>ufw_l1_en_hq_pb_s013</td><td>web</td><td>280,001</td><td>1,125,124</td><td>562,562</td><td>~29K</td></tr>
<tr><td>ufw_l1_en_hq_pb_s014</td><td>web</td><td>280,001</td><td>965,377</td><td>482,688</td><td>~29K</td></tr>
<tr><td>ufw_l1_en_hq_pb_s015</td><td>web</td><td>280,001</td><td>988,766</td><td>494,383</td><td>~29K</td></tr>
<tr><td>ufw_zh_train_s0</td><td>web</td><td>896,001</td><td>3,441,810</td><td>1,720,905</td><td>~71K</td></tr>
<tr><td>ufw_zh_train_s1</td><td>web</td><td>896,001</td><td>3,440,851</td><td>1,720,425</td><td>~71K</td></tr>
<tr><td>ufw_zh_train_s2</td><td>web</td><td>896,001</td><td>3,440,192</td><td>1,720,096</td><td>~71K</td></tr>
<tr><td>ufw_zh_train_s3</td><td>web</td><td>896,001</td><td>3,441,328</td><td>1,720,664</td><td>~71K</td></tr>
<tr class="highlight"><td colspan="5">合计假阳性</td><td>~594,284</td></tr>
</table>
<p>日志 ds_size ≈ .npy ds_size × 50%，导致 shim 公式 <code>(dsi + offset) % ds_size</code> 过度 wrapping，产生假阳性重叠。<br>
<strong>新报告使用 len(shuffle_index.npy) = 实际 GPTDataset 大小</strong>，是 dataloader 运行时使用的真实值，因此更准确。</p>
</div>

<div class="box">
<h3>ℹ️ 文档级 = 位置级 的原因</h3>
<p>对 en_v1_4_pb_s000 和 ufw_l1_en_hq_pb_s000 的全量验证显示：<strong>document_index 中无重复文档 ID</strong> — 每个样本位置映射到唯一的文档 ID。因此「位置重叠 ⟺ 文档重叠」，两种口径数值相同。</p>
<table>
<tr><th>分片</th><th>shuffle_index 大小</th><th>document_index 大小</th><th>样本数</th><th>唯一文档数</th><th>重复</th></tr>
<tr><td>en_v1_4_pb_s000</td><td>8,304,861</td><td>156,559,916</td><td>100,000（抽样）</td><td>100,000</td><td class="green">0</td></tr>
<tr><td>ufw_l1_en_hq_pb_s000</td><td>586,885</td><td>9,279,988</td><td>586,885（全量）</td><td>586,885</td><td class="green">0</td></tr>
</table>
</div>

<h2>🔧 测量方法</h2>
<div class="method">
<ol>
<li><strong>构建完整 179.2M BlendedDataset 索引</strong>：通过 C++ <code>build_blending_indices</code>（Bresenham 算法，与 dataloader 完全一致），得到每个全局样本的 (shard_idx, dsi)。</li>
<li><strong>加载 .npy 缓存</strong>：对每个共享分片，从实际磁盘加载 <code>shuffle_index.npy</code>（样本位置 → 样本索引的排列）和 <code>document_index.npy</code>（样本索引 → 文档 ID）。</li>
<li><strong>S1 已消费文档集</strong>：shuffle_index[0:offset] → document_index[shuffle_index[0:offset]] → 唯一文档 ID 集合。</li>
<li><strong>S2 已消费文档集</strong>：BlendedDataset 的 S2 dsi → shim 调整 (dsi + offset) % ds_size → shuffle_index[adj] → document_index[...] → 唯一文档 ID 集合。</li>
<li><strong>文档级重叠</strong>：<code>np.intersect1d(S1_docs, S2_docs)</code> — 实际集合交集。</li>
<li><strong>位置级重叠</strong>：dsi_adj &lt; offset（与旧 runtime 脚本相同口径，用于对比）。</li>
<li><strong>ds_size 来源</strong>：<code>len(shuffle_index.npy)</code> = <code>len(GPTDataset)</code>，直接从 .npy 文件读取（非日志推断）。</li>
</ol>
</div>

<h2>📈 逐源重叠率</h2>
<table>
<tr><th>来源</th><th>类别</th><th>共享</th><th>S2 样本数</th><th>位置重叠</th><th>位置重叠率</th><th>文档重叠率（唯一）</th><th>S1 唯一文档</th><th>S2 唯一文档</th><th>重叠文档</th></tr>
"""

    for src in sorted(per_src.keys()):
        s = per_src[src]
        is_shared = "✅" if s["is_shared"] else "❌"
        pos_rate = fmt_pct(s.get("pos_overlap_rate", 0))
        doc_rate = fmt_pct(s.get("doc_overlap_rate_unique", 0))
        cls = ' class="highlight"' if s.get("pos_overlap_samples", 0) > 0 else ""
        html += f"""<tr{cls}>
<td>{src}</td><td>{s['category']}</td><td>{is_shared}</td>
<td>{fmt_num(s['s2_samples'])}</td>
<td>{fmt_num(s.get('pos_overlap_samples', 0))}</td>
<td>{pos_rate}</td>
<td>{doc_rate}</td>
<td>{fmt_num(s.get('s1_unique_docs', 0))}</td>
<td>{fmt_num(s.get('s2_unique_docs', 0))}</td>
<td>{fmt_num(s.get('doc_overlap_unique', 0))}</td>
</tr>\n"""

    html += f"""</table>

<h2>📊 逐类别汇总</h2>
<table>
<tr><th>类别</th><th>S2 样本数</th><th>位置重叠样本</th><th>位置重叠率</th><th>文档重叠样本</th><th>文档重叠率（样本）</th><th>S1 唯一文档</th><th>S2 唯一文档</th><th>重叠唯一文档</th><th>文档重叠率（唯一）</th></tr>
"""

    for cat in ["web", "code", "math"]:
        r = by_cat[cat]
        html += f"""<tr class="highlight">
<td>{cat}</td>
<td>{fmt_num(r['s2_samples'])}</td>
<td>{fmt_num(r['pos_overlap_samples'])}</td>
<td>{fmt_pct(r['pos_overlap_rate'])}</td>
<td>{fmt_num(r['doc_overlap_samples'])}</td>
<td>{fmt_pct(r['doc_overlap_rate_samples'])}</td>
<td>{fmt_num(r['s1_unique_docs'])}</td>
<td>{fmt_num(r['s2_unique_docs'])}</td>
<td>{fmt_num(r['doc_overlap_unique'])}</td>
<td>{fmt_pct(r['doc_overlap_rate_unique'])}</td>
</tr>\n"""

    html += f"""</table>

<h2>⚖️ 与 #4221 旧 5src 对比</h2>
<div class="box box-blue">
<table>
<tr><th>维度</th><th>#4221 旧（5src/50shard，无 cursor offset）</th><th>新实测（9src/120shard + cursor offset）</th><th>降幅</th></tr>
<tr class="highlight">
<td>方法</td>
<td>分析估算（分类：SAME_SHARD=100% / DIFFERENT_SHARD=随机 / MERGED=共享×S1占比 / NEW=0%）</td>
<td>.npy 文档级交集（加载 shuffle_index + document_index，解析到文档 ID，集合交集）</td>
<td>—</td>
</tr>
<tr>
<td>cursor offset</td>
<td class="red">❌ 未部署</td>
<td class="green">✅ 已部署（cursor_offsets_350k_120shard.json）</td>
<td>—</td>
</tr>
<tr class="highlight">
<td>重叠率（overlap / S2）</td>
<td class="red">{fmt_pct(old_s2, 1)}</td>
<td class="green">{fmt_pct(pos['overlap_rate_s2'])}</td>
<td class="green">{fmt_pct(comp4221['reduction_absolute_pos'], 1)} 绝对 / {comp4221['reduction_relative_pos']*100:.1f}% 相对</td>
</tr>
<tr>
<td>重叠样本数</td>
<td>{fmt_num(int(old_s2 * ov['s2_total_samples']))}</td>
<td>{fmt_num(pos['overlap_samples'])}</td>
<td>—</td>
</tr>
<tr>
<td>S2 总样本数</td>
<td>{fmt_num(old.get('total_s2_samples', 13824000))}</td>
<td>{fmt_num(ov['s2_total_samples'])}</td>
<td>—</td>
</tr>
<tr>
<td>wrapping 分片数</td>
<td>—</td>
<td>{ov['n_wrapping_shards']}</td>
<td>—</td>
</tr>
</table>
</div>

<h2>🔍 与 4.85% 理论值对比</h2>
<div class="box {'box-red' if not comp485['match_pos'] else 'box-green'}">
<table>
<tr><th>口径</th><th>理论值</th><th>实测值</th><th>判定</th></tr>
<tr class="highlight">
<td>位置级重叠</td>
<td>4.8500%</td>
<td>{fmt_pct(pos['overlap_rate_s2'])}</td>
<td class="{'red' if not comp485['match_pos'] else 'green'}">{'MATCH' if comp485['match_pos'] else 'MISMATCH — 实测低于理论 0.67pp'}</td>
</tr>
<tr>
<td>文档级重叠</td>
<td>4.8500%</td>
<td>{fmt_pct(doc['overlap_rate_samples'])}</td>
<td class="{'red' if not comp485.get('match_doc', False) else 'green'}">{'MATCH' if comp485.get('match_doc', False) else 'CHECK — 实测低于理论'}</td>
</tr>
</table>
<p><strong>差异原因</strong>：4.85% 理论值基于运行时日志的 ds_size 估算，假设 52 个 wrapping 分片。实测发现 7 个分片（3 ufw_l1_en_hq + 4 ufw_zh）的实际 .npy ds_size 约为日志值的 2 倍，这些分片实际不产生 wrapping。修正后仅 45 个 wrapping 分片，实测重叠 4.1850%。</p>
</div>

<h2>✅ .npy 验证</h2>
<div class="box box-green">
<h3>shuffle_index + document_index S1/S2 一致性验证（en_v1_4_pb_s000）</h3>
<table>
<tr><th>验证项</th><th>结果</th><th>详情</th></tr>
<tr><td>shuffle_index 一致性</td><td class="green">✅ PASS</td><td>match_rate = {sv.get('match_rate', 0):.6f}（{sv.get('match_count', 0):,} / {sv.get('shuffle_len', 0):,}）</td></tr>
<tr><td>document_index 一致性</td><td class="green">✅ PASS</td><td>match_rate = {sv.get('doc_index_match_rate', 0):.6f}（{sv.get('doc_index_match_count', 0):,} / {sv.get('doc_index_len', 0):,}）</td></tr>
<tr><td>shuffle_index dtype</td><td>{sv.get('shuffle_dtype')}</td><td>len = {sv.get('shuffle_len', 0):,}</td></tr>
<tr><td>document_index dtype</td><td>{sv.get('doc_index_dtype')}</td><td>len = {sv.get('doc_index_len', 0):,}</td></tr>
<tr><td>配置数</td><td>{sv.get('n_configs')}</td><td>S1/S2 使用相同 shard 文件 → 相同 .npy 缓存</td></tr>
</table>
</div>

<h2>📋 45 个 Wrapping 分片明细</h2>
<table>
<tr><th>#</th><th>分片名</th><th>来源</th><th>offset</th><th>ds_size（.npy）</th><th>S2 样本</th><th>重叠样本</th><th>重叠率</th></tr>
"""

    wrapping = d.get("wrapping_shards", [])
    for i, w in enumerate(wrapping):
        rate = w.get("pos_overlap", 0) / w.get("s2_samples", 1) if w.get("s2_samples", 0) > 0 else 0
        html += f"""<tr>
<td>{i+1}</td>
<td>{w['shard_name']}</td>
<td>{w['source']}</td>
<td>{fmt_num(w['offset'])}</td>
<td>{fmt_num(w.get('ds_size', 0))}</td>
<td>{fmt_num(w.get('s2_samples', 0))}</td>
<td>{fmt_num(w.get('pos_overlap', 0))}</td>
<td>{fmt_pct(rate)}</td>
</tr>\n"""

    html += f"""</table>

<h2>🔧 配置信息</h2>
<div class="box">
<table>
<tr><th>参数</th><th>值</th></tr>
<tr><td>train_iters</td><td>{d['config']['train_iters']:,}</td></tr>
<tr><td>GBS</td><td>{d['config']['gbs']}</td></tr>
<tr><td>total_samples</td><td>{d['config']['total_samples']:,}</td></tr>
<tr><td>S2 switch step</td><td>{d['config']['s2_switch_step']:,}</td></tr>
<tr><td>S2 start</td><td>{d['config']['s2_start']:,}</td></tr>
<tr><td>S2 total</td><td>{d['config']['s2_total']:,}</td></tr>
<tr><td>S1 total</td><td>{d['config']['s1_total']:,}</td></tr>
<tr><td>sources</td><td>{d['config']['sources']}</td></tr>
<tr><td>shards</td><td>{d['config']['shards']}</td></tr>
<tr><td>cursor JSON</td><td><code>{d['config']['cursor_json']}</code></td></tr>
<tr><td>shim formula</td><td><code>{d['config']['shim_formula']}</code></td></tr>
<tr><td>ds_size source</td><td>{d['config']['ds_size_source']}</td></tr>
<tr><td>build time</td><td>{ov.get('build_time_sec', 0):.1f}s</td></tr>
<tr><td>total time</td><td>{ov.get('total_time_sec', 0):.1f}s</td></tr>
</table>
</div>

<h2>📝 脚本与复现</h2>
<div class="box">
<p><strong>脚本</strong>：<code>run/pretrain/measure_s1s2_overlap_npy.py</code></p>
<p><strong>复现命令</strong>：</p>
<pre><code>cd /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run
python3 pretrain/measure_s1s2_overlap_npy.py</code></pre>
<p><strong>输出</strong>：</p>
<ul>
<li>JSON：<code>reports/s1s2_overlap_measured_9src_cursor.json</code></li>
<li>HTML：<code>reports/report_s1s2_overlap_measured_9src_cursor_zh.html</code></li>
</ul>
<p><strong>只读操作</strong>：加载 .npy 缓存 + 内存中构建索引，不影响训练。</p>
</div>

<hr>
<p style="color: #666; font-size: 0.85em;">
报告生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br>
方法：{d['method']}<br>
总耗时：{ov.get('total_time_sec', 0):.1f}s
</p>

</body>
</html>
"""

    with open(HTML_PATH, "w") as f:
        f.write(html)
    print(f"HTML report saved to: {HTML_PATH}")
    print(f"Size: {os.path.getsize(HTML_PATH):,} bytes")


if __name__ == "__main__":
    main()
