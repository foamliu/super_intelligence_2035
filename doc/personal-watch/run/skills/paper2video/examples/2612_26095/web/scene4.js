'use strict';
/* 场景 4 · DTR：先写一张表（68.91 → 91.07） */

function scene_s4(t) {
  const s = SC.s4;
  const l1 = L('l4_1');   // 69.36–75.12
  const l2 = L('l4_2');   // 75.50–83.09
  const l3 = L('l4_3');   // 83.47–90.52

  const aT = win(t, s.start + 0.05, s.start + 0.6, l3.start - 0.28, l3.start + 0.22);
  if (aT > 0.001) drawDTRTable(t, aT, l1, l2);

  const aP = ease(prog(t, l3.start - 0.2, l3.start + 0.45));
  if (aP > 0.001) drawDTRPipeline(t, aP, l3);
}

/* ---------- Phase A/B：事件表 ---------- */
function drawDTRTable(t, aT, l1, l2) {
  const aTitle = aT * ease(prog(t, l1.start + 3.3, l1.start + 4.0));
  text('回答之前：先写一张表', 960, 168, { size: 44, weight: 600, align: 'center', alpha: aTitle });

  const rows = [
    ['起跑', '0:01', '0:01'],
    ['冲线', '0:04', '0:03'],
    ['冲线（重播）', '0:09', '0:03'],
    ['庆祝', '0:11', '0:06'],
  ];
  const rowAlpha = rows.map((_, i) => ease(prog(t, l2.start + 0.45 + i * 1.5, l2.start + 0.85 + i * 1.5)));
  const headA = ease(prog(t, l1.start + 3.5, l1.start + 4.1));

  const g = eventTable(460, 250, 1000, {
    alpha: aT, headA, rows, rowAlpha, headSize: 26,
  });

  // 高亮：世界时间列（两行同值 0:03）
  const aG = ease(prog(t, l2.start + 5.5, l2.start + 6.1));   // ~81.0
  if (aG > 0.001) {
    ctx.save();
    ctx.globalAlpha = aT * aG;
    ctx.shadowColor = C.green; ctx.shadowBlur = 18;
    rr(g.c2 + 6, 250 + 62 + 66 + 4, 1000 - (g.c2 - 460) - 12, 66 * 2 - 8, 12);
    ctx.strokeStyle = hexA(C.green, 0.9); ctx.lineWidth = 3; ctx.stroke();
    ctx.restore();
    text('世界时间：只有 1 条', 1486, 414, { size: 26, color: C.green, weight: 600, alpha: aT * aG });
    text('→ 同一次冲线', 1486, 452, { size: 22, color: C.muted, alpha: aT * aG });
  }

  // 高亮：屏幕时间列（两行不同值）
  const aB = ease(prog(t, l2.start + 6.6, l2.start + 7.2));   // ~82.1
  if (aB > 0.001) {
    ctx.save();
    ctx.globalAlpha = aT * aB;
    ctx.shadowColor = C.blue; ctx.shadowBlur = 18;
    rr(g.c1 + 6, 250 + 62 + 66 + 4, g.c2 - g.c1 - 12, 66 * 2 - 8, 12);
    ctx.strokeStyle = hexA(C.blue, 0.9); ctx.lineWidth = 3; ctx.stroke();
    ctx.restore();
    text('屏幕时间：出现两次', 1486, 530, { size: 26, color: C.blue, weight: 600, alpha: aT * aB });
    text('→ 0:04 和 0:09', 1486, 568, { size: 22, color: C.muted, alpha: aT * aB });
  }

  // 底部一句话
  const aCap = ease(prog(t, l2.start + 6.9, l2.start + 7.5));   // ~82.4
  mathLine([
    { s: '同一件事：', color: C.ink },
    { s: '屏幕时间 2 条', color: C.blue, weight: 600 },
    { s: ' → ', color: C.ink },
    { s: '世界时间 1 条', color: C.green, weight: 600 },
  ], 960, 668, { size: 30, alpha: aT * aCap });
}

/* ---------- Phase C：训练 / 监督 / 命名 ---------- */
function drawDTRPipeline(t, aP, l3) {
  const ba = ease(prog(t, l3.start + 0.05, l3.start + 0.6));
  const bb = ease(prog(t, l3.start + 0.3, l3.start + 0.85));
  const bc = ease(prog(t, l3.start + 0.55, l3.start + 1.1));

  /* 盒 1：TwoclockMix */
  panel(150, 300, 430, 280, { r: 22, alpha: aP * ba, fill: '#0f141f' });
  text('TwoclockMix', 182, 342, { size: 30, weight: 700, alpha: aP * ba });
  ctx.save();
  ctx.globalAlpha = aP * ba;
  rr(182, 376, 160, 84, 12);
  ctx.fillStyle = '#162032'; ctx.fill();
  ctx.strokeStyle = hexA(C.blue, 0.6); ctx.lineWidth = 2.5; ctx.stroke();
  ctx.fillStyle = 'rgba(255,255,255,0.5)';
  for (let i = 0; i < 5; i++) {
    ctx.beginPath(); ctx.roundRect(192 + i * 30, 384, 12, 10, 3); ctx.fill();
    ctx.beginPath(); ctx.roundRect(192 + i * 30, 442, 12, 10, 3); ctx.fill();
  }
  ctx.fillStyle = hexA(C.blue, 0.85);
  ctx.beginPath(); ctx.moveTo(242, 404); ctx.lineTo(242, 432); ctx.lineTo(270, 418); ctx.closePath(); ctx.fill();
  ctx.restore();
  axis(372, 548, 392, C.blue, { alpha: aP * ba, lw: 2.5, ticks: 0 });
  axis(372, 548, 448, C.green, { alpha: aP * ba, lw: 2.5, ticks: 0 });
  ribbon(384, 440, 392, 384, 440, 448, C.blue, { alpha: aP * ba });
  ribbon(470, 536, 392, 470, 536, 448, C.blue, { alpha: aP * ba });
  text('片段 + 时钟映射', 182, 512, { size: 24, color: C.muted, alpha: aP * ba });

  /* 盒 2：事件表 */
  panel(680, 300, 430, 280, { r: 22, alpha: aP * bb, fill: '#0f141f', stroke: hexA(C.yellow, 0.35) });
  text('事件表', 712, 342, { size: 30, weight: 700, alpha: aP * bb });
  const mrows = [['起跑', '0:01', '0:01'], ['冲线', '0:04', '0:03'], ['冲线（重播）', '0:09', '0:03']];
  mrows.forEach((r, i) => {
    const yy = 412 + i * 34;
    text(r[0], 712, yy, { size: 20, color: C.ink, alpha: aP * bb });
    text(r[1], 836, yy, { size: 20, color: C.blue, alpha: aP * bb, weight: 600 });
    text(r[2], 956, yy, { size: 20, color: C.green, alpha: aP * bb, weight: 600 });
  });
  seg(712, 372, 1078, 372, { color: 'rgba(255,255,255,0.18)', lw: 2, alpha: aP * bb });
  text('每一步 × 两个时钟', 712, 512, { size: 24, color: C.muted, alpha: aP * bb });

  /* 盒 3：答案 */
  panel(1210, 300, 470, 280, { r: 22, alpha: aP * bc, fill: '#0f141f' });
  text('答案', 1242, 342, { size: 30, weight: 700, alpha: aP * bc });
  check(1278, 424, 34, C.green, { alpha: aP * bc, lw: 6 });
  text('冲线 1 次', 1322, 422, { size: 42, color: C.green, weight: 700, alpha: aP * bc });
  text('先对齐时间，再作答', 1242, 512, { size: 24, color: C.muted, alpha: aP * bc });

  /* 箭头 */
  const aAr = ease(prog(t, l3.start + 1.2, l3.start + 1.7));
  arrow(582, 440, 678, 440, { color: C.muted, lw: 4, head: 16, alpha: aP * aAr });
  arrow(1112, 440, 1208, 440, { color: C.muted, lw: 4, head: 16, alpha: aP * aAr });

  /* 监督弧线 */
  const aSup = ease(prog(t, l3.start + 2.4, l3.start + 3.2));
  if (aSup > 0.001) {
    ctx.save();
    ctx.globalAlpha = aP * aSup;
    ctx.strokeStyle = C.yellow;
    ctx.lineWidth = 4;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(365, 300);
    ctx.bezierCurveTo(365, 214, 895, 214, 895, 282);
    ctx.stroke();
    ctx.fillStyle = C.yellow;
    ctx.beginPath();
    ctx.moveTo(895, 300);
    ctx.lineTo(875, 268);
    ctx.lineTo(915, 268);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
    text('监督这张表（loss）', 630, 200, { size: 28, color: C.yellow, align: 'center', weight: 600, alpha: aP * aSup });
  }

  /* 命名 */
  const aNm = ease(prog(t, l3.start + 4.6, l3.start + 5.3));
  text('Dual-Time Representation', 960, 668, {
    size: 58, color: C.ink, align: 'center', weight: 700, alpha: aP * aNm, font: FMATH, italic: true,
  });
  text('双时钟表示 · DTR', 960, 732, { size: 32, color: C.green, align: 'center', weight: 600, alpha: aP * aNm });
}
