'use strict';
/* 场景 3 · 省了多少：更新/时间/准确率；LexDP 结果 */

function scene_s3(t) {
  const s = SC.s3;
  const l1 = L('l3_1').start, l2 = L('l3_2').start, l3 = L('l3_3').start, l4 = L('l3_4').start, l5 = L('l3_5').start, l6 = L('l3_6').start;
  const aA = win(t, s.start + 0.05, s.start + 0.55, l5 - 0.25, l5 + 0.05);
  if (aA > 0.001) drawBpe(t, aA, l1, l2, l3, l4);
  const aB = ease(prog(t, l5 - 0.15, l5 + 0.35));
  if (aB > 0.001) drawLex(t, aB, l5, l6);
}

function barRow(x, y, wMax, frac, color, label, right, o, a) {
  const { h = 58 } = o || {};
  panel(x, y, wMax, h, { r: 14, alpha: a, fill: 'rgba(255,255,255,0.045)', stroke: 'rgba(255,255,255,0.08)', lw: 1 });
  panel(x, y, Math.max(20, wMax * frac), h, { r: 14, alpha: a, fill: hexA(color, 0.28), stroke: hexA(color, 0.75), lw: 2 });
  text(label, x + 24, y + h / 2, { size: 26, color: C.ink, alpha: a, weight: 700 });
  text(right, x + wMax - 22, y + h / 2, { size: 24, color: C.ink, alpha: a, align: 'right', weight: 600 });
}

function drawBpe(t, a, l1, l2, l3, l4) {
  text('中文 BPE vs 英文 BPE（752M，同一对语文档）', 960, 142, { size: 34, weight: 700, align: 'center', alpha: a });

  /* 步数 / 时间条 */
  const x0 = 210, wMax = 1240;
  const a1 = a * ease(prog(t, l1 + 0.2, l1 + 0.7));
  barRow(x0, 250, wMax, 1.0, C.blue, '', '10,149 步 · 29.17 h', { h: 62 }, a1);
  text('EN-BPE', x0 + 26, 281, { size: 26, color: C.ink, alpha: a1, weight: 700 });

  const a2 = a * ease(prog(t, l1 + 1.4, l1 + 2.0));
  barRow(x0, 350, wMax, 7822 / 10149, C.green, '', '7,822 步 · 22.47 h', { h: 62 }, a2);
  text('ZH-BPE', x0 + 26, 381, { size: 26, color: C.ink, alpha: a2, weight: 700 });

  const a3 = a * ease(prog(t, l2 + 0.3, l2 + 0.9));
  chip('步数  −22.9%', 1480, 250, C.green, { size: 30, alpha: a3 });
  chip('时间  −23.0%', 1480, 350, C.green, { size: 30, alpha: a3 });

  const a4 = a * ease(prog(t, l3 + 0.2, l3 + 0.8));
  text('29.2 h', 560, 474, { size: 34, color: C.muted, alpha: a4 });
  arrow(720, 472, 880, 472, { color: C.yellow, lw: 4, head: 16, alpha: a4 });
  text('22.5 h', 900, 474, { size: 40, color: C.green, weight: 800, alpha: a4 });
  text('每步耗时几乎一样（≈10.2 s）→ 省下的是步数', 960, 528, { size: 24, color: C.muted, align: 'center', alpha: a4 });

  /* 准确率 */
  const a5 = a * ease(prog(t, l4 + 0.2, l4 + 0.8));
  if (a5 <= 0.001) return;
  panel(210, 606, 1500, 290, { r: 22, alpha: a5, fill: '#0f1420', stroke: hexA(C.green, 0.3) });
  text('8 项任务 · 20,623 道配对选择题 · 零样本微平均', 250, 656, { size: 26, color: C.muted, alpha: a5 });
  // 37.69 vs 38.89 horizontal mini-bars
  const bx = 250, bw = 620;
  const r1 = 37.69 / 40.0, r2 = 38.89 / 40.0;
  text('EN-BPE', bx, 720, { size: 24, color: C.blue, alpha: a5, weight: 700 });
  panel(bx + 130, 700, bw, 40, { r: 10, alpha: a5, fill: 'rgba(255,255,255,0.04)', stroke: 'rgba(255,255,255,0.08)', lw: 1 });
  panel(bx + 130, 700, bw * r1, 40, { r: 10, alpha: a5, fill: hexA(C.blue, 0.25), stroke: hexA(C.blue, 0.7), lw: 2 });
  text('37.69%', bx + 130 + bw * r1 + 14, 720, { size: 28, color: C.ink, alpha: a5, weight: 700 });

  text('ZH-BPE', bx, 792, { size: 24, color: C.green, alpha: a5, weight: 700 });
  panel(bx + 130, 772, bw, 40, { r: 10, alpha: a5, fill: 'rgba(255,255,255,0.04)', stroke: 'rgba(255,255,255,0.08)', lw: 1 });
  panel(bx + 130, 772, bw * r2, 40, { r: 10, alpha: a5, fill: hexA(C.green, 0.25), stroke: hexA(C.green, 0.7), lw: 2 });
  text('38.89%', bx + 130 + bw * r2 + 14, 792, { size: 28, color: C.ink, alpha: a5, weight: 700 });

  const aPlus = a5 * ease(prog(t, l4 + 1.4, l4 + 2.0));
  panel(1130, 690, 520, 156, { r: 18, alpha: aPlus, fill: '#0f1a12', stroke: hexA(C.green, 0.5), lw: 3 });
  text('+1.20', 1190, 752, { size: 62, color: C.green, weight: 800, alpha: aPlus });
  text('个百分点', 1380, 760, { size: 28, color: C.green, alpha: aPlus, weight: 600 });
  text('准确率没掉，反而更高', 1190, 812, { size: 24, color: C.muted, alpha: aPlus });
}

function drawLex(t, aB, l5, l6) {
  text('再换 ZH-LexDP：词典 + 动态规划分词', 960, 142, { size: 36, weight: 700, align: 'center', alpha: aB });
  text('同样 72k 词表、同样 752M 参数、同样语料与硬件', 960, 194, { size: 24, color: C.muted, align: 'center', alpha: aB });

  /* 三模型准确率条形图（横轴 36–40） */
  const models = [
    { n: 'EN-BPE', v: 37.69, c: C.blue, h: 20.48 },
    { n: 'ZH-BPE', v: 38.89, c: C.green, h: 22.47 },
    { n: 'ZH-LexDP', v: 39.27, c: C.yellow, h: 22.72 },
  ];
  const xL = 760, xR = 1740, vMin = 36.5, vMax = 40.0;
  const X = (v) => xL + (v - vMin) / (vMax - vMin) * (xR - xL);
  // grid lines
  [37, 38, 39, 40].forEach((g) => {
    seg(X(g), 250, X(g), 610, { color: 'rgba(255,255,255,0.10)', lw: 1.5, alpha: aB, dash: [5, 7] });
    text(g + '%', X(g), 634, { size: 20, color: C.dim, align: 'center', alpha: aB });
  });

  models.forEach((m, i) => {
    const ia = aB * ease(prog(t, l5 + 0.2 + i * 0.45, l5 + 0.7 + i * 0.45));
    if (ia <= 0.001) return;
    const y = 290 + i * 108;
    text(m.n, 250, y, { size: 30, color: m.c, alpha: ia, weight: 700 });
    panel(X(36.5), y - 22, X(m.v) - X(36.5), 44, { r: 10, alpha: ia, fill: hexA(m.c, 0.24), stroke: hexA(m.c, 0.75), lw: 2 });
    text(m.v.toFixed(2) + '%', X(m.v) + 16, y, { size: 30, color: C.ink, alpha: ia, weight: 700 });
  });

  const aC = aB * ease(prog(t, l5 + 1.7, l5 + 2.3));
  panel(250, 690, 640, 180, { r: 20, alpha: aC, fill: '#0f1a12', stroke: hexA(C.green, 0.5), lw: 3 });
  text('−22.1%', 300, 754, { size: 58, color: C.green, weight: 800, alpha: aC });
  text('训练时间', 570, 760, { size: 28, color: C.ink, alpha: aC, weight: 600 });
  text('22.72 h vs EN-BPE 29.17 h', 300, 826, { size: 24, color: C.muted, alpha: aC });

  const aD = aB * ease(prog(t, l6 - 0.4, l6 + 0.2));
  panel(950, 690, 760, 180, { r: 20, alpha: aD, fill: '#0f1a12', stroke: hexA(C.yellow, 0.5), lw: 3 });
  text('+1.58', 1000, 754, { size: 58, color: C.yellow, weight: 800, alpha: aD });
  text('个百分点', 1218, 762, { size: 28, color: C.yellow, alpha: aD, weight: 600 });
  text('八项任务微平均：39.27 vs 37.69', 1000, 826, { size: 24, color: C.muted, alpha: aD });

  const aE = aB * ease(prog(t, l6 + 1.4, l6 + 2.0));
  text('20,623 道题 · 每道题中英版本配对计分', 960, 888, { size: 24, color: C.muted, align: 'center', alpha: aE });
}
