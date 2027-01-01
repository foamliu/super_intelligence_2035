'use strict';
/* 场景 5 · 结果 & 片尾（91.12 → 119.8） */

function scene_s5(t) {
  const s = SC.s5;
  const l1 = L('l5_1');   // 91.57–100.60
  const l2 = L('l5_2');   // 100.98–107.58
  const l3 = L('l5_3');   // 107.96–116.60

  const aA = win(t, s.start + 0.05, s.start + 0.55, l2.start - 0.3, l2.start + 0.2);
  if (aA > 0.001) drawDTRScore(t, aA, l1);

  const aB = win(t, l2.start - 0.2, l2.start + 0.35, l3.start - 0.3, l3.start + 0.15);
  if (aB > 0.001) drawGeneralQA(t, aB, l2);

  // C1：可检查的事件表（107.9 → 112.4）
  const aC = win(t, l3.start - 0.2, l3.start + 0.4, 112.1, 112.55);
  if (aC > 0.001) drawCheckTable(t, aC, l3);

  // C2：片尾卡（112.3 → 结束）
  const aE = ease(prog(t, 112.35, 113.05));
  if (aE > 0.001) drawEndCard(t, aE);
}

/* ---------- A：TwoclockBench 分数 50.7–57.2 → 90.9–92.7 ---------- */
function drawDTRScore(t, a, l1) {
  text('TwoclockBench · clock-sensitive 准确率', 960, 168, { size: 38, weight: 600, align: 'center', alpha: a });
  text('3 个模型 · 训练前 vs 训练后（DTR）', 960, 226, { size: 26, color: C.muted, align: 'center', alpha: a });

  const b1 = ease(prog(t, l1.start + 1.5, l1.start + 2.1));
  const b2 = ease(prog(t, l1.start + 4.2, l1.start + 4.8));

  panel(240, 300, 660, 180, { r: 24, alpha: a * b1, fill: '#101724', stroke: hexA(C.blue, 0.35) });
  text('之前', 276, 348, { size: 26, color: C.muted, alpha: a * b1, weight: 600 });
  text('50.7 – 57.2%', 570, 412, { size: 62, color: C.blue, weight: 800, align: 'center', alpha: a * b1 });

  panel(1050, 300, 660, 180, { r: 24, alpha: a * b2, fill: '#0f1a12', stroke: hexA(C.green, 0.35) });
  text('之后（DTR）', 1086, 348, { size: 26, color: C.muted, alpha: a * b2, weight: 600 });
  text('90.9 – 92.7%', 1380, 412, { size: 62, color: C.green, weight: 800, align: 'center', alpha: a * b2 });

  const aAr = ease(prog(t, l1.start + 3.9, l1.start + 4.4));
  arrow(924, 390, 1036, 390, { color: C.yellow, lw: 6, head: 24, alpha: a * aAr });

  // 0–100 刻度尺
  const x0 = 300, x1 = 1620, ay = 660;
  const X = (p) => lerp(x0, x1, p);
  axis(x0, x1, ay, 'rgba(255,255,255,0.6)', { alpha: a, lw: 3, ticks: 0 });
  for (let p = 0; p <= 100; p += 25) {
    seg(X(p / 100), ay - 10, X(p / 100), ay + 10, { color: 'rgba(255,255,255,0.4)', lw: 2, alpha: a });
    text(p + '%', X(p / 100), ay + 40, { size: 22, color: C.muted, align: 'center', alpha: a });
  }
  // 区间条：之前 / 之后
  const pill = (p0, p1, color, alpha) => {
    const xa = X(p0), xb = X(p1);
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.shadowColor = color; ctx.shadowBlur = 16;
    rr(xa, ay - 12, Math.max(10, xb - xa), 24, 12);
    ctx.fillStyle = hexA(color, 0.85); ctx.fill();
    ctx.restore();
    dot(xa, ay, 7, color, { alpha });
    dot(xb, ay, 7, color, { alpha });
  };
  pill(0.507, 0.572, C.blue, a * b1);
  pill(0.909, 0.927, C.green, a * b2);
  text('50.7–57.2', (X(0.507) + X(0.572)) / 2, ay - 34, { size: 22, color: C.blue, align: 'center', alpha: a * b1, weight: 600 });
  text('90.9–92.7', (X(0.909) + X(0.927)) / 2, ay - 34, { size: 22, color: C.green, align: 'center', alpha: a * b2, weight: 600 });
}

/* ---------- B：通用视频问答的代价 / 收益 ---------- */
function drawGeneralQA(t, a, l2) {
  text('3 个通用视频问答基准 · 相对变化（分）', 960, 178, { size: 38, weight: 600, align: 'center', alpha: a });

  const cx0 = 960, scale = 33, ay = 560;
  axis(300, 1620, ay, 'rgba(255,255,255,0.6)', { alpha: a, lw: 3, ticks: 0 });
  for (let v = -20; v <= 20; v += 5) {
    const x = cx0 + v * scale;
    seg(x, ay - 10, x, ay + 10, { color: 'rgba(255,255,255,0.4)', lw: 2, alpha: a });
    text((v > 0 ? '+' : '') + v, x, ay + 40, {
      size: 22, color: v === 0 ? C.ink : C.muted, align: 'center', alpha: a,
      weight: v === 0 ? 700 : 400,
    });
  }
  seg(cx0, ay - 126, cx0, ay + 26, { color: 'rgba(255,255,255,0.28)', lw: 2, alpha: a, dash: [6, 6] });
  text('0 = 不变', cx0, ay - 142, { size: 22, color: C.muted, align: 'center', alpha: a });

  const ar = ease(prog(t, l2.start + 0.55, l2.start + 1.15));
  if (ar > 0.001) {
    const xa = cx0 - 18.9 * scale, xb = cx0 - 8.2 * scale;
    ctx.save();
    ctx.globalAlpha = a * ar;
    rr(xa, ay - 22, xb - xa, 44, 22);
    ctx.fillStyle = hexA(C.red, 0.26); ctx.fill();
    ctx.strokeStyle = hexA(C.red, 0.85); ctx.lineWidth = 2.5; ctx.stroke();
    ctx.restore();
    dot(xa, ay, 7, C.red, { alpha: a * ar });
    dot(xb, ay, 7, C.red, { alpha: a * ar });
    text('只训答案：−8.2 ~ −18.9 分', (xa + xb) / 2, ay - 72, { size: 30, color: C.red, align: 'center', weight: 600, alpha: a * ar });
  }

  const ag = ease(prog(t, l2.start + 3.3, l2.start + 3.9));
  if (ag > 0.001) {
    const xa = cx0 + 0.3 * scale, xb = cx0 + 6.6 * scale;
    ctx.save();
    ctx.globalAlpha = a * ag;
    rr(xa, ay - 22, xb - xa, 44, 22);
    ctx.fillStyle = hexA(C.green, 0.26); ctx.fill();
    ctx.strokeStyle = hexA(C.green, 0.85); ctx.lineWidth = 2.5; ctx.stroke();
    ctx.restore();
    dot(xa, ay, 7, C.green, { alpha: a * ag });
    dot(xb, ay, 7, C.green, { alpha: a * ag });
    text('训这张表（DTR）：+0.3 ~ +6.6 分', (xa + xb) / 2, ay - 72, { size: 30, color: C.green, align: 'center', weight: 600, alpha: a * ag });
  }
}

/* ---------- C1：可检查的事件表 ---------- */
function drawCheckTable(t, a, l3) {
  text('先把时间想清楚，再回答', 960, 166, { size: 46, weight: 600, align: 'center', alpha: a });

  const rows = [
    ['起跑', '0:01', '0:01'],
    ['冲线', '0:04', '0:03'],
    ['冲线（重播）', '0:09', '0:03'],
  ];
  const g = eventTable(470, 246, 780, {
    alpha: a, headA: 1, rows, rowAlpha: rows.map(() => 1), headSize: 25,
  });

  // 世界时间列两行同值：高亮
  const aH = ease(prog(t, l3.start + 1.0, l3.start + 1.6));
  ctx.save();
  ctx.globalAlpha = a * aH;
  ctx.shadowColor = C.green; ctx.shadowBlur = 16;
  rr(g.c2 + 6, 246 + 62 + 66 + 4, 780 - (g.c2 - 470) - 12, 66 * 2 - 8, 12);
  ctx.strokeStyle = hexA(C.green, 0.9); ctx.lineWidth = 3; ctx.stroke();
  ctx.restore();

  // 逐行打勾
  for (let i = 0; i < 3; i++) {
    const cy = 246 + 62 + i * 66 + 33;
    const ta = ease(prog(t, l3.start + 0.9 + i * 0.45, l3.start + 1.25 + i * 0.45));
    checkBadge(1310, cy, 22, C.green, { alpha: a * ta, lw: 4 });
  }
  const aT2 = ease(prog(t, l3.start + 2.5, l3.start + 3.1));
  text('可对着视频检查', 1350, 420, { size: 28, color: C.green, weight: 600, alpha: a * aT2 });
  text('一条条核对', 1350, 458, { size: 22, color: C.muted, alpha: a * aT2 });
  text('答案 = 可核对的事件表', 960, 588, { size: 28, color: C.muted, align: 'center', alpha: a * aT2 });
}

/* ---------- C2：片尾卡 ---------- */
function drawEndCard(t, aE) {
  // 顶部：两个时钟的小图示（回扣主题）
  miniClockMap(640, 1280, 210, 290, [
    { t0: 0.05, t1: 0.42, w0: 0.12, w1: 0.55, color: C.blue },
    { t0: 0.56, t1: 0.93, w0: 0.12, w1: 0.55, color: C.orange },
  ], { alpha: aE });

  const t1 = ease(prog(t, 112.45, 113.0));
  text('Screen Time Is Not World Time: Two Clocks for', 960, 430, { size: 42, weight: 600, align: 'center', alpha: aE * t1 });
  text('Understanding Temporally Desynchronized Video', 960, 488, { size: 42, weight: 600, align: 'center', alpha: aE * t1 });

  const t2 = ease(prog(t, 112.85, 113.35));
  text('Annan Wang, Haoying Li, Xin Li, et al. · 7 authors', 960, 556, { size: 26, color: C.muted, align: 'center', alpha: aE * t2 });

  const t3 = ease(prog(t, 113.1, 113.6));
  text('arXiv:2612.26095 · cs.CV · 2026-12-16', 960, 602, { size: 28, color: C.blue, align: 'center', alpha: aE * t3 });

  const t4 = ease(prog(t, 113.35, 113.85));
  seg(760, 644, 1160, 644, { color: 'rgba(255,255,255,0.22)', lw: 2, alpha: aE * t4 });
  text('论文解读 · 非官方 · 非结论 · 画面均为自绘', 960, 686, { size: 24, color: C.dim, align: 'center', alpha: aE * t4 });

  const t5 = ease(prog(t, 113.6, 114.1));
  text('链接在简介', 960, 734, { size: 28, color: C.yellow, align: 'center', weight: 600, alpha: aE * t5 });
}
