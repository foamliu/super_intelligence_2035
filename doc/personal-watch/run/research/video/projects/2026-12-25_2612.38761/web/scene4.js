'use strict';
/* 场景 4 · 四项指标与消融 */
function scene_s4(t) {
  const s = SC.s4;
  const l1 = L('l4_1').start, l2 = L('l4_2').start, l3 = L('l4_3').start, l4 = L('l4_4').start, l5 = L('l4_5').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, s.end - 0.3, s.end + 0.05);
  if (aT <= 0.001) return;

  text('结果：同一 Qwen3-14B 骨干，响应式微调 vs 完整 AnaGlyph', 960, 152, { size: 36, color: C.ink, align: 'center', alpha: aT, weight: 700 });

  const rows = [
    ['拓扑等价 F1', 10.8, 62.9, C.blue, l1],
    ['意图检索 R@1', 12.4, 35.8, C.green, l2],
    ['NetlistQA 可靠正确率', 65.9, 83.7, C.purple, l2 + 0.35],
    ['网表生成 pass@1', 40.3, 57.8, C.orange, l3],
  ];
  rows.forEach((r, i) => {
    const y = 232 + i * 118;
    const a = aT * ease(prog(t, r[4] - 0.05, r[4] + 0.5));
    if (a <= 0.001) return;
    text(r[0], 180, y + 22, { size: 28, color: C.ink, alpha: a, weight: 700 });
    const x0 = 660, maxW = 900;
    panel(x0, y - 14, maxW, 34, { r: 12, alpha: a * 0.5, fill: '#0f1420', stroke: 'rgba(255,255,255,0.08)', lw: 1 });
    const w1 = maxW * (r[1] / 100) * a;
    panel(x0, y - 14, w1, 34, { r: 12, alpha: a, fill: hexA(C.dim, 0.6), stroke: hexA(C.dim, 0.8), lw: 1 });
    text(`${r[1]}`, x0 + w1 + 12, y + 4, { size: 24, color: C.muted, alpha: a, weight: 700 });
    const w2 = maxW * (r[2] / 100) * a;
    panel(x0, y + 26, w2, 34, { r: 12, alpha: a, fill: hexA(r[3], 0.35), stroke: hexA(r[3], 0.9), lw: 2 });
    text(`→ ${r[2]}`, x0 + w2 + 12, y + 44, { size: 26, color: r[3], alpha: a, weight: 800 });
  });
  text('灰色 = 仅响应式 SFT · 彩色 = AnaGlyph（单位 %，越高越好）', 1110, 700, { size: 21, color: C.muted, align: 'center', alpha: aT });

  const a4 = aT * ease(prog(t, l4 - 0.05, l4 + 0.55));
  if (a4 > 0.001) {
    panel(150, 730, 1620, 104, { r: 20, alpha: a4, fill: '#14110c', stroke: hexA(C.yellow, 0.5), lw: 2 });
    text('消融：去硬负样本 → 拓扑 F1 43.1   ·   去文本对齐 → 检索 R@1 8.6   ·   三者分工互补', 960, 782, { size: 27, color: C.yellow, align: 'center', alpha: a4, weight: 700 });
  }
  const a5 = aT * ease(prog(t, l5 - 0.05, l5 + 0.55));
  if (a5 > 0.001) {
    panel(150, 856, 780, 88, { r: 20, alpha: a5, fill: '#0f1a12', stroke: hexA(C.green, 0.5), lw: 2 });
    text('合法功能改动排序：21 / 24', 540, 900, { size: 28, color: C.green, align: 'center', alpha: a5, weight: 700 });
    panel(970, 856, 800, 88, { r: 20, alpha: a5, fill: '#0f1420', stroke: hexA(C.blue, 0.5), lw: 2 });
    text('独立手写问题：79.2 vs 64.6', 1370, 900, { size: 28, color: C.blue, align: 'center', alpha: a5, weight: 700 });
  }
  text('据论文 Table V–XI · 作者自报，未复现 · pass@5：SFT 85.0 → AnaGlyph 95.1', 960, 976, { size: 20, color: C.dim, align: 'center', alpha: aT });
}
