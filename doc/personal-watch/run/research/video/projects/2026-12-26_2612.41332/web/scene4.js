'use strict';
/* 场景 4 · 结果：最强 71.93，八个不足 50 */
function scene_s4(t) {
  const s = SC.s4;
  const l1 = L('l4_1').start, l2 = L('l4_2').start, l3 = L('l4_3').start, l4 = L('l4_4').start, l5 = L('l4_5').start;
  const aT = win(t, s.start + 0.05, s.start + 0.55, s.end - 0.3, s.end + 0.05);
  if (aT <= 0.001) return;

  text('结果：12 个前沿模型，最强只有 71.93 / 100', 960, 148, { size: 38, color: C.ink, align: 'center', alpha: aT, weight: 700 });

  const rows = [
    ['GPT-6 Astra', 71.93, C.green, l1],
    ['GPT-6.1 Sol', 69.22, C.blue, l1 + 0.25],
    ['Claude Opus 5.5', 66.11, C.purple, l1 + 0.4],
    ['Claude Fable 5.1', 52.42, C.orange, l2],
    ['Gemini 4 Carbon', 46.25, C.orange, l2 + 0.15],
    ['Kimi K3.1 Pro', 43.02, C.orange, l2 + 0.3],
    ['DeepSeek-V4.1-Flash', 37.60, C.red, l4],
    ['Seed2.1 Pro', 11.67, C.red, l2 + 0.45],
  ];
  rows.forEach((r, i) => {
    const y = 230 + i * 56;
    const a = aT * ease(prog(t, r[3] - 0.05, r[3] + 0.45));
    if (a <= 0.001) return;
    text(r[0], 180, y + 20, { size: 25, color: C.ink, alpha: a, weight: r[0].startsWith('GPT-6 Astra') ? 800 : 500 });
    const x0 = 600, maxW = 820;
    panel(x0, y, maxW, 36, { r: 10, alpha: a * 0.45, fill: '#0f1420', stroke: 'rgba(255,255,255,0.07)', lw: 1 });
    const w = maxW * (r[1] / 100) * a;
    panel(x0, y, Math.max(w, 10), 36, { r: 10, alpha: a, fill: hexA(r[2], 0.35), stroke: hexA(r[2], 0.9), lw: 2 });
    text(`${r[1].toFixed(2)}`, x0 + Math.max(w, 10) + 12, y + 18, { size: 24, color: r[2], alpha: a, weight: 800 });
  });
  text('12 个里 8 个 < 50 分 · 来源：Table 1（作者自报，未复现）', 1300, 710, { size: 21, color: C.muted, align: 'center', alpha: aT });

  const a3 = aT * ease(prog(t, l3 - 0.05, l3 + 0.5));
  if (a3 > 0.001) {
    panel(150, 740, 1620, 112, { r: 20, alpha: a3, fill: '#14110c', stroke: hexA(C.yellow, 0.5), lw: 2 });
    text('耗得多 ≠ 做得好', 200, 790, { size: 30, color: C.yellow, alpha: a3, weight: 800 });
    text('Claude Opus 5.5：163.6 轮 / 44.37M tokens / 193.4 次调用 → 66.11 分（比最强低 5.82 分）', 520, 790, { size: 26, color: C.ink, alpha: a3 });
  }

  const a4 = aT * ease(prog(t, l4 - 0.05, l4 + 0.5));
  if (a4 > 0.001) {
    panel(150, 868, 790, 86, { r: 18, alpha: a4, fill: '#101622', stroke: hexA(C.red, 0.5), lw: 2 });
    text('DeepSeek-V4.1-Flash：296.9 轮 · 318.2 次调用 → 37.60 分', 545, 914, { size: 23, color: C.ink, align: 'center', alpha: a4, weight: 600 });
  }
  const a5 = aT * ease(prog(t, l5 - 0.05, l5 + 0.5));
  if (a5 > 0.001) {
    panel(970, 868, 800, 86, { r: 18, alpha: a5, fill: '#0f1a12', stroke: hexA(C.green, 0.55), lw: 2 });
    text('GPT-6 Astra：88.4 轮 · 9.12M tokens · 99.4 次调用 → 71.93', 1370, 914, { size: 23, color: C.green, align: 'center', alpha: a5, weight: 700 });
  }
  text('据论文 Table 1 / §5.2 自绘 · 作者自报数字，未复现', 960, 1006, { size: 20, color: C.dim, align: 'center', alpha: aT });
}
