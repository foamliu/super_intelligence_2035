'use strict';
/* 场景 1 · 同文不同数：25 tokens vs 17 tokens；同预算读更多；引出成本问题 */

function scene_s1(t) {
  const s = SC.s1;
  const l1 = L('l1_1').start, l2 = L('l1_2').start, l3 = L('l1_3').start, l4 = L('l1_4').start;
  const aA = win(t, s.start + 0.05, s.start + 0.55, l3 - 0.25, l3 + 0.05);
  if (aA > 0.001) drawTokens(t, aA, l1, l2);
  const aB = win(t, l3 - 0.15, l3 + 0.30, l4 - 0.25, l4 + 0.05);
  if (aB > 0.001) drawBudget(t, aB, l3);
  const aC = ease(prog(t, l4 - 0.10, l4 + 0.45));
  if (aC > 0.001) drawQuestion(t, aC, l4);
}

function drawTokenGrid(x, y, n, color, a, t, startT, cols, cw, ch, gap) {
  for (let i = 0; i < n; i++) {
    const col = i % cols, row = Math.floor(i / cols);
    const ia = a * ease(prog(t, startT + i * 0.055, startT + i * 0.055 + 0.28));
    if (ia <= 0.001) continue;
    const px = x + col * (cw + gap), py = y + row * (ch + gap);
    ctx.save();
    ctx.globalAlpha *= ia;
    rr(px, py, cw, ch, 10);
    ctx.fillStyle = hexA(color, i === n - 1 ? 0.30 : 0.16);
    ctx.fill();
    ctx.strokeStyle = hexA(color, 0.55);
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.restore();
  }
}

function drawTokens(t, a, l1, l2) {
  text('同一段话 · 各自 72k BPE 词表', 960, 142, { size: 32, color: C.muted, align: 'center', alpha: a, weight: 600 });

  /* 左：English */
  const aE = a * ease(prog(t, l1 - 0.05, l1 + 0.55));
  panel(120, 175, 800, 510, { r: 24, alpha: aE, fill: '#0f1420', stroke: hexA(C.blue, 0.30) });
  text('English', 160, 224, { size: 26, color: C.blue, alpha: aE, weight: 700, ls: 1 });
  text('During the winter, some birds fly to', 160, 280, { size: 24, color: C.ink, alpha: aE });
  text('warmer places to find food. When spring', 160, 318, { size: 24, color: C.ink, alpha: aE });
  text('arrives, they return to their breeding grounds.', 160, 356, { size: 24, color: C.ink, alpha: aE });
  drawTokenGrid(160, 396, 25, C.blue, aE, t, l2 - 0.15, 5, 136, 42, 10);
  const kE = easeOut(prog(t, l2 - 0.10, l2 + 1.5));
  text(String(Math.round(25 * kE)) + ' tokens', 880, 224, { size: 30, color: C.blue, align: 'right', alpha: aE, weight: 800 });

  /* 右：中文 */
  const aZ = a * ease(prog(t, l1 + 0.10, l1 + 0.70));
  panel(1000, 175, 800, 510, { r: 24, alpha: aZ, fill: '#0f1420', stroke: hexA(C.green, 0.30) });
  text('中文', 1040, 224, { size: 26, color: C.green, alpha: aZ, weight: 700 });
  text('冬天，有些鸟飞往更暖和的地方觅食。', 1040, 280, { size: 26, color: C.ink, alpha: aZ });
  text('春天到来后，它们返回繁殖地。', 1040, 318, { size: 26, color: C.ink, alpha: aZ });
  drawTokenGrid(1040, 396, 17, C.green, aZ, t, l2 - 0.15, 5, 136, 42, 10);
  const kZ = easeOut(prog(t, l2 - 0.10, l2 + 1.5));
  text(String(Math.round(17 * kZ)) + ' tokens', 1760, 224, { size: 30, color: C.green, align: 'right', alpha: aZ, weight: 800 });

  const aN = a * ease(prog(t, l2 + 1.4, l2 + 2.0));
  chip('示意：论文 Figure 1 的同一段话', 750, 752, C.muted, { size: 24, alpha: aN });
}

function drawBudget(t, a, l3) {
  text('同样 100 token 的预算', 960, 170, { size: 40, weight: 700, align: 'center', alpha: a });
  text('固定预算下，谁能读完更多内容？', 960, 222, { size: 26, color: C.muted, align: 'center', alpha: a });

  const x0 = 210, yEF = 356, yCF = 520, w = 128, gap = 14;
  // English row: 4 complete chunks of 25
  text('English · 25/段', x0, 312, { size: 28, color: C.blue, weight: 700, alpha: a });
  for (let i = 0; i < 4; i++) {
    const ia = a * ease(prog(t, l3 + 0.15 + i * 0.18, l3 + 0.55 + i * 0.18));
    if (ia <= 0.001) continue;
    panel(x0 + i * (w + gap), yEF, w, 76, { r: 14, alpha: ia, fill: '#13203a', stroke: hexA(C.blue, 0.6), lw: 2 });
    text('段 ' + (i + 1), x0 + i * (w + gap) + w / 2, yEF + 38, { size: 24, color: C.blue, align: 'center', alpha: ia, weight: 600 });
  }
  const aE4 = a * ease(prog(t, l3 + 0.9, l3 + 1.4));
  text('= 100 tokens', x0 + 4 * (w + gap) + 8, yEF + 38, { size: 26, color: C.muted, alpha: aE4 });

  // Chinese row: 5 complete chunks + partial 0.88
  text('中文 · 17/段', x0, 476, { size: 28, color: C.green, weight: 700, alpha: a });
  const labels = ['段 1', '段 2', '段 3', '段 4', '段 5', '第 6 段…'];
  for (let i = 0; i < 6; i++) {
    const ia = a * ease(prog(t, l3 + 0.55 + i * 0.18, l3 + 0.95 + i * 0.18));
    if (ia <= 0.001) continue;
    const ww = i < 5 ? w : 120;
    panel(x0 + i * (w + gap), yCF, ww, 76, { r: 14, alpha: ia, fill: i < 5 ? '#12241a' : '#1b1a12', stroke: hexA(i < 5 ? C.green : C.yellow, 0.6), lw: 2 });
    text(labels[i], x0 + i * (w + gap) + ww / 2, yCF + 38, { size: i < 5 ? 24 : 20, color: i < 5 ? C.green : C.yellow, align: 'center', alpha: ia, weight: 600 });
  }
  const aC5 = a * ease(prog(t, l3 + 1.9, l3 + 2.4));
  text('= 100 tokens（还剩 15 token）', x0 + 5 * (w + gap) + 120 + 24, yCF + 38, { size: 24, color: C.muted, alpha: aC5 });

  const aNote = a * ease(prog(t, l3 + 2.6, l3 + 3.2));
  panel(360, 686, 1200, 96, { r: 20, alpha: aNote, fill: '#0f1a12', stroke: hexA(C.green, 0.45) });
  text('同预算，中文读完近 6 段；英文只能读完 4 段', 960, 734, { size: 32, color: C.green, align: 'center', alpha: aNote, weight: 700 });
}

function drawQuestion(t, aC, l4) {
  text('但省 token，不等于省训练成本？', 960, 210, { size: 46, weight: 700, align: 'center', alpha: aC });
  text('这篇论文把它放进严格配对实验里算清楚', 960, 276, { size: 30, color: C.muted, align: 'center', alpha: aC });

  const items = [
    ['步数', '更新少多少？', C.blue],
    ['训练时间', '小时少多少？', C.orange],
    ['下游准确率', '会不会掉？', C.green],
  ];
  items.forEach((it, i) => {
    const ia = aC * ease(prog(t, l4 + 0.3 + i * 0.35, l4 + 0.8 + i * 0.35));
    const x = 250 + i * 480;
    panel(x, 390, 430, 260, { r: 22, alpha: ia, fill: '#0f1420', stroke: hexA(it[2], 0.45), lw: 3 });
    dot(x + 52, 452, 10, it[2], { alpha: ia, glow: 14 });
    text(it[0], x + 82, 452, { size: 36, color: it[2], weight: 700, alpha: ia });
    text(it[1], x + 40, 540, { size: 30, color: C.ink, alpha: ia });
    text('0' + (i + 1), x + 380, 630, { size: 44, color: hexA(it[2], 0), align: 'right', alpha: 0 });
  });

  const aD = aC * ease(prog(t, l4 + 2.2, l4 + 2.8));
  arrow(960, 684, 960, 754, { color: C.yellow, lw: 5, head: 18, alpha: aD });
  chip('配对实验：同一批文档 + 同一硬件 + 同一预算', 520, 782, C.yellow, { size: 30, alpha: aD });
}
