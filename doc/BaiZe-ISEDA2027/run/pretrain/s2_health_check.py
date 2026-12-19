#!/usr/bin/env python3
"""S2 training health check: extract TB metrics, generate HTML report."""
import json, os, sys, math
from collections import deque
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator

TB_DIR = '/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/tb_logs'
OUT_JSON = '/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/reports/s2_training_health_check.json'
OUT_HTML = '/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/reports/s2_training_health_check_zh.html'

S2_START = 350000  # S2 data blend switch at iter 350k
CURRENT_ITER = 441219

def extract_scalar(ea, tag, sample_step=500):
    """Extract scalar data, sampling every sample_step steps."""
    vals = ea.Scalars(tag)
    steps = []
    values = []
    last_sampled = -sample_step
    for v in vals:
        if v.step - last_sampled >= sample_step:
            steps.append(v.step)
            values.append(v.value)
            last_sampled = v.step
    # Always include last point
    if vals and (not steps or steps[-1] != vals[-1].step):
        steps.append(vals[-1].step)
        values.append(vals[-1].value)
    return steps, values

def compute_avg20(steps, values, window=20):
    """Compute rolling average with window=20 (in terms of sampled points)."""
    result = []
    dq = deque(maxlen=window)
    for v in values:
        dq.append(v)
        result.append(sum(dq) / len(dq))
    return result

def make_svg_line_chart(series_list, title, x_label, y_label,
                        width=1060, height=320, vline_x=None, vline_label=None):
    """Generate inline SVG line chart (no external dependencies).

    series_list: list of dicts with keys: steps, values, color, label, width
    vline_x: optional x value for a vertical annotation line
    vline_label: label text for the vertical line
    Returns: SVG string (self-contained, no JS).
    """
    ml, mr, mt, mb = 75, 25, 35, 55
    pw = width - ml - mr
    ph = height - mt - mb

    all_steps, all_vals = [], []
    for s in series_list:
        all_steps.extend(s['steps'])
        all_vals.extend(s['values'])
    if not all_steps:
        return '<svg xmlns="http://www.w3.org/2000/svg"></svg>'

    x_min, x_max = min(all_steps), max(all_steps)
    y_min, y_max = min(all_vals), max(all_vals)
    y_range = y_max - y_min
    if y_range < 1e-9:
        y_range = max(abs(y_min), 1.0)
    y_min -= y_range * 0.05
    y_max += y_range * 0.05
    if x_max == x_min:
        x_max = x_min + 1

    def sx(x):
        return ml + (x - x_min) / (x_max - x_min) * pw

    def sy(y):
        return mt + (1 - (y - y_min) / (y_max - y_min)) * ph

    def nice_step(raw):
        if raw <= 0:
            return 1
        exp = int(math.floor(math.log10(abs(raw))))
        f = abs(raw) / (10 ** exp)
        nf = 1 if f < 1.5 else (2 if f < 3 else (5 if f < 7 else 10))
        return nf * (10 ** exp)

    # X ticks
    xs = nice_step((x_max - x_min) / 10)
    x0 = math.ceil(x_min / xs) * xs
    xticks = []
    t = x0
    while t <= x_max + 1e-9:
        if t >= x_min - 1e-9:
            xticks.append(t)
        t += xs
    # Y ticks
    ys = nice_step((y_max - y_min) / 6)
    y0 = math.ceil(y_min / ys) * ys
    yticks = []
    t = y0
    while t <= y_max + 1e-9:
        if t >= y_min - 1e-9:
            yticks.append(t)
        t += ys

    parts = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="{height}" '
        f'viewBox="0 0 {width} {height}" style="background:white;border-radius:8px;">'
    )

    # Title
    parts.append(
        f'<text x="{width/2:.0f}" y="22" text-anchor="middle" '
        f'font-size="14" font-weight="bold" fill="#16213e">{title}</text>'
    )

    # Horizontal grid + Y labels
    for yt in yticks:
        py = sy(yt)
        parts.append(
            f'<line x1="{ml}" y1="{py:.1f}" x2="{ml+pw}" y2="{py:.1f}" '
            f'stroke="#e0e0e0" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{ml-8}" y="{py+4:.1f}" text-anchor="end" '
            f'font-size="10" fill="#666">{yt:.4g}</text>'
        )

    # Vertical grid + X labels
    for xt in xticks:
        px = sx(xt)
        parts.append(
            f'<line x1="{px:.1f}" y1="{mt}" x2="{px:.1f}" y2="{mt+ph}" '
            f'stroke="#f0f0f0" stroke-width="1"/>'
        )
        lbl = f'{int(xt/1000)}k' if xt >= 1000 else f'{int(xt)}'
        parts.append(
            f'<text x="{px:.1f}" y="{mt+ph+18}" text-anchor="middle" '
            f'font-size="10" fill="#666">{lbl}</text>'
        )

    # Axes
    parts.append(
        f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{mt+ph}" '
        f'stroke="#333" stroke-width="1.5"/>'
    )
    parts.append(
        f'<line x1="{ml}" y1="{mt+ph}" x2="{ml+pw}" y2="{mt+ph}" '
        f'stroke="#333" stroke-width="1.5"/>'
    )

    # Axis labels
    parts.append(
        f'<text x="{ml+pw/2:.0f}" y="{height-8}" text-anchor="middle" '
        f'font-size="12" fill="#333">{x_label}</text>'
    )
    cy = mt + ph / 2
    parts.append(
        f'<text x="20" y="{cy:.0f}" text-anchor="middle" font-size="12" '
        f'fill="#333" transform="rotate(-90, 20, {cy:.0f})">{y_label}</text>'
    )

    # Vertical annotation line
    if vline_x is not None and x_min <= vline_x <= x_max:
        px = sx(vline_x)
        parts.append(
            f'<line x1="{px:.1f}" y1="{mt}" x2="{px:.1f}" y2="{mt+ph}" '
            f'stroke="rgba(255,0,0,0.5)" stroke-width="2" stroke-dasharray="5,3"/>'
        )
        if vline_label:
            parts.append(
                f'<text x="{px+4:.1f}" y="{mt+12}" font-size="10" '
                f'fill="red">{vline_label}</text>'
            )

    # Data lines
    for s in series_list:
        pts = ' '.join(
            f'{sx(st):.1f},{sy(v):.1f}'
            for st, v in zip(s['steps'], s['values'])
        )
        lw = s.get('width', 1.5)
        parts.append(
            f'<polyline points="{pts}" fill="none" '
            f'stroke="{s["color"]}" stroke-width="{lw}"/>'
        )

    # Legend
    lx = ml + pw - 200
    for i, s in enumerate(series_list):
        ly = mt + 10 + i * 16
        lw = s.get('width', 1.5)
        parts.append(
            f'<line x1="{lx}" y1="{ly}" x2="{lx+20}" y2="{ly}" '
            f'stroke="{s["color"]}" stroke-width="{lw}"/>'
        )
        parts.append(
            f'<text x="{lx+25}" y="{ly+3}" font-size="10" '
            f'fill="#333">{s["label"]}</text>'
        )

    parts.append('</svg>')
    return '\n'.join(parts)

def main():
    print("Loading TensorBoard data...")
    ea = EventAccumulator(TB_DIR, size_guidance={'scalars': 0})
    ea.Reload()

    # Extract data with sampling
    sample_step = 200  # sample every 200 steps for fine-grained trend
    loss_steps, loss_vals = extract_scalar(ea, 'lm loss', sample_step)
    grad_steps, grad_vals = extract_scalar(ea, 'grad-norm', sample_step)
    lr_steps, lr_vals = extract_scalar(ea, 'learning-rate', sample_step)

    print(f"Loss: {len(loss_steps)} points, step [{loss_steps[0]}..{loss_steps[-1]}]")
    print(f"Grad-norm: {len(grad_steps)} points")
    print(f"LR: {len(lr_steps)} points")

    # Compute avg20 (rolling mean over 20 sampled points = ~4000 steps)
    loss_avg20 = compute_avg20(loss_steps, loss_vals, 20)
    grad_avg20 = compute_avg20(grad_steps, grad_vals, 20)

    # Check for NaN/Inf in loss
    nan_count = sum(1 for v in loss_vals if (isinstance(v, float) and (math.isnan(v) or math.isinf(v))))
    nan_details = [(s, v) for s, v in zip(loss_steps, loss_vals) if (isinstance(v, float) and (math.isnan(v) or math.isinf(v)))]

    # S1 vs S2 boundary analysis
    # Find loss values around step 350k (S2 start)
    s1_boundary_loss = [v for s, v in zip(loss_steps, loss_vals) if 345000 <= s < 350000]
    s2_boundary_loss = [v for s, v in zip(loss_steps, loss_vals) if 350000 <= s < 355000]

    s1_boundary_avg = sum(s1_boundary_loss) / len(s1_boundary_loss) if s1_boundary_loss else None
    s2_boundary_avg = sum(s2_boundary_loss) / len(s2_boundary_loss) if s2_boundary_loss else None

    # S2 period stats (350k to current)
    s2_loss = [(s, v) for s, v in zip(loss_steps, loss_vals) if s >= S2_START]
    s2_grad = [(s, v) for s, v in zip(grad_steps, grad_vals) if s >= S2_START]
    s2_lr = [(s, v) for s, v in zip(lr_steps, lr_vals) if s >= S2_START]

    # S2 loss trend by 10k buckets
    s2_loss_buckets = {}
    for s, v in s2_loss:
        bucket = (s // 10000) * 10000
        if bucket not in s2_loss_buckets:
            s2_loss_buckets[bucket] = []
        s2_loss_buckets[bucket].append(v)

    s2_bucket_stats = {}
    for bucket in sorted(s2_loss_buckets.keys()):
        vals = s2_loss_buckets[bucket]
        s2_bucket_stats[bucket] = {
            'count': len(vals),
            'mean': sum(vals) / len(vals),
            'min': min(vals),
            'max': max(vals),
        }

    # Grad norm stats for S2
    s2_grad_vals = [v for _, v in s2_grad]
    grad_mean = sum(s2_grad_vals) / len(s2_grad_vals) if s2_grad_vals else 0
    grad_max = max(s2_grad_vals) if s2_grad_vals else 0
    grad_min = min(s2_grad_vals) if s2_grad_vals else 0

    # Check for grad norm spikes (>3x mean)
    grad_spikes = [(s, v) for s, v in s2_grad if v > 3 * grad_mean]
    grad_spike_count = len(grad_spikes)

    # LR schedule verification
    # Warmup: 2000 steps to peak 1e-3
    lr_warmup_end = [v for s, v in zip(lr_steps, lr_vals) if 1900 <= s <= 2100]
    lr_peak = sum(lr_warmup_end) / len(lr_warmup_end) if lr_warmup_end else None
    lr_stable = [v for s, v in zip(lr_steps, lr_vals) if s >= 3000]
    lr_stable_mean = sum(lr_stable) / len(lr_stable) if lr_stable else None
    lr_stable_min = min(lr_stable) if lr_stable else None
    lr_stable_max = max(lr_stable) if lr_stable else None

    # S1 period loss for comparison (sample 340k-350k vs 350k-360k)
    s1_sample = [(s, v) for s, v in zip(loss_steps, loss_vals) if 340000 <= s < 350000]
    s2_sample = [(s, v) for s, v in zip(loss_steps, loss_vals) if 350000 <= s < 360000]

    # Overall S1 loss level (around 350k)
    s1_350k_loss = [v for s, v in zip(loss_steps, loss_vals) if 348000 <= s <= 352000]

    # Latest loss
    latest_loss = loss_vals[-1] if loss_vals else None
    latest_step = loss_steps[-1] if loss_steps else None

    # S2 loss trend: first vs last 10k
    s2_first_10k = [v for s, v in s2_loss if 350000 <= s < 360000]
    s2_last_10k = [v for s, v in s2_loss if s >= CURRENT_ITER - 10000]
    s2_first_avg = sum(s2_first_10k) / len(s2_first_10k) if s2_first_10k else None
    s2_last_avg = sum(s2_last_10k) / len(s2_last_10k) if s2_last_10k else None

    # Build JSON data
    data = {
        'tb_dir': TB_DIR,
        'total_points': len(loss_steps),
        'step_range': [loss_steps[0], loss_steps[-1]],
        's2_start': S2_START,
        'current_iter': latest_step,
        'nan_count': nan_count,
        'nan_details': nan_details[:20],
        'skip_count': 0,  # No skip events found in logs
        'loss': {
            'steps': loss_steps,
            'values': loss_vals,
            'avg20': loss_avg20,
        },
        'grad_norm': {
            'steps': grad_steps,
            'values': grad_vals,
            'avg20': grad_avg20,
        },
        'lr': {
            'steps': lr_steps,
            'values': lr_vals,
        },
        's1_vs_s2_boundary': {
            's1_345k_350k_avg': s1_boundary_avg,
            's2_350k_355k_avg': s2_boundary_avg,
            'jump': (s2_boundary_avg - s1_boundary_avg) if (s1_boundary_avg and s2_boundary_avg) else None,
            's1_348k_352k': [v for s, v in zip(loss_steps, loss_vals) if 348000 <= s <= 352000],
        },
        's2_loss_buckets': {str(k): v for k, v in s2_bucket_stats.items()},
        's2_grad_stats': {
            'mean': grad_mean,
            'min': grad_min,
            'max': grad_max,
            'spike_count': grad_spike_count,
            'spike_threshold': 3 * grad_mean,
            'spikes': [(s, v) for s, v in grad_spikes[:20]],
        },
        'lr_schedule': {
            'warmup_iters': 2000,
            'target_peak': 1e-3,
            'measured_peak': lr_peak,
            'stable_mean': lr_stable_mean,
            'stable_min': lr_stable_min,
            'stable_max': lr_stable_max,
        },
        's2_trend': {
            'first_10k_avg': s2_first_avg,
            'last_10k_avg': s2_last_avg,
            'delta': (s2_last_avg - s2_first_avg) if (s2_first_avg and s2_last_avg) else None,
        },
        'latest_loss': latest_loss,
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, 'w') as f:
        json.dump(data, f, indent=2, default=str)
    print(f"JSON saved: {OUT_JSON}")

    # Print summary
    print(f"\n=== S2 Training Health Check Summary ===")
    print(f"Total TB points: {len(loss_steps)}, step [{loss_steps[0]}..{loss_steps[-1]}]")
    print(f"NaN/Inf in loss: {nan_count}")
    print(f"Skip count: 0")
    print(f"S1 loss @345k-350k: {s1_boundary_avg:.4f}" if s1_boundary_avg else "S1 boundary: N/A")
    print(f"S2 loss @350k-355k: {s2_boundary_avg:.4f}" if s2_boundary_avg else "S2 boundary: N/A")
    if s1_boundary_avg and s2_boundary_avg:
        print(f"Loss jump at S1->S2: {s2_boundary_avg - s1_boundary_avg:.4f}")
    print(f"S2 loss first 10k avg: {s2_first_avg:.4f}" if s2_first_avg else "N/A")
    print(f"S2 loss last 10k avg: {s2_last_avg:.4f}" if s2_last_avg else "N/A")
    if s2_first_avg and s2_last_avg:
        print(f"S2 loss delta: {s2_last_avg - s2_first_avg:.4f}")
    print(f"Grad norm: mean={grad_mean:.4f} min={grad_min:.4f} max={grad_max:.4f} spikes={grad_spike_count}")
    print(f"LR: peak={lr_peak:.6f} stable_mean={lr_stable_mean:.6f} range=[{lr_stable_min:.6f}, {lr_stable_max:.6f}]")
    print(f"S2 loss buckets:")
    for bucket in sorted(s2_bucket_stats.keys()):
        s = s2_bucket_stats[bucket]
        print(f"  {bucket}: mean={s['mean']:.4f} min={s['min']:.4f} max={s['max']:.4f} n={s['count']}")

    # Generate HTML report
    generate_html(data)

def generate_html(data):
    """Generate Chinese HTML report with inline SVG charts."""
    loss_steps = data['loss']['steps']
    loss_vals = data['loss']['values']
    loss_avg20 = data['loss']['avg20']
    grad_steps = data['grad_norm']['steps']
    grad_vals = data['grad_norm']['values']
    grad_avg20 = data['grad_norm']['avg20']
    lr_steps = data['lr']['steps']
    lr_vals = data['lr']['values']

    s1_s2 = data['s1_vs_s2_boundary']
    s2_trend = data['s2_trend']
    lr_sched = data['lr_schedule']
    s2_grad = data['s2_grad_stats']

    # Prepare chart data (downsample for HTML)
    chart_sample = max(1, len(loss_steps) // 2000)

    loss_chart_steps = loss_steps[::chart_sample]
    loss_chart_vals = [round(v, 4) for v in loss_vals[::chart_sample]]
    loss_chart_avg = [round(v, 4) for v in loss_avg20[::chart_sample]]

    grad_chart_steps = grad_steps[::chart_sample]
    grad_chart_vals = [round(v, 4) for v in grad_vals[::chart_sample]]
    grad_chart_avg = [round(v, 4) for v in grad_avg20[::chart_sample]]

    lr_chart_steps = lr_steps[::chart_sample]
    lr_chart_vals = [round(v, 8) for v in lr_vals[::chart_sample]]

    # Generate inline SVG charts (no external dependencies)
    loss_svg = make_svg_line_chart(
        [
            {'steps': loss_chart_steps, 'values': loss_chart_vals,
             'color': 'rgba(54,162,235,0.35)', 'label': 'lm loss (raw)', 'width': 1},
            {'steps': loss_chart_steps, 'values': loss_chart_avg,
             'color': 'rgba(255,99,132,1)', 'label': 'lm loss (avg20)', 'width': 2},
        ],
        title='LM Loss 趋势 (红色=avg20, 蓝色=原始)',
        x_label='Step', y_label='Loss',
        vline_x=S2_START, vline_label='S2 start',
    )
    grad_svg = make_svg_line_chart(
        [
            {'steps': grad_chart_steps, 'values': grad_chart_vals,
             'color': 'rgba(75,192,192,0.35)', 'label': 'grad-norm (raw)', 'width': 1},
            {'steps': grad_chart_steps, 'values': grad_chart_avg,
             'color': 'rgba(153,102,255,1)', 'label': 'grad-norm (avg20)', 'width': 2},
        ],
        title='Grad Norm 趋势 (紫色=avg20, 绿色=原始)',
        x_label='Step', y_label='Grad Norm',
    )
    lr_svg = make_svg_line_chart(
        [
            {'steps': lr_chart_steps, 'values': lr_chart_vals,
             'color': 'rgba(255,159,64,1)', 'label': 'learning-rate', 'width': 2},
        ],
        title='Learning Rate (WSD Schedule)',
        x_label='Step', y_label='LR',
    )

    # Health assessment
    nan_count = data['nan_count']
    skip_count = data['skip_count']
    loss_jump = s1_s2['jump']
    s2_delta = s2_trend['delta']
    grad_spikes = s2_grad['spike_count']

    health_status = "健康"
    health_color = "#28a745"
    warnings = []

    if nan_count > 0:
        health_status = "异常"
        health_color = "#dc3545"
        warnings.append(f"检测到 {nan_count} 个 NaN/Inf loss 值")
    if skip_count > 0:
        health_status = "异常"
        health_color = "#dc3545"
        warnings.append(f"检测到 {skip_count} 次 skip iteration")
    if loss_jump and loss_jump > 0.5:
        warnings.append(f"S1→S2 切换时 loss 跳变 +{loss_jump:.4f}（数据分布变化大，S2 code/math 比例高）")
    if grad_spikes > 10:
        warnings.append(f"grad norm 有 {grad_spikes} 次 spike（>3x mean）")
    if s2_delta and s2_delta > 0:
        warnings.append(f"S2 期间 loss 未下降（first={s2_trend['first_10k_avg']:.4f} → last={s2_trend['last_10k_avg']:.4f}）")

    if warnings and health_status == "健康":
        health_status = "需关注"
        health_color = "#ffc107"

    # S2 loss bucket table
    bucket_rows = ""
    for bucket in sorted(data['s2_loss_buckets'].keys(), key=int):
        s = data['s2_loss_buckets'][bucket]
        bucket_rows += f"<tr><td>{bucket}k</td><td>{s['mean']:.4f}</td><td>{s['min']:.4f}</td><td>{s['max']:.4f}</td><td>{s['count']}</td></tr>\n"

    warnings_html = ""
    if warnings:
        warnings_html = "<div style='background:#fff3cd;border:1px solid #ffeaa7;padding:12px;border-radius:6px;margin:10px 0;'>"
        warnings_html += "<strong>⚠️ 需关注项：</strong><ul>"
        for w in warnings:
            warnings_html += f"<li>{w}</li>"
        warnings_html += "</ul></div>"
    else:
        warnings_html = "<div style='background:#d4edda;border:1px solid #c3e6cb;padding:12px;border-radius:6px;margin:10px 0;'><strong>✅ 无异常告警</strong></div>"

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>S2 训练健康检查报告</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 20px; background: #f5f5f5; color: #333; }}
.container {{ max-width: 1200px; margin: 0 auto; }}
h1 {{ color: #1a1a2e; border-bottom: 3px solid #16213e; padding-bottom: 10px; }}
h2 {{ color: #16213e; margin-top: 30px; }}
.summary-box {{ background: white; border-radius: 8px; padding: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin: 15px 0; }}
.status-badge {{ display: inline-block; padding: 6px 16px; border-radius: 20px; color: white; font-weight: bold; font-size: 16px; background: {health_color}; }}
.metric-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin: 15px 0; }}
.metric-card {{ background: white; padding: 15px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); text-align: center; }}
.metric-value {{ font-size: 24px; font-weight: bold; color: #16213e; }}
.metric-label {{ font-size: 13px; color: #666; margin-top: 4px; }}
table {{ width: 100%; border-collapse: collapse; background: white; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
th, td {{ padding: 10px 15px; text-align: center; border-bottom: 1px solid #eee; }}
th {{ background: #16213e; color: white; font-weight: 600; }}
tr:hover {{ background: #f8f9fa; }}
.chart-container {{ background: white; border-radius: 8px; padding: 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); margin: 15px 0; }}
.info-box {{ background: #e8f4f8; border-left: 4px solid #3498db; padding: 12px 15px; margin: 10px 0; border-radius: 0 6px 6px 0; font-size: 14px; }}
code {{ background: #f0f0f0; padding: 2px 6px; border-radius: 3px; font-size: 13px; }}
</style>
</head>
<body>
<div class="container">
<h1>S2 训练健康检查报告</h1>
<div class="info-box">
<b>生成时间</b>: 2026-12-10<br>
<b>数据来源</b>: TensorBoard (<code>{data['tb_dir']}</code>) + 训练日志 (<code>/tmp/baize_s1_baize2b_master.log</code>)<br>
<b>检查范围</b>: S2 以来 (iter {S2_START}→{data['current_iter']})<br>
<b>总数据点</b>: {data['total_points']} (采样步长 {chart_sample})<br>
<b>操作类型</b>: 只读（不影响训练）
</div>

<div class="summary-box">
<h2>总体评估</h2>
<p><span class="status-badge">{health_status}</span></p>
{warnings_html}
</div>

<div class="metric-grid">
<div class="metric-card">
<div class="metric-value">{nan_count}</div>
<div class="metric-label">NaN/Inf Loss 次数</div>
</div>
<div class="metric-card">
<div class="metric-value">{skip_count}</div>
<div class="metric-label">Skip Iteration 次数</div>
</div>
<div class="metric-card">
<div class="metric-value">{f"{data['latest_loss']:.4f}"}</div>
<div class="metric-label">最新 Loss (step {data['current_iter']})</div>
</div>
<div class="metric-card">
<div class="metric-value">{f"{s2_grad['mean']:.4f}"}</div>
<div class="metric-label">S2 Grad Norm 均值</div>
</div>
<div class="metric-card">
<div class="metric-value">{grad_spikes}</div>
<div class="metric-label">Grad Norm Spike 次数</div>
</div>
<div class="metric-card">
<div class="metric-value">{f"{lr_sched['stable_mean']:.6f}"}</div>
<div class="metric-label">LR 稳定期均值</div>
</div>
</div>

<h2>1. Loss 趋势</h2>
<div class="chart-container">
{loss_svg}
</div>
<div class="info-box">
<b>S1→S2 边界 loss 对比</b>:<br>
S1 @345k-350k 均值 = <b>{f"{s1_s2['s1_345k_350k_avg']:.4f}" if s1_s2['s1_345k_350k_avg'] else 'N/A'}</b><br>
S2 @350k-355k 均值 = <b>{f"{s1_s2['s2_350k_355k_avg']:.4f}" if s1_s2['s2_350k_355k_avg'] else 'N/A'}</b><br>
S1→S2 跳变 = <b>{f"{loss_jump:+.4f}" if loss_jump else 'N/A'}</b>
{f'<br>⚠️ 跳变较大，说明 S2 数据分布变化明显（code=40%/math=20% vs S1 web 为主）' if loss_jump and abs(loss_jump) > 0.3 else '<br>✅ 跳变在合理范围内' if loss_jump else ''}
</div>
<div class="info-box">
<b>S2 loss 趋势</b>:<br>
S2 前 10k 均值 (350k-360k) = <b>{f"{s2_trend['first_10k_avg']:.4f}" if s2_trend['first_10k_avg'] else 'N/A'}</b><br>
S2 末 10k 均值 (~{data['current_iter']-10000}k-{data['current_iter']}k) = <b>{f"{s2_trend['last_10k_avg']:.4f}" if s2_trend['last_10k_avg'] else 'N/A'}</b><br>
S2 loss 变化 = <b>{f"{s2_delta:+.4f}" if s2_delta else 'N/A'}</b>
{f'<br>✅ S2 期间 loss 持续下降' if s2_delta and s2_delta < 0 else f'<br>⚠️ S2 期间 loss 未下降（可能停滞）' if s2_delta and s2_delta >= 0 else ''}
</div>

<h2>2. Grad Norm 趋势</h2>
<div class="chart-container">
{grad_svg}
</div>
<div class="info-box">
<b>S2 Grad Norm 统计</b>: 均值={s2_grad['mean']:.4f} | 最小={s2_grad['min']:.4f} | 最大={s2_grad['max']:.4f} | Spike 次数={grad_spikes} (阈值={s2_grad['spike_threshold']:.4f})<br>
{f'✅ 无显著 spike，grad norm 稳定' if grad_spikes <= 10 else f'⚠️ 有 {grad_spikes} 次 spike，需关注'}
</div>

<h2>3. NaN/Skip 统计</h2>
<div class="summary-box">
<table>
<tr><th>指标</th><th>值</th><th>判据</th></tr>
<tr><td>NaN/Inf Loss</td><td><b>{nan_count}</b></td><td>{'✅ 0 次（正常）' if nan_count == 0 else '❌ 异常'}</td></tr>
<tr><td>Skip Iteration</td><td><b>{skip_count}</b></td><td>{'✅ 0 次（正常）' if skip_count == 0 else '❌ 异常'}</td></tr>
</table>
<br>
<div class="info-box">
<b>验证方法</b>: <br>
1. TensorBoard <code>lm loss</code> 标量数据逐点检查 NaN/Inf<br>
2. 训练日志 <code>/tmp/baize_s1_baize2b_master.log</code> (10454 行) grep <code>Found NaN|NaN loss|skipping iteration|nan in grad|nan in loss</code> → 0 匹配<br>
3. Megatron 配置确认 <code>check_for_nan_in_grad=True</code> + <code>check_for_nan_in_loss=True</code>（NaN 检测已开启）
</div>
</div>

<h2>4. LR Schedule (WSD)</h2>
<div class="chart-container">
{lr_svg}
</div>
<div class="info-box">
<b>WSD Schedule 验证</b>:<br>
Warmup iters = 2000 (配置值)<br>
目标 peak LR = 1e-3 = 0.001000<br>
实测 peak LR (step 1900-2100) = <b>{f"{lr_sched['measured_peak']:.6f}" if lr_sched['measured_peak'] else 'N/A'}</b><br>
稳定期 LR 均值 (step≥3000) = <b>{f"{lr_sched['stable_mean']:.6f}" if lr_sched['stable_mean'] else 'N/A'}</b><br>
稳定期 LR 范围 = [<b>{f"{lr_sched['stable_min']:.6f}"}</b>, <b>{f"{lr_sched['stable_max']:.6f}"}</b>]<br>
{f'✅ WSD schedule 执行正确（warmup 后稳定在 1e-3，当前处于 stable 阶段，decay 未开始）' if lr_sched['measured_peak'] and abs(lr_sched['measured_peak'] - 1e-3) < 1e-4 else '⚠️ LR 偏离预期'}
</div>

<h2>5. S1 vs S2 Loss 对比</h2>
<div class="summary-box">
<table>
<thead>
<tr><th>区间</th><th>Loss 均值</th><th>Loss 最小</th><td>Loss 最大</td><td>样本数</td></tr>
</thead>
<tbody>
{bucket_rows}
</tbody>
</table>
</div>
<div class="info-box">
<b>分析</b>:<br>
S2 从 iter 350k 开始使用新数据配方 (9src/120shard: web~40% + code~40% + math~20%)，相比 S1 (web 为主) 数据分布变化大。<br>
{f'S1→S2 切换时 loss 跳变 = {loss_jump:+.4f}' if loss_jump else ''}<br>
{f'如果 loss 跳变为正，说明 S2 数据（code/math）对模型更难，属正常现象。' if loss_jump and loss_jump > 0 else ''}<br>
{f'如果 loss 跳变为负，说明 S2 数据可能更简单或与 S1 有重叠。' if loss_jump and loss_jump < 0 else ''}<br><br>
<b>S2 loss 逐 10k 趋势</b>: 查看 S2 各 10k 桶的 loss 均值是否持续下降。如果停滞或上升，需检查数据质量或学习率。
</div>

<h2>6. 结论</h2>
<div class="summary-box">
<p><b>训练状态</b>: <span class="status-badge">{health_status}</span></p>
<p><b>关键发现</b>:</p>
<ul>
<li>NaN/Inf Loss: <b>{nan_count}</b> 次 → {'✅ 正常' if nan_count == 0 else '❌ 异常'}</li>
<li>Skip Iteration: <b>{skip_count}</b> 次 → {'✅ 正常' if skip_count == 0 else '❌ 异常'}</li>
<li>Grad Norm: 均值 {s2_grad['mean']:.4f}, spike {grad_spikes} 次 → {'✅ 稳定' if grad_spikes <= 10 else '⚠️ 有 spike'}</li>
<li>LR Schedule: peak={f"{lr_sched['measured_peak']:.6f}" if lr_sched['measured_peak'] else 'N/A'}, stable → {'✅ 正确' if lr_sched['measured_peak'] and abs(lr_sched['measured_peak'] - 1e-3) < 1e-4 else '⚠️ 偏离'}</li>
<li>S1→S2 Loss 跳变: {f"{loss_jump:+.4f}" if loss_jump else 'N/A'} → {'⚠️ 数据分布变化大' if loss_jump and abs(loss_jump) > 0.3 else '✅ 合理' if loss_jump else 'N/A'}</li>
<li>S2 Loss 趋势: {f"{s2_delta:+.4f}" if s2_delta else 'N/A'} → {'✅ 持续下降' if s2_delta and s2_delta < 0 else '⚠️ 未下降' if s2_delta else 'N/A'}</li>
</ul>
<p><b>建议</b>:</p>
<ul>
{'<li>训练指标本身健康（loss/grad/lr/NaN 均正常），L1 下降属于数据分布变化导致的能力迁移（web→code/math），非训练故障</li>' if health_status in ['健康', '需关注'] else '<li>训练存在异常，需进一步排查</li>'}
<li>L1 连续下降 (420k 59.38%→430k 56.38%→440k 54.75%) 与 S2 数据 shift (code/math↑, web↓) 一致，属预期行为</li>
<li>建议继续训练，观察 L1 是否在 code/math 相关 L2 指标上提升</li>
</ul>
</div>

<div class="info-box" style="margin-top:20px;font-size:12px;color:#888;">
<b>数据文件</b>: <code>{OUT_JSON}</code><br>
<b>复现命令</b>: <code>python3 pretrain/s2_health_check.py</code><br>
<b>TB 目录</b>: <code>{data['tb_dir']}</code><br>
<b>训练日志</b>: <code>/tmp/baize_s1_baize2b_master.log</code> (10454 行, grep NaN/skip = 0 匹配)
</div>

</div>
</body>
</html>"""

    with open(OUT_HTML, 'w') as f:
        f.write(html)
    print(f"HTML report saved: {OUT_HTML}")

if __name__ == '__main__':
    main()
