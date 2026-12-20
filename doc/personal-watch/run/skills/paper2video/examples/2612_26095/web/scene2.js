'use strict';
/* 场景 2 · 时钟是怎么错开的：同步 → 重播 / 慢放 / 冷开场 → 两个答案（12.24 → 36.74） */

function scene_s2(t) {
  const s = SC.s2;
  const l1 = L('l2_1');   // 12.69 «平时，这两个时间是一致的。»
  const l2 = L('l2_2');   // 16.14 «可一旦出现重播、慢放，或者冷开场，它们就会被拉开。»
  const l3 = L('l2_3');   // 22.04 «重播…慢放…冷开场…»
  const l4 = L('l2_4');   // 31.56 «那这件事，到底发生了几次？谁先谁后？»

  // Phase A：正常播放（同步）
  const aA = win(t, s.start + 0.05, s.start + 0.6, l2.start - 0.25, l2.start + 0.25);
  if (aA > 0.001) drawSyncDiagram(t, aA, l1, l2);

  // Phase B/C：三个面板
  const aB = win(t, l2.start - 0.2, l2.start + 0.4, l4.start - 0.45, l4.start + 0.1);
  if (aB > 0.001) drawThreePanels(t, aB, l2, l3);

  // Phase D：两个答案
  const aD = ease(prog(t, l4.start - 0.25, l4.start + 0.45));
  if (aD > 0.001) drawTwoAnswers(t, aD, l4);
}

/* ---------- Phase A：同步（两个时钟一致） ---------- */
function drawSyncDiagram(t, a, l1, l2) {
  const x0 = 320, x1 = 1600, yT = 326, yB = 650;

  axis(x0, x1, yT, C.blue, { alpha: a, lw: 4, ticks: 12, tickH: 9 });
  axis(x0, x1, yB, C.green, { alpha: a, lw: 4, ticks: 12, tickH: 9 });

  const w1 = tLabel(x0, yT - 54, 'screen', C.blue, { size: 34, alpha: a });
  text('屏幕时间', x0 + w1 + 10, yT - 54, { size: 30, color: C.blue, alpha: a, weight: 600 });
  const w2 = tLabel(x0, yB + 56, 'world', C.green, { size: 34, alpha: a });
  text('世界时间', x0 + w2 + 10, yB + 56, { size: 30, color: C.green, alpha: a, weight: 600 });

  // 一一对应的细线（同步）
  const qs = [0.08, 0.2, 0.32, 0.44, 0.56, 0.68, 0.8, 0.92];
  qs.forEach((q, i) => {
    const x = lerp(x0, x1, q);
    const ai = a * ease(prog(t, l1.start + 0.1 + i * 0.07, l1.start + 0.6 + i * 0.07));
    seg(x, yT, x, yB, { color: hexA(C.blue, 0.35), lw: 2, alpha: ai * 0.8 });
  });

  // 同步移动的一对光点（同一个 x）
  const q = lerp(0.10, 0.62, prog(t, l1.start + 0.2, l2.start - 0.15));
  const xm = lerp(x0, x1, q);
  seg(xm, yT, xm, yB, { color: hexA('#ffffff', 0.55), lw: 3, alpha: a });
  dot(xm, yT, 10, C.blue, { alpha: a, glow: 22 });
  dot(xm, yB, 10, C.green, { alpha: a, glow: 22 });

  // 中间结论
  const aEq = ease(prog(t, l1.start + 1.0, l1.start + 1.8));
  mathLine([
    { s: '正常播放：', color: C.ink },
    { s: 't', math: true, color: C.green, size: 40 },
    { s: 'world', math: true, color: C.green, size: 24, dy: 12 },
    { s: ' = ', math: true, color: C.ink, size: 40 },
    { s: 't', math: true, color: C.blue, size: 40 },
    { s: 'screen', math: true, color: C.blue, size: 24, dy: 12 },
  ], 960, 488, { size: 36, alpha: aEq });
}

/* ---------- Phase B/C：三块面板 ---------- */
function drawThreePanels(t, aB, l2, l3) {
  const W0 = [l3.start, l3.start + 3.79, l3.start + 6.02];        // 22.04 / 25.83 / 28.06
  const W1 = [l3.start + 3.79, l3.start + 6.02, l3.end + 0.3];    // 25.83 / 28.06 / 31.48
  const panels = [
    { cx: 500, title: '重播', en: 'REPLAY', tTitle: l2.start + 0.55 },
    { cx: 960, title: '慢放', en: 'SLOW MOTION', tTitle: l2.start + 1.8 },
    { cx: 1420, title: '冷开场', en: 'COLD OPEN', tTitle: l2.start + 3.05 },
  ];

  panels.forEach((pn, i) => {
    const cx = pn.cx;
    const focus = win(t, W0[i] - 0.15, W0[i] + 0.25, W1[i] - 0.12, W1[i] + 0.35);
    const inDetail = t > W0[0] - 0.2;
    const dim = inDetail ? (0.30 + 0.70 * focus) : 1;
    const pnA = aB * dim;

    panel(cx - 232, 236, 464, 520, {
      r: 22, alpha: pnA, fill: '#0f141f',
      stroke: focus > 0.05 ? hexA(C.blue, 0.5) : C.panelEdge,
      lw: focus > 0.05 ? 3 : 2,
    });

    const tA = ease(prog(t, pn.tTitle, pn.tTitle + 0.5));
    text(pn.title, cx, 290, { size: 40, color: C.ink, align: 'center', weight: 700, alpha: pnA * tA });
    text(pn.en, cx, 328, { size: 17, color: C.dim, align: 'center', alpha: pnA * tA, ls: 3 });

    const x0 = cx - 184, x1 = cx + 184, yT = 404, yB = 600;
    const X = (q) => lerp(x0, x1, q);
    axis(x0, x1, yT, C.blue, { alpha: pnA, lw: 3, ticks: 0 });
    axis(x0, x1, yB, C.green, { alpha: pnA, lw: 3, ticks: 0 });
    tLabel(x0, yT - 22, 'screen', C.blue, { size: 18, alpha: pnA });
    tLabel(x0, yB + 24, 'world', C.green, { size: 18, alpha: pnA });

    const aR = ease(prog(t, W0[i] + 0.1, W0[i] + 0.95));
    const aR2 = ease(prog(t, W0[i] + 0.8, W0[i] + 1.65));

    if (i === 0) {
      /* 重播：屏幕两段 → 世界同一段 */
      ribbon(X(0.06), X(0.42), yT, X(0.16), X(0.62), yB, C.blue, { alpha: pnA * aR });
      ribbon(X(0.58), X(0.94), yT, X(0.16), X(0.62), yB, C.orange, { alpha: pnA * aR2 });
      text('①', X(0.42), yT - 20, { size: 22, color: C.blue, align: 'center', weight: 700, alpha: pnA * aR });
      text('②', X(0.94), yT - 20, { size: 22, color: C.orange, align: 'center', weight: 700, alpha: pnA * aR2 });
      dot(X(0.62), yB, 8, C.green, { alpha: pnA * aR2, glow: 14 });
      text('冲线 · 1 次', X(0.40), yB + 26, { size: 22, color: C.green, align: 'center', alpha: pnA * aR2, weight: 600 });

      text('同一件事 → 屏幕上两次', cx, 668, { size: 25, color: C.ink, align: 'center', alpha: pnA * aR2, weight: 600 });
      text('世界时间：只有 1 次', cx, 708, { size: 23, color: C.green, align: 'center', alpha: pnA * aR2 });
    } else if (i === 1) {
      /* 慢放：屏幕拉长，世界还是一瞬 */
      ribbon(X(0.08), X(0.92), yT, X(0.20), X(0.50), yB, C.blue, { alpha: pnA * aR });
      text('屏幕：被拉长', cx, (yT + yB) / 2 + 4, { size: 22, color: C.blue, align: 'center', alpha: pnA * aR, weight: 600 });
      text('一瞬间 → 被拉长', cx, 668, { size: 25, color: C.ink, align: 'center', alpha: pnA * aR, weight: 600 });
      text('世界时间：还是那一瞬', cx, 708, { size: 23, color: C.green, align: 'center', alpha: pnA * aR });
    } else {
      /* 冷开场：结局先出现 */
      ribbon(X(0.06), X(0.34), yT, X(0.62), X(0.92), yB, C.purple, { alpha: pnA * aR });
      ribbon(X(0.46), X(0.94), yT, X(0.08), X(0.52), yB, C.blue, { alpha: pnA * aR2 });
      text('结局', X(0.90), yB + 28, { size: 22, color: C.purple, align: 'center', alpha: pnA * aR, weight: 600 });
      text('开头', X(0.34), yB + 28, { size: 22, color: C.blue, align: 'center', alpha: pnA * aR2, weight: 600 });
      text('结局 → 先出现', cx, 668, { size: 25, color: C.ink, align: 'center', alpha: pnA * aR, weight: 600 });
      text('屏幕顺序 ≠ 世界顺序', cx, 708, { size: 23, color: C.purple, align: 'center', alpha: pnA * aR });
    }
  });
}

/* ---------- Phase D：两个答案 ---------- */
function drawTwoAnswers(t, aD, l4) {
  text('同一件事，到底发生了几次？', 960, 252, { size: 56, weight: 700, align: 'center', alpha: aD });

  const a1 = ease(prog(t, l4.start + 0.65, l4.start + 1.25));
  const a2 = ease(prog(t, l4.start + 1.75, l4.start + 2.35));

  panel(480, 380, 430, 220, { r: 24, alpha: aD * a1, fill: '#0f1826', stroke: hexA(C.blue, 0.5), lw: 3 });
  text('屏幕时间', 695, 434, { size: 30, color: C.blue, align: 'center', weight: 600, alpha: aD * a1 });
  text('2 次', 695, 522, { size: 86, color: C.blue, align: 'center', weight: 800, alpha: aD * a1 });

  panel(1010, 380, 430, 220, { r: 24, alpha: aD * a2, fill: '#0f1a12', stroke: hexA(C.green, 0.5), lw: 3 });
  text('世界时间', 1225, 434, { size: 30, color: C.green, align: 'center', weight: 600, alpha: aD * a2 });
  text('1 次', 1225, 522, { size: 86, color: C.green, align: 'center', weight: 800, alpha: aD * a2 });

  const aQ = ease(prog(t, l4.start + 1.3, l4.start + 1.8));
  text('?', 960, 492, { size: 84, color: C.yellow, align: 'center', weight: 700, alpha: aD * aQ });

  const aW = ease(prog(t, l4.start + 2.8, l4.start + 3.3));
  text('谁先谁后？', 960, 716, { size: 42, color: C.yellow, align: 'center', weight: 600, alpha: aD * aW });
}
